"""Relevé de la défense de la surface (ticket v2-realisme/55) : zones, couloir du but, épisodes de conduite, tir du
tireur, analyse, et moteur inchangé par le relevé (tacles compris)."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from scripts.mesure_defense_surface import ZONES, analyse, barring, episodes, play, shooter_rows, zone
from scripts.mesure_valeur_conduites import Track
from v2engine.geometry import Vec2


def test_zones() -> None:
    assert zone("home", Vec2(95.0, 34.0)) == ZONES[0]  # surface adverse
    assert zone("home", Vec2(80.0, 5.0)) == ZONES[1]  # 25 m du but, hors surface
    assert zone("home", Vec2(50.0, 34.0)) == ZONES[2]  # 55 m
    assert zone("away", Vec2(10.0, 34.0)) == ZONES[0]
    assert zone("home", Vec2(20.0, 34.0)) == ZONES[3]


def test_barring_corridor() -> None:
    holder = Vec2(80.0, 34.0)  # « home » attaque vers (105, 34)
    assert barring("home", holder, [Vec2(90.0, 35.5)]) == 1  # devant, à 1,5 m de la ligne
    assert barring("home", holder, [Vec2(90.0, 37.0)]) == 0  # à 3 m de la ligne
    assert barring("home", holder, [Vec2(75.0, 34.0)]) == 0  # derrière le porteur
    assert barring("away", Vec2(30.0, 34.0), [Vec2(10.0, 34.0), Vec2(20.0, 33.0)]) == 2


def _track(points):
    track = [SimpleNamespace(minute=t / 60.0, holder=h, position=Vec2(x, y)) for t, h, x, y in points]
    players = [SimpleNamespace(name=n, team=team) for n, team in (("A", "home"), ("X", "away"))]
    return Track(SimpleNamespace(ball_track=track, ticks=[SimpleNamespace(players=players)], events=[]))


def test_episodes() -> None:
    """Trois conduites puis un tir (même épisode) ; une conduite isolée au milieu, perdue."""
    decisions = [(0.0, "A", "home", "dribble", 80.0, 34.0, 0), (0.5, "A", "home", "dribble", 82.0, 34.0, 0),
                 (1.0, "A", "home", "dribble", 84.0, 34.0, 1), (1.5, "A", "home", "shot", 86.0, 34.0, 1),
                 (10.0, "A", "home", "dribble", 50.0, 34.0, 1)]
    track = _track([(10.0, "A", 50, 34), (10.5, "A", 51, 34), (11.0, "X", 52, 34)])
    out = episodes(decisions, track)
    assert out[0] == [ZONES[1], pytest.approx(6.0), pytest.approx(1.5), "tir"]
    assert out[1] == [ZONES[2], pytest.approx(1.0), pytest.approx(1.5), "perte"]


def test_shooter_rows() -> None:
    trace = SimpleNamespace(shots=[SimpleNamespace(minute=2.0 / 60.0, player="A", x=90.0, y=34.0, quality=0.2,
                                                   outcome="but", xg=0.18)])
    decisions = [(0.5, "A", "home", "dribble", 84.0, 34.0, 0), (1.0, "A", "home", "dribble", 87.0, 34.0, 0)]
    assert shooter_rows(trace, decisions) == [[0.2, True, 0.18, True, pytest.approx(6.0)]]
    assert shooter_rows(trace, [])[0][3:] == [False, 0.0]


def test_engine_unchanged_and_analyse() -> None:
    # 12 min : depuis la largeur tenue (v2-realisme/09b, lot L04), 8 et 10 min des matchs 0 et 1 n'ont plus d'épisode de
    # l'une des familles dont `analyse` fait la moyenne (même cause que `test_mesure_centres`) ; 15 min depuis la passe
    # d'anticipation (lot v2-collectif/L40b) : à 12 min, le match 1 n'a plus d'épisode de l'une d'elles
    probed, plain = play(0, 15.0, probe=True), play(0, 15.0, probe=False)
    assert probed["empreinte"] == plain["empreinte"]  # enveloppe du tacle comprise
    assert probed["épisodes"] and probed["barrés"]
    out = analyse([probed, play(1, 15.0)])
    assert out["matchs"] == 2 and "tirs" in out
