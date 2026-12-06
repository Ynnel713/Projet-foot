"""Rôle de chaque joueur (ticket v2-realisme/02c) : un rôle par défaut par poste, un rôle dédié selon la colonne
« Catégorie » de la base, rôle écrit dans la trace, aucun effet sur le jeu. Rôles selon la formation et règle de
cohérence des latéraux (ticket v2-realisme/13h, lot L07)."""

from __future__ import annotations

import random

import pytest

from ligue1sim.clubs import load_clubs, list_championnats
from ligue1sim.lineup import pick_best_formation
from ligue1sim.season import CLUBS_PATH
from v2engine.match import simulate_match
from v2engine.roles import (_CATEGORY_ROLE, DEFAULT_ROLE, FULLBACK_POSTES, ROLES, STYLE_ROLE, _normalize,
                            defenders_in, role_of, team_roles, team_roles_from_styles)
from v2engine.style_joueur import player_style

_POSTES = ("GK", "DC", "LB", "RB", "MDC", "MC", "MOC", "AG", "AD", "SA", "BU", "ATT")


def test_every_poste_has_a_default_role_and_every_role_is_documented() -> None:
    assert all(DEFAULT_ROLE[p] in ROLES for p in _POSTES)
    assert set(_CATEGORY_ROLE.values()) <= set(ROLES)
    # aucun rôle orphelin ; les rôles des trois styles de central ne viennent que du style (v2-styles-joueurs/05)
    assert set(ROLES) == set(DEFAULT_ROLE.values()) | set(_CATEGORY_ROLE.values()) | set(STYLE_ROLE.values())
    assert all(ROLES.values())


def test_a_player_without_category_gets_the_standard_role_of_his_poste() -> None:
    assert [role_of(p) for p in _POSTES] == [DEFAULT_ROLE[p] for p in _POSTES]
    assert role_of("MC", None) == role_of("MC", "") == "milieu relayeur"


@pytest.mark.parametrize("poste,categorie,role", [
    ("MC", "box to box", "box to box"), ("MC", "mezzala", "mezzala"), ("MC", "Mezzala", "mezzala"),
    ("MDC", "milieu récupérateur", "récupérateur"), ("MDC", "regista", "regista"), ("MOC", "meneur", "meneur"),
    ("BU", "pivot", "pivot"), ("BU", "pivot ", "pivot"), ("BU", "buteur axial", "buteur axial"),
    ("BU", "second attaquant ", "second attaquant"), ("AG", "ailier inverse", "ailier intérieur"),
    ("RB", "piston", "piston"), ("LB", "lateral defensif", "latéral défensif"),
])
def test_a_category_gives_a_dedicated_role_whatever_the_case_accents_or_trailing_spaces(poste, categorie, role) -> None:
    assert role_of(poste, categorie) == role


def test_a_pivot_and_an_axial_striker_do_not_share_a_role() -> None:
    assert role_of("BU", "pivot") != role_of("BU", "buteur axial") != role_of("BU")


@pytest.mark.parametrize("poste,categorie", [("DC", "lateral defensif"), ("BU", "ailier inverse"), ("RB", "box to box"),
                                             ("GK", "pivot"), ("MC", "inconnue")])
def test_a_category_not_planned_for_the_poste_falls_back_to_the_default_role(poste, categorie) -> None:
    assert role_of(poste, categorie) == DEFAULT_ROLE[poste]


def test_an_unknown_poste_has_no_role_and_does_not_raise() -> None:
    assert role_of("XX", "pivot") == ""


# combinaisons (poste, catégorie) de la base assumées sans rôle dédié : rôle par défaut du poste
_ASSUMED_UNPLANNED = {("DC", "lateral defensif"), ("DC", "second attaquant"), ("BU", "ailier inverse"),
                      ("RB", "box to box"), ("MOC", "ailier inverse")}


def test_every_player_of_the_whole_base_gets_a_documented_role_and_no_real_category_is_missed() -> None:
    checked, unplanned = 0, set()
    for championnat in list_championnats(CLUBS_PATH):
        for club in load_clubs(CLUBS_PATH, championnat):
            for player in club.players:
                assert role_of(player.poste, player.categorie) in ROLES, (player.name, player.poste, player.categorie)
                key = (player.poste, _normalize(player.categorie))
                if key[1] and key not in _CATEGORY_ROLE:
                    unplanned.add(key)
                checked += 1
    assert checked > 4000
    assert unplanned <= _ASSUMED_UNPLANNED, unplanned - _ASSUMED_UNPLANNED  # le repli ne doit jamais être silencieux


def test_underscores_count_as_spaces() -> None:
    assert role_of("BU", "buteur_axial") == "buteur axial" and role_of("MC", "box_to_box") == "box to box"


def test_the_role_is_written_in_every_snapshot_of_the_trace() -> None:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    home, away = clubs[4], clubs[5]
    expected = {name: role for lineup in (pick_best_formation(home), pick_best_formation(away))  # ticket styles/02
                for name, role in team_roles_from_styles(
                    lineup.formation, [(p.name, p.poste, player_style(p).style) for p in lineup.players]).items()}
    random.seed(20260927)
    trace = simulate_match(home, away, duration_minutes=1.0, record_every=10)
    assert trace.ticks
    for tick in trace.ticks:
        assert {p.name: p.role for p in tick.players} == expected


# --- 13h : rôles selon la formation ---------------------------------------------------------------------------------

_COVER = {"latéral", "latéral défensif"}


def _players(*postes: str, categories: dict[int, str] | None = None) -> list[tuple[str, str, str | None]]:
    categories = categories or {}
    return [(f"j{i}", poste, categories.get(i)) for i, poste in enumerate(postes)]


def _covered_on_both_sides(formation: str, players: list[tuple[str, str, str | None]], roles: dict[str, str]) -> bool:
    """Au moins un rôle de couverture par côté : trois centraux (les excentrés couvrent) en défense à trois ; en défense
    à quatre, au plus un latéral piston et trois défenseurs qui restent (l'autre latéral ou un central dépanné sur le
    côté couvre, la ligne passe à trois avec ballon)."""
    postes = [p for _, p, _ in players]
    fullbacks = [roles[n] for n, p, _ in players if p in FULLBACK_POSTES]
    staying = postes.count("DC") + sum(r in _COVER for r in fullbacks)
    if defenders_in(formation, postes) in (3, 5):
        return staying >= 3
    return sum(r == "piston" for r in fullbacks) <= 1 and staying >= 3


def test_a_back_three_turns_its_fullbacks_into_wing_backs() -> None:
    players = _players("GK", "DC", "DC", "DC", "LB", "RB", "MC", "MDC", "AD", "AG", "BU")
    roles = team_roles("3-4-3", players)
    assert roles["j4"] == roles["j5"] == "piston"
    # ailiers : rôle par défaut du poste (l'ailier intérieur par défaut est au ticket L07b)
    assert roles["j8"] == roles["j9"] == "ailier de couloir"
    assert [roles[f"j{i}"] for i in (1, 2, 3, 6, 7, 10)] == [
        "défenseur central", "défenseur central", "défenseur central", "milieu relayeur", "sentinelle", "avant-centre"]
    # la catégorie de la base prime toujours
    prudent = team_roles("3-4-3", _players("GK", "DC", "DC", "DC", "LB", "RB", "AG",
                                           categories={4: "lateral defensif", 6: "meneur"}))
    assert prudent["j4"] == "latéral défensif" and prudent["j5"] == "piston" and prudent["j6"] == "meneur excentré"


def test_a_back_four_keeps_the_default_roles_of_the_postes() -> None:
    players = _players("GK", "LB", "DC", "DC", "RB", "MC", "MDC", "AD", "AG", "MOC", "BU")
    roles = team_roles("4-2-3-1", players)
    assert roles == {n: role_of(p, c) for n, p, c in players}
    assert roles["j1"] == roles["j4"] == "latéral" and roles["j7"] == roles["j8"] == "ailier de couloir"


def test_a_back_four_keeps_only_one_wing_back_on_the_side_whose_lane_is_free() -> None:
    # ailier intérieur à gauche (couloir libre), ailier de couloir à droite : le latéral gauche reste piston
    players = _players("GK", "LB", "DC", "DC", "RB", "MC", "MDC", "AD", "AG", "BU", "BU",
                       categories={1: "piston", 4: "piston", 8: "ailier inverse"})
    roles = team_roles("4-3-3 Attacking", players)
    assert roles["j1"] == "piston" and roles["j4"] == "latéral"
    # couloirs tenus des deux côtés : le premier de la composition garde le piston
    even = _players("GK", "RB", "DC", "DC", "LB", "AD", "AG", categories={1: "piston", 4: "piston"})
    roles = team_roles("4-4-2", even)
    assert roles["j1"] == "piston" and roles["j4"] == "latéral"
    # un seul piston : rien ne change
    single = _players("GK", "LB", "DC", "DC", "RB", categories={1: "piston"})
    assert team_roles("4-4-2", single)["j1"] == "piston"


def test_a_back_three_without_three_centre_backs_keeps_its_fullbacks() -> None:
    # composition par quotas (3-1-4-2 hors de l'onglet) : LB-DC-RB forment la ligne de trois
    players = _players("GK", "RB", "DC", "LB", "MDC", "MC", "MC", "MC", "MC", "BU", "AD")
    roles = team_roles("3-1-4-2", players)
    assert roles["j1"] == roles["j3"] == "latéral" and roles["j10"] == "ailier de couloir"


def test_the_formation_is_read_from_its_dashed_prefix_or_from_the_composition() -> None:
    assert defenders_in("3-4-2-1", []) == 3 and defenders_in("4-3-3 Attacking", []) == 4
    assert defenders_in("inconnue", ["GK", "DC", "DC", "DC", "MC"]) == 3
    assert defenders_in("", ["GK", "LB", "DC", "DC", "RB"]) == 4


def test_every_formation_of_the_base_gets_coherent_roles() -> None:
    from ligue1sim.coaches import preferred_formations
    from ligue1sim.lineup import FORMATIONS, formation_slots, parse_formation
    from ligue1sim.players import DEFENDER
    formations: dict[str, list[str]] = {f: [slot[0] for slot in slots] for f, slots in formation_slots().items()}
    for formation in set(preferred_formations().values()) | set(FORMATIONS):
        if formation not in formations:
            try:
                defenders = parse_formation(formation)[DEFENDER]
            except ValueError:
                continue
            centre_backs = 3 if defenders in (3, 5) else defenders - 2  # à trois, les latéraux sont les pistons
            formations[formation] = ["GK"] + ["DC"] * centre_backs + ["LB", "RB", "MC", "AG", "AD", "BU"]
    assert len(formations) >= 6
    for formation, postes in formations.items():
        for categories in ({}, {i: "piston" for i, p in enumerate(postes) if p in FULLBACK_POSTES}):
            players = _players(*postes, categories=categories)
            roles = team_roles(formation, players)
            assert all(role in ROLES for role in roles.values()), formation
            assert _covered_on_both_sides(formation, players, roles), (formation, roles)
            if defenders_in(formation, postes) in (3, 5) and postes.count("DC") >= 3:
                assert all(roles[n] == "piston" for n, p, _ in players if p in FULLBACK_POSTES), formation


def test_every_ligue_1_composition_gets_coherent_roles() -> None:
    back_three = 0
    for club in load_clubs(CLUBS_PATH, "Ligue 1"):
        lineup = pick_best_formation(club)
        players = [(p.name, p.poste, p.categorie) for p in lineup.players]
        roles = team_roles(lineup.formation, players)
        assert _covered_on_both_sides(lineup.formation, players, roles), (club.name, lineup.formation)
        from_styles = team_roles_from_styles(lineup.formation, [(p.name, p.poste, player_style(p).style)
                                                                for p in lineup.players])  # ticket styles/02
        assert _covered_on_both_sides(lineup.formation, players, from_styles), (club.name, lineup.formation)
        postes = [p for _, p, _ in players]
        if defenders_in(lineup.formation, postes) == 3 and postes.count("DC") >= 3:
            back_three += 1
            assert not any(roles[n] == "latéral" for n, p, _ in players if p in FULLBACK_POSTES), club.name
    assert back_three >= 1


# --- chantier v2-styles-joueurs, ticket 02 : rôle depuis le style calculé ---------------------------------------------

def test_a_style_gives_its_engine_role_and_a_default_like_style_lets_the_formation_choose() -> None:
    players = [("g", "GK", "gardien"), ("a", "LB", "latéral inversé"), ("b", "DC", "stoppeur"),
               ("c", "DC", "libéro relanceur"), ("d", "DC", "défenseur de zone"), ("e", "RB", "latéral défensif"),
               ("f", "MDC", "sentinelle"), ("h", "MC", "mezzala"), ("i", "MOC", "meneur de jeu"),
               ("j", "AG", "ailier inversé"), ("k", "BU", "renard des surfaces")]
    three = team_roles_from_styles("3-4-3", players)
    assert three["a"] == "piston" and three["e"] == "latéral défensif"  # défense à trois : le latéral « standard » monte
    four = team_roles_from_styles("4-3-3", [p for p in players if p[0] != "d"] + [("l", "RB", "piston")])
    # chaque style de central a son rôle (ticket v2-styles-joueurs/05)
    assert four["a"] == "latéral" and (four["b"], four["c"]) == ("stoppeur", "libéro relanceur")
    assert three["d"] == "défenseur de zone"
    assert (four["f"], four["h"], four["i"], four["j"], four["k"]) == (
        "sentinelle", "mezzala", "meneur", "ailier intérieur", "buteur axial")


def test_at_most_one_wing_back_from_styles_in_a_back_four() -> None:
    players = [("g", "GK", "gardien"), ("a", "LB", "piston"), ("b", "DC", "stoppeur"), ("c", "DC", "stoppeur"),
               ("d", "RB", "piston"), ("e", "AD", "ailier classique")]
    roles = team_roles_from_styles("4-4-2", players)
    assert sorted(roles[n] for n in ("a", "d")) == ["latéral", "piston"] and roles["a"] == "piston"


def test_every_style_role_is_documented() -> None:
    assert set(STYLE_ROLE.values()) <= set(ROLES)


def test_a_back_three_made_of_fullbacks_keeps_no_wing_back_even_by_style() -> None:
    """Le Mans en 3-1-4-2 (LB-DC-RB) : les latéraux y sont les défenseurs excentrés, jamais pistons."""
    players = [("g", "GK", "gardien"), ("a", "RB", "latéral défensif"), ("b", "DC", "stoppeur"), ("c", "LB", "piston")]
    roles = team_roles_from_styles("3-1-4-2", players)
    assert roles["c"] == "latéral" and roles["a"] == "latéral défensif"


def test_every_style_role_has_a_place_in_the_role_tables() -> None:
    """Réserve A4 de l'expert (ticket 02) : chaque rôle tiré d'un style a sa place avec et sans ballon."""
    from v2engine.bloc import ROLE_PLACE_WITH_BALL, ROLE_PLACE_WITHOUT_BALL
    for role in set(STYLE_ROLE.values()):
        assert role in ROLE_PLACE_WITH_BALL and role in ROLE_PLACE_WITHOUT_BALL, role


def test_only_a_style_that_plays_its_own_role_expresses_its_intensity() -> None:
    from v2engine.roles import style_plays_its_role
    assert style_plays_its_role("piston", "piston", "LB")
    assert not style_plays_its_role("latéral inversé", "latéral", "LB")  # rôle emprunté, par défaut du poste
    assert not style_plays_its_role("latéral inversé", "piston", "LB")  # piston par la formation (défense à trois)
    assert not style_plays_its_role("piston", "latéral", "RB")  # second piston d'une défense à quatre
    assert not style_plays_its_role("défenseur de zone", "défenseur central", "DC")
