"""Registre « une couche par comportement » (ticket v2-realisme/L137) : `docs/REGISTRE_COUCHES_V2.md`.

Analyse statique de `v2engine/` (aucun match joué) : chaque site qui pose une consigne de déplacement (classe de données
portant `target` et `intensity` : construite, modifiée par `dataclasses.replace` sur sa cible, son allure ou sa vitesse de
cible, ou réaffectée) est rattaché à son rôle, puis confronté au registre. Le test échoue si une fonction absente du
registre pose une consigne pour un rôle inscrit, si un rôle n'est pas inscrit, si un site sans rôle n'est ni transversal
ni résolu ni écarté, ou si le registre ne correspond plus au code.
"""

from __future__ import annotations

import ast
import importlib
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENGINE = ROOT / "v2engine"
REGISTRY = ROOT / "docs" / "REGISTRE_COUCHES_V2.md"
MOTION_FIELDS = frozenset({"target", "intensity", "target_velocity"})
ANY_ROLE = "*"


# --- Analyse du code ------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Site:
    function: str  # module.Classe.fonction
    line: int
    roles: frozenset[str]  # vide : rôle non lisible
    actions: frozenset[str]  # chaînes littérales de l'action (Intention), pour résoudre un rôle non lisible
    obj: str | None  # objet modifié (`replace`, réaffectation)
    kind: str  # "construction", "replace", "réaffectation"


def consigne_types(sources: dict[str, str]) -> dict[str, list[str]]:
    """Classes de données qui portent une cible et une allure : nom -> liste ordonnée de leurs champs."""
    found = {}
    for source in sources.values():
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.ClassDef):
                fields = [s.target.id for s in node.body
                          if isinstance(s, ast.AnnAssign) and isinstance(s.target, ast.Name)]
                if {"target", "intensity"} <= set(fields):
                    found[node.name] = fields
    return found


def _role_condition(test: ast.expr) -> frozenset[str] | None:
    """Rôles lus dans `role == X`, `role in (X, Y)`, ou le premier terme de ce genre d'un `and`."""
    if isinstance(test, ast.BoolOp) and isinstance(test.op, ast.And):
        for value in test.values:
            roles = _role_condition(value)
            if roles is not None:
                return roles
        return None
    if isinstance(test, ast.Compare) and isinstance(test.left, ast.Name) and test.left.id == "role" \
            and len(test.ops) == 1:
        other = test.comparators[0]
        if isinstance(test.ops[0], ast.Eq) and isinstance(other, ast.Name):
            return frozenset({other.id})
        if isinstance(test.ops[0], ast.In) and isinstance(other, (ast.Tuple, ast.List, ast.Set)) \
                and all(isinstance(e, ast.Name) for e in other.elts):
            return frozenset(e.id for e in other.elts)
    return None


def _strings(node: ast.expr | None) -> frozenset[str]:
    if node is None:
        return frozenset()
    return frozenset(n.value for n in ast.walk(node) if isinstance(n, ast.Constant) and isinstance(n.value, str))


def _call_name(call: ast.Call) -> str | None:
    if isinstance(call.func, ast.Name):
        return call.func.id
    if isinstance(call.func, ast.Attribute):
        return call.func.attr
    return None


def scan_module(module: str, source: str, types: dict[str, list[str]]) -> list[Site]:
    """Sites où `module` pose une consigne de déplacement."""
    tree = ast.parse(source)
    aliases = {}  # nom -> type (par exemple `make = partial(Intention, ...)`)
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call) and _call_name(node.value) == "partial" \
                and node.value.args and isinstance(node.value.args[0], ast.Name) and node.value.args[0].id in types:
            for target in node.targets:
                if isinstance(target, ast.Name):
                    aliases[target.id] = node.value.args[0].id
    sites: list[Site] = []
    scope: list[str] = []
    branch: list[frozenset[str]] = []

    def qualname() -> str:
        return ".".join([module, *scope])

    class Visitor(ast.NodeVisitor):
        def visit_FunctionDef(self, node):
            scope.append(node.name)
            saved = branch[:]
            branch.clear()
            self.generic_visit(node)
            branch[:] = saved
            scope.pop()

        visit_AsyncFunctionDef = visit_FunctionDef
        visit_ClassDef = visit_FunctionDef

        def visit_If(self, node):
            self.visit(node.test)
            roles = _role_condition(node.test)
            if roles is not None:
                branch.append(roles)
            for statement in node.body:
                self.visit(statement)
            if roles is not None:
                branch.pop()
            for statement in node.orelse:
                self.visit(statement)

        def visit_Call(self, node):
            name = _call_name(node)
            type_name = aliases.get(name, name)
            keywords = {k.arg: k.value for k in node.keywords if k.arg is not None}
            if type_name in types:
                fields = types[type_name]
                role_expr = None
                if "role" in fields:
                    index = fields.index("role")
                    role_expr = node.args[index] if len(node.args) > index else keywords.get("role")
                action_expr = node.args[1] if len(node.args) > 1 and "action" in fields[:2] else keywords.get("action")
                sites.append(Site(qualname(), node.lineno, self._roles(role_expr), _strings(action_expr), None,
                                  "construction"))
            elif name == "replace" and MOTION_FIELDS & keywords.keys() and node.args:
                role_expr = keywords.get("role")
                sites.append(Site(qualname(), node.lineno, self._roles(role_expr) if role_expr is not None else frozenset(),
                                  frozenset(), ast.unparse(node.args[0]), "replace"))
            self.generic_visit(node)

        def visit_Assign(self, node):
            for target in getattr(node, "targets", None) or [node.target]:
                if isinstance(target, ast.Attribute) and target.attr in MOTION_FIELDS:
                    sites.append(Site(qualname(), node.lineno, frozenset(), frozenset(), ast.unparse(target.value),
                                      "réaffectation"))
            self.generic_visit(node)

        visit_AugAssign = visit_Assign
        visit_AnnAssign = visit_Assign

        def visit_Expr(self, node):  # setattr(x, "target", …), object.__setattr__(x, "target", …)
            call = node.value
            if isinstance(call, ast.Call) and _call_name(call) in ("setattr", "__setattr__") and len(call.args) >= 2 \
                    and isinstance(call.args[1], ast.Constant) and call.args[1].value in MOTION_FIELDS:
                sites.append(Site(qualname(), node.lineno, frozenset(), frozenset(), ast.unparse(call.args[0]),
                                  "réaffectation"))
            self.generic_visit(node)

        @staticmethod
        def _roles(expr: ast.expr | None) -> frozenset[str]:
            if isinstance(expr, ast.Name):
                if expr.id == "role":
                    return branch[-1] if branch else frozenset()
                if expr.id.isupper():
                    return frozenset({expr.id})
            return frozenset()

    Visitor().visit(tree)
    return sites


@lru_cache(maxsize=1)
def engine_sources() -> dict[str, str]:
    return {path.stem: path.read_text(encoding="utf-8") for path in sorted(ENGINE.glob("*.py"))}


def engine_sites() -> list[Site]:
    sources = engine_sources()
    types = consigne_types(sources)
    return [site for module, source in sources.items() for site in scan_module(module, source, types)]


# --- Lecture du registre --------------------------------------------------------------------------------------------

@dataclass
class Registry:
    layers: dict[str, set[str]]  # rôle -> couches inscrites
    rows: list[tuple[frozenset[str], frozenset[str]]]  # (rôles, couches) par comportement
    transversal: set[str]
    resolved: list[tuple[str, frozenset[str], frozenset[str]]]  # (couche, actions, rôles)
    excluded: set[tuple[str, str]]  # (couche, objet)
    names: set[str]  # tout nom cité entre accents graves
    # section 8 : (couche, rôle ou ANY_ROLE) -> (nombre de sites, actions) ; None si la section manque
    inventory: dict[tuple[str, str], tuple[int, frozenset[str]]] | None = None


def _table(text: str, heading: str) -> list[list[str]]:
    """Lignes du premier tableau de la section qui commence par `heading` (en-tête et séparateur retirés)."""
    section = text.split(f"\n{heading}", 1)[1].split("\n## ", 1)[0]
    rows = [line for line in section.splitlines() if line.startswith("|")]
    return [[cell.strip() for cell in row.strip("|").split("|")] for row in rows[2:]]


def _actions(cell: str) -> frozenset[str]:
    return frozenset(re.findall(r"«\s*([^»]+?)\s*»", cell))


def _ticked(cell: str) -> list[str]:
    return re.findall(r"`([^`]+)`", cell)


def _layer_names(cell: str) -> frozenset[str]:
    return frozenset(name for name in _ticked(cell) if "." in name and name.split(".")[0] in engine_sources())


def read_registry(text: str | None = None) -> Registry:
    text = REGISTRY.read_text(encoding="utf-8").replace("\r\n", "\n") if text is None else text
    layers: dict[str, set[str]] = {}
    rows = []
    for row in _table(text, "## 2."):
        roles = frozenset(_ticked(row[1]))
        owners = _layer_names(row[2])
        rows.append((roles, owners))
        for role in roles:
            layers.setdefault(role, set()).update(owners)
    transversal = {name for row in _table(text, "## 3.") for name in _layer_names(row[0])}
    resolved = [(next(iter(_layer_names(row[0]))), _actions(row[1]), frozenset(_ticked(row[2])))
                for row in _table(text, "## 4.")]
    excluded = {(next(iter(_layer_names(row[0]))), _ticked(row[1])[0]) for row in _table(text, "## 7.")}
    inventory = None
    if "\n## 8." in text:
        inventory = {(next(iter(_layer_names(row[0]))), (_ticked(row[1]) or [ANY_ROLE])[0]):
                     (int(row[2]), _actions(row[3])) for row in _table(text, "## 8.")}
    return Registry(layers, rows, transversal, resolved, excluded, set(_ticked(text)), inventory)


# --- Confrontation --------------------------------------------------------------------------------------------------

def site_roles(site: Site, registry: Registry) -> frozenset[str] | None:
    """Rôles du site, résolus par la section 4 au besoin ; ANY_ROLE pour un ajustement transversal ; None si écarté ;
    vide si rien ne le résout."""
    if site.obj is not None and (site.function, site.obj) in registry.excluded:
        return None
    if site.roles:
        return site.roles
    for function, actions, roles in registry.resolved:
        if function == site.function and site.actions and site.actions == actions:
            return roles
    if site.function in registry.transversal:
        return frozenset({ANY_ROLE})
    return frozenset()


def violations(sites: list[Site], registry: Registry) -> list[str]:
    found = []
    for site in sites:
        roles = site_roles(site, registry)
        where = f"{site.function} (ligne {site.line}, {site.kind})"
        if roles is None or roles == {ANY_ROLE}:
            continue
        if not roles:
            found.append(f"{where} : consigne sans rôle lisible, ni transversale (section 3), ni résolue (section 4), "
                         "ni écartée (section 7)")
        for role in sorted(roles):
            if role not in registry.layers:
                found.append(f"{where} : rôle {role} inscrit nulle part (section 2)")
            elif site.function not in registry.layers[role]:
                found.append(f"{where} : seconde couche pour {role}, absente du registre (inscrites : "
                             f"{', '.join(sorted(registry.layers[role]))})")
    return found


def stale_entries(sites: list[Site], registry: Registry) -> list[str]:
    """Entrées du registre que plus aucun site ne justifie."""
    stale = []
    posed = {(site.function, role) for site in sites for role in (site_roles(site, registry) or ())}
    for roles, owners in registry.rows:
        for owner in owners:
            if not any((owner, role) in posed for role in roles):
                stale.append(f"section 2 : {owner} ne pose plus de consigne pour {', '.join(sorted(roles))}")
    for owner in registry.transversal:
        if (owner, ANY_ROLE) not in posed:
            stale.append(f"section 3 : {owner} ne modifie plus aucune consigne")
    for function, actions, _ in registry.resolved:
        if not any(s.function == function and not s.roles and s.actions == actions for s in sites):
            stale.append(f"section 4 : aucun site sans rôle dans {function} pour {sorted(actions)}")
    for function, obj in registry.excluded:
        if not any(s.function == function and s.obj == obj for s in sites):
            stale.append(f"section 7 : aucun site {obj} dans {function}")
    return stale


def inventory(sites: list[Site], registry: Registry) -> dict[tuple[str, str], tuple[int, frozenset[str]]]:
    """Relevé (couche, rôle) -> (nombre de sites, actions), sites écartés ou sans rôle exclus."""
    counts: dict[tuple[str, str], tuple[int, frozenset[str]]] = {}
    for site in sites:
        for role in site_roles(site, registry) or ():
            count, actions = counts.get((site.function, role), (0, frozenset()))
            counts[(site.function, role)] = (count + 1, actions | site.actions)
    return counts


def inventory_mismatches(sites: list[Site], registry: Registry) -> list[str]:
    """Écarts entre le relevé et la section 8 (réserve A1 de l'expert) : une branche de plus dans une couche inscrite,
    même avec une action déjà connue, change le nombre de sites et doit être inscrite."""
    if registry.inventory is None:
        return ["section 8 absente"]
    found = []
    seen = inventory(sites, registry)
    for key in sorted(seen.keys() | registry.inventory.keys()):
        if seen.get(key) != registry.inventory.get(key):
            function, role = key
            got = seen.get(key, (0, frozenset()))
            want = registry.inventory.get(key, (0, frozenset()))
            found.append(f"section 8 : {function}, {'tous' if role == ANY_ROLE else role} : relevé {got[0]} site(s) "
                         f"{sorted(got[1])}, inscrit {want[0]} {sorted(want[1])}")
    return found


def missing_names(registry: Registry) -> list[str]:
    """Noms cités dans le registre qui n'existent plus dans `v2engine/`."""
    modules = engine_sources()
    loaded = [importlib.import_module(f"v2engine.{m}") for m in modules]
    missing = []
    for name in sorted(registry.names):
        if "." in name and name.split(".")[0] in modules:
            if not _resolves(name):
                missing.append(name)
        elif re.fullmatch(r"[A-Z][A-Z_]*[A-Z]", name) and not any(hasattr(m, name) for m in loaded):
            missing.append(name)
    return missing


def _resolves(name: str) -> bool:
    module, *path = name.split(".")
    target = importlib.import_module(f"v2engine.{module}")
    for part in path:
        if not hasattr(target, part):
            return False
        target = getattr(target, part)
    return True


# --- Tests ----------------------------------------------------------------------------------------------------------

def test_le_code_respecte_le_registre():
    problems = violations(engine_sites(), read_registry())
    assert not problems, "Registre des couches (docs/REGISTRE_COUCHES_V2.md) :\n" + "\n".join(problems)


def test_le_registre_correspond_au_code():
    stale = stale_entries(engine_sites(), read_registry())
    assert not stale, "Entrées périmées du registre :\n" + "\n".join(stale)


def test_les_noms_cites_existent():
    missing = missing_names(read_registry())
    assert not missing, f"Noms cités dans le registre et absents de v2engine : {missing}"


def test_sites_par_couche_et_par_role_inscrits():
    """Section 8 : chaque couche pose, pour chaque rôle, exactement les sites et les actions inscrits."""
    problems = inventory_mismatches(engine_sites(), read_registry())
    assert not problems, "Registre des couches, section 8 :\n" + "\n".join(problems)


def test_les_roles_inscrits_sont_les_roles_du_moteur():
    cerveau = importlib.import_module("v2engine.cerveau")
    registry = read_registry()
    for role in registry.layers:
        assert isinstance(getattr(cerveau, role, None), str), role
    values = [getattr(cerveau, role) for role in registry.layers]
    assert len(values) == len(set(values)), "deux rôles inscrits ont la même valeur"


def test_quatorze_comportements_du_ticket_inscrits():
    """Les comportements nommés par le ticket L137 ont leur ligne (section 2, ou section 5 sans déplacement)."""
    text = REGISTRY.read_text(encoding="utf-8")
    behaviours = {row[0].lower() for heading in ("## 2.", "## 5.") for row in _table(text.replace("\r\n", "\n"), heading)}
    for name in ("revenir à sa place", "tenir sa place", "presser", "marquer", "couvrir", "compenser", "se replier",
                 "appeler", "soutenir", "porter le ballon", "passer", "tirer", "duel", "gardien"):
        assert any(name in b for b in behaviours), name


def test_le_releve_voit_les_couches_connues():
    """Le relevé retrouve les couches de l'inventaire du L112 (contrôle du scanner sur le vrai code)."""
    sites = engine_sites()
    pairs = {(s.function, role) for s in sites for role in s.roles}
    assert ("defense.DefensiveRoles.update", "PRESSEUR") in pairs
    assert ("defense.DefensiveRoles._compensate", "COMPENSATION") in pairs
    assert ("cerveau.decide", "REPLACEMENT") in pairs
    assert ("cerveau.decide", "REPLI") in pairs
    assert ("cerveau._keeper", "GARDIEN") in pairs
    assert any(s.function == "evitement.avoid_teammates" and not s.roles for s in sites)
    assert any(s.function == "match._step_player" and s.kind == "replace" for s in sites)


# Scènes synthétiques : le test échoue bien quand une couche s'ajoute.

_REGISTRE_MINI = """
## 2. Comportements
| Comportement | Rôles | Couches inscrites |
|---|---|---|
| Presser | `PRESSEUR` | `defense.DefensiveRoles.update` |

## 3. Transversaux
| Couche |
|---|
| `evitement.avoid_teammates` |

## 4. Résolus
| Couche | Actions | Rôles |
|---|---|---|

## 7. Écartés
| Couche | Objet |
|---|---|
"""

_TYPES = {"Intention": ["role", "action", "target", "intensity"], "Avoidance": ["target", "intensity"]}


def _scan(module: str, code: str) -> list[Site]:
    return scan_module(module, code, _TYPES)


def test_seconde_couche_detectee_par_construction():
    sites = _scan("defense", "class DefensiveRoles:\n    def update(self):\n        Intention(PRESSEUR, 'presser', t, 1.0)\n") \
        + _scan("bloc", "def rustine(p):\n    return Intention(PRESSEUR, 'presser', p, 0.5)\n")
    problems = violations(sites, read_registry(_REGISTRE_MINI))
    assert len(problems) == 1 and "bloc.rustine" in problems[0] and "seconde couche pour PRESSEUR" in problems[0]


def test_seconde_couche_detectee_dans_une_branche_de_role():
    code = ("from functools import partial\n"
            "def decide(role):\n    make = partial(Intention, situation=None)\n"
            "    if role == PRESSEUR and x:\n        return make(role, 'presser', t)\n")
    problems = violations(_scan("cerveau", code), read_registry(_REGISTRE_MINI))
    assert len(problems) == 1 and "cerveau.decide" in problems[0] and "PRESSEUR" in problems[0]


def test_modification_sans_role_detectee_hors_transversaux():
    code = "def ajuste(intention):\n    return replace(intention, intensity=0.8)\n"
    problems = violations(_scan("match", code), read_registry(_REGISTRE_MINI))
    assert len(problems) == 1 and "sans rôle lisible" in problems[0]
    code = "def avoid_teammates(p):\n    return Avoidance(p, 0.5)\n"
    assert not violations(_scan("evitement", code), read_registry(_REGISTRE_MINI))


def test_role_nouveau_detecte():
    code = "def think(p):\n    return Intention(NOUVEAU, 'flâner', p, 0.2)\n"
    problems = violations(_scan("cerveau", code), read_registry(_REGISTRE_MINI))
    assert problems == ["cerveau.think (ligne 2, construction) : rôle NOUVEAU inscrit nulle part (section 2)"]


def test_reaffectation_detectee():
    code = "def pousse(intention):\n    intention.target = p\n"
    assert violations(_scan("movement", code), read_registry(_REGISTRE_MINI))


def test_seconde_branche_dans_une_couche_inscrite_detectee():
    """Réserve A1 de l'expert : une seconde branche « se replacer » dans une couche déjà inscrite pour le rôle."""
    base = ("from functools import partial\n"
            "def decide(role):\n    make = partial(Intention, situation=None)\n"
            "    if role == PRESSEUR:\n        return make(role, 'presser', t)\n")
    registre = _REGISTRE_MINI.replace("`defense.DefensiveRoles.update` |", "`cerveau.decide` |") + """
## 8. Sites
| Couche | Rôle | Sites | Actions |
|---|---|---|---|
| `cerveau.decide` | `PRESSEUR` | 1 | « presser » |
"""
    registry = read_registry(registre)
    assert not violations(_scan("cerveau", base), registry)
    assert not inventory_mismatches(_scan("cerveau", base), registry)
    rustine = base + "    if role == PRESSEUR and fatigue:\n        return make(role, 'presser', t, 0.6)\n"
    assert not violations(_scan("cerveau", rustine), registry)  # même couche : la vérification par fonction passe
    problems = inventory_mismatches(_scan("cerveau", rustine), registry)
    assert problems == ["section 8 : cerveau.decide, PRESSEUR : relevé 2 site(s) ['presser'], inscrit 1 ['presser']"]


def test_registre_perime_detecte():
    """Réserve A2 : une couche inscrite qui ne pose plus rien, un site résolu ou écarté disparu, un nom disparu."""
    registre = _REGISTRE_MINI + "| `match._step_ball` | `action` |\n"
    registre = registre.replace("|---|---|---|\n\n## 7.", "|---|---|---|\n| `cerveau.decide` | « couvrir » | `PRESSEUR` |\n\n## 7.")
    stale = stale_entries([], read_registry(registre))
    assert stale == ["section 2 : defense.DefensiveRoles.update ne pose plus de consigne pour PRESSEUR",
                     "section 3 : evitement.avoid_teammates ne modifie plus aucune consigne",
                     "section 4 : aucun site sans rôle dans cerveau.decide pour ['couvrir']",
                     "section 7 : aucun site action dans match._step_ball"]
    absent = read_registry(_REGISTRE_MINI + "\n`defense.fonction_disparue`, `ROLE_DISPARU`\n")
    assert missing_names(absent) == ["ROLE_DISPARU", "defense.fonction_disparue"]


def test_ecritures_indirectes_detectees():
    """Réserve A3 : réaffectation annotée et `setattr` d'un champ de mouvement."""
    for code in ("def f(i):\n    i.intensity: float = 0.5\n", "def f(i):\n    setattr(i, 'target', p)\n",
                 "def f(i):\n    object.__setattr__(i, 'target_velocity', v)\n"):
        assert violations(_scan("match", code), read_registry(_REGISTRE_MINI)), code
