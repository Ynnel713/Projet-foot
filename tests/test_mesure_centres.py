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
    """Mêmes empreintes avec et sans relevé : les branchements ne tirent rien et ne changent rien. 5 min de jeu : depuis
    la garde derrière le ballon (report fusion-sur-main/05c), les 3 premières minutes du match 0 n'ont plus d'entrée dans
    la zone ; 5 min en ont 3."""
    probed = play(0, duration_minutes=5.0, probe=True)
    plain = play(0, duration_minutes=5.0, probe=False)
    assert probed["empreinte"] == plain["empreinte"]
    assert probed["compteurs"].get("entrées dans la zone", 0) > 0
    summary = aggregate([probed])
    assert summary["matchs"] == 1 and "centres joués, par équipe et par match" in summary


def test_per_attacker_line_measure_is_recorded() -> None:
    """Mesure par attaquant (ticket v2-realisme/31b) : écart à la ligne relevé à l'entrée, distribution en quartiles.
    8 min de jeu (3 min sur la branche) : sur la base (report fusion-sur-main/05a), les 3 premières minutes du match 0
    ne donnent que 2 écarts, sous les 4 qu'exigent les quartiles ; 8 min en donnent 9."""
    probed = play(0, duration_minutes=8.0, probe=True)
    assert "à l'entrée : ligne du hors-jeu (m)" in probed["valeurs"]
    summary = aggregate([probed])
    assert "à l'entrée : écart à la ligne, par attaquant (m) : quartiles" in summary


def test_line_split_between_ball_and_defence() -> None:
    """Réserve A1 du 31b0 : avant-dernier défenseur et porteur relevés à part de la ligne du hors-jeu. 8 min de jeu :
    depuis l'attaque de la surface (report fusion-sur-main/05b), les 3 premières minutes du match 0 n'ont qu'une entrée,
    sans relevé 1 s après ; 8 min en ont 6."""
    probed = play(0, duration_minutes=8.0, probe=True)
    for key in ("à l'entrée : avant-dernier défenseur (m)", "à l'entrée : porteur (m)",
                "1 s après l'entrée : avant-dernier défenseur (m)"):
        assert key in probed["valeurs"]
    assert sum(c for k, c in probed["compteurs"].items() if k.startswith("à l'entrée : ligne tenue par ")) > 0


def test_paired_retreat_on_the_same_episodes() -> None:
    """Réserve A1 du passage 2 (31b0) : recul de l'avant-dernier défenseur mesuré sur les mêmes passages. 8 min de jeu,
    comme ci-dessus (report fusion-sur-main/05b)."""
    probed = play(0, duration_minutes=8.0, probe=True)
    assert "1 s après l'entrée : recul de l'avant-dernier défenseur depuis l'entrée (m)" in probed["valeurs"]
    assert "1 s après l'entrée : avant-dernier défenseur à l'entrée, mêmes passages (m)" in probed["valeurs"]
