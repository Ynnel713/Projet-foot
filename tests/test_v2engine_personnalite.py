"""Personnalité des joueurs (`format-court/02`) : style et profil d'attributs orientent les choix et les courses, jamais la
réussite."""

from __future__ import annotations

import random
from dataclasses import replace
from types import SimpleNamespace

import pytest

from ligue1sim.clubs import load_clubs
from ligue1sim.lineup import pick_best_formation
from ligue1sim.season import CLUBS_PATH
from v2engine import attaque_surface, decision, match, off_ball
from v2engine import personnalite as p
from v2engine.ball_state import BallState
from v2engine.decision import Action
from v2engine.formation import initial_positions
from v2engine.geometry import Vec2
from v2engine.joueur_libre import PROGRESSIVE_M
from v2engine.match import simulate_match
from v2engine.movement import PlayerState, step
from v2engine.style_joueur import CATALOGUE, StyleResult

BASE = dict.fromkeys(p.NOTES, 70.0)


def _of(style: str = "", intensity: float = 2.0, moves: str | None = None, **notes: float) -> p.Personality:
    player = SimpleNamespace(attributes={**BASE, **{k.replace("_", " "): v for k, v in notes.items()}}, preferred_moves=moves)
    return p.personality(player, StyleResult(style, 0.0, intensity, "", 0.0, ()))


def test_every_style_of_the_catalogue_plays_its_own_way() -> None:
    names = {s.nom for styles in CATALOGUE.values() for s in styles} - {"gardien"}
    assert names == set(p.STYLES) and set(p.SANS_BALLON) <= names
    assert all(set(t) <= set(p.FAMILLES) for t in p.STYLES.values())
    for styles in CATALOGUE.values():  # deux styles d'un même poste ne se confondent jamais
        seen = [tuple(_of(s.nom).tastes.values()) for s in styles if s.nom != "gardien"]
        assert len(set(seen)) == len(seen)


def test_mezzala_playmaker_and_box_to_box_look_for_different_things() -> None:
    mezzala, playmaker, box = _of("mezzala"), _of("meneur de jeu"), _of("box to box")
    assert mezzala.tastes[p.ELIMINER] > 0.3 > playmaker.tastes[p.ELIMINER]
    assert playmaker.tastes[p.CREER] > 0.3 > mezzala.tastes[p.CREER]
    assert box.tastes[p.FRAPPER_DE_LOIN] > 0.2 > playmaker.tastes[p.FRAPPER_DE_LOIN]
    assert mezzala.depth > 0 and box.depth > 0 > playmaker.depth
    assert box.box > 0 > playmaker.box


def test_a_marked_style_shows_more_and_two_mezzalas_differ_by_their_attributes() -> None:
    assert _of("mezzala", 2.0).tastes[p.ELIMINER] > _of("mezzala", 0.5).tastes[p.ELIMINER] > 0
    dribbler, shooter = _of("mezzala", Dribbling=88.0), _of("mezzala", Long_Shots=88.0)
    assert dribbler.tastes[p.CONDUIRE] > shooter.tastes[p.CONDUIRE]
    assert shooter.tastes[p.FRAPPER_DE_LOIN] > dribbler.tastes[p.FRAPPER_DE_LOIN]


def test_the_level_of_a_player_is_not_a_taste_and_tastes_are_bounded() -> None:
    weak, strong = (_of(**{a.replace(" ", "_"): v for a in p.NOTES}) for v in (45.0, 90.0))
    assert weak == strong and set(weak.tastes.values()) == {0.0}
    wild = _of("mezzala", 2.0, "Likes To Beat Opponent Repeatedly ; Tries Tricks", Dribbling=99.0, Agility=99.0, Teamwork=11.0)
    assert max(wild.tastes.values()) <= 1.0 and wild.tastes[p.ELIMINER] > 0.8


def test_a_finisher_who_also_passes_well_still_wants_to_score() -> None:
    kane = _of("faux neuf", Finishing=95.0, Vision=90.0, Passing=90.0)
    assert kane.tastes[p.FINIR] > 0.3 and kane.tastes[p.CREER] > 0.3


def test_a_preferred_move_only_adds_a_touch() -> None:
    gain = _of("mezzala", moves="Tries Killer Balls Often").tastes[p.CREER] - _of("mezzala").tastes[p.CREER]
    assert gain == pytest.approx(p.PART_GESTE) and p.PART_GESTE < p.PART_STYLE / 2


def test_each_source_of_a_taste_is_bounded_and_so_is_the_whole() -> None:
    two = _of(moves="Tries Tricks ; Likes To Beat Opponent Repeatedly").tastes[p.ELIMINER]
    assert two == pytest.approx(p.PART_GESTE)  # deux gestes de même sens : toujours une touche
    against = _of(moves="Refrains From Taking Long Shots ; Looks For Pass Rather Than Attempting To Score").tastes[p.FRAPPER_DE_LOIN]
    assert against == pytest.approx(-p.PART_GESTE)
    assert _of(Finishing=99.0, Passing=30.0, Vision=30.0).tastes[p.FINIR] == pytest.approx(p.PART_PROFIL)  # 15 points d'écart suffisent
    assert _of(Finishing=11.0).tastes[p.FINIR] == pytest.approx(-p.PART_PROFIL)
    loner = _of("stoppeur", 2.0, "Runs With Ball Rarely", Dribbling=11.0, Pace=11.0, Acceleration=11.0, Passing=99.0, Vision=99.0)
    assert loner.tastes[p.CONDUIRE] == -1.0  # - 0,5 - 0,5 - 0,15


def test_without_the_off_the_ball_strength_the_style_leaves_the_box_order_alone(monkeypatch) -> None:
    ball = SimpleNamespace(position=Vec2(95.0, 10.0))
    monkeypatch.setattr(p, "FORCE_SANS_BALLON", 0.0)
    assert attaque_surface._priority(_player(box=1.0), "home", ball) == attaque_surface._priority(_player(box=0.0), "home", ball)


def test_the_scale_of_the_profile() -> None:
    """Finishing 9 points au-dessus des autres notes : écart à sa moyenne rapporté à `ECART_PLEIN`, puis à la part du profil."""
    gap = 9.0 - 9.0 / len(p.NOTES)
    assert _of(Finishing=79.0).tastes[p.FINIR] == pytest.approx(p.PART_PROFIL * gap / p.ECART_PLEIN)
    # centrer : Crossing compte 2, Finishing - 1 ; à notes égales de part et d'autre de la moyenne, (2 + 1) / 3 de l'écart
    assert _of(Crossing=76.0, Finishing=64.0).tastes[p.CENTRER] == pytest.approx(p.PART_PROFIL * 6.0 / p.ECART_PLEIN)


def test_the_side_habit_never_exceeds_one() -> None:
    assert p.side_habit_of("Cuts Inside", "ailier inversé", 2.0) == 1.0
    assert p.side_habit_of("Hugs Line", "ailier classique", 2.0) == -1.0


def test_the_edges_of_each_family_of_passes() -> None:
    at, goal = Vec2(50.0, 34.0), Vec2(105.0, 34.0)

    def kind(name, reached):
        return p.family(name, at, goal, reached, False, False, False, False)
    assert kind("pass", Vec2(50.0, 34.0 + p.LONG_PASS_M)) == p.ALLONGER and kind("pass", Vec2(50.0, 33.9 + p.LONG_PASS_M)) == p.SIMPLE
    assert kind("pass", Vec2(50.0 + p.GAIN_CREATION_M, 34.0)) == p.CREER and kind("pass", Vec2(59.9, 34.0)) == p.SIMPLE
    assert kind("pass", None) is None and kind("clearance", Vec2(80.0, 34.0)) is None


def test_a_carry_that_goes_nowhere_has_no_side() -> None:
    at = Vec2(80.0, 60.0)
    assert p.side_bias(1.0, at, at) == 0.0


def test_a_creative_pass_is_the_progressive_pass_of_the_engine() -> None:
    assert p.GAIN_CREATION_M == PROGRESSIVE_M


def test_the_family_of_each_option() -> None:
    at, goal = Vec2(60.0, 34.0), Vec2(105.0, 34.0)

    def kind(name, reached=None, in_box=False, lofted=False, cross=False, through=False):
        return p.family(name, at, goal, reached, in_box, lofted, cross, through)
    assert kind("dribble") == p.CONDUIRE and kind("hook") == p.ELIMINER and kind("clearance") is None
    assert (kind("shot"), kind("shot", in_box=True)) == (p.FRAPPER_DE_LOIN, p.FINIR)
    assert kind("pass", Vec2(55.0, 30.0), in_box=True) is None  # une remise dans la surface n'est pas « jouer simple »
    assert kind("pass", Vec2(55.0, 30.0)) == p.SIMPLE and kind("pass", Vec2(75.0, 34.0)) == p.CREER
    assert kind("pass", Vec2(60.0, 62.0)) == p.ALLONGER and kind("pass", Vec2(95.0, 34.0), cross=True) == p.CENTRER


def test_a_taste_for_keeping_the_ball_weighs_only_in_part() -> None:
    assert p.pull(p.CONDUIRE, 0.8) == pytest.approx(0.8 * p.PART_GARDER) and p.pull(p.CONDUIRE, -0.8) == -0.8
    assert p.pull(p.SIMPLE, -0.5) == pytest.approx(-0.5 * p.PART_GARDER) and p.pull(p.CREER, 0.5) == 0.5
    assert p.pull(p.FINIR, -0.5) == -0.5


def test_an_inverted_winger_cuts_inside_and_a_classic_one_follows_his_line() -> None:
    wing, inside, outside = Vec2(80.0, 60.0), Vec2(84.0, 56.0), Vec2(84.0, 64.0)
    inverted, classic = _of("ailier inversé").side, _of("ailier classique").side
    assert p.side_bias(inverted, wing, inside) > 0 > p.side_bias(inverted, wing, outside)
    assert p.side_bias(classic, wing, outside) > 0 > p.side_bias(classic, wing, inside)


def test_the_side_habit_grows_from_the_axis_to_the_touchline_without_a_step() -> None:
    def bias(y):
        return p.side_bias(1.0, Vec2(80.0, y), Vec2(80.0, y - 4.0))
    values = [bias(34.0 + d / 10) for d in range(0, 341)]
    assert values[0] == 0.0 and values[-1] == pytest.approx(1.0)
    steps = [b - a for a, b in zip(values, values[1:])]
    assert max(steps) == pytest.approx(min(steps)) and min(steps) > 0.0
    assert p.side_bias(1.0, Vec2(80.0, 14.0), Vec2(80.0, 18.0)) == pytest.approx(bias(54.0))  # des deux côtés pareil


def test_same_seed_same_match_and_the_personality_changes_the_play(monkeypatch) -> None:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")

    def play():
        random.seed(5)
        t = simulate_match(clubs[0], clubs[1], duration_minutes=2.0)
        return [(d.player, d.action, round(d.minute, 4)) for d in t.decisions]
    first = play()
    assert first == play()
    monkeypatch.setattr(p, "FORCE", 0.0)
    monkeypatch.setattr(p, "FORCE_SANS_BALLON", 0.0)
    assert play() != first


# --- Chaque branchement dans le moteur ------------------------------------------------------------------------------

GOAL = Vec2(105.0, 34.0)


def _player(name: str = "a", team: str = "home", at: Vec2 = Vec2(75.0, 34.0), poste: str = "MC", role: str = "mezzala",
            side: float = 0.0, depth: float = 0.0, box: float = 0.0, **tastes: float) -> PlayerState:
    return PlayerState(name=name, team=team, poste=poste, position=at, velocity=Vec2(0.0, 0.0), pace=70.0, acceleration=70.0,
                       stamina=70.0, home_target=at, role=role, attributes=dict.fromkeys((*p.NOTES, "Off the Ball", "Composure"), 70.0),
                       facing=Vec2(1.0 if team == "home" else -1.0, 0.0),
                       personality=p.Personality({**dict.fromkeys(p.FAMILLES, 0.0), **tastes}, side, depth, box))


def test_a_step_keeps_the_personality() -> None:
    player = _player(depth=0.4)
    assert step(player, 0.1, Vec2(80.0, 34.0), 0.0, 1.0).personality is player.personality


def test_the_will_to_run_in_behind_follows_the_style_and_stays_a_probability(monkeypatch) -> None:
    holder = _player("h")
    base = off_ball.depth_run_probability(_player(), holder)
    assert base < off_ball.depth_run_probability(_player(depth=0.5), holder) < off_ball.depth_run_probability(_player(depth=1.0), holder)
    assert off_ball.depth_run_probability(_player(depth=-0.5), holder) == pytest.approx(0.5 * base)
    assert off_ball.depth_run_probability(_player(depth=-1.0), holder) == 0.0
    monkeypatch.setattr(p, "FORCE_SANS_BALLON", 50.0)
    will_is_one = off_ball.depth_run_probability(_player(depth=1.0), holder)
    assert base < will_is_one <= 1.0 and off_ball.depth_run_probability(_player(depth=-1.0), holder) == 0.0


def test_the_style_changes_who_attacks_the_box_but_never_demotes_a_striker() -> None:
    ball = SimpleNamespace(position=Vec2(95.0, 10.0))

    def rank(**k):
        return attaque_surface._priority(_player(**k), "home", ball)[0]
    middle = rank()
    assert rank(box=1.0) == middle - 2 and rank(box=-1.0) == min(4, middle + 2)
    assert rank(poste="MOC", role="meneur", box=1.0) == rank(poste="MOC", role="meneur") - 2
    assert rank(poste="MOC", role="meneur", box=0.2) == rank(poste="MOC", role="meneur")  # style peu marqué : aucun rang gagné
    assert rank(poste="BU", role="second attaquant", box=-1.0) == rank(poste="BU", role="avant-centre", box=1.0) == 0
    assert rank(poste="SA", role="second attaquant", box=1.0) == 1  # jamais au rang de l'avant-centre


def test_a_style_that_avoids_the_box_goes_after_the_others() -> None:
    ball = SimpleNamespace(position=Vec2(95.0, 10.0))

    def rank(box, **k):
        return attaque_surface._priority(_player(at=Vec2(86.0, 50.0), box=box, **k), "home", ball)
    playmaker, wide = dict(poste="MOC", role="meneur"), dict(poste="AG", role="meneur excentré")
    assert rank(0.0, **playmaker)[0] == 3 and rank(-0.5, **playmaker)[0] == 4
    assert rank(0.0, **wide)[0] == 2 and rank(-0.5, **wide)[0] == 3 and rank(-0.5, **wide)[3] == 2


def test_the_striker_is_picked_first_even_behind_two_teammates_who_love_the_box(monkeypatch) -> None:
    """Un ailier et un second attaquant très portés sur la surface, plus près d'elle que l'avant-centre : il reste premier, et
    chacun garde la zone de son poste (ailier : second poteau)."""
    monkeypatch.setattr(attaque_surface, "zone_read_probability", lambda note: 0.0)  # zone par défaut du poste

    def picked(box):
        players = [_player("cross", at=Vec2(92.0, 6.0), poste="RB", role="latéral"), _player("nine", at=Vec2(70.0, 34.0), poste="BU", role="avant-centre"),
                   _player("second", at=Vec2(86.0, 30.0), poste="SA", role="second attaquant", box=box),
                   _player("wing", at=Vec2(86.0, 50.0), poste="AG", role="ailier intérieur", box=box)]
        ball = BallState(position=players[0].position, velocity=Vec2(0.0, 0.0), holder="cross")
        found = attaque_surface.select_box_attackers(ball, players, 0.0)
        assert found, "le centre se prépare : des joueurs sont désignés"
        return sorted(found, key=lambda n: found[n].rank)
    assert picked(1.0)[0] == picked(0.0)[0] == "nine"
    assert picked(1.0)[1] == "second"


def test_the_style_changes_the_order_not_the_zone_of_the_post() -> None:
    ball = SimpleNamespace(position=Vec2(95.0, 10.0))

    def rank(**k):
        return attaque_surface._priority(_player(at=Vec2(86.0, 50.0), **k), "home", ball)
    wing, keen = (rank(poste="AG", role="ailier intérieur", box=box) for box in (0.0, 1.0))
    assert keen[0] == 1 < wing[0] and keen[3] == wing[3] == 2  # second poteau
    middle, keen = (rank(poste="MC", role="mezzala", box=box) for box in (0.0, 1.0))
    assert keen[0] < middle[0] and keen[3] == middle[3] == 4  # point de penalty, puis retrait


def test_a_mezzala_who_moves_up_the_order_still_runs_to_the_zone_of_a_midfielder(monkeypatch) -> None:
    monkeypatch.setattr(attaque_surface, "zone_read_probability", lambda note: 0.0)  # zone par défaut du poste

    def zone(box):
        players = [_player("cross", at=Vec2(92.0, 6.0), poste="RB", role="latéral"), _player("mid", at=Vec2(84.0, 40.0), box=box)]
        ball = BallState(position=players[0].position, velocity=Vec2(0.0, 0.0), holder="cross")
        return attaque_surface.select_box_attackers(ball, players, 0.0)["mid"].zone
    assert attaque_surface.ZONE_PREFERENCES[2][0] != attaque_surface.ZONE_PREFERENCES[4][0]
    assert zone(1.0) == zone(0.0) == attaque_surface.ZONE_PREFERENCES[4][0]


def test_a_player_kept_out_of_the_role_of_his_style_runs_like_the_others() -> None:
    style = StyleResult("piston", 0.0, 2.0, "", 0.0, ())
    player = SimpleNamespace(attributes=BASE, preferred_moves=None)
    assert p.personality(player, style).depth > 0.0 == p.personality(player, style, False).depth
    assert p.personality(player, style).tastes == p.personality(player, style, False).tastes  # ses choix restent les siens


def test_the_match_neutralises_the_runs_of_a_second_wing_back(monkeypatch) -> None:
    lineup = pick_best_formation(load_clubs(CLUBS_PATH, "Ligue 1")[0])
    spots = initial_positions(lineup, attacking_right=True)
    monkeypatch.setattr(match, "player_style", lambda player, poste: StyleResult("piston" if poste in ("LB", "RB") else "", 0.0, 2.0, "", 0.0, ()))
    monkeypatch.setattr(match, "team_roles_from_styles", lambda formation, players: {n: "piston" if po == "LB" else "latéral" for n, po, _ in players})
    depth = {s.poste: s.personality.depth for s in match._build_players(lineup, "home", spots) if s.poste in ("LB", "RB")}
    assert depth["LB"] > 0.0 == depth["RB"]


@pytest.mark.parametrize("family, note, weight", [(f, n, w) for f, notes in p.PROFIL.items() for n, w in notes.items()])
def test_each_note_pushes_each_taste_the_way_the_card_says(family, note, weight) -> None:
    raised = _of(**{note.replace(" ", "_"): 90.0}).tastes[family] - _of().tastes[family]
    assert raised * weight > 0.0


def test_flair_speaks_through_the_taste_for_risk_only() -> None:
    assert "Flair" not in p.NOTES and _of(Flair=95.0) == _of(Flair=30.0)


@pytest.mark.parametrize("style", sorted(p.SANS_BALLON))
def test_no_style_ever_kills_the_effect_of_off_the_ball_on_runs(style) -> None:
    def will(note):
        runner = _player(depth=_of(style, 2.0).depth)
        return off_ball.depth_run_probability(replace(runner, attributes={**runner.attributes, "Off the Ball": note}), _player("h"))
    assert 0.0 < will(11.0) < will(55.0) < will(70.0) < will(85.0) < will(99.0) < 1.0


def test_a_half_marked_style_moves_him_half_as_much() -> None:
    full, half = _of("ailier inversé", 2.0), _of("ailier inversé", 1.0)
    assert min(full.depth, full.box, full.side) > 0.0
    assert (half.depth, half.box, half.side) == pytest.approx((full.depth / 2, full.box / 2, full.side / 2))
    assert _of("ailier inversé", 4.0)[2:] == full[2:]  # jamais plus que l'intensité maximale


def test_a_preferred_move_gives_a_side_habit() -> None:
    assert p.side_habit_of("Cuts Inside") > 0.0 > p.side_habit_of("Hugs Line")
    assert p.side_habit_of("Runs With Ball Down Left") < 0.0 == p.side_habit_of("Places Shots") == p.side_habit_of(None)
    assert p.side_habit_of("Cuts Inside; Hugs Line") == 0.0


def test_a_missing_note_does_not_count_and_an_empty_file_has_no_profile() -> None:
    def tastes(attributes):
        return p.personality(SimpleNamespace(attributes=attributes, preferred_moves=None), StyleResult("", 0.0, 0.0, "", 0.0, ())).tastes
    assert set(tastes(None).values()) == set(tastes({}).values()) == {0.0}
    assert set(tastes({"Finishing": 90.0}).values()) == {0.0}  # une seule note : rien à comparer, aucune note inventée
    partial = tastes({"Finishing": 90.0, "Passing": 60.0})
    assert partial[p.FINIR] > 0.0 and partial[p.CENTRER] < 0.0
    assert all(-1.0 <= t <= 1.0 for t in partial.values())


def _choose(monkeypatch, holder, options, header=False):
    monkeypatch.setattr(decision, "perception_error", lambda *a: 0.0)
    monkeypatch.setattr(decision, "risk_appetite", lambda h: 0.0)
    monkeypatch.setattr(decision, "evaluate_options", lambda *a, **k: sorted(options, key=lambda o: -o.value))
    monkeypatch.setattr(decision, "header_options", lambda h, o, *a: o)
    monkeypatch.setattr(decision, "header_cushion", lambda *a: lambda v: v)
    return decision.choose_action(holder, [holder], GOAL, None, header=header)


def test_between_two_close_options_the_player_takes_the_one_he_likes(monkeypatch) -> None:
    mate = _player("b", at=Vec2(70.0, 40.0))
    options = [Action("pass", 0.10, mate), Action("shot", 0.11)]

    def kind(header=False, **tastes):
        return _choose(monkeypatch, _player(**tastes), options, header).kind
    assert kind() == "shot"
    assert kind(**{p.SIMPLE: 1.0}) == "pass" and kind(**{p.FRAPPER_DE_LOIN: -1.0}) == "pass"
    assert kind(header=True, **{p.SIMPLE: 1.0}) == "shot"  # de la tête, aucun penchant
    options[1] = replace(options[1], value=0.20)
    assert kind(**{p.SIMPLE: 1.0}) == "shot"  # une option nettement meilleure l'emporte toujours


def test_in_a_decision_the_taste_for_keeping_the_ball_counts_only_in_part(monkeypatch) -> None:
    """Conduite à 0,100, passe à 0,125 : un penchant entier pour la conduite, compté en entier, l'emporterait."""
    at = Vec2(70.0, 34.0)
    options = [Action("pass", 0.125, _player("b", at=Vec2(66.0, 40.0))), Action("dribble", 0.100, point=Vec2(74.0, 34.0))]
    monkeypatch.setattr(decision, "dribble_options", lambda *a: [options[1]])
    gap = 0.125 - 0.100
    assert p.FORCE * 0.125 * p.PART_GARDER < gap < p.FORCE * 0.125

    def kind(**tastes):
        return _choose(monkeypatch, _player(at=at, **tastes), options).kind
    assert kind(**{p.CONDUIRE: 1.0}) == "pass" == kind(**{p.SIMPLE: -1.0})  # garder : une part seulement
    assert kind(**{p.CONDUIRE: 1.0, p.SIMPLE: -1.0}) == "dribble"  # les deux ensemble suffisent


def test_the_taste_is_left_out_of_the_logged_value(monkeypatch) -> None:
    options = [Action("pass", 0.10, _player("b", at=Vec2(70.0, 40.0))), Action("shot", 0.11)]
    chosen = _choose(monkeypatch, _player(**{p.SIMPLE: 1.0}), options)
    assert chosen.kind == "pass" and chosen.audit[4] == pytest.approx(0.10)


def test_the_taste_reads_the_aimed_point_and_the_kind_of_pass() -> None:
    holder, mate = _player(at=Vec2(60.0, 34.0)), _player("b", at=Vec2(58.0, 30.0))
    tastes = {f: float(i) for i, f in enumerate(p.FAMILLES, 1)}

    def taste(**k):
        return decision._taste(holder, Action("pass", 0.1, mate, **k), GOAL, tastes)
    assert taste() == p.pull(p.SIMPLE, tastes[p.SIMPLE])
    assert taste(spot=Vec2(78.0, 34.0)) == p.pull(p.CREER, tastes[p.CREER])  # le point visé, pas la place du partenaire
    assert taste(lofted=True) == p.pull(p.ALLONGER, tastes[p.ALLONGER]) and taste(cross=True) == p.pull(p.CENTRER, tastes[p.CENTRER])
    assert taste(through=True) == p.pull(p.CREER, tastes[p.CREER])


def test_on_the_wing_the_habit_turns_the_carry_inside_or_along_the_line(monkeypatch) -> None:
    def carry(side, y):
        holder = _player(at=Vec2(70.0, y), side=side)
        return _choose(monkeypatch, holder, decision.dribble_options(holder, [], 0.0, None, 1.0)).point.y
    assert carry(1.0, 56.0) < 56.0 < carry(-1.0, 56.0)  # côté droit de l'écran
    assert carry(-1.0, 12.0) < 12.0 < carry(1.0, 12.0)
