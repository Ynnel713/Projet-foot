"""Décomposition de l'écart au meilleur choix (ticket v2-realisme/51) : couches du choix sur une situation construite,
tirage simulé, et moteur inchangé par le relevé."""

from __future__ import annotations

import numpy as np
import pytest

from scripts.mesure_ecart_meilleur_choix import Situation, aggregate, first_cause, layers, pick, play, simulate

KINDS = ("dribble", "dribble", "pass", "pass")


def _situation(**changes) -> Situation:
    base = dict(kinds=KINDS, real=(1.0, 0.5, 0.8, 0.4), anticipated=(1.0, 0.5, 0.8, 0.4),
                perceived=(1.0, 0.5, 0.8, 0.4), felt=(0.0, 0.0, 0.0, 0.0), sigma=0.1)
    return Situation(**dict(base, **changes))


def test_gap_and_tolerance() -> None:
    s = _situation(real=(1.0, 0.5, 0.95, 0.4))
    assert s.gap(2) == pytest.approx(0.05) and s.is_best(2)  # moins de 10 % perdus : meilleur choix
    assert not s.is_best(1)


def test_layers_follow_each_perception() -> None:
    assert layers(_situation()) == {"a": 0, "p": 0, "pf": 0}
    # Anticipation : la bonne conduite paraît moins bonne que la passe
    assert layers(_situation(anticipated=(0.7, 0.5, 0.8, 0.4), perceived=(0.7, 0.5, 0.8, 0.4)))["a"] == 2
    # adversaires perçus : la passe paraît meilleure, l'Anticipation seule ne trompe pas
    chosen = layers(_situation(perceived=(1.0, 0.5, 1.2, 0.4)))
    assert chosen["a"] == 0 and chosen["p"] == 2
    # erreur gardée : la mauvaise direction retenue (0,5 + 6 × 0,1 > 1,0), la passe la bat ensuite
    chosen = layers(_situation(felt=(0.0, 6.0, 0.0, 0.0)))
    assert chosen["p"] == 0 and chosen["pf"] == 2


def test_pick_engine_structure() -> None:
    values = (1.0, 0.5, 0.8, 0.4)
    assert pick(values, KINDS) == 0
    assert pick(values, KINDS, felt=(-10.0, 0.0, 0.0, 0.0), sigma=0.1) == 2  # conduite 1 retenue, battue par la passe


def test_first_cause() -> None:
    assert first_cause({"a": True, "p": True, "pf": True, "c": True}) is None
    assert first_cause({"a": True, "p": False, "pf": False, "c": False}) == "p"
    assert first_cause({"a": True, "p": True, "pf": True, "c": False}) == "c"
    assert first_cause({"a": False, "p": True, "pf": True, "c": False}) == "a"


def test_simulate() -> None:
    rng = np.random.default_rng(0)
    exact = simulate(_situation(sigma=1e-9), rng)
    assert exact["g"] == 1.0 and exact["g1"] == 1.0 and exact["g conduite"] == 1.0
    # options égales : une conduite retenue contre six passes, chacune son tirage ; en (g1), cinq conduites sur onze
    flat = Situation(kinds=("dribble",) * 5 + ("pass",) * 6, real=(1.0,) * 11, anticipated=(1.0,) * 11,
                     perceived=(1.0,) * 11, felt=(0.0,) * 11, sigma=0.2)
    sims = simulate(flat, np.random.default_rng(1), trials=4000)
    assert sims["g conduite"] == pytest.approx(1 / 7, abs=0.03)
    assert sims["g1 conduite"] == pytest.approx(5 / 11, abs=0.03)


def test_engine_unchanged_and_recalculation_exact() -> None:
    probed, plain = play(0, 8.0, probe=True), play(0, 8.0, probe=False)
    assert probed["empreinte"] == plain["empreinte"]
    assert probed["décisions"] and probed["incohérences"] == 0
    out = aggregate([probed])
    assert out["décisions relevées"] == len(probed["décisions"])
