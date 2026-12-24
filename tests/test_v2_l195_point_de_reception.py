"""Point de réception stable jusqu'au contact (ticket v2-realisme/L195, DEC-254) : `anticipation.meeting_point` compte la
portée de contact du receveur et essaie le passage du ballon au plus près de lui, entre deux instants de sa grille."""

from __future__ import annotations

import itertools
import math

import pytest

from v2engine import freinage, match, portee, shooting
from v2engine.anticipation import meeting_point
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState, step, time_to_reach_s

DT = 0.1
SPEEDS = (5.0, 8.0, 10.0, 15.0, 20.0, 25.0, 30.0)
GAPS = (0.0, 0.3, 0.6, 0.9, 0.99, 1.0)
RUNS = (Vec2(0.0, 0.0), Vec2(-5.0, 0.0), Vec2(5.0, 0.0), Vec2(0.0, 5.0), Vec2(0.0, -5.0))


def _receiver(x: float, y: float, velocity: Vec2 = Vec2(0.0, 0.0), poste: str = "MC") -> PlayerState:
    return PlayerState(name="R", team="home", poste=poste, position=Vec2(x, y), velocity=velocity, pace=60,
                       acceleration=60, stamina=60, home_target=Vec2(x, y))


def test_the_reach_is_the_existing_contact_reach_of_the_receiver() -> None:
    """Aucune portée nouvelle : la même source que le contre et que le contact du receveur et du lecteur."""
    assert portee.LEG_REACH_M == shooting.BLOCK_WIDTH_M == match.RECEIVER_REACH_M == match.READER_REACH_M == 1.0


def test_a_ball_about_to_pass_within_reach_is_never_met_beyond_its_nearest_point() -> None:
    """Ballon de 5 à 30 m/s, à toute distance devant le receveur (pas de la grille compris), écart de 0 à 1 m, receveur
    arrêté ou lancé dans les quatre sens : le point visé est sur la trajectoire, jamais au-delà du passage au plus près."""
    checked = 0
    for speed, gap, run, ahead in itertools.product(SPEEDS, GAPS, RUNS, [0.05 + 0.35 * i for i in range(40)]):
        if freinage.travel_time_s(ahead, speed) is None:
            continue  # il s'arrête avant de passer devant lui
        point = meeting_point(_receiver(20.0 + ahead, 34.0 + gap, run), Vec2(20.0, 34.0), Vec2(speed, 0.0))
        assert abs(point.y - 34.0) < 1e-9
        assert 20.0 - 1e-9 <= point.x <= 20.0 + ahead + 1e-6, (speed, gap, run, ahead)
        checked += 1
    assert checked > 5000


@pytest.mark.parametrize("angle", [math.radians(d) for d in (0, 45, 90, 135, 180, 225, 270, 330)])
def test_the_nearest_point_holds_whatever_the_direction_of_the_pass(angle: float) -> None:
    """Même critère pour une passe vers l'autre but, vers l'aile ou en diagonale, le receveur d'un côté ou de l'autre de la
    trajectoire : le point visé est sur la trajectoire, entre le ballon et le passage au plus près."""
    axis, side = Vec2(math.cos(angle), math.sin(angle)), Vec2(-math.sin(angle), math.cos(angle))
    start, checked = Vec2(52.5, 34.0), 0
    for speed, gap, run, ahead in itertools.product(SPEEDS, (-0.99, -0.6, 0.0, 0.6, 0.99), RUNS,
                                                    [0.05 + 0.35 * i for i in range(40)]):
        if freinage.travel_time_s(ahead, speed) is None:
            continue
        place = start + axis * ahead + side * gap
        target = meeting_point(_receiver(place.x, place.y, axis * run.x + side * run.y), start, axis * speed) - start
        along, across = target.x * axis.x + target.y * axis.y, target.x * side.x + target.y * side.y
        assert abs(across) < 1e-6
        assert -1e-6 <= along <= ahead + 1e-6, (speed, gap, run, ahead)
        checked += 1
    assert checked > 5000


def test_the_nearest_pass_between_two_instants_of_the_grid_is_seen() -> None:
    """À 30 m/s, le ballon avance de 3 m par pas : à 0,9 m de sa ligne, aucun instant de la grille n'est à portée du
    receveur arrêté ; seul le passage au plus près le met à portée."""
    receiver, start, velocity = _receiver(21.5, 34.9), Vec2(20.0, 34.0), Vec2(30.0, 0.0)
    grid = [freinage.position_after(start, velocity, i * DT) for i in range(3)]
    assert all(receiver.position.distance_to(p) > portee.LEG_REACH_M for p in grid)
    assert meeting_point(receiver, start, velocity).distance_to(Vec2(21.5, 34.0)) < 1e-6


@pytest.mark.parametrize("speed, gap, run", list(itertools.product((8.0, 10.0, 15.0, 25.0), (0.0, 0.5, 0.9),
                                                                   (Vec2(0.0, 0.0), Vec2(-4.0, 0.0), Vec2(3.0, 0.0)))))
def test_the_target_never_jumps_ahead_while_the_pass_arrives(speed: float, gap: float, run: Vec2) -> None:
    """Scène M0 du `L54a` jouée pas à pas (le receveur court vraiment vers son point) : jusqu'au contact, le point visé ne
    passe jamais au-delà du passage au plus près, et le ballon arrive bien à sa portée. Avant : à 1,5 m de lui, le point
    sautait de 5,6 m."""
    ball, velocity = Vec2(50.0, 34.0), Vec2(speed, 0.0)
    receiver = _receiver(60.0, 34.0 + gap, run)
    for _ in range(60):
        if receiver.position.distance_to(ball) <= portee.LEG_REACH_M:
            return
        along = receiver.position.x - ball.x
        nearest = min(1.0, max(0.0, along / (speed * DT)))
        if Vec2(ball.x + nearest * velocity.x * DT, ball.y).distance_to(receiver.position) <= portee.LEG_REACH_M:
            return  # contact pendant le pas
        assert along > 0.0, "le ballon est passé hors de sa portée"
        target = meeting_point(receiver, ball, velocity)
        assert target.x <= receiver.position.x + 1e-6 or abs(receiver.position.y - ball.y) > portee.LEG_REACH_M
        receiver = step(receiver, DT, target, 0.0)
        ball, velocity = ball + velocity * DT, freinage.step_velocity(velocity, DT)
        speed = velocity.length()
    raise AssertionError("le ballon n'arrive jamais")


def test_out_of_reach_he_still_needs_his_real_arrival_time() -> None:
    """La portée n'est pas une avance gratuite : à 4 m de la ligne, il doit encore arriver, au temps d'arrivée commun
    (acquis du `L164b`), à 1 m du ballon au point visé."""
    receiver, start, velocity = _receiver(45.0, 38.0), Vec2(30.0, 34.0), Vec2(15.0, 0.0)
    point = meeting_point(receiver, start, velocity)
    gap = point - receiver.position
    contact = point - gap * (portee.LEG_REACH_M / gap.length())
    ball_s = freinage.travel_time_s(point.x - start.x, velocity.length())
    assert time_to_reach_s(receiver, contact) <= ball_s + 1e-6
    assert ball_s > DT and time_to_reach_s(receiver, contact) > ball_s - 2 * DT  # le premier instant possible, à la grille près


def test_a_ball_already_past_or_dying_before_him() -> None:
    """Ballon déjà passé : il court après, vers l'avant de la trajectoire. Ballon qui meurt avant lui, hors d'atteinte
    en route : le point visé ne dépasse pas l'arrêt. Ballon arrêté : sa position."""
    past = meeting_point(_receiver(18.0, 36.0), Vec2(20.0, 34.0), Vec2(15.0, 0.0))
    assert past.x > 20.0
    start, slow = Vec2(20.0, 34.0), Vec2(3.0, 0.0)
    stop = freinage.stop_position(start, slow)
    assert 20.0 < meeting_point(_receiver(60.0, 34.0), start, slow).x <= stop.x + 1e-9
    assert meeting_point(_receiver(60.0, 34.0), start, Vec2(0.0, 0.0)) == start


def test_the_goalkeeper_receives_with_the_same_reach() -> None:
    """Aucune règle de poste : passe en retrait au gardien, même point que pour un joueur de champ."""
    args = Vec2(20.0, 34.0), Vec2(-12.0, 0.0)
    assert meeting_point(_receiver(6.0, 34.8, poste="GK"), *args) == meeting_point(_receiver(6.0, 34.8), *args)
