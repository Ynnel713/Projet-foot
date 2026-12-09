"""Zone saturée (lot v2-collectif/L43a) : une option qui finit dans une zone encombrée (3 adversaires de champ ou plus
à 9 m) compte le surcroît de reperte mesuré ; le porteur sort plus souvent de l'entonnoir."""

from __future__ import annotations

import pytest

from tests.scenes import player
from v2engine.danger import danger, loss_cost
from v2engine.decision import (SATURATED_EXTRA_LOSS_CARRY, choose_action, evaluate_options, saturated, zone_penalty)
from v2engine.flux import seed_streams
from v2engine.geometry import Vec2

GOAL = Vec2(105.0, 34.0)


def test_saturated_counts_field_opponents_within_nine_metres() -> None:
    crowd = [player(f"X{k}", "away", 60.0 + 2 * k, 30.0, "MC") for k in range(3)]
    assert saturated(Vec2(62.0, 30.0), "home", crowd)
    assert not saturated(Vec2(62.0, 30.0), "home", crowd[:2] + [player("G", "away", 63.0, 30.0, "GK")])
    assert not saturated(Vec2(62.0, 50.0), "home", crowd)
    assert not saturated(Vec2(62.0, 30.0), "away", crowd)  # ses coéquipiers ne saturent pas sa zone


def test_zone_penalty_is_a_weighted_loss_at_the_point() -> None:
    """Le surcroît est une perte au point atteint, pondérée comme toute perte : plus chère en conservation qu'en
    contre-attaque (réserve de l'expert, 09/12/2026)."""
    holder = player("P", "home", 55.0, 30.0, "MC")
    point = Vec2(62.0, 30.0)
    crowd = [player(f"X{k}", "away", 60.0 + 2 * k, 30.0, "MC") for k in range(3)]
    reached = danger(point, "home")
    assert zone_penalty(holder, None, 0.8, reached, point, [], 0.05) == 0.0
    here = danger(holder.position, "home")
    expected = 0.8 * 0.05 * (reached + loss_cost(point, "home"))
    assert zone_penalty(holder, None, 0.8, reached, point, crowd, 0.05) == pytest.approx(expected)
    assert here <= reached
    from v2engine.decision import CONSERVATION, CONTRE_ATTAQUE
    assert (zone_penalty(holder, CONSERVATION, 0.8, reached, point, crowd, 0.05)
            > zone_penalty(holder, CONTRE_ATTAQUE, 0.8, reached, point, crowd, 0.05))


def _funnel() -> tuple:
    """Porteur côté gauche au milieu, trois adversaires autour du coéquipier proche ; ailier libre de l'autre côté."""
    holder = player("P", "home", 55.0, 12.0, "MC", Passing=75, Vision=75, Decisions=70)
    near = player("N", "home", 62.0, 14.0, "MC")
    far = player("F", "home", 60.0, 56.0, "AD")
    # trois adversaires entre 6 et 8 m du coéquipier proche : zone saturée, mais personne sur lui (gêne nulle)
    crowd = [player("X1", "away", 68.0, 13.0, "LB"), player("X2", "away", 63.0, 21.0, "MC"),
             player("X3", "away", 57.0, 8.0, "MDC")]
    far_def = player("Y", "away", 75.0, 52.0, "LB")
    return holder, [holder, near, far, *crowd, far_def, player("G", "home", 5.0, 34.0, "GK")]


def test_pass_into_the_crowd_is_worth_less_than_before() -> None:
    import v2engine.decision as decision
    holder, players = _funnel()
    opponents = [p for p in players if p.team == "away"]
    assert saturated(players[1].position, "home", opponents)
    assert not saturated(players[2].position, "home", opponents)

    def values() -> dict[str, float]:
        seed_streams(1)
        return {o.target.name: o.value for o in evaluate_options(holder, players, GOAL, None)
                if o.kind == "pass" and not o.lofted}
    after = values()
    saved = decision.SATURATED_EXTRA_LOSS_CARRY, decision.SATURATED_EXTRA_LOSS_PASS
    decision.SATURATED_EXTRA_LOSS_CARRY = decision.SATURATED_EXTRA_LOSS_PASS = 0.0
    try:
        before = values()
    finally:
        decision.SATURATED_EXTRA_LOSS_CARRY, decision.SATURATED_EXTRA_LOSS_PASS = saved
    assert after["N"] < before["N"]  # vers la foule : moins
    if "F" in after:  # ailier libre repéré à ce tirage (Vision) : sa valeur ne change pas
        assert after["F"] == pytest.approx(before["F"])


def test_holder_in_the_funnel_plays_less_into_the_crowd() -> None:
    """Scène : le porteur sert moins souvent le coéquipier pris dans la foule qu'avant le L43a (mesuré dans le même
    test, surcroît annulé ; 1 500 tirages : 844 -> 772) ; le renversement vers l'ailier libre ne baisse pas
    (210 -> 229)."""
    import v2engine.decision as decision
    holder, players = _funnel()

    def shares() -> tuple[int, int]:
        crowd = switch = 0
        for seed in range(1500):
            seed_streams(seed)
            action = choose_action(holder, players, GOAL, None)
            crowd += action.kind == "pass" and action.target.name == "N"
            switch += action.kind == "pass" and action.target.name == "F"
        return crowd, switch
    after = shares()
    saved = decision.SATURATED_EXTRA_LOSS_CARRY, decision.SATURATED_EXTRA_LOSS_PASS
    decision.SATURATED_EXTRA_LOSS_CARRY = decision.SATURATED_EXTRA_LOSS_PASS = 0.0
    try:
        before = shares()
    finally:
        decision.SATURATED_EXTRA_LOSS_CARRY, decision.SATURATED_EXTRA_LOSS_PASS = saved
    assert after[0] < before[0]
    assert after[1] >= before[1]
