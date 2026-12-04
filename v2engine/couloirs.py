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
from v2engine.geometry import PITCH_WIDTH_M

__all__ = ["AXE", "EXTERIEURS", "LANES", "LANE_EDGES_M", "lane", "lane_counts", "lateral", "outside_lanes_held"]

# Écarts à l'axe (m) qui séparent les couloirs : bord de la surface de but, bord de la surface de réparation.
HALF_SPACE_EDGE_M = GOAL_AREA_WIDTH_M / 2.0  # 9,16 m
WIDE_EDGE_M = PENALTY_AREA_WIDTH_M / 2.0  # 20,16 m
LANE_EDGES_M = (-WIDE_EDGE_M, -HALF_SPACE_EDGE_M, HALF_SPACE_EDGE_M, WIDE_EDGE_M)
LANES = ("extérieur gauche", "demi-espace gauche", "axe", "demi-espace droit", "extérieur droit")
EXTERIEURS = (0, 4)  # indices des deux couloirs extérieurs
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


def outside_lanes_held(counts: list[int]) -> bool:
    """Les deux couloirs extérieurs ont-ils chacun au moins un joueur ?"""
    return all(counts[i] > 0 for i in EXTERIEURS)
