"""Ballon au pied du porteur (lot v2-realisme/L17, ticket 04e) : le ballon n'est plus collé au porteur ; il part devant
lui à chaque touche, à une distance qui dépend de sa vitesse, de Dribbling et du virage préparé, puis il le rejoint.
Depuis le `L17b` (ticket 04f), le ballon de la touche suit sa trajectoire sur le terrain, et un adversaire qui
l'atteint avant le porteur le rend libre."""

from __future__ import annotations

import math
import statistics
from dataclasses import replace

import pytest

from scenes import Scene, player, run, seed_scene
from v2engine import cerveau, conduite, match
from v2engine.ball_state import BallState
from v2engine.conduite import (TOUCH_MIN_S, Touch, ball_at, ball_velocity, new_touch, touch_due, touch_length_m,
                               travelled_m)
from v2engine.decision import DECISION_INTERVAL_S, Action, lost_carry_outcome
from v2engine.trace import EventLog, TOUCHE_LONGUE
from v2engine.geometry import Vec2
from v2engine.condition import effective_rating
from v2engine.movement import max_speed_mps, step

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


FOOT_OF = Vec2(30.0 + FOOT, 34.0)  # ballon au pied de `_runner`, devant lui
GOAL = Vec2(60.0, 34.0)


def test_touch_rhythm_follows_speed_and_never_brings_the_ball_back_toward_him() -> None:
    periods = {v: new_touch(_runner(v), 0.0, FOOT_OF, GOAL, FOOT).period_s for v in (3.0, 5.0, 7.0)}
    assert periods[3.0] == pytest.approx(0.65, abs=0.05)
    assert periods[5.0] == pytest.approx(1.0, abs=0.05)
    assert periods[7.0] == pytest.approx(1.47, abs=0.05)
    for v in (0.3, 0.8, 1.5, 3.0, 7.0):
        touch = new_touch(_runner(v), 0.0, FOOT_OF, GOAL, FOOT)
        assert touch.period_s >= TOUCH_MIN_S and touch.direction == Vec2(1.0, 0.0)
        # vitesse du ballon au sol : jamais négative, de la touche à l'arrêt (il ne revient pas vers le porteur)
        for k in range(60):
            assert ball_velocity(touch, 0.05 * k).x >= -1e-9
    slow = new_touch(_runner(0.3), 0.0, FOOT_OF, GOAL, FOOT)  # trop lent : pas d'avance, le ballon roule à sa vitesse
    assert slow.lead_m == 0.0 and slow.period_s == TOUCH_MIN_S


def test_ball_runs_ahead_and_a_carrier_at_constant_speed_catches_it_at_the_end_of_the_touch() -> None:
    touch = new_touch(_runner(5.0), 10.0, FOOT_OF, GOAL, FOOT)
    end = 10.0 + touch.period_s
    # porteur à vitesse constante : l'écart va du pied (0,41 m) à la longueur de touche à mi-touche, puis revient au pied
    gap = lambda t: ball_at(touch, t).x - (30.0 + 5.0 * (t - 10.0))  # noqa: E731
    assert gap(10.0) == pytest.approx(FOOT)
    assert gap(10.0 + touch.period_s / 2.0) == pytest.approx(touch_length_m(5.0, 55, 0.0))
    assert gap(end) == pytest.approx(FOOT)
    assert touch_due(touch, end) and not touch_due(touch, end - 0.05)
    # pas rejoint : il roule, freiné, puis s'arrête
    rest = travelled_m(touch, end + 30.0)
    assert travelled_m(touch, end + 0.5) < rest == pytest.approx(travelled_m(touch, end + 60.0))
    assert ball_velocity(touch, end + 30.0) == Vec2(0.0, 0.0)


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
    # rejoint à chaque fin de touche (au pas près : un peu en deçà du pied quand la touche finit entre deux pas)
    assert 0.0 < min(gaps) <= FOOT + 1e-9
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
    ballon au porteur pendant les touches, vitesse moyenne). Il conduit vers chaque plot, puis le suivant une fois
    dépassé, comme en match : la direction se décide au plot (le ballon à portée, il le rejoue vers le suivant,
    `match._execute`) et il court selon son intention (`cerveau.decide`)."""
    carrier = replace(player("P", x=10.0, y=34.0, Dribbling=dribbling, Pace=80, Acceleration=80),
                      velocity=Vec2(5.0, 0.0), facing=Vec2(1.0, 0.0))
    ball = _held(carrier)
    gaps, speeds = [], []
    aimed = None
    for k in range(round(seconds / 0.1)):
        now = k * 0.1
        cone = next((c for c in cones if c.x > carrier.position.x + 0.5), cones[-1])
        if cone != aimed and (ball.touch is None or ball.position.distance_to(carrier.position) <= match.RECEIVER_REACH_M):
            aimed = cone
            far = carrier.position + (cone - carrier.position).normalized() * 30.0  # sans freinage d'arrivée au plot
            ball.dribble = ("P", far)
            if ball.touch is not None:
                ball.touch = new_touch(carrier, now, ball.position, far, FOOT)
        intention = cerveau.decide(carrier, cerveau.PORTEUR, ball, None, [carrier], now / 60.0, {})
        carrier = step(carrier, 0.1, intention.target, now / 60.0, pace_share, target_velocity=intention.target_velocity)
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
    # Ticket v2-realisme/04d2 : il réaccélère entre deux plots (avant, la vitesse de la touche le bridait), ses touches
    # s'allongent avec la vitesse ; malgré le raccourcissement au virage, le ballon du slalom (0,773 m) n'est plus plus
    # près que celui de la ligne droite (0,768 m ; 0,746 m avant le 04d2) : à 0,02 m près
    assert slalom < straight + 0.02 and slalom_speed < straight_speed - 1.0
    # Comparaison « à la même vitesse » retirée au lot v2-realisme/L17b (décision du propriétaire du 07/12/2026,
    # « Assouplir ») : le ballon sur le terrain garde sa ligne entre deux touches pendant que le porteur tourne, et le
    # slalom à 3,1 m/s (0,75 m) passe de justesse au-dessus de la ligne droite à la même vitesse (0,70 m).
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
    # au milieu de la touche : le ballon est loin devant lui
    scene = _carry_scene(10.0, touch=Touch("P", 9.5, Vec2(40.0 + FOOT, 34.0), Vec2(1.0, 0.0), 6.0, 1.5, 1.0))
    match._step_ball(scene.ball, 0.1, scene.players, 10.0)
    assert not calls and scene.ball.next_decision_s == pytest.approx(9.7)  # il attend de rejoindre le ballon
    carrier = scene.get("P")
    scene.players[scene.players.index(carrier)] = replace(carrier, position=Vec2(46.0, 34.0))  # il a couru à 6 m/s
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
    # le ballon a couru devant lui (départ arrêté, il accélère avec son ballon : touches courtes au début)
    assert first[1] > FOOT + 0.2


def test_heading_follows_the_run_and_the_body_when_he_barely_moves() -> None:
    runner = _runner(4.0)
    assert conduite.heading(runner) == Vec2(1.0, 0.0)
    still = replace(runner, velocity=Vec2(0.1, 0.0), facing=Vec2(0.0, 1.0))
    assert conduite.heading(still) == Vec2(0.0, 1.0)


# --- trajectoire de la touche sur le terrain (lot v2-realisme/L17b, réserve A1 de l'expert au L17a) ---

def _follow(carrier, ball: BallState, seconds: float, speed_at) -> list[tuple[Vec2, Vec2]]:
    """Le porteur avance à la vitesse `speed_at(t)` (direction de sa course gardée) ; (porteur, ballon) à chaque pas."""
    track = []
    for k in range(round(seconds / 0.1)):
        now = k * 0.1
        v = speed_at(now)
        carrier = replace(carrier, velocity=v, position=carrier.position + v * 0.1)
        match._place_at_foot(ball, carrier, now)
        track.append((carrier.position, ball.position))
    return track


def test_a_carrier_who_brakes_mid_touch_never_pulls_the_ball_back() -> None:
    carrier = _runner(7.0)
    ball = _held(carrier, dribble=("P", Vec2(90.0, 34.0)))
    # 7 m/s, puis freinage jusqu'à l'arrêt en 1 s, au milieu de sa deuxième touche
    track = _follow(carrier, ball, 5.0, lambda t: Vec2(max(0.0, 7.0 - 7.0 * max(0.0, t - 2.0)), 0.0))
    speeds = [(b1.x - b0.x) / 0.1 for (_, b0), (_, b1) in zip(track, track[1:])]
    assert min(speeds) >= -0.1  # vitesse du ballon au sol, le long de sa course
    assert max(abs(b1.y - b0.y) for (_, b0), (_, b1) in zip(track, track[1:])) < 1e-9
    assert track[-1][1].x > track[-1][0].x  # le ballon a roulé devant lui, qui s'est arrêté


def test_a_ninety_degree_turn_does_not_swing_the_ball_around_him() -> None:
    carrier = _runner(5.0)
    ball = _held(carrier, dribble=("P", Vec2(90.0, 34.0)))

    def run_velocity(t: float) -> Vec2:  # virage de 90 degrés en 0,3 s à 1,5 s
        a = math.radians(90.0 * min(1.0, max(0.0, (t - 1.5) / 0.3)))
        return Vec2(5.0 * math.cos(a), 5.0 * math.sin(a))

    track = _follow(carrier, ball, 3.0, run_velocity)
    # le ballon garde la direction de sa touche jusqu'à ce qu'il le rejoigne : pas de balayage latéral à 6,8 m/s
    steps = [b1.distance_to(b0) / 0.1 for (_, b0), (_, b1) in zip(track, track[1:])]
    assert max(steps) <= 5.0 + conduite.TOUCH_PUSH_MPS + 0.5
    turned = next(k for k, (c, _) in enumerate(track) if c.y > 34.0 + 1e-6)
    # pendant le virage, avant la touche suivante, le ballon garde sa ligne (y = 34)
    assert track[turned][1].y == pytest.approx(34.0)


def _interception_scene(defender_at: Vec2) -> Scene:
    carrier = replace(player("P", x=40.0, y=34.0), velocity=Vec2(6.0, 0.0), facing=Vec2(1.0, 0.0))
    touch = Touch("P", 10.0, Vec2(40.0 + FOOT, 34.0), Vec2(1.0, 0.0), 6.0, 1.2, 0.9)
    defender = replace(player("D", "away", x=defender_at.x, y=defender_at.y), velocity=Vec2(-1.0, 0.0))
    scene = Scene(players=[carrier, defender],
                  ball=_held(carrier, dribble=("P", Vec2(60.0, 34.0)), touch=touch, next_decision_s=20.0,
                             position=Vec2(40.0 + FOOT, 34.0), log=EventLog([])))
    return scene


def test_an_opponent_on_the_path_of_the_touch_takes_the_ball_before_the_carrier() -> None:
    scene = _interception_scene(Vec2(43.5, 34.2))
    for k in range(1, 6):
        now = 10.0 + 0.1 * k
        carrier = scene.get("P")
        scene.players[0] = replace(carrier, position=carrier.position + carrier.velocity * 0.1)
        match._step_ball(scene.ball, 0.1, scene.players, now)
        if scene.ball.holder is None:
            break
    assert scene.ball.holder is None and scene.ball.touch is None and scene.ball.dribble is None
    assert scene.ball.last_toucher == "P" and scene.ball.velocity.x > 0.0  # libre, il roule vers le défenseur
    event = next(e for e in scene.ball.log.events if e.kind == TOUCHE_LONGUE)
    assert event.player == "P" and event.other == "D"


def test_no_interception_when_the_opponent_is_off_the_path_or_the_ball_is_at_his_foot() -> None:
    scene = _interception_scene(Vec2(43.5, 37.0))  # 3 m à côté de la ligne de la touche
    for k in range(1, 6):
        now = 10.0 + 0.1 * k
        carrier = scene.get("P")
        scene.players[0] = replace(carrier, position=carrier.position + carrier.velocity * 0.1)
        match._step_ball(scene.ball, 0.1, scene.players, now)
    assert scene.ball.holder == "P"
    # ballon à portée de sa jambe (1 m) : personne ne le prend entre deux touches, seule la dépossession (04b) s'applique
    scene = _interception_scene(Vec2(40.8, 34.0))
    assert match._touch_intercepted(scene.ball, scene.get("P"), scene.players, scene.ball.position, 0.1, 10.0) is None
    scene.ball.position = Vec2(40.95, 34.0)  # 0,95 m devant lui, le défenseur dessus
    assert match._touch_intercepted(scene.ball, scene.get("P"), scene.players, Vec2(40.9, 34.0), 0.1, 10.0) is None
    scene.ball.position = Vec2(41.2, 34.0)  # 1,2 m : hors de sa portée, le défenseur le prend
    assert match._touch_intercepted(scene.ball, scene.get("P"), scene.players, Vec2(41.1, 34.0), 0.1, 10.0).name == "D"


def test_carry_loss_draw_keeps_only_dispossession_at_contact() -> None:
    carrier = _runner(5.0)
    far = player("D", "away", x=33.0, y=34.0)  # à 3 m : pas au contact
    assert lost_carry_outcome(carrier, [far], Vec2(1.0, 0.0), long_touch=False) == (None, None)
    taker, velocity = lost_carry_outcome(carrier, [far], Vec2(1.0, 0.0))  # rotation (07e) : touche longue gardée
    assert taker is None and velocity.length() > 0.0


def test_the_carrier_runs_to_the_meeting_point_of_his_touch_then_straight_at_a_ball_he_has_not_met() -> None:
    carrier = replace(player("P", x=40.0, y=34.0), velocity=Vec2(5.0, 0.0), facing=Vec2(1.0, 0.0))
    touch = Touch("P", 10.0, Vec2(40.0 + FOOT, 34.0), Vec2(1.0, 0.0), 5.0, 0.9, 1.0, foot_m=FOOT)
    ball = _held(carrier, dribble=("P", Vec2(55.0, 40.0)), touch=touch, position=Vec2(42.0, 34.0))
    intention = cerveau.decide(carrier, cerveau.PORTEUR, ball, None, [carrier], 10.2 / 60.0, {})
    # rendez-vous : son pied derrière le ballon en fin de touche, sans freiner pour y arriver, à la vitesse qu'il veut
    # balle au pied (ticket v2-realisme/04d2 ; avant : celle de la touche, 5 m/s, qui l'empêchait d'accélérer)
    assert intention.action == "conduire" and intention.target == Vec2(45.0, 34.0) == conduite.meeting_point(touch)
    wanted = max_speed_mps(effective_rating(carrier, "Pace")) * intention.intensity
    assert intention.target_velocity == Vec2(1.0, 0.0) * wanted and wanted > 5.0
    late = cerveau.decide(carrier, cerveau.PORTEUR, ball, None, [carrier], 11.3 / 60.0, {})  # touche finie, hors de portée
    assert late.target == Vec2(42.0, 34.0) and late.target_velocity == ball_velocity(touch, 11.3)
    past = replace(carrier, position=Vec2(42.5, 35.2))  # il a dépassé le ballon, hors de portée : droit dessus
    assert cerveau.decide(past, cerveau.PORTEUR, ball, None, [past], 10.2 / 60.0, {}).target == Vec2(42.0, 34.0)


def test_a_touch_always_ends_with_the_ball_at_the_foot_and_never_rolls_back() -> None:
    runner = _runner(5.0)
    for ahead in (0.0, FOOT, 1.0, 2.5):  # ballon à sa hauteur, au pied, devant, trop loin
        touch = new_touch(runner, 0.0, Vec2(30.0 + ahead, 34.0), GOAL, FOOT)
        end = touch.period_s
        assert ball_at(touch, end).x - (30.0 + 5.0 * end) == pytest.approx(FOOT)  # au pied d'un porteur à 5 m/s
        assert min(ball_velocity(touch, 0.02 * k).x for k in range(100)) >= -1e-9
        assert max(ball_velocity(touch, 0.02 * k).x for k in range(100)) <= 5.0 + conduite.TOUCH_PUSH_MPS + 1e-9
    soft = new_touch(runner, 0.0, Vec2(32.5, 34.0), GOAL, FOOT)  # trop loin : touche amortie, ballon plus lent que lui
    assert soft.shift_m < 0.0 and ball_velocity(soft, 0.0).x < 5.0
