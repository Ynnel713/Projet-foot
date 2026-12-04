"""Tests du repli à la perte (ticket v2-realisme/10m1, reprise, option A du propriétaire) : à une perte dans son camp, la dernière ligne se tient à la profondeur
de repli sous le ballon (jamais sous le plancher) ; le ballon contenu (passe en retrait, réception en reculant, porteur
pressé depuis 1,5 s sans progresser) met fin au repli, et la ligne remonte à 2 m/s au plus. Une perte dans le camp adverse
garde le contre-pressing, sans repli ; une perte dans son camp n'ouvre pas de contre-pressing collectif."""

from __future__ import annotations

import dataclasses

import pytest

from v2engine.ball_state import BallState
from v2engine.bloc import (CONTAINED_PRESS_S, LINE_RISE_MPS, RETREAT_DEPTH_M, RETREAT_FLOOR_M, Bloc, gives_ground,
                           retreats_on_loss)
from v2engine.defense import DefensiveRoles
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState
from v2engine.situation import TRANSITION_DEFENSIVE, TRANSITION_OFFENSIVE


def _p(name: str, x: float, y: float, poste: str = "MC", team: str = "home", vx: float = 0.0) -> PlayerState:
    return PlayerState(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=Vec2(vx, 0.0), pace=60,
                       acceleration=60, stamina=60, home_target=Vec2(x, y))


# domicile défend x = 0 : 4-4-2 simple, défense à 18, milieu à 32, attaque à 45
HOME = ([_p("GK", 5, 34, "GK")] + [_p(f"D{i}", 18, y, "DC") for i, y in enumerate((16, 28, 40, 52))]
        + [_p(f"M{i}", 32, y) for i, y in enumerate((16, 28, 40, 52))] + [_p(f"A{i}", 45, y, "BU") for i, y in enumerate((28, 40))])


def _ball(x: float, holder: str | None) -> BallState:
    return BallState(position=Vec2(x, 34.0), velocity=Vec2(0.0, 0.0), holder=holder)


def _loss(bloc: Bloc, x: float = 45.0, rival: PlayerState | None = None) -> list[PlayerState]:
    """Domicile a le ballon à `x`, puis le perd au même endroit au profit de « R », libre (personne à 9 m)."""
    rival = rival or _p("R", x, 34.0, team="away")
    deep = _p("S", 75.0, 20.0, "BU", team="away")  # attaquant adverse loin : le piège ne limite pas la ligne
    players = [*HOME, _p("H", x, 34.0), rival, deep]
    bloc.update(players, _ball(x, "H"), 0.0)
    players = [*HOME, rival, deep]
    bloc.update(players, _ball(x, rival.name), 0.1)
    return players


def test_on_a_loss_the_line_drops_to_the_retreat_depth_under_the_ball() -> None:
    # porteur contre-pressé à la perte (M1 à 2 m) : sans repli, la ligne monterait de 5 m (porteur pressé)
    bloc = Bloc.from_players(HOME)
    presser = dataclasses.replace(HOME[6], position=Vec2(43.0, 34.0))
    players = [p if p.name != "M1" else presser for p in _loss(bloc)]
    bloc.update(players, _ball(45.0, "R"), 0.2)
    assert "home" in bloc.retreats
    assert bloc.lines["home"] == pytest.approx(45.0 - RETREAT_DEPTH_M)
    plain = Bloc.from_players(HOME)  # même scène sans perte (pas de porteur précédent) : ligne plus haute
    plain.update(players, _ball(45.0, "R"), 0.1)
    assert "home" not in plain.retreats and plain.lines["home"] > bloc.lines["home"] + 1.0


def test_the_retreat_never_takes_the_line_below_its_floor_nor_raises_it() -> None:
    bloc = Bloc.from_players(HOME)
    players = _loss(bloc, x=30.0)
    plain = Bloc.from_players(HOME)
    plain.update(players, _ball(30.0, "R"), 0.1)
    assert bloc.lines["home"] == pytest.approx(min(plain.lines["home"], max(30.0 - RETREAT_DEPTH_M, RETREAT_FLOOR_M)))
    assert bloc.lines["home"] >= RETREAT_FLOOR_M - 1e-9 or bloc.lines["home"] == pytest.approx(plain.lines["home"])


def test_the_retreat_depth_is_a_team_parameter() -> None:
    bloc = Bloc.from_players(HOME)
    bloc.retreat_depth["home"] = 22.0
    _loss(bloc)
    assert bloc.lines["home"] == pytest.approx(45.0 - 22.0)


def test_a_backward_pass_contains_the_ball_and_the_line_rises_at_most_at_the_rise_speed() -> None:
    bloc = Bloc.from_players(HOME)
    players = _loss(bloc)
    low = bloc.lines["home"]
    mate = _p("R2", 49.0, 30.0, team="away")  # 4 m plus près du but adverse (x = 105) que le passeur : passe en retrait
    assert gives_ground(mate, 105.0 - 45.0)
    players = [*players, mate]
    bloc.update(players, _ball(49.0, "R2"), 0.5)
    assert "home" not in bloc.retreats and "home" in bloc.rising
    assert bloc.lines["home"] <= low + LINE_RISE_MPS * 0.4 + 1e-9  # pas de bond
    for k in range(1, 90):  # de 20 m à environ 36 m : 8 s à 2 m/s
        before = bloc.lines["home"]
        bloc.update(players, _ball(49.0, "R2"), 0.5 + 0.1 * k)
        assert bloc.lines["home"] - before <= LINE_RISE_MPS * 0.1 + 1e-9
    assert "home" not in bloc.rising  # la ligne a rejoint sa hauteur normale
    plain = Bloc.from_players(HOME)
    plain.update(players, _ball(49.0, "R2"), 10.0)
    assert bloc.lines["home"] == pytest.approx(plain.lines["home"])


def test_a_receiver_running_back_to_his_goal_contains_the_ball() -> None:
    assert gives_ground(_p("R2", 60.0, 30.0, team="away", vx=1.0), 105.0 - 62.0)  # vers x = 105 à 1 m/s
    assert not gives_ground(_p("R2", 60.0, 30.0, team="away", vx=-1.0), 105.0 - 62.0)


def test_a_pressed_carrier_is_contained_after_the_pressing_time_only() -> None:
    bloc = Bloc.from_players(HOME)
    presser = dataclasses.replace(HOME[6], position=Vec2(43.0, 34.0))  # M1 à 2 m du porteur
    players = [p if p.name != "M1" else presser for p in _loss(bloc)]
    t = 0.1
    while t < 0.1 + CONTAINED_PRESS_S - 0.15:
        t += 0.1
        bloc.update(players, _ball(45.0, "R"), t)
        assert "home" in bloc.retreats  # pressé depuis moins de 1,5 s : toujours en repli
    for _ in range(3):
        t += 0.1
        bloc.update(players, _ball(45.0, "R"), t)
    assert "home" not in bloc.retreats and "home" in bloc.rising


def test_a_pressed_carrier_who_progresses_restarts_the_count() -> None:
    bloc = Bloc.from_players(HOME)
    players = _loss(bloc)
    t, x = 0.1, 45.0
    for _ in range(25):  # 2,5 s pressé, mais il avance de 0,5 m tous les 0,1 s (vers x = 0) : jamais contenu
        t, x = t + 0.1, x - 0.5
        carrier = _p("R", x, 34.0, team="away")
        presser = dataclasses.replace(HOME[6], position=Vec2(x - 2.0, 34.0))
        players = [presser if p.name == "M1" else carrier if p.name == "R" else p for p in players]
        bloc.update(players, _ball(x, "R"), t)
    assert "home" in bloc.retreats


def test_the_retreat_ends_with_the_transition_window_or_a_restart() -> None:
    from v2engine.restart import GOAL_KICK, Restart
    from v2engine.situation import TRANSITION_WINDOW_S
    bloc = Bloc.from_players(HOME)
    players = _loss(bloc)
    bloc.update(players, _ball(45.0, "R"), 0.1 + TRANSITION_WINDOW_S)
    assert "home" not in bloc.retreats
    bloc = Bloc.from_players(HOME)
    players = _loss(bloc)
    ball = _ball(45.0, None)
    ball.restart = Restart(kind=GOAL_KICK, team="away", spot=Vec2(100.0, 34.0), taker=None, until_s=1.0, minute=0.0)
    bloc.update(players, ball, 0.5)
    assert bloc.retreats == {} and bloc.rising == set()


def test_a_goalkeeper_catch_is_not_a_loss_in_play() -> None:
    bloc = Bloc.from_players(HOME)
    keeper = _p("K", 100.0, 34.0, "GK", team="away")
    _loss(bloc, rival=keeper)
    assert bloc.retreats == {}


def test_a_loss_in_the_opponents_half_keeps_the_counter_press_and_opens_no_retreat() -> None:
    assert retreats_on_loss("home", 52.0) and not retreats_on_loss("home", 53.0)
    assert retreats_on_loss("away", 53.0) and not retreats_on_loss("away", 52.0)
    bloc = Bloc.from_players(HOME)
    _loss(bloc, x=62.0)
    assert bloc.retreats == {}


def _defense_loss(x: float) -> DefensiveRoles:
    """Domicile perd le ballon à `x` au profit de « R » ; un milieu de domicile est à 4 m, un receveur adverse à 6 m."""
    players = [*HOME, _p("H", x, 34.0), _p("M9", x - 4.0, 36.0), _p("R", x, 34.0, team="away"),
               _p("R2", x - 6.0, 40.0, team="away")]
    defense = DefensiveRoles()
    defense.update(players, _ball(x, "H"), None, 0.0)
    defense.update([p for p in players if p.name != "H"], _ball(x, "R"), None, 0.1,
                   {"home": TRANSITION_DEFENSIVE, "away": TRANSITION_OFFENSIVE})
    return defense


def test_a_loss_in_its_own_half_starts_no_counter_press() -> None:
    assert _defense_loss(62.0).trigger_until.get("home", 0.0) > 0.1  # camp adverse : contre-pressing (ticket 10)
    assert "home" not in _defense_loss(45.0).trigger_until  # son camp : repli, personne ne suit les receveurs