"""Posture de trois-quarts du défenseur de la dernière ligne (ticket v2-realisme/L53b, DEC-065) : il tourne le corps
depuis le ballon vers l'attaquant qu'il surveille, de max(0, θ − 90°), seulement quand son équipe n'a pas le ballon, dans
un rôle de placement ; l'attaquant est lu à la position que le défenseur en perçoit."""

from __future__ import annotations

import math
from dataclasses import replace

import pytest

from v2engine.ball_state import BallState
from v2engine.cerveau import REPLACEMENT, Intention
from v2engine.defense import MARQUAGE, PRESSEUR
from v2engine.geometry import Vec2
from v2engine.movement import desired_facing, faces_run, step
from v2engine.perception_memory import PerceptionMemory
from v2engine.posture import defender_facing, in_last_line, posture_direction, watched_attacker, without_ball
from v2engine.vision import sees
from tests.scenes import player


def _angle(v: Vec2) -> float:
    return math.degrees(math.atan2(v.y, v.x))


def _intention(role: str, mate: str | None = None) -> Intention:
    return Intention(role, "se replacer", Vec2(20.0, 34.0), mate=mate)


def _scene():
    """Défenseurs « home » (but en x = 0) : deux centraux en dernière ligne, un milieu devant ; attaquants « away »."""
    dc = player("DC1", "home", x=20.0, y=30.0, poste="DC")
    dc2 = player("DC2", "home", x=20.0, y=40.0, poste="DC")
    mc = player("MC1", "home", x=35.0, y=34.0, poste="MC")
    gk = player("GK1", "home", x=3.0, y=34.0, poste="GK")
    holder = player("A9", "away", x=45.0, y=30.0, poste="MC")
    runner = player("A10", "away", x=15.0, y=30.0, poste="BU")  # dans le dos du central
    far = player("A11", "away", x=40.0, y=60.0, poste="AIL")
    return [dc, dc2, mc, gk, holder, runner, far]


def _ball(holder: str | None = "A9", position: Vec2 = Vec2(45.0, 30.0)) -> BallState:
    return BallState(position=position, velocity=Vec2(0.0, 0.0), holder=holder)


@pytest.mark.parametrize("attacker, expected", [
    (Vec2(10.0, 1.0), 0.0),     # devant (θ = 5,7°) : il regarde le ballon
    (Vec2(0.0, 10.0), 0.0),     # θ = 90° : bord du demi-plan avant, rien ne change
    (Vec2(-10.0, 0.001), 90.0),  # pile dans son dos : de côté, ballon et attaquant à 90° chacun
])
def test_rotation_is_theta_minus_a_right_angle(attacker: Vec2, expected: float) -> None:
    out = posture_direction(Vec2(0.0, 0.0), Vec2(10.0, 0.0), attacker)
    assert _angle(out) == pytest.approx(expected, abs=0.01)


def test_rotation_keeps_the_attacker_at_the_edge_of_the_front_half_and_the_ball_in_view() -> None:
    position, ball = Vec2(0.0, 0.0), Vec2(10.0, 0.0)
    attacker = Vec2(math.cos(math.radians(-150.0)) * 8.0, math.sin(math.radians(-150.0)) * 8.0)  # θ = −150°
    out = posture_direction(position, ball, attacker)
    assert _angle(out) == pytest.approx(-60.0, abs=1e-6)  # tourné de 60° vers l'attaquant, de son côté
    d = player("D", x=0.0, y=0.0)
    d = replace(d, facing=out)
    assert sees(d, ball) and sees(d, attacker)


def test_last_line_is_the_deepest_band_of_the_starting_shape() -> None:
    players = _scene()
    assert in_last_line(players[0], players) and in_last_line(players[1], players)
    assert not in_last_line(players[2], players)  # le milieu
    assert not in_last_line(players[3], players)  # le gardien


def test_only_without_the_ball_and_in_play() -> None:
    players = _scene()
    assert without_ball("home", _ball(), players)
    assert not without_ball("away", _ball(), players)
    flight = replace(_ball(None), receiver="A10", last_pass_team="away")
    assert without_ball("home", flight, players)
    own_pass = replace(_ball(None), receiver="DC2", last_pass_team="home")
    assert not without_ball("home", own_pass, players)
    assert not without_ball("home", replace(_ball(None)), players)  # ballon libre : pas de posture


def test_defender_turns_toward_the_runner_in_his_back() -> None:
    players = _scene()
    out = defender_facing(players[0], _intention(REPLACEMENT), _ball(), players, None, 0.0)
    assert out is not None
    d = replace(players[0], facing=out)
    assert sees(d, Vec2(45.0, 30.0)) and sees(d, players[5].position)
    assert not sees(replace(players[0], facing=Vec2(1.0, 0.0)), players[5].position)  # de face, il ne le voyait pas


def test_no_posture_for_the_presser_the_midfielder_or_with_the_ball() -> None:
    players = _scene()
    assert defender_facing(players[0], _intention(PRESSEUR), _ball(), players, None, 0.0) is None
    assert defender_facing(players[2], _intention(REPLACEMENT), _ball(), players, None, 0.0) is None
    own = _ball("DC2", Vec2(20.0, 40.0))
    assert defender_facing(players[0], _intention(REPLACEMENT), own, players, None, 0.0) is None


def test_marker_watches_his_designated_attacker() -> None:
    players = _scene()
    where = watched_attacker(players[0], _intention(MARQUAGE, "A11"), players, None, 0.0)
    assert where == players[6].position


def test_attacker_is_read_where_the_defender_perceives_him() -> None:
    """Sans omniscience : l'attaquant parti dans son dos sans être vu reste, pour lui, à sa dernière place vue."""
    players = _scene()
    seen_runner = replace(players[5], position=Vec2(30.0, 30.0))  # vu devant lui, immobile
    memory = PerceptionMemory([*players[:5], seen_runner, players[6]], 0.0)
    where = watched_attacker(players[0], _intention(REPLACEMENT), players, memory, 1.0)
    assert where == Vec2(30.0, 30.0)
    assert defender_facing(players[0], _intention(REPLACEMENT), _ball(), players, memory, 1.0) is not None
    assert _angle(defender_facing(players[0], _intention(REPLACEMENT), _ball(), players, memory, 1.0)) \
        == pytest.approx(_angle(Vec2(45.0, 30.0) - players[0].position), abs=1e-6)  # devant lui : il regarde le ballon


def test_posture_replaces_the_ball_only_outside_a_fast_run_or_a_gesture() -> None:
    at, ball, side = Vec2(0.0, 0.0), Vec2(10.0, 0.0), Vec2(0.0, 1.0)
    assert desired_facing(at, Vec2(1.0, 0.0), ball, posture=side) == side
    fast = Vec2(9.0, 0.0)
    assert desired_facing(at, fast, ball, posture=side) == fast  # course rapide : sa course
    assert _angle(desired_facing(at, Vec2(1.0, 0.0), ball, turning=True, posture=side)) == pytest.approx(0.0)


def test_faces_run_still_reads_the_ball() -> None:
    """Le choix « se retourner vers sa course » garde le ballon pour référence : `step` ne lui passe pas la posture."""
    p = player("D", x=20.0, y=34.0, poste="DC")
    ball = Vec2(40.0, 34.0)
    with_posture = step(p, 0.1, Vec2(20.0, 34.0), 0.0, look_at=ball, posture=Vec2(0.0, 1.0))
    without = step(p, 0.1, Vec2(20.0, 34.0), 0.0, look_at=ball)
    assert with_posture.facing_run == without.facing_run == faces_run(False, 0.0, Vec2(0.0, 0.0), ball, p.position)
    assert with_posture.position == without.position
    assert with_posture.facing != without.facing
