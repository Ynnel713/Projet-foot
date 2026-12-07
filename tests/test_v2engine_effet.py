"""Effet du ballon (lot v2-realisme/L29, tickets 14b et 14c) : enroulé en vol, rotation au rebond, durée de vie de
l'effet dans le moteur."""

from __future__ import annotations

import math

import pytest

from v2engine import effet, freinage
from v2engine.ball_state import BallState
from v2engine.geometry import Vec2
from v2engine.hauteur import GROUND_HORIZONTAL_KEEP, step_height
from v2engine.match import TICK_SECONDS, _launch_aerial, _step_ball

RPS = 2.0 * math.pi  # rad/s par tour par seconde


def _curled_flight(speed: float, side_spin: float, distance: float, dt: float = TICK_SECONDS) -> Vec2:
    """Point du ballon quand il a avancé de `distance` m dans l'axe x, frappé en l'air à `speed` vers +x (traînée en vol,
    enroulé, usure de la rotation), au pas du moteur."""
    position, velocity, spin = Vec2(0.0, 0.0), Vec2(speed, 0.0), side_spin
    while position.x < distance:
        position = position + velocity * dt
        velocity = freinage.step_velocity(velocity, dt, airborne=True)
        velocity = effet.curl_velocity(velocity, spin, dt)
        spin = effet.spin_after(spin, dt)
    return position


def test_coup_franc_enroule_ecart_sur_20_m() -> None:
    """Scène du 14b : 25 m/s et 9 tr/s, écart latéral sur 20 m dans la fourchette réelle des coups francs enroulés
    (2 à 4 m)."""
    end = _curled_flight(25.0, 9.0 * RPS, 20.0)
    assert 2.0 <= end.y <= 4.0


def test_sens_de_l_enroule_et_sans_effet() -> None:
    assert _curled_flight(25.0, 9.0 * RPS, 20.0).y > 0.0  # rotation positive : vers la gauche de sa course
    assert _curled_flight(25.0, -9.0 * RPS, 20.0).y < 0.0
    assert _curled_flight(25.0, 0.0, 20.0).y == 0.0


def test_l_enroule_ne_ralentit_pas_le_ballon() -> None:
    velocity = Vec2(20.0, 5.0)
    curled = effet.curl_velocity(velocity, 8.0 * RPS, TICK_SECONDS)
    assert curled.length() == pytest.approx(velocity.length(), rel=1e-12)
    assert curled != velocity


def test_plus_de_rotation_plus_d_ecart_jusqu_au_plafond() -> None:
    weak, strong = _curled_flight(25.0, 4.0 * RPS, 20.0).y, _curled_flight(25.0, 9.0 * RPS, 20.0).y
    assert 0.0 < weak < strong
    assert effet.lift_coefficient(1000.0, 10.0) == effet.MAGNUS_CL_MAX


def test_usure_de_la_rotation() -> None:
    assert effet.spin_after(50.0, 1.0) == pytest.approx(50.0 * math.exp(-1.0 / effet.SPIN_DECAY_S))
    assert 0.80 < effet.spin_after(1.0, 1.0) < 0.84  # environ −18 % sur 1 s


def test_rebond_selon_la_rotation() -> None:
    """Scène du 14c : même ballon, rétro et lift ; la vitesse gardée au rebond suit le sens attendu, bornée."""
    assert effet.bounce_keep(15.0, 0.0) == GROUND_HORIZONTAL_KEEP
    back, top = effet.bounce_keep(15.0, -8.0 * RPS), effet.bounce_keep(15.0, 8.0 * RPS)
    assert effet.BOUNCE_KEEP_MIN <= back < GROUND_HORIZONTAL_KEEP < top <= effet.BOUNCE_KEEP_MAX
    assert effet.bounce_keep(2.0, -50.0 * RPS) == effet.BOUNCE_KEEP_MIN
    assert effet.bounce_keep(2.0, 50.0 * RPS) == effet.BOUNCE_KEEP_MAX


def test_premier_rebond_seul_dans_le_pas() -> None:
    """`step_height` n'applique `first_keep` qu'au premier rebond du pas, les suivants à 0,85."""
    one = step_height(0.01, -6.0, 0.01, first_keep=0.75)
    assert one.bounces == 1 and one.horizontal_keep == pytest.approx(0.75)
    many = step_height(2.0, 0.0, 3.0, first_keep=0.75)
    assert many.bounces >= 2
    assert many.horizontal_keep == pytest.approx(0.75 * GROUND_HORIZONTAL_KEEP ** (many.bounces - 1))


def _launched(top_spin: float, side_spin: float = 0.0) -> BallState:
    ball = BallState(position=Vec2(10.0, 34.0), velocity=Vec2(20.0, 0.0), last_toucher="A")
    _launch_aerial(ball, 30.0)
    ball.top_spin, ball.side_spin, ball.spin_by = top_spin, side_spin, "A"
    return ball


def _roll_after_landing(ball: BallState) -> float:
    """Distance parcourue par le ballon après son premier contact au sol, jusqu'à l'arrêt (moteur, sans joueur)."""
    landed_at = None
    for i in range(600):
        _step_ball(ball, TICK_SECONDS, [], i * TICK_SECONDS)
        if ball.landed and landed_at is None:
            landed_at = ball.position
        if ball.velocity.length() == 0.0 and landed_at is not None:
            return ball.position.distance_to(landed_at)
    pytest.fail("le ballon ne s'est pas arrêté")


def test_retro_et_lift_dans_le_moteur() -> None:
    """Scène du 14c dans le moteur : même passe aérienne, la distance après le premier rebond est plus courte avec du
    rétro, plus longue avec du lift."""
    back = _roll_after_landing(_launched(-6.0 * RPS))
    flat = _roll_after_landing(_launched(0.0))
    top = _roll_after_landing(_launched(6.0 * RPS))
    assert back < flat < top


def test_effet_efface_au_premier_contact_au_sol() -> None:
    ball = _launched(-6.0 * RPS, 3.0 * RPS)
    for i in range(100):
        _step_ball(ball, TICK_SECONDS, [], i * TICK_SECONDS)
        if ball.landed:
            break
    assert ball.landed
    assert (ball.side_spin, ball.top_spin, ball.spin_by) == (0.0, 0.0, None)


def test_effet_efface_si_un_autre_joueur_touche() -> None:
    ball = _launched(-6.0 * RPS, 3.0 * RPS)
    ball.last_toucher = "B"  # déviation par un autre joueur
    heading = ball.velocity
    _step_ball(ball, TICK_SECONDS, [], 0.0)
    assert (ball.side_spin, ball.top_spin, ball.spin_by) == (0.0, 0.0, None)
    assert ball.velocity.normalized() == heading.normalized()  # pas d'enroulé


def test_enroule_dans_le_moteur() -> None:
    ball = _launched(0.0, 9.0 * RPS)
    _step_ball(ball, TICK_SECONDS, [], 0.0)
    _step_ball(ball, TICK_SECONDS, [], TICK_SECONDS)
    assert ball.velocity.y > 0.0 and ball.spin_by == "A"
