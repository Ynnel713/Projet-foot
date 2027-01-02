"""Tests de la borne du ballon sur la dernière ligne sans ballon (ticket v2-realisme/L191, DEC-234) : la place prévue de
la ligne ne se tient jamais plus loin de son but que le ballon (loi 11 : un attaquant derrière le ballon est toujours en
jeu) ; écart nul, aucune constante ; le plafond de l'attaquant le plus avancé (piège du hors-jeu) et le plancher de 5 m
restent ; loin du but, rien ne change."""

from __future__ import annotations

import math

import pytest

from v2engine.ball_state import BallState
from v2engine.bloc import BLOCK_SHIFT, LINE_HEIGHT_M, LINE_TOUCHLINE_M, PRESSURE_STEP_M, Bloc
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState
from v2engine.offside import TRAP_DEPTH_M, clamp_to_onside, offside_line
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
    # ballon à 9 m, porteur pressé (défenseur à 2 m) : sans la borne, 9,6 m, devant le ballon ; avec elle, 9 m
    assert _before(9.0, PRESSURE_STEP_M) > 9.0
    for side in ("home", "away"):
        assert math.isclose(_line(9.0, holder_gap=2.0, side=side)[1], 9.0)


def test_the_floor_of_five_metres_still_holds_when_the_ball_is_on_the_goal_line() -> None:
    for side in ("home", "away"):
        assert math.isclose(_line(3.0, side=side)[1], 5.0)


def test_far_from_goal_the_line_is_unchanged() -> None:
    # ballon à 40 m, porteur ni pressé ni libre : 24,1 m, sous le ballon, la borne n'agit pas
    for side in ("home", "away"):
        assert math.isclose(_line(40.0, side=side)[1], _before(40.0))
        assert math.isclose(_line(40.0, holder_gap=2.0, side=side)[1], _before(40.0, PRESSURE_STEP_M))


def test_the_offside_trap_is_kept_under_the_ball() -> None:
    # attaquant à 7 m, ballon à 9 m : le plafond (7 + 5 = 12 m) laisserait la ligne au-dessus du ballon ; elle se
    # tient au ballon, toujours au-dessus de l'attaquant : il reste pris dans le piège
    _, line = _line(9.0, holder_gap=2.0, striker_x=7.0)
    assert math.isclose(line, 9.0)
    assert line > 7.0 and line < 7.0 + TRAP_DEPTH_M
    # attaquant à 18 m, ballon à 35 m : le plafond (23 m) passe sous la hauteur du ballon et de la pression (26,0 m)
    # et sous le ballon : il décide, comme avant le L191
    _, line = _line(35.0, holder_gap=2.0, striker_x=18.0)
    assert math.isclose(line, 18.0 + TRAP_DEPTH_M)


def test_the_line_has_no_jump_as_the_ball_comes_towards_goal() -> None:
    lines = [_line(i / 10.0, holder_gap=None)[1] for i in range(0, 401)]
    assert all(abs(b - a) <= 0.1 * max(1.0, BLOCK_SHIFT[0]) + 1e-9 for a, b in zip(lines, lines[1:]))
    assert all(line <= max(i / 10.0, 5.0) + 1e-9 for i, line in enumerate(lines))


def test_the_deepest_place_follows_a_carrier_running_at_goal_teamwork_sets_the_delay() -> None:
    """Porteur qui conduit de 20 à 7 m (6 m/s) : la place du défenseur le plus bas reste au ballon ou derrière lui ;
    celle d'un défenseur au Teamwork faible suit avec son retard (`line_lag_s`), la faille portée par l'attribut."""
    team = _team()
    alert, late = team[2], team[3]
    alert.attributes = {"Teamwork": 99, "Positioning": 99}
    late.attributes = {"Teamwork": 11, "Positioning": 99}
    bloc = None
    behind_late = []
    for step in range(23):
        ball_x, now = 20.0 - 0.6 * step, 0.1 * step
        bloc, _ = _line(ball_x, bloc=bloc, team=team, now_s=now)
        ball = Vec2(ball_x, 34.0)
        assert bloc.reference(alert, ball, DEFENSE_PLACEE, now).x <= ball_x + 1e-9
        behind_late.append(bloc.reference(late, ball, DEFENSE_PLACEE, now).x - ball_x)
    assert max(behind_late) > 1.0  # le retardataire voit une ligne d'il y a 1,5 s : encore devant le ballon


# --- Hauteur de ligne lue sur le réel (`format-court/1.13`) ----------------------------------------------------


def _height(ball_y: float, side: str = "home", receiver: bool = False, ball_x: float = 52.5) -> float:
    """Ligne de `side`, ballon à `ball_x` m du but défendu et à la largeur `ball_y`, porteur neutre (défenseur à 6 m) ou,
    avec `receiver`, passe adverse en vol vers lui."""
    team = _team(side)
    def x(v: float) -> float:
        return v if side == "home" else 105.0 - v
    for p in team:
        if p.poste != "GK":
            p.position = Vec2(x(60.0), 68.0 - ball_y if abs(ball_y - 34.0) > 20.0 else 5.0)
    team[1].position = Vec2(x(ball_x - 6.0), ball_y)
    rival = "away" if side == "home" else "home"
    players = [*team, _p("H", x(ball_x), ball_y, team=rival), _p("S", x(90.0), 30.0, poste="BU", team=rival)]
    ball = BallState(position=Vec2(x(ball_x), ball_y), velocity=Vec2(0.0, 0.0), holder=None if receiver else "H")
    if receiver:
        ball.receiver, ball.last_pass_team = "H", rival
    bloc = Bloc.from_players(players)
    bloc.update(players, ball)
    return bloc.lines[side]


def test_the_line_stands_higher_when_the_ball_is_wide_in_proportion_and_on_both_sides() -> None:
    for side in ("home", "away"):
        assert math.isclose(_height(34.0, side), LINE_HEIGHT_M)
        for wide in (0.0, 68.0):
            assert math.isclose(_height(wide, side), LINE_HEIGHT_M + LINE_TOUCHLINE_M)
        for half in (17.0, 51.0):
            assert math.isclose(_height(half, side), LINE_HEIGHT_M + LINE_TOUCHLINE_M / 2.0)


def test_the_wide_term_holds_during_a_pass_in_flight() -> None:
    assert math.isclose(_height(64.0, receiver=True), _height(64.0))


def test_the_line_moves_without_a_jump_as_the_ball_crosses_the_pitch() -> None:
    lines = [_height(y / 2.0) for y in range(0, 137)]
    assert all(abs(b - a) <= 0.5 * LINE_TOUCHLINE_M / 34.0 + 1e-9 for a, b in zip(lines, lines[1:]))


def test_the_line_law_is_the_one_read_on_real_matches() -> None:
    # 20 matchs SkillCorner, ballon à 25-85 m de son but : 32,0 + 0,66 x (ballon - 52,5) + 3,2 ballon sur la touche (DEC-400)
    assert (LINE_HEIGHT_M, BLOCK_SHIFT[0], LINE_TOUCHLINE_M) == (32.0, 0.63, 3.2)
    assert math.isclose(_height(34.0, ball_x=42.5), 32.0 - 6.3)


@pytest.mark.parametrize("slow", [False, True])
def test_a_striker_holding_his_place_onside_lets_the_line_climb_back_and_settle(slow: bool) -> None:
    """Ligne partie 12 m trop bas, attaquant qui tient sa place au ras d'elle : elle remonte à sa hauteur et s'y pose, sans
    aller et retour ; des défenseurs un peu plus lents que lui n'y changent rien (le piège de 5 m couvre son avance)."""
    team = _team()
    striker, holder = _p("S", 90.0, 30.0, poste="BU", team="away"), _p("H", 52.5, 34.0, team="away")
    for p in team:
        p.pace = 50 if slow else 60
    striker.pace = 75 if slow else 60
    back, heights = 20.0, []
    for _ in range(200):
        for p in team:
            if p.poste == "DC":
                p.position = Vec2(back, p.position.y)
        team[5].position = Vec2(46.5, 34.0)  # un milieu à 6 m du porteur : pression neutre
        place = clamp_to_onside("away", Vec2(10.0, 30.0), offside_line("away", holder.position, team) or 0.0)
        striker.position = place
        players = [*team, holder, striker]
        bloc = Bloc.from_players(players)
        bloc.update(players, BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder="H"))
        back += max(-0.4, min(0.4, bloc.lines["home"] - back))  # 4 m/s au plus
        heights.append(back)
    assert all(b >= a - 1e-9 for a, b in zip(heights, heights[1:]))
    assert math.isclose(heights[-1], LINE_HEIGHT_M, abs_tol=0.01)
