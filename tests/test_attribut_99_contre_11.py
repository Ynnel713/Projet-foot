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

Sondes de méthode (ticket v2-realisme/L53b2, DEC-067), sur les seules paires candidates (`confirmed`) : les tirages des
flux sont servis par consommateur (le joueur des cadres d'appel de `v2engine/`), et les contextes qui contiennent les
deux attributs sont figés pour le joueur suivi ; une paire n'est confirmée que si chacun des deux attributs agit encore.
Limites de ces sondes : un attribut lu directement et aussi par un contexte commun sur une même grandeur n'est plus
signalé comme paire (double lecture d'un seul attribut, hors de la portée d'un test par paires ; exemple du `L53b1` :
Positioning, erreur de placement et lecture de la ligne de passe, « tenir sa place ») ; un attribut qui fait prendre un
tirage de plus à un joueur lui donne une valeur propre, sur `PROBE_GAMES` jeux, verdict le plus sévère (ticket
methode/ATT-02d, dette D-85) ; un tirage sans joueur rend la sonde inconcluante (règle prudente) : le rejeu brut décide.
"""

from __future__ import annotations

import ast
import hashlib
import math
import pathlib
import pickle
import random
import re
import sys
from dataclasses import dataclass, replace
from functools import lru_cache
from itertools import combinations

import pytest

import v2engine.contextes as contextes
from tests.scenes import Scene, player, run, seed_scene, with_attribute
from tests.test_v2engine_garde_attributs import carte_states, mini_match
from tests.test_v2engine_rayon_attributs import CUMULS_HORS_REGISTRE
from v2engine import cerveau, flux, rendez_vous
from v2engine.attaque_surface import select_box_attackers, select_box_guard
from v2engine.bloc import Bloc
from v2engine.cerveau import Intention, think
from v2engine.geometry import Vec2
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
# Échantillon fixé par la puissance de détection (DEC-034, ticket v2-realisme/L138a), jamais au vu des résultats : test
# courant sur les graines de scène 0 à 3 (voit à 94 % un couple présent dans une graine sur deux) ; marqueur
# `integration` sur les graines 0 à 31, rejoué à chaque porte (voit à 97 % un couple présent dans 10 % des graines).
SCENE_SEEDS = (0, 1, 2, 3)
INTEGRATION_SEEDS = tuple(range(32))
INSTANTS = 20  # instants figés, un toutes les STEP_S secondes de match
STEP_S = 3.0
CONTINUOUS = ("target", "intensity", "target_velocity")
# Tous les tests du fichier sur un même processus de pytest-xdist : l'échantillon n'est calculé qu'une fois (avis de
# Fred, L138a ; `--dist loadgroup` dans `addopts`).
pytestmark = pytest.mark.xdist_group("attribut_99_contre_11")

# Acceptations provisoires du propriétaire, en attente d'une correction, chacune avec sa décision datée et citée (aucun
# autre ajout permis ; les paires voulues s'inscrivent dans la carte, table « Paires déclarées », DEC-030).
# Lecture hors des modules déclarés : (attribut, module.fonction) -> décision.
ACCEPTED_READS: dict[tuple[str, str], str] = {}
# Paires d'attributs sur une même grandeur : (frozenset({A, B}), grandeur) -> décision.
ACCEPTED_PAIRS: dict[tuple[frozenset[str], str], str] = {
}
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
    """Table « Paires déclarées » de la carte : ((paire, grandeur) -> ligne de la table, lignes invalides). Déclaration
    par mécanisme (DEC-034) : une ligne de la décision porte la grandeur sans action (`think.cible`) et la liste des
    actions dont cette grandeur vient de la même fonction, citée par fichier:ligne, sans joker ; elle vaut pour chacune
    de ces actions, et pour elles seules. Une ligne de résolution porte `module.fonction`, sans action."""
    section = text.split("\n### Paires déclarées", 1)[1].split("\n### ", 1)[0]
    declared, invalid = {}, []
    for line in section.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.startswith("|") or len(cells) < 6 or cells[0] in ("Paire", "---"):
            continue
        quantity = re.fullmatch(r"`([^`@*]+)`", cells[1])
        actions = [a for a in re.findall(r"`([^`]+)`", cells[2]) if "." not in a and "*" not in a]
        if " + " not in cells[0] or quantity is None or not re.search(r"\b\d{2}/\d{2}/\d{4}\b", cells[5]):
            invalid.append(line)
            continue
        if quantity.group(1).startswith("think."):
            if not actions or not re.search(r"\b\w+\.py:\d+\b", cells[2]):
                invalid.append(line)
                continue
            keys = [f"{quantity.group(1)}@{action}" for action in actions]
        elif actions:
            invalid.append(line)
            continue
        else:
            keys = [quantity.group(1)]
        for key in keys:
            declared[(frozenset(a.strip() for a in cells[0].split(" + ")), key)] = line.strip()
    return declared, invalid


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
    mate: str | None = None  # partenaire, adversaire ou zone assignés : partie du choix (décision de Fred, L138a)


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


@lru_cache(maxsize=None)
def scene_instants(seed: int) -> tuple[bytes, ...]:
    """Instants figés d'un match réel à graine fixée : scène, état de `random` et des flux."""
    players, holder = mini_match()
    seed_scene(seed)
    scene = Scene.full(players, holder=holder)
    frozen = []
    for _ in range(INSTANTS):
        run(scene, STEP_S)
        frozen.append(pickle.dumps((scene, random.getstate(), {k: s.getstate() for k, s in flux.STREAMS.items()})))
    return tuple(frozen)


@lru_cache(maxsize=None)
def instants(seeds: tuple[int, ...] = SCENE_SEEDS) -> tuple[bytes, ...]:
    """Instants figés des graines de scène `seeds`, mis bout à bout (un rang par instant de l'échantillon)."""
    return tuple(blob for seed in seeds for blob in scene_instants(seed))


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
    rendez_vous.update(scene.ball, scene.players, now)
    scene.defense.update(scene.players, scene.ball, scene.bloc, now, scene.situations.current)
    scene.ball.box_attack = select_box_attackers(scene.ball, scene.players, now)
    scene.ball.box_guard = select_box_guard(scene.ball, scene.players, now)
    player = scene.get(name)
    return think(player, scene.ball, scene.players, now / 60.0, scene.runs, scene.situations.perceived(player, now),
                 scene.bloc, scene.defense, scene.transition, scene.intentions.get(name), False)


PLACE_FUNCTIONS = ("reference", "target", "replacement")  # places que `bloc.Bloc` calcule pour un joueur


def _counted(method, function: str, name: str, calls: dict[str, int]):
    """`method`, qui compte ses appels pour le joueur `name` dans `calls[function]`."""
    def counting(self, player, *args, **kwargs):
        if player.name == name:
            calls[function] += 1
        return method(self, player, *args, **kwargs)
    return counting


def pinned_places(blob: bytes, name: str, changes: tuple[tuple[str, object], ...],
                  base: tuple[tuple[str, object], ...]) -> Intention | None:
    """Le rejeu `changes`, les places que `bloc.Bloc` calcule pour `name` (`PLACE_FUNCTIONS`) remplacées, appel par
    appel, par celles du rejeu `base` : la décision de sprinter, la branche suivie et la part de retour se recalculent
    sur ces places. Allure égale à celle de `base` : l'attribut n'agit sur l'allure que par la place (ticket
    v2-realisme/L138a, avis de Fred du 13/12/2026 : sonde qui gèle la cible et l'urgence obtenue)."""
    originals = {f: getattr(Bloc, f) for f in PLACE_FUNCTIONS}
    recorded: dict[str, list] = {f: [] for f in PLACE_FUNCTIONS}

    def record(function, original):
        def recording(self, player, *args, **kwargs):
            place = original(self, player, *args, **kwargs)
            if player.name == name:
                recorded[function].append(place)
            return place
        return recording

    def play(function, original):
        played = iter(recorded[function])

        def playing(self, player, *args, **kwargs):
            place = original(self, player, *args, **kwargs)
            return next(played, place) if player.name == name else place
        return playing

    try:
        counts = {}
        for wrap, changed in ((record, base), (play, changes)):
            calls = {f: 0 for f in PLACE_FUNCTIONS}
            for function, original in originals.items():
                setattr(Bloc, function, wrap(function, original))
                setattr(Bloc, function, _counted(getattr(Bloc, function), function, name, calls))
            intention = replay(blob, name, changed)
            for function, original in originals.items():
                setattr(Bloc, function, original)
            counts[wrap.__name__] = calls
        # réserve A3 de l'expert : places rejouées appel par appel ; un nombre d'appels différent rendrait l'association
        # incertaine, la sonde ne conclut alors pas (l'allure est comptée comme un effet)
        return intention if counts["record"] == counts["play"] else None
    finally:
        for function, original in originals.items():
            setattr(Bloc, function, original)


def _outcome(intention: Intention, direct: bool) -> Outcome:
    return Outcome(intention.role, intention.action,
                   (intention.target, intention.intensity, intention.target_velocity), direct, mate=intention.mate)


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
                        # Seconde sonde (L138a) : places du profil bas rejouées dans le profil haut, l'urgence, la
                        # branche et la part de retour recalculées sur elles ; l'allure revenue au profil bas suit la
                        # place, rien d'autre.
                        changes = ((attribute, _value(attribute, True)),)
                        probes = (replay(shifted(blob, name, high.values[0] - low.values[0]), name, changes),
                                  pinned_places(blob, name, changes, ((attribute, _value(attribute, False)),)))
                        pair["high"] = replace(high, pace_follows_target=any(
                            probe is not None and math.isclose(probe.intensity, low.values[1], abs_tol=1e-9)
                            for probe in probes))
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
    # qui il marque, quelle zone il prend : un choix, tranché au temps d'arrivée (décision de Fred, niveau 1, L138a)
    if (low.role, low.action, low.mate) != (high.role, high.action, high.mate):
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


class _Inconclusive(Exception):
    """La sonde ne conclut pas : tirage sans joueur dans les cadres d'appel (règle prudente, rejeu brut)."""


def _draw_owner():
    """Qui consomme ce tirage : (fichier:ligne, fonction, joueurs) du premier cadre de `v2engine/` (hors `flux`) dont les
    variables locales contiennent un joueur ; None s'il n'y en a aucun."""
    from v2engine.movement import PlayerState
    frame = sys._getframe(2)
    while frame is not None:
        path = frame.f_code.co_filename.replace("\\", "/")
        if "/v2engine/" in path and not path.endswith("/flux.py"):
            names = tuple(v.name for v in frame.f_locals.values() if isinstance(v, PlayerState))
            if names:
                return path.rsplit("/", 1)[1], frame.f_lineno, frame.f_code.co_name, names
        frame = frame.f_back
    return None


class _Probe:
    """Sondes de méthode du `confirmed` (ticket v2-realisme/L53b2, DEC-067), sur les seuls cas candidats.
    M1 : chaque tirage des flux (`flux.STREAMS`) est rangé, au profil 11/11, sous (flux, consommateur) ; aux autres
    profils, chaque consommateur reçoit ses valeurs dans l'ordre : un attribut qui ne
    change que le nombre de tirages pris par d'autres joueurs ne déplace plus la grandeur du joueur suivi. Un consommateur
    qui demande plus de valeurs qu'au profil 11/11 reçoit les siennes, tirées de sha256(jeu, flux, consommateur, rang)
    (`own` les compte ; ticket methode/ATT-02d, dette D-85). `gauss` est servi en un appel, par son écart réduit : la
    seconde valeur que le générateur garde ne passe plus d'un joueur à l'autre.
    M2 : les notes des contextes du registre qui contiennent les deux attributs sont figées, pour le joueur suivi, à leur
    valeur du profil 11/11 : seul reste ce que chaque attribut fait hors de la combinaison déclarée."""

    def __init__(self, name: str, shared: set[str], pair: tuple[str, str], game: int = 0):
        self.name, self.shared, self.pair, self.game = name, shared, pair, game
        self.mode = "record"
        self.own = 0
        self.neighbours = False  # valeur propre dont seul un voisin des cadres d'appel a changé ?
        self.inside_gauss = False
        self.draws: dict[tuple, list] = {}
        self.cursor: dict = {}
        self.originals: list[tuple[object, str, object]] = []

    def install(self) -> None:
        for stream, rng in flux.STREAMS.items():
            for method in ("random", "getrandbits", "gauss"):
                original = getattr(type(rng), method).__get__(rng)
                self.originals.append((rng, method, None))
                setattr(rng, method, self._served(stream, method, original))
        original = contextes.contextual_rating
        for module in _engine_modules():
            if getattr(module, "contextual_rating", None) is original:
                self.originals.append((module, "contextual_rating", original))
                module.contextual_rating = self._noted(original)

    def uninstall(self) -> None:
        for owner, attribute, original in reversed(self.originals):
            if original is None:
                delattr(owner, attribute)  # méthode d'instance posée par `install` : la classe reprend la main
            else:
                setattr(owner, attribute, original)
        self.originals.clear()

    def start(self, mode: str) -> None:
        self.mode = mode
        self.cursor = {}

    def _next(self, key: tuple, live):
        if self.mode == "record":
            value = live()
            self.draws.setdefault(key, []).append(value)
            return value
        values = self.draws.get(key, [])
        rank = self.cursor.get(key, 0)
        self.cursor[key] = rank + 1
        if rank < len(values):
            return values[rank]
        self.own += 1
        stream, method, args, owner = key
        # clé d'attribution : tous les joueurs du cadre, voisins compris (avis de Fred, ATT-02d, point d)
        self.neighbours |= any(k[:2] == key[:2] and k[3][:3] == owner[:3] and set(k[3][3]) & set(owner[3])
                               for k in self.draws if k[3] != owner)
        seed = hashlib.sha256(repr((self.game, stream, method, owner, rank)).encode()).digest()
        return getattr(random.Random(int.from_bytes(seed[:8], "big")), method)(*args)

    def _served(self, stream: str, method: str, original):
        def standard():
            self.inside_gauss = True  # `Random.gauss` appelle `random` : ces appels internes ne sont pas des tirages
            try:
                return original(0.0, 1.0)
            finally:
                self.inside_gauss = False

        def served(*args):
            if self.inside_gauss:
                return original(*args)
            owner = _draw_owner()
            if owner is None:
                raise _Inconclusive((stream, "tirage sans joueur"))
            if method == "gauss":  # écart réduit : la moyenne et l'écart-type restent ceux de l'appel
                mean, sigma = args
                return mean + self._next((stream, method, (0.0, 1.0), owner), standard) * sigma
            return self._next((stream, method, args, owner), lambda: original(*args))
        return served

    def _noted(self, original):
        def noted(player, contexte, *args, **kwargs):
            label = contexte if isinstance(contexte, str) else contexte.nom
            if player.name == self.name and label in self.shared:
                for attribute in self.pair:
                    player = _with([player], self.name, attribute, _value(attribute, False))[0]
            return original(player, contexte, *args, **kwargs)
        return noted


PROBE_GAMES = 20  # jeux de valeurs propres rejoués quand une valeur manque au profil 11/11 (réglage du contrôle)
SEVERITY = ("écarté", "conditionnel", "confirmé")
PROBE_STATS = {"sondés": 0, "inconcluants": 0, "valeurs propres": 0}  # rapport du contrôle (sans seuil)


def _probed(blob: bytes, name: str, a: str, b: str, field: str, game: int = 0) -> tuple[dict | None, _Probe]:
    """(`cumulated` sous les sondes M1 et M2, ou None si la sonde ne conclut pas ; la sonde, pour ses compteurs)."""
    index = CONTINUOUS.index(field)
    shared = {c.nom for c in contextes.CONTEXTES.values() if {a, b} <= {attribute for attribute, _ in c.poids}}
    probe = _Probe(name, shared, (a, b), game)
    probe.install()
    try:
        effect = {}
        for ha, hb in ((False, False), (True, False), (False, True), (True, True)):
            probe.start("record" if (ha, hb) == (False, False) else "serve")
            effect[(ha, hb)] = _outcome(replay(blob, name, ((a, _value(a, ha)), (b, _value(b, hb)))), False).values[index]
        return effect, probe
    except _Inconclusive:
        return None, probe
    finally:
        probe.uninstall()


def probed_cumulated(blob: bytes, name: str, a: str, b: str, field: str):
    """`cumulated` sous les sondes M1 et M2 (DEC-067) ; None si la sonde ne conclut pas."""
    return _probed(blob, name, a, b, field)[0]


def probed_games(blob: bytes, name: str, a: str, b: str, field: str) -> list[str]:
    """Classement jeu par jeu sous les sondes ; vide si elles ne concluent pas. Un seul jeu si le profil 11/11 fournit
    toutes les valeurs ; `PROBE_GAMES` sinon, où seules les valeurs manquantes changent (un effet présent dans moins de
    14 % des jeux environ peut encore échapper à 20 jeux)."""
    effect, probe = _probed(blob, name, a, b, field)
    if effect is None:
        return []
    games = [classify(effect, True)]
    if probe.own:
        others = [_probed(blob, name, a, b, field, game)[0] for game in range(1, PROBE_GAMES)]
        if None in others:
            return []
        games += [classify(other, True) for other in others]
    return games


def probed_verdict(blob: bytes, name: str, a: str, b: str, field: str) -> str | None:
    """Le plus sévère des jeux de `probed_games` ; None si la sonde ne conclut pas."""
    games = probed_games(blob, name, a, b, field)
    PROBE_STATS["valeurs propres"] += len(games) > 1
    return max(games, key=SEVERITY.index) if games else None


def classify(effect: dict, probed: bool) -> str:
    """« confirmé » : chacun des deux attributs, seul à 99, change la grandeur depuis le profil 11/11 (règle de la paire,
    L138). Sinon « conditionnel » (information sans échec). Sous les sondes (DEC-067), au sens de DEC-039 : conditionnel
    seulement si l'un n'agit que quand l'autre est à 99 ; sinon « écarté » (l'un des deux n'agit ni seul ni avec l'autre :
    ni échec, ni emploi d'une ligne déclarée). Le rejeu brut garde l'ancienne règle (tout ce qui n'est pas confirmé)."""
    base, a_only, b_only, both = (effect[k] for k in ((False, False), (True, False), (False, True), (True, True)))
    a_alone, b_alone = a_only != base, b_only != base
    if a_alone and b_alone:
        return "confirmé"
    if not probed or (not a_alone and both != b_only) or (not b_alone and both != a_only):
        return "conditionnel"
    return "écarté"


def confirmed(pairs: dict, frozen: tuple[bytes, ...]) -> tuple[dict, dict]:
    """Règle de la paire (avis de Fred, L138) : depuis le profil 11/11, chacun des deux attributs, seul à 99, change la
    grandeur. Rend (paires confirmées, interactions conditionnelles : l'un n'agit que si l'autre est à 99, information
    sans échec). Profils rejoués sous les sondes de méthode (`probed_cumulated`, ticket L53b2, DEC-067) ; une sonde qui
    ne conclut pas laisse le rejeu brut (`cumulated`), la paire reste suspecte."""
    kept: dict[frozenset[str], list] = {}
    conditional: dict[frozenset[str], list] = {}
    for key, cases in pairs.items():
        a, b = sorted(key)
        for case in cases:
            index, name, _, field = case
            verdict = probed_verdict(frozen[index], name, a, b, field)
            PROBE_STATS["sondés"] += 1
            if verdict is None:
                PROBE_STATS["inconcluants"] += 1
                verdict = classify(cumulated(frozen[index], name, a, b, field), False)
            if verdict != "écarté":
                (kept if verdict == "confirmé" else conditional).setdefault(key, []).append(case)
    return kept, conditional


@lru_cache(maxsize=None)
def engine_effects(seeds: tuple[int, ...] = SCENE_SEEDS) -> dict:
    return effects(attributes_to_test(), instants(seeds))


@lru_cache(maxsize=None)
def engine_pairs(seeds: tuple[int, ...] = SCENE_SEEDS) -> tuple[dict, dict]:
    return confirmed(double_counts(engine_effects(seeds)), instants(seeds))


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


# Second joueur d'une résolution (dette D-149, ticket format-court/1.02) : le porteur face au tacleur, le défenseur face au
# dribbleur, le gardien face au tireur, le receveur d'une passe. Ses notes varient, celles du premier joueur restent.
SHOT_FROM_M = (14.0, 4.0)  # tireur mis à cette place (profondeur, écart à l'axe) pour lire les notes du gardien


def second_player_functions() -> list[tuple[str, str, list[tuple[str, str]], str, str]]:
    """(module, fonction, paramètres sans défaut du reste, nom du premier joueur, nom du second) : mêmes fonctions que
    `resolution_functions`, une entrée par autre joueur nommé en paramètre (gardien par défaut compris)."""
    found = []
    for path in sorted(ENGINE.glob("*.py")):
        for node in ast.parse(path.read_text(encoding="utf-8")).body:
            if not isinstance(node, ast.FunctionDef) or node.name.startswith("_") or not node.args.args:
                continue
            params = [(a.arg, ast.unparse(a.annotation) if a.annotation else "") for a in node.args.args]
            if params[0][1] not in ("PlayerState", "PlayerState | None") or ast.unparse(node.returns or ast.Constant(0)) not in RETURNS:
                continue
            required = params[1:len(params) - len(node.args.defaults)]
            for name, annotation in params[1:]:
                if annotation in ("PlayerState", "PlayerState | None"):
                    found.append((path.stem, node.name, [p for p in required if p[0] != name], params[0][0], name))
    return found


def _second_calls(functions, subject, scene) -> list[tuple[str, object, list]]:
    """Appels où `subject` est le second joueur ; le premier est son partenaire (passe, appel) ou son adversaire le plus
    proche ; un gardien fait face à un tireur placé à `SHOT_FROM_M`. Les autres arguments sont ceux du premier joueur."""
    from v2engine.geometry import Vec2
    calls = []
    for module, name, function, params, first_name, second in functions:
        keeper = second == "keeper"
        if keeper and subject.poste != "GK":
            continue
        mate = first_name in ("passer", "runner")
        first = min((p for p in scene.players if p is not subject and p.poste != "GK" and (p.team == subject.team) == mate),
                    key=lambda p: p.position.distance_to(subject.position))
        players = scene.players
        if keeper:
            depth, side = SHOT_FROM_M
            placed = replace(first, position=Vec2(depth if subject.team == "home" else 105.0 - depth, 34.0 + side))
            players = [placed if p is first else p for p in players]
            first = placed
        arguments = _arguments(params, first, players, scene.ball.position)
        if arguments is not None:
            named = {key: value for (key, _), value in zip(params, arguments)}

            def call(player, _function=function, _first=first, _named=named, _second=second):
                return _function(_first, **_named, **{_second: player})
            calls.append((f"{module}.{name}:{second}", call, []))
    return calls


def resolution_effects(attributes: list[str], frozen: tuple[bytes, ...], second: bool = False) -> dict:
    """(instant, joueur, attribut) -> {"low", "high"} : sorties des fonctions de résolution à 11 et à 99 (Outcome dont
    `values` est le tuple des sorties ; rôle et action vides). `second` : le joueur suivi est le second de la fonction, et
    la grandeur s'écrit `module.fonction:paramètre`."""
    import importlib
    functions = [(f"{m}.{f}", getattr(importlib.import_module(f"v2engine.{m}"), f), params)
                 for m, f, params in resolution_functions()]
    seconds = [(m, f, getattr(importlib.import_module(f"v2engine.{m}"), f), params, first, other)
               for m, f, params, first, other in second_player_functions()] if second else []
    log = _ReadLog()
    log.install()
    try:
        found = {}
        step = max(1, len(frozen) // RESOLUTION_INSTANTS)
        for index in range(0, len(frozen), step)[:RESOLUTION_INSTANTS]:
            scene = pickle.loads(frozen[index])[0]
            for subject in scene.players:
                calls = _second_calls(seconds, subject, scene)
                for label, function, params in () if second else functions:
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


@lru_cache(maxsize=None)
def engine_resolution_effects(seeds: tuple[int, ...] = SCENE_SEEDS) -> dict:
    return resolution_effects(attributes_to_test(), instants(seeds))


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


def r3_check(frozen: tuple[bytes, ...], modulator: str = "Composure", functions=None,
             found: dict | None = None) -> tuple[set[str], list[str]]:
    """Règle R3 sur les fonctions de résolution où le modulateur change la sortie avec une autre note, aux instants
    figés : rejouées sans pression (`_arguments(calm=True)`). Rend (sorties où il ne change rien sans pression, sorties
    en défaut : il agit sans pression, ou l'appel sans pression ne se fait pas). `found` : effets de résolution du même
    échantillon que `frozen` (par défaut, ceux de l'échantillon courant)."""
    import importlib
    if functions is None:
        functions = [(f"{m}.{f}", getattr(importlib.import_module(f"v2engine.{m}"), f), params)
                     for m, f, params in resolution_functions()]
    # Sorties où le modulateur change la valeur avec une autre note du même joueur (une paire) ; une fonction qui ne
    # calcule que son facteur (`possession.composure_factor`) n'en est pas une : la pression s'y applique ailleurs.
    movers: dict[tuple[int, str, str], set[str]] = {}
    for (index, name, attribute), pair in (engine_resolution_effects() if found is None else found).items():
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


@lru_cache(maxsize=None)
def engine_r3(seeds: tuple[int, ...] = SCENE_SEEDS) -> tuple[set[str], list[str]]:
    return r3_check(instants(seeds), found=engine_resolution_effects(seeds))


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


def second_player_rows(text: str) -> dict[str, tuple[set[str], str]]:
    """Table « Second joueur d'un duel » de la carte : grandeur -> (notes déclarées, décision)."""
    section = text.split("\n### Second joueur d'un duel", 1)[1].split("\n### ", 1)[0]
    rows = {}
    for line in section.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("| `"):
            assert len(cells) == 4 and cells[0].strip("`") not in rows, line
            rows[cells[0].strip("`")] = ({a.strip() for a in cells[1].split(",")}, cells[3])
    return rows


def second_player_notes(found: dict) -> dict[str, set[str]]:
    """Grandeur `module.fonction:paramètre` -> notes du second joueur qui la changent à plusieurs, pour un même joueur."""
    notes: dict[str, set[str]] = {}
    for pair, cases in resolution_double_counts(found).items():
        for case in cases:
            notes.setdefault(resolution_quantity(case), set()).update(pair)
    return notes


def _second_player_gaps(seeds: tuple[int, ...]) -> tuple[dict, dict]:
    """(notes trouvées hors de la table, notes de la table qui n'agissent plus)."""
    found: dict[str, set[str]] = {}
    for seed in seeds:  # graine par graine : `RESOLUTION_INSTANTS` instants de chacune, pas de toutes ensemble
        for quantity, notes in second_player_notes(resolution_effects(attributes_to_test(), instants((seed,)), second=True)).items():
            found.setdefault(quantity, set()).update(notes)
    rows = {quantity: notes for quantity, (notes, _) in second_player_rows(CARTE.read_text(encoding="utf-8")).items()}
    return ({q: n - rows.get(q, set()) for q, n in found.items() if n - rows.get(q, set())},
            {q: n - found.get(q, set()) for q, n in rows.items() if n - found.get(q, set())})


def test_notes_du_second_joueur_d_un_duel_declarees():
    """D-149 : les notes du second joueur (défenseur, porteur, gardien, receveur) qui changent ensemble une même sortie
    sont exactement celles de la table de la carte."""
    # quatre matchs de plus (graines 4 à 7, `format-court/1.04` et `1.05`) : trop peu d'instants des premiers ont un défenseur sur la ligne du tir
    undeclared, unused = _second_player_gaps(tuple(range(8)))
    assert not undeclared and not unused, f"hors de la table : {undeclared} ; n'agissent plus : {unused}"


@pytest.mark.integration
def test_integration_notes_du_second_joueur_sur_32_graines():
    undeclared, unused = _second_player_gaps(INTEGRATION_SEEDS)
    assert not undeclared and not unused, f"hors de la table : {undeclared} ; n'agissent plus : {unused}"


def test_note_ajoutee_au_second_joueur_detectee(monkeypatch):
    """Cas négatif : Strength du porteur, seule au tacle, rejointe par Balance (ancien défaut A3) : la paire est vue."""
    from v2engine import duel
    original = duel.tackle_success_probability
    monkeypatch.setattr(duel, "tackle_success_probability",
                        lambda tackler, holder: original(tackler, holder) * (1.0 - duel.effective_rating(holder, "Balance") / 1000.0))
    found = second_player_notes(resolution_effects(["Balance", "Strength"], instants(SCENE_SEEDS[:1]), second=True))
    assert found.get("duel.tackle_success_probability:holder") == {"Balance", "Strength"}


def test_les_acceptations_servent_encore():
    """Une acceptation de lecture devenue inutile fait échouer (l'usage des paires se contrôle sur les 32 graines)."""
    gaps = set(undeclared_reads(engine_reads(), CARTE.read_text(encoding="utf-8")))
    assert set(ACCEPTED_READS) <= gaps


def unused_declarations(seeds: tuple[int, ...]) -> list[str]:
    """Acceptations provisoires et lignes de la table qu'aucun cas de l'échantillon `seeds` n'emploie. Une interaction
    conditionnelle (l'un n'agit que si l'autre est à 99) emploie la ligne : le mécanisme déclaré existe encore."""
    kept, conditional = engine_pairs(seeds)
    used = used_declarations(kept, think_quantity) | used_declarations(conditional, think_quantity) | used_declarations(
        resolution_double_counts(engine_resolution_effects(seeds), engine_r3(seeds)[0]), resolution_quantity)
    declared = _declared()
    unused = [f"acceptation : {' + '.join(sorted(k))} : {q}" for k, q in sorted(
        set(ACCEPTED_PAIRS) - used, key=lambda kq: (sorted(kq[0]), kq[1]))]
    # ligne permanente rare (DEC-037) : employée par sa scène dédiée si l'échantillon ne la tire pas ; une acceptation
    # provisoire, elle, n'a pas de scène et échoue toujours
    used |= {key for key in RARE_SCENES if key in declared and key not in used and rare_scene_used(key)}
    return unused + sorted(set(declared.values()) - {declared[key] for key in used if key in declared})


# --- Lignes rares : preuve par une scène dédiée (ticket v2-realisme/L138d, DEC-037) ---------------------------------
# Une ligne permanente de la table « Paires déclarées » que le hasard des graines 0 à 31 ne tire pas (mécanisme rare par
# construction) est employée si une scène construite, déterministe, la montre : rejeu 99 contre 11 des deux attributs,
# paire confirmée sur la grandeur et l'action déclarées. Chaque scène a son cas négatif : l'attribut neutralisé dans les
# modules de son mécanisme, la scène ne montre plus la paire (mutation). Aucune acceptation provisoire n'entre ici.

def _retreat_after_loss(midfielder_x: float, holder_x: float, holder_vx: float, after_loss_s: float) -> bytes:
    """Perte du ballon : le milieu « M » est devant le ballon, le porteur adverse « P » repart vers le but de « M ».
    Instant figé `after_loss_s` après la perte, sans lecture de la menace pour « M » (`ball.threat_reads`) : son
    premier pas d'épisode, le seul où Decisions agit (erreur de jugement tirée une fois, `defense.retreat_urgent`)."""
    home = [player("GK", poste="GK", x=4, y=34), player("DC1", x=25, y=28), player("DC2", x=25, y=40),
            player("M", x=midfielder_x, y=34), player("H", x=holder_x, y=30)]
    away = [player("P", team="away", x=holder_x, y=34), player("A9", team="away", x=35, y=34),
            player("AGK", team="away", poste="GK", x=100, y=34)]
    seed_scene(0)
    scene = Scene.full(home + away, holder="H")
    run(scene, 1.0)
    scene.ball.holder, scene.ball.position = "P", scene.get("P").position  # perte : le ballon passe à « P »
    scene.players = [replace(p, velocity=Vec2(holder_vx, 0.0)) if p.name == "P" else p for p in scene.players]
    run(scene, after_loss_s)
    scene.ball.threat_reads.pop("M", None)
    return pickle.dumps((scene, random.getstate(), {k: s.getstate() for k, s in flux.STREAMS.items()}))


def _cross_to_receiver(top_m: float) -> bytes:
    """Centre en l'air vers le receveur « R » (ticket v2-realisme/L163, demande M2 de Fred) : ballon au sommet de sa
    trajectoire (`top_m`, vitesse verticale nulle), coup de pied arrêté dans la surface (`set_piece_cross` : il le joue
    de la tête, `anticipation.receiving_point`). Le premier point du vol sous son plafond (taille + détente,
    `portee.player_ceiling_m`) où il est à temps se déplace avec l'une et l'autre."""
    home = [player("GK", poste="GK", x=4, y=34), player("DC1", x=25, y=28), player("C", x=60, y=34, poste="MC"),
            player("R", x=76.0, y=34, poste="BU")]
    away = [player("D1", team="away", x=70, y=20), player("AGK", team="away", poste="GK", x=100, y=34)]
    seed_scene(0)
    scene = Scene.full(home + away, holder="C")
    run(scene, 1.0)
    ball = scene.ball
    ball.holder, ball.position, ball.velocity, ball.receiver = None, scene.get("C").position, Vec2(15.0, 0.0), "R"
    ball.last_pass_team, ball.last_toucher, ball.set_piece_cross = "home", "C", True
    ball.z, ball.vz, ball.landed = top_m, 0.0, False
    # « R » arrêté (ticket v2-realisme/L164c2) : lancé de côté, il compte désormais son freinage et n'est plus à temps nulle part
    scene.players = [replace(p, velocity=Vec2(0.0, 0.0)) if p.name == "R" else p for p in scene.players]
    return pickle.dumps((scene, random.getstate(), {k: s.getstate() for k, s in flux.STREAMS.items()}))


def _pass_to_a_receiver_running_away(run_mps: float, ball_mps: float, rival: tuple[float, float] = (66.0, 38.0)) -> bytes:
    """Passe au sol vers le receveur « R », lancé à contresens (il s'éloigne du ballon, ticket v2-realisme/L164c2) : il
    freine (Agility), relance (Acceleration) et court (Pace) avant de rejoindre le ballon ; le point où il le rejoint
    (`anticipation.receiving_point`, temps d'arrivée commun) se déplace avec chacun."""
    home = [player("GK", poste="GK", x=4, y=34), player("DC1", x=25, y=28), player("C", x=40, y=34, poste="MC"),
            player("R", x=62.0, y=34, poste="BU")]
    # « D1 » assez près pour le gêner : libre, il laisserait venir le ballon sans courir (`format-court/03a`)
    away = [player("D1", team="away", x=rival[0], y=rival[1]), player("AGK", team="away", poste="GK", x=100, y=34)]
    seed_scene(0)
    scene = Scene.full(home + away, holder="C")
    run(scene, 1.0)
    ball, receiver = scene.ball, scene.get("R")
    ball.holder, ball.position, ball.receiver = None, scene.get("C").position, "R"
    towards = (receiver.position - ball.position).normalized()
    ball.velocity, ball.last_pass_team, ball.last_toucher = towards * ball_mps, "home", "C"
    scene.players = [replace(p, velocity=towards * run_mps) if p.name == "R" else p for p in scene.players]
    return pickle.dumps((scene, random.getstate(), {k: s.getstate() for k, s in flux.STREAMS.items()}))


def _loose_touch(gap_m: float, away_mps: float) -> bytes:
    """Ballon poussé à 6 m devant le porteur adverse « P », arrêté face au but ; le presseur « D », à `gap_m` du ballon, court
    à contresens (ticket v2-realisme/L206). Il freine (Agility), relance (Acceleration) et court (Pace) : arrivé avant
    « P », il ne garde plus la marge que lui donne son délai de réaction (Anticipation, `defense.standoff_margin_m`)."""
    home = [player("GK", poste="GK", x=4, y=34), player("D", x=46.0 - gap_m, y=34)]
    away = [player("P", team="away", x=52.0, y=34), player("AGK", team="away", poste="GK", x=100, y=34)]
    scene = Scene.full(home + away, holder="P")
    scene.ball.position = Vec2(46.0, 34.0)
    scene.players = [replace(p, velocity=Vec2(-away_mps, 0.0)) if p.name == "D" else replace(p, facing=Vec2(-1.0, 0.0))
                     if p.name == "P" else p for p in scene.players]
    return pickle.dumps((scene, random.getstate(), {k: s.getstate() for k, s in flux.STREAMS.items()}))


_LANE_SCENE = (  # défense placée, configuration d'un instant réel (ticket v2-realisme/L186, instant 73 des graines 0 à 3,
    # relevée sur le moteur du correctif retiré, archivé L186-correctif-retire.patch ; paire déjà vue au L138a, graines 32 à 63)
    ("home", "MC", "H1", 47.18, 33.81, -5.50, -1.09), ("home", "MOC", "H2", 49.31, 31.88, -3.74, 1.00),
    ("home", "BU", "H3", 70.94, 31.45, 1.24, 0.60), ("home", "DC", "H4", 37.67, 33.79, 2.17, 0.19),
    ("home", "GK", "HGK", 16.20, 33.95, 0.0, 0.0), ("home", "AG", "H6", 45.46, 32.83, -3.38, 0.0),
    ("home", "DC", "H7", 37.74, 17.05, 1.09, 0.19), ("home", "DC", "H8", 38.56, 50.57, 2.14, 1.52),
    ("home", "RB", "H9", 42.24, 49.30, 0.42, 0.33), ("home", "MDC", "M", 45.70, 25.45, 1.44, -0.35),
    ("home", "LB", "H11", 40.40, 12.63, 1.65, 0.76),
    ("away", "GK", "AGK", 90.25, 33.63, 0.0, 0.0), ("away", "MDC", "A1", 53.53, 41.86, -3.62, 0.85),
    ("away", "DC", "A2", 63.28, 34.77, -1.54, 0.15), ("away", "MC", "A3", 53.31, 26.97, -3.44, -0.82),
    ("away", "AG", "A4", 36.39, 57.00, -1.91, 0.0), ("away", "MOC", "P", 48.61, 33.22, -3.25, 0.33),
    ("away", "RB", "A6", 53.20, 7.03, -1.57, 0.13), ("away", "BU", "A7", 38.05, 39.04, 2.74, 2.33),
    ("away", "DC", "A8", 63.33, 52.00, -1.96, 0.17), ("away", "DC", "A9", 64.11, 17.51, -1.43, 0.15),
    ("away", "AD", "A10", 47.85, 11.28, -2.32, 2.31))


def _lane_read_on_reception(seed: int = 24, run_s: float = 0.5) -> bytes:
    """Défense placée de l'équipe de « M » (milieu défensif) ; « A3 » a le ballon, puis « P » le reçoit : au pas figé,
    chaque défenseur relit sa ligne de passe vers les partenaires de « P » (un tirage par défenseur, porteur et receveur,
    `bloc._update_lanes`) ; la ligne de « M » passe près de sa place, le bloc bouge (retard `bloc.line_lag_s`). Graine 24
    depuis le `format-court/1.13` (9 avant : la place de « M » est plus basse, il n'y lit plus cette ligne ; seule de 0 à 59 à montrer la ligne lue et la paire)."""
    players = [replace(player(name, team=team, x=x, y=y, poste=poste), velocity=Vec2(vx, vy))
               for team, poste, name, x, y, vx, vy in _LANE_SCENE]
    seed_scene(seed)
    scene = Scene.full(players, holder="A3")
    run(scene, run_s)
    scene.ball.holder, scene.ball.position = "P", scene.get("P").position  # passe reçue par « P » : lignes relues
    return pickle.dumps((scene, random.getstate(), {k: s.getstate() for k, s in flux.STREAMS.items()}))


_DEPTH_SCENE = (  # défense placée, porteur libre loin du couvreur, personne au-delà de la ligne (instant réel simplifié,
    # graine de scène 24, instant 14 du contrôle complet, ticket v2-realisme/L54a)
    ("home", "GK", "HGK", 11.0, 34.0), ("home", "LB", "H2", 47.0, 10.0), ("home", "DC", "H3", 29.0, 17.0),
    ("home", "DC", "H4", 30.0, 39.0), ("home", "RB", "P", 37.0, 60.0), ("home", "MDC", "H6", 39.0, 32.0),
    ("home", "MC", "A3", 41.0, 44.0), ("home", "MOC", "H8", 54.0, 39.0), ("home", "AG", "H9", 57.0, 24.0),
    ("home", "AD", "H10", 56.0, 55.0), ("home", "BU", "H11", 65.0, 41.0),
    ("away", "GK", "AGK", 90.0, 34.0), ("away", "RB", "R", 62.0, 14.0), ("away", "DC", "A3b", 62.0, 28.0),
    ("away", "DC", "A4", 62.0, 41.0), ("away", "LB", "A5", 62.0, 54.0), ("away", "MDC", "A6", 55.0, 34.0),
    ("away", "MC", "A7", 53.0, 26.0), ("away", "MC", "A8", 53.0, 45.0), ("away", "AG", "A9", 44.0, 50.0),
    ("away", "AD", "A10", 44.0, 18.0), ("away", "BU", "A11", 36.0, 38.0))


def _depth_cover_in_a_slow_line(seed: int = 1, run_s: float = 0.5, notes_r: dict | None = None) -> bytes:
    """« R », défenseur le plus loin du ballon, est le couvreur désigné : « P » vient de recevoir le ballon, sans pression ;
    au pas figé, « R » lit la profondeur ou non (un tirage par couvreur et porteur, recul de `bloc.DEPTH_DROP_M`), et la
    hauteur de la ligne lit la vitesse de son défenseur le plus lent. `notes_r` : notes de « R » (par défaut, Teamwork 99)."""
    # attaquant rapide ; « R » suit la ligne sans retard, sauf `notes_r`
    notes = {"H11": {"Pace": 90}, "R": {"Teamwork": 99} if notes_r is None else notes_r}
    players = [player(name, team=team, x=x, y=y, poste=poste, **notes.get(name, {}))
               for team, poste, name, x, y in _DEPTH_SCENE]
    seed_scene(seed)
    scene = Scene.full(players, holder="A3")
    run(scene, run_s)
    scene.ball.holder, scene.ball.position = "P", scene.get("P").position  # passe reçue par « P »
    return pickle.dumps((scene, random.getstate(), {k: s.getstate() for k, s in flux.STREAMS.items()}))


# (paire, grandeur) -> (scène, modules du mécanisme par attribut, pour la mutation). Ligne de la carte : Decisions +
# Work Rate, allure de « se replier » (Q4 du `L138a`) : Decisions juge la menace (`decision.perception_error`, lu par
# `defense.retreat_urgent`), Work Rate l'allure (`defense.retreat_intensity`, marge d'urgence). Depuis le `L138b`
# (DEC-035), interaction conditionnelle : à Work Rate 11, l'allure est au plancher commun des deux courbes (0,55),
# que Decisions décide le sprint ou non (DEC-039).
RARE_SCENES = {
    (frozenset({"Decisions", "Work Rate"}), "think.allure@se replier"):
        (lambda: _retreat_after_loss(78.0, 58.0, -3.0, 1.0),  # recalée au format-court/03a (vue de 74 à 82 m, 55 à 60 m)
         {"Decisions": ("decision",), "Work Rate": ("defense",)}),
    # Même paire, allure de « se replacer » (Q4 du `L138a`) : même jugement de la menace, allure du replacement
    # (`defense.replacement_intensity`). Non tirée par les graines 0 à 31 au rejeu de la porte 2 (ticket v2-realisme/L54a,
    # moteur du `L195`), vue sur les graines 81 et 119 ; réglages de la scène trouvés après le cas : existence seulement. Les deux scènes sont
    # recalées au `L206` (2 et 3 m, contrôle plus court : la seconde d'avant la perte ne se joue plus pareil).
    (frozenset({"Decisions", "Work Rate"}), "think.allure@se replacer"):
        (lambda: _retreat_after_loss(88.0, 54.0, -3.0, 0.6),  # recalée au format-court/03a, puis au 03b
         {"Decisions": ("decision",), "Work Rate": ("defense",)}),
    # Ligne Jumping Reach + Taille, cible de « venir au ballon » (Q5 du `L138a`) : rare depuis le `L163` (échantillon des
    # graines 0 à 31 régénéré par le moteur testé ; `anticipation.receiving_point` inchangé). Taille neutralisée : taille
    # médiane du poste (`portee.player_height_m`).
    (frozenset({"Jumping Reach", "Taille"}), "think.cible@venir au ballon"):
        (lambda: _cross_to_receiver(7.0),  # 5,6 m avant le `format-court/1.13` ; vue de 6,2 à 7,5 m
         {"Jumping Reach": ("portee",), "Taille": ("portee",)}),
    # Ligne Anticipation + Teamwork, cible de « tenir sa place » (ticket v2-realisme/L186, décision du propriétaire du
    # 20/12/2026) : Anticipation lit la ligne de passe (contexte `LIGNE_DE_PASSE`, lu par `contextes`), Teamwork le retard
    # à suivre la ligne (`bloc.line_lag_s`). Vue au `L138a` et au `L186`, rare dans l'échantillon (un tirage par lecture).
    (frozenset({"Anticipation", "Teamwork"}), "think.cible@tenir sa place"):
        (_lane_read_on_reception, {"Anticipation": ("contextes",), "Teamwork": ("bloc",)}),
    # Ligne Anticipation + Pace, cible de « se replacer » (ticket v2-realisme/L54a, décision du propriétaire du
    # 23/12/2026) : Anticipation lit la profondeur (contexte `COUVERTURE_DE_LA_PROFONDEUR`, lu par `contextes`), Pace la
    # hauteur de la ligne (défenseur le plus lent, `movement.reachable_speed_mps` lu par `bloc`). Un cas sur 32 graines.
    (frozenset({"Anticipation", "Pace"}), "think.cible@se replacer"):
        (_depth_cover_in_a_slow_line, {"Anticipation": ("contextes",), "Pace": ("bloc",)}),
    # Ligne Anticipation + Teamwork, cible de « se replacer » (ticket v2-realisme/L195, DEC-262, décision du propriétaire
    # du 24/12/2026) : même couverture de la profondeur, et Teamwork par le retard à suivre la ligne qui bouge
    # (`bloc.line_lag_s`). Même scène, Teamwork de « R » libre ; graine trouvée après le cas : existence seulement.
    (frozenset({"Anticipation", "Teamwork"}), "think.cible@se replacer"):
        (lambda: _depth_cover_in_a_slow_line(notes_r={}), {"Anticipation": ("contextes",), "Teamwork": ("bloc",)}),
    # Lignes Agility + Pace et Acceleration + Agility, cible de « venir au ballon » (ticket v2-realisme/L164c2, DEC-286,
    # décision du propriétaire du 25/12/2026) : le receveur lancé à contresens de sa passe freine, relance, puis court,
    # par le seul temps d'arrivée commun (`movement.time_to_reach_s`). Deux cas chacune sur 32 graines ; la paire
    # se voit de 3 à 6 m/s d'élan et de 9 à 13 m/s de ballon.
    (frozenset({"Agility", "Pace"}), "think.cible@venir au ballon"):
        (lambda: _pass_to_a_receiver_running_away(4.0, 11.0), {"Agility": ("movement",), "Pace": ("movement",)}),
    (frozenset({"Acceleration", "Agility"}), "think.cible@venir au ballon"):
        (lambda: _pass_to_a_receiver_running_away(4.0, 11.0), {"Agility": ("movement",), "Acceleration": ("movement",)}),
    # Lignes du presseur sur sa marge (`defense.standoff_margin_m`, ticket v2-realisme/L206, DEC-357 et DEC-358, décisions du
    # propriétaire du 30/12/2026) : lancé à contresens d'un ballon trop poussé, il l'atteint avant le porteur ou non. Un cas
    # chacune sur les graines 0 à 3, absentes du contrôle à 32 graines ; scène trouvée après le cas : existence seulement.
    # De 2 à 5 m/s d'élan, elle la montre sur une fenêtre de 0,25 à 0,75 m de distance au ballon.
    (frozenset({"Agility", "Pace"}), "defense.standoff_margin_m"):
        (lambda: _loose_touch(2.75, 3.0), {"Agility": ("movement",), "Pace": ("movement",)}),
    (frozenset({"Acceleration", "Agility"}), "defense.standoff_margin_m"):
        (lambda: _loose_touch(2.75, 3.0), {"Agility": ("movement",), "Acceleration": ("movement",)}),
    (frozenset({"Acceleration", "Anticipation"}), "defense.standoff_margin_m"):
        (lambda: _loose_touch(2.75, 3.0), {"Acceleration": ("movement",), "Anticipation": ("anticipation",)}),
    # Les trois lignes du presseur sur la place visée qui découle de cette marge (`defense.press_point`, `format-court/01`,
    # DEC-367, confirmées par le propriétaire le 31/12/2026) : un ou deux cas sur 32 graines à l'étape 1, aucun depuis la
    # personnalité (`format-court/02`), qui change les matchs tirés, pas le mécanisme. Scène trouvée après le cas :
    # existence seulement ; à 3 m/s d'élan, les trois se voient à 3 m du ballon, à 4 m/s à 1,75 m.
    (frozenset({"Acceleration", "Anticipation"}), "think.cible@presser"):
        (lambda: _loose_touch(3.0, 3.0), {"Acceleration": ("movement",), "Anticipation": ("anticipation",)}),
    (frozenset({"Aggression", "Agility"}), "think.cible@presser"):
        (lambda: _loose_touch(3.0, 3.0), {"Aggression": ("defense",), "Agility": ("movement",)}),
    (frozenset({"Agility", "Anticipation"}), "think.cible@presser"):
        (lambda: _loose_touch(3.0, 3.0), {"Agility": ("movement",), "Anticipation": ("anticipation",)}),
}


def test_anticipation_et_teamwork_gardent_chacun_leur_role_sur_la_place():
    """Décision du propriétaire du 20/12/2026 (L186) : pas de double comptage réciproque. Teamwork ne change pas la ligne
    de passe lue (`Bloc.lanes`) ; Anticipation, ligne de passe figée, ne change pas la place (`Bloc.target`) : son seul
    effet sur la cible passe par la ligne lue."""
    from v2engine import bloc
    blob = _lane_read_on_reception()
    name = "M"

    def lanes(changes):
        replay(blob, name, changes)
        return _LAST_BLOC[0].lanes.get(name)

    original_update = bloc.Bloc.update

    def keep(self, *args, **kwargs):
        _LAST_BLOC[0] = self
        return original_update(self, *args, **kwargs)

    _LAST_BLOC = [None]
    bloc.Bloc.update = keep
    try:
        assert lanes((("Teamwork", LOW),)) == lanes((("Teamwork", HIGH),))
        assert lanes((("Anticipation", LOW),)) != lanes((("Anticipation", HIGH),))  # la scène lit bien la ligne
        assert replay(blob, name, (("Teamwork", LOW),)).target != replay(blob, name, (("Teamwork", HIGH),)).target
    finally:
        bloc.Bloc.update = original_update
    frozen_read = bloc.lane_read_probability
    try:
        bloc.lane_read_probability = lambda p: frozen_read(with_attribute([p], "Anticipation", LOW, only=p.name)[0]) \
            if p.name == name else frozen_read(p)
        assert replay(blob, name, (("Anticipation", LOW),)).target == replay(blob, name, (("Anticipation", HIGH),)).target
    finally:
        bloc.lane_read_probability = frozen_read


@lru_cache(maxsize=None)
def rare_scene_used(key: tuple[frozenset[str], str]) -> bool:
    """La scène dédiée de la ligne `key` montre-t-elle la paire sur sa grandeur ? Même preuve que l'échantillon
    (`unused_declarations`, DEC-039) : paire confirmée (DEC-034) ou interaction conditionnelle. Sous mutation, la paire
    doit donc disparaître des deux ensembles."""
    build, _ = RARE_SCENES[key]
    frozen = (build(),)
    if not key[1].startswith("think."):  # sortie d'une fonction de résolution (ticket v2-realisme/L206)
        return key in used_declarations(resolution_double_counts(resolution_effects(sorted(key[0]), frozen)), resolution_quantity)
    kept, conditional = confirmed(double_counts(effects(sorted(key[0]), frozen)), frozen)
    return key in used_declarations(kept, think_quantity) | used_declarations(conditional, think_quantity)


def _neutralized(monkeypatch, attribute: str, modules: tuple[str, ...]) -> None:
    """Mutation : `attribute` lu à la note moyenne dans les modules de son mécanisme ; Taille, champ de la fiche : la
    taille médiane du poste (`neutral_height_m`) ; Pace et Acceleration, champs dédiés : la vitesse atteignable et la montée
    en vitesse à la note moyenne."""
    import importlib
    if attribute == "Taille":
        for name in modules:
            module = importlib.import_module(f"v2engine.{name}")
            monkeypatch.setattr(module, "player_height_m", lambda p, _m=module: _m.neutral_height_m(p.poste))
        return
    if attribute == "Pace":  # champ dédié, lu par la vitesse atteignable
        for name in modules:
            module = importlib.import_module(f"v2engine.{name}")
            monkeypatch.setattr(module, "reachable_speed_mps",
                                lambda p, _f=module.reachable_speed_mps: _f(replace(p, pace=55.0)))
        return
    if attribute == "Acceleration":  # champ dédié, lu par la montée en vitesse
        for name in modules:
            module = importlib.import_module(f"v2engine.{name}")
            monkeypatch.setattr(module, "accel_tau_s", lambda rating, _f=module.accel_tau_s: _f(55.0))
        return
    for name in modules:
        module = importlib.import_module(f"v2engine.{name}")
        original = module.effective_rating

        def neutral(player, wanted, context=None, _original=original):
            return 55.0 if wanted == attribute else _original(player, wanted, context)
        monkeypatch.setattr(module, "effective_rating", neutral)


def _report(pairs: dict) -> str:
    return "\n".join(f"{' + '.join(sorted(k))} : {len(v)} cas, par ex. {v[0]}"
                     for k, v in sorted(pairs.items(), key=lambda kv: sorted(kv[0])))


@pytest.mark.integration
def test_integration_aucun_double_comptage_sur_32_graines():
    """Contrôle complet (DEC-034), rejoué à chaque porte : graines de scène 0 à 31, décision et résolution."""
    seeds = INTEGRATION_SEEDS
    pairs = undeclared_pairs(engine_pairs(seeds)[0], think_quantity, _declared())
    pairs_r = undeclared_pairs(resolution_double_counts(engine_resolution_effects(seeds), engine_r3(seeds)[0]),
                               resolution_quantity, _declared())
    assert not pairs and not pairs_r, "Paires d'attributs sur une même grandeur (R1) :\n" + _report(pairs) + \
        "\n" + _report(pairs_r)


@pytest.mark.parametrize("key", sorted(RARE_SCENES, key=lambda k: (sorted(k[0]), k[1])),
                         ids=lambda k: f"{'+'.join(sorted(k[0]))}@{k[1]}")
def test_scene_rare_montre_sa_ligne_et_echoue_sous_mutation(key, monkeypatch):
    """DEC-037 : la scène montre la paire sur la grandeur déclarée ; chaque attribut neutralisé dans son mécanisme, elle
    ne la montre plus ; la ligne existe dans la table de la carte (une acceptation provisoire n'a pas de scène)."""
    assert key in _declared() and key not in ACCEPTED_PAIRS
    _, mechanisms = RARE_SCENES[key]
    assert rare_scene_used.__wrapped__(key)
    for attribute in sorted(key[0]):
        with monkeypatch.context() as patched:
            _neutralized(patched, attribute, mechanisms[attribute])
            assert not rare_scene_used.__wrapped__(key), f"{attribute} neutralisé : la scène montre encore la paire (confirmée ou conditionnelle)"


@pytest.mark.integration
def test_integration_paires_et_acceptations_servent_encore():
    """Une acceptation provisoire qu'aucun cas des 32 graines n'emploie fait échouer ; une ligne de la table aussi, sauf
    si sa scène dédiée la montre (ligne rare, DEC-037)."""
    unused = unused_declarations(INTEGRATION_SEEDS)
    assert not unused, "Paires déclarées qui ne servent plus :\n" + "\n".join(unused)


def test_table_des_paires_declarees_datee():
    """Chaque ligne de la table « Paires déclarées » nomme une paire, une grandeur, ses actions (décision) avec la
    fonction citée par fichier:ligne, et une décision datée."""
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


# --- Cas négatifs des sondes de méthode (ticket v2-realisme/L53b2, DEC-067) -----------------------------------------
# Chaque sonde retire un faux effet (M1 : décalage des flux par les tirages d'autres joueurs ; M2 : contexte partagé) ;
# une mutation qui crée un vrai double comptage doit rester confirmée, un pur décalage doit être écarté, et un tirage
# sans joueur rend la sonde inconcluante (rejeu brut, paire gardée).

def _error_scaled_by(monkeypatch, attribute: str) -> None:
    """Mutation : l'ampleur de l'erreur de placement (Positioning) lit aussi `attribute`, directement."""
    from v2engine import bloc
    from v2engine.condition import effective_rating
    original = bloc.positioning_error_m
    monkeypatch.setattr(bloc, "positioning_error_m",
                        lambda player: original(player) * (0.5 + effective_rating(player, attribute) / 100.0))


@lru_cache(maxsize=None)
def _error_cases() -> tuple[tuple[int, str], ...]:
    """Instants et joueurs de l'échantillon courant où Positioning, seul, déplace la cible à action inchangée."""
    return tuple(sorted((index, name) for (index, name, attribute), pair in engine_effects().items()
                        if attribute == "Positioning" and "target" in changed_fields(pair, attribute)[1]))


def _first_case(frozen, select) -> tuple[int, str]:
    case = next((c for c in _error_cases() if select(frozen[c[0]], c[1])), None)
    assert case is not None, "aucun instant de l'échantillon ne montre le mécanisme visé"
    return case


def test_sonde_garde_un_vrai_double_comptage_direct(monkeypatch):
    """N1 : Acceleration lue directement dans l'ampleur de l'erreur de placement : la paire avec Positioning reste
    confirmée sous les tirages servis par joueur."""
    frozen = instants()
    _error_scaled_by(monkeypatch, "Acceleration")
    index, name = _first_case(frozen, lambda blob, n: classify(cumulated(blob, n, "Acceleration", "Positioning",
                                                                         "target"), False) == "confirmé")
    effect = probed_cumulated(frozen[index], name, "Acceleration", "Positioning", "target")
    assert effect is not None and classify(effect, True) == "confirmé"


def test_sonde_garde_un_double_comptage_hors_du_contexte_partage(monkeypatch):
    """N2 : Anticipation, qui partage des contextes avec Positioning, lue aussi directement dans l'erreur de placement :
    les contextes communs figés, la paire reste confirmée."""
    frozen = instants()
    assert _shared_context("Anticipation", "Positioning")
    _error_scaled_by(monkeypatch, "Anticipation")
    index, name = _first_case(frozen, lambda blob, n: classify(cumulated(blob, n, "Anticipation", "Positioning",
                                                                         "target"), False) == "confirmé")
    effect = probed_cumulated(frozen[index], name, "Anticipation", "Positioning", "target")
    assert effect is not None and classify(effect, True) == "confirmé"


def _extra_draw_for_another_player(monkeypatch, name: str, attribute: str, owned: bool = True,
                                   at_high: bool = False) -> None:
    """Mutation : au début du pas collectif, un tirage du flux placement de plus tant que `attribute` du joueur `name`
    n'est pas à 99 (comme au `L53b1` : la vitesse de l'attaquant dispense un adversaire de compenser, son tirage
    disparaît), pris par un autre joueur (`Bloc._draw_error`, consommateur attribué) ou, `owned` faux, sans joueur.
    `at_high` : l'inverse, un tirage de plus seulement quand `attribute` est à 99 (valeur absente du profil 11/11)."""
    original = Bloc.update

    def update(self, players, *args, **kwargs):
        subject = next(p for p in players if p.name == name)
        if (_with([subject], name, attribute, HIGH)[0] == subject) == at_high:
            other = next(p for p in players if p.name != name and p.poste != "GK")
            Bloc._draw_error(other) if owned else flux.PLACEMENT.random()
        return original(self, players, *args, **kwargs)
    monkeypatch.setattr(Bloc, "update", update)


def test_sonde_ecarte_un_pur_decalage_du_flux(monkeypatch):
    """N3 : Acceleration du joueur suivi fait consommer un tirage « placement » de plus à un autre joueur : le rejeu brut
    voit une paire avec Positioning ; les tirages servis par joueur l'écartent."""
    frozen = instants()
    pair = ("Acceleration", "Positioning")

    def shifted_only(blob, n):
        effect = probed_cumulated(blob, n, *pair, "target")
        if effect is None or classify(effect, True) == "confirmé":
            return False  # Acceleration y agit déjà vraiment : pas un cas de pur décalage
        with pytest.MonkeyPatch.context() as patch:
            _extra_draw_for_another_player(patch, n, "Acceleration")
            return classify(cumulated(blob, n, *pair, "target"), False) == "confirmé"
    index, name = _first_case(frozen, shifted_only)
    _extra_draw_for_another_player(monkeypatch, name, "Acceleration")
    assert classify(cumulated(frozen[index], name, *pair, "target"), False) == "confirmé"  # le faux positif brut
    effect = probed_cumulated(frozen[index], name, *pair, "target")
    assert effect is not None and classify(effect, True) != "confirmé"
    kept, _ = confirmed({frozenset(pair): [(index, name, "se replacer", "target")]}, frozen)
    assert not kept


def test_sonde_inconcluante_garde_le_rejeu_brut(monkeypatch):
    """N4 : un tirage sans joueur dans les cadres d'appel : la sonde ne conclut pas, le rejeu brut décide et la paire
    reste confirmée (règle prudente)."""
    frozen = instants()
    pair = ("Acceleration", "Positioning")
    _error_scaled_by(monkeypatch, "Acceleration")
    index, name = _first_case(frozen, lambda blob, n: classify(cumulated(blob, n, *pair, "target"), False)
                              == "confirmé")
    _extra_draw_for_another_player(monkeypatch, name, "Acceleration", owned=False)
    assert probed_cumulated(frozen[index], name, *pair, "target") is None
    before = PROBE_STATS["inconcluants"]
    kept, _ = confirmed({frozenset(pair): [(index, name, "se replacer", "target")]}, frozen)
    assert frozenset(pair) in kept and PROBE_STATS["inconcluants"] == before + 1


def _late_shift_case(frozen, install) -> tuple[int, str]:
    """Un instant où Acceleration n'agit pas sous la sonde, et où la mutation `install` la fait passer pour un effet au
    rejeu brut (paire avec Positioning, cible)."""
    pair = ("Acceleration", "Positioning")

    def shifted_only(blob, n):
        if "confirmé" in (probed_games(blob, n, *pair, "target") or ["confirmé"]):
            return False
        with pytest.MonkeyPatch.context() as patch:
            install(patch, n)
            return classify(cumulated(blob, n, *pair, "target"), False) == "confirmé"
    return _first_case(frozen, shifted_only)


def test_sonde_ecarte_un_decalage_absent_du_profil_bas(monkeypatch):
    """N5 (dette D-85) : miroir de N3, un autre joueur prend un tirage de plus seulement quand Acceleration est à 99 : il
    demande une valeur absente du profil 11/11. Le rejeu brut voit une paire, la sonde conclut et l'écarte."""
    frozen, pair = instants(), ("Acceleration", "Positioning")

    def install(patch, n):
        _extra_draw_for_another_player(patch, n, "Acceleration", at_high=True)
    index, name = _late_shift_case(frozen, install)
    install(monkeypatch, name)
    assert classify(cumulated(frozen[index], name, *pair, "target"), False) == "confirmé"  # le faux positif brut
    games = probed_games(frozen[index], name, *pair, "target")
    assert len(games) == PROBE_GAMES and "confirmé" not in games
    before = PROBE_STATS["inconcluants"]
    kept, conditional = confirmed({frozenset(pair): [(index, name, "se replacer", "target")]}, frozen)
    assert not kept and not conditional and PROBE_STATS["inconcluants"] == before


def test_sonde_garde_un_vrai_double_comptage_malgre_un_decalage(monkeypatch):
    """N6 : N5 et le vrai double comptage de N1 ensemble : la paire reste confirmée, dans tous les jeux."""
    frozen, pair = instants(), ("Acceleration", "Positioning")
    _error_scaled_by(monkeypatch, "Acceleration")
    index, name = _first_case(frozen, lambda blob, n: probed_games(blob, n, *pair, "target") == ["confirmé"])
    _extra_draw_for_another_player(monkeypatch, name, "Acceleration", at_high=True)
    assert probed_games(frozen[index], name, *pair, "target") == ["confirmé"] * PROBE_GAMES


def test_sonde_ecarte_un_decalage_par_un_gauss(monkeypatch):
    """N7 : le tirage de plus d'un autre joueur est un `gauss` : écarté ; et le profil 11/11 sous sonde est, au bit près,
    celui du rejeu brut, dans tous les instants de l'échantillon."""
    from v2engine import bloc
    frozen, pair = instants(), ("Acceleration", "Positioning")
    error = bloc.positioning_error_m

    def install(patch, n):
        original = Bloc.update

        def update(self, players, *args, **kwargs):
            subject = next(p for p in players if p.name == n)
            if _with([subject], n, "Acceleration", HIGH)[0] == subject:
                other = next(p for p in players if p.name != n and p.poste != "GK")
                bloc.positioning_error_m = lambda p: error(p) + 0.0 * flux.PLACEMENT.gauss(1.0, 2.0)
                try:
                    Bloc._draw_error(other)
                finally:
                    bloc.positioning_error_m = error
            return original(self, players, *args, **kwargs)
        patch.setattr(Bloc, "update", update)
    index, name = _late_shift_case(frozen, install)
    with monkeypatch.context() as patch:
        install(patch, name)
        games = probed_games(frozen[index], name, *pair, "target")
        assert len(games) == PROBE_GAMES and "confirmé" not in games
    for blob in frozen:
        for player_ in pickle.loads(blob)[0].players:
            raw = _outcome(replay(blob, player_.name, tuple((a, LOW) for a in pair)), False).values[0]
            effect = probed_cumulated(blob, player_.name, *pair, "target")
            assert effect is not None and effect[(False, False)] == raw


def test_gauss_servi_sans_partage_entre_joueurs(monkeypatch):
    """La seconde valeur que `Random.gauss` garde ne passe pas d'un joueur à l'autre : un `gauss` de plus d'un voisin ne
    change pas l'écart réduit du joueur suivi, qui garde la moyenne et l'écart-type de chaque appel."""
    owner = {"name": "J"}
    monkeypatch.setattr(sys.modules[__name__], "_draw_owner", lambda: ("m.py", 1, "f", (owner["name"],)))
    flux.PERCEPTION.seed(5)
    probe = _Probe("J", set(), ("Pace", "Vision"))
    probe.install()
    try:
        probe.start("record")
        recorded = [flux.PERCEPTION.gauss(0.0, 1.0) for _ in range(2)]
        assert set(probe.draws) == {("perception", "gauss", (0.0, 1.0), ("m.py", 1, "f", ("J",)))}  # rien d'interne
        probe.start("serve")
        owner["name"] = "voisin"
        flux.PERCEPTION.gauss(0.0, 1.0)
        owner["name"] = "J"
        assert [flux.PERCEPTION.gauss(3.0, 2.0) for _ in range(2)] == [3.0 + z * 2.0 for z in recorded]
        assert probe.own == 1
    finally:
        probe.uninstall()
    flux.PERCEPTION.seed(5)
    assert [flux.PERCEPTION.gauss(0.0, 1.0) for _ in range(2)] == recorded  # au bit près


def _served_probe(monkeypatch, game: int = 0) -> tuple[_Probe, dict]:
    """Une sonde posée, dont l'appelant choisit le consommateur (`owner["names"]`) ; à retirer par `uninstall`."""
    owner = {"names": ("J",)}
    monkeypatch.setattr(sys.modules[__name__], "_draw_owner", lambda: ("m.py", 1, "f", owner["names"]))
    probe = _Probe("J", set(), ("Pace", "Vision"), game)
    probe.install()
    return probe, owner


def test_valeur_propre_change_avec_le_jeu_et_pas_avec_le_profil(monkeypatch):
    """Une valeur absente du profil 11/11 : la même dans tous les profils d'un jeu, une autre dans chaque jeu ; la valeur
    reçue au profil 11/11, elle, ne change jamais."""
    own = []
    for game in range(PROBE_GAMES):
        flux.PLACEMENT.seed(3)
        probe, _ = _served_probe(monkeypatch, game)
        try:
            probe.start("record")
            received = flux.PLACEMENT.random()
            profiles = []
            for _profile in range(2):
                probe.start("serve")
                profiles.append((flux.PLACEMENT.random(), flux.PLACEMENT.random(), flux.PLACEMENT.random()))
        finally:
            probe.uninstall()
        assert profiles[0] == profiles[1] and profiles[0][0] == received and profiles[0][1] != profiles[0][2]
        own.append(profiles[0][1])
    assert len(set(own)) == PROBE_GAMES


def test_voisin_signale_seulement_si_le_joueur_avait_un_autre_voisin(monkeypatch):
    """`neighbours` : la valeur manque parce qu'un voisin du cadre d'appel a changé, pas parce que le joueur tire plus."""
    for names, flagged in ((("J",), False), (("K",), False), (("J", "K"), True)):
        probe, owner = _served_probe(monkeypatch)
        try:
            probe.start("record")
            flux.PLACEMENT.random()
            probe.start("serve")
            flux.PLACEMENT.random()
            assert probe.own == 0 and not probe.neighbours
            owner["names"] = names
            flux.PLACEMENT.random()
            assert probe.own == 1 and probe.neighbours is flagged, names
        finally:
            probe.uninstall()


def test_verdict_le_plus_severe_des_jeux(monkeypatch):
    """`probed_verdict` : le plus sévère des `PROBE_GAMES` jeux, chacun joué avec son numéro ; un seul jeu si aucune
    valeur propre n'a servi ; aucun verdict si un des jeux ne conclut pas."""
    def effect(verdict):
        a, b, both = {"écarté": (0, 2, 2), "conditionnel": (0, 2, 5), "confirmé": (1, 2, 3)}[verdict]
        return {(False, False): 0, (True, False): a, (False, True): b, (True, True): both}
    played = []

    def verdict_of(games: dict, own: int = 1):
        played.clear()

        def probed(blob, name, a, b, field, game=0):
            played.append(game)
            probe = _Probe("J", set(), ("Pace", "Vision"), game)
            probe.own = own
            verdict = games.get(game, "écarté")
            return (None if verdict is None else effect(verdict)), probe
        monkeypatch.setattr(sys.modules[__name__], "_probed", probed)
        return probed_verdict(b"", "J", "Pace", "Vision", "target")
    assert verdict_of({}) == "écarté" and played == list(range(PROBE_GAMES))
    assert verdict_of({7: "conditionnel"}) == "conditionnel"
    assert verdict_of({7: "conditionnel", 12: "confirmé"}) == "confirmé"
    assert verdict_of({12: "confirmé"}, own=0) == "écarté" and played == [0]
    assert verdict_of({5: None, 12: "confirmé"}) is None
    assert verdict_of({0: None}) is None and played == [0]


def test_note_d_un_contexte_commun_figee_a_11_pour_le_joueur_suivi():
    """M2 : sous la sonde, la note d'un contexte commun aux deux attributs reste celle du profil 11/11 pour le joueur
    suivi ; celle d'un autre joueur, ou d'un contexte non partagé, suit ses attributs."""
    context = next(c for c in contextes.CONTEXTES.values() if len(c.poids) > 1)
    pair = tuple(attribute for attribute, _ in context.poids[:2])

    def rated(name, value):
        subject = player(name)
        for attribute in pair:
            subject = _with([subject], name, attribute, value)[0]
        return subject
    low, high = contextes.contextual_rating(rated("J", LOW), context), contextes.contextual_rating(rated("J", HIGH), context)
    assert low != high
    for shared, expected in (({context.nom}, low), (set(), high)):
        probe = _Probe("J", shared, pair)
        probe.install()
        try:
            assert contextes.contextual_rating(rated("J", HIGH), context) == expected
            assert contextes.contextual_rating(rated("K", HIGH), context) == high
        finally:
            probe.uninstall()


def test_note_sans_effet_ecartee_dans_tous_les_jeux():
    """Cas réel de la dette D-85 (DEC-266, `L54a2-pace-tirages.log`) : Pace n'y change que le nombre de tirages des
    défenseurs. Le rejeu brut en faisait une interaction conditionnelle, qui employait une ligne de la carte. Instant
    renouvelé au ticket v2-realisme/L204 (le moteur engendre la scène ; avant : graine 934, instant 5) : première graine
    à partir de 160 où le même faux effet demande les `PROBE_GAMES` jeux (instant 2 au format-court/03a, 6 au 03b, autre joueur, 4 au 03h, 7 au 03d ; 6, autre
    joueur, au 1.04 ; 8, même joueur, au 1.13 ; cherché depuis le 1.13b). L'interaction brute d'origine n'apparaît plus (aucune sur les graines 160 à 279, `format-court/1.04`) : Pace agit seule ici,
    Off the Ball non ; les décalages de tirages restent prouvés par `test_sonde_ecarte_un_pur_decalage_du_flux` et les suivants."""
    cases = [(blob, name, "Off the Ball", "Pace", "target") for name in ("Eric Dier", "Denis Zakaria") for blob in scene_instants(160)]
    # l'instant changeait à chaque lot : il est cherché, l'exigence reste la même sur tous ceux qui demandent les `PROBE_GAMES` jeux
    full = [(case, games) for case in cases if len(games := probed_games(*case)) == PROBE_GAMES]
    assert full
    for case, games in full:
        assert classify(cumulated(*case), False) == "conditionnel" and games == ["écarté"] * PROBE_GAMES


def test_classement_des_profils_sondes():
    """Règle de classement (DEC-067, sens de DEC-039 pour « conditionnel »)."""
    def effect(a, b, both):
        return {(False, False): 0, (True, False): a, (False, True): b, (True, True): both}
    assert classify(effect(1, 2, 3), True) == "confirmé"
    assert classify(effect(0, 2, 2), True) == "écarté"  # le premier n'agit ni seul ni avec l'autre
    assert classify(effect(0, 2, 5), True) == "conditionnel"  # il n'agit qu'avec l'autre à 99
    assert classify(effect(0, 0, 5), True) == "conditionnel"
    assert classify(effect(0, 2, 2), False) == "conditionnel"  # rejeu brut : ancienne règle


def test_paire_d_un_contexte_exemptee_et_lecture_directe_signalee():
    low = Outcome("r", "a", (1, 1, 1), False)
    # même contexte (porteur tête haute), lus seulement par lui ; l'ancien exemple, « repli après la perte » (Work Rate
    # et Teamwork), est retiré au ticket v2-realisme/L138b
    found = {(0, "J", "Dribbling"): {"low": low, "high": replace(low, values=(1, 2, 1))},
             (0, "J", "Technique"): {"low": low, "high": replace(low, values=(1, 3, 1))}}
    assert not double_counts(found)
    found[(0, "J", "Technique")]["high"] = replace(low, values=(1, 3, 1), direct_reads=True)
    assert frozenset({"Dribbling", "Technique"}) in double_counts(found)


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


_TABLE = "\n### Paires déclarées\n\n| Paire | Grandeur | Actions | Rôle | Fondement | Décision |\n|---|---|---|---|---|---|\n"


def test_changement_de_marque_compte_comme_un_choix():
    """Décision de Fred (L138a) : un autre adversaire marqué est un changement de choix ; au même adversaire, une cible
    déplacée reste un changement de cible."""
    def pair(mate_low, mate_high, x_high):
        return {"low": Outcome("marquage", "marquer", (Vec2(80.0, 30.0), 0.5, Vec2(0.0, 0.0)), False, mate=mate_low),
                "high": Outcome("marquage", "marquer", (Vec2(x_high, 30.0), 0.5, Vec2(0.0, 0.0)), False,
                                mate=mate_high)}
    assert changed_fields(pair("A", "B", 84.0)) == (True, set())
    assert changed_fields(pair("A", "A", 84.0)) == (False, {"target"})


def test_ligne_declaree_sans_date_signalee():
    text = (_TABLE + "| A + B | `scan.scan_rate_per_s` | — | r | f | propriétaire, 13/12/2026 |\n"
            "| C + D | `scan.scan_rate_per_s` | — | r | f | à trancher |\n\n### Suite\n")
    declared, undated = declared_pairs(text)
    assert list(declared) == [(frozenset({"A", "B"}), "scan.scan_rate_per_s")] and len(undated) == 1


def test_paire_declaree_par_mecanisme_et_action_hors_liste_signalee():
    """DEC-034 : la ligne vaut pour les actions qu'elle énumère ; la même paire sur une action hors liste échoue ; une
    ligne de la décision sans action, avec un joker ou sans fichier:ligne est invalide."""
    text = (_TABLE + "| A + B | `think.cible` | `se replacer`, `tenir sa place` (`bloc.Bloc.replacement`, bloc.py:876) "
            "| r | f | propriétaire, 13/12/2026 |\n"
            "| C + D | `think.cible` | `se replacer` | r | f | propriétaire, 13/12/2026 |\n"
            "| E + F | `think.cible@*` | — | r | f | propriétaire, 13/12/2026 |\n"
            "| G + H | `think.allure` | `*` (bloc.py:876) | r | f | propriétaire, 13/12/2026 |\n\n### Suite\n")
    declared, invalid = declared_pairs(text)
    pair = frozenset({"A", "B"})
    assert set(declared) == {(pair, "think.cible@se replacer"), (pair, "think.cible@tenir sa place")}
    assert len(invalid) == 3
    cases = {pair: [(0, "J", "se replacer", "target"), (0, "J", "se replier", "target")]}
    assert undeclared_pairs(cases, think_quantity, declared) == {pair: [(0, "J", "se replier", "target")]}


def test_composure_qui_agit_sans_pression_signale():
    """Une loi où Composure agirait même sans gêne fait échouer la vérification R3."""
    from v2engine.condition import effective_rating
    from v2engine.decision import perception_error

    def leaky(holder, gene):
        return perception_error(holder, gene) * (1.0 + effective_rating(holder, "Composure") / 1000.0)
    params = [("gene", "float")]
    calm, faults = r3_check(instants(), functions=[("decision.perception_error", leaky, params)])
    assert faults == ["decision.perception_error"] and not calm
