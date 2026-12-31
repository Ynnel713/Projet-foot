"""Le premier défenseur s'arrête à la distance qui lui laisse le temps de réagir (ticket v2-realisme/L206, DEC-353)."""

from __future__ import annotations

import math
from dataclasses import replace

import pytest

from v2engine import match
from v2engine.anticipation import reaction_delay_s
from v2engine.ball_state import BallState
from v2engine.cerveau import PRESSEUR, think
from v2engine.defense import DefensiveRoles, press_point, standoff_margin_m, stop_distance_m
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState, decel_max_mps2, step
from v2engine.situation import DEFENSE_PLACEE

GOAL = Vec2(0.0, 34.0)  # but défendu par l'équipe à domicile
WEST, EAST = Vec2(-1.0, 0.0), Vec2(1.0, 0.0)


def _man(name: str, team: str, x: float, facing: Vec2 = EAST, velocity: Vec2 = Vec2(0.0, 0.0), poste: str = "MC", **notes: float) -> PlayerState:
    spot = Vec2(x, 34.0)
    return PlayerState(name=name, team=team, poste=poste, position=spot, velocity=velocity, pace=60, acceleration=60, stamina=60,
                       home_target=spot, facing=facing, attributes={"Anticipation": 55, "Aggression": 55, "Agility": 60, "Dribbling": 60, **notes})


HOLDER = _man("P", "away", 50.0, WEST)


def _margin(presser: PlayerState, holder: PlayerState = HOLDER, ball: Vec2 | None = None) -> float:
    return standoff_margin_m(presser, holder, ball or holder.position, GOAL)


def test_he_leaves_room_to_react_to_a_standing_carrier_who_faces_him() -> None:
    assert 1.0 < _margin(_man("D", "home", 45.0)) < 2.0


def test_a_slow_reader_stands_further_off() -> None:
    margins = [_margin(_man("D", "home", 45.0, Anticipation=n)) for n in (99, 55, 11)]
    assert margins == sorted(margins) and margins[0] < 0.7 * margins[2]


def test_a_quicker_carrier_keeps_him_further_off() -> None:
    presser = _man("D", "home", 45.0)
    assert _margin(presser, replace(HOLDER, acceleration=90)) > _margin(presser, replace(HOLDER, acceleration=30))


def test_he_goes_tight_on_a_carrier_with_his_back_to_goal() -> None:
    presser = _man("D", "home", 45.0)
    assert _margin(presser, replace(HOLDER, facing=EAST)) < 0.5 * _margin(presser)
    slow = replace(HOLDER, facing=EAST, attributes={**HOLDER.attributes, "Agility": 11})
    assert _margin(_man("D", "home", 45.0, Anticipation=99), slow) == 0.0


def test_speed_already_followed_is_not_counted_twice() -> None:
    """Porteur déjà lancé à fond : il ne gagne plus rien en accélérant."""
    assert _margin(_man("D", "home", 45.0), replace(HOLDER, velocity=Vec2(-9.0, 0.0))) == 0.0


def test_he_goes_for_a_ball_pushed_too_far() -> None:
    presser = _man("D", "home", 45.0)
    assert _margin(presser, ball=Vec2(46.0, 34.0)) == 0.0
    assert _margin(presser, ball=Vec2(49.6, 34.0)) > 1.0


def test_he_stops_there_and_never_backs_off_to_take_the_margin() -> None:
    far, near, touching = (_man("D", "home", x) for x in (42.0, 48.0, 49.5))
    stop = stop_distance_m(far)

    def gap(presser: PlayerState) -> float:
        return press_point(presser, HOLDER, None, aim=GOAL, margin_m=1.5).distance_to(HOLDER.position)
    assert gap(far) == pytest.approx(stop + 1.5)
    assert gap(near) == pytest.approx(2.0)
    assert gap(touching) == pytest.approx(stop)


def test_approach_speed_leaves_time_to_react_and_brake() -> None:
    """v·t + v²/(2·a) ne dépasse jamais la distance restante, une fois la première seconde de freinage passée."""
    man, target, t = _man("D", "home", 30.0), Vec2(50.0, 34.0), 0.7
    a, speeds = decel_max_mps2(60), []
    for _ in range(100):
        man = step(man, 0.1, target, 0.0, reaction_s=t)
        v, d = man.velocity.length(), man.position.distance_to(target)
        assert v * t + v * v / (2.0 * a) <= d + 0.05
        speeds.append(v)
    assert max(speeds) > 5.0 and man.position.distance_to(target) < 0.3


def test_without_reaction_time_the_run_is_unchanged() -> None:
    man = _man("D", "home", 30.0, velocity=Vec2(5.0, 1.0))
    assert step(man, 0.1, Vec2(34.0, 34.0), 0.0) == step(man, 0.1, Vec2(34.0, 34.0), 0.0, reaction_s=0.0)
    late = step(man, 0.1, Vec2(34.0, 34.0), 0.0, reaction_s=0.7)
    assert late.velocity.length() < step(man, 0.1, Vec2(34.0, 34.0), 0.0).velocity.length()


@pytest.mark.parametrize("held", (True, False))
def test_the_presser_carries_his_own_delay_and_stands_off(held: bool) -> None:
    """Ballon tenu, ou en vol vers le porteur : même règle."""
    presser, keeper = _man("D", "home", 40.0, Anticipation=20), _man("G", "home", 2.0, poste="GK")
    passer = _man("Q", "away", 70.0, WEST)
    ball = BallState(position=HOLDER.position, velocity=Vec2(0.0, 0.0), holder="P") if held else BallState(
        position=Vec2(58.0, 34.0), velocity=Vec2(-9.0, 0.0), holder=None, receiver="P", last_pass_team="away")
    players = [presser, keeper, HOLDER, passer]
    roles = DefensiveRoles()
    roles.update(players, ball, None, 100.0)
    order = roles.assignments["D"]
    assert order.role == PRESSEUR and order.reaction_s == reaction_delay_s(presser)
    assert order.target.distance_to(roles.pressed_holder.position) > stop_distance_m(presser) + 0.5
    if held:
        got = think(presser, ball, players, 100.0 / 60.0, {}, situation=DEFENSE_PLACEE, defense=roles)
        assert got.role == PRESSEUR and got.reaction_s == order.reaction_s


def test_he_ends_two_to_three_metres_from_a_still_carrier_when_the_team_presses() -> None:
    presser, keeper, roles = _man("D", "home", 44.0), _man("G", "home", 2.0, poste="GK"), DefensiveRoles()
    roles.trigger_until["home"] = 1e9  # pressing d'équipe : il ne contient pas (format-court/03a)
    ball = BallState(position=HOLDER.position, velocity=Vec2(0.0, 0.0), holder="P")
    for k in range(40):
        roles.update([presser, keeper, HOLDER], ball, None, 100.0 + k / 10.0)
        order = roles.assignments["D"]
        presser = step(presser, 0.1, order.target, 1.0, order.intensity, order.target_velocity, reaction_s=order.reaction_s)
    assert 2.0 < presser.position.distance_to(HOLDER.position) < 3.2
    assert not math.isnan(presser.position.x)


@pytest.mark.parametrize("ball_x, tight", ((50.0, False), (46.0, True)))
def test_the_collective_reads_the_ball_not_the_carrier(ball_x: float, tight: bool) -> None:
    """Ballon tenu mais poussé trop loin : `DefensiveRoles.update` envoie le presseur sans marge (contrôle qualité du L206)."""
    presser, keeper, roles = _man("D", "home", 45.0), _man("G", "home", 2.0, poste="GK"), DefensiveRoles()
    ball = BallState(position=Vec2(ball_x, 34.0), velocity=Vec2(0.0, 0.0), holder="P")
    roles.update([presser, keeper, HOLDER], ball, None, 100.0)
    extra = roles.assignments["D"].target.distance_to(HOLDER.position) - stop_distance_m(presser)
    assert extra == pytest.approx(0.0, abs=1e-6) if tight else extra > 0.5


def test_the_match_brakes_with_the_presser_s_delay(monkeypatch) -> None:
    """`match._step_player` transmet à `step` le délai de réaction de l'ordre reçu (contrôle qualité du L206)."""
    presser, keeper, roles = _man("D", "home", 44.0, velocity=Vec2(5.0, 0.0)), _man("G", "home", 2.0, poste="GK"), DefensiveRoles()
    players = [presser, keeper, HOLDER]
    ball = BallState(position=HOLDER.position, velocity=Vec2(0.0, 0.0), holder="P")
    roles.update(players, ball, None, 100.0)
    seen: list[float] = []
    monkeypatch.setattr(match, "step", lambda *a, **k: seen.append(k["reaction_s"]) or step(*a, **k))
    moved = match._step_player(presser, ball, 0.1, 100.0 / 60.0, players, defense=roles)
    assert seen == [reaction_delay_s(presser)]
    assert moved.velocity.length() < presser.velocity.length()


def test_a_faster_carrier_or_better_dribbler_keeps_him_further_off() -> None:
    presser, running = _man("D", "home", 45.0), replace(HOLDER, velocity=Vec2(-3.0, 0.0))
    better = replace(running, attributes={**HOLDER.attributes, "Dribbling": 95})
    assert _margin(presser, replace(running, pace=95)) > _margin(presser, running)
    assert _margin(presser, better) > _margin(presser, running)


# --- côté but (ticket v2-realisme/L207, DEC-360) ----------------------------------------------------------------------

def _beside(x: float, y: float) -> PlayerState:
    return replace(_man("D", "home", x), position=Vec2(x, y))


@pytest.mark.parametrize("presser", (_beside(54.0, 34.0), _beside(50.0, 38.0), _beside(46.0, 34.0)), ids=("derrière", "à côté", "devant"))
def test_he_contains_between_the_carrier_and_his_goal(presser: PlayerState) -> None:
    place = press_point(presser, HOLDER, None, margin_m=1.5)
    assert place.y == pytest.approx(34.0) and place.x == pytest.approx(50.0 - min(stop_distance_m(presser) + 1.5, 4.0))


def test_without_a_margin_he_takes_the_shortest_way() -> None:
    behind, beside = _beside(54.0, 34.0), _beside(50.0, 38.0)
    assert press_point(behind, HOLDER, None).x > 50.0
    assert press_point(beside, HOLDER, None).y > 34.0


def test_he_still_closes_the_lane_by_a_short_arc() -> None:
    """Côté but, il se décale vers le receveur sans quitter la route du but : 1,5 m d'arc au plus."""
    straight, mate = press_point(_beside(54.0, 34.0), HOLDER, None, margin_m=1.5), replace(_man("R", "away", 50.0), position=Vec2(50.0, 54.0))
    closed = press_point(_beside(54.0, 34.0), HOLDER, mate, margin_m=1.5)
    assert closed.y > straight.y and closed.distance_to(straight) == pytest.approx(1.5) and closed.x < 50.0


def test_the_other_team_contains_on_its_own_side() -> None:
    presser, holder = replace(_man("D", "away", 46.0), facing=WEST), _man("P", "home", 50.0)
    assert press_point(presser, holder, None, margin_m=1.5).x > 50.0


def test_edges_stay_finite() -> None:
    on_him = press_point(_beside(50.0, 34.0), HOLDER, None, margin_m=1.5)
    assert on_him.distance_to(HOLDER.position) == pytest.approx(stop_distance_m(_beside(50.0, 34.0)))
    for x in (0.0, 1.5):  # porteur sur la ligne, ou trop près du but pour qu'il s'y glisse : au plus court
        close = replace(HOLDER, position=Vec2(x, 34.0))
        assert press_point(_beside(8.0, 34.0), close, None, margin_m=1.5).x > x


def test_the_collective_sends_a_beaten_presser_to_the_goal_side() -> None:
    """Par `DefensiveRoles.update` : presseur derrière le porteur face au but, puis porteur de dos (marge nulle, au plus court)."""
    keeper, presser = _man("G", "home", 2.0, poste="GK"), _man("D", "home", 54.0, Anticipation=20)
    ball = BallState(position=HOLDER.position, velocity=Vec2(0.0, 0.0), holder="P")
    roles = DefensiveRoles()
    roles.update([presser, keeper, HOLDER], ball, None, 100.0)
    assert roles.assignments["D"].target.x < HOLDER.position.x - 1.0
    roles = DefensiveRoles()
    quick, turned = _man("D", "home", 54.0, Anticipation=99), replace(HOLDER, facing=EAST, attributes={**HOLDER.attributes, "Agility": 11})
    roles.trigger_until["home"] = 1e9  # pressing d'équipe
    roles.update([quick, keeper, turned], ball, None, 100.0)
    assert roles.assignments["D"].target.x > HOLDER.position.x


def test_he_ends_goal_side_of_a_still_carrier() -> None:
    presser, keeper, roles = _man("D", "home", 56.0), _man("G", "home", 2.0, poste="GK"), DefensiveRoles()
    ball = BallState(position=HOLDER.position, velocity=Vec2(0.0, 0.0), holder="P")
    for k in range(60):
        roles.update([presser, keeper, HOLDER], ball, None, 100.0 + k / 10.0)
        order = roles.assignments["D"]
        presser = step(presser, 0.1, order.target, 1.0, order.intensity, order.target_velocity, reaction_s=order.reaction_s)
    assert presser.position.x < HOLDER.position.x - 1.0
