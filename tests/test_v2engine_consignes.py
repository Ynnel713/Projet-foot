"""Tests des consignes d'équipe V2 (ticket v2-realisme/13a, lot L01) : lecture des styles et de la note du coach,
structure neutre, cumul borné, tracée sans effet sur le jeu."""

from __future__ import annotations

import random

import pytest

from v2engine import consignes
from v2engine.consignes import LEVERS, NEUTRAL, STYLE_BOUNDS, STYLE_LEVERS, TeamInstructions, combine, team_instructions


def _levers(fiche: TeamInstructions) -> dict[str, float]:
    return {lever: getattr(fiche, lever) for lever in LEVERS}


def test_the_structure_is_neutral_until_the_style_tickets() -> None:
    # 13a ne change pas le jeu : aucune table d'écarts, et la V1 garde ses bornes
    assert STYLE_LEVERS == {}
    assert STYLE_BOUNDS == (0.85, 1.15)
    assert set(LEVERS) == {"block_height", "pressing", "width", "tempo", "direct_play", "projected_players"}
    fiche = combine(frozenset({"Pressing", "Offensif"}), 70.0)
    assert all(v == NEUTRAL for v in _levers(fiche).values())


def test_without_a_coach_the_instructions_are_neutral_and_have_no_note() -> None:
    fiche = team_instructions("Club inconnu de la base")
    assert fiche == TeamInstructions()
    assert fiche.styles == () and fiche.coach_note is None


def test_two_styles_add_up_and_are_capped() -> None:
    table = {"Pressing": {"pressing": 0.10, "block_height": 0.05}, "Offensif": {"pressing": 0.10, "width": -0.04}}
    fiche = combine(frozenset({"Pressing", "Offensif"}), None, table)
    assert fiche.pressing == pytest.approx(STYLE_BOUNDS[1])  # 1 + 0,20, ramené à 1,15
    assert fiche.block_height == pytest.approx(1.05)
    assert fiche.width == pytest.approx(0.96)
    assert fiche.tempo == NEUTRAL  # levier non touché
    low = combine(frozenset({"A", "B"}), None, {"A": {"tempo": -0.10}, "B": {"tempo": -0.10}})
    assert low.tempo == pytest.approx(STYLE_BOUNDS[0])
    # style absent de la table : sans effet ; ordre de lecture sans effet
    assert combine({"Inconnu"}, None, table) == TeamInstructions(styles=("Inconnu",))
    assert combine(("Offensif", "Pressing"), None, table) == combine(("Pressing", "Offensif"), None, table)


def test_the_coach_note_and_styles_are_read(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(consignes.coaches, "coach_styles", lambda club: frozenset({"Pressing", "Défensif"}))
    monkeypatch.setattr(consignes.coaches, "coach_note", lambda club: 82.0)
    fiche = team_instructions("LOSC Lille")
    assert fiche.styles == ("Défensif", "Pressing") and fiche.coach_note == 82.0
    assert all(v == NEUTRAL for v in _levers(fiche).values())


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
    # au moins un coach de Ligue 1 a des styles et une note : la lecture n'est pas vide partout
    assert any(coach_styles(c.name) for c in clubs) and any(coach_note(c.name) is not None for c in clubs)
