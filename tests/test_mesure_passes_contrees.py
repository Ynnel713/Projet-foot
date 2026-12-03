"""Relevé des passes au sol contrées au départ (ticket v2-realisme/45) : géométrie, classement des hypothèses, et
moteur inchangé par le relevé."""

from __future__ import annotations

import pytest

from scripts.mesure_passes_contrees import (MOVED, NOT_BEST, UNCOUNTED, UNSEEN, VALUED, aggregate, axis_geometry, band,
                                            calibration_bin, DIST_BANDS, flags, hypothesis, play, zone)
from v2engine.geometry import Vec2


def test_axis_geometry() -> None:
    dist, along, gap, angle = axis_geometry(Vec2(0.0, 0.0), Vec2(10.0, 0.0), Vec2(2.0, 1.0))
    assert along == pytest.approx(2.0) and gap == pytest.approx(1.0)
    assert dist == pytest.approx(5 ** 0.5) and angle == pytest.approx(26.565, abs=1e-3)
    assert axis_geometry(Vec2(0.0, 0.0), Vec2(10.0, 0.0), Vec2(-1.0, 0.0))[3] == pytest.approx(180.0)  # derrière


def test_classes() -> None:
    assert zone("home", 20.0) == "près de son but (35 m)" and zone("away", 20.0) == "près du but adverse (35 m)"
    assert zone("home", 50.0) == "milieu"
    assert band(1.5, DIST_BANDS) == "1-2 m" and band(9.0, DIST_BANDS) == "5 m et plus"
    assert calibration_bin(1.0) == "0.9-1.0" and calibration_bin(0.15) == "0.1-0.2"


def _rec(**opp) -> dict:
    base = {"écart décision": 0.2, "écart frappe": 0.1, "coût réel": 0.6, "coût perçu": 0.6, "non vu": False}
    return {"contre": "X", "meilleure": True, "adversaires": {"X": dict(base, **opp)}}


def test_hypothesis_priority() -> None:
    assert hypothesis(_rec(**{"écart décision": 1.5, "écart frappe": 0.3, "coût réel": 0.05})) == MOVED
    assert hypothesis(_rec(**{"coût réel": 0.03, "non vu": True})) == UNCOUNTED
    assert hypothesis(_rec(**{"non vu": True})) == UNSEEN
    assert hypothesis(_rec(**{"coût perçu": None})) == UNSEEN  # absent de sa perception
    assert hypothesis(_rec(**{"coût perçu": 0.2})) == UNSEEN  # vu, mais cru bien moins gênant
    assert hypothesis(_rec(**{"coût réel": 0.15, "coût perçu": 0.1})) == VALUED  # risque faible mais compté et vu
    assert hypothesis(dict(_rec(), meilleure=False)) == NOT_BEST
    assert hypothesis(_rec()) == VALUED
    assert hypothesis({"contre": None, "adversaires": {}}) is None
    both = dict(_rec(**{"non vu": True}), meilleure=False)
    assert flags(both) == [UNSEEN, NOT_BEST]  # cumulables


def test_probe_leaves_the_match_unchanged() -> None:
    """Mêmes empreintes avec et sans relevé : les branchements ne tirent rien et ne changent rien (8 min de jeu)."""
    probed = play(0, duration_minutes=8.0, probe=True)
    plain = play(0, duration_minutes=8.0, probe=False)
    assert probed["empreinte"] == plain["empreinte"]
    assert probed["passes"], "aucune passe au sol relevée en 8 min"
    assert all(p["premier"] in (None, "adversaire", "cible", "coéquipier") for p in probed["passes"])
    summary = aggregate([probed])
    assert summary["matchs"] == 1 and "hypothèse retenue (par priorité)" in summary
