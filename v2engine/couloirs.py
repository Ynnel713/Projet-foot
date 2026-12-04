"""Couloirs du terrain (ticket v2-realisme/09a, lot L04) : la largeur est découpée en cinq couloirs, vus depuis le but de
l'équipe (elle attaque devant elle) : extérieur gauche, demi-espace gauche, axe, demi-espace droit, extérieur droit.

Limites (constantes proposées par Claude et retenues par délégation du propriétaire le 04/12/2026 ; convention courante du
jeu de position, lignes de la surface de réparation et de la surface de but prolongées sur tout le terrain) : couloir
extérieur de la touche au bord de la surface (13,84 m), demi-espace du bord de la surface à celui de la surface de but
(11 m), axe de la largeur de la surface de but (18,32 m). Gauche et droite comme au banc (`v2_indicators._place`) :
écart à l'axe `forward x (y - 34)`, négatif à gauche."""

from __future__ import annotations

from collections.abc import Iterable

from ligue1sim.pitch_geometry import GOAL_AREA_WIDTH_M, PENALTY_AREA_WIDTH_M
from v2engine.geometry import PITCH_WIDTH_M, Vec2

__all__ = ["AXE", "DEMI_ESPACES", "EXTERIEURS", "LANES", "LANE_EDGES_M", "half_space", "into_lane", "lane", "lane_counts",
           "lateral", "outside_lanes_held"]

# Écarts à l'axe (m) qui séparent les couloirs : bord de la surface de but, bord de la surface de réparation.
HALF_SPACE_EDGE_M = GOAL_AREA_WIDTH_M / 2.0  # 9,16 m
WIDE_EDGE_M = PENALTY_AREA_WIDTH_M / 2.0  # 20,16 m
LANE_EDGES_M = (-WIDE_EDGE_M, -HALF_SPACE_EDGE_M, HALF_SPACE_EDGE_M, WIDE_EDGE_M)
LANES = ("extérieur gauche", "demi-espace gauche", "axe", "demi-espace droit", "extérieur droit")
EXTERIEURS = (0, 4)  # indices des deux couloirs extérieurs
DEMI_ESPACES = (1, 3)  # indices des deux demi-espaces, gauche puis droit (ticket v2-realisme/09c)
AXE = 2


def lateral(team: str, y: float) -> float:
    """Écart à l'axe du terrain vu par `team` (domicile attaque vers x croissant) : négatif à sa gauche."""
    return (y - PITCH_WIDTH_M / 2.0) * (1.0 if team == "home" else -1.0)


def lane(team: str, y: float) -> int:
    """Indice du couloir (0 à 4, dans l'ordre de `LANES`) d'un point en `y`, vu par `team`. Une limite appartient au
    couloir le plus proche de l'axe."""
    side = lateral(team, y)
    if side < -WIDE_EDGE_M:
        return 0
    if side < -HALF_SPACE_EDGE_M:
        return 1
    if side <= HALF_SPACE_EDGE_M:
        return 2
    return 3 if side <= WIDE_EDGE_M else 4


def lane_counts(team: str, ys: Iterable[float]) -> list[int]:
    """Nombre de points dans chaque couloir, vus par `team`."""
    counts = [0] * len(LANES)
    for y in ys:
        counts[lane(team, y)] += 1
    return counts


def half_space(team: str, home_y: float, ball_y: float) -> int:
    """Demi-espace d'un joueur parti en `home_y` (ticket v2-realisme/09c) : celui du côté de sa place de départ ; parti dans
    l'axe (1 m ou moins), celui du côté du ballon (à gauche si le ballon est lui aussi dans l'axe)."""
    side = lateral(team, home_y)
    if abs(side) <= 1.0:
        side = lateral(team, ball_y)
    return DEMI_ESPACES[1] if side > 0.0 else DEMI_ESPACES[0]


def into_lane(team: str, point: Vec2, index: int, margin_m: float = 1.0) -> Vec2:
    """`point` ramené latéralement dans le couloir `index` (vu par `team`), à `margin_m` au moins de ses bords ; inchangé
    s'il y est déjà (ticket v2-realisme/09c : point de départ de la recherche d'espace d'un rôle de demi-espace)."""
    edges = (-PITCH_WIDTH_M / 2.0, *LANE_EDGES_M, PITCH_WIDTH_M / 2.0)
    low, high = edges[index] + margin_m, edges[index + 1] - margin_m
    side = min(max(lateral(team, point.y), low), high)
    return Vec2(point.x, PITCH_WIDTH_M / 2.0 + side * (1.0 if team == "home" else -1.0))


def outside_lanes_held(counts: list[int]) -> bool:
    """Les deux couloirs extérieurs ont-ils chacun au moins un joueur ?"""
    return all(counts[i] > 0 for i in EXTERIEURS)
