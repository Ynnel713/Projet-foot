"""Ballon tenu qui franchit une ligne (ticket v2-realisme/L201) : jugé comme un ballon libre, et porteur qui le sait."""

from __future__ import annotations

import pytest

from ligue1sim.pitch_geometry import GOAL_WIDTH_M
from v2engine import conduite
from v2engine.ball_state import BallState
from v2engine.decision import CONTRE_ATTAQUE, dribble_loss_probability, dribble_options, goal_entry
from v2engine.danger import loss_cost
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2
from v2engine.match import _step_ball
from v2engine.movement import PlayerState
from v2engine.restart import CORNER, FREE_KICK, GOAL_KICK, KICKOFF, THROW_IN, Restart
from v2engine.trace import BUT, EventLog, FoulEvent

DT, MID = 0.1, PITCH_WIDTH_M / 2.0


def _p(name: str, x: float, y: float, team: str = "home", poste: str = "MC", vx: float = 0.0, vy: float = 0.0,
       facing: Vec2 | None = None) -> PlayerState:
    player = PlayerState(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=Vec2(vx, vy), pace=60,
                         acceleration=60, stamina=60, home_target=Vec2(x, y))
    if facing is not None:
        player.facing = facing
    return player


def _held(holder: PlayerState, receiving: bool = True) -> BallState:
    return BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder=holder.name, receiving=receiving,
                     next_decision_s=100.0)


def _others() -> list[PlayerState]:
    return [_p("G", 5, MID, "home", "GK"), _p("H", 40, 30), _p("K", 100, 10, "away", "GK"), _p("A", 60, 30, "away")]


def _step(holder: PlayerState, ball: BallState, players: list[PlayerState] | None = None, **kwargs):
    return _step_ball(ball, DT, [holder, *(_others() if players is None else players)], 1.0, **kwargs)


def test_attacker_who_carries_the_ball_into_the_goal_scores() -> None:
    scorer = _p("S", PITCH_LENGTH_M - 0.2, MID + 1.0, vx=4.0)
    ball = _held(scorer)
    assert _step(scorer, ball) == "home"
    assert ball.restart.kind == KICKOFF and ball.restart.team == "away"
    assert ball.holder is None and ball.last_toucher == "S" and ball.position.x == PITCH_LENGTH_M


def test_running_carrier_without_a_touch_yet_also_crosses_the_line() -> None:
    """Ni contrôle ni touche en cours : le ballon est au pied, devant lui."""
    scorer = _p("S", PITCH_LENGTH_M - 0.2, MID + 1.0, vx=4.0)
    ball = _held(scorer, receiving=False)
    ball.log = EventLog([])
    assert ball.touch is None and _step(scorer, ball) == "home"
    assert (ball.log.events[-1].kind, ball.log.events[-1].detail) == (BUT, "balle au pied")


def test_own_goal_goes_to_the_other_team() -> None:
    unlucky = _p("S", 0.2, MID, vx=-4.0)
    ball = _held(unlucky)
    assert _step(unlucky, ball) == "away" and ball.restart.team == "home"


@pytest.mark.parametrize("x, y, vx, vy, team, kind, to", [
    (50.0, 0.2, 0.0, -4.0, "home", THROW_IN, "away"),
    (50.0, PITCH_WIDTH_M - 0.2, 0.0, 4.0, "away", THROW_IN, "home"),
    (PITCH_LENGTH_M - 0.2, 10.0, 4.0, 0.0, "home", GOAL_KICK, "away"),
    (0.2, 10.0, -4.0, 0.0, "home", CORNER, "away"),
    (PITCH_LENGTH_M - 0.2, MID + GOAL_WIDTH_M / 2.0 + 0.2, 4.0, 0.0, "home", GOAL_KICK, "away")])
def test_carrier_who_runs_out_loses_the_ball(x, y, vx, vy, team, kind, to) -> None:
    carrier = _p("S", x, y, team, vx=vx, vy=vy)
    ball = _held(carrier)
    assert _step(carrier, ball) is None
    assert (ball.restart.kind, ball.restart.team, ball.holder) == (kind, to, None)


def test_rolling_touch_crosses_the_line() -> None:
    """Ballon poussé devant lui, porteur encore à 2 m de la ligne : c'est le ballon qui sort."""
    carrier = _p("S", 50.0, 1.2, vy=-6.0)
    ball = _held(carrier, receiving=False)
    ball.position = Vec2(50.0, 0.3)
    ball.touch = conduite.Touch("S", 0.9, Vec2(50.0, 0.5), Vec2(0.0, -1.0), 6.0, 0.0, 1.0, 0.0, 0.41)
    assert _step(carrier, ball) is None and ball.restart.kind == THROW_IN


@pytest.mark.parametrize("receiving", [True, False])  # il contrôle ; ou ballon au pied, sans touche en cours
def test_almost_still_player_turned_outwards_keeps_the_ball_on_the_line(receiving: bool) -> None:
    receiver = _p("S", 50.0, 0.1, vy=-0.3, facing=Vec2(0.0, -1.0))
    ball = _held(receiver, receiving)
    assert _step(receiver, ball) is None
    assert ball.restart is None and ball.holder == "S" and ball.position.y == 0.0


def test_keeper_with_the_ball_in_his_hands_never_scores_against_himself() -> None:
    keeper = _p("G", 0.0, MID, poste="GK", vx=-4.0)
    keeper.in_hands = True
    ball = _held(keeper)
    assert _step(keeper, ball, _others()[1:]) is None and ball.restart is None and ball.holder == "G"


def test_free_kick_taker_on_the_line_stays_in_play() -> None:
    taker = _p("S", 50.0, 0.0, vy=-4.0)
    ball = _held(taker, receiving=False)
    ball.set_piece = Restart(FREE_KICK, "home", Vec2(50.0, 0.0), "S", 0.0, 1.0)
    _step(taker, ball)
    assert ball.restart is None


def test_opponent_who_touches_the_rolling_ball_first_prevents_the_goal() -> None:
    carrier = _p("S", 102.5, MID, vx=7.0)
    ball = _held(carrier, receiving=False)
    ball.position = Vec2(104.6, MID)
    ball.touch = conduite.Touch("S", 0.9, Vec2(104.4, MID), Vec2(1.0, 0.0), 7.0, 0.0, 2.0, 0.0, 0.41)
    keeper = _p("K", 104.9, MID, "away", "GK")
    assert _step(carrier, ball, [keeper, *_others()[:2]]) is None
    assert ball.restart is None and ball.holder is None and ball.last_toucher == "S"
    # Dette D-108 : le moteur juge la sortie du ballon libre avant de laisser le gardien le toucher. Pas de but, mais une
    # sortie de but au lieu d'une prise ; le ticket qui portera la dette inversera cette ligne.
    assert _step_ball(ball, DT, [carrier, keeper, *_others()[:2]], 1.1) is None
    assert ball.restart.kind == GOAL_KICK and ball.restart.team == "away" and ball.last_toucher == "S"
    ball2 = _held(carrier, receiving=False)
    ball2.position, ball2.touch = Vec2(104.6, MID), conduite.Touch("S", 0.9, Vec2(104.4, MID), Vec2(1.0, 0.0), 7.0, 0.0,
                                                                  2.0, 0.0, 0.41)
    assert _step(carrier, ball2) == "home"  # sans lui, but


def test_out_during_his_own_advantage_goes_back_to_the_foul() -> None:
    foul = FoulEvent(0.0, "away", "A", "S", 80.0, 20.0, 0.1, "avantage")
    for x, y, vx, vy in ((50.0, 0.2, 0.0, -4.0), (0.2, MID, -4.0, 0.0)):  # touche, puis but contre son camp
        carrier = _p("S", x, y, vx=vx, vy=vy)
        ball = _held(carrier)
        ball.advantage = (foul, 10.0)
        assert _step(carrier, ball) is None
        assert ball.restart.kind == FREE_KICK and ball.restart.team == "home"
    scorer = _p("S", PITCH_LENGTH_M - 0.2, MID, vx=4.0)
    ball = _held(scorer)
    ball.advantage = (foul, 10.0)
    assert _step(scorer, ball) == "home" and ball.advantage is None  # but : avantage acquis


def test_free_way_into_the_goal_is_worth_a_goal_kept_to_the_line() -> None:
    carrier = _p("S", PITCH_LENGTH_M - 3.0, MID, vx=4.0)
    far = [_p("K", 60, 10, "away", "GK")]
    ahead = dribble_options(carrier, far, 0.0, None, 1.0)[0]
    point, run_s = goal_entry(carrier, far, Vec2(1.0, 0.0), 1.0, 0.9, Vec2(PITCH_LENGTH_M - 1.0, MID))
    assert ahead.point.x > PITCH_LENGTH_M and point == ahead.point and run_s > 0.0
    assert 0.9 < ahead.value < 1.0
    # jamais le poids de la contre-attaque sur le gain : un but reste un but
    assert dribble_options(carrier, far, 0.0, CONTRE_ATTAQUE, 1.0)[0].value < 1.0
    # sous pression, le risque de perdre le ballon avant la ligne compte
    assert dribble_options(carrier, far, 1.0, None, 1.0)[0].value < ahead.value
    assert dribble_loss_probability(carrier, 1.0, run_s) > dribble_loss_probability(carrier, 0.0, run_s)


def test_keeper_on_the_way_closes_the_goal_entry() -> None:
    carrier = _p("S", PITCH_LENGTH_M - 3.0, MID, vx=4.0)
    keeper = _p("K", PITCH_LENGTH_M - 0.5, MID, "away", "GK")
    assert dribble_options(carrier, [keeper], 0.5, None, 1.0)[0].value < 0.5
    assert goal_entry(carrier, [keeper], Vec2(1.0, 0.0), 1.0, 0.9, None) is None


def test_goal_entry_only_between_the_posts_and_within_his_reach() -> None:
    wide = _p("S", PITCH_LENGTH_M - 1.0, MID + GOAL_WIDTH_M, vx=4.0)
    assert goal_entry(wide, [], Vec2(1.0, 0.0), 1.0, 0.9, None) is None
    far = _p("S", PITCH_LENGTH_M - 11.0, MID, vx=4.0)
    assert goal_entry(far, [], Vec2(1.0, 0.0), 1.0, 0.9, Vec2(PITCH_LENGTH_M - 1.0, MID)) is None


def test_first_step_outside_costs_the_ball_and_options_stay_five_distinct() -> None:
    carrier = _p("S", 60.0, 0.5, vx=2.0)
    options = dribble_options(carrier, [], 0.0, None, 1.0)
    assert len(options) == 5 and len({o.point for o in options}) == 5
    out = options[4]  # - 90 degrés : vers la touche
    assert out.point.y < 0.0
    assert out.value == pytest.approx(-loss_cost(Vec2(60.0, 0.0), "home"))
    assert out.value < min(o.value for o in options[:2])
    inside = dribble_options(_p("S", 60.0, 10.0, vx=2.0), [], 0.0, None, 1.0)
    assert all(o.value > 0.0 for o in inside)  # loin des lignes : rien ne change


def test_first_step_over_the_goal_line_beside_the_goal_costs_the_ball() -> None:
    carrier = _p("S", PITCH_LENGTH_M - 0.5, 20.0, vx=2.0)
    ahead = dribble_options(carrier, [], 0.0, None, 1.0)[0]
    assert ahead.point.x > PITCH_LENGTH_M
    assert ahead.value == pytest.approx(-loss_cost(Vec2(PITCH_LENGTH_M, 20.0), "home"))


@pytest.mark.parametrize("y", [MID, 20.0])
def test_dribbling_along_the_goal_line_is_neither_a_goal_nor_an_exit(y: float) -> None:
    """Porteur exactement sur la ligne : l'arrondi de cos(90°) faisait d'une conduite sur le côté un but certain, pour
    l'équipe qui attaque vers x = 0 seulement. Les deux équipes sont jugées pareil."""
    sides = []
    for team, x in (("away", 0.0), ("home", PITCH_LENGTH_M)):
        keeper = _p("K", x, y, "home" if team == "away" else "away", "GK")
        sides.append([o.value for o in dribble_options(_p("S", x, y, team), [keeper], 0.0, None, 1.0)[3:]])
    assert sides[0] == pytest.approx(sides[1])
    assert all(0.0 < value < 0.5 for value in sides[0])


def test_keeper_beside_the_way_leaves_a_duel_not_a_goal_entry() -> None:
    """Gardien à 1,5 m sur le côté du chemin : il arrive avant la marge, la conduite est un duel sans gain."""
    carrier = _p("S", PITCH_LENGTH_M - 3.0, MID, vx=4.0)
    keeper = _p("K", PITCH_LENGTH_M - 1.0, MID + 1.5, "away", "GK")
    assert goal_entry(carrier, [keeper], Vec2(1.0, 0.0), 1.0, 0.9, None) is None
    assert dribble_options(carrier, [keeper], 0.5, None, 1.0)[0].value < 0.3


def test_keeper_controlling_while_running_into_his_goal_scores_against_himself() -> None:
    """Comportement connu, en dette (Fred, 26/12/2026) : pendant un contrôle, le ballon suit sa course sans choix."""
    keeper = _p("G", 0.3, MID, poste="GK", vx=-3.0)
    ball = _held(keeper)
    assert _step(keeper, ball, _others()[1:]) == "away"
