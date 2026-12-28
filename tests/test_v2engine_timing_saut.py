"""Timing du saut et hauteur de contact de la tête (ticket v2-realisme/L55c, DEC-229 et DEC-248) : un tirage par joueur et
par vol, perte de hauteur commune à l'atteinte, au duel et à la force, contact au front quand l'adversaire le permet."""

from __future__ import annotations

import math
import random
import statistics
from dataclasses import replace

import pytest

from v2engine import match, portee
from v2engine.ball_state import BallState
from v2engine.decision import Action, header_twin
from v2engine.duel_aerien import win_probability
from v2engine.flux import DUEL
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState
from v2engine.tete import NECK_FLOOR, NECK_MARGIN_M, head_speed_mps, header_max_speed_mps, neck_share

STILL = Vec2(0.0, 0.0)
AT = Vec2(50.0, 34.0)


def _p(name: str = "A", heading: int = 60, team: str = "home", height: float = 1.80, y: float = AT.y,
       poste: str = "DC", x: float = AT.x, jumping: int = 60, velocity: Vec2 = STILL) -> PlayerState:
    return PlayerState(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=velocity, pace=60,
                       acceleration=60, stamina=60, home_target=Vec2(x, y), height_m=height,
                       attributes={"Heading": heading, "Jumping Reach": jumping, "Strength": 60, "Balance": 60})


def _instant(player: PlayerState, others: list[PlayerState], z0: float, vz0: float, speed: float = 1.0, dt: float = 0.1,
             ball: BallState | None = None) -> tuple[float, float]:
    """Instant de prise et marge (m) d'un ballon qui passe au-dessus de `player`, sans écart de timing."""
    ball = ball or BallState(position=Vec2(AT.x - 0.1, AT.y), velocity=Vec2(speed, 0.0))
    start, end = Vec2(AT.x - 0.1, AT.y), Vec2(AT.x - 0.1 + speed * dt, AT.y)
    ceiling = portee.player_ceiling_m(player)
    first = portee.first_reachable_s(z0, vz0, ceiling, 0.0, math.inf)
    t = match._head_instant(player, ceiling, first, ball, [player, *others], start, end, dt, z0, vz0, 10.0)
    return t, ceiling - (z0 + vz0 * t - 0.5 * portee.GRAVITY_M_S2 * t * t)


# --- critères de laboratoire (A1) ---

def test_constants_validated_by_the_owner() -> None:
    assert portee.TIMING_SIGMA_POINTS == ((11.0, 0.15), (99.0, 0.03))
    assert (NECK_MARGIN_M, NECK_FLOOR) == (0.20, 0.3)


def _losses(heading: int, n: int = 40000) -> list[float]:
    p, rng = _p(heading=heading), random.Random(20261223)
    return [portee.player_ceiling_m(p) - portee.effective_ceiling_m(p, rng.gauss(0.0, portee.timing_sigma_s(p)))
            for _ in range(n)]


def test_mean_height_lost_by_heading() -> None:
    assert statistics.mean(_losses(11)) == pytest.approx(0.11, abs=0.03)
    assert statistics.mean(_losses(99)) < 0.01
    means = [statistics.mean(_losses(h, 5000)) for h in (11, 40, 60, 80, 99)]
    assert means == sorted(means, reverse=True)


def test_better_timing_wins_60_to_66_percent_of_the_duels() -> None:
    good, bad, rng = _p("Bon", 99), _p("Faible", 11, "away"), random.Random(20261223)
    chances = [win_probability(good, bad, rng.gauss(0.0, portee.timing_sigma_s(good)),
                               rng.gauss(0.0, portee.timing_sigma_s(bad))) for _ in range(40000)]
    assert 0.60 <= statistics.mean(chances) <= 0.66
    assert win_probability(good, bad) == pytest.approx(0.5)  # sans écart de timing : Heading n'y entre pas


def test_stretched_contact_keeps_at_most_45_percent_of_the_neck() -> None:
    p = _p(heading=80)
    front = head_speed_mps(header_twin(p, neck_share(NECK_MARGIN_M)))
    tight = statistics.mean(head_speed_mps(header_twin(p, neck_share(0.05 * i / 100))) for i in range(101))
    assert front == head_speed_mps(p)
    assert tight <= 0.45 * front
    assert neck_share(0.0) == NECK_FLOOR and neck_share(0.10) == pytest.approx(0.65) and neck_share(1.0) == 1.0


def test_stretched_header_is_weaker_but_keeps_the_rebound() -> None:
    ball, to = Vec2(-10.0, 0.0), Vec2(1.0, 0.0)
    p = replace(_p(heading=60), facing=Vec2(1.0, 0.0))
    strong = header_max_speed_mps(ball, to, header_twin(p, 1.0))
    weak = header_max_speed_mps(ball, to, header_twin(p, neck_share(0.0)))
    assert 0.7 * 10.0 < weak < strong


# --- perte bornée, gardien ---

def test_loss_never_goes_below_the_standing_reach() -> None:
    short = _p(height=1.65, jumping=1)
    assert portee.effective_ceiling_m(short, 1.0) == pytest.approx(portee.standing_ceiling_m(short))
    # détente perdue en entier : le contact au front reste une tête, pas la poitrine
    ceiling = portee.standing_ceiling_m(short)
    ball = BallState(position=AT, velocity=STILL)
    t = match._head_instant(short, ceiling, 0.0, ball, [short], AT, AT, 0.1, ceiling, -4.0, 0.0)
    z = ceiling - 4.0 * t - 0.5 * portee.GRAVITY_M_S2 * t * t
    assert portee.player_band(short, z) == portee.TETE


def test_keeper_hands_have_no_jump_timing() -> None:
    keeper = _p("G", 11, poste="GK", x=5.0)
    ball = BallState(position=keeper.position, velocity=STILL)
    match._draw_timing(ball, keeper, 5.0)
    assert ball.jump_timing == {}
    assert portee.effective_ceiling_m(keeper, 0.3) == portee.player_ceiling_m(keeper)


# --- un tirage par joueur et par vol ---

def test_one_draw_per_player_and_flight() -> None:
    p, ball = _p(), BallState(position=AT, velocity=STILL)
    DUEL.seed(1)
    match._draw_timing(ball, p, 1.0)  # il l'atteint debout : pas de saut
    assert ball.jump_timing == {}
    match._draw_timing(ball, p, 2.2)
    first, state = ball.jump_timing["A"], DUEL.getstate()
    for z in (2.2, 2.1, None):
        match._draw_timing(ball, p, z)
        match._effective_ceiling(p, ball)
    assert ball.jump_timing["A"] == first and DUEL.getstate() == state  # relire ne tire rien
    match._ground(ball)
    assert ball.jump_timing == {}


def test_timing_is_the_same_at_every_step_of_a_flight_and_drawn_again_after_a_bounce() -> None:
    # il suit le ballon de près, trop haut pour lui ; le ballon redescend, puis rebondit
    p = _p("A", 11, height=1.60, jumping=1)
    ball = BallState(position=AT, velocity=STILL, z=2.9, vz=3.0)
    ball.released_by = None
    seen = []
    DUEL.seed(4)
    for i in range(5):
        match._step_ball(ball, 0.1, [p], 0.1 * i)
        seen.append(ball.jump_timing.get("A"))
    assert seen[0] is not None and len(set(seen)) == 1
    far = replace(p, position=Vec2(20.0, 20.0))
    while not ball.landed:
        match._step_ball(ball, 0.1, [far], 1.0)
    assert ball.jump_timing == {}


# --- instant de prise ---

def test_alone_he_lets_the_ball_drop_to_his_forehead() -> None:
    t, margin = _instant(_p(), [], 2.25, -5.0)
    assert margin == pytest.approx(NECK_MARGIN_M, abs=1e-6) and t > 0.0


@pytest.mark.parametrize("lead, expected", [(0.0, 0.0), (0.05, 0.05), (0.10, 0.10), (0.19, 0.19), (0.21, 0.20), (0.30, 0.20)])
def test_margin_follows_his_lead_over_the_opponent(lead: float, expected: float) -> None:
    rival = _p("R", team="away", height=1.80 - lead, y=AT.y + 0.6)
    _, margin = _instant(_p(), [rival], 2.6, -5.0)
    assert margin == pytest.approx(expected, abs=1e-6)


def test_taller_opponent_leaves_him_no_wait() -> None:
    _, margin = _instant(_p(), [_p("R", team="away", height=1.95, y=AT.y + 0.6)], 2.6, -5.0)
    assert margin == pytest.approx(0.0, abs=1e-6)


def test_opponent_keeper_hands_forbid_the_wait_but_an_excluded_opponent_does_not() -> None:
    attacker = replace(_p("A"), position=Vec2(95.0, 34.0))
    keeper = _p("G", team="away", poste="GK", x=95.3)
    start = Vec2(94.9, 34.0)
    ceiling = portee.player_ceiling_m(attacker)
    ball = BallState(position=start, velocity=STILL)
    first = portee.first_reachable_s(2.6, -5.0, ceiling, 0.0, math.inf)
    args = (start, start, 0.1, 2.6, -5.0, 10.0)
    assert match._head_instant(attacker, ceiling, first, ball, [attacker, keeper], *args) == first
    ball.unsettled_until_s["G"] = 11.0
    assert match._head_instant(attacker, ceiling, first, ball, [attacker, keeper], *args) > first


def test_keeper_in_his_box_leaves_the_wait_beyond_his_contact_radius() -> None:
    """Ticket L56b : dans sa surface, un gardien à 0,9 m du ballon ne gêne pas l'attente (rayon de contact, pas celui du
    duel) ; un joueur de champ de même plafond, à la même place, l'interdit."""
    attacker, start = replace(_p("A"), position=Vec2(95.0, 34.0)), Vec2(95.0, 34.0)
    ceiling, ball = portee.player_ceiling_m(attacker), BallState(position=start, velocity=STILL)
    first = portee.first_reachable_s(2.6, -5.0, ceiling, 0.0, math.inf)
    keeper = _p("G", team="away", poste="GK", x=95.9)
    outfield = _p("R", team="away", x=95.9, height=portee.HANDS_SHARE * keeper.height_m)

    def taken(*others) -> float:
        return match._head_instant(attacker, ceiling, first, ball, [attacker, *others], start, start, 0.1, 2.6, -5.0, 10.0)

    assert portee.uses_hands(keeper) and portee.player_ceiling_m(outfield) == pytest.approx(portee.player_ceiling_m(keeper))
    assert taken(keeper) == taken() > first
    assert taken(outfield) == first


def test_keeper_out_of_his_box_waits_and_threatens_like_an_outfield_player() -> None:
    """Ticket L56b : hors de sa surface, il laisse descendre le ballon à son front, et gêne l'attente adverse dès
    `DUEL_RADIUS_M`, comme un joueur de champ ; dans sa surface, il prend le ballon dès qu'il l'atteint."""
    assert _instant(_p(poste="GK"), [], 2.6, -5.0) == _instant(_p(), [], 2.6, -5.0)
    boxed = replace(_p(poste="GK"), position=Vec2(8.0, 34.0))
    ball = BallState(position=boxed.position, velocity=STILL)
    assert match._head_instant(boxed, portee.player_ceiling_m(boxed), 0.03, ball, [boxed], boxed.position, boxed.position,
                               0.1, 3.0, -5.0, 10.0) == 0.03
    beside = {"team": "away", "height": 1.75, "y": AT.y + 0.9}  # au-delà du rayon de contact, en deçà du duel
    alone, contested = _instant(_p(), [], 2.6, -5.0), _instant(_p(), [_p("G", poste="GK", **beside)], 2.6, -5.0)
    assert contested == _instant(_p(), [_p("G", **beside)], 2.6, -5.0) and contested[0] < alone[0]


def test_rising_ball_is_taken_at_once() -> None:
    p = _p()
    ceiling = portee.player_ceiling_m(p)
    ball = BallState(position=AT, velocity=STILL)
    assert match._head_instant(p, ceiling, 0.0, ball, [p], AT, AT, 0.1, ceiling - 0.05, 3.0, 0.0) == 0.0


def test_fast_ball_leaving_his_reach_is_taken_at_the_last_moment() -> None:
    t, margin = _instant(_p(), [], portee.player_ceiling_m(_p()), -0.5, speed=20.0)
    assert t == pytest.approx((0.1 + match.CONTROL_RADIUS_M) / 20.0) and 0.0 < margin < NECK_MARGIN_M


def test_contact_height_does_not_depend_on_the_time_step(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(match, "_header_choice",
                        lambda player, *a, **k: Action("clearance", 1.0, point=player.position + Vec2(20.0, 0.0)))
    heights = []
    for dt in (0.1, 0.05):
        p = _p("A", 99)
        ball = BallState(position=Vec2(AT.x - 0.2, AT.y), velocity=Vec2(1.0, 0.0), z=2.35, vz=-0.5)
        ball.jump_timing = {"A": 0.0}
        headers: list = []
        for i in range(10):
            if headers:
                break
            match._step_ball(ball, dt, [p], i * dt, headers=headers)
        heights.append(headers[0].ball_z_m)
        assert portee.player_ceiling_m(p) - heights[-1] == pytest.approx(NECK_MARGIN_M, abs=1e-6)
    assert heights[0] == pytest.approx(heights[1], abs=0.01)


def test_choice_and_execution_read_the_same_neck_share(monkeypatch: pytest.MonkeyPatch) -> None:
    seen = {}
    real_choice, real_head = match._header_choice, match._head

    def choice(*args, **kwargs):
        seen["choice"] = kwargs["neck"]
        return real_choice(*args, **kwargs)

    def head(*args, **kwargs):
        seen["head"] = args[10]
        return real_head(*args, **kwargs)
    monkeypatch.setattr(match, "_header_choice", choice)
    monkeypatch.setattr(match, "_head", head)
    a = _p("A", 99, x=20.0)
    rival = _p("R", 99, "away", height=1.72, x=20.0, y=34.7)
    ball = BallState(position=Vec2(19.9, 34.0), velocity=Vec2(1.0, 0.0), z=2.35, vz=-5.0)
    ball.jump_timing = {"A": 0.0, "R": 0.0}
    DUEL.seed(2)
    match._step_ball(ball, 0.1, [a, rival], 10.0)
    assert seen["choice"] == seen["head"] and NECK_FLOOR <= seen["head"] < 1.0
    assert a.neck_share == 1.0  # jamais posé sur le joueur du match
