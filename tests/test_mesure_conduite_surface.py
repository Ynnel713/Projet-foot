"""Relevé de la conduite près de la surface (ticket v2-realisme/54) : lignes d'un match lues dans une trace construite,
tranches et conduites ajoutées, analyse, et moteur inchangé par le relevé."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from scripts.mesure_conduite_surface import (QUANTILES, added_by_tranche, analyse, bounds, depth, goal_distance, play,
                                             rows, tranche)
from v2engine.geometry import Vec2
from v2engine.trace import BUT


def _trace(points, shots=(), goals=()):
    """`points` = (seconde, porteur, x, y) ; A et B à domicile (attaquent vers x = 105), X à l'extérieur."""
    track = [SimpleNamespace(minute=t / 60.0, holder=h, position=Vec2(x, y)) for t, h, x, y in points]
    players = [SimpleNamespace(name=n, team=team) for n, team in (("A", "home"), ("B", "home"), ("X", "away"))]
    events = [SimpleNamespace(kind=BUT, minute=t / 60.0, team=team) for t, team in goals]
    shot_events = [SimpleNamespace(minute=t / 60.0, team=team, player=p, x=x, y=y, xg=xg, origin=o, outcome=out)
                   for t, team, p, x, y, xg, o, out in shots]
    return SimpleNamespace(ball_track=track, ticks=[SimpleNamespace(players=players)], events=events,
                           shots=shot_events)


def _record(t, kind, value, x, player="A", team="home"):
    return {"instant": t, "équipe": team, "joueur": player, "type": kind, "annoncée": value, "départ": (x, 34.0)}


def test_depth_and_goal_distance() -> None:
    assert depth("home", Vec2(90.0, 34.0)) == pytest.approx(15.0)
    assert depth("away", Vec2(20.0, 10.0)) == pytest.approx(20.0)
    assert goal_distance("home", 94.0, 34.0) == pytest.approx(11.0)
    assert goal_distance("away", 0.0, 30.0) == pytest.approx(4.0)


def test_rows_of_a_constructed_match() -> None:
    """Conduite à 15 m du but suivie d'un tir à 2 s et d'un but à 2,5 s ; passe au milieu sans suite."""
    trace = _trace([(0.0, "A", 90, 34), (1.0, "A", 93, 34), (2.0, None, 95, 34), (2.5, None, 105, 34),
                    (10.0, "B", 50, 34), (10.5, None, 52, 34), (11.5, "A", 60, 34)],
                   shots=[(2.0, "home", "A", 95.0, 34.0, 0.3, "dribble", "but")], goals=[(2.5, "home")])
    records = [_record(0.0, "conduite", 0.12, 90.0), _record(10.0, "passe au sol", 0.02, 50.0, player="B")]
    log = [(0.0, "A", "home", "dribble", 1.5), (0.5, "A", "home", "dribble", 2.5), (1.9, "A", "home", "shot", 3.1),
           (10.0, "B", "home", "pass", 4.0)]
    out = rows(trace, records, log)
    carry = out["conduites"][0]
    assert carry[:5] == [0.12, pytest.approx(15.0), True, True, 0.3]
    assert carry[5] is False  # tir : la conduite n'est pas perdue
    assert carry[6:] == [1.5, 2.5]  # adversaire au départ, puis à la décision suivante (0,5 s)
    assert out["passes au sol"][0] == [0.02, pytest.approx(55.0), False, False, None]
    shot = out["tirs"][0]
    assert shot[0] == pytest.approx(10.0) and shot[1] is True and shot[4] is True
    assert shot[5] == 3.1  # défenseur le plus proche à la décision de tir appariée
    assert shot[6] is True and shot[7] == 0.12  # conduite de l'équipe dans les 5 s avant le tir


def _match(i, values, goals=0):
    carries = [[v, 20.0, False, False, None, False, 2.0, 2.0] for v in values]
    return {"match": i, "buts": goals, "conduites": carries, "passes au sol": [], "tirs": []}


def test_tranches_and_added_carries() -> None:
    reference = [_match(0, [0.01, 0.02, 0.03, 0.04, 0.05]), _match(1, [0.01, 0.02, 0.03, 0.04, 0.05])]
    edges = bounds(reference)
    assert len(edges) == QUANTILES - 1
    assert [tranche(v, edges) for v in (0.0, 0.06)] == [0, QUANTILES - 1]
    trial = [_match(0, [0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07]), _match(1, [0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07])]
    out = added_by_tranche(reference, trial, edges)
    assert out["matchs appariés"] == 2
    assert "Q5 100.0%" in out["part des conduites ajoutées par tranche"]
    assert out["hypothèse 1 : conduites ajoutées concentrées en Q5 (au moins 40 %)"] is True
    # toutes les conduites ajoutées sont en Q5 dans chaque match : intervalle par rééchantillonnage réduit à 100 %
    assert out["part de Q5 dans les conduites ajoutées (IC 95 % par match)"] == "100.0% [100.0% ; 100.0%]"


def test_analyse_runs_on_two_short_matches() -> None:
    results = [play(0, 8.0), play(1, 8.0)]
    out = analyse(results, results)
    assert out["répartition des conduites ajoutées (essai - référence)"]["matchs appariés"] == 2
    assert "tirs et buts (référence)" in out
    assert "part des tirs hors de la surface (IC 95 % par match)" in out["tirs et buts (référence)"]
    assert any(k.startswith("dépossession sans les conduites suivies d'un tir") for k in out["défense du porteur (référence)"])


def test_engine_unchanged_by_the_probe() -> None:
    probed, plain = play(0, 8.0, probe=True), play(0, 8.0, probe=False)
    assert probed["empreinte"] == plain["empreinte"]
    assert probed["conduites"] and probed["passes au sol"]
