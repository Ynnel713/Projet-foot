"""Alignement de la dernière ligne (ticket v2-realisme/L54a, ligne 18 de la porte 2)."""

import pytest

from scripts import sonde_alignement_ligne as sonde
from v2engine import match


def test_the_spread_is_the_median_minus_the_deepest_back() -> None:
    assert sonde.spread([30.0, 30.0, 30.0, 30.0]) == 0.0
    assert sonde.spread([25.0, 30.0, 31.0, 32.0]) == pytest.approx(5.5)
    assert sonde.spread([30.0, 30.0, 30.0, 42.0]) == 0.0  # un central sorti presser ne désaligne pas la ligne
    assert sonde.spread([30.0, 31.0]) is None
    assert sonde.depth("home", 20.0) == 20.0 and sonde.depth("away", 85.0) == pytest.approx(20.0)


def test_only_an_attacker_between_the_last_two_defenders_is_kept_onside() -> None:
    line = [20.0, 30.0, 31.0, 45.0]
    assert sonde.kept_onside(line, [25.0], 60.0) == 1
    assert sonde.kept_onside(line, [19.0], 60.0) == 0  # hors-jeu quand même
    assert sonde.kept_onside(line, [29.9], 60.0) == 0  # à hauteur de l'avant-dernier : en jeu sans le plus reculé
    assert sonde.kept_onside(line, [35.0], 60.0) == 0
    assert sonde.kept_onside(line, [25.0], 24.0) == 0  # derrière le ballon : en jeu de toute façon
    assert sonde.kept_onside([54.0, 58.0], [55.0], 70.0) == 0  # hors de la moitié défendue


def test_the_probe_restores_the_engine_and_reads_a_short_match() -> None:
    before = match.pass_launch, match._play_restart
    out = sonde.play(0, duration_minutes=2.0)
    assert (match.pass_launch, match._play_restart) == before
    assert out["relevés"] + out["relevés à 25 m ou moins"] > 0 and out["passes"] > 0
