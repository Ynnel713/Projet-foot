"""Poteaux et barre (lot v2-collectif/L33, ticket 35c) : un tir en vol dont le centre passe à rayon du ballon + rayon du
montant d'un poteau ou de la barre le heurte et rebondit ; selon l'angle, il rentre, sort ou revient en jeu."""

from __future__ import annotations

import math

import pytest

from ligue1sim.pitch_geometry import GOAL_HEIGHT_M, GOAL_WIDTH_M

from tests.scenes import fixed_shot_speed
from v2engine import match
from v2engine.ball_state import BallState
from v2engine.decision import Action
from v2engine.geometry import PITCH_LENGTH_M, Vec2
from v2engine.match import (BALL_RADIUS_M, BARRE, EN_JEU_AIR, EN_JEU_SOL, GOAL_CENTER_Y, POST_RADIUS_M, POTEAU, RENTRE,
                            SORTIE_DE_BUT, TICK_SECONDS, _step_ball, _woodwork_gap)
from v2engine.movement import PlayerState
from v2engine.shooting import OVER, SHOT_AIM_HEIGHT_M, WIDE

POST_AXIS_Y = GOAL_WIDTH_M / 2.0 + POST_RADIUS_M  # axe du poteau, depuis le centre du but
REACH_M = BALL_RADIUS_M + POST_RADIUS_M


def _player(name: str, team: str, poste: str, position: Vec2) -> PlayerState:
    return PlayerState(name=name, team=team, poste=poste, position=position, velocity=Vec2(0.0, 0.0), pace=60,
                       acceleration=60, stamina=60, home_target=position, attributes=None)


def _shoot(monkeypatch, at: Vec2, target_y: float, height_m: float = SHOT_AIM_HEIGHT_M, line_z: float | None = None):
    """Tir de `at` vers le point de la ligne de but à `target_y` (écart du centre du but), réglé pour y arriver à
    `height_m` selon la loi du 35b (avant transport) ; gardien loin, du côté opposé ; aucun contre. Rend (tirs, ballon,
    équipe qui marque). `line_z` : hauteur du bas du ballon à la ligne imposée (sinon celle de la loi)."""
    shooter = _player("Buteur", "home", "BU", at)
    keeper = _player("Gardien", "away", "GK", Vec2(PITCH_LENGTH_M - 1.0, GOAL_CENTER_Y - math.copysign(12.0, target_y)))
    monkeypatch.setattr(match, "should_attempt_tackle", lambda aggression, dt: False)
    monkeypatch.setattr(match, "choose_action", lambda *args: Action("shot", 1.0))
    fixed_shot_speed(monkeypatch)
    monkeypatch.setattr(match, "BLOCK_CHANCE", 0.0)
    target = Vec2(PITCH_LENGTH_M, GOAL_CENTER_Y + target_y)
    axis = Vec2(PITCH_LENGTH_M, GOAL_CENTER_Y) - at
    aim = target - at
    wide = math.atan2(axis.x * aim.y - axis.y * aim.x, axis.x * aim.x + axis.y * aim.y)
    distance = aim.length()
    error = (wide, math.atan2(height_m - SHOT_AIM_HEIGHT_M, distance))
    monkeypatch.setattr(match, "draw_shot_error", lambda *args: error)
    if line_z is not None:
        monkeypatch.setattr(match, "line_height_m", lambda *args: line_z)
    ball = BallState(position=at, velocity=Vec2(0.0, 0.0), holder="Buteur")
    shots, scored = [], None
    for tick in range(60):
        scored = _step_ball(ball, TICK_SECONDS, [shooter, keeper], tick * TICK_SECONDS, shots=shots)
        if scored is not None or ball.restart is not None or (tick > 0 and ball.shot_flight is None):
            break
    return shots, ball, scored


# --- géométrie (`match._woodwork_gap`) ---

def test_the_gap_is_measured_to_the_post_axis_and_to_the_bar_axis() -> None:
    goal = Vec2(PITCH_LENGTH_M, GOAL_CENTER_Y)
    gap, kind, normal = _woodwork_gap(goal, Vec2(PITCH_LENGTH_M - 0.3, GOAL_CENTER_Y + POST_AXIS_Y), 1.0)
    assert kind == POTEAU and gap == pytest.approx(0.3) and normal == pytest.approx((-1.0, 0.0, 0.0))
    gap, kind, normal = _woodwork_gap(goal, Vec2(PITCH_LENGTH_M, GOAL_CENTER_Y + 1.0), GOAL_HEIGHT_M + 0.3)
    assert kind == BARRE and gap == pytest.approx(0.3 - POST_RADIUS_M) and normal == pytest.approx((0.0, 0.0, 1.0))
    # au-dessus du poteau, au coin : distance au bout de l'axe
    gap, kind, _ = _woodwork_gap(goal, Vec2(PITCH_LENGTH_M, GOAL_CENTER_Y - POST_AXIS_Y - 0.1),
                                 GOAL_HEIGHT_M + POST_RADIUS_M + 0.1)
    assert gap == pytest.approx(math.hypot(0.1, 0.1))


# --- en match (`match._woodwork`) ---

def test_a_shot_well_inside_the_frame_touches_nothing(monkeypatch) -> None:
    shots, _, scored = _shoot(monkeypatch, Vec2(PITCH_LENGTH_M - 18.0, GOAL_CENTER_Y), 1.5)
    assert scored == "home" and shots[0].outcome == "but" and shots[0].woodwork is None


def test_a_shot_clearly_wide_touches_nothing(monkeypatch) -> None:
    shots, ball, _ = _shoot(monkeypatch, Vec2(PITCH_LENGTH_M - 18.0, GOAL_CENTER_Y), POST_AXIS_Y + REACH_M + 0.3)
    assert shots[0].outcome == WIDE and shots[0].woodwork is None and ball.restart is not None


def test_a_shot_grazing_the_outside_of_the_post_hits_it_and_goes_out(monkeypatch) -> None:
    shots, ball, scored = _shoot(monkeypatch, Vec2(PITCH_LENGTH_M - 18.0, GOAL_CENTER_Y),
                                 POST_AXIS_Y + REACH_M - 0.02)  # contact rasant, normale à environ 60° de l'axe
    assert scored is None and shots[0].woodwork == POTEAU and shots[0].outcome == WIDE
    assert ball.restart is not None and shots[0].woodwork_exit == SORTIE_DE_BUT


def test_a_shot_on_the_middle_of_the_post_comes_back_into_play(monkeypatch) -> None:
    shots, ball, scored = _shoot(monkeypatch, Vec2(PITCH_LENGTH_M - 18.0, GOAL_CENTER_Y), POST_AXIS_Y)
    assert scored is None and shots[0].woodwork == POTEAU and shots[0].outcome == WIDE
    assert ball.restart is None and ball.rebound and ball.shot_flight is None
    assert ball.velocity.x < 0.0  # renvoyé vers le terrain
    assert ball.velocity.length() < 30.0
    assert shots[0].woodwork_exit in (EN_JEU_SOL, EN_JEU_AIR)


def test_an_angled_shot_on_the_inside_of_the_far_post_goes_in(monkeypatch) -> None:
    # tir de biais (côté gauche) sur l'intérieur du poteau opposé : renvoyé vers le centre du but, il rentre
    shots, _, scored = _shoot(monkeypatch, Vec2(PITCH_LENGTH_M - 10.0, GOAL_CENTER_Y - 10.0),
                              POST_AXIS_Y - REACH_M + 0.05)
    assert scored == "home" and shots[0].outcome == "but" and shots[0].woodwork == POTEAU
    assert shots[0].woodwork_exit == RENTRE


def test_a_shot_grazing_the_top_of_the_bar_hits_it_and_goes_over(monkeypatch) -> None:
    shots, ball, scored = _shoot(monkeypatch, Vec2(PITCH_LENGTH_M - 20.0, GOAL_CENTER_Y), 0.5,
                                 height_m=GOAL_HEIGHT_M + 2.0 * POST_RADIUS_M - 0.02)  # rasant
    assert scored is None and shots[0].woodwork == BARRE and shots[0].outcome == OVER
    assert ball.restart is not None and shots[0].woodwork_exit == SORTIE_DE_BUT


def test_a_shot_well_over_the_bar_touches_nothing(monkeypatch) -> None:
    shots, _, _ = _shoot(monkeypatch, Vec2(PITCH_LENGTH_M - 20.0, GOAL_CENTER_Y), 0.5, height_m=GOAL_HEIGHT_M + 0.6)
    assert shots[0].outcome == OVER and shots[0].woodwork is None


def test_a_shot_grazing_the_underside_of_the_bar_goes_in(monkeypatch) -> None:
    # barre rentrante : le ballon effleure le dessous de la barre (centre 5 cm sous son bord bas) et rentre
    shots, _, scored = _shoot(monkeypatch, Vec2(PITCH_LENGTH_M - 20.0, GOAL_CENTER_Y), 0.5, height_m=2.0,
                              line_z=GOAL_HEIGHT_M - BALL_RADIUS_M - 0.05)
    assert scored == "home" and shots[0].outcome == "but"
    assert shots[0].woodwork == BARRE and shots[0].woodwork_exit == RENTRE


def test_a_shot_full_on_the_underside_of_the_bar_comes_down_in_front_of_the_line(monkeypatch) -> None:
    # le ballon touche franchement le dessous de la barre (centre 1 cm sous son bord bas) : renvoyé vers le bas et vers le
    # terrain, il reste en jeu (barre, sol, dehors)
    shots, ball, scored = _shoot(monkeypatch, Vec2(PITCH_LENGTH_M - 20.0, GOAL_CENTER_Y), 0.5, height_m=2.0,
                                 line_z=GOAL_HEIGHT_M - BALL_RADIUS_M - 0.01)
    assert scored is None and ball.restart is None and ball.rebound
    assert shots[0].woodwork == BARRE and shots[0].outcome == OVER and shots[0].woodwork_exit == EN_JEU_AIR
    assert ball.velocity.x < 0.0 and ball.vz < 0.0
