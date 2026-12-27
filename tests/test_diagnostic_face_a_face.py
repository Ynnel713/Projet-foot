"""Diagnostic des face-à-face (lot v2-realisme/L100) : classement des issues et dépassement du gardien, sur des
événements et des joueurs synthétiques (aucun match joué)."""

from scripts.diagnostic_face_a_face import Episode, FaceDiagnostic, band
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
