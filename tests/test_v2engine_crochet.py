"""Le crochet (ticket v2-realisme/04h, lot L19) : scènes contrôlées, profils comparés, choix, résolution, défenseur
battu."""

from __future__ import annotations

from dataclasses import replace

from scenes import player
from v2engine.ball_state import BallState
from v2engine.decision import hook_options, take_on_options
from v2engine.duel import (HOOK_ANGLE_DEG, HOOK_DISTANCE_M, TAKE_ON_BEATEN_S, hook_point, hook_probability,
                           hook_turn_s, take_on_side)
from v2engine.flux import seed_streams
from v2engine.geometry import Vec2
from v2engine.match import _take_on, _take_on_passage_s
from v2engine.trace import CROCHET, EventLog


def _duel(dribbling: int = 60, tackling: int = 60, agility: int = 55, defender_v: float = 0.0, gap: float = 1.5):
    """Porteur (domicile, attaque vers x croissant) à (50, 34), défenseur à `gap` m devant lui, face à lui ; vitesse du
    défenseur selon l'axe x (négative : il vient vers le porteur)."""
    holder = player("Porteur", "home", 50.0, 34.0, Dribbling=dribbling)
    defender = replace(player("Défenseur", "away", 50.0 + gap, 34.0, poste="DC", Tackling=tackling, Agility=agility),
                       velocity=Vec2(defender_v, 0.0), facing=Vec2(-1.0, 0.0))
    return holder, defender


def test_dribbling_and_tackling_move_the_chance_never_binary() -> None:
    good = hook_probability(*_duel(dribbling=99), 1)
    poor = hook_probability(*_duel(dribbling=11), 1)
    stopper = hook_probability(*_duel(tackling=99), 1)
    leaky = hook_probability(*_duel(tackling=11), 1)
    assert good > poor and leaky > stopper
    for p in (good, poor, stopper, leaky):
        assert 0.0 < p < 1.0


def test_a_launched_defender_is_hooked_more_than_one_who_backs_off() -> None:
    rushing = hook_probability(*_duel(defender_v=-5.0), 1)
    standing = hook_probability(*_duel(defender_v=0.0), 1)
    backing = hook_probability(*_duel(defender_v=3.0), 1)
    assert rushing > standing > backing


def test_a_slow_turning_defender_is_hooked_more_than_an_agile_one() -> None:
    # Agility du défenseur : son temps de rotation vers la nouvelle course (07f), lu au moment du geste
    slow, agile = _duel(agility=11), _duel(agility=99)
    assert hook_turn_s(*slow, 1) > hook_turn_s(*agile, 1)
    assert hook_probability(*slow, 1) > hook_probability(*agile, 1)
    # 90° à Agility 55 : temps de référence, 0,25 s
    assert abs(hook_turn_s(*_duel(), 1) - 0.25) < 1e-6


def test_a_defender_turned_the_other_way_needs_longer_to_follow() -> None:
    holder, defender = _duel()
    turned = replace(defender, facing=Vec2(0.0, -1.0))  # tourné vers le côté -1 : le crochet vers 1 le prend à revers
    assert hook_turn_s(holder, turned, 1) > hook_turn_s(holder, defender, 1)
    assert hook_probability(holder, turned, 1) > hook_probability(holder, turned, -1)


def test_hook_point_is_a_sharp_cut_to_the_side() -> None:
    holder, defender = _duel()
    point = hook_point(holder, defender, 1)
    assert abs(holder.position.distance_to(point) - HOOK_DISTANCE_M) < 1e-9
    assert HOOK_ANGLE_DEG == 90.0 and abs(point.x - 50.0) < 1e-9 and point.y > 34.0
    assert take_on_side(holder, defender, point) == 1


def test_both_sides_offered_in_open_play_and_off_the_pitch_is_not() -> None:
    holder, defender = _duel()
    options = hook_options(holder, [defender], 0.5, None)
    assert len(options) == 2 and all(o.kind == "hook" and o.target is defender for o in options)
    touchline = player("Porteur", "home", 50.0, 1.0)
    near = replace(player("Défenseur", "away", 51.5, 1.0, poste="DC"), facing=Vec2(-1.0, 0.0))
    options = hook_options(touchline, [near], 0.5, None)
    assert len(options) == 1 and options[0].point.y > 1.0


def test_hook_is_worth_more_against_a_close_slow_launched_defender_than_a_far_agile_backing_one() -> None:
    # scène du ticket : crochet plus fréquent (il vaut plus) face à un défenseur proche et lent à se retourner
    close = _duel(agility=11, defender_v=-4.0, gap=0.8)
    far = _duel(agility=99, defender_v=2.0, gap=1.9)
    best = lambda duel: max(o.value for o in hook_options(duel[0], [duel[1]], 0.5, None))
    assert best(close) > best(far)
    # au-delà de la portée du duel : aucun crochet
    holder, distant = _duel(gap=2.5)
    assert hook_options(holder, [distant], 0.5, None) == []


def test_take_on_and_hook_are_both_offered_on_the_same_defender() -> None:
    holder, defender = _duel()
    kinds = {o.kind for o in take_on_options(holder, [defender], 0.5, None) + hook_options(holder, [defender], 0.5, None)}
    assert kinds == {"take_on", "hook"}


def test_hooked_defender_is_beaten_and_the_hook_is_traced() -> None:
    holder, defender = _duel(dribbling=99, tackling=11, defender_v=-3.0)
    outcomes = []
    for seed in range(40):
        seed_streams(seed)
        ball = BallState(position=Vec2(50.3, 34.0), velocity=Vec2(0.0, 0.0), holder="Porteur")
        ball.log = EventLog([])
        point = hook_point(holder, defender, -1)
        won, _ = _take_on(ball, holder, "Défenseur", point, [holder, defender], 10.0, "hook")
        event = ball.log.events[-1]
        assert event.kind == CROCHET and event.other == "Défenseur"
        assert event.detail == ("réussi" if won else "raté")
        passed = 10.0 + max(TAKE_ON_BEATEN_S, _take_on_passage_s(holder, point))
        assert ("Défenseur" in ball.beaten) == won
        if won:
            assert ball.unsettled_until_s["Défenseur"] == passed
            assert ball.beaten["Défenseur"][1].x < -0.99  # lancé vers le porteur : il garde sa course, dans le vide
        outcomes.append(won)
    assert any(outcomes) and not all(outcomes)
