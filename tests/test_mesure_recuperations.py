"""Relevé des récupérations hautes (ticket v2-realisme/57e) : joueurs derrière le ballon, agrégation sur des lignes
construites, durée sous pression, moteur inchangé avec le relevé."""

from __future__ import annotations

from scripts.mesure_recuperations import (PLAYED, RECOVERED, RELEASED, behind_ball, defence, play, pressure,
                                          recoveries)


def test_behind_ball_depends_on_the_defended_goal() -> None:
    assert behind_ball("home", 50.0, [10.0, 40.0, 60.0]) == 2  # `home` défend x = 0
    assert behind_ball("away", 50.0, [10.0, 40.0, 60.0]) == 1


def _match(m: int) -> dict:
    # 4 récupérations hautes (dont 2 terminées par un tir, 1 but), 1 basse avec tir
    rows = [[20.0, 1, 1, 4.0, 3, 2, "dribble", 14.0], [35.0, 1, 0, 8.0, 5, 4, "récupération", 20.0],
            [38.0, 0, 0, None, 6, None, None, None], [10.0, 0, 0, None, 2, None, None, None],
            [80.0, 1, 0, 12.0, 9, 7, "dribble", 18.0]]
    return {"match": m, "récupérations": rows, "servis derrière le ballon": [6, 6],
            "sous pression": [[0.4, RELEASED], [1.2, RECOVERED], [2.5, PLAYED], [0.8, PLAYED]]}


def test_recoveries_on_built_rows() -> None:
    out = recoveries([_match(m) for m in range(4)])
    assert out["récupérations hautes par match (repère 11,5 à 16,7)"].startswith("4.0")
    assert out["part terminée par un tir (repère 14,9 à 17 %)"].startswith("50.0%")
    assert out["buts par match (repère 0,3, lu 0,6 au plus large)"].startswith("1.00")
    assert out["conversion de ces tirs (repère 13,0 %)"].startswith("50.0%")
    assert out["délai médian récupération-tir (s)"] == 6.0
    assert out["(h) mène trop au tir (21,3 %, IC au-dessus de 17 %)"] is True
    assert out["(g) trop de buts (0,75 par match, IC au-dessus de 0,6)"] is True
    assert out["toutes les récupérations, par distance au but adverse"]["70 m et plus"].startswith("1.0 par match")


def test_defence_gap_on_built_rows() -> None:
    out = defence([_match(m) for m in range(4)])
    # au tir après une récupération (haute ou non) : (2 + 4 + 7) / 3 = 4,33 ; tirs servis : 6 ; écart 1,67
    assert out["derrière le ballon au tir après une récupération"].startswith("4.33")
    assert out["écart (servi - après récupération)"].startswith("1.67")
    assert out["(c) défense absente (écart d'au moins 1 joueur, IC au-dessus de 0)"] is True


def test_pressure_durations_by_outcome() -> None:
    out = pressure([_match(m) for m in range(2)])
    assert out["épisodes par match"] == 4.0
    assert out["toutes issues"].startswith("n = 8 (100%), médiane 1.0 s")
    assert out[RECOVERED].startswith("n = 2 (25%), médiane 1.2 s")


def test_engine_unchanged_with_the_probe() -> None:
    probed, plain = play(0, 8.0, probe=True), play(0, 8.0, probe=False)
    assert probed["empreinte"] == plain["empreinte"]
    assert probed["récupérations"] and probed["sous pression"]
    assert all(r[1] in (0, 1) and r[0] >= 0.0 for r in probed["récupérations"])
