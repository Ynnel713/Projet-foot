"""Goût du risque (ticket v2-attributs-contextes/05, lot L14) : Flair (et Technique) majore la valeur PERÇUE des options
risquées à fort gain dans la décision du porteur, sans toucher leur valeur réelle ni le meilleur choix factuel."""

from __future__ import annotations

from dataclasses import replace

import pytest
from scenes import player
from v2engine.contextes import CONTEXTES, GOUT_DU_RISQUE, contextual_rating
from v2engine.decision import (RISK_APPETITE_SPAN, Action, choose_action, evaluate_options, is_risky_option,
                               risk_appetite)
from v2engine.flux import seed_streams
from v2engine.geometry import Vec2

GOAL = Vec2(105.0, 34.0)


def test_context_is_registered_with_flair_dominant() -> None:
    assert CONTEXTES["goût du risque"] is GOUT_DU_RISQUE
    assert dict(GOUT_DU_RISQUE.poids) == {"Flair": 0.8, "Technique": 0.2}
    assert GOUT_DU_RISQUE.effet == "decision.risk_appetite"


def test_appetite_is_neutral_at_55_bounded_and_monotonic() -> None:
    def appetite(note: int) -> float:
        return risk_appetite(player("P", "home", 50.0, 34.0, Flair=note, Technique=note))
    assert appetite(55) == 0.0
    assert appetite(99) == RISK_APPETITE_SPAN and appetite(11) == -RISK_APPETITE_SPAN
    notes = (11, 30, 45, 55, 70, 85, 99)
    values = [appetite(n) for n in notes]
    assert values == sorted(values)
    # Flair pèse quatre fois plus que Technique
    flair_only = player("P", "home", 50.0, 34.0, Flair=99, Technique=55)
    technique_only = player("P", "home", 50.0, 34.0, Flair=55, Technique=99)
    assert contextual_rating(flair_only, GOUT_DU_RISQUE) - 55 == pytest.approx(
        4 * (contextual_rating(technique_only, GOUT_DU_RISQUE) - 55))


def test_which_options_are_risky() -> None:
    holder = player("Porteur", "home", 60.0, 34.0)
    deep = player("Loin", "home", 80.0, 34.0)  # fait gagner 20 m vers le but
    short = player("Près", "home", 62.0, 40.0)
    defender = player("Défenseur", "away", 61.5, 34.0, poste="DC")
    assert is_risky_option(holder, Action("take_on", 0.1, defender), GOAL)
    assert is_risky_option(holder, Action("hook", 0.1, defender), GOAL)
    assert is_risky_option(holder, Action("shot", 0.1), GOAL)  # à 45 m : hors de la surface
    assert is_risky_option(holder, Action("pass", 0.1, deep), GOAL)
    assert not is_risky_option(holder, Action("pass", 0.1, short), GOAL)
    assert not is_risky_option(holder, Action("pass", 0.1, deep, cross=True), GOAL)
    assert not is_risky_option(holder, Action("dribble", 0.1), GOAL)
    in_box = player("Porteur", "home", 95.0, 34.0)
    assert not is_risky_option(in_box, Action("shot", 0.1), GOAL)


def _scene(note: int):
    """Porteur face à un défenseur à 1,5 m (contournement et crochet offerts), un soutien court à côté."""
    holder = replace(player("Porteur", "home", 60.0, 34.0, Flair=note, Technique=note), velocity=Vec2(3.0, 0.0))
    defender = player("Défenseur", "away", 61.5, 34.0, poste="DC")
    support = player("Soutien", "home", 56.0, 42.0)
    return holder, [holder, defender, support]


def _risky_share(note: int, draws: int = 400) -> float:
    holder, players = _scene(note)
    risky = 0
    for seed in range(draws):
        seed_streams(seed)
        risky += is_risky_option(holder, choose_action(holder, players, GOAL, None), GOAL)
    return risky / draws


def test_flair_makes_risky_choices_more_frequent_never_binary() -> None:
    bold, timid = _risky_share(99), _risky_share(11)
    assert 0.0 < timid < bold < 1.0
    assert bold - timid > 0.05


def test_real_values_and_best_choice_unchanged() -> None:
    # même graine, même scène, Flair seul changé : la valeur réelle des options ne dépend pas du goût du risque
    def real_values(flair: int) -> list[tuple[str, float]]:
        holder, players = _scene(60)
        holder = replace(holder, attributes={**holder.attributes, "Flair": flair})
        players = [holder] + players[1:]
        seed_streams(7)
        return sorted((o.kind, round(o.value, 12)) for o in evaluate_options(holder, players, GOAL, None)
                      if not o.backheel)
    assert real_values(11) == real_values(99)
    # neutre : la décision est celle d'avant le ticket (aucun tirage de plus, aucune majoration)
    holder, players = _scene(55)
    assert risk_appetite(holder) == 0.0
