"""Ticket v2-realisme/L164c2 (dette D-54) : le temps d'arrivée commun compte le freinage de l'élan contraire et l'élan de
côté (`movement.time_to_reach_s`, `movement.first_pass_s`), sans coefficient."""

from __future__ import annotations

import math

import pytest

from v2engine import movement
from v2engine.anticipation import reading_point
from v2engine.ball_state import BallState
from v2engine.cerveau import designate_chasers
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState, first_pass_s, reaches_by, time_to_cover_s, time_to_reach_s

DT = 0.02


def _player(velocity=(0.0, 0.0), agility: int = 60, x: float = 50.0, y: float = 34.0, name: str = "A",
            team: str = "home") -> PlayerState:
    notes = {"Pace": 60, "Acceleration": 60, "Agility": agility, "Stamina": 60, "Anticipation": 60}
    return PlayerState(name=name, team=team, poste="MC", position=Vec2(x, y), velocity=Vec2(*velocity), pace=60,
                       acceleration=60, stamina=60, home_target=Vec2(x, y), attributes=notes)


def _fastest_real_run(player: PlayerState, point: Vec2) -> float:
    """Meilleur temps de passage au point parmi les courses à direction visée constante du vrai `step` (tous les 2
    degrés, à 0,15 m près) : contrôle indépendant de la formule."""
    best = math.inf
    for k in range(180):
        aim, state, t = Vec2(math.cos(math.pi * k / 90), math.sin(math.pi * k / 90)), player, 0.0
        while t < min(best, 6.0):
            state, t = movement.step(state, DT, state.position + aim * 25.0, 0.0), t + DT
            if state.position.distance_to(point) <= 0.15:
                best = t
    return best


@pytest.mark.parametrize("velocity", [(0.0, 0.0), (5.0, 0.0), (0.0, 5.0), (-5.0, 0.0), (-3.0, 3.0), (3.0, 3.0)])
def test_the_estimate_follows_the_real_run(velocity) -> None:
    """Joueur au milieu du terrain, point à 8 m : à 0,2 s près de la meilleure course du moteur, quel que soit son élan.
    Avant : 0,5 s ou plus d'optimisme à contresens."""
    player, point = _player(velocity), Vec2(58.0, 34.0)
    assert time_to_reach_s(player, point) == pytest.approx(_fastest_real_run(player, point), abs=0.2)


def test_standing_or_straight_runs_are_unchanged() -> None:
    for v0 in (0.0, 3.0, 7.0, 11.0):
        for distance in (0.5, 2.0, 10.0, 30.0):
            player = _player((v0, 0.0))
            straight = time_to_cover_s(v0, movement.reachable_speed_mps(player), movement.accel_tau_s(60), distance)
            assert time_to_reach_s(player, Vec2(50.0 + distance, 34.0)) == pytest.approx(straight, abs=1e-9)


def test_a_worse_momentum_never_arrives_sooner() -> None:
    """Plus l'élan tourne le dos au point, plus l'arrivée est tardive ; le côté (gauche ou droite) ne change rien."""
    point = Vec2(60.0, 34.0)
    times = [time_to_reach_s(_player((5.0 * math.cos(a), 5.0 * math.sin(a))), point)
             for a in (math.radians(d) for d in range(0, 181, 15))]
    assert times == sorted(times) and times[-1] - times[0] > 1.0
    left, right = (time_to_reach_s(_player((-2.0, vy)), point) for vy in (4.0, -4.0))
    assert left == pytest.approx(right, abs=1e-9)


def test_agility_shortens_the_run_of_a_player_going_the_wrong_way_only() -> None:
    point = Vec2(60.0, 34.0)
    slow, fast = (time_to_reach_s(_player((-6.0, 0.0), agility=a), point) for a in (11, 99))
    assert slow - fast > 0.3
    assert time_to_reach_s(_player((6.0, 0.0), agility=11), point) == time_to_reach_s(_player((6.0, 0.0), agility=99), point)


def test_the_first_pass_near_the_ball_is_not_skipped() -> None:
    """Réserve A1 du L164c1. Cas du match 29 (0,65 m, 5,3 m/s vers le ballon, 0,33 m/s de côté : 0,12 s, et non une
    seconde), puis une grille : jamais plus tard qu'un balayage fin, et le point est bien atteignable à l'instant rendu."""
    assert first_pass_s(5.3, 0.33, 0.65, 8.5, 1.2) == pytest.approx(0.122, abs=0.002)
    windows = 0
    for k in range(18):
        for along in (4.0, 6.0, 8.0):
            for side in (0.05, 0.2, 0.33, 0.5):
                length, vmax, tau = 0.3 + 0.1 * k, 8.0, 1.2

                def outside(t):
                    gain = tau * (1.0 - math.exp(-t / tau))
                    return math.hypot(length - along * gain, side * gain) - vmax * (t - gain)
                found, scanned = first_pass_s(along, side, length, vmax, tau), 0.0
                while outside(scanned) > 0.0:
                    scanned += 0.001
                assert found <= scanned + 1e-9 and outside(found) < 1e-9
                windows += outside(found + 0.3) > 0.0
    assert windows > 0  # la grille contient bien des fenêtres courtes


@pytest.mark.parametrize("distance", [0.5, 2.0, 8.0])
@pytest.mark.parametrize("along", [-6.0, -3.0, -1.0, 1.0, 4.0])
def test_braking_then_first_pass_against_a_scan_in_plain_coordinates(along: float, distance: float) -> None:
    """Contrôle qualité : la loi réécrite sans changement de repère. Le joueur freine son élan contraire (chemin perdu) et
    glisse de côté pendant ce temps ; puis on avance dans le temps, à pas fin, jusqu'à ce que le point soit atteignable."""
    for side in (0.5, 3.0, 6.0):
        player = _player((along, side))
        vmax, tau = movement.reachable_speed_mps(player), movement.accel_tau_s(60)
        brake_s = max(0.0, -along) / movement.decel_max_mps2(60)
        x, y, forward = distance - 0.5 * min(0.0, along) * brake_s, -side * brake_s, max(0.0, along)

        def outside(t):
            gain = tau * (1.0 - math.exp(-t / tau))
            return math.hypot(x - forward * gain, y - side * gain) - vmax * (t - gain)
        found, scanned = time_to_reach_s(player, Vec2(50.0 + distance, 34.0)) - brake_s, 0.0
        while outside(scanned) > 0.0:
            scanned += 0.001
        assert scanned - 0.001 - 1e-9 <= found <= scanned + 1e-9 and outside(found) < 1e-9


def test_a_delay_keeps_the_momentum_then_runs() -> None:
    player, point = _player((-4.0, 2.0)), Vec2(60.0, 34.0)
    moved = _player((-4.0, 2.0), x=50.0 - 4.0 * 0.5, y=34.0 + 2.0 * 0.5)
    assert time_to_reach_s(player, point, delay_s=0.5) == pytest.approx(0.5 + time_to_reach_s(moved, point), abs=1e-9)


def test_the_shortcut_stays_exact_with_any_momentum() -> None:
    for vx in (-8.0, -3.0, 0.0, 4.0, 11.0):
        for vy in (0.0, 0.3, 5.0):
            for distance in (0.0, 0.3, 1.0, 6.0, 20.0):
                player, point = _player((vx, vy)), Vec2(50.0 + distance, 34.0)
                exact = time_to_reach_s(player, point)
                for t in (0.0, 0.1, 0.5, exact, exact - 1e-6, exact + 1e-6, 2.0, 5.0):
                    assert reaches_by(player, point, t) == (exact <= t)


def test_the_better_oriented_partner_goes_for_the_loose_ball() -> None:
    """Scène : le ballon libre est à 5 m d'un joueur lancé à l'opposé et à 7 m d'un partenaire arrêté ; le partenaire
    y va. Avant, le premier, plus près, comptait son élan pour rien et y allait."""
    away, still = _player((-6.0, 0.0), name="opposé"), _player(x=62.0, name="arrêté")
    ball = BallState(position=Vec2(55.0, 34.0), velocity=Vec2(0.0, 0.0))
    assert designate_chasers(ball, [away, still])["home"] == "arrêté"
    assert designate_chasers(ball, [_player(name="opposé"), still])["home"] == "opposé"  # sans élan contraire : le plus près


def test_a_defender_running_away_does_not_read_a_pass_he_cannot_cut() -> None:
    start, aim, velocity = Vec2(40.0, 30.0), Vec2(60.0, 30.0), Vec2(16.0, 0.0)
    assert reading_point(start, velocity, aim, _player(x=52.0, y=31.0, team="away")) is not None
    assert reading_point(start, velocity, aim, _player((0.0, 5.0), x=52.0, y=31.0, team="away")) is None
