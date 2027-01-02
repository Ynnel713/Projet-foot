"""Le marqueur ne suit pas derrière la ligne un attaquant hors-jeu (`format-court/1.05`) : il tient la profondeur de sa place."""

from __future__ import annotations

import random

import pytest

from v2engine.anticipation import reaction_delay_s
from v2engine.ball_state import BallState
from v2engine.defense import MARQUAGE, DefensiveRoles
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2
from v2engine.movement import PlayerState

LINE_X = 22.0


class _Bloc:
    """La place de référence de chacun est sa `home_target`, sans erreur de placement."""

    def reference(self, player, ball, situation, now_s=0.0):
        return player.home_target

    def placement_error(self, player, now_s):
        return Vec2(0.0, 0.0)


def _p(name, x, y, poste, team="home", mirror=False):
    at = Vec2(PITCH_LENGTH_M - x, PITCH_WIDTH_M - y) if mirror else Vec2(x, y)
    team = {"home": "away", "away": "home"}[team] if mirror else team
    return PlayerState(name=name, team=team, poste=poste, position=at, velocity=Vec2(0.0, 0.0), pace=60, acceleration=60, stamina=60,
                       home_target=at)


def _scene(attackers, mirror=False, ball_x=38.0, defenders=()):
    """Domicile défend x = 0 : gardien, quatre défenseurs sur la ligne, deux milieux devant ; l'adversaire tient le ballon."""
    spots = {"GK": (3.0, 34.0, "GK"), "LB": (LINE_X, 56.0, "LB"), "DCg": (LINE_X, 41.0, "DC"), "DCd": (LINE_X, 27.0, "DC"), "RB": (LINE_X, 12.0, "RB"),
             "MC": (34.0, 36.0, "MC"), "MDC": (30.0, 34.0, "MDC"), **dict(defenders)}
    return [_p(n, x, y, q, mirror=mirror) for n, (x, y, q) in spots.items()] \
        + [_p("H", ball_x, 34.0, "MC", "away", mirror), _p("GKa", 101.0, 34.0, "GK", "away", mirror)] \
        + [_p(n, x, y, "BU", "away", mirror) for n, (x, y) in attackers.items()]


def _play(players, times=(0.0, 2.0), bloc=True, roles=None, **ball):
    random.seed(0)
    holder = next(p for p in players if p.name == "H")
    roles = roles or DefensiveRoles()
    state = BallState(position=holder.position, velocity=Vec2(0.0, 0.0), **{"holder": "H", **ball})
    for now in times:
        roles.update(players, state, _Bloc() if bloc else None, now)
    return roles


def _marker(roles, attacker):
    """(nom, cible) de celui qui marque `attacker`."""
    return next((n, a.target) for n, a in roles.assignments.items() if a.role == MARQUAGE and a.mate == attacker)


@pytest.mark.parametrize("mirror", [False, True])
def test_he_holds_the_line_against_an_offside_attacker(mirror):
    players = _scene({"BU": (17.0, 41.0)}, mirror)
    name, target = _marker(_play(players), "BU")
    line = PITCH_LENGTH_M - LINE_X if mirror else LINE_X
    assert name == "DCg" and target.x == pytest.approx(line)
    assert abs(target.y - next(p for p in players if p.name == "BU").position.y) < 3.0  # en largeur, il reste face à lui


def test_he_still_marks_goal_side_an_attacker_who_is_onside():
    _, target = _marker(_play(_scene({"BU": (23.0, 41.0)})), "BU")
    assert target.x < 23.0 - 1.0


def test_an_attacker_behind_the_ball_is_followed():
    _, target = _marker(_play(_scene({"BU": (17.0, 41.0)}, ball_x=16.0)), "BU")
    assert target.x < 17.0  # à hauteur ou derrière le ballon, il n'est jamais hors-jeu


def test_an_attacker_played_onside_by_another_defender_is_followed():
    late = {"RB": (14.0, 12.0, "RB")}  # un latéral resté bas remet tout le monde en jeu
    _, target = _marker(_play(_scene({"BU": (17.0, 41.0)}, defenders=late)), "BU")
    assert target.x < 17.0


def test_two_markers_step_up_together():
    roles = _play(_scene({"BU1": (17.0, 41.0), "BU2": (17.0, 27.0)}))
    assert [_marker(roles, n)[1].x for n in ("BU1", "BU2")] == pytest.approx([LINE_X, LINE_X])


def test_a_marker_following_an_onside_attacker_frees_the_other():
    """BU1, en jeu derrière le ballon, attire son marqueur au fond : BU2 redevient en jeu, son marqueur le suit."""
    roles = _play(_scene({"BU1": (21.9, 41.0), "BU2": (20.5, 27.0)}))
    deep = _marker(roles, "BU1")[1].x
    assert deep < 20.5 and _marker(roles, "BU2")[1].x < 20.5


def test_he_needs_his_reaction_time_to_step_up_and_drops_at_once():
    players = _scene({"BU": (17.0, 41.0)})
    marker = next(p for p in players if p.name == "DCg")
    delay = reaction_delay_s(marker)
    assert _marker(_play(players, (0.0, 0.9 * delay)), "BU")[1].x < 17.0
    roles = _play(players, (0.0, 1.1 * delay))
    assert _marker(roles, "BU")[1].x == pytest.approx(LINE_X)
    attacker = next(p for p in players if p.name == "BU")
    attacker.position = Vec2(23.0, 41.0)  # revenu en jeu : côté but tout de suite
    assert _marker(_play(players, (1.2 * delay,), roles=roles), "BU")[1].x < 22.0


@pytest.mark.parametrize(("flagged", "holds"), [({"BU"}, True), (set(), False)])
def test_once_the_pass_is_gone_only_a_flagged_attacker_is_left(flagged, holds):
    players = _scene({"BU": (17.0, 41.0), "R": (30.0, 20.0)})
    roles = _play(players, holder=None, receiver="R", last_pass_team="away", offside_watch=flagged)
    assert (_marker(roles, "BU")[1].x == pytest.approx(LINE_X)) is holds


def test_without_a_bloc_nothing_changes():
    assert _marker(_play(_scene({"BU": (17.0, 41.0)}), bloc=False), "BU")[1].x < 17.0


def test_a_midfielder_who_marks_has_no_line_to_hold():
    near = {"DCg": (LINE_X, 56.0, "DC"), "LB": (LINE_X, 66.0, "LB"), "MDC": (17.5, 41.0, "MDC"), "M2": (28.0, 30.0, "MC")}
    name, target = _marker(_play(_scene({"BU": (17.0, 41.0)}, defenders=near)), "BU")
    assert name == "MDC" and target.x < 17.0


def test_the_press_follower_is_not_concerned():
    """Pressing d'équipe : le suiveur ferme la passe, côté ballon ; il n'est pas dans la règle."""
    players = _scene({"R": (40.0, 41.0)}, ball_x=45.0, defenders={"MC": (43.0, 42.0, "MC"), "MDC": (46.0, 33.0, "MDC")})
    roles = _play(players, roles=DefensiveRoles(trigger_until={"home": 1e9}, follows={p.name: True for p in players}))
    assert roles.holding == {} and any(a.mate == "R" for a in roles.assignments.values())


def test_same_scene_same_roles():
    first, second = (_play(_scene({"BU1": (17.0, 41.0), "BU2": (20.5, 27.0)})) for _ in range(2))
    assert first.assignments == second.assignments
