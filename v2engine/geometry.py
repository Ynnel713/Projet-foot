"""Géométrie 2D minimale du moteur V2 -- terrain à plat (x/y, pas de hauteur, D-V03), en mètres,
mêmes dimensions que la V1 (`ligue1sim.pitch_geometry`, réutilisé en lecture seule, voir D-V02)."""

from __future__ import annotations

import math
from dataclasses import FrozenInstanceError

from ligue1sim.pitch_geometry import PENALTY_AREA_DEPTH_M, PENALTY_AREA_WIDTH_M, PITCH_LENGTH_M, PITCH_WIDTH_M

__all__ = ["PITCH_LENGTH_M", "PITCH_WIDTH_M", "Vec2", "clamp_to_pitch", "in_penalty_area"]


class Vec2:
    """Vecteur 2D immuable. Classe à `__slots__` plutôt que dataclass gelée (ticket acceleration-v2/01a) : construction
    environ 40 % moins chère, des dizaines de millions de `Vec2` par match. Mêmes `repr`, égalité, hachage et refus
    d'affectation (`FrozenInstanceError`) que la dataclass gelée d'avant ; mêmes opérations flottantes, dans le même
    ordre (résultats identiques bit à bit)."""

    __slots__ = ("x", "y")
    __match_args__ = ("x", "y")

    def __init__(self, x: float, y: float) -> None:
        _SET_X(self, x)  # écriture directe du slot : `__setattr__` refuse toute affectation
        _SET_Y(self, y)

    def __setattr__(self, name: str, value) -> None:
        raise FrozenInstanceError(f"cannot assign to field {name!r}")

    def __delattr__(self, name: str) -> None:
        raise FrozenInstanceError(f"cannot delete field {name!r}")

    def __repr__(self) -> str:
        return f"Vec2(x={self.x!r}, y={self.y!r})"

    def __eq__(self, other: object) -> bool:
        if other.__class__ is self.__class__:
            return (self.x, self.y) == (other.x, other.y)
        return NotImplemented

    def __hash__(self) -> int:
        return hash((self.x, self.y))

    def __reduce__(self):  # copie et pickle (processus de `bench_series`) sans passer par `__setattr__`
        return (Vec2, (self.x, self.y))

    def __add__(self, other: Vec2) -> Vec2:
        return Vec2(self.x + other.x, self.y + other.y)

    def __sub__(self, other: Vec2) -> Vec2:
        return Vec2(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar: float) -> Vec2:
        return Vec2(self.x * scalar, self.y * scalar)

    __rmul__ = __mul__

    def length(self) -> float:
        return math.hypot(self.x, self.y)

    def normalized(self) -> Vec2:
        length = self.length()
        return Vec2(self.x / length, self.y / length) if length > 1e-9 else Vec2(0.0, 0.0)

    def distance_to(self, other: Vec2) -> float:
        return math.hypot(self.x - other.x, self.y - other.y)


_SET_X = Vec2.x.__set__
_SET_Y = Vec2.y.__set__


def clamp_to_pitch(position: Vec2) -> Vec2:
    """Empêche un joueur ou le ballon de sortir du rectangle du terrain -- simplification
    volontaire de la Phase 1 (pas de sortie en touche/remise en jeu modélisée).
    Chemin chaud (ticket acceleration-v2/01a) : comparaisons qui rendent exactement `min(max(v, 0.0), borne)` (même
    choix d'opérande, NaN et zéro signé compris) ; le point déjà dans le terrain est rendu tel quel (`Vec2` immuable)."""
    x, y = position.x, position.y
    cx = 0.0 if 0.0 > x else x
    cx = PITCH_LENGTH_M if PITCH_LENGTH_M < cx else cx
    cy = 0.0 if 0.0 > y else y
    cy = PITCH_WIDTH_M if PITCH_WIDTH_M < cy else cy
    if cx is x and cy is y and position.__class__ is Vec2:
        return position
    return Vec2(cx, cy)


def in_penalty_area(team: str, position: Vec2) -> bool:
    """`position` est-elle dans la surface de réparation que `team` attaque ? (`home` attaque vers x = 105)"""
    depth = PITCH_LENGTH_M - position.x if team == "home" else position.x
    return depth <= PENALTY_AREA_DEPTH_M and abs(position.y - PITCH_WIDTH_M / 2.0) <= PENALTY_AREA_WIDTH_M / 2.0
