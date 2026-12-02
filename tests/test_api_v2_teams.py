"""Catalogue des équipes de l'écran avant-match (`GET /api/v2/teams`, ticket ecran-avant-match/01)."""

from __future__ import annotations

import time
import unicodedata
from collections import Counter

import pytest

from api.routers.v2 import TeamOut, list_teams, split_flag, team_catalog

CLUB_GROUPS = ["Angleterre", "France", "Belgique", "Italie", "Pays-Bas", "Espagne", "Portugal", "Allemagne",
               "Autres clubs"]
NATION_GROUPS = ["Europe", "Amérique du Sud", "Afrique", "Asie", "Amérique du Nord et centrale", "Océanie"]


@pytest.fixture(scope="module")
def teams() -> list[TeamOut]:
    return list_teams()


def test_schema_without_strength(teams) -> None:
    assert set(teams[0].model_dump()) == {"kind", "name", "display_name", "group", "subgroup", "color", "secondary",
                                          "known_kit", "flag_code"}
    assert all(t.color.startswith("#") and t.secondary.startswith("#") for t in teams)


def test_counts_214_clubs_and_91_nations(teams) -> None:
    kinds = Counter(t.kind for t in teams)
    assert kinds == {"club": 214, "nation": 91}
    assert len({t.name for t in teams}) == len(teams)  # identifiant unique


def test_club_groups_in_spec_order_with_expected_sizes(teams) -> None:
    clubs = [t for t in teams if t.kind == "club"]
    assert list(dict.fromkeys(t.group for t in clubs)) == CLUB_GROUPS
    assert Counter(t.group for t in clubs) == {"Angleterre": 44, "France": 18, "Belgique": 18, "Italie": 20,
                                               "Pays-Bas": 18, "Espagne": 20, "Portugal": 18, "Allemagne": 18,
                                               "Autres clubs": 40}
    england = [t.subgroup for t in clubs if t.group == "Angleterre"]
    assert england == ["Premier League"] * 20 + ["Championship"] * 24


def test_nation_groups_follow_confederations(teams) -> None:
    nations = [t for t in teams if t.kind == "nation"]
    assert list(dict.fromkeys(t.group for t in nations)) == NATION_GROUPS
    mapping = {(t.group, t.subgroup) for t in nations}
    assert mapping == {("Europe", "UEFA"), ("Amérique du Sud", "CONMEBOL"), ("Afrique", "CAF"), ("Asie", "AFC"),
                       ("Amérique du Nord et centrale", "CONCACAF"), ("Océanie", "OFC")}
    assert Counter(t.subgroup for t in nations) == {"UEFA": 41, "CAF": 20, "AFC": 12, "CONMEBOL": 9, "CONCACAF": 7,
                                                    "OFC": 2}
    by_name = {t.display_name: t for t in nations}
    assert by_name["Suriname"].group == "Amérique du Nord et centrale"  # onglet "Amérique", mais CONCACAF


def test_teams_sorted_by_display_name_ignoring_accents(teams) -> None:
    def key(text: str) -> str:
        return "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c)).casefold()

    for kind in ("club", "nation"):
        rows = [t for t in teams if t.kind == kind]
        for group in dict.fromkeys(t.group for t in rows):
            for sub in dict.fromkeys(t.subgroup for t in rows if t.group == group):
                names = [t.display_name for t in rows if (t.group, t.subgroup) == (group, sub)]
                assert names == sorted(names, key=key), (group, sub)


def test_no_display_name_starts_with_an_emoji(teams) -> None:
    for t in teams:
        assert t.display_name and unicodedata.category(t.display_name[0]).startswith(("L", "N")), t.display_name
    nations = [t for t in teams if t.kind == "nation"]
    assert all(t.flag_code for t in nations)
    assert all(t.flag_code is None for t in teams if t.kind == "club")
    assert all(t.known_kit for t in nations)
    assert sum(t.known_kit for t in teams if t.kind == "club") == 183


def test_split_flag() -> None:
    assert split_flag("\U0001F1EB\U0001F1F7 France") == ("fr", "France")
    england = "\U0001F3F4\U000E0067\U000E0062\U000E0065\U000E006E\U000E0067\U000E007F"
    assert split_flag(f"{england} Angleterre") == ("gb-eng", "Angleterre")
    assert split_flag("Real Madrid") == (None, "Real Madrid")
    assert split_flag("Paris Saint-Germain") == (None, "Paris Saint-Germain")


def test_cached_response_under_50_ms(teams) -> None:
    assert team_catalog.cache_info().currsize == 1
    start = time.perf_counter()
    list_teams()
    assert time.perf_counter() - start < 0.05
