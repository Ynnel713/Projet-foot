"""Relevé des duels du porteur (ticket v2-realisme/57d) : agrégation sur des lignes construites, tirs non servis au sens
strict, moteur inchangé avec le relevé."""

from __future__ import annotations

from scripts.mesure_defense_surface import ZONES
from scripts.mesure_duels import (FOUL, LOST, MISSED, PASSED, PLAYED, TACKLED, carrier_success, duels, play, shots,
                                  strict_unserved)

BOX, LAST30, MID = ZONES[0], ZONES[1], ZONES[2]


def test_carrier_success_ignores_played_balls() -> None:
    rows = [[BOX, MISSED, True], [BOX, PASSED, False], [BOX, TACKLED, True], [BOX, LOST, False], [BOX, PLAYED, False]]
    assert carrier_success(rows) == 0.5
    assert carrier_success([[BOX, PLAYED, False]]) != carrier_success([[BOX, PLAYED, False]])  # nan : aucun duel décidé


def test_duels_verdicts_on_built_rows() -> None:
    # chaque match : près du but, 3 passés sans tacle, 1 tacle raté, 1 tacle gagné ; au milieu, 1 faute
    match = {"confrontations": [[LAST30, PASSED, False]] * 3 + [[BOX, MISSED, True], [BOX, TACKLED, True],
                                                                 [MID, FOUL, True]],
             "pertes sans confrontation": 2, "tirs": []}
    out = duels([{**match, "match": m} for m in range(4)])
    last30 = out["30 derniers mètres (surface comprise)"]
    assert last30["confrontations par match"] == 5.0
    assert last30["réussite du porteur (repère 36.7% à 52%)"].startswith("80.0%")
    assert last30["part sans tacle tenté (confrontations décidées)"].startswith("60.0%")
    assert last30["réussite du tacle tenté"].startswith("50.0%")
    assert out["(d) le porteur gagne trop (65 %, IC au-dessus de 52 %)"] is True
    assert out["(t) le défenseur ne tente pas (au moins 50 % sans tacle)"] is True
    assert out["pertes en conduite sans confrontation, par match"] == 2.0


def test_strict_unserved_shots() -> None:
    assert strict_unserved(["dribble", "récupération", True]) and strict_unserved(["rebond", None, False])
    assert not strict_unserved(["dribble", "passe au sol", True]) and not strict_unserved(["centre", None, True])
    rows = [["dribble", "passe au sol", True], ["dribble", "récupération", False], ["récupération", None, True],
            ["passe au sol", None, False], ["coup franc", None, True]]
    out = shots([{"match": m, "tirs": rows} for m in range(3)])
    assert out["non servis au sens strict (repère 6,71 %)"].startswith("50.0%")
    assert "(n = 6, 50.0% des tirs en jeu ouvert)" in out["non servis au sens strict (repère 6,71 %)"]
    assert out["conduite après une passe"].startswith("100.0%")


def test_engine_unchanged_with_the_probe() -> None:
    probed, plain = play(0, 8.0, probe=True), play(0, 8.0, probe=False)
    assert probed["empreinte"] == plain["empreinte"]
    assert probed["confrontations"]
    assert all(e[1] in (TACKLED, FOUL, MISSED, LOST, PLAYED, PASSED) for e in probed["confrontations"])
