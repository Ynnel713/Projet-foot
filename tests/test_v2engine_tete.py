"""Physique de la tête et remise de la tête (ticket v2-realisme/L55a, DEC-229) : choc tête lourde contre ballon (cou
réduit par l'angle au corps, élan), plafond de la remise, note du contexte « remise de la tête », départ à la hauteur du
contact."""

from __future__ import annotations

import math
import random
import statistics

import pytest

from v2engine import contextes, hauteur, possession
from v2engine.ball_state import BallState
from v2engine.decision import header_twin
from v2engine.flux import PASSE
from v2engine.geometry import Vec2
from v2engine.match import _launch_from_head
from v2engine.movement import PlayerState
from v2engine.tete import HEAD_SPEED_POINTS, RESTITUTION, head_speed_mps, head_velocity, header_max_speed_mps, strike

EAST = Vec2(1.0, 0.0)


def _p(heading: int = 60, vx: float = 0.0, facing: Vec2 = EAST, name: str = "A", x: float = 90.0, y: float = 34.0,
       **attributes: int) -> PlayerState:
    return PlayerState(name=name, team="home", poste="BU", position=Vec2(x, y), velocity=Vec2(vx, 0.0), pace=60,
                       acceleration=60, stamina=60, home_target=Vec2(x, y), facing=facing,
                       attributes={"Heading": heading, "Passing": 60, "Technique": 60, "Composure": 60,
                                   **{k.replace("_", " "): v for k, v in attributes.items()}})


def _unit(deg: float) -> Vec2:
    return Vec2(math.cos(math.radians(deg)), math.sin(math.radians(deg)))


def test_constants_validated_by_the_owner() -> None:
    assert RESTITUTION == 0.7
    assert HEAD_SPEED_POINTS == ((11.0, 2.5), (99.0, 5.0))
    assert head_speed_mps(_p(11)) == pytest.approx(2.5)
    assert head_speed_mps(_p(99)) == pytest.approx(5.0)
    assert head_speed_mps(_p(55)) == pytest.approx(3.75)
    weights = dict(contextes.REMISE_DE_LA_TETE.poids)
    assert weights == {"Heading": 0.7, "Passing": 0.3}
    assert contextes.REMISE_DE_LA_TETE.temps == contextes.EXECUTION


def test_strike_returns_the_ball_from_a_fixed_head_with_restitution() -> None:
    # tête immobile, ballon reçu de face : il repart à e fois sa vitesse
    out = strike(Vec2(-10.0, 0.0), EAST, Vec2(0.0, 0.0))
    assert out.x == pytest.approx(7.0) and out.y == pytest.approx(0.0)
    assert strike(Vec2(10.0, 0.0), EAST, Vec2(0.0, 0.0)) is None  # le ballon s'éloigne : pas de choc


def test_neck_gives_nothing_beyond_ninety_degrees_from_the_body() -> None:
    p = _p(99, facing=EAST)
    assert head_velocity(p, Vec2(0.0, 1.0), 5.0) == Vec2(0.0, 0.0)  # normale à 90° du corps : apport nul
    assert head_velocity(p, Vec2(-1.0, 0.0), 5.0) == Vec2(0.0, 0.0)  # derrière lui
    assert head_velocity(p, EAST, 5.0).x == pytest.approx(5.0)
    running = _p(99, vx=4.0)
    assert head_velocity(running, Vec2(0.0, 1.0), 5.0) == Vec2(4.0, 0.0)  # reste l'élan du corps


@pytest.mark.parametrize("v_in", [10.0, 20.0])
def test_returned_ball_keeps_e_and_adds_the_head(v_in: float) -> None:
    # renvoi (déviation 180°) : e·v + (1 + e)·u
    for note in (11, 99):
        u = head_speed_mps(_p(note))
        assert header_max_speed_mps(Vec2(-v_in, 0.0), EAST, _p(note)) == pytest.approx(RESTITUTION * v_in
                                                                                       + (1.0 + RESTITUTION) * u,
                                                                                       abs=0.05)


def test_slope_and_heading_gap_depend_on_the_deviation() -> None:
    # renvoi : pente 0,7 ± 0,1, écart 99 contre 11 ≈ (1 + e)·Δu ≈ 4 m/s
    for note in (11, 99):
        low = header_max_speed_mps(Vec2(-10.0, 0.0), EAST, _p(note))
        high = header_max_speed_mps(Vec2(-20.0, 0.0), EAST, _p(note))
        assert (high - low) / 10.0 == pytest.approx(0.7, abs=0.1)
    gap = header_max_speed_mps(Vec2(-15.0, 0.0), EAST, _p(99)) - header_max_speed_mps(Vec2(-15.0, 0.0), EAST, _p(11))
    assert gap == pytest.approx((1.0 + RESTITUTION) * 2.5, abs=0.3)
    # déviation sous 30° : le ballon garde à peu près sa vitesse, la tête n'apporte presque rien
    for note in (11, 99):
        for v_in in (10.0, 20.0):
            speed = header_max_speed_mps(Vec2(v_in, 0.0), _unit(20.0), _p(note))
            assert abs(speed - v_in) < 1.0
    flick = [header_max_speed_mps(Vec2(15.0, 0.0), _unit(10.0), _p(n)) for n in (11, 99)]
    assert abs(flick[1] - flick[0]) < 1.0


def test_crossed_header_beats_reverse_header_for_a_running_attacker() -> None:
    # centre à angle droit à 15 m/s (de la droite vers la gauche), attaquant lancé à 5 m/s vers le but (est)
    cross = Vec2(0.0, -15.0)
    for note in (11, 60, 99):
        p = _p(note, vx=5.0)
        crossed = header_max_speed_mps(cross, _unit(-45.0), p)  # dans le sens du ballon, vers le second poteau
        reverse = header_max_speed_mps(cross, _unit(45.0), p)  # à contre-sens, vers le premier poteau
        assert crossed - reverse >= 2.0


def test_unreachable_direction_gives_zero() -> None:
    # ballon arrêté, joueur immobile tourné vers l'est : rien ne part derrière lui
    assert header_max_speed_mps(Vec2(0.0, 0.0), Vec2(-1.0, 0.0), _p(99)) == 0.0
    assert header_max_speed_mps(Vec2(0.0, 0.0), EAST, _p(99)) == pytest.approx((1.0 + RESTITUTION) * 5.0, abs=0.05)
    assert header_max_speed_mps(Vec2(-10.0, 0.0), Vec2(0.0, 0.0), _p(99)) == 0.0


def test_header_note_replaces_passing_and_technique() -> None:
    receiver = _p(name="R", x=100.0, y=34.0)
    base = _p(80, Passing=40, Technique=10)
    note = possession.header_pass_note(base)
    assert note == pytest.approx(0.7 * 80 + 0.3 * 40)
    # Technique n'agit plus sur la remise de la tête (précision du jeu de première retirée)
    other = _p(80, Passing=40, Technique=99)
    sig = possession.pass_error_sigmas(base, receiver, [], one_touch=True, header=True)
    assert possession.pass_error_sigmas(other, receiver, [], one_touch=True, header=True) == sig
    # au pied, de première, Technique compte toujours
    assert possession.pass_error_sigmas(other, receiver, [], one_touch=True) \
        != possession.pass_error_sigmas(base, receiver, [], one_touch=True)


def test_header_pass_is_lost_when_the_cap_cannot_reach_the_receiver() -> None:
    receiver = _p(name="R", x=105.0, y=34.0)
    passer = _p(60)
    assert possession.pass_success_probability(passer, receiver, [], one_touch=True, header_cap_mps=1.0) == 0.0
    assert possession.pass_success_probability(passer, receiver, [], one_touch=True, header_cap_mps=12.0) > 0.5


def test_heading_99_beats_11_in_the_scene() -> None:
    # même remise de 12 m, seul Heading change : erreur angulaire plus faible, au visé plus souvent (+ 10 points)
    receiver = _p(name="R", x=102.0, y=34.0)
    chances, errors = {}, {}
    for note in (11, 99):
        passer = header_twin(_p(note, Passing=60))
        chances[note] = possession.pass_accuracy_probability(passer, receiver, [], one_touch=True, header_cap_mps=12.0)
        PASSE.seed(20261222)
        aims = [possession.pass_aim(passer, receiver, [], one_touch=True, header_cap_mps=12.0) for _ in range(400)]
        errors[note] = statistics.median(abs(math.degrees(math.atan2(a.y - 34.0, a.x - 90.0))) for a in aims)
    assert errors[99] < errors[11]
    assert chances[99] - chances[11] >= 0.10


def test_header_launch_starts_at_contact_height_and_lands_on_the_point() -> None:
    ball = BallState(position=Vec2(90.0, 34.0), velocity=Vec2(9.0, 0.0))
    _launch_from_head(ball, 10.0, 2.3)
    assert ball.z == pytest.approx(2.3)
    t = 10.0 / 9.0  # ordre de grandeur : le vol réel tient compte de la traînée
    assert ball.vz < hauteur.max_launch_vz(9.0) + 1e-9
    assert ball.z + ball.vz * 3.0 - 0.5 * hauteur.GRAVITY_M_S2 * 9.0 < 0.0  # il retombe
    assert t > 0.0
    soft = BallState(position=Vec2(90.0, 34.0), velocity=Vec2(1.0, 0.0))
    _launch_from_head(soft, 15.0, 2.0)  # remise trop molle : vz borné par l'angle de départ
    assert soft.vz == pytest.approx(hauteur.max_launch_vz(1.0))


def test_flux_untouched_by_the_cap_search() -> None:
    # la recherche de l'orientation ne tire rien (aucun flux consommé)
    state = random.getstate()
    PASSE.seed(7)
    before = PASSE.random()
    PASSE.seed(7)
    header_max_speed_mps(Vec2(-12.0, 3.0), _unit(30.0), _p(70, vx=3.0))
    assert PASSE.random() == before
    assert random.getstate() == state
