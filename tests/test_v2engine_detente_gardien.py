"""Détente du gardien (lot v2-attributs-restants/L37, ticket 03d) : Agility règle la vitesse de son plongeon. Un
gardien explosif atteint plus tôt un tir qui passe pendant son plongeon ; la portée maximale et la réaction (Reflexes)
ne changent pas. Même loi à l'évaluation (`_keeper_cover`, chance de but du tireur) et à la résolution
(`match._keeper_reaches`)."""

from __future__ import annotations

import math

import pytest

from tests.scenes import fixed_shot_speed, player
from v2engine import match
from v2engine.ball_state import BallState
from v2engine.decision import Action
from v2engine.geometry import PITCH_LENGTH_M, Vec2
from v2engine.match import GOAL_CENTER_Y, _step_ball
from v2engine.shooting import (HELD, KEEPER_DIVE_MPS, KEEPER_DIVE_REACH_M, PARRIED, TIPPED, keeper_profile,
                               keeper_reach_m, physical_shot_chance)

SAVES = (HELD, PARRIED, TIPPED)
GOAL = Vec2(PITCH_LENGTH_M, GOAL_CENTER_Y)
# tir de 16 m arrivant 2,45 m à côté : il passe à 2,3 m du gardien en plein plongeon (portée d'environ 2,3 m à Agility 85, 1,9 m
# à 25 ; réaction 0,30 s à Reflexes 75 ; `format-court/03j`)
DISTANCE_M, LATERAL_M = 16.0, 2.45


def _keeper(**notes):
    return player("Gardien", "away", PITCH_LENGTH_M - 1.0, GOAL_CENTER_Y, "GK", Reflexes=75, One_on_Ones=75, **notes)


def test_agility_sets_the_dive_speed_and_nothing_else() -> None:
    dive = {n: keeper_profile(_keeper(Agility=n), False)[2] for n in (1, 25, 65, 85, 99)}
    assert dive[65] == pytest.approx(KEEPER_DIVE_MPS) == 5.0
    assert dive[25] == pytest.approx(3.68) and dive[85] == pytest.approx(5.66)
    assert dive[1] == 3.3 and dive[99] == 5.8  # bornée
    assert keeper_profile(_keeper(), False)[2] == KEEPER_DIVE_MPS  # sans la note : le gardien moyen
    slow, quick = keeper_profile(_keeper(Agility=25), True), keeper_profile(_keeper(Agility=85), True)
    assert slow[:2] == quick[:2]  # réaction et portée debout : Reflexes et One on Ones seuls
    # pendant le plongeon il atteint plus loin ; au bout, la même portée maximale
    assert keeper_reach_m(0.5, 0.0, 0.3, 1.0, 6.8) > keeper_reach_m(0.5, 0.0, 0.3, 1.0, 4.4)
    assert keeper_reach_m(0.2, 0.0, 0.3, 1.0, 6.8) == keeper_reach_m(0.2, 0.0, 0.3, 1.0, 4.4)  # encore figé
    # plongeon fini pour les deux : il ne reste que les pas chassés gagnés avant (`format-court/03j`), moins de 25 cm
    late = keeper_reach_m(0.7, 0.0, 0.3, 1.0, 6.8), keeper_reach_m(0.7, 0.0, 0.3, 1.0, 4.4)
    assert KEEPER_DIVE_REACH_M <= late[1] <= late[0] < late[1] + 0.25


def _shoot(monkeypatch, keeper, distance_m: float, lateral_m: float):
    """Tir face au but depuis `distance_m`, arrivant sur la ligne à `lateral_m` du centre, sans contre ni écran."""
    shooter = player("Buteur", "home", PITCH_LENGTH_M - distance_m, GOAL_CENTER_Y, "BU")
    ball = BallState(position=shooter.position, velocity=Vec2(0.0, 0.0), holder="Buteur")
    monkeypatch.setattr(match, "should_attempt_tackle", lambda aggression, dt: False)
    monkeypatch.setattr(match, "choose_action", lambda *args: Action("shot", 1.0))
    fixed_shot_speed(monkeypatch, 25.0)
    monkeypatch.setattr(match, "BLOCK_CHANCE", 0.0)
    monkeypatch.setattr(match, "keeper_lean_odds", lambda *args: (0.0, 0.5))  # il attend le ballon (03l)
    monkeypatch.setattr(match, "draw_shot_error", lambda *args: (math.atan2(lateral_m, distance_m), 0.0))
    shots, scored = [], None
    for tick in range(40):
        scored = _step_ball(ball, 0.1, [shooter, keeper], tick * 0.1, shots=shots)
        if scored is not None or not ball.shot_in_flight:
            break
    return shots[0], scored


def test_an_explosive_keeper_saves_the_shot_a_slow_one_concedes(monkeypatch) -> None:
    shot, scored = _shoot(monkeypatch, _keeper(Agility=85), DISTANCE_M, LATERAL_M)
    assert shot.outcome in SAVES
    shot, scored = _shoot(monkeypatch, _keeper(Agility=25), DISTANCE_M, LATERAL_M)
    assert scored == "home"


def test_the_shooter_weighs_the_dive_speed_with_the_same_law() -> None:
    shooter = player("Buteur", "home", PITCH_LENGTH_M - 16.0, GOAL_CENTER_Y + 3.0, "BU")

    def chance(agility: int) -> float:
        keeper = _keeper(Agility=agility)
        return physical_shot_chance(shooter, GOAL, keeper, [keeper])

    assert chance(25) > chance(65) > chance(85)
