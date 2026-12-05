"""Tests des consignes d'équipe V2 : lecture des styles et de la note du coach (ticket v2-realisme/13a, lot L01) ;
répartition par phase, budget et arbitrage des couples contradictoires (ticket v2-realisme/13j, lot L07). Structure
neutre, tracée sans effet sur le jeu."""

from __future__ import annotations

import random

import pytest

from v2engine import consignes
from v2engine.consignes import (CONTRE_ATTAQUE, DEFENSE_PLACEE, DEFENSIF, ESPACE_DEVANT, FULLBACKS_FREE, LEVERS,
                                NEUTRAL, OFFENSIF, PHASE_BUDGET, PHASES, POSSESSION, POSSESSION_STYLE, PRESS_TRIGGERS,
                                PRESSING, STYLE_BOUNDS, STYLE_LEVERS, STYLE_PHASES, TRANSITION_DEFENSIVE,
                                TRANSITION_OFFENSIVE, ZONE_DECLENCHEUR, PhaseInstructions, TeamInstructions, combine,
                                team_instructions)

# table d'écarts de test, au budget maximal sur le levier le plus marqué de chaque style (les vraies valeurs arrivent
# avec les tickets des styles, 13b à 13f)
TABLE = {
    PRESSING: {"block_height": 0.15, "pressing": 0.15},
    DEFENSIF: {"block_height": -0.15, "pressing": -0.10, "direct_play": 0.05, "projected_players": -0.15},
    OFFENSIF: {"width": 0.10, "tempo": 0.10, "direct_play": 0.10, "projected_players": 0.15},
    CONTRE_ATTAQUE: {"width": 0.05, "tempo": 0.15, "direct_play": 0.15, "projected_players": 0.10},
    POSSESSION_STYLE: {"width": 0.10, "tempo": -0.15, "direct_play": -0.15, "projected_players": -0.05,
                       "pressing": 0.10},
}


def _levers(phase: PhaseInstructions) -> dict[str, float]:
    return {lever: getattr(phase, lever) for lever in LEVERS}


def _offset(phase: PhaseInstructions, lever: str) -> float:
    return abs(getattr(phase, lever) - NEUTRAL)


def test_the_structure_is_neutral_until_the_style_tickets() -> None:
    # 13a et 13j ne changent pas le jeu : aucune table d'écarts, et la V1 garde ses bornes
    assert STYLE_LEVERS == {}
    assert STYLE_BOUNDS == pytest.approx((0.85, 1.15)) and PHASE_BUDGET == 0.15
    assert set(LEVERS) == {"block_height", "pressing", "width", "tempo", "direct_play", "projected_players"}
    fiche = combine(frozenset({"Pressing", "Offensif"}), 70.0)
    assert [p.phase for p in fiche.phases] == list(PHASES)
    assert all(v == NEUTRAL for p in fiche.phases for v in _levers(p).values())
    assert all(not p.conditional for p in fiche.phases)


def test_without_a_coach_the_instructions_are_neutral_and_have_no_note() -> None:
    fiche = team_instructions("Club inconnu de la base")
    assert fiche == TeamInstructions()
    assert fiche.styles == () and fiche.coach_note is None
    for phase in fiche.phases:
        assert phase.styles == () and phase.fullbacks_projected == FULLBACKS_FREE and phase.press_triggers == ()


def test_each_style_acts_only_in_its_phases() -> None:
    fiche = combine(frozenset(TABLE), None, TABLE)
    assert fiche.phase(POSSESSION).styles == (CONTRE_ATTAQUE, DEFENSIF, OFFENSIF, POSSESSION_STYLE)
    assert fiche.phase(TRANSITION_OFFENSIVE).styles == (CONTRE_ATTAQUE, POSSESSION_STYLE)
    assert fiche.phase(DEFENSE_PLACEE).styles == (DEFENSIF, PRESSING)
    assert fiche.phase(TRANSITION_DEFENSIVE).styles == (DEFENSIF, POSSESSION_STYLE, PRESSING)
    # avec ballon, un style ne touche pas au bloc ; sans ballon, pas au jeu direct
    offensif = combine({OFFENSIF}, None, TABLE)
    assert offensif.phase(DEFENSE_PLACEE) == PhaseInstructions(phase=DEFENSE_PLACEE)
    assert offensif.phase(POSSESSION).width == pytest.approx(1.10)
    pressing = combine({PRESSING}, None, TABLE)
    assert pressing.phase(POSSESSION) == PhaseInstructions(phase=POSSESSION)
    assert pressing.phase(DEFENSE_PLACEE).block_height == pytest.approx(1.15)
    # chaque style de la base a une ligne dans la table phase × style
    from ligue1sim.coaches import STYLE_COLUMNS
    assert set(STYLE_PHASES) == set(STYLE_COLUMNS)


def test_no_coach_of_the_base_exceeds_the_budget_in_any_phase() -> None:
    from ligue1sim.coaches import coaches
    base = coaches()
    assert len(base) >= 268
    low, high = STYLE_BOUNDS
    checked = 0
    for coach in base.values():
        fiche = combine(coach.styles, coach.note, TABLE)
        singles = [combine({s}, None, TABLE) for s in coach.styles]
        for phase in fiche.phases:
            for lever, value in _levers(phase).items():
                assert low - 1e-12 <= value <= high + 1e-12
                # un coach à plusieurs croix n'est jamais plus extrême que le plus extrême de ses styles
                most = max((_offset(single.phase(phase.phase), lever) for single in singles), default=0.0)
                assert abs(value - NEUTRAL) <= most + 1e-12
            for cond in phase.conditional:
                assert low - 1e-12 <= cond.value <= high + 1e-12
            checked += 1
    assert checked == 4 * len(base)


def test_more_styles_never_make_a_coach_more_extreme_on_the_shared_levers() -> None:
    two = combine({PRESSING, OFFENSIF}, None, TABLE)
    four = combine({PRESSING, OFFENSIF, POSSESSION_STYLE, CONTRE_ATTAQUE}, None, TABLE)
    shared = [(phase, lever) for phase in PHASES for lever in LEVERS if _offset(two.phase(phase), lever) > 0.0]
    assert len(shared) == 8  # pressing et bloc en défense placée et en transition défensive ; 4 leviers avec ballon
    for phase, lever in shared:
        assert _offset(four.phase(phase), lever) <= _offset(two.phase(phase), lever) + 1e-12
    # avec ballon, l'Offensif est dilué par les deux autres styles du jeu avec ballon
    assert two.phase(POSSESSION).width == pytest.approx(1.10)
    assert four.phase(POSSESSION).width < two.phase(POSSESSION).width


def test_defensive_and_pressing_give_a_mid_low_block_that_presses_from_a_trigger_zone() -> None:
    both = combine({DEFENSIF, PRESSING}, None, TABLE).phase(DEFENSE_PLACEE)
    defensive = combine({DEFENSIF}, None, TABLE).phase(DEFENSE_PLACEE)
    pressing = combine({PRESSING}, None, TABLE).phase(DEFENSE_PLACEE)
    assert defensive.block_height < both.block_height < pressing.block_height
    assert both.block_height != NEUTRAL  # jamais une annulation à zéro
    assert both.block_height == pytest.approx(1.0 - 0.5 * 0.15)  # bloc médian-bas : moitié du Défensif
    assert both.press_triggers == PRESS_TRIGGERS and defensive.press_triggers == pressing.press_triggers == ()
    zone = {c.lever: c.value for c in both.conditional if c.condition == ZONE_DECLENCHEUR}
    assert zone == pytest.approx({"block_height": 1.075, "pressing": 1.075})
    # la transition défensive suit le même arbitrage
    assert combine({DEFENSIF, PRESSING}, None, TABLE).phase(TRANSITION_DEFENSIVE).press_triggers == PRESS_TRIGGERS


def test_a_third_style_does_not_cancel_a_contradictory_couple() -> None:
    # réserve A2 de l'expert : Défensif + Pressing (couple, moitié de -0,10) et Possession (moitié de +0,10) sur le
    # pressing de la transition défensive ; le couple compte pour ses deux styles : (2 x -0,05 + 0,05) / 3
    trio = combine({DEFENSIF, PRESSING, POSSESSION_STYLE}, None, TABLE).phase(TRANSITION_DEFENSIVE)
    assert trio.pressing != NEUTRAL
    assert trio.pressing == pytest.approx(1.0 - 0.05 / 3)


def test_defensive_and_offensive_project_one_fullback_at_a_time() -> None:
    def fullbacks(styles: set[str]) -> int:
        return combine(styles, None, TABLE).phase(POSSESSION).fullbacks_projected
    assert fullbacks({DEFENSIF}) == 0 < fullbacks({DEFENSIF, OFFENSIF}) == 1 < fullbacks({OFFENSIF}) == FULLBACKS_FREE
    assert fullbacks(set()) == FULLBACKS_FREE
    # sans ballon, l'Offensif n'agit pas : le bloc reste celui du Défensif seul
    assert combine({DEFENSIF, OFFENSIF}, None, TABLE).phase(DEFENSE_PLACEE) == \
        combine({DEFENSIF}, None, TABLE).phase(DEFENSE_PLACEE)
    both = combine({DEFENSIF, OFFENSIF}, None, TABLE).phase(POSSESSION)
    assert both.projected_players == pytest.approx(1.0 + 0.5 * 0.15)  # projection conservée, à moitié


def test_possession_counter_presses_less_than_pressing_without_touching_the_block() -> None:
    possession = combine({POSSESSION_STYLE}, None, TABLE).phase(TRANSITION_DEFENSIVE)
    pressing = combine({PRESSING}, None, TABLE).phase(TRANSITION_DEFENSIVE)
    assert NEUTRAL < possession.pressing < pressing.pressing
    assert possession.block_height == NEUTRAL
    assert combine({POSSESSION_STYLE}, None, TABLE).phase(DEFENSE_PLACEE).pressing == NEUTRAL


def test_counter_attack_and_possession_choose_according_to_space() -> None:
    both = combine({CONTRE_ATTAQUE, POSSESSION_STYLE}, None, TABLE)
    for phase in (POSSESSION, TRANSITION_OFFENSIVE):
        p = both.phase(phase)
        assert p.direct_play == pytest.approx(1.0 - 0.5 * 0.15)  # par défaut, la Possession, à moitié
        space = {c.lever: c.value for c in p.conditional if c.condition == ESPACE_DEVANT}
        assert space["direct_play"] == pytest.approx(1.0 + 0.5 * 0.15)  # espace devant : la contre-attaque, à moitié
        assert space["tempo"] == pytest.approx(1.0 + 0.5 * 0.15)
    # leviers de même signe : pas de couple, la moyenne
    assert both.phase(POSSESSION).width == pytest.approx(1.075)


def test_the_order_of_reading_does_not_matter_and_unknown_styles_have_no_effect() -> None:
    assert combine((OFFENSIF, PRESSING), None, TABLE) == combine((PRESSING, OFFENSIF), None, TABLE)
    unknown = combine({"Inconnu"}, None, TABLE)
    assert unknown.styles == ("Inconnu",) and unknown.phases == TeamInstructions().phases


def test_the_coach_note_and_styles_are_read(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(consignes.coaches, "coach_styles", lambda club: frozenset({"Pressing", "Défensif"}))
    monkeypatch.setattr(consignes.coaches, "coach_note", lambda club: 82.0)
    fiche = team_instructions("LOSC Lille")
    assert fiche.styles == ("Défensif", "Pressing") and fiche.coach_note == 82.0
    assert all(v == NEUTRAL for p in fiche.phases for v in _levers(p).values())
    # sans table d'écarts, l'arbitrage du couple reste tracé : zone déclencheur, aucun latéral projeté en Défensif
    assert fiche.phase(DEFENSE_PLACEE).press_triggers == PRESS_TRIGGERS
    assert fiche.phase(POSSESSION).fullbacks_projected == 0


def test_the_instructions_are_traced_per_team_without_changing_the_match() -> None:
    from ligue1sim.clubs import load_clubs
    from ligue1sim.coaches import coach_note, coach_styles
    from ligue1sim.season import CLUBS_PATH
    from v2engine.match import simulate_match
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(20261204)
    trace = simulate_match(clubs[0], clubs[1], duration_minutes=0.5)
    assert set(trace.instructions) == {"home", "away"}
    for side, club in (("home", clubs[0]), ("away", clubs[1])):
        fiche = trace.instructions[side]
        assert fiche.styles == tuple(sorted(coach_styles(club.name)))
        assert fiche.coach_note == coach_note(club.name)
        assert [p.phase for p in fiche.phases] == list(PHASES)
    # au moins un coach de Ligue 1 a des styles et une note : la lecture n'est pas vide partout
    assert any(coach_styles(c.name) for c in clubs) and any(coach_note(c.name) is not None for c in clubs)
