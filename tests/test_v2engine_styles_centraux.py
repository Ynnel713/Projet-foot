"""Styles des défenseurs centraux (chantier v2-styles-joueurs, ticket 05) : le défenseur de zone tient sa ligne, comble
en premier la place d'un partenaire sorti et couvre la profondeur. Stoppeur et libéro relanceur : tickets 05b et 05c."""

from __future__ import annotations

import random

import pytest

from v2engine.ball_state import BallState
from v2engine.bloc import Bloc
from v2engine.defense import MARQUAGE, DefensiveRoles, _rank, own_goal
from v2engine.geometry import Vec2
from v2engine.movement import PlayerState

GOAL = own_goal("home")  # domicile défend x = 0
PLACE = Vec2(10.0, 34.0)  # place de référence du central


def _p(name: str, x: float, y: float = 34.0, poste: str = "DC", team: str = "home", role: str = "",
       intensity: float = 1.0, place: Vec2 | None = None) -> PlayerState:
    return PlayerState(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=Vec2(0.0, 0.0), pace=60,
                       acceleration=60, stamina=60, home_target=place or Vec2(x, y), role=role,
                       style_intensity=intensity)


class _Bloc:
    """Bloc de scène : la place de référence de chacun est sa `home_target`, sans erreur de placement."""

    def reference(self, player: PlayerState, ball: Vec2, situation: str, now_s: float = 0.0) -> Vec2:
        return player.home_target

    def placement_error(self, player: PlayerState, now_s: float) -> Vec2:
        return Vec2(0.0, 0.0)


def _update(players: list[PlayerState], holder: str = "H") -> DefensiveRoles:
    random.seed(0)
    holding = next(p for p in players if p.name == holder)
    defense = DefensiveRoles()
    defense.update(players, BallState(position=holding.position, velocity=Vec2(0.0, 0.0), holder=holder), _Bloc(), 0.0)
    return defense


def _role(defense: DefensiveRoles, name: str) -> tuple[str, str] | None:
    assigned = defense.assignments.get(name)
    return None if assigned is None else (assigned.role, assigned.mate)


def _dropping_scene(role: str, striker_x: float, intensity: float = 1.0, covered: bool = True) -> list[PlayerState]:
    """Porteur adverse au milieu, pressé par le milieu MC ; l'avant-centre BU décroche à `striker_x` m du but, dans le
    couloir du central ; un milieu défensif tient la place du central (`covered`) ou non, BU2 menace la profondeur."""
    players = [_p("H", 60.0, team="away", poste="MC"), _p("MC", 62.0, poste="MC", place=Vec2(52.0, 34.0)),
               _p("DC", 14.0, role=role, intensity=intensity, place=PLACE),
               _p("BU", striker_x, y=36.0, team="away", poste="BU"),
               _p("BU2", 20.0, y=50.0, team="away", poste="BU")]
    if covered:
        players.append(_p("MDC", 8.0, y=36.0, poste="MDC", place=Vec2(25.0, 34.0)))  # à 2,8 m de la place du central
    return players


# --- défenseur de zone ---------------------------------------------------------------------------------------------


@pytest.mark.parametrize("role, marks", [("défenseur central", True), ("stoppeur", True), ("défenseur de zone", False)])
def test_the_zone_defender_never_leaves_his_line_to_mark(role: str, marks: bool) -> None:
    """Attaquant dangereux (24,5 m) dont le marquage sort le central de sa ligne, place tenue par le milieu défensif :
    le central par défaut et le stoppeur le suivent ; le défenseur de zone garde sa ligne et laisse le marquage."""
    defense = _update(_dropping_scene(role, striker_x=24.5))
    assert (_role(defense, "DC") == (MARQUAGE, "BU")) is marks
    if not marks:
        assert _role(defense, "MDC") == (MARQUAGE, "BU")  # le rôle passe au suivant


def test_the_zone_defender_still_marks_inside_his_line() -> None:
    players = _dropping_scene("défenseur de zone", striker_x=18.0)  # à 8 m de sa place : pas une sortie
    assert _role(_update(players), "DC") == (MARQUAGE, "BU")


def test_the_zone_defender_comes_first_among_centre_backs_to_compensate() -> None:
    owner = _p("DC1", 10.0)
    zone, other, mdc = _p("Z", 10.0, role="défenseur de zone"), _p("S", 10.0, role="stoppeur"), _p("M", 10.0, poste="MDC")
    left_back = _p("LB", 10.0, poste="LB")
    ranks = [_rank(p, owner) for p in (mdc, zone, other, left_back)]
    assert ranks == sorted(ranks) and len(set(ranks)) == 4


def test_the_zone_defender_covers_the_depth_first() -> None:
    """Scène du ticket 10c : sans style, le défenseur le plus éloigné du ballon (D0) couvre ; un défenseur de zone de
    la dernière ligne (D2) passe avant lui."""
    team = ([_p("GK", 5, 34, poste="GK")] + [_p(f"D{i}", 18, y, role="défenseur de zone" if i == 2 else "")
                                              for i, y in enumerate((16, 28, 40, 52))]
            + [_p(f"M{i}", 32, y, poste="MC") for i, y in enumerate((16, 28, 40, 52))]
            + [_p(f"A{i}", 45, y, poste="BU") for i, y in enumerate((28, 40))])
    ball = Vec2(52.5, 60.0)
    players = [*team, _p("H", ball.x, ball.y, team="away", poste="MC"), _p("S", 100.0, 34.0, poste="BU", team="away")]
    bloc = Bloc.from_players(players)
    bloc.update(players, BallState(position=ball, velocity=Vec2(0.0, 0.0), holder="H"))
    assert bloc.depth_cover == {"home": "D2"}


def test_the_zone_defender_marks_a_dangerous_striker_nobody_else_can_mark() -> None:
    """Réserve A5 de l'expert : attaquant à 24,5 m, le défenseur de zone est le seul libre (le milieu presse) et sa sortie
    est sans danger (aucun autre attaquant près de sa place) : il le marque plutôt que de le laisser libre."""
    players = [_p("H", 60.0, team="away", poste="MC"), _p("MC", 62.0, poste="MC", place=Vec2(52.0, 34.0)),
               _p("DC", 14.0, role="défenseur de zone", place=PLACE), _p("BU", 24.5, y=36.0, team="away", poste="BU")]
    assert _role(_update(players), "DC") == (MARQUAGE, "BU")
