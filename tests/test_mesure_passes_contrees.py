"""Relevé des passes au sol contrées au départ (ticket v2-realisme/45) : géométrie, classement des hypothèses, et
moteur inchangé par le relevé."""

from __future__ import annotations

import pytest

from scripts.mesure_passes_contrees import (MOVED, NOT_BEST, UNCOUNTED, UNSEEN, VALUED, aggregate, axis_geometry, band,
                                            calibration_bin, DIST_BANDS, flags, hypothesis, near_passer_fit, noise_profile, play,
                                            zone)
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
    assert hypothesis(_rec(**{"non vu": True})) == VALUED  # hors du champ mais perçu à son coût (senti, 48 ; 49)
    assert hypothesis(_rec(**{"non vu": True, "coût perçu": 0.1})) == UNSEEN  # hors du champ et mal perçu
    assert hypothesis(_rec(**{"coût perçu": None})) == UNSEEN  # absent de sa perception
    assert hypothesis(_rec(**{"coût perçu": 0.2})) == UNSEEN  # vu, mais cru bien moins gênant
    assert hypothesis(_rec(**{"coût réel": 0.15, "coût perçu": 0.1})) == VALUED  # risque faible mais compté et vu
    assert hypothesis(dict(_rec(), meilleure=False)) == NOT_BEST
    assert hypothesis(_rec()) == VALUED
    assert hypothesis({"contre": None, "adversaires": {}}) is None
    both = dict(_rec(**{"coût perçu": 0.1}), meilleure=False)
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


def test_near_passer_fit_counts_first_toucher_by_gap() -> None:
    """Ticket 47 : part des adversaires près du passeur premiers au contact, par tranche fine d'écart."""
    def opp(along, gap):
        return {"avancée frappe": along, "écart frappe": gap}
    pool = [{"premier joueur": "A", "contre": "A", "adversaires": {"A": opp(1.0, 1.1), "B": opp(2.0, 1.4)}},
            {"premier joueur": "C", "contre": None, "adversaires": {"C": opp(2.5, 1.2), "D": opp(4.0, 0.2)}}]
    cells = next(iter(near_passer_fit(pool).values()))
    assert cells["1-1,25 m"] == "1.000 / 0.500 (n = 2)"  # A (contré dans les 0,3 s) et C (premier plus tard)
    assert cells["1,25-1,5 m"] == "0.000 / 0.000 (n = 1)"  # B jamais premier
    assert "0-0,5 m" not in cells  # D au-delà de 3 m d'avancée : hors du relevé


def test_noise_profile_counts_choices_that_are_not_the_best() -> None:
    """Ticket 50 : part des passes qui ne sont pas le meilleur choix, par bande, et profil des passes contrées par
    bruit de décision."""
    def rec(best, decisions, options, contre=None, hyp=None):
        return {"meilleure": best, "decisions": decisions, "composure": 50.0, "pression": "1", "options": options,
                "contre": contre, "hypothèse": hyp, "meilleur type": "dribble", "erreur": 0.4, "chance réelle": 0.7,
                "gêne": 0.5}
    pool = [rec(True, 30.0, 3), rec(False, 30.0, 12, "X", NOT_BEST), rec(False, 80.0, 12), rec(True, 80.0, 20)]
    out = noise_profile(pool)
    assert out["pas le meilleur choix, par Decisions"] == {"0-40": "1 / 2 (50.0%)", "75-100": "1 / 2 (50.0%)"}
    assert out["pas le meilleur choix, par nombre d'options"]["11-15"] == "2 / 2 (100.0%)"
    assert out["contrées par bruit, par Decisions"] == {"0-40": "1 / 1 (100.0%)"}
    assert out["contrées par bruit, meilleur choix réel"] == {"dribble": "1 / 1 (100.0%)"}
