"""Lot v2-realisme/L36 : tir masqué (05k) et lecture du tireur par le gardien (03l).

05k : un joueur sur la ligne ballon-gardien à la frappe lui cache le ballon ; il le voit à sa sortie du masque, sa
réaction part de là. Même loi à l'évaluation (`_keeper_cover`, chance de but) et à la résolution (`_keeper_reaches`)."""

from __future__ import annotations

import math

import pytest

from tests.scenes import fixed_shot_speed
from v2engine import match, shooting
from v2engine.ball_state import BallState
from v2engine.decision import Action
from v2engine.geometry import PITCH_LENGTH_M, Vec2
from v2engine.match import GOAL_CENTER_Y, _step_ball
from v2engine.movement import PlayerState
from v2engine.shooting import (HELD, KEEPER_DIVE, KEEPER_FROZEN, KEEPER_STEP, PARRIED, SCREEN_MAX_DELAY_S, TIPPED,
                               physical_shot_chance, screen_delay_s, screens_between)

SAVES = (HELD, PARRIED, TIPPED)
GOAL = Vec2(PITCH_LENGTH_M, GOAL_CENTER_Y)
KEEPER_AT = Vec2(PITCH_LENGTH_M - 1.0, GOAL_CENTER_Y)


def _player(name: str, team: str, poste: str, position: Vec2) -> PlayerState:
    return PlayerState(name=name, team=team, poste=poste, position=position, velocity=Vec2(0.0, 0.0), pace=60,
                       acceleration=60, stamina=60, home_target=position, attributes=None)


def _shoot(monkeypatch, distance_m: float, lateral_m: float, others: list[PlayerState]):
    """Tir face au but depuis `distance_m`, arrivant sur la ligne à `lateral_m` du centre ; gardien centré à 1 m de sa
    ligne ; `others` : joueurs présents (écrans), jamais contreurs. Retourne (tir, marqueur)."""
    shooter = _player("Buteur", "home", "BU", Vec2(PITCH_LENGTH_M - distance_m, GOAL_CENTER_Y))
    keeper = _player("Gardien", "away", "GK", KEEPER_AT)
    ball = BallState(position=shooter.position, velocity=Vec2(0.0, 0.0), holder="Buteur")
    monkeypatch.setattr(match, "should_attempt_tackle", lambda aggression, dt: False)
    monkeypatch.setattr(match, "choose_action", lambda *args: Action("shot", 1.0))
    fixed_shot_speed(monkeypatch)
    monkeypatch.setattr(match, "BLOCK_CHANCE", 0.0)
    monkeypatch.setattr(match, "draw_shot_error", lambda *args: (math.atan2(lateral_m, distance_m), 0.0))
    shots, scored = [], None
    for tick in range(40):
        scored = _step_ball(ball, 0.1, [shooter, keeper, *others], tick * 0.1, shots=shots)
        if scored is not None or not ball.shot_in_flight:
            break
    return shots[0], scored


def test_a_player_on_the_line_screens_the_shot_and_one_three_metres_aside_does_not() -> None:
    origin = Vec2(PITCH_LENGTH_M - 16.0, GOAL_CENTER_Y)
    on_line = _player("Défenseur", "away", "DC", Vec2(KEEPER_AT.x - 2.0, GOAL_CENTER_Y + 0.2))
    aside = _player("Défenseur", "away", "DC", Vec2(KEEPER_AT.x - 2.0, GOAL_CENTER_Y + 3.0))
    beside_shooter = _player("Marqueur", "away", "DC", origin + Vec2(1.0, 0.0))  # au contact : gêne, ne masque pas
    behind_keeper = _player("Attaquant", "home", "BU", Vec2(PITCH_LENGTH_M - 0.3, GOAL_CENTER_Y))
    assert screens_between(origin, KEEPER_AT, [on_line]) == (on_line.position,)
    assert screens_between(origin, KEEPER_AT, [aside, beside_shooter, behind_keeper]) == ()
    screens = (on_line.position,)
    assert screen_delay_s(origin, KEEPER_AT, (), 0.1, 30.0) == 0.0
    # straight behind the screen: seen when it passes it, capped; the wider the shot, the sooner it leaves the mask
    straight, mid, wide = (screen_delay_s(origin, KEEPER_AT, screens, math.radians(d), 30.0) for d in (0.0, 8.0, 20.0))
    assert straight == SCREEN_MAX_DELAY_S
    assert straight >= mid > wide > 0.0
    # the same screen farther from the keeper hides less of the shot
    far = (Vec2(KEEPER_AT.x - 9.0, GOAL_CENTER_Y + 0.2),)
    assert screen_delay_s(origin, KEEPER_AT, far, math.radians(8.0), 30.0) < mid


def test_a_screened_shot_is_scored_where_the_same_shot_unscreened_is_saved(monkeypatch) -> None:
    screen = _player("Défenseur", "away", "DC", Vec2(KEEPER_AT.x - 2.5, GOAL_CENTER_Y - 0.1))
    shot, scored = _shoot(monkeypatch, 14.0, 1.9, [])
    assert shot.outcome in SAVES and shot.screen_delay_s == 0.0 and shot.keeper_reaction == KEEPER_DIVE
    shot, scored = _shoot(monkeypatch, 14.0, 1.9, [screen])
    assert scored == "home" and shot.screen_delay_s > 0.1
    # a shot straight at him is still stopped, screened or not (a step, or frozen when he sees it late)
    shot, _ = _shoot(monkeypatch, 14.0, 0.3, [])
    assert shot.outcome in SAVES and shot.keeper_reaction == KEEPER_STEP
    shot, _ = _shoot(monkeypatch, 14.0, 0.3, [screen])
    assert shot.outcome in SAVES and shot.keeper_reaction == KEEPER_FROZEN


@pytest.mark.parametrize("team", ["home", "away"])
def test_the_shooter_reads_the_screen_with_the_same_law(team) -> None:
    # same law at evaluation: a team-mate or an opponent on the line raises the goal chance, one aside does not
    shooter = _player("Buteur", "home", "BU", Vec2(PITCH_LENGTH_M - 14.0, GOAL_CENTER_Y))
    keeper = _player("Gardien", "away", "GK", KEEPER_AT)
    screen = _player("Écran", team, "BU" if team == "home" else "DC", Vec2(KEEPER_AT.x - 2.5, GOAL_CENTER_Y - 0.1))
    aside = _player("Écran", team, "BU" if team == "home" else "DC", Vec2(KEEPER_AT.x - 2.5, GOAL_CENTER_Y + 4.0))

    def chance(other: PlayerState) -> float:
        rivals, mates = ([keeper, other], []) if team == "away" else ([keeper], [other])
        return physical_shot_chance(shooter, GOAL, keeper, rivals, mates)

    alone = physical_shot_chance(shooter, GOAL, keeper, [keeper])
    assert chance(aside) == pytest.approx(alone)
    assert chance(screen) > alone * 1.2


# --- 03l : départ anticipé du gardien (lecture du tireur), contre-pied ---------------------------------------------

from dataclasses import replace  # noqa: E402

from v2engine import gardien  # noqa: E402
from v2engine.shooting import (KEEPER_LEAN_ECCENTRICITY_REFERENCE, KEEPER_READ_RIGHT,  # noqa: E402
                               KEEPER_WRONG_FOOTED, keeper_lean_go, keeper_lean_odds, keeper_lean_right)


def _rated_keeper(**notes) -> PlayerState:
    return replace(_player("Gardien", "away", "GK", KEEPER_AT), attributes=dict(notes))


def test_the_lean_odds_follow_eccentricity_and_anticipation() -> None:
    assert KEEPER_LEAN_ECCENTRICITY_REFERENCE == gardien.ECCENTRICITY_REFERENCE_NOTE
    go = {n: keeper_lean_go(_rated_keeper(Eccentricity=n)) for n in (11, 25, 40, 60, 99)}
    assert go[11] == pytest.approx(go[25]) and go[25] == pytest.approx(0.04) and go[40] == pytest.approx(0.10)
    assert go[60] == pytest.approx(0.18) and go[99] == pytest.approx(0.336)
    right = {n: keeper_lean_right(_rated_keeper(Anticipation=n)) for n in (11, 55, 99)}
    assert right[11] == 0.5 and right[55] == pytest.approx(0.60) and right[99] == pytest.approx(0.732)
    # without notes, the reference; screened, slow shot or no keeper: he waits for the ball
    plain = _player("Gardien", "away", "GK", KEEPER_AT)
    assert keeper_lean_go(plain) == pytest.approx(0.10) and keeper_lean_right(plain) == pytest.approx(0.60)
    near, far = Vec2(KEEPER_AT.x - 10.0, GOAL_CENTER_Y), Vec2(KEEPER_AT.x - 20.0, GOAL_CENTER_Y)
    assert keeper_lean_odds(plain, near, (), 23.0)[0] > 0.0
    assert keeper_lean_odds(plain, near, (Vec2(KEEPER_AT.x - 3.0, GOAL_CENTER_Y),), 23.0)[0] == 0.0
    assert keeper_lean_odds(plain, far, (), 23.0)[0] == 0.0
    assert keeper_lean_odds(None, near, (), 23.0)[0] == 0.0


def _shoot_read(monkeypatch, lateral_m: float, draws: list[float] | None):
    """Tir de 10 m arrivant à `lateral_m` du centre ; `draws` : tirages du flux lecture (départ, côté), None : il attend."""
    sequence = iter(draws or [])
    monkeypatch.setattr("v2engine.flux.LECTURE.random", lambda: next(sequence))
    monkeypatch.setattr(match, "keeper_lean_odds", shooting.keeper_lean_odds if draws else lambda *args: (0.0, 0.5))
    return _shoot(monkeypatch, 10.0, lateral_m, [])


def test_right_read_reaches_more_and_wrong_footed_keeper_reaches_less(monkeypatch) -> None:
    # 10 m, ball 1.7 m aside at the line: waiting, he does not reach it; gone early on the right side, he does; a ball
    # he reaches waiting, he misses when gone early the wrong way
    shot, scored = _shoot_read(monkeypatch, 1.7, None)
    assert scored == "home" and shot.keeper_read is None
    shot, scored = _shoot_read(monkeypatch, 1.7, [0.0, 0.0])
    assert shot.outcome in SAVES and shot.keeper_read == KEEPER_READ_RIGHT and shot.keeper_reaction == KEEPER_DIVE
    shot, scored = _shoot_read(monkeypatch, -1.0, None)
    assert shot.outcome in SAVES
    shot, scored = _shoot_read(monkeypatch, -1.0, [0.0, 0.99])
    assert scored == "home" and shot.keeper_read == KEEPER_WRONG_FOOTED and shot.keeper_reaction == KEEPER_WRONG_FOOTED


def test_the_shooter_weighs_the_keeper_guesses_with_the_same_law() -> None:
    # close: an eccentric keeper who reads badly concedes more than one who reads well; from far, they are the same
    for distance, differs in ((10.0, True), (22.0, False)):
        shooter = _player("Buteur", "home", "BU", Vec2(PITCH_LENGTH_M - distance, GOAL_CENTER_Y + 2.0))

        def chance(**notes) -> float:
            keeper = _rated_keeper(**notes)
            return physical_shot_chance(shooter, GOAL, keeper, [keeper])

        bad, good = chance(Eccentricity=99, Anticipation=11), chance(Eccentricity=99, Anticipation=99)
        calm = chance(Eccentricity=11, Anticipation=99)
        if differs:
            assert bad > calm > good
        else:
            assert bad == pytest.approx(good) == pytest.approx(calm)
