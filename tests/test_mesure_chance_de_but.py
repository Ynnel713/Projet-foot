"""Relevé de la chance de but et du défenseur proche (ticket v2-realisme/56) : couloir à 5 m, pas de conduite,
conversion par zone et décomposition, moteur inchangé."""

from __future__ import annotations

import pytest

from scripts.mesure_chance_de_but import conversion, defender, near_barring, play, steps
from scripts.mesure_defense_surface import ZONES
from v2engine.geometry import Vec2


def test_near_barring() -> None:
    holder = Vec2(80.0, 34.0)
    assert near_barring("home", holder, [Vec2(84.0, 35.0)])  # 4 m devant, dans le couloir
    assert not near_barring("home", holder, [Vec2(90.0, 34.0)])  # 10 m devant
    assert not near_barring("home", holder, [Vec2(83.0, 37.0)])  # hors du couloir
    assert not near_barring("home", holder, [Vec2(78.0, 34.0)])  # derrière
    assert near_barring("away", Vec2(20.0, 34.0), [Vec2(17.0, 34.0)])


def test_steps() -> None:
    decisions = [(0.0, "A", "home", "dribble", 80.0, 34.0, True), (0.5, "A", "home", "dribble", 81.0, 34.0, False),
                 (1.0, "A", "home", "pass", 82.0, 34.0, False), (5.0, "A", "home", "dribble", 50.0, 34.0, False),
                 (6.0, "A", "home", "dribble", 52.0, 34.0, False)]  # 1 s plus tard : hors pas
    out = steps(decisions)
    assert out == [[ZONES[1], True, pytest.approx(1.0), pytest.approx(0.5)],
                   [ZONES[1], False, pytest.approx(1.0), pytest.approx(0.5)]]


def test_conversion_and_decomposition() -> None:
    shots = [[10.0, True, 0.2, "dribble", True], [10.0, True, 0.2, "dribble", False],
             [25.0, False, 0.03, "autre", False], [25.0, False, 0.03, "autre", False]]
    out = conversion([{"match": 0, "tirs": shots}, {"match": 1, "tirs": shots}])
    assert out["conversion dans la surface / repère"] == f"{0.5 / 0.147:.2f}"
    assert out["buts sur tir par match (moteur)"] == 1.0
    assert out["mêmes tirs aux taux réels par zone"] == round(2 * 0.147 + 2 * 0.042, 2)


def test_engine_unchanged_and_defender() -> None:
    probed, plain = play(0, 8.0, probe=True), play(0, 8.0, probe=False)
    assert probed["empreinte"] == plain["empreinte"]
    assert probed["pas"]
    assert "avec / sans défenseur proche, 30 derniers mètres (IC 95 %)" in defender([probed, play(1, 8.0)])
