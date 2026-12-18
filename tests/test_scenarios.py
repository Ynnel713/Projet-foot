"""Runner de scénarios en fenêtre observée (lot methode/SCE-01, DEC-117) : lecture de la trace, sans match joué."""

import math

from scripts.scenarios import (compare, depth_from_own_goal, fingerprint, group_of, match_record, score_at,
                               window_metrics, window_start)
from v2engine.geometry import Vec2
from v2engine.trace import BallPoint, BallSnapshot, FoulEvent, GoalEvent, MatchTrace, PlayerSnapshot, Tick

L = 105.0


def _trace() -> MatchTrace:
    """Deuxième période commencée à la minute moteur 47 (2 min de temps additionnel en 1re) : la 85e jouée tombe à la
    minute moteur 87. `home` mène 1-0 à la fenêtre, `away` égalise à la minute moteur 88."""
    t = MatchTrace(home="A", away="B", tick_seconds=1.0)
    t.second_half_start_minute = 47.0
    t.goals = [GoalEvent(minute=30.0, team="home"), GoalEvent(minute=88.0, team="away")]
    t.home_goals, t.away_goals = 1, 1
    t.fouls = [FoulEvent(80.0, "away", "b1", "a1", 50, 30, "careless", "coup franc"),
               FoulEvent(87.5, "away", "b1", "a1", 50, 30, "careless", "coup franc"),
               FoulEvent(88.5, "home", "a1", "b1", 50, 30, "careless", "coup franc")]
    for minute in (86.0, 87.0, 88.0, 89.0):
        players = (PlayerSnapshot("gk_a", "home", "GK", Vec2(5.0, 34.0)),
                   PlayerSnapshot("a1", "home", "DC", Vec2(20.0 if minute < 89.0 else 50.0, 30.0)),
                   PlayerSnapshot("gk_b", "away", "GK", Vec2(70.0, 34.0)),  # hors de sa surface
                   PlayerSnapshot("b1", "away", "ST", Vec2(30.0, 30.0)))  # à 75 m de sa ligne
        t.ticks.append(Tick(minute, players, BallSnapshot(Vec2(50.0, 34.0))))
    t.ball_track = [BallPoint(86.5, Vec2(50, 34), holder="b1"),  # avant la fenêtre : ignoré
                    BallPoint(87.0, Vec2(50, 34), holder="a1"), BallPoint(87.5, Vec2(50, 34), holder="a1"),
                    BallPoint(88.0, Vec2(50, 34), holder="b1"), BallPoint(88.5, Vec2(50, 34), dead=True),
                    BallPoint(89.0, Vec2(50, 34), holder=None)]
    return t


def test_window_start_skips_first_half_added_time():
    assert window_start(_trace(), 85.0) == 87.0
    assert window_start(MatchTrace(home="A", away="B", tick_seconds=1.0), 85.0) == 85.0  # 2e période non commencée


def test_score_and_group_at_window():
    score = score_at(_trace(), 87.0)
    assert score == {"home": 1, "away": 0}
    assert group_of("home", score) == "mène" and group_of("away", score) == "mené"
    assert group_of("home", {"home": 2, "away": 2}) == "égalité"


def test_depth_from_own_goal_by_side():
    assert depth_from_own_goal("home", 20.0, L) == 20.0
    assert depth_from_own_goal("away", 20.0, L) == 85.0


def test_window_metrics():
    m = window_metrics(_trace(), 87.0, L)
    home, away = m["home"], m["away"]
    assert home["M1 possession"] == 2 / 3 and away["M1 possession"] == 1 / 3  # ballon vivant et tenu seulement
    assert home["M4 temps de jeu effectif"] == 4 / 5 == away["M4 temps de jeu effectif"]
    assert home["M2 joueurs dans ses 30 m"] == 2 / 3  # a1 à 20 m sur les images 87 et 88, à 50 m sur la 89
    assert home["M5 joueurs à plus de 40 m"] == 1 / 3
    assert away["M2 joueurs dans ses 30 m"] == 0.0 and away["M5 joueurs à plus de 40 m"] == 1.0
    assert home["M6 gardien hors de sa surface"] == 0.0 and away["M6 gardien hors de sa surface"] == 1.0
    assert math.isclose(away["M3 fautes par 10 min"], 10.0 / 2.0)  # une faute (87,5) sur 2 min de fenêtre
    assert math.isclose(home["M3 fautes par 10 min"], 10.0 / 2.0)


def test_match_record_and_compare():
    rec = match_record(201, _trace(), 85.0, L)
    assert rec["score à la fenêtre"] == [1, 0] and rec["score final"] == [1, 1]
    assert [t["groupe"] for t in rec["équipes"]] == ["mène", "mené"]
    records = [rec] * 3 + [{**rec, "équipes": [{**t, "groupe": "égalité"} for t in rec["équipes"]]}] * 3
    c = compare(records, "mène")
    assert c["équipes"] == 3 and c["équipes de référence"] == 6 and not c["lisible"]
    m1 = c["mesures"]["M1 possession"]
    assert math.isclose(m1["écart"], 2 / 3 - 0.5)
    assert fingerprint(records) == fingerprint(list(records))
