"""Défense préventive (lot v2-realisme/L06, ticket 09g) : en possession installée et au dernier tiers, l'équipe garde
derrière le ballon un joueur de plus que les attaquants adverses restés haut (au moins deux, au plus quatre)."""

from __future__ import annotations

import random

import pytest

from v2engine import cerveau
from v2engine.ball_state import BallState
from v2engine.defense import REST_DEFENDERS, REST_DEFENDERS_MAX, high_attackers, rest_defense_count
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState
from v2engine.situation import DERNIER_TIERS, POSSESSION_INSTALLEE, TRANSITION_OFFENSIVE


def _p(name: str, team: str = "home", x: float = 50.0, y: float = 34.0, poste: str = "MC",
       attributes: dict[str, int] | None = None) -> PlayerState:
    return PlayerState(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=Vec2(0.0, 0.0),
                       pace=60, acceleration=60, stamina=60, home_target=Vec2(x, y), attributes=attributes)


def test_high_attackers_are_in_our_half_and_closer_to_our_goal_than_the_ball() -> None:
    ball = Vec2(70.0, 34.0)  # ballon dans la moitié adverse : la limite est la ligne médiane
    players = [_p("A1", "away", 30.0), _p("A2", "away", 50.0),  # dans notre moitié : restés haut
               _p("A3", "away", 60.0),  # dans sa moitié : il défend
               _p("GK", "away", 40.0, poste="GK"),  # un gardien ne compte pas
               _p("H", "home", 20.0)]
    assert high_attackers("home", ball, players) == 2
    # ballon dans notre moitié : seuls comptent les adversaires plus près de notre but que le ballon
    assert high_attackers("home", Vec2(40.0, 34.0), players) == 1
    # équipe extérieure : sa moitié est x > 52,5 ; A3 (x = 60) y est, plus près de son but que le ballon à x = 50
    mirrored = [_p("B1", "home", 60.0), _p("B2", "home", 45.0)]
    assert high_attackers("away", Vec2(50.0, 34.0), mirrored) == 1


@pytest.mark.parametrize(("high", "expected"), [(0, 2), (1, 2), (2, 3), (3, 4), (5, 4)])
def test_rest_defense_count_is_one_more_than_the_high_attackers_within_bounds(high: int, expected: int) -> None:
    players = [_p(f"A{i}", "away", 20.0 + i) for i in range(high)]
    assert rest_defense_count("home", Vec2(70.0, 34.0), players) == expected
    assert REST_DEFENDERS <= expected <= REST_DEFENDERS_MAX


def _ahead_share(high: int, situation: str, teamwork: int = 99) -> float:
    """Part des appels du troisième joueur le plus reculé (M, Off the Ball 99) qui le mènent devant le ballon. Appel dans
    le dos neutralisé (`_no_depth_run`) : la scène teste le choix d'espace seul."""
    holder = _p("H", x=60.0)
    third = _p("M", x=64.0, y=20.0, attributes={"Teamwork": teamwork, "Off the Ball": 99})
    third.role = "box to box"
    team = [holder, _p("DC1", x=40.0, y=20.0, poste="DC"), _p("DC2", x=42.0, y=48.0, poste="DC"), third,
            _p("BU", x=85.0, poste="BU")]
    # attaquants restés haut, loin derrière : ils ne gênent pas les espaces d'appel, ils ne comptent que pour la règle
    rivals = [_p(f"Adv{i}", team="away", x=10.0 + 5.0 * i, y=10.0 + 40.0 * i) for i in range(high)]
    # gardien et défenseur adverses près de leur but (ligne du hors-jeu haute), un milieu adverse dans sa moitié près du
    # ballon : les espaces vers l'avant sont les plus libres, sans compter comme attaquants restés haut
    rivals += [_p("GKA", team="away", x=104.0, poste="GK"), _p("Def", team="away", x=100.0, y=60.0, poste="DC"),
               _p("Mil", team="away", x=55.0, y=20.0)]
    players = team + rivals
    random.seed(20260923)
    ball = BallState(position=Vec2(60.0, 34.0), velocity=Vec2(0.0, 0.0), holder="H")
    cerveau.think(third, ball, players, 1.0 - 0.5 / 60.0, {}, situation)  # choisi : son délai (Off the Ball) court
    ahead = sum(cerveau.think(third, ball, players, 1.0, {}, situation).target.x > 60.0 for _ in range(300))
    return ahead / 300


@pytest.fixture(autouse=True)
def _no_depth_run(monkeypatch) -> None:
    monkeypatch.setattr("v2engine.cerveau.depth_run", lambda *args, **kwargs: None)


@pytest.mark.parametrize("situation", [POSSESSION_INSTALLEE, DERNIER_TIERS])
def test_two_high_attackers_keep_a_third_player_behind_the_ball(situation: str) -> None:
    assert _ahead_share(2, situation) == 0.0  # trois gardés derrière le ballon : le troisième reste derrière
    assert _ahead_share(1, situation) > 0.3  # un seul resté haut : deux suffisent, le troisième appelle


def test_outside_settled_possession_and_final_third_the_rule_does_not_apply() -> None:
    assert _ahead_share(2, TRANSITION_OFFENSIVE) > 0.3


def test_an_undisciplined_player_still_goes_forward() -> None:
    disciplined, loose = _ahead_share(2, POSSESSION_INSTALLEE), _ahead_share(2, POSSESSION_INSTALLEE, teamwork=11)
    assert disciplined == 0.0 < loose  # Teamwork garde son rôle (ticket 07)
