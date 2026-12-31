"""Durée de réception selon le ballon reçu et Technique (ticket v2-collectif/31c) : un ballon dur, plus rapide que les
6 m/s idéaux (jusqu'à 30 m/s), s'oriente moins souvent ; Technique en compense une part (0,2 / 0,5 / 0,8 à 11 / 55 /
99). Le temps avant la première décision suit, par le contrôle orienté (31b)."""

from __future__ import annotations

import pytest

from v2engine.flux import seed_streams
from v2engine.geometry import Vec2
from v2engine.possession import (hard_ball_share, hard_ball_technique_share, oriented_control_probability,
                                 orients_control, reception_delay_s)
from tests.scenes import player


def _receiver(technique: int, first_touch: int = 55):
    return player("R", **{"First_Touch": first_touch, "Technique": technique})


def _expected_delay(receiver, ball: Vec2) -> float:
    p = oriented_control_probability(receiver, ball)
    return p * reception_delay_s(receiver, oriented=True) + (1.0 - p) * reception_delay_s(receiver, oriented=False)


def test_hardness_runs_from_the_ideal_speed_to_the_fastest_pass() -> None:
    assert hard_ball_share(Vec2(3.0, 0.0)) == 0.0 and hard_ball_share(Vec2(8.0, 0.0)) == 0.0
    assert hard_ball_share(Vec2(19.0, 0.0)) == pytest.approx(0.5)
    assert hard_ball_share(Vec2(30.0, 0.0)) == 1.0 and hard_ball_share(Vec2(40.0, 0.0)) == 1.0
    assert [hard_ball_technique_share(_receiver(n)) for n in (11, 55, 99)] == pytest.approx([0.2, 0.5, 0.8])


def test_validated_example_halfway_to_the_hardest_ball() -> None:
    """Exemple validé par le propriétaire : First Touch 55, ballon à mi-chemin du plus dur (18 m/s quand le ballon idéal
    arrivait à 6, 19 depuis qu'il arrive à 8, `format-court/03b`) ; Technique 11 / 55 / 99 : chance d'orienter
    30 / 37,5 / 45 %, temps moyen 1,972 / 1,87 / 1,768 s (contrôle ramené de 2,3 à 1,7 s au L206 ;
    validés à 2,668 / 2,53 / 2,392 s, même loi) ; ballon idéal, 8 m/s : 50 %, 1,7 s."""
    ball = Vec2(19.0, 0.0)
    for technique, chance, delay in ((11, 0.30, 1.972), (55, 0.375, 1.87), (99, 0.45, 1.768)):
        receiver = _receiver(technique)
        assert oriented_control_probability(receiver, ball) == pytest.approx(chance)
        assert _expected_delay(receiver, ball) == pytest.approx(delay)
    for technique in (11, 99):
        assert oriented_control_probability(_receiver(technique), Vec2(8.0, 0.0)) == pytest.approx(0.5)


def test_faster_ball_longer_reception_higher_technique_shorter() -> None:
    """Critères du ticket, en scène contrôlée."""
    receiver = _receiver(55)
    delays = [_expected_delay(receiver, Vec2(v, 0.0)) for v in (8.0, 12.0, 18.0, 24.0, 30.0)]
    assert delays == sorted(delays) and delays[0] < delays[-1]
    fast = Vec2(24.0, 0.0)
    assert _expected_delay(_receiver(99), fast) < _expected_delay(_receiver(55), fast) < _expected_delay(_receiver(11), fast)


def test_the_draws_follow_the_law() -> None:
    receiver, ball = _receiver(55), Vec2(19.0, 0.0)
    seed_streams(7)
    share = sum(orients_control(receiver, ball) for _ in range(4000)) / 4000
    assert share == pytest.approx(0.375, abs=0.025)
