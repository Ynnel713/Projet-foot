"""Relevé des pertes près de son but (ticket v2-realisme/44) : géométrie et classement des pertes, et moteur inchangé
par le relevé."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from scripts.mesure_pertes import (aggregate, calibration_bin, family, from_own_goal, goal_cause, loss_type, place,
                                   play, pressure_class)


def test_own_goal_distance_and_place() -> None:
    assert from_own_goal("home", 20.0) == pytest.approx(20.0)
    assert from_own_goal("away", 85.0) == pytest.approx(20.0)  # l'extérieur défend x = 105
    assert place("home", (20.0, 34.0), (30.0, 34.0)) == ("devant", False)
    assert place("away", (85.0, 34.0), (95.0, 34.0)) == ("derrière", False)  # l'extérieur attaque vers x = 0
    assert place("home", (20.0, 34.0), (23.0, 50.0)) == ("à hauteur", True)


def test_classes() -> None:
    assert family("DC") == "central" and family("RWB") == "latéral" and family("BU") == "offensif"
    assert pressure_class(0) == "0" and pressure_class(1) == "1" and pressure_class(3) == "2 ou plus"
    assert calibration_bin(0.87) == "0.8-0.9" and calibration_bin(1.0) == "0.9-1.0" and calibration_bin(0.0) == "0.0-0.1"


def test_loss_type_reads_the_cause() -> None:
    loss = SimpleNamespace(detail="passe interceptée")
    assert loss_type(loss, SimpleNamespace(kind="passe", detail="relance longue")) == "relance longue interceptée"
    assert loss_type(loss, SimpleNamespace(kind="passe", detail=None)) == "passe au sol interceptée"
    assert loss_type(loss, SimpleNamespace(kind="remise", detail="sortie de but")) == \
        "remise en jeu interceptée (sortie de but)"
    assert loss_type(SimpleNamespace(detail="conduite"), None) == "conduite perdue"


def test_goal_cause() -> None:
    base = {"action": "pass", "lofted": False, "chance": 0.6, "sûres": 0, "long jouable": False}
    assert goal_cause({"décision": None}) == "sans décision (réception, tacle)"
    assert goal_cause({"décision": dict(base, lofted=True)}) == "relance longue choisie et perdue"
    assert goal_cause({"décision": dict(base, chance=0.9)}) == "passe sûre perdue (exécution)"
    assert goal_cause({"décision": dict(base, **{"sûres": 2})}) == "choix risqué alors qu'une passe sûre existait"
    assert goal_cause({"décision": dict(base, **{"long jouable": True})}) == "aucune passe sûre, jeu long jouable ignoré"
    assert goal_cause({"décision": base}) == "aucune passe sûre ni jeu long"


def test_probe_leaves_the_match_unchanged() -> None:
    """Mêmes empreintes avec et sans relevé : les branchements ne tirent rien et ne changent rien (8 min de jeu)."""
    probed = play(0, duration_minutes=8.0, probe=True)
    plain = play(0, duration_minutes=8.0, probe=False)
    assert probed["empreinte"] == plain["empreinte"]
    assert probed["décisions"], "aucune décision près de son but relevée en 8 min"
    summary = aggregate([probed])
    assert summary["matchs"] == 1 and "pertes par type" in summary
