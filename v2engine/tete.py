"""Jeu de tête (ticket v2-realisme/15c) : le joueur de champ qui gagne un duel aérien (15b) et touche le ballon de la
tête ne le contrôle pas, il le joue aussitôt : tête au but, remise de la tête à un coéquipier, ou dégagement de la tête.
Heading règle la qualité du geste une fois au contact (direction et puissance) ; arriver au ballon reste à la taille et à
Jumping Reach (`portee`, duel du 15b), sans relire leur note (`docs/CARTE_ATTRIBUTS_V2.md`, anti double comptage).

Constantes recommandées le 29/11/2026, validées par délégation du propriétaire (« Considère que je valide automatiquement
toutes tes recommandations », 29/11/2026). Repères réels :
- vitesse d'une tête : ballon servi à 13,1 m/s, des têtes « puissantes » le renvoient plus vite qu'il n'arrive (Central
  European Journal of Sport Sciences, têtes en saut) ; tête de renvoi sans élan : 5,5 m/s sur un ballon servi à 4,3 m/s
  (Dezman et al., PMC3899908) ; vitesse d'une tête de match par note : non trouvée. 19 / 22 / 25 m/s (contre 30 m/s pour
  une frappe du pied, `match.SHOT_SPEED_MPS`), calés avec `shooting.HEADER_SIGMA_FACTOR` en scène sur le rapport réel
  « à lieu égal, une tête se convertit environ deux fois moins qu'une frappe » (StatsBomb) : la vitesse règle surtout le
  temps laissé au gardien (`.scratch/v2-realisme/mesures/15c-calib.py`, rapport moyen 0,49 sur cinq endroits) ;
- précision : voir `shooting.HEADER_SIGMA_FACTOR` (tête au but) ; écart de direction d'une remise : non trouvé ;
- dégagement de la tête : distance par note non trouvée (20 / 28 / 35 m, ordre de grandeur) ; le dégagement dans sa
  surface, vers l'extérieur et selon Decisions, est au 15d.

Choix du geste (sans Decisions, qui entre au 15d) : dans la surface que le joueur attaque, à `HEADER_SHOT_RANGE_M` du but au
plus, tête au but (plus loin, une tête au but ne cadre presque jamais : il remet ; distance réelle des têtes au but non
trouvée, la plupart partent entre la surface de but et le point de penalty) ; dans sa propre surface,
dégagement ; ailleurs, remise au coéquipier de champ le plus avancé, démarqué (aucun adversaire à moins de
`HEADER_PASS_FREE_M`), entre `HEADER_PASS_RANGE_M` ; sans coéquipier, dégagement. Le dégagement part à l'opposé de son
propre but (ponytail : direction unique, raffinée au 15d)."""

from __future__ import annotations

import math
import random

from v2engine.condition import effective_rating
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2, in_penalty_area
from v2engine.movement import PlayerState

TETE_AU_BUT, REMISE, DEGAGEMENT = "tête au but", "remise de la tête", "dégagement de la tête"
DEVIEE = "tête déviée dans le duel"  # ballon dévié au contact des deux têtes (ticket v2-realisme/15e)

HEADER_SPEED_POINTS: tuple[tuple[float, float], ...] = ((11.0, 19.0), (55.0, 22.0), (99.0, 25.0))  # m/s
HEADER_DIRECTION_SIGMA_POINTS: tuple[tuple[float, float], ...] = ((11.0, 20.0), (55.0, 12.0), (99.0, 5.0))  # degrés
CLEARANCE_DISTANCE_POINTS: tuple[tuple[float, float], ...] = ((11.0, 20.0), (55.0, 28.0), (99.0, 35.0))  # m
HEADER_PASS_RANGE_M = (5.0, 20.0)
HEADER_PASS_FREE_M = 2.0
HEADER_SHOT_RANGE_M = 12.0

_GOAL_Y = PITCH_WIDTH_M / 2.0
_OWN_GOAL = {"home": Vec2(0.0, _GOAL_Y), "away": Vec2(PITCH_LENGTH_M, _GOAL_Y)}


def _linear(note: float, points: tuple[tuple[float, float], ...]) -> float:
    """Interpolation linéaire par morceaux, bornée aux extrémités."""
    if note <= points[0][0]:
        return points[0][1]
    for (n0, v0), (n1, v1) in zip(points, points[1:]):
        if note <= n1:
            return v0 + (v1 - v0) * (note - n0) / (n1 - n0)
    return points[-1][1]


def header_speed_mps(player: PlayerState) -> float:
    """Vitesse du ballon au départ d'une tête (puissance), selon Heading : 19 m/s à 11, 22 à 55, 25 à 99."""
    return _linear(effective_rating(player, "Heading"), HEADER_SPEED_POINTS)


def header_direction_sigma_rad(player: PlayerState) -> float:
    """Écart-type de la direction d'une remise ou d'un dégagement de la tête, selon Heading : 20° à 11, 12° à 55, 5° à 99."""
    return math.radians(_linear(effective_rating(player, "Heading"), HEADER_DIRECTION_SIGMA_POINTS))


def clearance_distance_m(player: PlayerState) -> float:
    """Distance visée d'un dégagement de la tête, selon Heading : 20 m à 11, 28 à 55, 35 à 99."""
    return _linear(effective_rating(player, "Heading"), CLEARANCE_DISTANCE_POINTS)


def own_goal(team: str) -> Vec2:
    """Centre du but que `team` défend."""
    return _OWN_GOAL[team]


def clearance_direction(player: PlayerState) -> Vec2:
    """Direction visée d'un dégagement de la tête : à l'opposé de son propre but."""
    away = player.position - own_goal(player.team)
    return away.normalized() if away.length() > 1e-9 else Vec2(1.0 if player.team == "home" else -1.0, 0.0)


def header_pass_target(player: PlayerState, mates: list[PlayerState],
                       opponents: list[PlayerState]) -> PlayerState | None:
    """Coéquipier de champ servi par une remise de la tête : le plus avancé vers le but adverse, à une distance comprise
    dans `HEADER_PASS_RANGE_M`, sans adversaire à moins de `HEADER_PASS_FREE_M` ; `None` s'il n'y en a pas."""
    forward = 1.0 if player.team == "home" else -1.0
    best = None
    for mate in mates:
        if mate.name == player.name or mate.poste == "GK":
            continue
        if not HEADER_PASS_RANGE_M[0] <= player.position.distance_to(mate.position) <= HEADER_PASS_RANGE_M[1]:
            continue
        if any(o.position.distance_to(mate.position) < HEADER_PASS_FREE_M for o in opponents):
            continue
        key = (mate.position.x * forward, mate.name)
        if best is None or key > best[0]:
            best = (key, mate)
    return None if best is None else best[1]


def choose_header(player: PlayerState, mates: list[PlayerState],
                  opponents: list[PlayerState]) -> tuple[str, PlayerState | None]:
    """Geste de tête du joueur qui vient de gagner le ballon aérien : (geste, coéquipier servi ou `None`)."""
    goal = _OWN_GOAL["away" if player.team == "home" else "home"]
    if in_penalty_area(player.team, player.position) and player.position.distance_to(goal) <= HEADER_SHOT_RANGE_M:
        return TETE_AU_BUT, None
    other = "away" if player.team == "home" else "home"
    if in_penalty_area(other, player.position):
        return DEGAGEMENT, None
    target = header_pass_target(player, mates, opponents)
    return (REMISE, target) if target is not None else (DEGAGEMENT, None)


def turned(direction: Vec2, sigma_rad: float, rng: random.Random) -> Vec2:
    """`direction` (unitaire) tournée d'un angle gaussien d'écart-type `sigma_rad` tiré sur `rng`."""
    angle = rng.gauss(0.0, sigma_rad)
    c, s = math.cos(angle), math.sin(angle)
    return Vec2(direction.x * c - direction.y * s, direction.x * s + direction.y * c)
