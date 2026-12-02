"""Le moteur V2 joue une sélection nationale (ticket ecran-avant-match/02)."""

from __future__ import annotations

import random

import pytest
from fastapi import HTTPException

from api.routers.v2 import _find_club, club_lineup
from ligue1sim.nations import load_national_teams
from ligue1sim.season import CLUBS_PATH
from v2engine.match import simulate_match

FRANCE = "\U0001F1EB\U0001F1F7 France"
MAROC = "\U0001F1F2\U0001F1E6 Maroc"


def test_find_club_accepts_clubs_and_national_teams() -> None:
    assert _find_club("Paris Saint-Germain").name == "Paris Saint-Germain"
    france = _find_club(FRANCE)
    assert france in load_national_teams(CLUBS_PATH)
    assert all(p.club == FRANCE for p in france.players)


@pytest.mark.parametrize("name", ["Club inconnu", "France"])  # nom exact exigé, emoji drapeau compris
def test_find_club_unknown_name_is_404(name: str) -> None:
    with pytest.raises(HTTPException) as err:
        _find_club(name)
    assert err.value.status_code == 404


def test_lineup_of_a_national_team() -> None:
    lineup = club_lineup(MAROC)
    assert lineup.club == MAROC and lineup.known_kit
    assert len(lineup.starters) == 11 and (lineup.starters[0].number, lineup.starters[0].poste) == (1, "GK")
    assert [p.number for p in lineup.bench] == list(range(12, 12 + len(lineup.bench)))


def test_short_match_between_national_teams() -> None:
    """Quelques minutes de jeu entre deux sélections, de bout en bout (le match complet est mesuré au ticket)."""
    random.seed(20261202)
    trace = simulate_match(_find_club(FRANCE), _find_club(MAROC), duration_minutes=4.0)
    assert trace.ticks and trace.ticks[-1].minute >= 3
    assert {p.team for p in trace.ticks[0].players} == {"home", "away"}
    assert len(trace.ticks[0].players) == 22
