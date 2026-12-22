"""Tests de la borne du ballon sur la dernière ligne sans ballon (ticket v2-realisme/L191, DEC-234) : la place prévue de
la ligne ne se tient jamais plus loin de son but que le ballon (loi 11 : un attaquant derrière le ballon est toujours en
jeu) ; écart nul, aucune constante ; le plafond de l'attaquant le plus avancé (piège du hors-jeu) et le plancher de 5 m
restent ; loin du but, rien ne change."""

from __future__ import annotations

import math

from v2engine.ball_state import BallState
from v2engine.bloc import BLOCK_SHIFT, LINE_HEIGHT_M, PRESSURE_STEP_M, Bloc
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState
from v2engine.offside import TRAP_DEPTH_M
from v2engine.situation import DEFENSE_PLACEE


def _p(name: str, x: float, y: float, poste: str = "MC", team: str = "home", **attrs: int) -> PlayerState:
    return PlayerState(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=Vec2(0.0, 0.0), pace=60,
                       acceleration=60, stamina=60, home_target=Vec2(x, y), attributes=attrs or None)


def _team(side: str = "home") -> list[PlayerState]:
    """4-4-2 simplifiée de l'équipe qui défend (défense à 18 m de son but, milieu à 32, attaque à 45)."""
    def x(v: float) -> float:
        return v if side == "home" else 105.0 - v
    prefix = "" if side == "home" else "B"
    return ([_p(f"{prefix}GK", x(5), 34, poste="GK", team=side)]
            + [_p(f"{prefix}D{i}", x(18), y, poste="DC", team=side) for i, y in enumerate((16, 28, 40, 52))]
            + [_p(f"{prefix}M{i}", x(32), y, team=side) for i, y in enumerate((16, 28, 40, 52))]
            + [_p(f"{prefix}A{i}", x(45), y, poste="BU", team=side) for i, y in enumerate((28, 40))])


def _line(ball_x: float, holder_gap: float | None = 6.0, striker_x: float | None = None, side: str = "home",
          bloc: Bloc | None = None, team: list[PlayerState] | None = None, now_s: float = 0.0) -> tuple[Bloc, float]:
    """Hauteur de la dernière ligne sans ballon de `side` (depuis son but), porteur adverse au ballon (`ball_x` mesuré
    depuis le but défendu) et un défenseur à `holder_gap` m de lui (None : ballon libre, pas de porteur) ;
    `striker_x` : un autre attaquant adverse, plus près du but (depuis le but défendu)."""
    def x(v: float) -> float:
        return v if side == "home" else 105.0 - v
    rival = "away" if side == "home" else "home"
    team = team if team is not None else _team(side)
    for p in team:
        if p.poste != "GK":
            p.position = Vec2(x(60.0), 5.0)  # loin du ballon : ni pressé ni libre se lit sur le défenseur ci-dessous
    if holder_gap is not None:
        team[1].position = Vec2(x(ball_x + holder_gap), 34.0)
    holder = _p("H", x(ball_x), 34.0, team=rival)
    rivals = [holder, _p("S", x(striker_x if striker_x is not None else 90.0), 30.0, poste="BU", team=rival)]
    players = [*team, *rivals]
    bloc = bloc if bloc is not None else Bloc.from_players(players)
    bloc.update(players, BallState(position=Vec2(x(ball_x), 34.0), velocity=Vec2(0.0, 0.0),
                                   holder=None if holder_gap is None else "H"), now_s)
    return bloc, bloc.lines[side]


def _before(ball_x: float, pressure: float = 0.0) -> float:
    """Hauteur d'avant le L191 (terme du ballon + pression), sans plafond actif."""
    return LINE_HEIGHT_M + (ball_x - 52.5) * BLOCK_SHIFT[0] + pressure


def test_a_pressed_carrier_near_goal_no_longer_pulls_the_line_ahead_of_the_ball() -> None:
    # ballon à 18 m, porteur pressé (défenseur à 2 m) : avant, 17,75 + 5 = 22,75 m, devant le ballon ; maintenant 18 m
    assert _before(18.0, PRESSURE_STEP_M) > 18.0
    for side in ("home", "away"):
        assert math.isclose(_line(18.0, holder_gap=2.0, side=side)[1], 18.0)


def test_the_floor_of_five_metres_still_holds_when_the_ball_is_on_the_goal_line() -> None:
    for side in ("home", "away"):
        assert math.isclose(_line(3.0, side=side)[1], 5.0)


def test_far_from_goal_the_line_is_unchanged() -> None:
    # ballon à 40 m, porteur ni pressé ni libre : 28,75 m, sous le ballon, la borne n'agit pas
    for side in ("home", "away"):
        assert math.isclose(_line(40.0, side=side)[1], _before(40.0))
        assert math.isclose(_line(40.0, holder_gap=2.0, side=side)[1], _before(40.0, PRESSURE_STEP_M))


def test_the_offside_trap_is_kept_under_the_ball() -> None:
    # attaquant à 15 m, ballon à 18 m : le plafond (15 + 5 = 20 m) laisserait la ligne au-dessus du ballon ; elle se
    # tient au ballon, toujours au-dessus de l'attaquant : il reste pris dans le piège
    _, line = _line(18.0, holder_gap=2.0, striker_x=15.0)
    assert math.isclose(line, 18.0)
    assert line > 15.0 and line < 15.0 + TRAP_DEPTH_M
    # attaquant à 22 m, ballon à 35 m : le plafond (27 m) passe sous la hauteur du ballon et de la pression (31,25 m)
    # et sous le ballon : il décide, comme avant le L191
    _, line = _line(35.0, holder_gap=2.0, striker_x=22.0)
    assert math.isclose(line, 22.0 + TRAP_DEPTH_M)


def test_the_line_has_no_jump_as_the_ball_comes_towards_goal() -> None:
    lines = [_line(i / 10.0, holder_gap=None)[1] for i in range(0, 401)]
    assert all(abs(b - a) <= 0.1 * max(1.0, BLOCK_SHIFT[0]) + 1e-9 for a, b in zip(lines, lines[1:]))
    assert all(line <= max(i / 10.0, 5.0) + 1e-9 for i, line in enumerate(lines))


def test_the_deepest_place_follows_a_carrier_running_at_goal_teamwork_sets_the_delay() -> None:
    """Porteur qui conduit de 30 à 15 m (6 m/s) : la place du défenseur le plus bas reste au ballon ou derrière lui ;
    celle d'un défenseur au Teamwork faible suit avec son retard (`line_lag_s`), la faille portée par l'attribut."""
    team = _team()
    alert, late = team[2], team[3]
    alert.attributes = {"Teamwork": 99, "Positioning": 99}
    late.attributes = {"Teamwork": 11, "Positioning": 99}
    bloc = None
    behind_late = []
    for step in range(26):
        ball_x, now = 30.0 - 0.6 * step, 0.1 * step
        bloc, _ = _line(ball_x, bloc=bloc, team=team, now_s=now)
        ball = Vec2(ball_x, 34.0)
        assert bloc.reference(alert, ball, DEFENSE_PLACEE, now).x <= ball_x + 1e-9
        behind_late.append(bloc.reference(late, ball, DEFENSE_PLACEE, now).x - ball_x)
    assert max(behind_late) > 1.0  # le retardataire voit une ligne d'il y a 1,5 s : encore devant le ballon
