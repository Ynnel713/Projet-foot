"""Personnalité balle au pied (chantier `format-court/02`, propriétaire, 31/12/2026 : « quand je vois pedri et Bellingham je
dois sentir une vraie différence meme si ce sont 2 très bons joueurs »).

Un joueur joue selon son STYLE et selon ce qu'il fait le mieux (« Je pensais surtout aux attributs et au style (mezzala box to
box etc », propriétaire, 31/12/2026). Chaque option du porteur appartient à une famille
(`FAMILLES`) ; son penchant pour elle, entre -1 et 1, s'ajoute à la valeur qu'il PERÇOIT, en part de sa meilleure option
(`FORCE`), comme le goût du risque (`decision.risk_appetite`). La valeur réelle, l'exécution et la réussite ne changent pas :
une option nettement meilleure l'emporte toujours, un joueur ne se met pas à tenter n'importe quoi.

Le penchant additionne :
- le STYLE calculé depuis ses attributs (`style_joueur`, `STYLES`), d'autant plus marqué que ses points forts sont nets
  (`StyleResult.intensite`) : la mezzala porte et élimine, le meneur crée, le box to box court avec le ballon et frappe ;
- le PROFIL : ses notes comparées à sa propre moyenne sur ces mêmes notes (`PROFIL`), jamais son niveau : deux mezzalas ne
  jouent pas pareil ;
- une touche pour les GESTES PRÉFÉRÉS de sa fiche (`GESTES`).

Aucun hasard : même fiche, même personnalité."""

from __future__ import annotations

from collections.abc import Mapping
from functools import lru_cache
from typing import NamedTuple

from v2engine.condition import intrinsic_rating
from v2engine.geometry import PITCH_WIDTH_M, Vec2
from v2engine.possession import LONG_PASS_M
from v2engine.style_joueur import StyleResult

CONDUIRE, ELIMINER, CREER, ALLONGER, SIMPLE, CENTRER, FRAPPER_DE_LOIN, FINIR = FAMILLES = (
    "conduire", "éliminer", "créer", "allonger", "jouer simple", "centrer", "frapper de loin", "finir")
FORCE = 0.35  # penchant entier : part de la valeur de la meilleure option (l'erreur d'un bon joueur est de 0,2 à 0,3)
ECART_PLEIN = 15.0  # écart de notes, en points, qui donne un penchant de profil entier
PART_STYLE = 0.5  # style d'intensité maximale (2) ; la moitié pour une intensité de 1
PART_PROFIL = 0.5
PART_GESTE = 0.15
# garder le ballon ou le donner se redécide deux fois par seconde : l'envie de le porter, ou le peu de goût pour la passe, y pèse à
# chaque fois, l'envie d'une passe ou d'un tir une seule. Ces penchants à garder comptent donc pour une part. Sans elle, Mbappé
# gardait le ballon 127 s par match au lieu de 64 ; pour la seule conduite, 102 s et 8 tirs (séries id3 et id5, 31/12/2026)
PART_GARDER = 0.4
GAIN_CREATION_M = 10.0  # passe qui fait avancer : même repère que `joueur_libre.PROGRESSIVE_M` (import circulaire ; égalité testée)

# famille -> notes qui portent ce penchant, et leur poids (négatif : qui l'en éloigne). Flair n'y est pas : il règle déjà l'envie
# des mêmes options par le goût du risque (`decision.risk_appetite`), un effet, un calcul (R1)
PROFIL: dict[str, Mapping[str, float]] = {
    CONDUIRE: {"Dribbling": 2, "Pace": 1, "Acceleration": 1, "Passing": -1, "Vision": -1},
    ELIMINER: {"Dribbling": 2, "Agility": 1, "Teamwork": -1},
    CREER: {"Vision": 2, "Passing": 1, "Work Rate": -1},
    ALLONGER: {"Passing": 1, "Vision": 1, "Technique": 1, "Dribbling": -1},
    SIMPLE: {"Teamwork": 2, "Decisions": 1, "Dribbling": -1},
    CENTRER: {"Crossing": 2, "Finishing": -1},
    FRAPPER_DE_LOIN: {"Long Shots": 2, "Passing": -1},
    FINIR: {"Finishing": 2},
}
# style (`style_joueur.CATALOGUE`) -> ce qu'il cherche (+) ou évite (-) balle au pied ; absent : aucune préférence
STYLES: dict[str, Mapping[str, float]] = {
    "latéral défensif": {SIMPLE: 1, CONDUIRE: -1, CENTRER: -0.5}, "piston": {CENTRER: 1, CONDUIRE: 1, SIMPLE: -0.5},
    "latéral inversé": {CREER: 0.7, SIMPLE: 0.7, CENTRER: -1},
    "stoppeur": {SIMPLE: 1, CONDUIRE: -1, ALLONGER: -0.5}, "libéro relanceur": {ALLONGER: 1, CREER: 0.7, CONDUIRE: 0.5},
    "défenseur de zone": {SIMPLE: 1, ELIMINER: -1},
    "sentinelle": {SIMPLE: 1, CONDUIRE: -1, FRAPPER_DE_LOIN: -0.7, ELIMINER: -0.7},
    "regista": {ALLONGER: 1, CREER: 0.7, CONDUIRE: -0.7, ELIMINER: -0.7},
    "box to box": {CONDUIRE: 1, FRAPPER_DE_LOIN: 0.7, FINIR: 0.5, ALLONGER: -0.7},
    "mezzala": {CONDUIRE: 0.8, ELIMINER: 1, FINIR: 0.7, ALLONGER: -0.8, SIMPLE: -0.5},
    "meneur de jeu": {CREER: 1, ALLONGER: 0.3, CONDUIRE: -0.6, FRAPPER_DE_LOIN: -0.3},
    "ailier classique": {CENTRER: 1, ELIMINER: 0.7, CONDUIRE: 0.7, FRAPPER_DE_LOIN: -0.7},
    "ailier inversé": {FRAPPER_DE_LOIN: 0.8, FINIR: 0.8, ELIMINER: 0.7, CENTRER: -1},
    "meneur excentré": {CREER: 1, ALLONGER: 0.5, CENTRER: 0.3, CONDUIRE: -0.5},
    "pivot": {SIMPLE: 1, FINIR: 0.5, CONDUIRE: -1, ELIMINER: -1}, "faux neuf": {CREER: 1, SIMPLE: 0.4},
    "attaquant de profondeur": {CONDUIRE: 1, FINIR: 0.6, ELIMINER: 0.5, ALLONGER: -0.7},
    "renard des surfaces": {FINIR: 1, SIMPLE: 0.4, CONDUIRE: -0.8, FRAPPER_DE_LOIN: -0.6, CREER: -0.6},
}
# côté : vers l'axe (+1) ou le long de sa ligne (-1), selon le style
STYLE_COTE = {"ailier inversé": 1.0, "latéral inversé": 1.0, "meneur excentré": 0.5, "ailier classique": -1.0, "piston": -1.0}
# sans ballon, quand son équipe l'a : (envie de l'appel dans le dos, attaque de la surface). Se projeter : +, rester derrière : -.
# À l'intensité maximale du style ; l'envie ne descend jamais à - 1, sinon Off the Ball n'agirait plus sur ses appels. La place,
# elle, reste réglée par le rôle dans le bloc (`bloc.ROLE_PLACE_WITH_BALL`, une seule loi de place par style)
SANS_BALLON: dict[str, tuple[float, float]] = {
    "piston": (0.6, 0.0), "latéral défensif": (-0.8, 0.0), "latéral inversé": (-0.5, 0.0), "sentinelle": (-0.8, -1.0),
    "regista": (-0.8, -1.0), "box to box": (0.6, 1.0), "mezzala": (0.7, 1.0), "meneur de jeu": (-0.7, -0.5),
    "ailier classique": (0.3, 0.0), "ailier inversé": (0.6, 1.0), "meneur excentré": (-0.6, -0.5),
    "pivot": (-0.8, 1.0), "faux neuf": (-0.8, -1.0), "attaquant de profondeur": (1.0, 0.5),
    "renard des surfaces": (0.4, 1.0),
}
FORCE_SANS_BALLON = 1.0
INTENSITE_PLEINE = 2.0  # `style_joueur.INTENSITE_MAX`
# geste de la fiche (début, sans casse) -> familles qu'il renforce (+1) ou écarte (-1)
GESTES: tuple[tuple[str, Mapping[str, float]], ...] = (
    ("runs with ball often", {CONDUIRE: 1}), ("runs with ball down", {CONDUIRE: 1}), ("runs with ball through", {CONDUIRE: 1}),
    ("runs with ball rarely", {CONDUIRE: -1}), ("bring ball out of defence", {CONDUIRE: 1}),
    ("likes to beat opponent", {ELIMINER: 1}), ("tries tricks", {ELIMINER: 1}), ("knocks ball past", {ELIMINER: 1, CONDUIRE: 0.5}),
    ("tries killer balls", {CREER: 1}), ("plays no through balls", {CREER: -1}), ("dictates tempo", {SIMPLE: 1, ALLONGER: 0.5}),
    ("tries long range passes", {ALLONGER: 1}), ("likes to switch ball", {ALLONGER: 1}),
    ("plays short simple passes", {SIMPLE: 1, ALLONGER: -1}), ("plays one-twos", {SIMPLE: 0.5, CREER: 0.5}),
    ("crosses early", {CENTRER: 1}), ("hugs line", {CENTRER: 1}), ("cuts inside", {CENTRER: -1, FRAPPER_DE_LOIN: 0.5}),
    ("shoots from distance", {FRAPPER_DE_LOIN: 1}), ("shoots with power", {FRAPPER_DE_LOIN: 0.5}),
    ("refrains from taking long shots", {FRAPPER_DE_LOIN: -1}), ("tries first time shots", {FINIR: 1}), ("places shots", {FINIR: 0.5}),
    ("looks for pass rather", {FINIR: -1, FRAPPER_DE_LOIN: -1, CREER: 1}),
)
# direction de conduite préférée quand il part d'un côté : vers l'axe (+1) ou le long de sa ligne (-1)
RENTRE, LONGE = "cuts inside", ("runs with ball down", "hugs line")
GESTE_COTE = 0.3  # poids d'un geste préféré sur ce côté ; le style pèse jusqu'à 1


class Personality(NamedTuple):
    tastes: dict[str, float]  # penchant pour chaque famille d'options, balle au pied
    side: float  # vers l'axe (+) ou le long de la ligne (-)
    depth: float  # envie de l'appel dans le dos (-1 à 1)
    box: float  # attaque de la surface (-1 à 1)


NOTES = tuple(sorted({a for weights in PROFIL.values() for a in weights}))  # notes lues par le profil


def _gestes(moves: str | None) -> tuple[str, ...]:
    return tuple(g.strip().lower() for g in (moves or "").split(";") if g.strip())


def penchants_of(notes: Mapping[str, float], moves: str | None = None, style: str = "",
                 intensity: float = 0.0) -> dict[str, float]:
    """Penchant (-1 à 1) pour chaque famille d'options."""
    gestes = _gestes(moves)
    mean = sum(notes.values()) / len(notes) if notes else 0.0
    out = {}
    for family, weights in PROFIL.items():
        total = sum(abs(w) for a, w in weights.items() if a in notes)
        profile = sum(w * (notes[a] - mean) for a, w in weights.items() if a in notes) / total / ECART_PLEIN if total else 0.0
        habit = sum(effect.get(family, 0.0) for start, effect in GESTES if any(g.startswith(start) for g in gestes))
        out[family] = max(-1.0, min(1.0, PART_STYLE * STYLES.get(style, {}).get(family, 0.0) * intensity / INTENSITE_PLEINE
                                     + PART_PROFIL * max(-1.0, min(1.0, profile)) + PART_GESTE * max(-1.0, min(1.0, habit))))
    return out


def side_habit_of(moves: str | None, style: str = "", intensity: float = 0.0) -> float:
    """+1 : il rentre dans l'axe, -1 : il longe sa ligne, 0 : sans habitude."""
    gestes = _gestes(moves)
    known = float(any(g.startswith(RENTRE) for g in gestes)) - float(any(g.startswith(LONGE) for g in gestes))
    return max(-1.0, min(1.0, STYLE_COTE.get(style, 0.0) * intensity / INTENSITE_PLEINE + GESTE_COTE * known))


def family(kind: str, holder_at: Vec2, goal: Vec2, reached: Vec2 | None, in_box: bool, lofted: bool, cross: bool,
           through: bool) -> str | None:
    """Famille d'une option du porteur ; None : dégagement ou remise dans la surface, aucune préférence."""
    if kind == "dribble":
        return CONDUIRE
    if kind in ("take_on", "hook"):
        return ELIMINER
    if kind == "shot":
        return FINIR if in_box else FRAPPER_DE_LOIN
    if kind != "pass" or reached is None:
        return None
    if cross:
        return CENTRER
    if through:
        return CREER
    if lofted or holder_at.distance_to(reached) >= LONG_PASS_M:
        return ALLONGER
    if holder_at.distance_to(goal) - reached.distance_to(goal) >= GAIN_CREATION_M:
        return CREER
    return None if in_box else SIMPLE  # dans la surface, aimer jouer simple ne détourne pas un finisseur du but (Kane, id4)


def pull(name: str, taste: float) -> float:
    """Poids d'un penchant sur la décision : une part seulement s'il pousse à garder le ballon (`PART_GARDER`)."""
    keeps = taste > 0.0 if name == CONDUIRE else taste < 0.0 and name in (SIMPLE, ALLONGER, CREER, CENTRER)
    return taste * PART_GARDER if keeps else taste


def side_bias(habit: float, holder_at: Vec2, point: Vec2) -> float:
    """Part (-1 à 1) d'une conduite dans le sens de son habitude, d'autant plus forte qu'il est loin de l'axe, sans seuil : 1, droit
    vers l'axe depuis la touche pour un joueur qui rentre (vers elle pour celui qui longe) ; 0 dans l'axe ou sans habitude."""
    aside = holder_at.y - PITCH_WIDTH_M / 2.0
    moved = point - holder_at
    if habit == 0.0 or moved.length() < 1e-9:
        return 0.0
    return habit * -aside / (PITCH_WIDTH_M / 2.0) * moved.y / moved.length()


@lru_cache(maxsize=4096)
def _cached(key: tuple, moves: str | None, style: str, intensity: float, plays_role: bool) -> Personality:
    share = min(1.0, intensity / INTENSITE_PLEINE)
    depth, box = (share * v for v in SANS_BALLON.get(style, (0.0, 0.0))) if plays_role else (0.0, 0.0)
    return Personality(penchants_of(dict(key), moves, style, intensity), side_habit_of(moves, style, intensity), depth, box)


def personality(player, style: StyleResult, plays_role: bool = True) -> Personality:
    """Personnalité de `player` (`Player`) dans le `style` calculé à son poste. Notes lues par la façade (R6), intrinsèques : elle
    ne change pas pendant le match ; une note absente de la fiche ne compte pas. `plays_role` faux : la formation lui donne un
    autre rôle que celui de son style (second piston d'une défense à quatre) ; ses courses restent celles de ce rôle."""
    fiche = getattr(player, "attributes", None) or {}
    notes = tuple((a, float(intrinsic_rating(player, a))) for a in NOTES if a in fiche)
    return _cached(notes, getattr(player, "preferred_moves", None), style.style, style.intensite, plays_role)
