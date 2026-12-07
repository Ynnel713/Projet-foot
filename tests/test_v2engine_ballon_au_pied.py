"""Ballon au pied du porteur (lot v2-realisme/L17, ticket 04e) : le ballon n'est plus collé au porteur ; il part devant
lui à chaque touche, à une distance qui dépend de sa vitesse, de Dribbling et du virage préparé, puis il le rejoint."""

from __future__ import annotations

import statistics
from dataclasses import replace

import pytest

from scenes import Scene, player, run, seed_scene
from v2engine import conduite, match
from v2engine.ball_state import BallState
from v2engine.conduite import TOUCH_MIN_S, Touch, gap_m, new_touch, touch_length_m
from v2engine.decision import DECISION_INTERVAL_S, Action
from v2engine.geometry import Vec2
from v2engine.movement import step

FOOT = match.CONTROL_RADIUS_M


# --- longueur et rythme de la touche ---

def test_touch_length_grows_with_speed_and_is_shorter_for_a_good_dribbler() -> None:
    assert touch_length_m(1.0, 55, 0.0) == pytest.approx(0.5)
    assert touch_length_m(5.0, 55, 0.0) == pytest.approx(1.3)
    assert touch_length_m(7.0, 55, 0.0) == pytest.approx(1.7)
    assert touch_length_m(7.0, 99, 0.0) == pytest.approx(1.7 * 0.75)
    assert touch_length_m(7.0, 11, 0.0) == pytest.approx(1.7 * 1.25)
    assert touch_length_m(3.0, 55, 0.0) < touch_length_m(6.0, 55, 0.0)


def test_a_turn_shortens_the_touch_up_to_half_at_ninety_degrees() -> None:
    straight = touch_length_m(5.0, 55, 0.0)
    assert touch_length_m(5.0, 55, 45.0) == pytest.approx(0.75 * straight)
    assert touch_length_m(5.0, 55, 90.0) == pytest.approx(0.5 * straight)
    assert touch_length_m(5.0, 55, 170.0) == pytest.approx(0.5 * straight)


def _runner(speed: float, dribbling: int = 55) -> object:
    return replace(player("P", x=30.0, y=34.0, Dribbling=dribbling), velocity=Vec2(speed, 0.0), facing=Vec2(1.0, 0.0))


def test_touch_rhythm_follows_speed_and_never_brings_the_ball_back_toward_him() -> None:
    periods = {v: new_touch(_runner(v), 0.0, Vec2(60.0, 34.0), FOOT).period_s for v in (3.0, 5.0, 7.0)}
    assert periods[3.0] == pytest.approx(0.65, abs=0.05)
    assert periods[5.0] == pytest.approx(1.0, abs=0.05)
    assert periods[7.0] == pytest.approx(1.47, abs=0.05)
    for v in (0.8, 1.5, 3.0, 7.0):
        touch = new_touch(_runner(v), 0.0, Vec2(60.0, 34.0), FOOT)
        if touch is None:
            continue
        assert touch.period_s >= TOUCH_MIN_S
        # vitesse du ballon au sol en fin de touche : jamais négative (il ne revient pas vers le porteur)
        assert v - 4.0 * touch.lead_m / touch.period_s >= -1e-9
    assert new_touch(_runner(0.3), 0.0, Vec2(60.0, 34.0), FOOT) is None  # trop lent : ballon au pied


def test_ball_leaves_the_foot_and_comes_back_to_it() -> None:
    touch = Touch("P", 10.0, 0.9, 1.0)
    assert gap_m(touch, 10.0, FOOT) == pytest.approx(FOOT)
    assert gap_m(touch, 10.5, FOOT) == pytest.approx(FOOT + 0.9)
    assert gap_m(touch, 11.0, FOOT) == pytest.approx(FOOT)
    assert gap_m(touch, 10.25, FOOT) < gap_m(touch, 10.5, FOOT)


# --- placement du ballon tenu ---

def _held(carrier, **changes) -> BallState:
    return replace(BallState(position=carrier.position, velocity=Vec2(0.0, 0.0), holder=carrier.name), **changes)


def test_carried_ball_has_its_own_position_in_front_of_the_carrier() -> None:
    carrier = _runner(6.0)
    ball = _held(carrier, dribble=("P", Vec2(60.0, 34.0)))
    gaps = []
    for k in range(30):
        now = k * 0.1
        carrier = replace(carrier, position=carrier.position + carrier.velocity * 0.1)
        match._place_at_foot(ball, carrier, now)
        offset = ball.position - carrier.position
        assert offset.x > 0.0 and abs(offset.y) < 1e-9  # devant lui, dans le sens de sa course
        gaps.append(offset.length())
    assert min(gaps) == pytest.approx(FOOT)
    assert FOOT + 0.3 < max(gaps) <= touch_length_m(6.0, 55, 0.0) + 1e-9  # distance bornée par la longueur de touche


def test_ball_stays_at_the_foot_while_he_controls_or_turns_and_in_the_keeper_hands() -> None:
    carrier = _runner(6.0)
    ball = _held(carrier, receiving=True)
    match._place_at_foot(ball, carrier, 0.0)
    assert ball.position.distance_to(carrier.position) == pytest.approx(FOOT) and ball.touch is None
    ball = _held(carrier, pending=("P", Action("pass", 0.0), 1.0, 0.8))
    match._place_at_foot(ball, carrier, 0.0)
    assert ball.position.distance_to(carrier.position) == pytest.approx(FOOT) and ball.touch is None
    keeper = replace(carrier, in_hands=True)
    ball = _held(keeper)
    match._place_at_foot(ball, keeper, 0.0)
    assert ball.position == keeper.position


def _carry(dribbling: int, cones: list[Vec2], seconds: float = 8.0, pace_share: float = 0.54) -> tuple[float, float]:
    """Conduite derrière une suite de plots, Pace 80, à la part `pace_share` de sa vitesse max : (distance moyenne du
    ballon au porteur pendant les touches, vitesse moyenne). Il vise chaque plot, puis le suivant une fois dépassé."""
    carrier = replace(player("P", x=10.0, y=34.0, Dribbling=dribbling, Pace=80, Acceleration=80),
                      velocity=Vec2(5.0, 0.0), facing=Vec2(1.0, 0.0))
    ball = _held(carrier)
    gaps, speeds = [], []
    for k in range(round(seconds / 0.1)):
        now = k * 0.1
        cone = next((c for c in cones if c.x > carrier.position.x + 0.5), cones[-1])
        ball.dribble = ("P", cone)
        far = carrier.position + (cone - carrier.position).normalized() * 30.0  # sans freinage d'arrivée au plot
        carrier = step(carrier, 0.1, far, now / 60.0, pace_share)
        match._place_at_foot(ball, carrier, now)
        if ball.touch is not None:
            gaps.append(ball.position.distance_to(carrier.position))
            speeds.append(carrier.velocity.length())
    return statistics.mean(gaps), statistics.mean(speeds)


STRAIGHT = [Vec2(10.0 + 4.0 * k, 34.0) for k in range(1, 20)]
SLALOM = [Vec2(10.0 + 4.0 * k, 34.0 + (2.0 if k % 2 else -2.0)) for k in range(1, 20)]


def test_slalom_keeps_the_ball_closer_than_a_straight_carry_and_a_good_dribbler_closer_still() -> None:
    straight, straight_speed = _carry(55, STRAIGHT)
    assert straight_speed == pytest.approx(5.0, abs=0.2)  # 5 m/s en ligne droite
    slalom, slalom_speed = _carry(55, SLALOM)  # même consigne : il ralentit dans les virages
    assert slalom < straight
    # à la même vitesse (ligne droite réglée sur la vitesse du slalom), le slalom garde encore le ballon plus près
    same_speed, speed = _carry(55, STRAIGHT, pace_share=0.54 * slalom_speed / straight_speed)
    assert speed == pytest.approx(slalom_speed, abs=0.3)
    assert slalom < same_speed
    assert _carry(99, SLALOM)[0] < _carry(11, SLALOM)[0]
    assert _carry(99, STRAIGHT)[0] < _carry(11, STRAIGHT)[0]


# --- décision et geste ---

def _carry_scene(now_s: float, **ball_changes) -> Scene:
    carrier = replace(player("P", x=40.0, y=34.0), velocity=Vec2(6.0, 0.0), facing=Vec2(1.0, 0.0))
    scene = Scene(players=[carrier, player("D", "away", x=80.0, y=10.0)],
                  ball=_held(carrier, dribble=("P", Vec2(55.0, 34.0)), next_decision_s=now_s - 0.3, **ball_changes))
    return scene


def test_he_decides_only_with_the_ball_within_reach_of_his_foot(monkeypatch) -> None:
    calls: list[float] = []

    def choose(*args, **kwargs):
        calls.append(1.0)
        return Action("dribble", 0.0, point=Vec2(55.0, 34.0))

    monkeypatch.setattr(match, "choose_action", choose)
    monkeypatch.setattr(match, "dribble_lost", lambda *a, **k: False)
    scene = _carry_scene(10.0, touch=Touch("P", 9.5, 1.5, 1.0))  # au milieu de la touche : 1,9 m devant lui
    match._step_ball(scene.ball, 0.1, scene.players, 10.0)
    assert not calls and scene.ball.next_decision_s == pytest.approx(9.7)  # il attend de rejoindre le ballon
    match._step_ball(scene.ball, 0.1, scene.players, 10.5)  # touche finie : il l'a rejoint, il décide
    assert calls and scene.ball.next_decision_s == pytest.approx(10.5 + DECISION_INTERVAL_S)


def test_carry_loss_is_drawn_over_the_time_since_his_last_decision(monkeypatch) -> None:
    durations: list[float] = []
    monkeypatch.setattr(match, "choose_action", lambda *a, **k: Action("dribble", 0.0, point=Vec2(55.0, 34.0)))
    monkeypatch.setattr(match, "dribble_lost", lambda holder, rivals, duration=DECISION_INTERVAL_S: durations.append(
        duration) or False)
    scene = _carry_scene(10.0)  # décision due depuis 0,3 s (ballon hors de portée jusque-là)
    match._step_ball(scene.ball, 0.1, scene.players, 10.0)
    assert durations == [pytest.approx(DECISION_INTERVAL_S + 0.3)]


def test_a_pass_leaves_from_his_foot_where_passes_are_calibrated(monkeypatch) -> None:
    mate = player("M", x=55.0, y=40.0)
    monkeypatch.setattr(match, "choose_action", lambda *a, **k: Action("pass", 0.0, target=mate))
    scene = _carry_scene(10.0)
    scene.players.append(mate)
    match._step_ball(scene.ball, 0.1, scene.players, 10.0)
    assert scene.ball.holder is None and scene.ball.released_by == "P"
    assert scene.ball.position == scene.get("P").position and scene.ball.touch is None


def test_full_scene_carry_is_deterministic_and_the_ball_runs_ahead() -> None:
    def play() -> tuple[list[str], float]:
        players = [player("P", x=30.0, y=34.0, Pace=80, Dribbling=55), player("G", "away", x=104.0, y=34.0, poste="GK")]
        scene = Scene.full(players, holder="P")
        seed_scene(3)
        gaps: list[float] = []

        def watch(s: Scene) -> bool:
            if s.ball.holder == "P" and s.ball.touch is not None:
                gaps.append(s.ball.position.distance_to(s.get("P").position))
            return False

        run(scene, 4.0, watch)
        return scene.log, max(gaps, default=0.0)

    first, second = play(), play()
    assert first[0] == second[0]  # mêmes empreintes à graine fixée
    assert first[1] > FOOT + 0.3  # le ballon a couru devant lui


def test_heading_follows_the_run_and_the_body_when_he_barely_moves() -> None:
    runner = _runner(4.0)
    assert conduite.heading(runner) == Vec2(1.0, 0.0)
    still = replace(runner, velocity=Vec2(0.1, 0.0), facing=Vec2(0.0, 1.0))
    assert conduite.heading(still) == Vec2(0.0, 1.0)
