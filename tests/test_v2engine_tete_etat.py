"""État au contact de la remise de la tête (ticket v2-realisme/L55b, DEC-230) : sensibilité S de la loi du choc
(ballon dur, déviation forte), geste en déséquilibre (contexte existant, × (1 + pénalité)), contact perdu du duel aérien
appliqué avant le geste."""

from __future__ import annotations

import math
import random
import statistics
from dataclasses import replace

import pytest

from v2engine import duel_aerien, match, possession
from v2engine.ball_state import BallState
from v2engine.decision import header_twin
from v2engine.duel import after_contact_speed_loss, off_balance_penalty
from v2engine.flux import PASSE
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState
from v2engine.tete import RESTITUTION, S_REF, header_max_speed_mps, sensitivity, strike
from tests.scenes import seed_scene

EAST = Vec2(1.0, 0.0)
STILL = Vec2(0.0, 0.0)


def _p(name: str = "A", heading: int = 60, x: float = 90.0, y: float = 34.0, velocity: Vec2 = STILL,
       team: str = "home", height: float = 1.80, **attributes: int) -> PlayerState:
    return PlayerState(name=name, team=team, poste="BU", position=Vec2(x, y), velocity=velocity, pace=60,
                       acceleration=60, stamina=60, home_target=Vec2(x, y), facing=EAST, height_m=height,
                       attributes={"Heading": heading, "Passing": 60, "Technique": 60, "Composure": 60,
                                   **{k.replace("_", " "): v for k, v in attributes.items()}})


def _out(v_in: float, deviation_deg: float, v_out: float = 10.0) -> tuple[Vec2, Vec2]:
    th = math.radians(deviation_deg)
    return Vec2(v_in, 0.0), Vec2(v_out * math.cos(th), v_out * math.sin(th))


def test_reference_validated_by_the_owner() -> None:
    assert S_REF == 1.90


@pytest.mark.parametrize("v_in", [6.0, 10.0, 15.0, 20.0])
def test_return_sensitivity_is_one_plus_speed_ratio(v_in: float) -> None:
    ball, out = _out(v_in, 179.999)
    assert sensitivity(ball, out, STILL) == pytest.approx(1.0 + v_in / 10.0, abs=1e-3)


def test_sensitivity_matches_a_finite_difference_of_the_strike() -> None:
    # même définition que la loi du choc : front tourné de ± h, vitesse de la tête le long de n gardée
    ball, out, body = Vec2(12.0, 2.0), Vec2(-3.0, 8.0), Vec2(1.5, -0.5)
    d = out - ball
    lam = d.length()
    n = d * (1.0 / lam)
    s = (ball - body).x * n.x + (ball - body).y * n.y + lam / (1.0 + RESTITUTION)  # vitesse de la tête le long de n
    a0, h = math.atan2(n.y, n.x), 1e-5

    def angle(a: float) -> float:
        nn = Vec2(math.cos(a), math.sin(a))
        o = strike(ball, nn, body + nn * s)
        return math.atan2(o.y, o.x)
    assert strike(ball, n, body + n * s).x == pytest.approx(out.x, abs=1e-9)
    numeric = abs((angle(a0 + h) - angle(a0 - h)) / (2 * h))
    assert sensitivity(ball, out, body) == pytest.approx(numeric, rel=1e-4)


def test_hard_balls_and_strong_deviations_are_harder() -> None:
    # ballon lent effleuré : facile ; ballon dur, à déviation égale : plus difficile ; plus dévié : plus difficile
    assert sensitivity(*_out(6.0, 10.0), STILL) == pytest.approx(0.51, abs=0.01)
    at_90 = [sensitivity(*_out(v, 90.0), STILL) for v in (6.0, 10.0, 15.0, 20.0)]
    assert at_90 == sorted(at_90) and at_90[-1] - at_90[0] > 0.8
    hard = [sensitivity(*_out(15.0, d), STILL) for d in (60.0, 90.0, 120.0, 150.0, 175.0)]
    assert hard == sorted(hard)
    assert sensitivity(Vec2(5.0, 0.0), Vec2(5.0, 0.0), STILL) == 1.0  # aucune déviation : rien à amplifier


def test_spread_is_sensitivity_over_reference_at_the_pass_speed() -> None:
    passer, target = _p(), Vec2(102.0, 34.0)
    ball = Vec2(-14.0, 1.0)
    cap = header_max_speed_mps(ball, target - passer.position, passer)
    speed = possession._launch_speed(12.0, cap)
    expected = sensitivity(ball, Vec2(speed, 0.0), passer.velocity) / S_REF
    assert possession.header_spread(passer, target, ball, cap) == pytest.approx(expected)


def test_off_balance_widens_the_header_like_the_strike_and_spread_only_the_direction() -> None:
    receiver = _p("R", x=102.0)
    steady = header_twin(_p())
    shaken = replace(steady, off_balance=0.2)
    d0, l0 = possession.pass_error_sigmas(steady, receiver, [], one_touch=True, header=True)
    d1, l1 = possession.pass_error_sigmas(shaken, receiver, [], one_touch=True, header=True)
    assert d1 == pytest.approx(1.2 * d0) and l1 == pytest.approx(1.2 * l0)
    d2, l2 = possession.pass_error_sigmas(steady, receiver, [], one_touch=True, header=True, header_spread=1.3)
    assert d2 == pytest.approx(1.3 * d0) and l2 == pytest.approx(l0)
    # passe au pied : loi inchangée (le déséquilibre n'y entre pas, dette D-66)
    assert possession.pass_error_sigmas(replace(_p(), off_balance=0.2), receiver, [], one_touch=True) \
        == possession.pass_error_sigmas(_p(), receiver, [], one_touch=True)


def test_harder_header_is_drawn_wider_and_judged_less_accurate() -> None:
    receiver = _p("R", x=102.0)
    passer = header_twin(_p())
    errors, chances = {}, {}
    for spread in (0.8, 1.3):
        chances[spread] = possession.pass_accuracy_probability(passer, receiver, [], one_touch=True,
                                                               header_cap_mps=12.0, header_spread=spread)
        PASSE.seed(20261222)
        aims = [possession.pass_aim(passer, receiver, [], one_touch=True, header_cap_mps=12.0, header_spread=spread)
                for _ in range(400)]
        errors[spread] = statistics.median(abs(math.degrees(math.atan2(a.y - 34.0, a.x - 90.0))) for a in aims)
    assert errors[1.3] > errors[0.8]
    assert chances[1.3] < chances[0.8]


@pytest.fixture
def _no_aerial_fouls(monkeypatch: pytest.MonkeyPatch) -> None:
    for situation in duel_aerien.FOUL_FACTOR:
        monkeypatch.setitem(duel_aerien.FOUL_FACTOR, situation, 0.0)


@pytest.mark.usefixtures("_no_aerial_fouls")
def test_contact_lost_in_the_air_is_felt_at_the_header(monkeypatch: pytest.MonkeyPatch) -> None:
    # grand mais faible (gagne souvent le ballon, perd le contact) contre petit et fort : au moment de choisir son geste,
    # le grand gagnant porte déjà le déséquilibre (Balance) et la vitesse perdue, appliquée une seule fois
    run = Vec2(5.0, 0.0)
    tall = _p("Grand", x=50.0, velocity=run, height=1.95, Jumping_Reach=50, Strength=1, Balance=20)
    short = _p("Petit", x=50.0, velocity=run, team="away", height=1.70, Jumping_Reach=50, Strength=99, Balance=20)
    seen: dict[str, tuple[float, Vec2]] = {}
    real = match._header_choice

    def spy(player, *args, **kwargs):
        seen[player.name] = (player.off_balance, player.velocity)
        return real(player, *args, **kwargs)
    monkeypatch.setattr(match, "_header_choice", spy)
    checked = 0
    for seed in range(30):
        seen.clear()
        players = [replace(tall, position=Vec2(50.0, 33.7 if seed % 2 else 34.3)),
                   replace(short, position=Vec2(50.0, 34.3 if seed % 2 else 33.7))]
        ball = BallState(position=Vec2(49.5, 34.0), velocity=Vec2(10.0, 0.0))
        ball.z, ball.vz, ball.last_pass_team = 2.1, 0.0, "home"
        records = []
        seed_scene(seed)
        match._step_ball(ball, 0.1, players, 10.0, aerial_duels=records)
        if records and records[0].winner == "Grand" and "Grand" in seen:
            unsteady, velocity = seen["Grand"]
            assert unsteady == pytest.approx(off_balance_penalty(tall)) and unsteady > 0.0
            assert velocity.x == pytest.approx(5.0 * (1.0 - after_contact_speed_loss(tall)))
            assert players[0].velocity.x == pytest.approx(velocity.x)  # pas une seconde fois à la retombée
            checked += 1
    assert checked >= 5


def test_flux_untouched_by_the_sensitivity() -> None:
    state = random.getstate()
    PASSE.seed(3)
    before = PASSE.random()
    PASSE.seed(3)
    possession.header_spread(_p(velocity=Vec2(2.0, 1.0)), Vec2(100.0, 30.0), Vec2(-11.0, 4.0), 14.0)
    assert PASSE.random() == before
    assert random.getstate() == state
