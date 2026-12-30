"""Contrôle un peu long (ticket v2-realisme/L27a, DEC-346) : le ballon peut s'arrêter à un pas, l'adversaire plus près le prend."""
import random
import statistics

import pytest

from scripts import sonde_espace_receveur as se
from scripts.sonde_controle_serre import touch_offset
from v2engine import cerveau, conduite, match, possession
from v2engine.ball_state import BallState
from v2engine.cerveau import think
from v2engine.geometry import Vec2
from v2engine.match import CONTROL_RADIUS_M, RECEIVER_REACH_M, _step_ball
from v2engine.movement import PlayerState


def player(name, x, y, team="home", poste="MC", note=60):
    here = Vec2(x, y)
    return PlayerState(name=name, team=team, poste=poste, position=here, velocity=Vec2(0.0, 0.0), pace=note, acceleration=note, stamina=note, home_target=here,
                       attributes=dict(DEFAULT), facing=Vec2(1.0, 0.0))


DEFAULT = {n: 60 for n in ("Pace", "Acceleration", "Agility", "Balance", "Strength", "Stamina", "Jumping Reach", "First Touch", "Technique", "Passing", "Vision", "Dribbling",
                           "Finishing", "Composure", "Decisions", "Anticipation", "Concentration", "Positioning", "Off the Ball", "Teamwork", "Work Rate", "Tackling", "Marking",
                           "Aggression", "Bravery", "Flair", "Heading", "Crossing", "Long Shots", "Reflexes", "Handling", "One on Ones", "Kicking", "Throwing",
                           "Rushing Out (Tendency)", "Eccentricity", "Aerial Reach", "Command of Area", "Communication", "Leadership", "Determination")}


def scene(foe=(70.0, 34.0)):
    return [player("R", 50, 34), player("G", 3, 34, poste="GK"), player("A", *foe, "away"), player("K", 102, 34, "away", "GK")]


def waiting(spot=(51.0, 34.0)):
    """R vient de contrôler : son ballon l'attend à `spot`."""
    return BallState(position=Vec2(*spot), velocity=Vec2(0.0, 0.0), holder="R", receiving=True, next_decision_s=9.0, long_control=("R", Vec2(*spot)))


# --- loi ----------------------------------------------------------------------------------------------------------------------------

def test_toujours_a_portee_de_jambe_et_plus_long_quand_c_est_difficile(monkeypatch):
    def mean(p):
        monkeypatch.setattr(possession, "control_probability", lambda *_: p)
        random.seed(3)
        gaps = [possession.control_gap(None, Vec2(8, 0), [], RECEIVER_REACH_M).length() for _ in range(4000)]
        assert max(gaps) < RECEIVER_REACH_M
        return statistics.fmean(gaps)
    assert mean(0.97) < mean(0.85) < mean(0.6)


@pytest.mark.parametrize("p", (0.0, 1.0))
def test_chance_nulle_ou_certaine(monkeypatch, p):
    monkeypatch.setattr(possession, "control_probability", lambda *_: p)
    assert possession.control_gap(None, Vec2(8, 0), [], RECEIVER_REACH_M) == Vec2(0.0, 0.0)


def test_meme_loi_que_le_calcul_a_blanc(monkeypatch):
    monkeypatch.setattr(possession, "control_probability", lambda *_: 0.9)
    random.seed(4)
    coded = sorted(possession.control_gap(None, Vec2(8, 0), [], RECEIVER_REACH_M).length() for _ in range(20000))
    rng = random.Random(5)
    blank = sorted(touch_offset(0.9, rng.uniform(0.0, 0.9), 0.0).length() for _ in range(20000))
    assert [coded[k] for k in range(1000, 20000, 1000)] == pytest.approx([blank[k] for k in range(1000, 20000, 1000)], abs=0.02)


def test_first_touch_rapproche_le_ballon():
    def mean(note):
        who = player("R", 50, 34)
        who.attributes = DEFAULT | {"First Touch": note}
        random.seed(6)
        return statistics.fmean(possession.control_gap(who, Vec2(16, 0), [player("A", 51.5, 34, "away")], RECEIVER_REACH_M).length() for _ in range(3000))
    assert mean(95) < mean(60) < mean(20)


# --- ballon qui attend ----------------------------------------------------------------------------------------------------------------

def test_le_ballon_l_attend_et_il_va_le_chercher():
    ball, players = waiting(), scene()
    _step_ball(ball, 0.1, players, 1.0)
    assert ball.holder == "R" and ball.position == Vec2(51.0, 34.0)
    aim = think(players[0], ball, players, 1.0 / 60.0, {})
    assert aim.action == "contrôler" and aim.target == Vec2(51.0, 34.0) and "un peu long" in aim.reason


def test_rejoint_le_ballon_revient_au_pied():
    ball, players = waiting(), scene()
    players[0].position = Vec2(51.0 - CONTROL_RADIUS_M + 0.01, 34.0)
    _step_ball(ball, 0.1, players, 1.0)
    assert ball.long_control is None and ball.holder == "R" and ball.position.distance_to(players[0].position) == pytest.approx(CONTROL_RADIUS_M)
    assert think(players[0], ball, players, 1.0 / 60.0, {}).target == cerveau.OPPONENT_GOAL["home"]


def test_adversaire_plus_pres_le_ballon_est_libre():
    ball, players = waiting(), scene(foe=(51.6, 34.0))
    _step_ball(ball, 0.1, players, 1.0)
    assert (ball.holder, ball.receiving, ball.long_control, ball.last_toucher) == (None, False, None, "R") and ball.position == Vec2(51.0, 34.0)


@pytest.mark.parametrize("change", ["plus loin", "à égalité", "tacle raté", "déséquilibré", "partenaire"])
def test_il_garde_son_ballon(change):
    foe = {"plus loin": (53.0, 34.0), "à égalité": (52.0, 34.0)}.get(change, (51.6, 34.0))
    ball, players = waiting(), scene(foe)
    if change == "tacle raté":
        ball.tackle_ban_until_s["A"] = 5.0
    if change == "déséquilibré":
        ball.unsettled_until_s["A"] = 5.0
    if change == "partenaire":
        players[2].team = "home"
    random.seed(1)
    match_should = match.should_attempt_tackle
    match.should_attempt_tackle = lambda *_: False  # ce test ne juge pas le tacle
    try:
        _step_ball(ball, 0.1, players, 1.0)
    finally:
        match.should_attempt_tackle = match_should
    assert ball.holder == "R" and ball.long_control is not None


def test_oublie_quand_il_n_a_plus_le_ballon():
    ball, players = waiting(), scene()
    ball.holder, ball.receiving = "A", True
    _step_ball(ball, 0.1, players, 1.0)
    assert ball.long_control is None and ball.holder == "A"


def received(monkeypatch, who="R", one_touch=False):
    """Une passe arrive dans les pieds de `who` ; l'écart tiré est de 0,6 m vers l'avant."""
    monkeypatch.setattr(match, "attempt_control", lambda *_: True)
    monkeypatch.setattr(match, "control_gap", lambda *_: Vec2(0.6, 0.0))
    monkeypatch.setattr(match, "thinks_one_touch", lambda *_: one_touch)
    players = scene()
    spot = next(p for p in players if p.name == who).position
    ball = BallState(position=Vec2(spot.x - 0.5, spot.y), velocity=Vec2(6.0, 0.0), receiver=who, last_pass_team="home")
    _step_ball(ball, 0.1, players, 1.0)
    return ball, players


def test_reception_un_peu_longue(monkeypatch):
    ball, players = received(monkeypatch)
    foot = players[0].position + conduite.heading(players[0]) * CONTROL_RADIUS_M
    assert ball.holder == "R" and ball.receiving and ball.long_control == ("R", ball.position) and ball.position == foot + Vec2(0.6, 0.0)


def test_gardien_inchange(monkeypatch):
    ball, _ = received(monkeypatch, who="G")
    assert ball.holder == "G" and ball.long_control is None


def test_jeu_en_une_touche_inchange_puis_controle(monkeypatch):
    ball, players = received(monkeypatch, one_touch=True)
    assert ball.long_control is None and ball.one_touch_gap == Vec2(0.6, 0.0)
    monkeypatch.setattr(match, "choose_action", lambda *a, **k: FAKE)
    _step_ball(ball, 0.1, players, 1.1)
    assert ball.receiving and ball.long_control is not None and ball.one_touch_gap is None


class _Fake:
    kind, one_touch, target = "dribble", False, None


FAKE = _Fake()


def test_un_match_reste_reproductible():
    assert se.play(12100, 5.0, probe=False)["empreinte"] == se.play(12100, 5.0, probe=False)["empreinte"]


def test_perte_attribuee_au_controle_et_banc_non_trompe():
    """Le ballon repris par l'adversaire compte comme une perte au contrôle, pas en conduite ; le banc n'y lit pas une possession."""
    from scripts.v2_indicators import holds
    from v2engine.trace import CONTROLE_RATE, PERTE, TOUCHE_LONGUE, EventLog
    ball, players = waiting(), scene(foe=(51.3, 34.0))
    events = []
    ball.log = EventLog(events)
    random.seed(2)
    for k in range(12):
        _step_ball(ball, 0.1, players, 1.0 + k / 10)
    freed = next(e for e in events if e.kind == TOUCHE_LONGUE)
    lost = next(e for e in events if e.kind == PERTE)
    assert freed.detail == match.LONG_CONTROL and freed.other == "A" and not holds(freed)
    assert (lost.team, lost.player, lost.detail) == ("home", "R", match._LOST_BY[CONTROLE_RATE])
