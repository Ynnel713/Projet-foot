"""Sentir l'adversaire collé au porteur (ticket v2-realisme/48, R1 et C1) : à la décision, le porteur perçoit à sa vraie
place tout adversaire à `SENSED_RADIUS_M` (2 m) ou moins, même hors de son champ de vision ; au-delà, il reste à la place
que sa mémoire lui donne. La mémoire elle-même ne change pas."""

from __future__ import annotations

from dataclasses import replace

from v2engine.geometry import Vec2
from v2engine.perception_memory import SENSED_RADIUS_M, PerceptionMemory
from tests.scenes import player


def _behind(distance_m: float):
    """Porteur face au but adverse ; adversaire vu loin au coup d'envoi, puis venu se coller dans son dos (hors champ)."""
    holder = replace(player("P", x=50.0, y=34.0), facing=Vec2(1.0, 0.0))
    far = player("X", "away", x=30.0, y=34.0)  # vu au départ, immobile : mémorisé ici
    memory = PerceptionMemory([holder, far], 0.0)
    close = replace(far, position=Vec2(50.0 - distance_m, 34.0))  # dans son dos : hors du cône de ± 100°
    memory.update([holder, close], 1.0)
    return memory, holder, close


def test_constant() -> None:
    assert SENSED_RADIUS_M == 2.0


def test_opponent_glued_behind_is_felt_at_his_real_place() -> None:
    memory, holder, close = _behind(1.5)
    assert not memory.is_seen("P", "X", 1.0)  # il ne le voit pas
    (felt,) = memory.perceived_opponents(holder, [close], 1.0)
    assert felt.position == Vec2(48.5, 34.0)  # mais le sent à sa vraie place


def test_opponent_three_metres_behind_stays_where_memory_puts_him() -> None:
    memory, holder, close = _behind(3.0)
    (perceived,) = memory.perceived_opponents(holder, [close], 1.0)
    assert perceived.position == Vec2(30.0, 34.0)  # inchangé : position mémorisée


def test_memory_itself_is_unchanged_by_the_felt_opponent() -> None:
    """Seul le porteur en profite : la mémoire (marquage, ligne défensive) reste sur la vue."""
    memory, holder, _ = _behind(1.5)
    assert memory.perceived_position(holder, "X", 1.0) == Vec2(30.0, 34.0)
    assert memory.age_s("P", "X", 1.0) == 1.0
