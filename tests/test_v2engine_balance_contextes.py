"""Balance après contact (ticket v2-attributs-contextes/06, lot L15) : deux contextes du registre, au contact perdu
(ticket v2-realisme/12c). « Garder le ballon après un contact » (Balance 0,6, Dribbling 0,4) : la touche suivante du
porteur lui échappe (longueur x 2), chance 11 -> 27 %, 62 -> 15 %, 99 -> 3 %. « Geste en déséquilibre » (Balance 0,6,
Technique 0,4) : pendant 1 s, chance de contrôle x (1 - p) et écart de la frappe x (1 + p), p : 11 -> 0,30, 62 -> 0,15,
99 -> 0. Effets probabilistes, jamais binaires ; la perte de vitesse et le délai du 12c ne changent pas."""

from __future__ import annotations

from dataclasses import replace

import pytest

import v2engine.flux as flux
from v2engine import conduite
from v2engine.ball_state import BallState
from v2engine.contextes import GARDER_LE_BALLON, GESTE_EN_DESEQUILIBRE
from v2engine.duel import OFF_BALANCE_S, loose_touch_probability, off_balance_penalty
from v2engine.geometry import Vec2
from v2engine.match import _place_at_foot, _unsettle
from v2engine.possession import control_probability
from v2engine.shooting import shot_error_sigma
from tests.scenes import player


def _rated(note: int, **extra):
    return player("P", Balance=note, Dribbling=note, Technique=note, **extra)


def test_both_contexts_are_execution_contexts_led_by_balance() -> None:
    assert GARDER_LE_BALLON.poids == (("Balance", 0.6), ("Dribbling", 0.4))
    assert GESTE_EN_DESEQUILIBRE.poids == (("Balance", 0.6), ("Technique", 0.4))
    assert GARDER_LE_BALLON.temps == GESTE_EN_DESEQUILIBRE.temps == "exécution"


@pytest.mark.parametrize("note, loose, penalty", [(11, 0.27, 0.30), (62, 0.15, 0.15), (99, 0.03, 0.0)])
def test_curves_hit_their_reference_points(note: int, loose: float, penalty: float) -> None:
    me = _rated(note)
    assert loose_touch_probability(me) == pytest.approx(loose, abs=1e-9)
    assert off_balance_penalty(me) == pytest.approx(penalty, abs=1e-9)


def test_curves_fall_with_each_attribute() -> None:
    base = player("P", Balance=40, Dribbling=40, Technique=40)
    for better in (replace(base, attributes={**base.attributes, "Balance": 80}),
                   replace(base, attributes={**base.attributes, "Dribbling": 80})):
        assert loose_touch_probability(better) < loose_touch_probability(base)
    for better in (replace(base, attributes={**base.attributes, "Balance": 80}),
                   replace(base, attributes={**base.attributes, "Technique": 80})):
        assert off_balance_penalty(better) < off_balance_penalty(base)


def test_off_balance_lowers_control_and_widens_the_shot() -> None:
    steady = player("P", **{"First Touch": 60, "Finishing": 60})
    shaky = replace(steady, off_balance=0.3)
    velocity, goal = Vec2(8.0, 0.0), Vec2(105.0, 34.0)
    assert control_probability(shaky, velocity) == pytest.approx(0.7 * control_probability(steady, velocity))
    assert shot_error_sigma(shaky, goal, []) == pytest.approx(1.3 * shot_error_sigma(steady, goal, []))


def test_a_stretched_touch_runs_further() -> None:
    carrier = replace(player("P", x=50.0, y=34.0, Dribbling=60), velocity=Vec2(5.0, 0.0))
    normal = conduite.new_touch(carrier, 0.0, Vec2(50.3, 34.0), Vec2(70.0, 34.0), 0.3)
    loose = conduite.new_touch(carrier, 0.0, Vec2(50.3, 34.0), Vec2(70.0, 34.0), 0.3, conduite.LOOSE_TOUCH_STRETCH)
    assert loose.lead_m > normal.lead_m + 1.0


def test_unsettle_sets_the_off_balance_window() -> None:
    me = _rated(11)
    ball = BallState(position=Vec2(60.0, 34.0), velocity=Vec2(0.0, 0.0), holder="X")
    _unsettle(me, ball, 10.0)
    assert me.off_balance == pytest.approx(0.30) and me.off_balance_until_s == pytest.approx(10.0 + OFF_BALANCE_S)
    assert ball.loose_touch == {}  # sans ballon : pas de touche à lâcher


def _loose_share(note: int, draws: int = 600) -> float:
    flux.DUEL.seed(20261207)
    loose = 0
    for _ in range(draws):
        me = _rated(note)
        ball = BallState(position=me.position, velocity=Vec2(0.0, 0.0), holder="P")
        _unsettle(me, ball, 0.0)
        loose += "P" in ball.loose_touch
    return loose / draws


def test_loose_touch_after_contact_falls_with_the_context_and_is_never_certain() -> None:
    low, high = _loose_share(11), _loose_share(99)
    assert 0.20 < low < 0.34 and 0.005 < high < 0.07  # 27 % et 3 % attendus, 600 tirages
    assert low - high >= 0.15


def test_the_next_touch_is_stretched_once_while_the_flag_lasts() -> None:
    def touch_after(flag_until: float | None, now_s: float) -> conduite.Touch:
        me = replace(player("P", x=50.0, y=34.0, Dribbling=60), velocity=Vec2(5.0, 0.0))
        ball = BallState(position=Vec2(50.3, 34.0), velocity=Vec2(0.0, 0.0), holder="P")
        if flag_until is not None:
            ball.loose_touch["P"] = flag_until
        _place_at_foot(ball, me, now_s)
        assert "P" not in ball.loose_touch  # consommée (ou périmée) à la touche
        return ball.touch

    plain, loose, stale = touch_after(None, 5.0), touch_after(5.5, 5.0), touch_after(4.0, 5.0)
    assert loose.lead_m > plain.lead_m + 1.0
    assert stale.lead_m == pytest.approx(plain.lead_m)


def test_the_off_balance_window_survives_a_step_and_then_clears() -> None:
    """Réserve B1 de la relecture : `movement.step` recopie l'état d'un pas à l'autre ; `simulate_match` l'efface à la fin
    de la fenêtre."""
    from v2engine.match import _step_player
    me = _rated(11)
    ball = BallState(position=Vec2(60.0, 34.0), velocity=Vec2(0.0, 0.0), holder="X")
    _unsettle(me, ball, 0.0)
    moved = _step_player(me, ball, 0.1, 0.0)
    assert moved is not me and moved.off_balance == pytest.approx(0.30)
    assert moved.off_balance_until_s == pytest.approx(OFF_BALANCE_S)


def test_a_loose_touch_flag_is_dropped_when_another_player_holds_the_ball() -> None:
    other = replace(player("Q", x=50.0, y=34.0, Dribbling=60), velocity=Vec2(5.0, 0.0))
    ball = BallState(position=Vec2(50.3, 34.0), velocity=Vec2(0.0, 0.0), holder="Q")
    ball.loose_touch["P"] = 99.0
    _place_at_foot(ball, other, 5.0)
    assert ball.loose_touch == {}


def test_off_balance_clears_in_a_match_and_stays_deterministic() -> None:
    import random
    from ligue1sim.clubs import load_clubs
    from ligue1sim.season import CLUBS_PATH
    from v2engine.match import simulate_match
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    states = []
    for _ in range(2):
        random.seed(20261207)
        seen = []
        simulate_match(clubs[0], clubs[1], duration_minutes=3.0,
                       observer=lambda now_s, players, ball, scored: seen.append(
                           tuple((p.name, p.off_balance) for p in players if p.off_balance)))
        states.append(seen)
    assert states[0] == states[1]
    assert any(states[0]) and not all(states[0])  # des déséquilibres, effacés ensuite
