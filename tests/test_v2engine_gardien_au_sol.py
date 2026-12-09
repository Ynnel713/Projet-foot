"""Temps au sol du gardien après un plongeon (ticket v2-attributs-restants/L37b) : loi selon Agility, gardien qui ne
se déplace ni ne joue le ballon pendant ce temps, temps restant ajouté à sa réaction sur un second tir, au jugement du
tireur comme à l'arrêt ; ballon capté : pas de temps au sol."""

from __future__ import annotations

import pytest

from tests.scenes import player
from v2engine import gardien, match
from v2engine.ball_state import BallState
from v2engine.geometry import PITCH_LENGTH_M, Vec2
from v2engine.match import GOAL_CENTER_Y
from v2engine.shooting import keeper_profile, occasion_quality

GOAL = Vec2(PITCH_LENGTH_M, GOAL_CENTER_Y)


def _keeper(agility: int | None = 65, x: float = PITCH_LENGTH_M - 1.0, y: float = GOAL_CENTER_Y):
    notes = {"Reflexes": 75, "One_on_Ones": 75}
    if agility is not None:
        notes["Agility"] = agility
    return player("Gardien", "away", x, y, "GK", **notes)


@pytest.mark.parametrize("agility, expected", [(25, 1.28), (45, 1.04), (65, 0.8), (85, 0.56), (99, 0.5), (11, 1.3)])
def test_ground_time_follows_agility_within_bounds(agility, expected) -> None:
    assert gardien.ground_time_s(_keeper(agility)) == pytest.approx(expected)


def test_ground_time_without_agility_is_the_reference() -> None:
    assert gardien.ground_time_s(_keeper(None)) == pytest.approx(gardien.GROUND_TIME_AT_REFERENCE_S)
    assert gardien.ground_time_s(player("G", "away", 104.0, 34.0, "GK")) == pytest.approx(0.8)


def test_on_the_ground_copy_carries_the_remaining_time_only_while_down() -> None:
    keeper = _keeper()
    down = gardien.on_the_ground(keeper, {"Gardien": 10.5}, 10.0)
    assert down is not keeper and down.down_s == pytest.approx(0.5) and keeper.down_s == 0.0
    assert gardien.on_the_ground(keeper, {"Gardien": 10.0}, 10.2) is keeper  # relevé
    assert gardien.on_the_ground(keeper, {}, 10.0) is keeper
    assert gardien.on_the_ground(None, {}, 10.0) is None


def test_remaining_ground_time_adds_to_the_reaction_only() -> None:
    keeper = _keeper()
    standing = keeper_profile(keeper, False)
    down = keeper_profile(gardien.on_the_ground(keeper, {"Gardien": 1.4}, 1.0), False)
    assert down[0] == pytest.approx(standing[0] + 0.4)
    assert down[1:] == standing[1:]
    assert keeper_profile(None, False)[0] == pytest.approx(keeper_profile(None, False)[0])


def test_scene_second_ball_agile_keeper_back_in_time_slow_keeper_still_down() -> None:
    """Scène du ticket : plongeon puis reprise à 12 m, 0,6 s après le plongeon. Agility 25 : encore au sol 0,68 s,
    la reprise a une bien meilleure chance ; Agility 85 : relevé (0,56 s), même chance que contre un gardien debout
    (double arrêt possible). À 8 m, le tir arrive avant la fin de sa réaction : seule sa portée debout joue, au sol ou
    non."""
    shooter = player("Buteur", "home", PITCH_LENGTH_M - 12.0, GOAL_CENTER_Y + 2.0, "BU")
    chances = {}
    for agility in (25, 85):
        keeper = _keeper(agility)
        down_until = {"Gardien": gardien.ground_time_s(keeper)}
        # chance jugée par le tireur, avec les lois de la frappe (portée du gardien, `occasion_quality`)
        chances[agility] = occasion_quality(shooter, GOAL, gardien.on_the_ground(keeper, down_until, 0.6), [keeper])
        chances[f"{agility} debout"] = occasion_quality(shooter, GOAL, keeper, [keeper])
    assert chances[25] > chances[85] + 0.05
    assert chances[85] == pytest.approx(chances["85 debout"])
    assert chances[25] > chances["25 debout"] + 0.05


def test_keeper_down_freezes_and_bars_the_ball() -> None:
    ball = BallState(position=Vec2(100.0, 34.0), velocity=Vec2(0.0, 0.0))
    keeper = _keeper(25)
    match._keeper_down(ball, keeper, 3.0)
    assert ball.down_until_s["Gardien"] == pytest.approx(3.0 + 1.28)
    assert ball.unsettled_until_s["Gardien"] == pytest.approx(3.0 + 1.28)
    ball.down_until_s["Gardien"] = 9.0  # un temps plus long déjà en cours n'est pas raccourci
    match._keeper_down(ball, keeper, 3.0)
    assert ball.down_until_s["Gardien"] == 9.0


def _dive_scene(gap_m: float, elapsed_s: float):
    """Tir de `home` parti de 11 m devant le but ; il passe à `gap_m` du gardien `elapsed_s` après la frappe (réaction
    du gardien moyen 0,3 s, portée debout 1 m, `keeper_profile(None, False)`)."""
    from v2engine.ball_state import ShotFlight

    keeper = _keeper()
    origin = Vec2(PITCH_LENGTH_M - 12.0, GOAL_CENTER_Y + gap_m)
    flight = ShotFlight("home", origin, 0.0, -1, chance=0.3, on_target=True, keeper_at_m=11.0, elapsed_s=elapsed_s,
                        keeper_from=keeper.position, keeper_velocity=Vec2(0.0, 0.0))
    ball = BallState(position=origin + Vec2(10.5, 0.0), velocity=Vec2(30.0, 0.0), shot_flight=flight)
    return ball, flight, keeper, origin + Vec2(10.5, 0.0), origin + Vec2(11.5, 0.0)


def test_dive_out_of_reach_puts_the_keeper_down() -> None:
    """Réserve A1 de l'expert : plongeon (écart au-delà de sa portée debout, après sa réaction), tir hors de portée."""
    ball, flight, keeper, start, end = _dive_scene(3.0, 0.4)
    assert not match._keeper_reaches(ball, flight, start, end, 0.0, [keeper], 5.0, None)
    assert ball.down_until_s["Gardien"] == pytest.approx(5.0 + gardien.ground_time_s(keeper))


@pytest.mark.parametrize("outcome, down", [("capté", False), ("repoussé", True)])
def test_diving_save_puts_the_keeper_down_unless_held(monkeypatch, outcome, down) -> None:
    from v2engine import shooting
    forced = {"capté": shooting.HELD, "repoussé": shooting.PARRIED}[outcome]
    monkeypatch.setattr(match, "save_outcome", lambda *args, **kwargs: forced)
    monkeypatch.setattr(match, "fumbles", lambda *args, **kwargs: False)
    ball, flight, keeper, start, end = _dive_scene(2.0, 1.0)
    assert match._keeper_reaches(ball, flight, start, end, 0.0, [keeper], 5.0, None)
    assert ("Gardien" in ball.down_until_s) is down
    assert ("Gardien" in ball.unsettled_until_s) is down


def test_a_step_save_leaves_the_keeper_standing(monkeypatch) -> None:
    from v2engine import shooting
    monkeypatch.setattr(match, "save_outcome", lambda *args, **kwargs: shooting.PARRIED)
    ball, flight, keeper, start, end = _dive_scene(0.8, 1.0)
    assert match._keeper_reaches(ball, flight, start, end, 0.0, [keeper], 5.0, None)
    assert "Gardien" not in ball.down_until_s
