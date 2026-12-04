"""Demi-espaces et formations asymétriques (lot v2-realisme/L05, tickets 09c et 09d) : mesures du banc, demi-espace
visé selon le rôle, places asymétriques selon les rôles de chaque côté."""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from scripts import v2_indicators as ind
from v2engine import couloirs
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState


def _p(name: str, team: str, x: float, y: float, poste: str = "MC", role: str = "milieu relayeur",
       home: tuple[float, float] | None = None) -> PlayerState:
    hx, hy = home if home is not None else (x, y)
    return PlayerState(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=Vec2(0.0, 0.0),
                       pace=60, acceleration=60, stamina=60, home_target=Vec2(hx, hy), role=role)


@pytest.mark.parametrize(("team", "home_y", "y", "expected"), [
    ("home", 20.0, 18.0, True),  # parti à gauche, dans le demi-espace gauche
    ("home", 20.0, 50.0, False),  # parti à gauche, dans le demi-espace droit
    ("home", 20.0, 30.0, False),  # dans l'axe
    ("home", 34.0, 50.0, True),  # parti dans l'axe : l'un ou l'autre demi-espace
    ("away", 20.0, 50.0, False),  # extérieur : y = 20 est sa droite, y = 50 sa gauche
    ("away", 20.0, 18.0, True),
])
def test_own_half_space(team: str, home_y: float, y: float, expected: bool) -> None:
    assert ind.in_own_half_space(team, home_y, y) is expected


def test_the_bench_measures_half_space_time_and_place_by_role() -> None:
    c = ind.Collector(geometry_every_s=1.0)
    home = [_p("L", "home", 40, 18, home=(40, 20)), _p("R", "home", 40, 30, home=(40, 48)),
            _p("B", "home", 30, 5, poste="LB", role="piston"), _p("C", "home", 20, 34, poste="DC",
                                                                  role="défenseur central")]
    away = [_p(f"A{i}", "away", 70, 20 + 8 * i) for i in range(4)]
    ball = SimpleNamespace(position=Vec2(40, 34), holder="C", receiver=None, restart=None)
    c.on_tick(0.0, home + away, ball, None)
    assert c.situations.current["home"] == "possession installée"
    c.end_match()
    # L dans son demi-espace (gauche), R dans l'axe : 1/2 pour le rôle « milieu relayeur »
    assert c.stats["possession installée : part du temps dans son demi-espace, rôle : milieu relayeur"].values == [1.0, 0.0]
    assert c.stats["place moyenne avec ballon, poste et rôle : LB piston : profondeur (m)"].values == [30.0]
    assert c.stats["place moyenne avec ballon, poste et rôle : LB piston : côté (m, négatif = gauche)"].values == [-29.0]


def test_received_passes_are_counted_by_lane() -> None:
    c = ind.Collector()
    fields = dict(minute=1.0, player="L", team="home", poste="MC", x=60.0, y=18.0, origin="passe au sol", band="pied",
                  kind="contrôle", oriented=True, blind=False, facing_run=False, first_time=True, ball_speed_mps=10.0,
                  memory_age_s=0.0, memory_error_mean_m=0.0, memory_error_max_m=0.0)
    c.on_receptions([SimpleNamespace(**fields)])
    assert c.count["passes reçues"] == 1
    assert c.count["passes reçues, couloir : " + couloirs.LANES[1]] == 1  # y = 18 : demi-espace gauche du domicile


# --- Demi-espace visé selon le rôle (ticket v2-realisme/09c) ----------------------------------------------------------
def test_half_space_follows_the_starting_side_then_the_ball() -> None:
    assert couloirs.half_space("home", 20.0, 60.0) == 1  # parti à gauche : demi-espace gauche, où que soit le ballon
    assert couloirs.half_space("home", 50.0, 10.0) == 3
    assert couloirs.half_space("away", 20.0, 60.0) == 3  # extérieur : y = 20 est sa droite
    assert couloirs.half_space("home", 34.5, 50.0) == 3  # parti dans l'axe : côté du ballon
    assert couloirs.half_space("home", 34.0, 34.0) == 1  # tout dans l'axe : à gauche


def _team_442(role_m1: str, role_m0: str = "ailier de couloir", d0_y: float = 16.0) -> list[PlayerState]:
    """4-4-2 simplifiée des tests du L04 ; M1 (y = 28, dans l'axe, côté gauche) porte le rôle étudié. M0 plus large
    (y = 8) et attaquants à droite (y = 44 et 52) : des espaces du demi-espace gauche restent à plus de `SPACING_MIN_M`
    de tout coéquipier et l'axe n'atteint pas `LANE_LIMIT` ; la scène teste le choix du couloir seul."""
    import dataclasses
    players = ([_p("GK", "home", 5, 34, poste="GK", role="gardien")]
               + [_p(f"D{i}", "home", 18, y, poste="DC", role="défenseur central") for i, y in enumerate((d0_y, 28, 40, 52))]
               + [_p(f"M{i}", "home", 32, y) for i, y in enumerate((8, 28, 40, 52))]
               + [_p(f"A{i}", "home", 45, y, poste="BU", role="avant-centre") for i, y in enumerate((44, 52))])
    roles = {"M0": role_m0, "M3": "ailier de couloir", "M1": role_m1, "M2": "milieu défensif"}
    return [dataclasses.replace(p, role=roles.get(p.name, p.role), attributes={"Off the Ball": 99})
            for p in players]


def _call_lanes(monkeypatch, name: str, role_m1: str, situation: str, role_m0: str = "ailier de couloir",
                draws: int = 40, d0_y: float = 16.0) -> list[int]:
    """Couloirs visés par l'appel de `name` (appel dans le dos neutralisé : la scène ne dépend que du choix d'espace)."""
    import random

    from v2engine.ball_state import BallState
    from v2engine.bloc import Bloc
    from v2engine.cerveau import APPEL, decide, perceive

    monkeypatch.setattr("v2engine.cerveau.depth_run", lambda *args, **kwargs: None)
    team = _team_442(role_m1, role_m0, d0_y)
    players = team + [_p(f"X{i}", "away", 75, 14 + 10 * i, poste="DC", role="défenseur central") for i in range(5)]
    players.append(_p("Garde", "away", 40, 21, poste="MC", role="milieu défensif"))  # adversaire dans le demi-espace gauche
    bloc = Bloc.from_players(team)
    holder = next(p for p in team if p.name == "D1")  # ballon côté gauche : le bloc glisse vers le demi-espace gauche
    ball = BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder="D1")
    player = next(p for p in team if p.name == name)
    random.seed(20260923)
    lanes = []
    for k in range(draws):
        intent = decide(player, APPEL, ball, perceive(player, ball, players), players, 10.0 + k, {}, situation, bloc)
        lanes.append(couloirs.lane("home", intent.target.y))
    return lanes


@pytest.mark.parametrize("role", ["ailier intérieur", "milieu relayeur", "mezzala", "meneur"])
def test_half_space_roles_call_into_their_half_space_in_settled_possession(monkeypatch, role: str) -> None:
    lanes = _call_lanes(monkeypatch, "M1", role, "possession installée")
    assert lanes.count(1) == len(lanes)  # parti à y = 28 : toujours le demi-espace gauche


def test_half_space_roles_also_call_into_it_in_the_final_third(monkeypatch) -> None:
    lanes = _call_lanes(monkeypatch, "M1", "ailier intérieur", "dernier tiers")
    assert lanes.count(1) == len(lanes)


def test_other_roles_and_other_situations_keep_their_usual_space(monkeypatch) -> None:
    usual = _call_lanes(monkeypatch, "M1", "milieu défensif", "possession installée")
    assert usual.count(1) < len(usual)  # sans le rôle, l'espace n'est pas cantonné au demi-espace
    counter = _call_lanes(monkeypatch, "M1", "ailier intérieur", "transition offensive")
    assert counter.count(1) < len(counter)  # en transition, pas de demi-espace imposé


def test_the_width_holder_keeps_the_outside_lane_even_with_a_half_space_role(monkeypatch) -> None:
    from v2engine.bloc import Bloc
    team = _team_442("milieu défensif", "ailier intérieur", d0_y=24.0)  # latéral resserré : M0 reste le plus large
    assert Bloc.from_players(team).width_lane(team[5]) == 0
    lanes = _call_lanes(monkeypatch, "M0", "milieu défensif", "possession installée", role_m0="ailier intérieur",
                        d0_y=24.0)
    assert lanes.count(0) == len(lanes)  # la largeur (09b) passe avant le demi-espace


# --- Formations asymétriques (ticket v2-realisme/09d, sans code moteur) -----------------------------------------------
def test_a_wing_back_on_one_side_and_a_defensive_full_back_on_the_other_hold_different_heights() -> None:
    """Le rôle vient de chaque joueur (02c) : piston à gauche, latéral défensif à droite, partis à la même hauteur. Le
    piston monte plus haut que le latéral avec ballon (02d) et redescend plus bas sans ballon (02e, il rejoint la dernière
    ligne) : la formation devient asymétrique, et le piston fait tout le couloir."""
    from v2engine.bloc import Bloc
    from v2engine.situation import DEFENSE_PLACEE

    team = ([_p("GK", "home", 5, 34, poste="GK", role="gardien")]
            + [_p("LB", "home", 20, 8, poste="LB", role="piston"), _p("RB", "home", 20, 60, poste="RB",
                                                                     role="latéral défensif")]
            + [_p(f"DC{i}", "home", 18, y, poste="DC", role="défenseur central") for i, y in enumerate((26, 42))]
            + [_p(f"M{i}", "home", 35, y) for i, y in enumerate((14, 28, 40, 54))]
            + [_p(f"A{i}", "home", 48, y, poste="BU", role="avant-centre") for i, y in enumerate((28, 40))])
    bloc = Bloc.from_players(team)
    lb, rb = team[1], team[2]
    for ball in (Vec2(40.0, 34.0), Vec2(55.0, 34.0)):  # ballon dans l'axe : le glissement latéral est le même des deux côtés
        with_ball = (bloc.reference(lb, ball, "possession installée"), bloc.reference(rb, ball, "possession installée"))
        assert with_ball[0].x > with_ball[1].x + 3.0
        without = (bloc.reference(lb, ball, DEFENSE_PLACEE), bloc.reference(rb, ball, DEFENSE_PLACEE))
        assert without[0].x < without[1].x
        assert with_ball[0].x - without[0].x > with_ball[1].x - without[1].x + 10.0  # amplitude du piston


def test_into_lane_moves_the_search_point_into_the_half_space_only() -> None:
    assert couloirs.into_lane("home", Vec2(40.0, 30.0), 1) == Vec2(40.0, 34.0 - couloirs.HALF_SPACE_EDGE_M - 1.0)
    assert couloirs.into_lane("home", Vec2(40.0, 20.0), 1) == Vec2(40.0, 20.0)  # déjà dans le demi-espace gauche
    assert couloirs.into_lane("home", Vec2(40.0, 2.0), 1) == Vec2(40.0, 34.0 - couloirs.WIDE_EDGE_M + 1.0)
    assert couloirs.into_lane("away", Vec2(40.0, 30.0), 3) == Vec2(40.0, 34.0 - couloirs.HALF_SPACE_EDGE_M - 1.0)
