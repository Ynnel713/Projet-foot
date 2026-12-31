import numpy as np
import pytest

from ligue1sim import coaches
from ligue1sim.clubs import Club
from ligue1sim.events import AvailabilityTracker
from ligue1sim.lineup import bench, select_best_xi
from ligue1sim.players import Player
from ligue1sim.schedule import Journee, Match
from ligue1sim.simulation import (
    HOME_ADVANTAGE,
    LEAGUE_AVG_GOALS,
    FormTracker,
    LeagueContext,
    _COACH_MODIFIER_BOUNDS,
    _attack_strength,
    _bench_modifier,
    _coach_modifier,
    _defense_strength,
    _draw_score,
    _expected_goals,
    _form_modifier,
    _mid_modifier,
    _process_form_signal,
    _style_attack_modifier,
    _style_defense_modifier,
    simulate_journee,
    simulate_match,
)


def _player(poste: str, note: float, name: str) -> Player:
    return Player(
        prenom=name,
        nom="",
        nationalite="France",
        age=25,
        poste=poste,
        note=note,
        club="Test FC",
        championnat="TEST",
    )


def _squad(club_name: str, note: float = 70.0) -> list[Player]:
    squad = [_player("GK", note, f"{club_name}_gk{i}") for i in range(2)]
    squad += [_player("DC", note, f"{club_name}_cb{i}") for i in range(4)]
    squad += [_player("LB", note, f"{club_name}_lb{i}") for i in range(2)]
    squad += [_player("RB", note, f"{club_name}_rb{i}") for i in range(2)]
    squad += [_player("MC", note, f"{club_name}_cm{i}") for i in range(4)]
    squad += [_player("MOC", note, f"{club_name}_am{i}") for i in range(2)]
    squad += [_player("AG", note, f"{club_name}_lw{i}") for i in range(2)]
    squad += [_player("AD", note, f"{club_name}_rw{i}") for i in range(2)]
    squad += [_player("BU", note, f"{club_name}_cf{i}") for i in range(4)]
    return squad


def test_simulate_match_without_rosters_produces_no_events():
    home, away = Club(name="A"), Club(name="B")
    context = LeagueContext.from_clubs([home, away])

    home_goals, away_goals, events = simulate_match(home, away, context)

    assert isinstance(home_goals, int) and isinstance(away_goals, int)
    assert events is None


def test_simulate_match_with_rosters_produces_events():
    home = Club(name="Home FC", players=_squad("home"))
    away = Club(name="Away FC", players=_squad("away"))
    context = LeagueContext.from_clubs([home, away])

    _, _, events = simulate_match(home, away, context)

    assert events is not None
    assert len(events.home_lineup) >= 11
    assert len(events.away_lineup) >= 11


def test_league_context_from_clubs_uses_player_based_strength():
    strong = Club(name="Strong FC", players=_squad("strong"))  # notes à 70
    weak_players = [
        Player(
            prenom=p.prenom, nom=p.nom, nationalite=p.nationalite, age=p.age,
            poste=p.poste, note=30.0, club="Weak FC", championnat="TEST",
        )
        for p in _squad("weak")
    ]
    weak = Club(name="Weak FC", players=weak_players)

    context = LeagueContext.from_clubs([strong, weak])

    assert 30.0 < context.avg_rating < 70.0


def test_suspended_player_is_excluded_from_the_next_journee_lineup():
    home = Club(name="Home FC", players=_squad("home"))
    away = Club(name="Away FC", players=_squad("away"))
    context = LeagueContext.from_clubs([home, away])
    clubs_by_name = {"Home FC": home, "Away FC": away}
    suspensions = AvailabilityTracker()

    # Journée 1 : simulée jusqu'à obtenir un rouge direct pour tester la
    # persistance, sinon on force artificiellement une suspension comme le
    # ferait le moteur -- ici on force directement pour un test déterministe.
    suspensions.apply_new_ban("Home FC", "home_cb0", 1)

    journee2 = Journee(2, [Match("Home FC", "Away FC")])
    simulate_journee(journee2, clubs_by_name, context, suspensions=suspensions)

    assert journee2.matches[0].events is not None
    names_in_lineup = {s.player_name for s in journee2.matches[0].events.home_lineup}
    assert "home_cb0" not in names_in_lineup


def test_suspension_persists_across_two_sequential_journees_sharing_a_tracker():
    home = Club(name="Home FC", players=_squad("home"))
    away = Club(name="Away FC", players=_squad("away"))
    context = LeagueContext.from_clubs([home, away])
    clubs_by_name = {"Home FC": home, "Away FC": away}
    suspensions = AvailabilityTracker()
    suspensions.apply_new_ban("Home FC", "home_cb0", 2)

    j1 = Journee(1, [Match("Home FC", "Away FC")])
    simulate_journee(j1, clubs_by_name, context, suspensions=suspensions)
    assert "home_cb0" not in {s.player_name for s in j1.matches[0].events.home_lineup}
    assert "home_cb0" in suspensions.unavailable_players("Home FC")  # encore 1 match à purger

    j2 = Journee(2, [Match("Home FC", "Away FC")])
    simulate_journee(j2, clubs_by_name, context, suspensions=suspensions)
    assert "home_cb0" not in {s.player_name for s in j2.matches[0].events.home_lineup}
    assert "home_cb0" not in suspensions.unavailable_players("Home FC")  # purgée


class TestSectorStrengths:
    def test_mid_modifier_boosts_a_squad_with_an_above_average_midfield(self):
        players = [_player("GK", 70.0, "gk0")]
        players += [_player("DC", 70.0, f"cb{i}") for i in range(2)]
        players += [_player("LB", 70.0, "lb0")]
        players += [_player("RB", 70.0, "rb0")]
        players += [_player("MC", 90.0, f"cm{i}") for i in range(2)]  # milieu nettement au-dessus du reste
        players += [_player("AG", 70.0, "lw0")]
        players += [_player("AD", 70.0, "rw0")]
        players += [_player("BU", 70.0, f"cf{i}") for i in range(2)]
        club = Club(name="Test FC", players=players)

        lineup = select_best_xi(club, "4-4-2")

        assert lineup.mid_rating > lineup.rating
        assert _mid_modifier(lineup) > 1.0

    def test_mid_modifier_penalizes_a_squad_with_a_below_average_midfield(self):
        players = [_player("GK", 90.0, "gk0")]
        players += [_player("DC", 90.0, f"cb{i}") for i in range(2)]
        players += [_player("LB", 90.0, "lb0")]
        players += [_player("RB", 90.0, "rb0")]
        players += [_player("MC", 60.0, f"cm{i}") for i in range(2)]  # milieu nettement en-dessous du reste
        players += [_player("AG", 90.0, "lw0")]
        players += [_player("AD", 90.0, "rw0")]
        players += [_player("BU", 90.0, f"cf{i}") for i in range(2)]
        club = Club(name="Test FC", players=players)

        lineup = select_best_xi(club, "4-4-2")

        assert lineup.mid_rating < lineup.rating
        assert _mid_modifier(lineup) < 1.0

    def test_attack_and_defense_strength_use_the_right_sectors_not_the_flat_average(self):
        players = [_player("GK", 50.0, "gk0")]
        players += [_player("DC", 50.0, f"cb{i}") for i in range(2)]
        players += [_player("LB", 50.0, "lb0")]
        players += [_player("RB", 50.0, "rb0")]
        players += [_player("MC", 50.0, f"cm{i}") for i in range(2)]
        players += [_player("AG", 95.0, "lw0")]
        players += [_player("AD", 95.0, "rw0")]
        players += [_player("BU", 95.0, f"cf{i}") for i in range(2)]
        club = Club(name="Test FC", players=players)

        lineup = select_best_xi(club, "4-4-2")
        flat_average = lineup.rating  # ~66 : ni la force d'attaque, ni la défensive ne doivent s'en approcher

        # Attaque forte (95) mais défense/gardien faibles (50) : la force
        # d'attaque doit refléter les attaquants, pas la moyenne plate.
        assert _attack_strength(lineup) > flat_average + 15
        assert _defense_strength(lineup) < flat_average - 15


class TestExpectedGoalsRatioModel:
    """Le modèle ratio attaque/défense (voir ATTACK_DEFENSE_POWER), qui a
    remplacé l'ancien exposant brut appliqué à la moyenne plate -- voir la
    conversation de calibrage associée pour le détail des chiffres mesurés."""

    def _context(self, avg_attack=70.0, avg_defense=70.0, avg_rating=70.0):
        return LeagueContext(avg_rating=avg_rating, avg_attack=avg_attack, avg_defense=avg_defense)

    def test_average_team_against_average_team_gives_the_league_average_goals(self):
        context = self._context(avg_attack=70.0, avg_defense=70.0)
        lam = _expected_goals(70.0, 70.0, context, home_advantage=False)
        assert lam == pytest.approx(LEAGUE_AVG_GOALS)

    def test_stronger_attack_produces_more_expected_goals(self):
        context = self._context(avg_attack=70.0, avg_defense=70.0)
        weak_attack = _expected_goals(60.0, 70.0, context, home_advantage=False)
        strong_attack = _expected_goals(85.0, 70.0, context, home_advantage=False)
        assert strong_attack > weak_attack

    def test_stronger_opposing_defense_reduces_expected_goals(self):
        context = self._context(avg_attack=70.0, avg_defense=70.0)
        vs_weak_defense = _expected_goals(70.0, 55.0, context, home_advantage=False)
        vs_strong_defense = _expected_goals(70.0, 90.0, context, home_advantage=False)
        assert vs_strong_defense < vs_weak_defense

    def test_home_advantage_only_applies_when_requested(self):
        context = self._context()
        away_lam = _expected_goals(70.0, 70.0, context, home_advantage=False)
        home_lam = _expected_goals(70.0, 70.0, context, home_advantage=True)
        assert home_lam == pytest.approx(away_lam * HOME_ADVANTAGE)


class TestFormTracker:
    """Forme persistante offensive/défensive -- voir la section 'Forme' en
    tête de simulation.py pour la justification du plafonnage+rétrécissement
    du signal avant injection dans l'EMA."""

    def test_unknown_club_has_neutral_modifiers(self):
        form = FormTracker()
        assert form.offense_modifier("Inconnu FC") == 1.0
        assert form.defense_modifier("Inconnu FC") == 1.0

    def test_a_single_lucky_match_does_not_saturate_the_form_bound(self):
        # Un match avec un delta énorme (buts réels très supérieurs à
        # l'attendu) ne doit pas, à lui seul, pousser la forme jusqu'à sa
        # borne -- c'est exactement le risque signalé : transformer la
        # réussite aléatoire d'un match en une modification durable.
        form = FormTracker()
        form.record_match("Home FC", "Away FC", lambda_home=1.3, lambda_away=1.3, home_goals=6, away_goals=0)

        modifier = form.offense_modifier("Home FC")
        assert modifier < 1.025  # nettement en-dessous de la borne haute (1.03)

    def test_repeated_strong_performances_move_form_toward_the_bound_progressively(self):
        form = FormTracker()
        for _ in range(20):
            form.record_match("Home FC", "Away FC", lambda_home=1.3, lambda_away=1.3, home_goals=3, away_goals=0)
        # Après de nombreux matchs cohéremment au-dessus de l'attendu, la
        # forme doit s'être rapprochée de la borne haute (jamais dépassée).
        assert form.offense_modifier("Home FC") == pytest.approx(1.03)

    def test_form_modifier_never_exceeds_its_bounds(self):
        assert _form_modifier(1000.0) == pytest.approx(1.03)
        assert _form_modifier(-1000.0) == pytest.approx(0.97)

    def test_process_form_signal_clips_before_shrinking(self):
        # Un écart énorme (buts - lambda = +10) doit être plafonné avant
        # d'être rétréci, pas rétréci puis laissé filer.
        huge = _process_form_signal(10.0)
        moderate = _process_form_signal(1.0)
        assert huge == moderate * 1.5  # 1.5 = plafond ; 1.0 < plafond, donc juste rétréci

    def test_record_match_updates_both_clubs_in_opposite_defensive_sense(self):
        form = FormTracker()
        # Home marque plus que prévu (bonne forme offensive) ET encaisse
        # moins que prévu pour Away (donc bonne forme défensive pour Home).
        form.record_match("Home FC", "Away FC", lambda_home=1.0, lambda_away=1.0, home_goals=3, away_goals=0)

        assert form.offense_modifier("Home FC") > 1.0  # a surperformé en attaque
        assert form.defense_modifier("Home FC") > 1.0  # a encaissé moins que prévu
        assert form.offense_modifier("Away FC") < 1.0  # a sous-performé en attaque
        assert form.defense_modifier("Away FC") < 1.0  # a encaissé plus que prévu


def test_simulate_match_applies_and_updates_form_when_provided():
    home = Club(name="Home FC", players=_squad("home"))
    away = Club(name="Away FC", players=_squad("away"))
    context = LeagueContext.from_clubs([home, away])
    form = FormTracker()

    simulate_match(home, away, context, form=form)

    # Le tracker doit avoir été rempli pour les deux clubs après le match.
    assert "Home FC" in form._forms
    assert "Away FC" in form._forms


class TestBenchModifier:
    """Modulateur de profondeur de banc (voir BENCH_INFLUENCE/
    _BENCH_MODIFIER_BOUNDS en tête de simulation.py)."""

    def _context(self, avg_rating: float = 70.0) -> LeagueContext:
        return LeagueContext(avg_rating=avg_rating, avg_attack=70.0, avg_defense=70.0)

    def test_bench_above_league_average_gives_a_bonus(self):
        club = Club(name="Test FC", players=_squad("home") + [_player("MC", 90.0, f"bench{i}") for i in range(7)])
        lineup = select_best_xi(club, "4-4-2")
        reserves = bench(club, lineup)

        assert _bench_modifier(reserves, self._context(avg_rating=70.0)) > 1.0

    def test_bench_below_league_average_gives_a_penalty(self):
        club = Club(name="Test FC", players=_squad("home") + [_player("MC", 40.0, f"bench{i}") for i in range(7)])
        lineup = select_best_xi(club, "4-4-2")
        reserves = bench(club, lineup)

        assert _bench_modifier(reserves, self._context(avg_rating=70.0)) < 1.0

    def test_empty_bench_is_neutral(self):
        assert _bench_modifier([], self._context()) == 1.0

    def test_modifier_never_exceeds_its_bounds(self):
        huge_reserves = [_player("MC", 100.0, f"bench{i}") for i in range(7)]
        tiny_reserves = [_player("MC", 0.1, f"bench{i}") for i in range(7)]
        assert _bench_modifier(huge_reserves, self._context(avg_rating=1.0)) == pytest.approx(1.015)
        assert _bench_modifier(tiny_reserves, self._context(avg_rating=100.0)) == pytest.approx(0.985)


class TestBigMatchBonus:
    """Bonus de rivalité entre clubs du top tiers de la ligue (voir
    BIG_MATCH_BONUS/_BIG_MATCH_FRACTION et LeagueContext.big_match_clubs)."""

    def test_from_clubs_flags_the_top_third_of_clubs_by_rating(self):
        ratings = [90.0, 85.0, 70.0, 65.0, 60.0, 55.0]  # 6 clubs -> top 2 attendus (round(6/3))
        clubs = [Club(name=f"Club{i}", players=_squad(f"c{i}", note=r)) for i, r in enumerate(ratings)]

        context = LeagueContext.from_clubs(clubs)

        assert context.big_match_clubs == {"Club0", "Club1"}

    def test_directly_constructed_context_has_no_big_match_clubs(self):
        context = LeagueContext(avg_rating=70.0, avg_attack=70.0, avg_defense=70.0)
        assert context.big_match_clubs == frozenset()

    def test_draw_score_raises_both_lambdas_when_both_clubs_are_big_match_clubs(self):
        home = Club(name="Home FC", players=_squad("home"))
        away = Club(name="Away FC", players=_squad("away"))
        home_lineup = select_best_xi(home, "4-4-2")
        away_lineup = select_best_xi(away, "4-4-2")
        context_neutral = LeagueContext(avg_rating=70.0, avg_attack=70.0, avg_defense=70.0)
        context_big_match = LeagueContext(
            avg_rating=70.0, avg_attack=70.0, avg_defense=70.0, big_match_clubs=frozenset({"Home FC", "Away FC"})
        )

        np.random.seed(0)  # même bruit des deux côtés : seul le bonus compte
        _, _, lam_home_neutral, lam_away_neutral = _draw_score(
            home_lineup, away_lineup, context_neutral, "Home FC", "Away FC", form=None
        )
        np.random.seed(0)  # même bruit des deux côtés : seul le bonus compte
        _, _, lam_home_big, lam_away_big = _draw_score(
            home_lineup, away_lineup, context_big_match, "Home FC", "Away FC", form=None
        )

        assert lam_home_big > lam_home_neutral
        assert lam_away_big > lam_away_neutral

    def test_no_bonus_when_only_one_club_is_a_big_match_club(self):
        home = Club(name="Home FC", players=_squad("home"))
        away = Club(name="Away FC", players=_squad("away"))
        home_lineup = select_best_xi(home, "4-4-2")
        away_lineup = select_best_xi(away, "4-4-2")
        context_neutral = LeagueContext(avg_rating=70.0, avg_attack=70.0, avg_defense=70.0)
        context_one_sided = LeagueContext(
            avg_rating=70.0, avg_attack=70.0, avg_defense=70.0, big_match_clubs=frozenset({"Home FC"})
        )

        # Le levier 3 (mélange avec un bruit résiduel, voir _blend_lambda)
        # tire de l'aléatoire à l'intérieur même du calcul du lambda -- même
        # graine avant chaque appel pour isoler la seule variable testée ici
        # (le bonus grosse affiche), pas le bruit résiduel.
        np.random.seed(0)
        _, _, lam_home_neutral, lam_away_neutral = _draw_score(
            home_lineup, away_lineup, context_neutral, "Home FC", "Away FC", form=None
        )
        np.random.seed(0)
        _, _, lam_home_one_sided, lam_away_one_sided = _draw_score(
            home_lineup, away_lineup, context_one_sided, "Home FC", "Away FC", form=None
        )

        assert lam_home_one_sided == pytest.approx(lam_home_neutral)
        assert lam_away_one_sided == pytest.approx(lam_away_neutral)


def _stub_coaches(monkeypatch, notes: dict[str, float] | None = None, styles: dict[str, frozenset[str]] | None = None):
    """Monkeypatche les accesseurs publics de `coaches` (regardés en global
    par simulation._coach_modifier/_style_*_modifier, voir `from ligue1sim
    import coaches` en tête de simulation.py) sans passer par un vrai
    fichier Excel."""
    notes = notes or {}
    styles = styles or {}
    monkeypatch.setattr(coaches, "coach_note", lambda club, paths=None: notes.get(club))
    monkeypatch.setattr(coaches, "coach_styles", lambda club, paths=None: styles.get(club, frozenset()))
    known_notes = [n for n in notes.values() if n is not None]
    baseline = sum(known_notes) / len(known_notes) if known_notes else None
    monkeypatch.setattr(coaches, "average_note", lambda paths=None: baseline)


class TestCoachModifier:
    """Modulateur de note de coach (voir COACH_INFLUENCE/
    _COACH_MODIFIER_BOUNDS en tête de simulation.py) -- influence
    volontairement légère (±3 % depuis l'amplitude ×3 du 07/10/2026,
    ±1 % à l'origine)."""

    def test_above_average_note_gives_a_small_bonus(self, monkeypatch):
        _stub_coaches(monkeypatch, notes={"Test FC": 90.0, "Other FC": 70.0})

        assert _coach_modifier("Test FC") > 1.0

    def test_below_average_note_gives_a_small_penalty(self, monkeypatch):
        _stub_coaches(monkeypatch, notes={"Test FC": 50.0, "Other FC": 70.0})

        assert _coach_modifier("Test FC") < 1.0

    def test_unknown_club_is_neutral(self, monkeypatch):
        _stub_coaches(monkeypatch, notes={"Other FC": 70.0})

        assert _coach_modifier("Test FC") == 1.0

    def test_modifier_never_exceeds_its_bounds(self, monkeypatch):
        # Test de BORNE (adapté à l'amplitude ×3 du 07/10/2026 : 0,97-1,03 au lieu de 0,99-1,01) : on lit les bornes
        # dans simulation.py plutôt que de les recoder en dur, et on vérifie qu'elles sont bien atteintes aux extrêmes.
        low, high = _COACH_MODIFIER_BOUNDS
        _stub_coaches(monkeypatch, notes={"Best FC": 100.0, "Worst FC": 1.0})

        assert _coach_modifier("Best FC") == pytest.approx(high)
        assert _coach_modifier("Worst FC") == pytest.approx(low)
        assert (low, high) == pytest.approx((0.97, 1.03))


class TestStyleModifiers:
    """Modulateurs de style de jeu du coach (voir STYLE_*/
    _STYLE_MODIFIER_BOUNDS en tête de simulation.py)."""

    def test_offensive_style_boosts_attack_and_weakens_defense(self, monkeypatch):
        _stub_coaches(monkeypatch, styles={"Test FC": frozenset({"Offensif"})})

        assert _style_attack_modifier("Test FC", has_possession_edge=True) > 1.0
        assert _style_defense_modifier("Test FC") < 1.0

    def test_defensive_style_weakens_attack_and_boosts_defense(self, monkeypatch):
        _stub_coaches(monkeypatch, styles={"Test FC": frozenset({"Défensif"})})

        assert _style_attack_modifier("Test FC", has_possession_edge=True) < 1.0
        assert _style_defense_modifier("Test FC") > 1.0

    def test_counter_attack_only_boosts_without_the_possession_edge(self, monkeypatch):
        _stub_coaches(monkeypatch, styles={"Test FC": frozenset({"Contre attaque"})})

        assert _style_attack_modifier("Test FC", has_possession_edge=False) > 1.0
        assert _style_attack_modifier("Test FC", has_possession_edge=True) == pytest.approx(1.0)

    def test_unknown_club_is_neutral(self, monkeypatch):
        _stub_coaches(monkeypatch, styles={"Other FC": frozenset({"Offensif"})})

        assert _style_attack_modifier("Test FC", has_possession_edge=True) == 1.0
        assert _style_defense_modifier("Test FC") == 1.0


def test_ephemeral_tracker_is_used_when_none_is_passed():
    home = Club(name="Home FC", players=_squad("home"))
    away = Club(name="Away FC", players=_squad("away"))
    context = LeagueContext.from_clubs([home, away])
    clubs_by_name = {"Home FC": home, "Away FC": away}

    journee = Journee(1, [Match("Home FC", "Away FC")])
    simulate_journee(journee, clubs_by_name, context)  # ne doit pas lever

    assert journee.played
