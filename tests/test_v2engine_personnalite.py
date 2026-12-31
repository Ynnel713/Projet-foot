"""Personnalité des joueurs (`format-court/02`) : style et profil d'attributs orientent les choix et les courses, jamais la
réussite."""

from __future__ import annotations

import random
from types import SimpleNamespace

import pytest

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from v2engine import personnalite as p
from v2engine.geometry import Vec2
from v2engine.match import simulate_match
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
    assert mezzala.push_m > 0 and box.push_m > 0 > playmaker.push_m
    assert box.box > 0 > playmaker.box


def test_a_marked_style_shows_more_and_two_mezzalas_differ_by_their_attributes() -> None:
    assert _of("mezzala", 2.0).tastes[p.ELIMINER] > _of("mezzala", 0.5).tastes[p.ELIMINER] > 0
    dribbler, shooter = _of("mezzala", Dribbling=88.0), _of("mezzala", Long_Shots=88.0)
    assert dribbler.tastes[p.CONDUIRE] > shooter.tastes[p.CONDUIRE]
    assert shooter.tastes[p.FRAPPER_DE_LOIN] > dribbler.tastes[p.FRAPPER_DE_LOIN]


def test_the_level_of_a_player_is_not_a_taste_and_tastes_are_bounded() -> None:
    weak, strong = (_of(**{a.replace(" ", "_"): v for a in p.NOTES}) for v in (45.0, 90.0))
    assert weak == strong and set(weak.tastes.values()) == {0.0}
    wild = _of("mezzala", 2.0, "Likes To Beat Opponent Repeatedly ; Tries Tricks", Dribbling=99.0, Flair=99.0, Teamwork=11.0)
    assert max(wild.tastes.values()) <= 1.0 and wild.tastes[p.ELIMINER] > 0.8


def test_a_finisher_who_also_passes_well_still_wants_to_score() -> None:
    kane = _of("faux neuf", Finishing=95.0, Vision=90.0, Passing=90.0)
    assert kane.tastes[p.FINIR] > 0.3 and kane.tastes[p.CREER] > 0.3


def test_a_preferred_move_only_adds_a_touch() -> None:
    gain = _of("mezzala", moves="Tries Killer Balls Often").tastes[p.CREER] - _of("mezzala").tastes[p.CREER]
    assert gain == pytest.approx(p.PART_GESTE) and p.PART_GESTE < p.PART_STYLE / 2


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
    assert p.side_bias(inverted, Vec2(80.0, 36.0), inside) == 0.0  # dans l'axe : aucune habitude de côté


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
