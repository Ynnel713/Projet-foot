"""Sonde des sauts de hauteur de ligne (ticket v2-realisme/L120) : attribution d'un saut à sa cause."""

from __future__ import annotations

from scripts.sonde_hauteur_ligne import BALL_CAP, cause, components
from v2engine.ball_state import BallState
from v2engine.bloc import Bloc
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState


def _player(name: str, team: str, poste: str, x: float, y: float) -> PlayerState:
    return PlayerState(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=Vec2(0.0, 0.0), pace=60,
                       acceleration=60, stamina=60, home_target=Vec2(x, y))


def _parts(base=35.0, press=0.0, cap=60.0, name="S", state="porteur adverse"):
    return base, press, cap, cap < base + press, name, state


def test_a_jump_is_given_to_the_ball_the_pressure_or_the_cap() -> None:
    assert cause(_parts(), _parts(base=35.8)) == "ballon"
    assert cause(_parts(press=5.0), _parts(press=4.0)) == "pression : porteur pressé ou libéré"
    assert cause(_parts(press=5.0), _parts(press=0.0, state="sans porteur adverse")) \
        == "pression : passe (porteur adverse perdu ou retrouvé)"
    assert cause(_parts(cap=34.0), _parts(cap=34.0, name="T")) == "plafond : autre attaquant"
    assert cause(_parts(cap=34.0), _parts(cap=32.0)) == "plafond : même attaquant déplacé"
    assert cause(_parts(cap=36.0), _parts(cap=34.0)) == "plafond : s'applique ou cesse"


def test_the_ball_cap_of_the_l191_has_its_own_causes() -> None:
    ball = _parts(cap=30.0, name=BALL_CAP)
    assert cause(ball, _parts(cap=29.0, name=BALL_CAP)) == "plafond : ballon déplacé"
    assert cause(ball, _parts(cap=29.0)) == "plafond : passe de l'attaquant au ballon"
    assert cause(_parts(cap=60.0), ball) == "plafond : s'applique ou cesse"


def test_the_parts_give_back_the_line_of_the_engine_when_the_ball_caps_it() -> None:
    players = [_player("D0", "home", "DC", 10.0, 32.0), _player("D1", "home", "DC", 20.0, 40.0),
               _player("A0", "away", "BU", 9.0, 34.0), _player("A1", "away", "MC", 40.0, 34.0)]
    ball = BallState(position=Vec2(9.0, 34.0), velocity=Vec2(0.0, 0.0), holder="A0")
    bloc = Bloc.from_players(players)
    bloc.update(players, ball)
    base, press, cap, applied, name, _ = components(bloc, "home", players, ball, 0.0, None)
    assert applied and name == BALL_CAP
    assert bloc.lines["home"] == max(min(base + press, cap), 5.0) == 9.0


def test_the_parts_give_back_the_line_of_the_engine_when_the_ball_is_wide() -> None:
    # terme de la touche (`format-court/1.13`) : aucun plafond, la somme des termes redonne la ligne
    players = [_player("D0", "home", "DC", 20.0, 30.0), _player("D1", "home", "DC", 46.5, 60.0),
               _player("A0", "away", "BU", 60.0, 34.0), _player("A1", "away", "MC", 52.5, 60.0)]
    ball = BallState(position=Vec2(52.5, 60.0), velocity=Vec2(0.0, 0.0), holder="A1")
    bloc = Bloc.from_players(players)
    bloc.update(players, ball)
    base, press, _, applied, _, _ = components(bloc, "home", players, ball, 0.0, None)
    assert not applied and abs(bloc.lines["home"] - (base + press)) < 1e-9 and abs(base - (32.0 + 3.2 * 26.0 / 34.0)) < 1e-9
