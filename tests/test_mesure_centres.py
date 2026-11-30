"""Relevé des centres (ticket v2-realisme/31a) : géométrie des zones relevées, et moteur inchangé par le relevé."""

from __future__ import annotations

import pytest

from scripts.mesure_centres import aggregate, at_edge, box_distance, play, zone_distance
from v2engine.geometry import Vec2


def test_zone_distance_home_attacks_right() -> None:
    assert zone_distance("home", Vec2(90.0, 5.0)) == 0.0  # dans la zone (15 m de la ligne, côté touche)
    assert zone_distance("home", Vec2(60.0, 5.0)) == pytest.approx(10.0)  # 45 m de la ligne : 10 m trop loin
    assert zone_distance("home", Vec2(90.0, 34.0)) == pytest.approx(20.16)  # dans l'axe : 20,16 m vers la touche
    assert zone_distance("away", Vec2(15.0, 63.0)) == 0.0  # l'extérieur attaque vers x = 0


def test_box_distance_and_edge() -> None:
    assert box_distance("home", Vec2(100.0, 34.0)) == 0.0
    assert box_distance("home", Vec2(83.5, 34.0)) == pytest.approx(5.0)
    assert at_edge("home", Vec2(85.0, 34.0))  # 20 m de la ligne, dans l'axe
    assert not at_edge("home", Vec2(95.0, 34.0))  # dans la surface
    assert not at_edge("home", Vec2(85.0, 5.0))  # hors de la largeur de la surface
    assert at_edge("away", Vec2(20.0, 30.0))


def test_probe_leaves_the_match_unchanged() -> None:
    """Mêmes empreintes avec et sans relevé : les branchements ne tirent rien et ne changent rien."""
    probed = play(0, duration_minutes=3.0, probe=True)
    plain = play(0, duration_minutes=3.0, probe=False)
    assert probed["empreinte"] == plain["empreinte"]
    assert probed["compteurs"].get("entrées dans la zone", 0) > 0
    summary = aggregate([probed])
    assert summary["matchs"] == 1 and "centres joués, par équipe et par match" in summary
