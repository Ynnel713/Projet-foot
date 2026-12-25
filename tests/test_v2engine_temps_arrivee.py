"""Ticket v2-realisme/L163 (DEC-076) : un seul calcul public du temps d'arrivée (`movement.time_to_reach_s`) : élan
vers le point, montée en vitesse exacte de `step`, vitesse atteignable du L08a ; la défense et le gardien le lisent
par `defense.arrival_time_s`."""

from __future__ import annotations

import dataclasses
import math

import pytest

from v2engine import decision
from v2engine.condition import PlayerCondition, effective_rating
from v2engine.defense import arrival_time_s
from v2engine.geometry import Vec2
from v2engine.movement import (PlayerState, accel_tau_s, decel_max_mps2, distance_covered_m, max_speed_mps,
                               reachable_speed_mps, time_to_cover_s, time_to_reach_s)


def _p(x: float = 50.0, y: float = 34.0, vx: float = 0.0, vy: float = 0.0, pace: int = 60, acceleration: int = 60,
       energy: float = 1.0) -> PlayerState:
    return PlayerState(name="A", team="home", poste="MC", position=Vec2(x, y), velocity=Vec2(vx, vy), pace=pace,
                       acceleration=acceleration, stamina=60, home_target=Vec2(x, y),
                       condition=PlayerCondition(energy=energy))


def test_zero_distance_costs_nothing_but_the_delay() -> None:
    player = _p()
    assert time_to_reach_s(player, Vec2(50.0, 34.0)) == 0.0
    assert time_to_reach_s(player, Vec2(50.0, 34.0), delay_s=0.4) == 0.4


@pytest.mark.parametrize("v0", [0.0, 5.0])
def test_it_inverts_the_distance_covered_by_the_movement_model(v0: float) -> None:
    """À 1 ms près, de 0,5 à 40 m, à l'arrêt et lancé vers le point : la distance que couvre `step` pendant ce temps."""
    for distance in (0.5, 1.0, 2.0, 3.0, 5.0, 8.0, 10.0, 15.0, 20.0, 30.0, 40.0):
        player = _p(vx=v0)
        t = time_to_reach_s(player, Vec2(50.0 + distance, 34.0))
        vmax, tau = reachable_speed_mps(player), accel_tau_s(60)
        assert distance_covered_m(v0, vmax, tau, t - 1e-3) < distance <= distance_covered_m(v0, vmax, tau, t + 1e-3)


def test_longer_runs_take_longer() -> None:
    player = _p()
    times = [time_to_reach_s(player, Vec2(50.0 + d, 34.0)) for d in (1.0, 2.0, 5.0, 10.0, 20.0, 40.0)]
    assert times == sorted(times) and len(set(times)) == len(times)


def test_momentum_toward_the_point_helps_and_running_away_costs_the_braking() -> None:
    point = Vec2(60.0, 34.0)
    standing = time_to_reach_s(_p(), point)
    assert time_to_reach_s(_p(vx=5.0), point) < standing
    # élan opposé (L164c2) : le freinage, puis la distance perdue pendant ce temps ; avant, compté nul
    brake_s = 5.0 / decel_max_mps2(effective_rating(_p(), "Agility"))
    back = time_to_reach_s(_p(), Vec2(60.0 + 0.5 * 5.0 * brake_s, 34.0))
    assert time_to_reach_s(_p(vx=-5.0), point) == pytest.approx(brake_s + back, abs=1e-9)


def test_energy_and_acceleration_shorten_the_run() -> None:
    point = Vec2(70.0, 34.0)
    assert time_to_reach_s(_p(energy=0.2), point) > time_to_reach_s(_p(), point)
    assert time_to_reach_s(_p(acceleration=90), point) < time_to_reach_s(_p(acceleration=20), point)


def test_a_long_run_from_rest_matches_the_former_estimate() -> None:
    """À 40 m arrêté, le départ arrêté exact rejoint l'ancien calcul (distance / vitesse atteignable + τ entier) à moins
    de 0,05 s : la correction ne touche que les courtes distances et l'élan."""
    player = _p(pace=80)
    former = 40.0 / reachable_speed_mps(player) + accel_tau_s(60)
    assert abs(time_to_reach_s(player, Vec2(90.0, 34.0)) - former) < 0.05


def test_a_player_already_on_the_spot_beats_a_short_pass() -> None:
    """Le défaut d'origine (sonde d'entrée du L08c) : posé à 0,5 m de son point, il y était compté 1,2 s ou plus ; il
    arrive désormais bien avant une passe de 1,47 s (vol médian mesuré)."""
    assert time_to_reach_s(_p(), Vec2(50.5, 34.0)) < 0.5


def test_the_defensive_arrival_time_is_the_common_one() -> None:
    for player, point in ((_p(), Vec2(60.0, 40.0)), (_p(vx=3.0, vy=-1.0, energy=0.4), Vec2(52.0, 30.0))):
        assert arrival_time_s(player, point) == time_to_reach_s(player, point)


def test_the_through_ball_race_keeps_its_former_inversion() -> None:
    """Passe en profondeur (`decision.race_arrival_s`) : l'inversion commune (Newton) rend le résultat de l'ancienne
    bissection de `decision` à moins d'une microseconde ; elle garde la vitesse de pointe de Pace (énergie au L165)."""
    def former(v0: float, vmax: float, tau: float, distance: float) -> float:
        low, high = 0.0, 1.0
        while distance_covered_m(v0, vmax, tau, high) < distance:
            high *= 2.0
        for _ in range(30):
            middle = (low + high) / 2.0
            if distance_covered_m(v0, vmax, tau, middle) < distance:
                low = middle
            else:
                high = middle
        return high
    for args in ((0.0, 8.0, 1.2, 7.0), (4.0, 9.5, 1.0, 23.0), (2.5, 7.1, 1.5, 0.3)):
        assert abs(time_to_cover_s(*args) - former(*args)) < 1e-6
    opponent = dataclasses.replace(_p(vx=2.0), attributes={"Pace": 70, "Acceleration": 50})
    point = Vec2(65.0, 30.0)
    start = opponent.position + opponent.velocity * decision.REACTION_S
    to_point = point - start
    v0 = max(0.0, (opponent.velocity.x * to_point.x + opponent.velocity.y * to_point.y) / to_point.length())
    expected = decision.REACTION_S + former(v0, max_speed_mps(opponent.pace), accel_tau_s(opponent.acceleration),
                                            to_point.length())
    assert math.isclose(decision.race_arrival_s(opponent, point), expected, rel_tol=0.0, abs_tol=1e-6)


def test_the_inversion_is_exact_for_every_start_speed() -> None:
    """Newton, départ au-dessus et au-dessous de la vitesse plafond (joueur plus rapide que ce qu'il peut tenir) :
    la distance couverte au temps rendu est la distance demandée à moins d'un micromètre."""
    for v0 in (0.0, 2.0, 7.9, 8.0, 9.5, 12.0):
        for distance in (0.01, 0.5, 3.0, 12.0, 60.0):
            t = time_to_cover_s(v0, 8.0, 1.2, distance)
            assert t > 0.0 and abs(distance_covered_m(v0, 8.0, 1.2, t) - distance) < 1e-6
