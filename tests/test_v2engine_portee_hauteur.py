"""Lot `format-court/03j` : la chance de marquer baisse avec la distance, un ballon haut s'atteint moins loin, le gardien recule
pendant le vol d'une frappe qui le loberait (D-169, D-170)."""

from __future__ import annotations

import math
from types import SimpleNamespace

import pytest

from tests.scenes import fixed_shot_speed, player
from v2engine import cerveau, match, shooting
from v2engine.ball_state import BallState
from v2engine.decision import Action
from v2engine.gardien import placement
from v2engine.geometry import Vec2
from v2engine.match import _step_ball
from v2engine.movement import max_speed_mps, step
from v2engine.shooting import (HELD, KEEPER_DIVE_REACH_M, KEEPER_HANDS_M, PARRIED, TIPPED, base_chance, keeper_reach_m,
                               lateral_reach_m, physical_shot_chance, post_shot_xg)

GOAL = Vec2(105.0, 34.0)
SAVES = (HELD, PARRIED, TIPPED)


def _clean_chance(distance: float) -> tuple[float, float]:
    """(chance d'un tir propre dans l'axe, table réelle), gardien moyen à sa place habituelle pour ce ballon."""
    at = Vec2(105.0 - distance, 34.0)
    keeper = player("G", "away", 103.0, 34.0, "GK", Reflexes=75, Agility=65, One_on_Ones=75)
    keeper.position = placement(keeper, at, 40.0)
    shooter = player("A", "home", at.x, at.y, "BU", Finishing=60, Composure=60, Long_Shots=60)
    return physical_shot_chance(shooter, GOAL, keeper, [keeper]), base_chance(at, GOAL)


def test_a_clean_shot_is_worth_less_the_farther_it_is_struck() -> None:
    """Condition de l'expert (`format-court/03h`, B1) : avant, 2,6 % à 20 m et 5,7 % à 28 m."""
    chances = {d: _clean_chance(d) for d in (8.0, 11.0, 14.0, 17.0, 20.0, 23.0, 26.0, 29.0)}
    values = [c for c, _ in chances.values()]
    assert all(near > far for near, far in zip(values, values[1:])), values
    for distance, (chance, real) in chances.items():
        assert 0.7 <= chance / real <= 1.5, (distance, chance, real)


def test_a_high_ball_is_reached_less_far_than_one_at_the_hands() -> None:
    assert lateral_reach_m(2.0, 0.0) == lateral_reach_m(2.0, KEEPER_HANDS_M) == 2.0
    reaches = [lateral_reach_m(2.0, z) for z in (1.0, 1.5, 2.0, 2.5)]
    assert reaches == sorted(reaches, reverse=True) and reaches[2] == pytest.approx(3.0 ** 0.5)
    assert lateral_reach_m(0.5, 2.0) == 0.0  # trop peu de temps pour monter
    assert post_shot_xg(1.8, 0.6, 0.0, 2.2) > post_shot_xg(1.8, 0.6)


def _shot(monkeypatch, distance: float, lateral: float, height: float, keeper, speed: float = 25.0):
    shooter = player("Buteur", "home", 105.0 - distance, 34.0, "BU")
    monkeypatch.setattr(match, "choose_action", lambda *args: Action("shot", 1.0))
    monkeypatch.setattr(match, "draw_shot_error", lambda *args: (math.atan2(lateral, distance), 0.0))
    monkeypatch.setattr(match, "line_height_m", lambda *args: height)
    monkeypatch.setattr(match, "keeper_lean_odds", lambda *args: (0.0, 0.5))
    fixed_shot_speed(monkeypatch, speed)
    ball, shots, scored, places = BallState(position=shooter.position, velocity=Vec2(0.0, 0.0), holder="Buteur"), [], None, []
    for tick in range(40):
        scored = _step_ball(ball, 0.1, [shooter, keeper], tick * 0.1, shots=shots)
        if scored is not None or not ball.shot_in_flight:
            break
        aim = cerveau.think(keeper, ball, [shooter, keeper], tick * 0.1 / 60.0, {})
        moved = step(keeper, 0.1, aim.target, 1.0, aim.intensity)
        keeper.position, keeper.velocity = moved.position, moved.velocity
        places.append(keeper.position)
    return shots[0], scored, places


def test_the_top_corner_goes_in_where_the_same_shot_at_hand_height_is_saved(monkeypatch) -> None:
    def outcome(height: float):
        return _shot(monkeypatch, 17.0, 2.55, height, player("G", "away", 103.0, 34.0, "GK"))
    low, corner = outcome(0.8), outcome(2.2)
    assert low[0].outcome in SAVES and corner[1] == "home"
    assert corner[0].post_shot_xg > low[0].post_shot_xg + 0.1  # la trace compte aussi la hauteur


def test_the_keeper_runs_back_during_the_flight_at_his_own_speed(monkeypatch) -> None:
    keeper = player("G", "away", 101.5, 34.0, "GK", Pace=60, Acceleration=60)
    shot, scored, places = _shot(monkeypatch, 33.0, 0.3, 2.2, keeper, speed=23.0)
    assert scored is None and shot.outcome in SAVES
    assert places[1].x == pytest.approx(101.5)  # il réagit d'abord
    assert places[-1].x > 101.8  # puis on le voit reculer
    paces = [b.distance_to(a) for a, b in zip(places, places[1:])]
    assert max(paces) <= 0.1 * max_speed_mps(60.0)


def test_a_masked_keeper_starts_back_later(monkeypatch) -> None:
    """Il recule quand il a vu le ballon : le retard de l'écran compte aussi pour sa course."""
    def start_s(delay: float) -> float:
        monkeypatch.setattr(match, "screen_delay_s", lambda *args: delay)
        keeper = player("G", "away", 101.5, 34.0, "GK", Pace=60, Acceleration=60)
        places = _shot(monkeypatch, 33.0, 0.3, 2.2, keeper, speed=20.0)[2]
        return next(k * 0.1 for k, at in enumerate(places) if at.x > 101.5 + 1e-6)
    assert start_s(0.2) == pytest.approx(start_s(0.0) + 0.2, abs=0.11) and start_s(0.2) > start_s(0.0)


def test_he_runs_back_only_as_far_as_he_can_still_reach_the_ball_sideways(monkeypatch) -> None:
    keeper = player("G", "away", 101.5, 34.0, "GK", Pace=60, Acceleration=60)
    shot, scored, _ = _shot(monkeypatch, 32.0, 1.8, 1.8, keeper, speed=20.0)
    assert scored is None and shot.outcome in SAVES


def test_a_rolling_ball_or_a_dive_in_the_feet_gets_no_side_steps() -> None:
    """Ses pas, il les a faits lui-même : la portée y reste celle du plongeon."""
    assert keeper_reach_m(3.0) > KEEPER_DIVE_REACH_M
    keeper = player("G", "away", 101.0, 34.0 + KEEPER_DIVE_REACH_M + 0.3, "GK")
    ball = BallState(position=Vec2(101.2, 34.0), velocity=Vec2(9.0, 0.0), holder=None)
    ball.last_pass_team, ball.pass_from = "home", Vec2(60.0, 34.0)
    assert not match._stops_goal_bound(ball, Vec2(100.3, 34.0), None, 0.1, 0.0, 0.0, [keeper], 5.0)
    keeper.position = Vec2(101.0, 34.0 + KEEPER_DIVE_REACH_M - 0.3)
    assert match._stops_goal_bound(ball, Vec2(100.3, 34.0), None, 0.1, 0.0, 0.0, [keeper], 5.0)
    # dans les pieds du porteur, ballon immobile depuis 3 s
    holder = player("Porteur", "home", 90.0, 34.0, "BU")
    for gap, reached in ((KEEPER_DIVE_REACH_M + 0.3, False), (KEEPER_DIVE_REACH_M - 0.3, True)):
        held = BallState(position=Vec2(90.5, 34.0), velocity=Vec2(0.0, 0.0), holder=holder.name)
        held.touch = SimpleNamespace(carrier=holder.name, start_s=2.0)
        keeper = player("G", "away", 90.5 + gap, 34.0, "GK")
        assert (match._dive_contact(held, holder, keeper, held.position, 0.1, 5.0) is not None) == reached
