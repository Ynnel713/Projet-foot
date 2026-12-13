"""Test « attribut 99 contre 11 » contre la carte des attributs (ticket v2-realisme/L138, méthode de Fred, DEC-029).

Deux parties, aucun fichier de `v2engine/` modifié :

1. **Où** (statique, arbre syntaxique) : chaque lecture d'un attribut (façade `effective_rating`, champ dédié `pace`,
   `acceleration`, `stamina`, `height_m`, ou contexte du registre lu par `contextual_rating`) est rattachée à sa fonction.
   Elle est déclarée si son module est cité dans la colonne « État » de l'attribut (`docs/CARTE_ATTRIBUTS_V2.md`), ou,
   pour une lecture par un contexte, si sa fonction est citée dans la ligne du contexte (section « Contextes »).
2. **Double comptage R1** (rejeu contrefactuel) : des instants d'un match à graine fixée sont figés ; pour chaque
   instant, chaque joueur et chaque attribut, un seul joueur passe à 11 puis à 99, et l'on rejoue un seul pas de décision
   (mises à jour collectives du pas, puis `cerveau.think`), générateurs restaurés. Grandeurs comparées : l'intention
   (rôle, action, cible, allure, vitesse de cible), couche unique du registre `L137`. Quand un attribut déplace la cible
   et change l'allure, une sonde rejoue le profil haut, le joueur décalé du déplacement de sa cible : si l'allure
   redevient celle du profil bas, elle ne suit que l'écart à la cible (conséquence, pas second calcul). Deux attributs qui changent la même
   grandeur continue, à action inchangée, au même instant, pour le même joueur, forment une paire signalée, sauf s'ils
   partagent un contexte du registre et ne sont lus, dans ces rejeux, que par lui, s'ils forment un cumul déclaré
   (`CUMULS_HORS_REGISTRE` du test de rayon), ou si la paire est inscrite pour cette grandeur dans la table « Paires
   déclarées » de la carte (décision du propriétaire datée, DEC-030). Un modulateur de R3 (Composure) ne s'y inscrit pas :
   le test vérifie qu'il ne change rien sans pression, et la paire n'est exemptée que sur les sorties où c'est le cas. On mesure la part d'allure, pas la vitesse exécutée (R5 : Pace et Work Rate
   se composent légitimement dans la vitesse).

Limites (écrites, DEC-029) : un attribut qui change un état au fil du temps, lequel change ensuite la grandeur d'un autre
(Teamwork par le retard de ligne, puis la distance à la place), n'est pas vu : deux effets qui se composent dans le
temps, pas deux calculs d'un même effet. Les délais de réaction du suivi de situation sont fixés à la construction de
la scène (Anticipation n'y est pas rejouée). Le scan de tête n'est pas rejoué (`scanning=False`). L'intensité du style
de joueur (`bloc.style_expression`) est figée à la construction : l'effet d'un attribut sur l'ampleur des décalages de
place n'est pas rejoué. La partie statique compare au module : une nouvelle lecture d'un attribut dans un module déjà
cité dans sa ligne État n'est pas vue. Les chances de réussite
des gestes (passe, tir, tacle, arrêt) sont couvertes par le test de rayon (un calcul, un contexte) et par la garde
d'effet du ticket 17d, pas par ce rejeu.
"""

from __future__ import annotations

import ast
import math
import pathlib
import pickle
import random
import re
from dataclasses import dataclass, replace
from functools import lru_cache
from itertools import combinations

import v2engine.contextes as contextes
from tests.scenes import Scene, run, seed_scene, with_attribute
from tests.test_v2engine_garde_attributs import carte_states, mini_match
from tests.test_v2engine_rayon_attributs import CUMULS_HORS_REGISTRE
from v2engine import cerveau, flux
from v2engine.attaque_surface import select_box_attackers, select_box_guard
from v2engine.cerveau import Intention, think
from v2engine.movement import max_speed_mps

ROOT = pathlib.Path(__file__).resolve().parent.parent
ENGINE = ROOT / "v2engine"
CARTE = ROOT / "docs" / "CARTE_ATTRIBUTS_V2.md"
LOW, HIGH = 11, 99
READERS = {"effective_rating", "player_attribute", "intrinsic_rating"}
FACADE = {"condition", "contextes", "attributes"}  # la façade et le registre : pas des effets
# Construction de l'état au chargement : la note devient le champ dédié, lu ensuite par l'effet (même tolérance que le
# test de rayon, `READER_MODULES["intrinsic_rating"]`).
CONSTRUCTION = {"match._build_players"}
FIELDS = {"pace": "Pace", "acceleration": "Acceleration", "stamina": "Stamina", "height_m": "Taille"}
TAILLE = (1.60, 2.00)  # tailles extrêmes, comme la garde du 17d (`FIELD_CHARACTERISTICS`)
SEED = 5
INSTANTS = 20  # instants figés, un toutes les STEP_S secondes de match
STEP_S = 3.0
CONTINUOUS = ("target", "intensity", "target_velocity")

# Acceptations provisoires du propriétaire, en attente d'une correction, chacune avec sa décision datée et citée (aucun
# autre ajout permis ; les paires voulues s'inscrivent dans la carte, table « Paires déclarées », DEC-030).
# Lecture hors des modules déclarés : (attribut, module.fonction) -> décision.
ACCEPTED_READS: dict[tuple[str, str], str] = {}
# Paires d'attributs sur une même grandeur : (frozenset({A, B}), grandeur) -> décision.
ACCEPTED_PAIRS: dict[tuple[frozenset[str], str], str] = {}
# Modulateurs de R3 branchés : n'agissent que dans leur condition (Composure : la pression).
MODULATEURS_R3 = ("Composure",)
GRANDEURS = {"target": "cible", "intensity": "allure", "target_velocity": "vitesse de cible"}


# --- 1. Où : lectures statiques contre la carte ---------------------------------------------------------------------

def _modules() -> set[str]:
    return {path.stem for path in ENGINE.glob("*.py")}


def engine_reads(sources: dict[str, str] | None = None) -> dict[str, set[tuple[str, str | None]]]:
    """Attribut -> {(module.fonction, contexte ou None)} : lectures directes, champs dédiés, contextes du registre."""
    if sources is None:
        sources = {path.stem: path.read_text(encoding="utf-8") for path in sorted(ENGINE.glob("*.py"))}
    reads: dict[str, set[tuple[str, str | None]]] = {}
    for module, source in sources.items():
        if module in FACADE:
            continue
        stack: list[str] = []

        def visit(node: ast.AST) -> None:
            scoped = isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
            if scoped:
                stack.append(node.name)
            where = ".".join([module, *stack])
            if isinstance(node, ast.Call):
                name = getattr(node.func, "id", getattr(node.func, "attr", None))
                if name in READERS and len(node.args) > 1 and isinstance(node.args[1], ast.Constant):
                    reads.setdefault(node.args[1].value, set()).add((where, None))
                if name == "contextual_rating" and len(node.args) > 1 and isinstance(node.args[1], ast.Name):
                    context = getattr(contextes, node.args[1].id, None)
                    if context is not None:
                        for attribute, _ in context.poids:
                            reads.setdefault(attribute, set()).add((where, node.args[1].id))
            if isinstance(node, ast.Attribute) and node.attr in FIELDS and isinstance(node.ctx, ast.Load):
                reads.setdefault(FIELDS[node.attr], set()).add((where, None))
            for child in ast.iter_child_nodes(node):
                if isinstance(node, ast.keyword) and isinstance(child, ast.Attribute) and child.attr == node.arg:
                    continue  # copie d'un champ dans un nouvel état (`height_m=state.height_m`) : pas une lecture
                visit(child)
            if scoped:
                stack.pop()
        visit(ast.parse(source))
    return reads


def _cited_modules(text: str) -> set[str]:
    modules = _modules()
    return {m for m in re.findall(r"\b([a-z_]+)\.(?:py\b|[A-Za-z_])", text) if m in modules}


def context_rows(text: str) -> dict[str, str]:
    """Constante du contexte -> sa ligne dans la section « Contextes » de la carte."""
    section = text.split("\n## Contextes", 1)[1].split("\n## ", 1)[0]
    rows = {}
    for line in section.splitlines():
        found = re.search(r"\(`([A-Z_]+)`\)", line)
        if line.startswith("|") and found:
            rows[found.group(1)] = line
    return rows


def declared_pairs(text: str) -> tuple[dict[tuple[frozenset[str], str], str], list[str]]:
    """Table « Paires déclarées » de la carte : ((paire, grandeur) -> décision, lignes sans décision datée)."""
    section = text.split("\n### Paires déclarées", 1)[1].split("\n### ", 1)[0]
    declared, undated = {}, []
    for line in section.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.startswith("|") or len(cells) < 5 or cells[0] in ("Paire", "---"):
            continue
        quantity = re.fullmatch(r"`([^`]+)`", cells[1])
        if " + " not in cells[0] or quantity is None or not re.search(r"\b\d{2}/\d{2}/\d{4}\b", cells[4]):
            undated.append(line)
            continue
        declared[(frozenset(a.strip() for a in cells[0].split(" + ")), quantity.group(1))] = cells[4]
    return declared, undated


def think_quantity(case: tuple) -> str:
    """Grandeur d'un cas de la décision (instant, joueur, action, champ) : `think.<grandeur>@<action>`."""
    return f"think.{GRANDEURS[case[3]]}@{case[2]}"


def resolution_quantity(case: tuple) -> str:
    """Grandeur d'un cas de la résolution (instant, joueur, `module.fonction#rang`) : `module.fonction`."""
    return case[2].split("#", 1)[0]


def undeclared_pairs(pairs: dict, quantity, declared) -> dict[frozenset[str], list]:
    """Cas restants une fois retirées les paires inscrites pour leur grandeur (carte ou acceptation provisoire)."""
    left: dict[frozenset[str], list] = {}
    for key, cases in pairs.items():
        for case in cases:
            if (key, quantity(case)) not in declared and (key, quantity(case)) not in ACCEPTED_PAIRS:
                left.setdefault(key, []).append(case)
    return left


def used_declarations(pairs: dict, quantity) -> set[tuple[frozenset[str], str]]:
    return {(key, quantity(case)) for key, cases in pairs.items() for case in cases}


def undeclared_reads(reads: dict[str, set[tuple[str, str | None]]], text: str) -> list[tuple[str, str]]:
    """(attribut, module.fonction) lus hors de ce que la carte déclare."""
    states = carte_states(text)
    contexts = context_rows(text)
    cumuls = {(attribute, where) for pair, sites in CUMULS_HORS_REGISTRE.items() for attribute in pair for where in sites}
    found = []
    for attribute, sites in sorted(reads.items()):
        declared = _cited_modules(states.get(attribute, ""))
        for where, context in sorted(sites, key=lambda s: (s[0], s[1] or "")):
            if where in CONSTRUCTION or (attribute, where) in cumuls:
                continue
            if context is not None:
                row = contexts.get(context, "")
                function = where.split(".", 1)[1].split(".")[-1] if "." in where else where
                ok = f"`{where}`" in row or f"{where.split('.')[0]}.{function}" in row
            else:
                ok = where.split(".")[0] in declared
            if not ok:
                found.append((attribute, where))
    return sorted(set(found))


# --- 2. Rejeu contrefactuel aux frontières de la décision -----------------------------------------------------------

@dataclass(frozen=True)
class Outcome:
    role: str
    action: str
    values: tuple  # (target, intensity, target_velocity)
    direct_reads: bool  # l'attribut modifié a-t-il été lu hors d'un contexte du registre ?
    pace_follows_target: bool = False  # allure changée, mais rendue par le seul déplacement de la cible (sonde)


class _ReadLog:
    """Enregistre, pendant un rejeu, si l'attribut suivi est lu directement (hors `contextual_rating`)."""

    def __init__(self) -> None:
        self.attribute: str | None = None
        self.direct = False
        self.originals: dict[object, object] = {}

    def install(self) -> None:
        from v2engine import condition
        original = condition.effective_rating
        log = self

        def direct(player, attribute, context=None):
            if attribute == log.attribute:
                log.direct = True
            return original(player, attribute, context)

        def through_context(player, attribute, context=None):
            return original(player, attribute, context)

        for module in _engine_modules():
            if getattr(module, "effective_rating", None) is original:
                self.originals[module] = original
                module.effective_rating = through_context if module is contextes else direct

    def uninstall(self) -> None:
        for module, original in self.originals.items():
            module.effective_rating = original
        self.originals.clear()


def _engine_modules():
    import importlib
    return [importlib.import_module(f"v2engine.{name}") for name in sorted(_modules())]


def _with(players, name: str, attribute: str, value):
    if attribute == "Taille":
        return [replace(p, height_m=value) if p.name == name else p for p in players]
    return with_attribute(players, attribute, value, only=name)


def _value(attribute: str, high: bool):
    if attribute == "Taille":
        return TAILLE[1] if high else TAILLE[0]
    return HIGH if high else LOW


@lru_cache(maxsize=1)
def instants() -> tuple[bytes, ...]:
    """Instants figés d'un match réel à graine fixée : scène, état de `random` et des flux."""
    players, holder = mini_match()
    seed_scene(SEED)
    scene = Scene.full(players, holder=holder)
    frozen = []
    for _ in range(INSTANTS):
        run(scene, STEP_S)
        frozen.append(pickle.dumps((scene, random.getstate(), {k: s.getstate() for k, s in flux.STREAMS.items()})))
    return tuple(frozen)


def shifted(blob: bytes, name: str, delta) -> bytes:
    """Le même instant, le joueur `name` décalé de `delta` (sonde de l'allure)."""
    scene, state, streams = pickle.loads(blob)
    scene.players = [replace(p, position=p.position + delta) if p.name == name else p for p in scene.players]
    return pickle.dumps((scene, state, streams))


def replay(blob: bytes, name: str, changes: tuple[tuple[str, object], ...], log: _ReadLog | None = None) -> Intention:
    """Un pas de décision rejoué pour `name`, ses attributs `changes` réglés ; mises à jour collectives du pas comprises
    (le presseur reçoit son allure de `DefensiveRoles.update`)."""
    scene, state, streams = pickle.loads(blob)
    random.setstate(state)
    for key, saved in streams.items():
        flux.STREAMS[key].setstate(saved)
    for attribute, value in changes:
        scene.players = _with(scene.players, name, attribute, value)
    now = scene.now_s
    scene.situations.update(now, scene.ball, scene.players, scene.scored)
    scene.transition.update(scene.situations, scene.ball, scene.players, now)
    scene.bloc.update(scene.players, scene.ball, now)
    scene.defense.update(scene.players, scene.ball, scene.bloc, now, scene.situations.current)
    scene.ball.box_attack = select_box_attackers(scene.ball, scene.players, now)
    scene.ball.box_guard = select_box_guard(scene.ball, scene.players, now)
    player = scene.get(name)
    return think(player, scene.ball, scene.players, now / 60.0, scene.runs, scene.situations.perceived(player, now),
                 scene.bloc, scene.defense, scene.transition, scene.intentions.get(name), False)


def _outcome(intention: Intention, direct: bool) -> Outcome:
    return Outcome(intention.role, intention.action,
                   (intention.target, intention.intensity, intention.target_velocity), direct)


def attributes_to_test() -> list[str]:
    return sorted(set(carte_states(CARTE.read_text(encoding="utf-8"))) | {"Taille"})


def effects(attributes: list[str], frozen: tuple[bytes, ...]) -> dict[tuple[int, str, str], dict]:
    """(instant, joueur, attribut) -> {"low", "high"} : intentions rejouées à 11 et à 99."""
    log = _ReadLog()
    log.install()
    try:
        found = {}
        for index, blob in enumerate(frozen):
            names = [p.name for p in pickle.loads(blob)[0].players]
            for name in names:
                for attribute in attributes:
                    pair = {}
                    for key, high in (("low", False), ("high", True)):
                        log.attribute, log.direct = attribute, False
                        intention = replay(blob, name, ((attribute, _value(attribute, high)),), log)
                        pair[key] = _outcome(intention, log.direct)
                    low, high = pair["low"], pair["high"]
                    if (low.role, low.action) == (high.role, high.action) and low.values[0] != high.values[0] \
                            and low.values[1] != high.values[1]:
                        # Sonde : profil haut rejoué, le joueur décalé du déplacement de sa cible. Si l'allure redevient
                        # celle du profil bas, elle ne dépend que de son écart à la cible : conséquence du déplacement de
                        # la cible, pas un second calcul de l'allure (loi de retour, `bloc.return_share`).
                        probe = replay(shifted(blob, name, high.values[0] - low.values[0]), name,
                                       ((attribute, _value(attribute, True)),))
                        pair["high"] = replace(high, pace_follows_target=math.isclose(probe.intensity, low.values[1],
                                                                                       abs_tol=1e-9))
                    found[(index, name, attribute)] = pair
        return found
    finally:
        log.uninstall()


def changed_fields(pair: dict, attribute: str | None = None) -> tuple[bool, set[str]]:
    """(choix changé, grandeurs continues changées à action inchangée). L'allure ne compte pas quand la sonde montre
    qu'elle ne suit que le déplacement de la cible. Règle R5 (Pace, capacité, unité de l'allure ; avis de Fred, L138) :
    une part d'allure qui baisse quand seul Pace monte (même vitesse visée, vitesse maximale plus haute) et une vitesse
    de cible dont la part de la vitesse maximale ne change pas ne sont pas des effets ; une part qui monte en est un."""
    low, high = pair["low"], pair["high"]
    if (low.role, low.action) != (high.role, high.action):
        return True, set()
    fields = {f for f, a, b in zip(CONTINUOUS, low.values, high.values) if a != b}
    if high.pace_follows_target:
        fields.discard("intensity")
    if attribute == "Pace":
        if "intensity" in fields and high.values[1] < low.values[1]:
            fields.discard("intensity")
        if "target_velocity" in fields and math.isclose(low.values[2].length() / max_speed_mps(LOW),
                                                        high.values[2].length() / max_speed_mps(HIGH), abs_tol=1e-9):
            fields.discard("target_velocity")
    return False, fields


def _shared_context(a: str, b: str) -> bool:
    for context in contextes.CONTEXTES.values():
        names = {attribute for attribute, _ in context.poids}
        if a in names and b in names:
            return True
    return False


def double_counts(found: dict) -> dict[frozenset[str], list[tuple[int, str, str, str]]]:
    """Paire -> [(instant, joueur, action, grandeur)] où les deux attributs changent la même grandeur."""
    by_quantity: dict[tuple[int, str, str, str], list[tuple[str, bool]]] = {}
    for (index, name, attribute), pair in found.items():
        _, fields = changed_fields(pair, attribute)
        direct = pair["low"].direct_reads or pair["high"].direct_reads
        for field in fields:
            by_quantity.setdefault((index, name, pair["low"].action, field), []).append((attribute, direct))
    pairs: dict[frozenset[str], list] = {}
    for quantity, movers in by_quantity.items():
        for (a, direct_a), (b, direct_b) in combinations(sorted(movers), 2):
            key = frozenset({a, b})
            if key in CUMULS_HORS_REGISTRE:
                continue
            if _shared_context(a, b) and not direct_a and not direct_b:
                continue
            pairs.setdefault(key, []).append(quantity)
    return pairs


def uncovered(found: dict, resolved: dict, announced: set[str]) -> list[str]:
    """Attributs annoncés avec effet qui ne changent ni la décision ni une fonction de résolution aux instants figés."""
    moved = {attribute for (_, _, attribute), pair in found.items() if any(changed_fields(pair))}
    moved |= {attribute for (_, _, attribute), pair in resolved.items() if resolution_changes(pair)}
    return sorted(announced - moved)


def cumulated(blob: bytes, name: str, a: str, b: str, field: str):
    """Effet cumulé d'une paire sur la grandeur : (11,11), (99,11), (11,99), (99,99)."""
    index = CONTINUOUS.index(field)
    return {(ha, hb): _outcome(replay(blob, name, ((a, _value(a, ha)), (b, _value(b, hb)))), False).values[index]
            for ha in (False, True) for hb in (False, True)}


def confirmed(pairs: dict, frozen: tuple[bytes, ...]) -> tuple[dict, dict]:
    """Règle de la paire (avis de Fred, L138) : depuis le profil 11/11, chacun des deux attributs, seul à 99, change la
    grandeur. Rend (paires confirmées, interactions conditionnelles : l'un n'agit que si l'autre est à 99, information
    sans échec)."""
    kept: dict[frozenset[str], list] = {}
    conditional: dict[frozenset[str], list] = {}
    for key, cases in pairs.items():
        a, b = sorted(key)
        for case in cases:
            index, name, _, field = case
            effect = cumulated(frozen[index], name, a, b, field)
            both = effect[(True, False)] != effect[(False, False)] and effect[(False, True)] != effect[(False, False)]
            (kept if both else conditional).setdefault(key, []).append(case)
    return kept, conditional


@lru_cache(maxsize=1)
def engine_effects() -> dict:
    return effects(attributes_to_test(), instants())


@lru_cache(maxsize=1)
def engine_pairs() -> tuple[dict, dict]:
    return confirmed(double_counts(engine_effects()), instants())


# --- 3. Frontières de résolution : probabilités et paramètres d'un joueur -------------------------------------------

RESOLUTION_INSTANTS = 4  # instants pris parmi les instants figés, régulièrement espacés
RETURNS = {"float", "int", "tuple[float, float]", "tuple[float, float, float]"}
NEUTRAL = {"float": 0.5, "bool": False, "int": 1, "str | None": None}


def resolution_functions() -> list[tuple[str, str, list[tuple[str, str]]]]:
    """(module, fonction, [(paramètre, annotation)]) : fonctions publiques de `v2engine/` dont le premier paramètre est
    un `PlayerState` et qui rendent un nombre (probabilité, paramètre d'exécution, délai) ; paramètres sans défaut."""
    found = []
    for path in sorted(ENGINE.glob("*.py")):
        for node in ast.parse(path.read_text(encoding="utf-8")).body:
            if not isinstance(node, ast.FunctionDef) or node.name.startswith("_") or not node.args.args:
                continue
            first = node.args.args[0].annotation
            if first is None or ast.unparse(first) not in ("PlayerState", "PlayerState | None") or ast.unparse(node.returns or ast.Constant(0)) \
                    not in RETURNS:
                continue
            required = node.args.args[1:len(node.args.args) - len(node.args.defaults)]
            found.append((path.stem, node.name, [(a.arg, ast.unparse(a.annotation) if a.annotation else "")
                                                 for a in required]))
    return found


def _arguments(params, subject, players, ball_at, calm: bool = False):
    """Arguments d'un appel pour `subject` à cet instant ; None si un paramètre ne sait pas se remplir. `calm` : sans
    pression (gêne nulle, aucun adversaire), condition où un modulateur de R3 ne doit rien changer."""
    from v2engine.geometry import Vec2
    mates = [p for p in players if p.team == subject.team and p is not subject]
    rivals = [p for p in players if p.team != subject.team]
    nearest = min(rivals, key=lambda p: p.position.distance_to(subject.position))
    keeper = next((p for p in rivals if p.poste == "GK"), None)
    goal = Vec2(105.0, 34.0) if subject.team == "home" else Vec2(0.0, 34.0)
    values = []
    for name, annotation in params:
        if annotation == "PlayerState":
            values.append(min(mates, key=lambda p: p.position.distance_to(subject.position))
                          if name == "receiver" else nearest)
        elif annotation == "PlayerState | None":
            values.append(keeper)
        elif "list[PlayerState]" in annotation or "Sequence[PlayerState]" in annotation:
            values.append(mates + [subject] if name == "team" else [] if calm else rivals)
        elif annotation == "Vec2":
            values.append(goal if name == "goal" else Vec2(0.0, 0.0) if "velocity" in name else ball_at)
        elif calm and annotation == "float" and name in ("gene", "pressure"):
            values.append(0.0)
        elif annotation in NEUTRAL:
            values.append(NEUTRAL[annotation])
        else:
            return None
    return values


def resolution_effects(attributes: list[str], frozen: tuple[bytes, ...]) -> dict:
    """(instant, joueur, attribut) -> {"low", "high"} : sorties des fonctions de résolution à 11 et à 99 (Outcome dont
    `values` est le tuple des sorties ; rôle et action vides)."""
    import importlib
    functions = [(f"{m}.{f}", getattr(importlib.import_module(f"v2engine.{m}"), f), params)
                 for m, f, params in resolution_functions()]
    log = _ReadLog()
    log.install()
    try:
        found = {}
        step = max(1, len(frozen) // RESOLUTION_INSTANTS)
        for index in range(0, len(frozen), step)[:RESOLUTION_INSTANTS]:
            scene = pickle.loads(frozen[index])[0]
            for subject in scene.players:
                calls = []
                for label, function, params in functions:
                    arguments = _arguments(params, subject, scene.players, scene.ball.position)
                    if arguments is not None:
                        calls.append((label, function, arguments))
                for attribute in attributes:
                    pair = {}
                    for key, high in (("low", False), ("high", True)):
                        changed = _with([subject], subject.name, attribute, _value(attribute, high))[0]
                        log.attribute = attribute
                        outputs = []
                        for label, function, arguments in calls:
                            log.direct = False
                            result = _call(function, changed, arguments)
                            for rank, value in enumerate(result if isinstance(result, tuple) else (result,)):
                                outputs.append((f"{label}#{rank}" if isinstance(result, tuple) else label, value,
                                                log.direct))
                        pair[key] = Outcome("", "", tuple(outputs), False)
                    found[(index, subject.name, attribute)] = pair
        return found
    finally:
        log.uninstall()


def _call(function, subject, arguments):
    try:
        return function(subject, *arguments)
    except (ValueError, ZeroDivisionError, StopIteration, TypeError, AttributeError):
        return "erreur"


def resolution_changes(pair: dict) -> dict[str, bool]:
    """Sorties qui changent entre 11 et 99 -> l'attribut y a-t-il été lu hors d'un contexte du registre ?"""
    return {label: direct_a or direct_b for (label, a, direct_a), (_, b, direct_b)
            in zip(pair["low"].values, pair["high"].values) if a != b}


@lru_cache(maxsize=1)
def engine_resolution_effects() -> dict:
    return resolution_effects(attributes_to_test(), instants())


def resolution_double_counts(found: dict, calm_labels: set[str] = frozenset()) -> dict[frozenset[str], list[tuple[int, str, str]]]:
    """Paire -> [(instant, joueur, fonction)] où deux attributs du même joueur changent la même sortie. Une paire avec
    un modulateur de R3 est exemptée sur les sorties de `calm_labels` (il ne les change pas sans pression)."""
    by_quantity: dict[tuple[int, str, str], list[tuple[str, bool]]] = {}
    for (index, name, attribute), pair in found.items():
        for label, direct in resolution_changes(pair).items():
            by_quantity.setdefault((index, name, label), []).append((attribute, direct))
    pairs: dict[frozenset[str], list] = {}
    for quantity, movers in by_quantity.items():
        for (a, direct_a), (b, direct_b) in combinations(sorted(movers), 2):
            key = frozenset({a, b})
            if key in CUMULS_HORS_REGISTRE or (_shared_context(a, b) and not direct_a and not direct_b):
                continue
            if key & set(MODULATEURS_R3) and quantity[2].split("#", 1)[0] in calm_labels:
                continue
            pairs.setdefault(key, []).append(quantity)
    return pairs


def r3_check(frozen: tuple[bytes, ...], modulator: str = "Composure", functions=None) -> tuple[set[str], list[str]]:
    """Règle R3 sur les fonctions de résolution où le modulateur change la sortie avec une autre note, aux instants
    figés : rejouées sans pression (`_arguments(calm=True)`). Rend (sorties où il ne change rien sans pression, sorties
    en défaut : il agit sans pression, ou l'appel sans pression ne se fait pas)."""
    import importlib
    if functions is None:
        functions = [(f"{m}.{f}", getattr(importlib.import_module(f"v2engine.{m}"), f), params)
                     for m, f, params in resolution_functions()]
    # Sorties où le modulateur change la valeur avec une autre note du même joueur (une paire) ; une fonction qui ne
    # calcule que son facteur (`possession.composure_factor`) n'en est pas une : la pression s'y applique ailleurs.
    movers: dict[tuple[int, str, str], set[str]] = {}
    for (index, name, attribute), pair in engine_resolution_effects().items():
        for label in resolution_changes(pair):
            movers.setdefault((index, name, resolution_quantity((0, "", label))), set()).add(attribute)
    moved = {label for (_, _, label), names in movers.items() if modulator in names and len(names) > 1}
    calm, faults = set(), []
    step = max(1, len(frozen) // RESOLUTION_INSTANTS)
    for label, function, params in functions:
        if label not in moved:
            continue
        ok = True
        for index in range(0, len(frozen), step)[:RESOLUTION_INSTANTS]:
            scene = pickle.loads(frozen[index])[0]
            for subject in scene.players:
                arguments = _arguments(params, subject, scene.players, scene.ball.position, calm=True)
                if arguments is None:
                    ok = False
                    continue
                low, high = (_call(function, _with([subject], subject.name, modulator, v)[0], arguments)
                             for v in (LOW, HIGH))
                if low == "erreur" or high == "erreur" or low != high:
                    ok = False
        (calm.add(label) if ok else faults.append(label))
    return calm, faults


@lru_cache(maxsize=1)
def engine_r3() -> tuple[set[str], list[str]]:
    return r3_check(instants())


# --- Tests ----------------------------------------------------------------------------------------------------------

def test_chaque_lecture_est_declaree_dans_la_carte():
    gaps = [gap for gap in undeclared_reads(engine_reads(), CARTE.read_text(encoding="utf-8"))
            if gap not in ACCEPTED_READS]
    assert not gaps, "Lectures non déclarées dans la carte (colonne « État » ou ligne du contexte) :\n" + \
        "\n".join(f"{a} : {w}" for a, w in gaps)


def _declared() -> dict:
    return declared_pairs(CARTE.read_text(encoding="utf-8"))[0]


def test_aucun_double_comptage_aux_frontieres_de_la_decision():
    pairs = undeclared_pairs(engine_pairs()[0], think_quantity, _declared())
    assert not pairs, "Paires d'attributs sur une même grandeur (R1) :\n" + "\n".join(
        f"{' + '.join(sorted(k))} : {len(v)} cas, par ex. {v[0]}" for k, v in sorted(pairs.items(), key=lambda kv: sorted(kv[0])))


def test_aucun_double_comptage_aux_frontieres_de_la_resolution():
    pairs = undeclared_pairs(resolution_double_counts(engine_resolution_effects(), engine_r3()[0]),
                             resolution_quantity, _declared())
    assert not pairs, "Paires d'attributs sur une même sortie de résolution (R1) :\n" + "\n".join(
        f"{' + '.join(sorted(k))} : {len(v)} cas, par ex. {v[0]}" for k, v in sorted(pairs.items(), key=lambda kv: sorted(kv[0])))


def test_les_acceptations_servent_encore():
    """Une acceptation ou une paire déclarée devenue inutile fait échouer : seuls restent des écarts réels."""
    gaps = set(undeclared_reads(engine_reads(), CARTE.read_text(encoding="utf-8")))
    assert set(ACCEPTED_READS) <= gaps
    used = used_declarations(engine_pairs()[0], think_quantity) | used_declarations(
        resolution_double_counts(engine_resolution_effects(), engine_r3()[0]), resolution_quantity)
    unused = (set(ACCEPTED_PAIRS) | set(_declared())) - used
    assert not unused, "Paires déclarées qui ne servent plus :\n" + "\n".join(
        f"{' + '.join(sorted(k))} : {q}" for k, q in sorted(unused, key=lambda kq: (sorted(kq[0]), kq[1])))


def test_table_des_paires_declarees_datee():
    """Chaque ligne de la table « Paires déclarées » nomme une paire, une grandeur et une décision datée."""
    declared, undated = declared_pairs(CARTE.read_text(encoding="utf-8"))
    assert declared and not undated, undated


def test_modulateur_r3_sans_effet_sans_pression():
    """R3 : là où Composure change une sortie de résolution, il ne la change plus sans pression."""
    calm, faults = engine_r3()
    assert calm and not faults, faults


def test_rejeu_deterministe():
    """Deux rejeux du même pas, attribut inchangé, donnent la même intention au bit près (aucun état caché)."""
    blob = instants()[INSTANTS // 2]
    for name in [p.name for p in pickle.loads(blob)[0].players]:
        assert replay(blob, name, ()) == replay(blob, name, ())


def test_couverture_des_attributs_physiques_et_mentaux():
    """Critère d'arrêt (c) de DEC-029 : au plus 3 attributs physiques ou mentaux annoncés avec effet sans aucun effet
    sur la décision aux instants figés."""
    text = CARTE.read_text(encoding="utf-8")
    physique_mental = text.split("## A.", 1)[1].split("## C.", 1)[0]
    announced = {name for name, state in carte_states(physique_mental).items()
                 if not state.lower().startswith(("à créer", "non branché"))}
    missing = uncovered(engine_effects(), engine_resolution_effects(), announced)
    assert len(missing) <= 3, missing


# Cas négatifs synthétiques : le test voit bien ce qu'il doit voir.

def test_ancienne_loi_du_L126_detectee(monkeypatch):
    """Teamwork lu par la loi de retour (avant le L128) et Work Rate par l'allure : la paire est signalée."""
    from v2engine.bloc import ARRIVAL_M, teamwork_tolerance_m

    def old_return_share(player, point):
        return min(1.0, player.position.distance_to(point) / (ARRIVAL_M + teamwork_tolerance_m(player)))
    frozen = instants()  # instants du match actuel, figés avant le remplacement de la loi
    monkeypatch.setattr(cerveau, "return_share", old_return_share)
    found = effects(["Teamwork", "Work Rate"], frozen)
    # même chemin que le vrai test : paire confirmée, puis non déclarée dans la carte (réserve A2 de l'expert, L138)
    left = undeclared_pairs(confirmed(double_counts(found), frozen)[0], think_quantity, _declared())
    assert frozenset({"Teamwork", "Work Rate"}) in left


def test_paire_d_un_contexte_exemptee_et_lecture_directe_signalee():
    low = Outcome("r", "a", (1, 1, 1), False)
    found = {(0, "J", "Work Rate"): {"low": low, "high": replace(low, values=(1, 2, 1))},
             (0, "J", "Teamwork"): {"low": low, "high": replace(low, values=(1, 3, 1))}}
    assert not double_counts(found)  # même contexte (repli après la perte), lus seulement par lui
    found[(0, "J", "Teamwork")]["high"] = replace(low, values=(1, 3, 1), direct_reads=True)
    assert frozenset({"Work Rate", "Teamwork"}) in double_counts(found)


def test_lecture_hors_module_declare_detectee():
    text = "| **Bidon** | r | n | o | l | branché (`movement.py`) |\n"
    reads = {"Bidon": {("movement.step", None), ("bloc.reference", None)}}
    assert undeclared_reads(reads, text + "\n## Contextes\n") == [("Bidon", "bloc.reference")]
    sources = {"fictif": "def f(p):\n    return effective_rating(p, 'Bidon') + p.pace\n"}
    assert engine_reads(sources) == {"Bidon": {("fictif.f", None)}, "Pace": {("fictif.f", None)}}


def test_paire_declaree_pour_une_autre_grandeur_signalee():
    pairs = {frozenset({"Pace", "Vision"}): [(0, "J", "scan.scan_rate_per_s"), (0, "J", "decision.perception_error")]}
    declared = {(frozenset({"Pace", "Vision"}), "scan.scan_rate_per_s"): "propriétaire, 13/12/2026"}
    assert undeclared_pairs(pairs, resolution_quantity, declared) == {
        frozenset({"Pace", "Vision"}): [(0, "J", "decision.perception_error")]}


def test_ligne_declaree_sans_date_signalee():
    text = ("\n### Paires déclarées\n\n| Paire | Grandeur | Rôle | Fondement | Décision |\n|---|---|---|---|---|\n"
            "| A + B | `scan.scan_rate_per_s` | r | f | propriétaire, 13/12/2026 |\n"
            "| C + D | `scan.scan_rate_per_s` | r | f | à trancher |\n\n### Suite\n")
    declared, undated = declared_pairs(text)
    assert list(declared) == [(frozenset({"A", "B"}), "scan.scan_rate_per_s")] and len(undated) == 1


def test_composure_qui_agit_sans_pression_signale():
    """Une loi où Composure agirait même sans gêne fait échouer la vérification R3."""
    from v2engine.condition import effective_rating
    from v2engine.decision import perception_error

    def leaky(holder, gene):
        return perception_error(holder, gene) * (1.0 + effective_rating(holder, "Composure") / 1000.0)
    params = [("gene", "float")]
    calm, faults = r3_check(instants(), functions=[("decision.perception_error", leaky, params)])
    assert faults == ["decision.perception_error"] and not calm
