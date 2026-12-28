"""Diagnostic des face-à-face (lot v2-realisme/L100) : classement des issues et dépassement du gardien, sur des
événements et des joueurs synthétiques (aucun match joué)."""

import random

import pytest

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.diagnostic_face_a_face import Episode, FaceDiagnostic, MatchReading, band, direction, free_angle, geometry, play
from scripts.mesure_valeur_conduites import AUDIT_SEED
from v2engine import match
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState
from v2engine.shooting import FUMBLED, HELD, PARRIED
from v2engine.trace import ARRET, BUT, CONTOURNEMENT, FAUTE, PASSE, PERTE, PLONGEON, TIR, TraceEvent


def _player(name, team, x, y=34.0, poste="BU"):
    return PlayerState(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=Vec2(0.0, 0.0), pace=60.0,
                       acceleration=60.0, stamina=60.0, home_target=Vec2(x, y))


def _event(i, kind, player, other=None, detail=None, team="home"):
    return TraceEvent(i, 0.0, kind, team, player, None, detail, other)


def _episode(events_before=0):
    attacker = _player("att", "home", 90.0)
    keeper = _player("gk", "away", 100.0, poste="GK")
    return Episode(attacker, keeper, events_before, 0.0)


def test_band_limits():
    assert band(5.9) == "moins de 6 m"
    assert band(6.0) == "6 à 11 m"
    assert band(16.5) == "16,5 m et plus"


def test_issue_shot_then_goal_is_a_goal():
    diag, ep = FaceDiagnostic(), _episode()
    events = [_event(0, TIR, "att", detail="en vol"), _event(1, BUT, "att")]
    ep.last_event = 1
    assert diag._issue(ep, events) == ("tir : but", BUT)


def test_issue_shot_then_save_is_not_a_goal():
    diag, ep = FaceDiagnostic(), _episode()
    events = [_event(0, TIR, "att", detail="en vol"), _event(1, ARRET, "gk", team="away")]
    ep.last_event = 1
    assert diag._issue(ep, events)[0] == "tir : sans but"


def test_issue_ball_taken_by_keeper_or_defender():
    diag = FaceDiagnostic()
    ep = _episode()
    ep.last_event = 1
    assert diag._issue(ep, [_event(0, PERTE, "att", other="gk")])[0] == "ballon pris par le gardien"
    assert diag._issue(ep, [_event(0, PERTE, "att", other="dc")])[0] == "ballon pris par un défenseur"


def test_issue_keeper_dive():
    """Plongeon gagné : ballon pris par le gardien ; raté : l'issue est ce qui suit ; contre un autre porteur : ignoré."""
    diag, ep = FaceDiagnostic(), _episode()
    ep.last_event = 2
    shot = [_event(1, TIR, "att", detail="en vol"), _event(2, BUT, "att")]
    for outcome in (HELD, PARRIED, FUMBLED):
        won = _event(0, PLONGEON, "gk", other="att", detail=outcome, team="away")
        assert diag._issue(ep, [won, *shot]) == ("ballon pris par le gardien", PLONGEON)
    missed = _event(0, PLONGEON, "gk", other="att", detail=match.DIVE_MISSED, team="away")
    assert diag._issue(ep, [missed, *shot]) == ("tir : but", BUT)
    assert diag._issue(ep, [_event(0, PLONGEON, "gk", other="mate", detail=HELD, team="away"), *shot]) == ("tir : but", BUT)


def test_issue_foul_and_pass():
    diag = FaceDiagnostic()
    ep = _episode()
    ep.last_event = 1
    assert diag._issue(ep, [_event(0, FAUTE, "gk", other="att", team="away")])[0] == "faute du gardien"
    assert diag._issue(ep, [_event(0, PASSE, "att", other="mate")])[0] == "passe"


def test_keeper_passed_without_gesture_is_counted():
    """Porteur plus près de la ligne que le gardien, ballon au pied : gardien dépassé, sans geste contre lui."""
    diag = FaceDiagnostic()

    class Ball:
        holder, restart, log = "att", None, None

    keeper = _player("gk", "away", 101.0, poste="GK")
    attacker = _player("att", "home", 95.0)
    diag.open = Episode(attacker, keeper, 0, 0.0)
    attacker.position = Vec2(102.0, 34.5)  # entre le gardien et sa ligne (but en x = 105)
    diag.on_tick(1.0, [attacker, keeper], Ball())
    assert diag.open.passed_gap_m is not None and diag.open.passed_gap_m < 3.0
    events = [_event(0, CONTOURNEMENT, "att", other="dc", detail="réussi"), _event(1, TIR, "att"), _event(2, BUT, "att")]
    diag.end_match(events)
    assert diag.count["gardien dépassé de près, sans geste contre lui"] == 1
    assert diag.count["issue : tir : but"] == 1


# --- relevé de la porte 3 (`L106`) --------------------------------------------------------------------------------------

def test_free_angle_and_place():
    shooter, keeper = _player("att", "home", 94.0), _player("gk", "away", 100.0, poste="GK")
    seen, free = free_angle(shooter, keeper, 1.0)
    assert seen == pytest.approx(2 * 18.4, abs=0.1)  # but de 7,32 m vu de 11 m
    assert free == pytest.approx(seen - 2 * 9.6, abs=0.1)  # 1 m de bras à 6 m
    assert free_angle(shooter, _player("gk", "away", 92.0, poste="GK"), 1.0)[1] == seen  # derrière le tireur : ne cache rien
    assert free_angle(shooter, _player("gk", "away", 100.0, 60.0, poste="GK"), 1.0)[1] == seen  # loin de l'axe : rien non plus
    mirror = free_angle(_player("att", "away", 11.0), _player("gk", "home", 5.0, poste="GK"), 1.0)
    assert mirror == pytest.approx((seen, free))
    place = geometry(shooter, _player("gk", "away", 100.0, 35.0, poste="GK"))
    assert (place["but_m"], place["profondeur_m"], place["bissectrice_m"], place["depasse"]) == (11.0, 5.0, 1.0, False)
    assert geometry(shooter, _player("gk", "away", 94.5, 40.0, poste="GK"))["depasse"]


def test_pass_direction_follows_the_attack():
    assert direction(5.0, 1.0, "home") == direction(-5.0, 1.0, "away") == "en avant"
    assert direction(0.0, -4.0, "home") == "latérale" and direction(-5.0, 1.0, "home") == "en retrait"
    assert direction(0.0, 0.0, "home") is None


class _Ball:
    def __init__(self, holder=None):
        self.holder, self.restart, self.log, self.down_until_s, self.velocity = holder, None, None, {}, Vec2(0.0, 0.0)


def _walk(xs, keeper_x=95.0, down=False):
    """Porteur qui marche de point en point, 0,1 s chacun, puis perd le ballon."""
    probe, keeper, ball = MatchReading(), _player("gk", "away", keeper_x, poste="GK"), _Ball("att")
    if down:
        ball.down_until_s["gk"] = 99.0
    for k, x in enumerate(xs):
        probe.tick(0.1 * k, [_player("att", "home", x), keeper], ball, None)
    probe.tick(0.1 * len(xs), [_player("att", "home", xs[-1]), keeper], _Ball(), None)
    return probe.done


def test_crossing_is_read_once_at_its_instant():
    (p,) = _walk([90.0, 94.0, 97.0, 99.0])
    assert p["traverse_m"] == pytest.approx(2.0) and p["traverse_s"] == 0.2 and not p["au_sol"] and not p["plonge"]
    assert _walk([90.0, 97.0], down=True)[0]["au_sol"]
    assert not [p for p in _walk([97.0, 99.0]) if p["traverse_m"] is not None]  # parti derrière lui : jamais traversé


def test_dive_logged_just_after_the_close_is_read_whole():
    """Plongeon gagné inscrit juste après la fin de la possession : issue et détail lus sur la même fenêtre."""
    probe, attacker, keeper = MatchReading(), _player("att", "home", 100.0), _player("gk", "away", 101.0, poste="GK")
    p = {"porteur": "att", "gardien": "gk", "equipe": "home", "episode": Episode(attacker, keeper, 0, 0.0), "premier": 0, "dernier": 1, "devant": True, "ligne": False}
    row = probe.row(p, [_event(0, PASSE, "mate", other="att"), _event(1, PLONGEON, "gk", other="att", detail=HELD, team="away")])
    assert (row["issue"], row["detail"], row["plongeon_rate"]) == ("ballon pris par le gardien", HELD, False)


def test_reading_leaves_the_match_unchanged():
    """Même match avec et sans relevé : mêmes tirs, mêmes événements."""
    row = play(3, 6.0)
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(AUDIT_SEED + 3)
    seen = []
    trace = match.simulate_match(clubs[6], clubs[7], duration_minutes=6.0, tick_seconds=match.TICK_SECONDS,
                                 observer=lambda now, players, ball, scoring: seen.append(ball.holder))
    assert [s["joueur"] for s in row["tirs"]] == [e.player for e in trace.shots if e.origin != "penalty"]
    assert row["buts"] == len(trace.goals) and seen
    state = random.getstate()
    play(3, 6.0)
    assert random.getstate() == state
