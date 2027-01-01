"""Lot `format-court/03h` : frappes à leur vitesse réelle, gardien prudent et qui arrête ce qui va dans son but, dégagement de première,
erreur de jugement à la mesure de chaque option."""

from __future__ import annotations

from dataclasses import replace

import pytest

from tests.scenes import fixed_shot_speed, player
from v2engine import match, portee, shooting
from v2engine.ball_state import BallState
from v2engine.decision import (EMPTY_GOAL_COST_PER_S, Action, choose_action, dribble_options, empty_goal_cost,
                               first_time_clearance)
from v2engine.flux import TIR, seed_streams
from v2engine.geometry import Vec2
from v2engine.match import _step_ball
from v2engine.possession import pressure
from v2engine.shooting import HELD, PARRIED, TIPPED, keeper_return_s, shot_speed_mps
from v2engine.trace import EventLog

GOAL = Vec2(105.0, 34.0)
SAVES = (HELD, PARRIED, TIPPED)


# --- vitesse de la frappe ---

def _shooter(distance: float, **notes):
    return player("Buteur", "home", 105.0 - distance, 34.0, "BU", **notes)


def test_the_shot_speed_follows_the_real_one_with_the_distance() -> None:
    """Placée de près, puissante de loin ; 30 m/s pour tous avant."""
    speeds = [shot_speed_mps(_shooter(d, Long_Shots=60), GOAL) for d in (3.0, 6.0, 10.0, 16.0, 22.0, 30.0, 45.0)]
    assert speeds == pytest.approx([11.0, 16.0, 21.0, 23.0, 23.5, 26.0, 26.0])
    headed = [shot_speed_mps(replace(_shooter(d, Heading=60), with_head=True), GOAL) for d in (3.0, 6.0, 10.0)]
    assert headed == pytest.approx([9.0, 11.0, 13.0])


def test_long_shots_gives_the_power_with_the_foot_and_heading_with_the_head() -> None:
    weak, strong = (shot_speed_mps(_shooter(20.0, Long_Shots=n), GOAL) for n in (20, 95))
    assert strong / weak == pytest.approx((1.0 + 0.003 * 35) / (1.0 - 0.003 * 40), abs=0.01)
    assert shot_speed_mps(_shooter(20.0, Long_Shots=60, Finishing=99), GOAL) == shot_speed_mps(_shooter(20.0, Long_Shots=60), GOAL)
    nod = [shot_speed_mps(replace(_shooter(8.0, Heading=n, Long_Shots=99), with_head=True), GOAL) for n in (20, 95)]
    assert nod[1] > nod[0]
    assert shot_speed_mps(_shooter(30.0, Long_Shots=99), GOAL, 9.0) == shooting.SHOT_SPEED_BOUNDS_MPS[1]


def test_each_strike_leaves_at_its_own_speed_around_the_usual_one(monkeypatch) -> None:
    monkeypatch.setattr(match, "choose_action", lambda *args: Action("shot", 1.0))
    monkeypatch.setattr(match, "draw_shot_error", lambda *args: (0.0, 0.0))
    usual, speeds = shot_speed_mps(_shooter(20.0), GOAL), []
    for seed in range(200):
        TIR.seed(seed)
        shooter = _shooter(20.0)
        ball = BallState(position=shooter.position, velocity=Vec2(0.0, 0.0), holder="Buteur")
        _step_ball(ball, 0.1, [shooter, player("G", "away", 104.0, 34.0, "GK")], 0.0, shots=[])
        speeds.append(ball.velocity.length())
        assert ball.shot_flight.speed_mps == pytest.approx(speeds[-1])
    mean = sum(speeds) / 200
    assert mean == pytest.approx(usual, rel=0.03)
    assert (sum((s - mean) ** 2 for s in speeds) / 200) ** 0.5 == pytest.approx(0.12 * usual, rel=0.15)


# --- gardien sur les frappes de loin ---

def _lob(monkeypatch, depth: float, distance: float = 29.0, height: float = 2.2):
    """Frappe de 24 m/s sous la barre, dans l'axe, gardien à `depth` m de sa ligne."""
    shooter, keeper = _shooter(distance), player("G", "away", 105.0 - depth, 34.0, "GK")
    monkeypatch.setattr(match, "choose_action", lambda *args: Action("shot", 1.0))
    monkeypatch.setattr(match, "draw_shot_error", lambda *args: (0.0, 0.0))
    monkeypatch.setattr(match, "line_height_m", lambda *args: height)
    fixed_shot_speed(monkeypatch, 24.0)
    ball, shots, scored = BallState(position=shooter.position, velocity=Vec2(0.0, 0.0), holder="Buteur"), [], None
    for tick in range(40):
        scored = _step_ball(ball, 0.1, [shooter, keeper], tick * 0.1, shots=shots)
        if scored is not None or not ball.shot_in_flight:
            break
    return shots[0], scored


def test_a_keeper_steps_back_to_stop_a_long_shot_that_would_go_over_him(monkeypatch) -> None:
    """À 3 m de sa ligne (place réelle sur une frappe de 29 m), il a le temps de reculer ; à 9 m, il est lobé."""
    shot, scored = _lob(monkeypatch, 3.0)
    assert scored is None and shot.outcome in SAVES
    monkeypatch.setattr(match, "_falls_back", lambda *args: False)
    assert _lob(monkeypatch, 3.0)[1] == "home"  # sans reculer : but


def test_a_keeper_far_off_his_line_is_still_lobbed(monkeypatch) -> None:
    assert _lob(monkeypatch, 9.0)[1] == "home"


def test_the_shooter_knows_that_the_keeper_steps_back(monkeypatch) -> None:
    """Même loi au jugement : la part des frappes qui passent au-dessus de lui baisse s'il a le temps de reculer."""
    shooter, keeper = _shooter(33.0), player("G", "away", 102.0, 34.0, "GK")
    sigma = shooting.shot_error_sigma(shooter, GOAL, [])
    lost = lambda: shooting._goal_angles(shooter, GOAL, keeper, sigma)[1][0][2]  # noqa: E731, bande la plus proche de lui
    over = lost()
    monkeypatch.setattr(shooting, "keeper_return_s", lambda *args: 99.0)
    assert over < 0.7 * lost()


def test_the_time_to_step_back_grows_with_the_depth_and_follows_pace() -> None:
    keeper = player("G", "away", 102.0, 34.0, "GK")
    times = [keeper_return_s(keeper, d) for d in (0.0, 1.0, 3.0, 6.0)]
    assert times[0] == 0.0 and times == sorted(times) and 0.8 < times[2] < 1.6
    assert keeper_return_s(replace(keeper, pace=90), 6.0) < keeper_return_s(replace(keeper, pace=30), 6.0)
    assert keeper_return_s(None, 3.0) > 0.0


# --- ballon qui va dans le but sans être une frappe ---

def _rolling(start: Vec2, aim: Vec2, speed: float, last_team: str, keeper_at: Vec2, seed: int = 1):
    keeper = player("G", "away", keeper_at.x, keeper_at.y, "GK", Reflexes=70)
    ball = BallState(position=start, velocity=(aim - start).normalized() * speed, holder=None)
    ball.log, ball.last_toucher, ball.last_pass_team, ball.pass_from = EventLog([]), "X", last_team, start
    ball.released_by = "X"
    mate = player("X", last_team, start.x, start.y, "MC")
    TIR.seed(seed)
    for tick in range(60):
        scored = _step_ball(ball, 0.1, [keeper, mate], tick * 0.1, shots=[])
        if scored is not None or ball.restart is not None or ball.holder is not None or ball.last_toucher == "G":
            return ball, scored
    return ball, None


@pytest.mark.parametrize("last_team", ["home", "away"])
def test_the_keeper_stops_a_pass_that_rolls_into_his_goal_within_his_reach(last_team) -> None:
    """Centre ou passe en retrait qui file au fond à 1,8 m de lui : il l'arrête ; à la main seulement s'il vient de l'adversaire."""
    held = set()
    for seed in range(12):
        ball, scored = _rolling(Vec2(85.0, 34.0), Vec2(105.0, 34.0), 11.0, last_team, Vec2(103.0, 35.8), seed)
        assert scored is None and (ball.holder == "G" or ball.last_toucher == "G")
        held.add(ball.holder == "G")
        assert ball.holder == "G" or ball.velocity.length() > 1.0  # repoussé : il repart
    assert (True in held) == (last_team == "home")


def test_a_pass_out_of_his_reach_still_goes_in_and_one_wide_of_the_goal_is_left() -> None:
    assert _rolling(Vec2(85.0, 31.0), Vec2(105.0, 31.0), 11.0, "home", Vec2(103.0, 37.0))[1] == "home"
    ball, scored = _rolling(Vec2(85.0, 39.5), Vec2(105.0, 39.5), 11.0, "home", Vec2(103.0, 37.7))
    assert scored is None and ball.last_toucher != "G" and ball.restart is not None


def _stops(keeper, start: Vec2, velocity: Vec2, z: float = 0.0, vz: float = 0.0, now_s: float = 5.0, **fields):
    """`_stops_goal_bound` sur un pas ; `fields` : champs du ballon."""
    ball = BallState(position=start + velocity * 0.1, velocity=velocity, holder=None)
    ball.log, ball.last_pass_team, ball.pass_from = EventLog([]), "home", Vec2(85.0, 34.0)
    for name, value in fields.items():
        setattr(ball, name, value)
    return match._stops_goal_bound(ball, start, None, 0.1, z, vz, [keeper], now_s), ball


def test_only_a_ball_that_will_cross_the_line_is_stopped_like_a_shot() -> None:
    """Contrôle qualité du lot : un ballon trop lent pour atteindre la ligne n'allait pas dans le but."""
    keeper = player("G", "away", 91.0, 35.8, "GK")
    start = Vec2(90.9, 34.0)
    assert _stops(keeper, start, Vec2(12.0, 0.0))[0]
    assert not _stops(keeper, start, Vec2(3.0, 0.0))[0]  # il s'arrête à 5 m de là, à 9 m de la ligne
    assert not _stops(keeper, start, Vec2(-12.0, 0.0))[0]  # il s'en éloigne


def test_a_ball_over_his_hands_a_keeper_on_the_ground_or_out_of_his_area_does_not_stop_it() -> None:
    keeper, start, fast = player("G", "away", 101.0, 35.0, "GK"), Vec2(100.5, 34.0), Vec2(12.0, 0.0)
    assert _stops(keeper, start, fast)[0]
    assert not _stops(keeper, start, fast, z=3.6, vz=0.0)[0]
    assert not _stops(keeper, start, fast, unsettled_until_s={"G": 6.0})[0]
    outside = replace(keeper, position=Vec2(80.0, 35.0))
    assert not portee.uses_hands(outside) and not _stops(outside, Vec2(79.5, 34.0), Vec2(25.0, 0.0), pass_from=Vec2(70.0, 34.0))[0]


def test_a_high_ball_is_stopped_less_far_to_his_side_than_a_low_one() -> None:
    """`format-court/03j` : même loi que sur une frappe (`shooting.lateral_reach_m`), pour tout ballon qui va dans le but."""
    start, fast = Vec2(100.5, 34.0), Vec2(12.0, 0.0)
    for side, low, high in ((2.2, True, False), (1.5, True, True)):
        keeper = player("G", "away", 101.0, 34.0 + side, "GK")
        assert _stops(keeper, start, fast, z=0.8)[0] == low
        assert _stops(keeper, start, fast, z=2.2, vz=0.4)[0] == high


def test_a_team_mates_ball_he_pushed_away_still_cannot_be_picked_up() -> None:
    keeper = player("G", "away", 101.0, 35.0, "GK")
    for last_team, after in (("away", "away"), ("home", "home")):
        stopped, ball = _stops(keeper, Vec2(100.5, 34.0), Vec2(12.0, 0.0), last_pass_team=last_team)
        assert stopped and (ball.holder == "G" or ball.last_pass_team == after)


def test_a_bad_first_touch_of_the_keeper_bounces_in_front_of_him_never_into_his_goal(monkeypatch) -> None:
    monkeypatch.setattr(match, "attempt_control", lambda *args: False)
    for seed in range(20):
        seed_streams(seed)
        keeper, mate = player("G", "home", 5.0, 34.0, "GK"), player("D", "home", 20.0, 34.0, "DC")
        ball = BallState(position=Vec2(7.0, 34.0), velocity=Vec2(-8.0, 0.0), holder=None, receiver="G", last_pass_team="home")
        ball.log = EventLog([])
        for tick in range(4):
            _step_ball(ball, 0.1, [keeper, mate], tick * 0.1)
            if "G" in ball.control_ban_until_s:
                break
        assert "G" in ball.control_ban_until_s and ball.velocity.x > 0.0


def test_out_of_his_area_his_bad_first_touch_is_that_of_any_player(monkeypatch) -> None:
    monkeypatch.setattr(match, "attempt_control", lambda *args: False)
    seed_streams(1)
    keeper, mate = player("G", "home", 30.0, 34.0, "GK"), player("D", "home", 45.0, 34.0, "DC")
    ball = BallState(position=Vec2(32.0, 34.0), velocity=Vec2(-8.0, 0.0), holder=None, receiver="G", last_pass_team="home")
    ball.log = EventLog([])
    for tick in range(4):
        _step_ball(ball, 0.1, [keeper, mate], tick * 0.1)
        if "G" in ball.control_ban_until_s:
            break
    assert "G" in ball.control_ban_until_s and ball.velocity.x < 0.0


# --- conduite du gardien ---

def test_the_empty_goal_costs_the_keeper_who_carries_and_nobody_else() -> None:
    keeper = player("G", "home", 14.0, 34.0, "GK")
    far, near = Vec2(24.0, 34.0), Vec2(18.0, 34.0)
    assert empty_goal_cost(keeper, far, 5.0) > empty_goal_cost(keeper, near, 5.0) > 0.0
    assert empty_goal_cost(keeper, Vec2(4.0, 34.0), 50.0) == 0.0  # il rentre
    away = replace(keeper, team="away", position=Vec2(91.0, 34.0))
    assert empty_goal_cost(away, Vec2(81.0, 34.0), 5.0) == pytest.approx(empty_goal_cost(keeper, far, 5.0))
    rival = player("X", "away", 60.0, 34.0, "BU")
    values = []
    for poste in ("GK", "DC"):
        holder = replace(keeper, poste=poste)
        values.append(dribble_options(holder, [rival], pressure(holder, [rival]), None, 1.0)[2].value)
    assert 0.0 < values[1] - values[0] < 10.0 * EMPTY_GOAL_COST_PER_S


# --- dégagement de première ---

def _recovery(x: float, rival_dx: float, **notes):
    defender = player("D", "home", x, 30.0, "DC", **{"Decisions": 99, "Composure": 99, "First_Touch": 55, **notes})
    return defender, [defender, player("G", "home", 2.0, 34.0, "GK"), player("M", "home", x + 25.0, 34.0, "MC"),
                      player("X", "away", x + rival_dx, 30.0, "BU"), player("Y", "away", x + 2.0, 33.0, "AG")]


def test_a_defender_under_pressure_near_his_goal_clears_first_time_and_a_free_one_controls() -> None:
    def rate(x: float, dx: float) -> float:
        cleared = 0
        for seed in range(100):
            seed_streams(seed)
            defender, players = _recovery(x, dx)
            if dx > 10.0:
                players = players[:-1]
            action = first_time_clearance(defender, players, None, Vec2(12.0, 0.0))
            assert action is None or action.kind == "clearance"
            cleared += action is not None
        return cleared / 100
    assert rate(10.0, 2.5) > 0.5
    assert rate(10.0, 1.2) == 0.0  # adversaire dans sa frappe : contré (`launch_blocked`), il contrôle
    assert rate(10.0, 30.0) == 0.0  # personne près de lui
    assert rate(45.0, 2.5) == 0.0  # loin de son but


def test_in_the_match_loop_only_a_recovered_ball_is_cleared_first_time(monkeypatch) -> None:
    """Passe d'un partenaire : il contrôle, comme avant ; ballon de l'adversaire : il peut dégager de première."""
    monkeypatch.setattr(match, "attempt_control", lambda *args: True)
    monkeypatch.setattr(match, "first_time_clearance", lambda *args: Action("clearance", 0.0, point=Vec2(40.0, 30.0)))
    for last_team, cleared in (("home", False), ("away", True)):
        defender, players = _recovery(10.0, 2.5)
        ball = BallState(position=Vec2(12.0, 30.0), velocity=Vec2(-10.0, 0.0), holder=None, last_pass_team=last_team)
        ball.log, ball.pass_from, ball.receiver = EventLog([]), Vec2(25.0, 30.0), "D"
        for tick in range(4):
            _step_ball(ball, 0.1, players[:3], tick * 0.1)
            if ball.holder == "D" or ball.velocity.x > 0.0:
                break
        assert (ball.velocity.x > 0.0) == cleared and (ball.holder == "D") != cleared


# --- erreur de jugement ---

def test_a_striker_alone_in_front_of_goal_does_not_play_back() -> None:
    """Propriétaire, 31/12/2026 : « attaquant tout seul face au gardien adversaire qui... Joue en retrait et perd le ballon,
    totalement incompréhensible »."""
    striker = player("A", "home", 96.0, 34.0, "BU", Decisions=50, Composure=50, Finishing=60)
    players = [striker, player("M", "home", 84.0, 38.0, "MC"), player("W", "home", 88.0, 20.0, "AG"),
               player("G", "away", 103.0, 34.0, "GK"), player("X", "away", 86.0, 33.0, "DC")]
    kinds = []
    for seed in range(300):
        seed_streams(seed)
        kinds.append(choose_action(striker, players, GOAL, players[3]).kind)
    assert kinds.count("pass") <= 3  # 1 %
    assert kinds.count("shot") > 150


