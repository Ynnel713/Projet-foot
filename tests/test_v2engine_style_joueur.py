"""Style de joueur calculé depuis les attributs (chantier v2-styles-joueurs, ticket 01) : catalogue du propriétaire
(19 styles, qui est le joueur et non une consigne), calcul par profil relatif (points forts du joueur à son poste, pas
son niveau), toujours un style avec une intensité, table de référence figée, style tracé sans effet sur le jeu."""

from __future__ import annotations

import random

import pytest

from ligue1sim.clubs import load_clubs
from ligue1sim.lineup import pick_best_formation
from ligue1sim.season import CLUBS_PATH
from scripts.reference_styles import reference, render
from v2engine.match import simulate_match
from v2engine.roles import STYLE_ROLE, ROLES, team_roles_from_styles
from v2engine.style_joueur import (CATALOGUE, FAMILLE, INTENSITE_MAX, INTENSITE_MIN, PART_FAIBLESSE, SCORE_REPERES,
                                   TAILLE, StyleResult, _pese, attributs_de_famille, intensite_of, player_style,
                                   style_of)
from v2engine.style_reference import REFERENCE

# catalogue du propriétaire du 05/12/2026 : qui est le joueur, jamais une consigne d'équipe
STYLES_PAR_FAMILLE = {
    "gardiens": {"gardien"},
    "latéraux": {"latéral défensif", "piston", "latéral inversé"},
    "défenseurs centraux": {"stoppeur", "libéro relanceur", "défenseur de zone"},
    "milieux défensifs": {"sentinelle", "regista", "box to box"},
    "milieux centraux": {"box to box", "mezzala", "regista", "sentinelle", "meneur de jeu"},
    "milieux offensifs": {"meneur de jeu", "mezzala", "box to box"},
    "ailiers": {"ailier classique", "ailier inversé", "meneur excentré"},
    "attaquants": {"pivot", "faux neuf", "attaquant de profondeur", "renard des surfaces"},
}


def _moyen(famille: str, **ecarts: float) -> dict[str, float]:
    """Notes d'un joueur exactement moyen de sa famille, décalées de `ecarts` (en écarts-types) ; `Jumping_Reach`
    pour « Jumping Reach »."""
    notes = {a: m for a, (m, _) in REFERENCE[famille].items()}
    for nom, e in ecarts.items():
        a = nom.replace("_", " ")
        notes[a] = REFERENCE[famille][a][0] + e * REFERENCE[famille][a][1]
    return notes


def test_catalogue_is_the_owner_list_of_nineteen_styles_by_position() -> None:
    assert {f: {s.nom for s in ss} for f, ss in CATALOGUE.items()} == STYLES_PAR_FAMILLE
    assert len(set().union(*STYLES_PAR_FAMILLE.values())) == 19
    assert set(FAMILLE.values()) == set(CATALOGUE)


def test_every_weighted_attribute_is_in_the_reference_table() -> None:
    for famille in CATALOGUE:
        assert set(attributs_de_famille(famille)) <= set(REFERENCE[famille]), famille
        assert all(s > 0 for _, s in REFERENCE[famille].values())


def test_every_player_always_gets_a_style_of_his_position() -> None:
    """Décision du 05/12/2026 : « toujours un style » ; un profil plat le reçoit avec une intensité minimale."""
    for poste, famille in FAMILLE.items():
        r = style_of(poste, _moyen(famille) if famille != "gardiens" else {})
        assert r.style in STYLES_PAR_FAMILLE[famille]
        if famille != "gardiens":
            assert r.intensite == INTENSITE_MIN and r.raisons == ()


def test_goalkeepers_have_a_single_neutral_style() -> None:
    assert style_of("GK", {"Reflexes": 99}) == StyleResult("gardien", 0.0, 1.0, "", 0.0, ())


def test_intensity_follows_how_marked_the_strengths_are() -> None:
    """« si pas de point fort l'effet du style sera juste amoindri. Inversement si les points forts sont très marqués
    cela devra aussi se ressentir » (propriétaire, 05/12/2026)."""
    assert set(SCORE_REPERES) == set(CATALOGUE) - {"gardiens"}
    for famille, (bas, median, haut) in SCORE_REPERES.items():  # réserve A1 : mêmes repères dans chaque famille
        assert bas < median < haut
        assert intensite_of(famille, median) == pytest.approx(1.0)
        assert intensite_of(famille, bas) == pytest.approx(INTENSITE_MIN)
        assert intensite_of(famille, haut) == pytest.approx(INTENSITE_MAX)
        assert intensite_of(famille, -1.0) == INTENSITE_MIN and intensite_of(famille, 10.0) == INTENSITE_MAX
        scores = [bas - 0.1 + 0.01 * i for i in range(100)]
        assert [intensite_of(famille, s) for s in scores] == sorted(intensite_of(famille, s) for s in scores)
    leger = style_of("BU", _moyen("attaquants", Pace=0.5, Acceleration=0.5))
    net = style_of("BU", _moyen("attaquants", Pace=2.0, Acceleration=2.0, Off_the_Ball=1.5))
    assert leger.style == net.style == "attaquant de profondeur"
    assert INTENSITE_MIN < leger.intensite < 1.0 < net.intensite


@pytest.mark.parametrize("poste,ecarts,style", [
    ("BU", {"Taille": 2.0, "Strength": 1.5, "Heading": 1.0, "Pace": -1.5, "Acceleration": -1.5}, "pivot"),
    ("BU", {"Pace": 2.0, "Acceleration": 2.0, "Off_the_Ball": 1.5, "Strength": -1.0}, "attaquant de profondeur"),
    ("BU", {"Vision": 2.0, "Passing": 2.0, "Technique": 1.0, "Finishing": -1.0}, "faux neuf"),
    ("BU", {"Finishing": 2.0, "Anticipation": 2.0, "Composure": 1.0, "Work_Rate": -1.0}, "renard des surfaces"),
    ("RB", {"Pace": 1.0, "Crossing": 2.0, "Off_the_Ball": 2.0, "Stamina": 1.0, "Marking": -1.0}, "piston"),
    ("LB", {"Marking": 2.0, "Tackling": 2.0, "Positioning": 2.0, "Crossing": -1.5}, "latéral défensif"),
    ("DC", {"Strength": 2.0, "Aggression": 2.0, "Tackling": 1.0}, "stoppeur"),
    ("DC", {"Passing": 2.0, "Vision": 2.0, "Composure": 1.0, "Strength": -1.0}, "libéro relanceur"),
    ("DC", {"Positioning": 2.0, "Anticipation": 2.0, "Concentration": 1.0, "Aggression": -1.0}, "défenseur de zone"),
    ("MDC", {"Vision": 2.0, "Passing": 2.0, "Composure": 1.0, "Tackling": -1.0}, "regista"),
    ("MDC", {"Positioning": 2.0, "Tackling": 1.5, "Teamwork": 1.0, "Dribbling": -1.0}, "sentinelle"),
    ("MC", {"Stamina": 2.0, "Work_Rate": 2.0, "Off_the_Ball": 1.0, "Pace": 1.0}, "box to box"),
    ("MC", {"Dribbling": 2.0, "Off_the_Ball": 2.0, "Agility": 1.0, "Positioning": -1.0}, "mezzala"),
    ("MOC", {"Vision": 2.0, "Flair": 2.0, "Technique": 2.0, "Work_Rate": -1.0}, "meneur de jeu"),
    ("AD", {"Crossing": 2.0, "Pace": 1.5, "Finishing": -1.0}, "ailier classique"),
    ("AD", {"Finishing": 2.0, "Long_Shots": 1.5, "Crossing": -2.0}, "ailier inversé"),
    ("AG", {"Vision": 2.0, "Passing": 2.0, "Pace": -1.0}, "meneur excentré"),
])
def test_a_typical_profile_gets_its_style(poste, ecarts, style) -> None:
    r = style_of(poste, _moyen(FAMILLE[poste], **ecarts))
    assert r.style == style and r.raisons and r.intensite > 1.0


@pytest.mark.parametrize("poste,ecarts", [
    ("MDC", {"Dribbling": 2.0, "Off_the_Ball": 2.0, "Agility": 1.0}),  # pas de mezzala en MDC
    ("MOC", {"Positioning": 2.0, "Tackling": 1.5, "Teamwork": 1.0}),  # ni sentinelle ni regista en MOC
])
def test_midfield_styles_depend_on_the_position(poste, ecarts) -> None:
    """Décision du 05/12/2026 : MDC = sentinelle, regista, box to box ; MC = les cinq ; MOC = n°10, mezzala, box to
    box."""
    notes = _moyen("milieux centraux", **ecarts)  # le même joueur aligné ailleurs (notes hors famille ignorées)
    assert style_of("MC", notes).style in {"mezzala", "sentinelle"}
    assert style_of(poste, notes).style in STYLES_PAR_FAMILLE[FAMILLE[poste]]


def test_the_style_comes_from_strengths_not_level() -> None:
    """Remarque du propriétaire du 05/12/2026 : une note moyenne dans l'absolu, si c'est l'une des meilleures du
    joueur, est son atout. Monter toutes les notes d'un même écart ne change ni le style ni le score."""
    famille = "attaquants"
    base = _moyen(famille, Pace=1.0, Acceleration=1.0, Off_the_Ball=1.0)
    fort = {a: (v if a == TAILLE else v + 1.5 * REFERENCE[famille][a][1]) for a, v in base.items()}
    faible = {a: (v if a == TAILLE else v - 1.5 * REFERENCE[famille][a][1]) for a, v in base.items()}
    styles = [style_of("BU", n) for n in (base, fort, faible)]
    assert {s.style for s in styles} == {"attaquant de profondeur"}
    assert styles[0].score == pytest.approx(styles[1].score) == pytest.approx(styles[2].score)
    assert styles[0].intensite == pytest.approx(styles[1].intensite)


def test_height_is_not_recentred_on_the_player_level() -> None:
    """Un grand attaquant fort partout reste grand : la taille n'est pas un niveau (correction du 05/12/2026)."""
    notes = _moyen("attaquants", Taille=1.5)
    fort = {a: (v if a == TAILLE else v + 2.0 * REFERENCE["attaquants"][a][1]) for a, v in notes.items()}
    assert style_of("BU", fort).score == pytest.approx(style_of("BU", notes).score)


def test_a_small_striker_cannot_be_a_pivot_whatever_his_strength() -> None:
    """Remarque du propriétaire du 05/12/2026 : « Difficile d'être un pivot quand on mesure 1m68 ». La taille compte
    en entier (pas de demi-poids des faiblesses) et le pivot exige 1,80 m ; taille inconnue : pas de contrainte."""
    costaud = dict(Strength=2.5, Heading=2.5, Jumping_Reach=2.5, Balance=2.0, Pace=-1.5, Acceleration=-1.5)
    petit = _moyen("attaquants", **costaud)
    petit[TAILLE] = 168.0
    assert style_of("BU", petit).style != "pivot"
    sans_taille = {a: v for a, v in petit.items() if a != TAILLE}
    assert style_of("BU", sans_taille).style == "pivot"
    grand = dict(petit)
    grand[TAILLE] = 181.0
    assert style_of("BU", grand).style == "pivot"


@pytest.mark.parametrize("famille,poste_d,poste_g,style,ecarts", [
    ("latéraux", "RB", "LB", "latéral inversé", dict(Passing=2.0, Vision=2.0, Technique=1.0, Crossing=-1.5)),
    ("ailiers", "AD", "AG", "ailier inversé", dict(Finishing=2.0, Long_Shots=1.5, Crossing=-2.0)),
])
def test_an_inverted_style_needs_the_weak_foot_side_when_the_foot_is_known(famille, poste_d, poste_g, style,
                                                                            ecarts) -> None:
    """Remarque du propriétaire du 05/12/2026 : « un latéral inversé aura ce rôle seulement s'il joue du côté de son
    mauvais pied » ; du côté de son pied fort le style est fermé ; pied inconnu : profil seul."""
    notes = _moyen(famille, **ecarts)
    assert style_of(poste_d, notes, pied="G").style == style
    assert style_of(poste_g, notes, pied="D").style == style
    assert style_of(poste_d, notes).style == style  # pied inconnu : le profil suffit
    for poste, pied in ((poste_d, "D"), (poste_g, "G")):
        assert style_of(poste, notes, pied=pied).style != style


def test_a_weakness_never_makes_a_style() -> None:
    """Réserve A4 de l'expert (05/12/2026) : une faiblesse compte à moitié dans les deux sens ; être lent et peu
    porté vers l'avant ne fait pas un regista à lui seul."""
    assert _pese("Pace", -2.0) == pytest.approx(-2.0 * PART_FAIBLESSE)  # qu'elle porte le style ou l'écarte
    assert _pese("Pace", 2.0) == 2.0  # un point fort compte en entier
    assert _pese(TAILLE, -2.0) == -2.0  # la taille compte toujours en entier


def test_preferred_moves_and_strong_foot_confirm_a_style() -> None:
    notes = _moyen("ailiers", Finishing=0.5, Crossing=-0.5)
    sans = style_of("AD", notes)
    assert sans.style == "ailier inversé"
    assert style_of("AD", notes, pied="G").score > sans.score  # gaucher à droite : il repique
    assert style_of("AD", notes, gestes="Cuts Inside From Right Wing").score > sans.score


def test_missing_notes_and_unknown_poste_never_raise() -> None:
    vide = style_of("BU", {})
    assert vide.style in STYLES_PAR_FAMILLE["attaquants"] and vide.intensite == INTENSITE_MIN and vide.raisons == ()
    assert style_of("XX", {"Pace": 90}) == StyleResult("", 0.0, 0.0, "", 0.0, ())
    assert style_of("BU", {"Pace": 99}).style in STYLES_PAR_FAMILLE["attaquants"]


def test_style_is_deterministic_for_every_player_of_the_base() -> None:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    players = [p for c in clubs for p in c.players]
    first = [player_style(p) for p in players]
    assert first == [player_style(p) for p in players]
    assert all(r.style and INTENSITE_MIN <= r.intensite <= INTENSITE_MAX for r in first)


class _Fake:
    def __init__(self, poste: str, notes: dict[str, int], taille: int | None = None) -> None:
        self.poste, self.attributes, self.taille_fm, self.pied, self.preferred_moves = poste, notes, taille, None, None


def test_reference_table_is_a_mean_and_population_deviation_per_family() -> None:
    players = [_Fake("BU", {"Pace": 60, "Strength": 70}, 180), _Fake("BU", {"Pace": 80, "Strength": 50}, 190),
               _Fake("DC", {"Pace": 50}), _Fake("XX", {"Pace": 10})]
    table = reference(players)
    assert table["attaquants"]["Pace"] == (70.0, 10.0) and table["attaquants"][TAILLE] == (185.0, 5.0)
    assert "Pace" not in table["défenseurs centraux"]  # une seule note : pas d'écart-type
    assert "REFERENCE" in render(table, len(players))


def test_every_style_has_an_engine_role() -> None:
    """Ticket 02 : chaque style du catalogue donne un rôle documenté du moteur."""
    assert set(STYLE_ROLE) == set().union(*STYLES_PAR_FAMILLE.values())
    assert set(STYLE_ROLE.values()) <= set(ROLES)


def test_the_played_role_and_intensity_come_from_the_computed_style() -> None:
    """Ticket 02 : le rôle joué vient du style calculé (puis de la formation), l'intensité est portée par le joueur."""
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    home, away = clubs[4], clubs[5]
    lineups = (pick_best_formation(home), pick_best_formation(away))
    styles = {p.name: player_style(p, p.poste) for lu in lineups for p in lu.players}
    roles = {n: r for lu in lineups for n, r in team_roles_from_styles(
        lu.formation, [(p.name, p.poste, styles[p.name].style) for p in lu.players]).items()}
    random.seed(20260927)
    trace = simulate_match(home, away, duration_minutes=1.0, record_every=10)
    assert trace.player_styles == {n: r.style for n, r in styles.items()}
    assert len(trace.player_styles) == 22 and all(trace.player_styles.values())
    for tick in trace.ticks:
        assert {p.name: p.role for p in tick.players} == roles


def test_style_intensity_scales_the_role_place_offsets() -> None:
    """Ticket 02 : facteur 0,625 au minimum d'intensité, 1 à la médiane, 1,5 au maximum ; un joueur médian garde la
    place de son rôle d'avant le ticket."""
    from v2engine.bloc import ROLE_PLACE_WITH_BALL, style_expression, with_ball_place
    from v2engine.geometry import Vec2
    from v2engine.movement import PlayerState

    def piston(intensite: float) -> PlayerState:
        start = Vec2(40.0, 10.0)
        return PlayerState("p", "home", "LB", start, Vec2(0.0, 0.0), 70, 70, 70, start, role="piston",
                           style_intensity=intensite)

    assert [style_expression(piston(i)) for i in (INTENSITE_MIN, 1.0, INTENSITE_MAX)] == [0.625, 1.0, 1.5]
    ahead = ROLE_PLACE_WITH_BALL["piston"][0]
    assert with_ball_place(piston(1.0)).x == pytest.approx(40.0 + ahead)
    assert with_ball_place(piston(INTENSITE_MAX)).x == pytest.approx(40.0 + 1.5 * ahead)
    assert with_ball_place(piston(INTENSITE_MIN)).x == pytest.approx(40.0 + 0.625 * ahead)


def test_step_keeps_the_style_intensity() -> None:
    """Réserve A1 de l'expert (ticket 02) : `movement.step` recopie l'intensité du style d'un pas à l'autre."""
    from v2engine.geometry import Vec2
    from v2engine.movement import PlayerState, step
    start = Vec2(40.0, 10.0)
    state = PlayerState("p", "home", "LB", start, Vec2(0.0, 0.0), 70, 70, 70, start, role="piston",
                        style_intensity=1.7)
    for _ in range(5):
        state = step(state, 0.1, Vec2(60.0, 10.0), 0.0)
    assert state.style_intensity == 1.7 and state.role == "piston"


def test_the_style_intensity_lasts_the_whole_match() -> None:
    """Réserve A1 de l'expert (ticket 02) : les joueurs gardent l'intensité de leur style après la mi-temps."""
    from v2engine import match as match_module
    from v2engine.roles import style_plays_its_role
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    home, away = clubs[4], clubs[5]
    lineups = (pick_best_formation(home), pick_best_formation(away))
    seen: list[dict[str, float]] = []
    original = match_module._step_player

    def spy(*args, **kwargs):
        out = original(*args, **kwargs)
        seen.append({p.name: p.style_intensity for p in (out if isinstance(out, list) else [out])
                     if hasattr(p, "style_intensity")})
        return out

    match_module._step_player = spy
    try:
        random.seed(20260927)
        simulate_match(home, away, duration_minutes=2.0, record_every=10)
    finally:
        match_module._step_player = original
    expected = {}
    for lu in lineups:
        styles = {p.name: player_style(p, p.poste) for p in lu.players}
        roles = team_roles_from_styles(lu.formation, [(p.name, p.poste, styles[p.name].style) for p in lu.players])
        for p in lu.players:
            s = styles[p.name]
            expected[p.name] = s.intensite if style_plays_its_role(s.style, roles[p.name], p.poste) else 1.0
    assert any(v != 1.0 for v in expected.values())
    last = {}
    for d in seen:
        last.update(d)
    assert last and all(last[n] == pytest.approx(expected[n]) for n in last)
