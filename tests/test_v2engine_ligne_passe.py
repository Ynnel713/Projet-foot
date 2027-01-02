"""Référence de la dernière ligne pendant la passe adverse (ticket v2-realisme/L51b, DEC-061) : pendant le vol d'une
passe adverse, la ligne garde le terme de pression lu sur le passeur et relit au contrôle du receveur ; le couvreur de
la profondeur désigné au départ reste en couverture sans nouveau tirage, tant que l'espace existe."""

from __future__ import annotations

import math

import pytest

import v2engine.bloc as bloc_module
from v2engine.ball_state import BallState
from v2engine.bloc import LINE_HEIGHT_M, LINE_TOUCHLINE_M, PRESSURE_STEP_M, Bloc
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState

BALL = Vec2(52.5, 60.0)  # ballon au centre en longueur : terme du ballon nul ; en largeur, à 26 m de l'axe
BASE_M = LINE_HEIGHT_M + LINE_TOUCHLINE_M * 26.0 / 34.0  # hauteur de la ligne sans pression


def _p(name: str, x: float, y: float, poste: str = "MC", team: str = "home") -> PlayerState:
    return PlayerState(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=Vec2(0.0, 0.0), pace=60,
                       acceleration=60, stamina=60, home_target=Vec2(x, y))


def _scene(presser: bool) -> tuple[Bloc, list[PlayerState]]:
    """4-4-2 domicile (défend x = 0) : défense à 18, milieu à 32, attaque à 45 ; passeur adverse H au ballon, receveur
    adverse R à la même hauteur dans l'autre couloir (y = 10, à plus de 9 m de tout défenseur : libre), avant-centre
    adverse S loin (x = 100) ; `presser` : un milieu à 2 m du passeur."""
    team = ([_p("GK", 5, 34, poste="GK")] + [_p(f"D{i}", 18, y, poste="DC") for i, y in enumerate((16, 28, 40, 52))]
            + [_p(f"M{i}", 32, y) for i, y in enumerate((16, 28, 40, 52))]
            + [_p(f"A{i}", 45, y, poste="BU") for i, y in enumerate((28, 40))])
    if presser:
        team[5].position = BALL + Vec2(-2.0, 0.0)
    players = [*team, _p("H", BALL.x, BALL.y, team="away"), _p("R", BALL.x, 10.0, team="away"),
               _p("S", 100.0, 34.0, poste="BU", team="away")]
    return Bloc.from_players(players), players


def _held(bloc: Bloc, players: list[PlayerState], now_s: float = 0.0) -> None:
    bloc.update(players, BallState(position=BALL, velocity=Vec2(0.0, 0.0), holder="H"), now_s)


def _flight(bloc: Bloc, players: list[PlayerState], now_s: float = 0.1, team: str = "away",
            receiver: str = "R") -> None:
    bloc.update(players, BallState(position=BALL, velocity=Vec2(0.0, -15.0), receiver=receiver,
                                   last_pass_team=team, released_by="H"), now_s)


@pytest.mark.parametrize("presser", [True, False])
def test_the_line_keeps_the_passer_reading_during_the_flight(presser: bool) -> None:
    bloc, players = _scene(presser)
    _held(bloc, players)
    before = bloc.lines["home"]
    assert math.isclose(before, BASE_M + (PRESSURE_STEP_M if presser else -PRESSURE_STEP_M))
    _flight(bloc, players)
    assert math.isclose(bloc.lines["home"], before)  # ni retour à la ligne « neutre » ni saut au départ


def test_one_readjustment_at_the_reception() -> None:
    bloc, players = _scene(presser=True)
    _held(bloc, players)
    _flight(bloc, players)
    receiver = next(p for p in players if p.name == "R")
    bloc.update(players, BallState(position=receiver.position, velocity=Vec2(0.0, 0.0), holder="R"), 0.2)
    # receveur libre, ballon à la même hauteur : une seule variation de pression (+ 5 -> - 5), et la largeur du ballon relue
    wide = LINE_TOUCHLINE_M * abs(receiver.position.y - 34.0) / 34.0
    assert math.isclose(bloc.lines["home"], LINE_HEIGHT_M + wide - PRESSURE_STEP_M)


def test_loose_ball_outside_a_pass_keeps_no_pressure_term() -> None:
    bloc, players = _scene(presser=True)
    _held(bloc, players)
    bloc.update(players, BallState(position=BALL, velocity=Vec2(0.0, 0.0)), 0.1)  # ballon libre, aucun receveur
    assert math.isclose(bloc.lines["home"], BASE_M) and "home" not in bloc.release_pressure


def test_a_pass_of_our_own_team_holds_nothing() -> None:
    bloc, players = _scene(presser=True)
    _held(bloc, players)
    bloc.update(players, BallState(position=BALL, velocity=Vec2(0.0, 0.0), holder="M1"), 0.1)  # récupération
    _flight(bloc, players, now_s=0.2, team="home", receiver="M2")
    assert "home" not in bloc.release_pressure and math.isclose(bloc.lines["home"], BASE_M)


def test_the_reading_belongs_to_the_current_possession() -> None:
    # possession adverse finie (ballon libre), puis passe adverse sans porteur lu (remise en jeu directe) : terme nul
    bloc, players = _scene(presser=True)
    _held(bloc, players)
    bloc.update(players, BallState(position=BALL, velocity=Vec2(0.0, 0.0)), 0.1)
    _flight(bloc, players, now_s=0.2)
    assert math.isclose(bloc.lines["home"], BASE_M)


def test_the_depth_cover_stays_during_the_flight_without_a_new_draw(monkeypatch) -> None:
    monkeypatch.setattr(bloc_module, "depth_read_probability", lambda player: 1.0)
    bloc, players = _scene(presser=False)
    _held(bloc, players)
    assert bloc.depth_cover == {"home": "D0"}  # ballon à droite : le défenseur gauche couvre

    def no_draw() -> float:
        raise AssertionError("aucun tirage pendant le vol")
    monkeypatch.setattr(bloc_module.PLACEMENT, "random", no_draw)
    _flight(bloc, players)
    _flight(bloc, players, now_s=0.2)
    assert bloc.depth_cover == {"home": "D0"}


def test_the_depth_cover_ends_with_the_space_and_is_not_replaced(monkeypatch) -> None:
    monkeypatch.setattr(bloc_module, "depth_read_probability", lambda player: 1.0)
    bloc, players = _scene(presser=False)
    _held(bloc, players)
    striker = next(p for p in players if p.name == "S")
    striker.position = Vec2(15.0, 34.0)  # au-delà de la ligne pendant le vol : plus de couverture
    _flight(bloc, players)
    assert bloc.depth_cover == {}
    striker.position = Vec2(100.0, 34.0)  # l'espace revient avant le contrôle : personne ne remplace le couvreur
    _flight(bloc, players, now_s=0.2)
    assert bloc.depth_cover == {}


def test_an_interception_ends_the_hold() -> None:
    bloc, players = _scene(presser=True)
    _held(bloc, players)
    _flight(bloc, players)
    bloc.update(players, BallState(position=BALL, velocity=Vec2(0.0, 0.0), holder="D1"), 0.2)  # ballon coupé
    assert "home" not in bloc.release_pressure and "home" not in bloc.depth_cover
