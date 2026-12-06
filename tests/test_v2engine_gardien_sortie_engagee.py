"""Sortie engagée du gardien (ticket v2-realisme/L35b) : une fois sorti, il ne fait pas demi-tour sur une fluctuation de
son avance ; il ne renonce que si l'adversaire touche clairement le ballon avant lui (`gardien.ABANDON_LEAD_S`)."""

from __future__ import annotations

from tests.scenes import player
from v2engine import cerveau, gardien
from v2engine.ball_state import BallState
from v2engine.geometry import Vec2
from v2engine.movement import max_speed_mps


def _scene(gap_s: float, ball_x: float = 25.0, keeper_x: float = 5.0):
    """Ballon arrêté en (`ball_x`, 34) ; gardien en (`keeper_x`, 34) ; attaquant de même vitesse dans l'axe, qui arrive
    `gap_s` après le gardien (négatif : avant lui)."""
    keeper = player("G", "home", keeper_x, 34.0, "GK")
    rival = player("A", "away", ball_x + (ball_x - keeper_x) + gap_s * max_speed_mps(60), 34.0, "BU")
    return keeper, BallState(position=Vec2(ball_x, 34.0), velocity=Vec2(0.0, 0.0)), [keeper, rival]


def test_an_engaged_keeper_keeps_going_when_his_lead_drops_under_the_margin_but_not_when_he_is_clearly_beaten() -> None:
    small = gardien.RUSH_MARGIN_S - 0.3  # sous la marge de sortie, au-dessus du seuil de renoncement
    keeper, ball, players = _scene(small)
    assert not gardien.race(keeper, ball, players).rush  # pour partir, il lui faut sa marge
    kept = gardien.race(keeper, ball, players, engaged=True)
    assert kept.rush and kept.cut is None  # déjà parti : il continue
    keeper, ball, players = _scene(-gardien.ABANDON_LEAD_S - 0.2)
    beaten = gardien.race(keeper, ball, players, engaged=True)
    assert not beaten.rush and beaten.cut is not None and beaten.cut.rival_s < beaten.cut.keeper_s - gardien.ABANDON_LEAD_S


def test_a_slight_deficit_within_the_abandon_threshold_does_not_stop_an_engaged_keeper() -> None:
    keeper, ball, players = _scene(-gardien.ABANDON_LEAD_S + 0.15)  # l'attaquant arrive à peine avant lui
    assert gardien.race(keeper, ball, players, engaged=True).rush


def test_an_engaged_keeper_gives_up_when_the_point_leaves_his_reach() -> None:
    reach = gardien.rush_max_from_goal_m() + gardien.WHIM_EXTRA_M
    keeper, ball, players = _scene(2.0, ball_x=reach + 2.0, keeper_x=reach - 8.0)
    assert not gardien.race(keeper, ball, players, engaged=True).rush


def test_the_brain_keeps_the_rush_across_a_fluctuation_and_turns_back_only_when_clearly_beaten() -> None:
    keeper, ball, players = _scene(gardien.RUSH_MARGIN_S + 0.3)
    assert cerveau.think(keeper, ball, players, 1.0, {}).reason.startswith("sortie")
    assert "G" in ball.keeper_rushes
    speed = max_speed_mps(60)
    rival = players[1]
    rival.position = Vec2(rival.position.x - 0.6 * speed, 34.0)  # l'attaquant gagne 0,6 s : avance de 0,2 s, sous la marge
    assert cerveau.think(keeper, ball, players, 1.1, {}).reason.startswith("sortie")  # pas de demi-tour
    rival.position = Vec2(rival.position.x - 0.8 * speed, 34.0)  # il arrive 0,6 s avant le gardien : battu
    back = cerveau.think(keeper, ball, players, 1.2, {})
    assert back.reason.startswith("placement") and "coupe la trajectoire avant lui" in back.reason
    assert "G" not in ball.keeper_rushes
    rival.position = Vec2(rival.position.x + 0.8 * speed, 34.0)  # retour à 0,2 s d'avance : renoncé, il ne repart pas
    assert cerveau.think(keeper, ball, players, 1.3, {}).reason.startswith("placement")


def test_the_engagement_ends_with_the_action() -> None:
    keeper, ball, players = _scene(gardien.RUSH_MARGIN_S + 0.3)
    cerveau.think(keeper, ball, players, 1.0, {})
    assert "G" in ball.keeper_rushes
    ball.holder = "A"  # l'attaquant a le ballon : plus de ballon libre
    cerveau.think(keeper, ball, players, 1.1, {})
    assert ball.keeper_rushes == set()
