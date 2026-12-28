"""Dégagement de la tête et contre au départ du pied (ticket v2-realisme/L57b, DEC-249) : force du choc à 45° depuis la
hauteur du contact, écart selon Heading seul, même loi au choix et à l'exécution ; au pied, le contre compte."""

from __future__ import annotations

import math
import statistics
from dataclasses import replace

import pytest

from tests.scenes import player, seed_scene
from v2engine import match, possession
from v2engine.ball_state import BallState
from v2engine.danger import danger, loss_cost
from v2engine.decision import (CLEARANCE_DISTANCE_M, CLEARANCE_KEEP_SHARE, LAUNCH_BLOCK_PROBABILITY, Action,
                               choose_action, clearance_direction, clearance_point, foot_clearance_options, header_options,
                               header_twin, option_value)
from v2engine.flux import seed_streams
from v2engine.duel_aerien import AerialDuelResult
from v2engine.geometry import Vec2
from v2engine.possession import header_clearance_launch, header_clearance_reach
from v2engine.tete import header_max_speed_mps
from v2engine.trace import EventLog

GOAL = Vec2(105.0, 34.0)
INCOMING = Vec2(-9.0, 0.0)  # ballon reçu de face, 9 m/s
FORWARD = Vec2(1.0, 0.0)


def _defender(heading: int = 55, **notes: int):
    return header_twin(player("D", "home", 12.0, 34.0, "DC", Heading=heading, **notes))


def _launch(defender, seed: int, z: float = 1.8, opponents=()):
    seed_streams(seed)
    return header_clearance_launch(defender, FORWARD, INCOMING, z, opponents)


def _off_axis_deg(defender, n: int = 300, **k) -> float:
    return statistics.pstdev(math.degrees(math.atan2(v.y, v.x)) for v, _ in (_launch(defender, s, **k) for s in range(n)))


def test_total_speed_is_never_above_the_strike_and_leaves_at_45_degrees() -> None:
    for heading in (11, 55, 99):
        defender = _defender(heading)
        cap = header_max_speed_mps(INCOMING, FORWARD, defender)
        for seed in range(100):
            horizontal, vertical = _launch(defender, seed)
            assert math.hypot(horizontal.length(), vertical) <= cap + 1e-9  # vitesse TOTALE, pas horizontale
            assert vertical == pytest.approx(horizontal.length())


def test_an_extreme_length_error_never_breaks_the_root(monkeypatch: pytest.MonkeyPatch) -> None:
    """Point C du ticket L56b : un écart de longueur sous - 100 % donne une vitesse nulle, pas une erreur de calcul."""
    monkeypatch.setattr(possession, "pass_error_sigmas", lambda *a, **k: (0.0, 1.0))
    monkeypatch.setattr(possession.PASSE, "gauss", lambda mu, sigma: -10.0 * sigma)
    out, rise = _launch(_defender(), 0)
    assert out.length() == 0.0 and rise == 0.0


def test_reach_emerges_from_heading_and_contact_height_not_from_strength() -> None:
    low, high = (header_clearance_reach(_defender(h), FORWARD, INCOMING, 1.8)[1] for h in (11, 99))
    assert 8.0 < low < 14.0 and 17.0 < high < 23.0 and high > low
    assert header_clearance_reach(_defender(), FORWARD, INCOMING, 2.4)[1] > \
        header_clearance_reach(_defender(), FORWARD, INCOMING, 1.6)[1]
    assert header_clearance_reach(_defender(Strength=99), FORWARD, INCOMING, 1.8) == \
        header_clearance_reach(_defender(Strength=11), FORWARD, INCOMING, 1.8)


def test_spread_follows_heading_alone_and_the_state_at_contact() -> None:
    poor, good = _off_axis_deg(_defender(11)), _off_axis_deg(_defender(99))
    assert poor > 2.0 * good
    assert _off_axis_deg(_defender(Passing=99)) == _off_axis_deg(_defender(Passing=11))  # ne vise pas un partenaire
    unsettled = _defender()
    unsettled.off_balance = 0.3
    assert _off_axis_deg(unsettled) == pytest.approx(1.3 * _off_axis_deg(_defender()), rel=1e-6)
    assert _off_axis_deg(_defender(), opponents=[player("X", "away", 12.5, 34.0)]) > _off_axis_deg(_defender())


def test_choice_and_execution_share_the_same_law() -> None:
    defender = _defender()
    [clear] = [o for o in header_options(defender, [], GOAL, None, [defender], INCOMING, header_z_m=1.8)
               if o.kind == "clearance"]
    point = clearance_point(defender, header_clearance_reach(defender, FORWARD, INCOMING, 1.8)[1])
    assert clear.point == point and point.x < 12.0 + CLEARANCE_DISTANCE_M
    assert clear.value == pytest.approx(option_value(defender, None, CLEARANCE_KEEP_SHARE, danger(point, "home"), point))


@pytest.mark.parametrize("team, x, sign", [("home", 12.0, 1.0), ("away", 93.0, -1.0)])
def test_ball_leaves_from_the_contact_height_forward(team: str, x: float, sign: float) -> None:
    defender = player("D", team, x, 34.0, "DC", Heading=60)
    ball = BallState(position=defender.position, velocity=Vec2(-sign * 9.0, 0.0))
    seed_streams(3)
    match._head(ball, defender, Action("clearance", 1.0, point=clearance_point(defender)), [defender], 10.0, None, None,
                None, "passe au sol", 1.83)
    assert ball.z == 1.83 and ball.vz == pytest.approx(ball.velocity.length())
    assert ball.velocity.x * sign > 0.0 and clearance_direction(defender).x == sign
    assert ball.aerial_kind == match.DEGAGEMENT_TETE and ball.receiver is None


def test_foot_clearance_counts_the_block_and_the_loss_on_the_spot() -> None:
    holder = player("D", "home", 18.0, 34.0, "DC")
    ahead, beside = player("X", "away", 19.5, 34.0, "BU"), player("X", "away", 18.0, 35.5, "BU")
    [free] = foot_clearance_options(holder, [holder, beside], None)
    [blocked] = foot_clearance_options(holder, [holder, ahead], None)
    assert free.value == option_value(holder, None, CLEARANCE_KEEP_SHARE, danger(free.point, "home"), free.point)
    assert blocked.value == pytest.approx((1.0 - LAUNCH_BLOCK_PROBABILITY) * free.value
                                          - LAUNCH_BLOCK_PROBABILITY * loss_cost(holder.position, "home"))
    assert blocked.value < free.value
    [unseen] = foot_clearance_options(holder, [holder, ahead], None, [beside])  # pas vu devant lui : jugé libre
    assert unseen.value == blocked.value and unseen.seen_value == free.value


# Choc incapable d'envoyer le ballon vers l'avant (DEC-250) : il court vers son but plus vite que le ballon.
SLOW = Vec2(-4.0, 0.0)


def _chaser(x: float = 20.0):
    return replace(player("D", "home", x, 34.0, "DC"), velocity=Vec2(-7.0, 0.0), facing=Vec2(-1.0, 0.0))


def test_no_clearance_when_the_strike_cannot_send_the_ball_forward() -> None:
    chaser = header_twin(_chaser())
    assert header_max_speed_mps(SLOW, FORWARD, chaser) == 0.0
    for cushion in (True, False):
        assert header_options(chaser, [], GOAL, None, [chaser], SLOW, cushion=cushion, header_z_m=1.8) == []
    assert choose_action(chaser, [chaser], GOAL, None, one_touch=True, header=True, ball_velocity=SLOW, cushion=False,
                         header_z_m=1.8) is None


def test_last_resort_is_a_header_to_a_mate_he_can_reach_even_in_his_half() -> None:
    chaser = header_twin(_chaser(40.0))
    behind = player("Appui", "home", 15.0, 34.0, "DC")  # 25 m : au-delà de la portée ordinaire d'une remise
    action = choose_action(chaser, [chaser, behind], GOAL, None, one_touch=True, header=True, ball_velocity=SLOW,
                           cushion=False, header_z_m=1.8)
    assert action.kind == "pass" and action.one_touch and action.target.name == "Appui"
    assert header_max_speed_mps(SLOW, behind.position - chaser.position, chaser) > 0.0


def test_no_header_to_a_mate_the_strike_cannot_reach() -> None:
    chaser = header_twin(_chaser(40.0))
    ahead = player("Devant", "home", 50.0, 34.0, "MC")
    action = choose_action(chaser, [chaser, ahead], GOAL, None, one_touch=True, header=True, ball_velocity=SLOW,
                           cushion=False, header_z_m=1.8)
    assert action is None


def test_duel_won_without_any_possible_header_leaves_the_ball_alone(monkeypatch: pytest.MonkeyPatch) -> None:
    """Il gagne le duel mais aucun geste n'est possible : le ballon continue, le perdant retombe, pas de second duel."""
    monkeypatch.setattr(match, "_aerial_foul", lambda *a, **k: False)
    monkeypatch.setattr(match, "resolve_aerial_duel", lambda a, b, *t: AerialDuelResult(
        *((a, b) if a.name == "D" else (b, a)), probability=0.5, contact_loser=()))
    seed_scene(3)
    players = [_chaser(), replace(player("Rival", "away", 20.3, 34.3, "BU"), velocity=Vec2(-7.0, 0.0))]
    ball = BallState(position=Vec2(20.2, 34.0), velocity=SLOW)
    ball.z, ball.vz, ball.last_pass_team, ball.last_toucher, ball.log = 1.9, 0.0, "away", "Passeur", EventLog([])
    headers, duels = [], []
    for i in range(2):
        match._step_ball(ball, 0.1, players, 10.0 + 0.1 * i, headers=headers, aerial_duels=duels)
        if i == 0:
            assert len(duels) == 1 and ball.unsettled_until_s["Rival"] > 10.1
            assert ball.let_drop == {"D"}
    assert headers == [] and len(duels) == 1
    assert -4.0 <= ball.velocity.x < -3.8 and ball.velocity.y == 0.0  # freiné par l'air seul
    assert ball.last_toucher == "Passeur" and ball.holder is None
