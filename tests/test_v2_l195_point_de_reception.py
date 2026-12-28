"""Point de réception stable jusqu'au contact (ticket v2-realisme/L195, DEC-254) : le point compte la portée de contact du
receveur et voit le passage du ballon au plus près de lui, entre deux instants de sa grille. Depuis le `L204` (DEC-326), ce
point est le premier contact réel (`anticipation.first_touch`) ; les scènes sont inchangées."""

from __future__ import annotations

import importlib
import itertools
import math
import sys
from pathlib import Path

import pytest

from v2engine import freinage, match, portee, shooting
from v2engine.anticipation import ball_track, receiving_point
from v2engine.ball_state import BallState
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState, can_be_at, step, time_to_reach_s
from tests.scenes import play_reception
from tests.scenes import reception_on_the_ground as meeting_point

sys.path.insert(0, str(Path(__file__).parents[1] / ".scratch/v2-realisme/mesures"))
sonde = importlib.import_module("l204_point")

DT = 0.1
SEARCH_M = 0.005  # précision de `movement.first_within_s` : 1e-4 s, soit 3 mm à 30 m/s
SPEEDS = (5.0, 8.0, 10.0, 15.0, 20.0, 25.0, 30.0)
GAPS = (0.0, 0.3, 0.6, 0.9, 0.99, 1.0)
RUNS = (Vec2(0.0, 0.0), Vec2(-5.0, 0.0), Vec2(5.0, 0.0), Vec2(0.0, 5.0), Vec2(0.0, -5.0))


def _receiver(x: float, y: float, velocity: Vec2 = Vec2(0.0, 0.0), poste: str = "MC") -> PlayerState:
    return PlayerState(name="R", team="home", poste=poste, position=Vec2(x, y), velocity=velocity, pace=60,
                       acceleration=60, stamina=60, home_target=Vec2(x, y))


def _beyond(receiver: PlayerState, start: Vec2, velocity: Vec2, target: Vec2) -> str:
    """Pourquoi le point `target` est au-delà du passage du ballon devant sa place actuelle (`L204`). `emporté` : son élan
    l'emmène ; joué pas à pas avec le point d'avant le `L204`, il ne touche pas le ballon plus tôt que là. `dernier pas` : lancé
    en travers, il touche le ballon dans le pas même (0,1 s) ; limite connue de `movement.first_within_s`, qui le croit hors
    d'atteinte tant qu'il freine. `frôlé` : arrêté, le ballon passe à moins d'un millimètre de la limite de sa jambe, dans le pas
    même ; le calcul ne voit pas ce frôlement, le jeu compte le contact dans ce pas. `faux` : le défaut d'avant le `L195`."""
    if receiver.velocity.length() == 0.0:
        axis, aside = velocity.normalized(), receiver.position - start
        gap = abs(aside.x * axis.y - aside.y * axis.x)
        ball = BallState(position=start, velocity=velocity, receiver="R")
        touched = play_reception(receiver, ball, receiving_point, DT)[0]
        return "frôlé" if gap > portee.LEG_REACH_M - 0.001 and touched is not None else "faux"
    until_s = (freinage.travel_time_s(target.distance_to(start), velocity.length()) or 7.0) + 2 * DT  # au-delà, il est « emporté »
    seconds, place, _ = play_reception(receiver, BallState(position=start, velocity=velocity, receiver="R"), sonde.FORMER, until_s)
    if place is None or place.distance_to(start) >= target.distance_to(start) - 0.01:
        return "emporté"
    return "dernier pas" if seconds <= DT else "faux"


def test_the_reach_is_the_existing_contact_reach_of_the_receiver() -> None:
    """Aucune portée nouvelle : la même source que le contre et que le contact du receveur et du lecteur."""
    assert portee.LEG_REACH_M == shooting.BLOCK_WIDTH_M == match.RECEIVER_REACH_M == match.READER_REACH_M == 1.0


def test_a_ball_about_to_pass_within_reach_is_never_met_beyond_its_nearest_point() -> None:
    """Ballon de 5 à 30 m/s, à toute distance devant le receveur (pas de la grille compris), écart de 0 à 1 m, receveur
    arrêté ou lancé dans les quatre sens : le point visé est sur la trajectoire, jamais au-delà du passage au plus près, sauf si
    son élan l'emmène vraiment plus loin (`_beyond`) ; arrêté, jamais, au frôlement près."""
    checked, last_step, grazed = 0, 0, 0
    for speed, gap, run, ahead in itertools.product(SPEEDS, GAPS, RUNS, [0.05 + 0.35 * i for i in range(40)]):
        if freinage.travel_time_s(ahead, speed) is None:
            continue  # il s'arrête avant de passer devant lui
        receiver, start, velocity = _receiver(20.0 + ahead, 34.0 + gap, run), Vec2(20.0, 34.0), Vec2(speed, 0.0)
        point = meeting_point(receiver, start, velocity)
        assert abs(point.y - 34.0) < 1e-9 and point.x >= 20.0 - 1e-9
        if point.x > 20.0 + ahead + SEARCH_M:
            why = _beyond(receiver, start, velocity, point)
            assert why != "faux", (speed, gap, run, ahead)
            last_step += why == "dernier pas"
            grazed += why == "frôlé"
        checked += 1
    assert checked > 6000 and last_step <= 28 and grazed <= 4  # états connus : ils ne doivent pas empirer


@pytest.mark.parametrize("angle", [math.radians(d) for d in (0, 45, 90, 135, 180, 225, 270, 330)])
def test_the_nearest_point_holds_whatever_the_direction_of_the_pass(angle: float) -> None:
    """Même critère pour une passe vers l'autre but, vers l'aile ou en diagonale, le receveur d'un côté ou de l'autre de la
    trajectoire : le point visé est sur la trajectoire, entre le ballon et le passage au plus près (ou son élan l'emmène)."""
    axis, side = Vec2(math.cos(angle), math.sin(angle)), Vec2(-math.sin(angle), math.cos(angle))
    start, checked = Vec2(52.5, 34.0), 0
    for speed, gap, run, ahead in itertools.product(SPEEDS, (-0.99, -0.6, 0.0, 0.6, 0.99), RUNS,
                                                    [0.05 + 0.35 * i for i in range(40)]):
        if freinage.travel_time_s(ahead, speed) is None:
            continue
        place = start + axis * ahead + side * gap
        receiver = _receiver(place.x, place.y, axis * run.x + side * run.y)
        target = meeting_point(receiver, start, axis * speed) - start
        along, across = target.x * axis.x + target.y * axis.y, target.x * side.x + target.y * side.y
        assert abs(across) < 1e-6
        assert along >= -1e-6
        assert along <= ahead + SEARCH_M or _beyond(receiver, start, axis * speed, start + target) != "faux", (speed, gap, run, ahead)
        checked += 1
    assert checked > 5000


def test_the_nearest_pass_between_two_instants_of_the_grid_is_seen() -> None:
    """À 30 m/s, le ballon avance de 3 m par pas : à 0,9 m de sa ligne, aucun instant de la grille n'est à portée du
    receveur arrêté ; seul le passage entre deux instants le met à portée, et il est vu dès l'entrée dans sa portée."""
    receiver, start, velocity = _receiver(21.5, 34.9), Vec2(20.0, 34.0), Vec2(30.0, 0.0)
    grid = [freinage.position_after(start, velocity, i * DT) for i in range(3)]
    assert all(receiver.position.distance_to(p) > portee.LEG_REACH_M for p in grid)
    point = meeting_point(receiver, start, velocity)
    assert 20.0 < point.x <= 21.5 + 1e-6 and point.distance_to(receiver.position) <= portee.LEG_REACH_M + 0.01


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
    """La portée n'est pas une avance gratuite : à 4 m de la ligne, il doit encore courir (acquis du `L164b`). Au point visé,
    il a le ballon à portée ; un dixième de seconde plus tôt, nulle part. Il ne s'y arrête pas : il est donc à l'heure un peu
    avant le temps d'arrivée commun, qui le veut sur un point précis (`L204`)."""
    receiver, start, velocity = _receiver(45.0, 38.0), Vec2(30.0, 34.0), Vec2(15.0, 0.0)
    point = meeting_point(receiver, start, velocity)
    gap = point - receiver.position
    contact = point - gap * (portee.LEG_REACH_M / gap.length())
    ball_s = freinage.travel_time_s(point.x - start.x, velocity.length())
    assert can_be_at(receiver, point, ball_s + 0.01, portee.LEG_REACH_M)
    for early in (0.1, 0.3, 0.6):
        before = freinage.position_after(start, velocity, ball_s - early)
        assert not can_be_at(receiver, before, ball_s - early, portee.LEG_REACH_M)
    assert ball_s > 0.6 and abs(time_to_reach_s(receiver, contact) - ball_s) < 2 * DT


def test_a_ball_already_past_or_dying_before_him() -> None:
    """Ballon déjà passé : il court après, vers l'avant de la trajectoire. Ballon qui meurt avant lui, hors d'atteinte
    en route : le point visé ne dépasse pas l'arrêt. Ballon arrêté : sa position."""
    past = meeting_point(_receiver(18.0, 36.0), Vec2(20.0, 34.0), Vec2(15.0, 0.0))
    assert past.x > 20.0
    start, slow = Vec2(20.0, 34.0), Vec2(3.0, 0.0)
    stop = ball_track(BallState(position=start, velocity=slow)).points[-1][1]  # arrêt du vol joué au pas du moteur
    assert stop.distance_to(freinage.stop_position(start, slow)) < 0.2
    assert 20.0 < meeting_point(_receiver(60.0, 34.0), start, slow).x <= stop.x + 1e-9
    assert meeting_point(_receiver(60.0, 34.0), start, Vec2(0.0, 0.0)) == start


def test_the_goalkeeper_receives_with_the_same_reach() -> None:
    """Aucune règle de poste : passe en retrait au gardien, même point que pour un joueur de champ."""
    args = Vec2(20.0, 34.0), Vec2(-12.0, 0.0)
    assert meeting_point(_receiver(6.0, 34.8, poste="GK"), *args) == meeting_point(_receiver(6.0, 34.8), *args)
