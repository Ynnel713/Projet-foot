"""Contournement d'un défenseur (ticket v2-realisme/04g, lot L18) : scènes contrôlées, profils comparés, résolution."""

from __future__ import annotations

from dataclasses import replace

from scenes import player
from v2engine.ball_state import BallState
from v2engine.decision import take_on_options
from v2engine.duel import (TAKE_ON_BEATEN_S, TAKE_ON_RANGE_M, take_on_defender, take_on_point, take_on_probability)
from v2engine.flux import seed_streams
from v2engine.geometry import Vec2
from v2engine.match import _take_on
from v2engine.trace import CONTOURNEMENT, EventLog


def _duel(dribbling: int = 60, tackling: int = 60, holder_v: float = 0.0, defender_v: float = 0.0):
    """Porteur (domicile, attaque vers x croissant) à (50, 34), défenseur à 1,5 m devant lui ; vitesses selon l'axe x."""
    holder = replace(player("Porteur", "home", 50.0, 34.0, Dribbling=dribbling), velocity=Vec2(holder_v, 0.0))
    defender = replace(player("Défenseur", "away", 51.5, 34.0, poste="DC", Tackling=tackling),
                       velocity=Vec2(defender_v, 0.0))
    return holder, defender


def test_dribbling_and_tackling_move_the_chance_never_binary() -> None:
    good = take_on_probability(*_duel(dribbling=99, tackling=60))
    poor = take_on_probability(*_duel(dribbling=11, tackling=60))
    stopper = take_on_probability(*_duel(dribbling=60, tackling=99))
    leaky = take_on_probability(*_duel(dribbling=60, tackling=11))
    assert good > poor and leaky > stopper
    for p in (good, poor, stopper, leaky):
        assert 0.0 < p < 1.0


def test_launched_holder_beats_a_standing_defender_more_than_one_who_backs_off() -> None:
    # défenseur arrêté contre défenseur qui recule à l'allure du porteur (jockey) ; et défenseur qui se jette
    standing = take_on_probability(*_duel(holder_v=5.0, defender_v=0.0))
    backing = take_on_probability(*_duel(holder_v=5.0, defender_v=5.0))
    rushing = take_on_probability(*_duel(holder_v=5.0, defender_v=-3.0))
    assert rushing >= standing > backing


def test_defender_in_range_in_front_only_and_never_the_keeper() -> None:
    holder, defender = _duel()
    assert take_on_defender(holder, [defender]) is defender
    far = replace(defender, position=Vec2(50.0 + TAKE_ON_RANGE_M + 0.1, 34.0))
    behind = replace(defender, position=Vec2(48.5, 34.0))
    keeper = replace(defender, poste="GK")
    for other in (far, behind, keeper):
        assert take_on_defender(holder, [other]) is None


def test_both_sides_offered_in_open_play_and_a_covered_side_is_not() -> None:
    holder, defender = _duel()
    assert len(take_on_options(holder, [defender], 0.5, None)) == 2
    left = take_on_point(holder, defender, 1)
    cover = player("Couverture", "away", left.x, left.y + 3.0, poste="DC")  # couvre le côté gauche seul
    options = take_on_options(holder, [defender, cover], 0.5, None)
    assert len(options) == 1 and options[0].point.distance_to(left) > 1.0
    assert options[0].kind == "take_on" and options[0].target is defender


def test_side_off_the_pitch_is_not_offered() -> None:
    holder = player("Porteur", "home", 50.0, 1.0)
    defender = player("Défenseur", "away", 51.5, 1.0, poste="DC")
    options = take_on_options(holder, [defender], 0.5, None)
    assert len(options) == 1 and options[0].point.y > 1.0


def test_beaten_defender_is_unsettled_and_the_take_on_is_traced() -> None:
    holder, defender = _duel(dribbling=99, tackling=11, holder_v=5.0)
    outcomes = []
    for seed in range(40):
        seed_streams(seed)
        ball = BallState(position=Vec2(50.3, 34.0), velocity=Vec2(0.0, 0.0), holder="Porteur")
        ball.log = EventLog([])
        won = _take_on(ball, holder, "Défenseur", [holder, defender], 10.0)
        event = ball.log.events[-1]
        assert event.kind == CONTOURNEMENT and event.other == "Défenseur"
        assert event.detail == ("réussi" if won else "raté")
        assert (ball.unsettled_until_s.get("Défenseur", 0.0) == 10.0 + TAKE_ON_BEATEN_S) == won
        outcomes.append(won)
    assert any(outcomes) and not all(outcomes)
