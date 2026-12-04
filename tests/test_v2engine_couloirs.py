"""Tests des couloirs (ticket v2-realisme/09a, lot L04) : découpage de la largeur en cinq couloirs, vus depuis le but de
chaque équipe, et occupation mesurée au banc par situation de jeu."""

from __future__ import annotations

import dataclasses
import random
from types import SimpleNamespace

import pytest

from scripts import v2_indicators as ind
from v2engine import couloirs
from v2engine.bloc import WIDTH_FADE_M, WIDTH_HOLD_M, Bloc
from v2engine.geometry import PITCH_WIDTH_M, Vec2
from v2engine.movement import PlayerState
from v2engine.off_ball import LANE_LIMIT, choose_space, full_lanes
from v2engine.situation import (DEFENSE_PLACEE, DERNIER_TIERS, FINAL_THIRD_M, POSSESSION_INSTALLEE,
                                TRANSITION_OFFENSIVE)


def _p(name: str, team: str, x: float, y: float, poste: str = "MC") -> PlayerState:
    return PlayerState(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=Vec2(0.0, 0.0),
                       pace=60, acceleration=60, stamina=60, home_target=Vec2(x, y))


def test_the_lanes_follow_the_lines_of_the_two_boxes() -> None:
    assert couloirs.LANE_EDGES_M == pytest.approx((-20.16, -9.16, 9.16, 20.16))
    widths = (PITCH_WIDTH_M / 2.0 - 20.16, 11.0, 18.32, 11.0, PITCH_WIDTH_M / 2.0 - 20.16)
    assert widths[0] == pytest.approx(13.84) and sum(widths) == pytest.approx(PITCH_WIDTH_M)


@pytest.mark.parametrize(("y", "expected"), [
    (0.0, 0), (13.0, 0), (13.84, 1), (20.0, 1), (24.84, 2), (34.0, 2), (43.16, 2), (44.0, 3), (54.16, 3), (55.0, 4),
    (68.0, 4),
])
def test_a_player_at_a_given_width_is_in_the_expected_lane_for_the_home_side(y: float, expected: int) -> None:
    # domicile attaque vers x croissant : y petit est sa gauche (même convention que le banc, `_place`)
    assert couloirs.lane("home", y) == expected


def test_the_away_side_sees_the_lanes_mirrored() -> None:
    assert couloirs.LANES[couloirs.lane("home", 5.0)] == "extérieur gauche"
    assert couloirs.LANES[couloirs.lane("away", 5.0)] == "extérieur droit"
    assert couloirs.lane("away", 20.0) == 3 and couloirs.lane("away", 34.0) == couloirs.AXE


def test_lane_counts_and_outside_lanes_held() -> None:
    counts = couloirs.lane_counts("home", [2.0, 30.0, 34.0, 38.0, 60.0])
    assert counts == [1, 0, 3, 0, 1] and couloirs.outside_lanes_held(counts)
    assert not couloirs.outside_lanes_held(couloirs.lane_counts("home", [2.0, 30.0, 50.0]))


def test_the_bench_measures_the_lanes_by_situation() -> None:
    c = ind.Collector(geometry_every_s=1.0)
    # domicile en possession : un joueur sur chaque touche, quatre dans l'axe ; extérieur : tout dans l'axe sauf un à droite
    home = [_p("H0", "home", 40, 2), _p("H1", "home", 40, 66)] + [_p(f"H{i}", "home", 40, 30 + i) for i in range(2, 6)]
    away = [_p(f"A{i}", "away", 60, 30 + i) for i in range(4)] + [_p("A9", "away", 60, 5)]
    ball = SimpleNamespace(position=Vec2(40, 34), holder="H2", receiver=None, restart=None)
    c.on_tick(0.0, home + away, ball, None)
    home_seen = c.situations.current["home"]
    assert c.stats[f"couloirs, {home_seen} : deux couloirs extérieurs occupés (part)"].values == [1.0]
    assert c.stats[f"couloirs, {home_seen} : joueurs de champ, axe"].values == [4]
    assert c.stats[f"couloirs, {home_seen} : joueurs du couloir le plus chargé"].values == [4]
    away_seen = c.situations.current["away"]
    assert c.stats[f"couloirs, {away_seen} : deux couloirs extérieurs occupés (part)"].values == [0.0]
    # y = 5 est la droite de l'équipe à l'extérieur (elle attaque vers x décroissant)
    assert c.stats[f"couloirs, {away_seen} : extérieur droit occupé (part)"].values == [1.0]
    assert c.stats[f"couloirs, {away_seen} : extérieur gauche occupé (part)"].values == [0.0]


# --- Largeur en possession (ticket v2-realisme/09b) ----------------------------------------------------------------
def _team(team: str = "home") -> list[PlayerState]:
    """4-4-2 simplifiée (celle des tests du bloc), ailiers de couloir en M0 et M3 : les plus larges avec ballon."""
    def mirror(x: float) -> float:
        return x if team == "home" else 105.0 - x
    players = ([_p("GK", team, mirror(5), 34, poste="GK")]
               + [_p(f"D{i}", team, mirror(18), y, poste="DC") for i, y in enumerate((16, 28, 40, 52))]
               + [_p(f"M{i}", team, mirror(32), y) for i, y in enumerate((16, 28, 40, 52))]
               + [_p(f"A{i}", team, mirror(45), y, poste="BU") for i, y in enumerate((28, 40))])
    return [dataclasses.replace(p, role="ailier de couloir") if p.name in ("M0", "M3") else p for p in players]


def _lanes_held(team: list[PlayerState], ball: Vec2, situation: str) -> list[int]:
    bloc = Bloc.from_players(team)
    side = team[0].team
    return couloirs.lane_counts(side, (bloc.reference(p, ball, situation).y for p in team if p.poste != "GK"))


def test_the_widest_player_on_each_side_holds_the_outside_lane() -> None:
    bloc = Bloc.from_players(_team())
    assert bloc.wide["home"] == ("M0", "M3")  # y = 16 : la gauche de l'équipe à domicile
    assert bloc.width_lane(_team()[5]) == 0 and bloc.width_lane(_team()[8]) == 4 and bloc.width_lane(_team()[1]) is None


@pytest.mark.parametrize("side", ["home", "away"])
def test_in_settled_possession_each_outside_lane_has_a_player_even_with_the_ball_wide(side: str) -> None:
    team = _team(side)
    ball = Vec2(52.5, 62.0)  # ballon près d'une touche : le bloc glisse, le côté opposé se viderait
    assert couloirs.outside_lanes_held(_lanes_held(team, ball, POSSESSION_INSTALLEE))
    bloc = Bloc.from_players(team)
    for p in team:
        held = bloc.width_lane(p)
        if held is not None:
            gap = abs(couloirs.lateral(side, bloc.reference(p, ball, POSSESSION_INSTALLEE).y))
            assert gap >= WIDTH_HOLD_M - 1e-9


def test_the_width_rule_applies_with_the_ball_only_and_fades_beyond_the_final_third_line() -> None:
    team = _team()
    ball = Vec2(52.5, 62.0)
    assert not couloirs.outside_lanes_held(_lanes_held(team, ball, DEFENSE_PLACEE))  # sans ballon : rien ne change
    assert couloirs.outside_lanes_held(_lanes_held(team, ball, DERNIER_TIERS))  # dernier tiers, ballon à 52,5 m : entière
    far = Vec2(FINAL_THIRD_M + WIDTH_FADE_M, 62.0)  # ballon à 80 m de son but : la règle s'est effacée
    assert not couloirs.outside_lanes_held(_lanes_held(team, far, DERNIER_TIERS))


def test_no_jump_when_the_ball_crosses_the_final_third_line() -> None:
    # réserve A1 de l'expert : ballon près d'une touche, de 69 m (possession installée) à 71 m (dernier tiers) de son but,
    # la place de l'ailier opposé ne bouge que de la part du fondu (1 m sur 10 m) et du glissement du bloc
    team = _team()
    bloc = Bloc.from_players(team)
    m0 = team[5]
    before = bloc.reference(m0, Vec2(69.0, 62.0), POSSESSION_INSTALLEE)
    after = bloc.reference(m0, Vec2(71.0, 62.0), DERNIER_TIERS)
    assert abs(after.y - before.y) < 1.5
    assert abs(couloirs.lateral("home", before.y)) >= WIDTH_HOLD_M - 1e-9
    # même ballon, même place, que la situation perçue soit encore la possession installée ou déjà le dernier tiers
    assert bloc.reference(m0, Vec2(75.0, 62.0), POSSESSION_INSTALLEE).y == bloc.reference(m0, Vec2(75.0, 62.0),
                                                                                              DERNIER_TIERS).y


def test_a_player_already_wider_than_the_hold_is_not_pulled_inside() -> None:
    team = _team()
    bloc = Bloc.from_players(team)
    m0 = team[5]
    ball = Vec2(52.5, 8.0)  # ballon de son côté : sa place est déjà plus large que WIDTH_HOLD_M (23 m)
    held = bloc.reference(m0, ball, POSSESSION_INSTALLEE)
    plain = bloc.reference(m0, ball, TRANSITION_OFFENSIVE)  # avec ballon, sans la règle de largeur
    assert held.y == plain.y and abs(couloirs.lateral("home", held.y)) > WIDTH_HOLD_M


def test_full_lanes_count_teammates_from_the_limit() -> None:
    assert LANE_LIMIT == 4
    assert full_lanes("home", [30.0, 32.0, 34.0, 36.0, 5.0]) == frozenset({couloirs.AXE})
    assert full_lanes("home", [30.0, 32.0, 34.0, 5.0]) == frozenset()


def test_the_width_holder_looks_for_space_in_his_lane_and_runners_avoid_a_full_lane() -> None:
    runner = _p("R", "home", 50, 18)  # couloir : demi-espace gauche, à 2,2 m du couloir extérieur
    runner = dataclasses.replace(runner, attributes={"Off the Ball": 99})
    opponents = [_p("Adv", "away", 70, 40)]
    random.seed(20260923)
    for _ in range(100):
        target = choose_space(runner, opponents, 1.0, hold_lane=0)
        assert couloirs.lane("home", target.y) == 0
    # à 40 m : candidats à 32,5, 40 et 47,5 m de largeur, le dernier dans le demi-espace droit
    centre = dataclasses.replace(_p("C", "home", 50, 40), attributes={"Off the Ball": 99})
    for _ in range(100):
        target = choose_space(centre, opponents, 1.0, crowded_lanes=frozenset({couloirs.AXE}))
        assert couloirs.lane("home", target.y) != couloirs.AXE
    # aucun espace hors du couloir plein (rayon minuscule) : il garde le choix habituel, il n'est pas bloqué
    weak = dataclasses.replace(_p("W", "home", 50, 34), attributes={"Off the Ball": 1})
    for _ in range(20):  # rayon de 2 m : tous les espaces dans l'axe plein, il en garde un (réserve A2 de l'expert)
        assert couloirs.lane("home", choose_space(weak, opponents, 1.0, crowded_lanes=frozenset({couloirs.AXE})).y)             == couloirs.AXE
