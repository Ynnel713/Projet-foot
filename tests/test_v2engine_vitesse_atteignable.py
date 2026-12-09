"""Ticket v2-realisme/L08a : le bloc et le pressing lisent la vitesse que le joueur peut encore atteindre (réserve
d'énergie 12e, réserve rapide 12f), la même que le pas de mouvement."""

from __future__ import annotations

import dataclasses
import math

from v2engine.ball_state import BallState
from v2engine.bloc import Bloc
from v2engine.condition import PlayerCondition
from v2engine.defense import DefensiveRoles, arrival_time_s
from v2engine.geometry import Vec2
from v2engine.movement import (FATIGUE_KNEE, PlayerState, energy_factor, max_speed_mps, reachable_speed_mps,
                               sprint_cap_mps, step)
from v2engine.offside import TRAP_DEPTH_M


def _p(name: str, x: float, y: float, poste: str = "MC", team: str = "home", pace: int = 60,
       energy: float = 1.0, sprint_energy: float = 1.0) -> PlayerState:
    return PlayerState(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=Vec2(0.0, 0.0), pace=pace,
                       acceleration=60, stamina=60, home_target=Vec2(x, y),
                       condition=PlayerCondition(energy=energy, sprint_energy=sprint_energy))


def test_reachable_speed_is_the_cap_of_the_movement_step() -> None:
    for energy, sprint in ((1.0, 1.0), (0.5, 1.0), (1.0, 0.2), (0.3, 0.1)):
        player = _p("A", 50.0, 34.0, pace=85, energy=energy, sprint_energy=sprint)
        expected = sprint_cap_mps(max_speed_mps(85) * energy_factor(energy), sprint)
        assert math.isclose(reachable_speed_mps(player), expected)
        # une cible lointaine, départ lancé à pleine vitesse : le pas ne dépasse jamais ce plafond
        moving = dataclasses.replace(player, velocity=Vec2(expected, 0.0))
        after = step(moving, 0.1, Vec2(100.0, 34.0), minute=80.0)
        assert after.velocity.length() <= expected + 1e-9


def test_a_full_reserve_changes_nothing() -> None:
    fresh = _p("A", 50.0, 34.0, pace=85)
    assert math.isclose(reachable_speed_mps(fresh), max_speed_mps(85))
    above_knee = _p("A", 50.0, 34.0, pace=85, energy=FATIGUE_KNEE + 0.05)
    assert math.isclose(reachable_speed_mps(above_knee), max_speed_mps(85))


def test_a_tired_player_arrives_later() -> None:
    point = Vec2(70.0, 34.0)
    fresh = _p("A", 50.0, 34.0)
    tired = _p("A", 50.0, 34.0, energy=0.2)
    out_of_breath = _p("A", 50.0, 34.0, pace=90, sprint_energy=0.0)
    assert arrival_time_s(tired, point) > arrival_time_s(fresh, point) + 0.5
    assert arrival_time_s(out_of_breath, point) > arrival_time_s(_p("A", 50.0, 34.0, pace=90), point)


def test_the_fresh_team_mate_presses_instead_of_the_exhausted_one() -> None:
    """Le presseur est celui qui arrive le premier avec ce qu'il peut encore donner : à 2 m près, le joueur vidé laisse
    la place au coéquipier frais un peu plus loin."""
    holder = _p("H", 60.0, 34.0, team="away")
    near_tired = _p("N", 52.0, 34.0, energy=0.1)
    far_fresh = _p("F", 50.0, 34.0)
    players = [holder, near_tired, far_fresh]
    roles = DefensiveRoles()
    roles.update(players, BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder="H"), None, 0.0)
    assert roles.holders[("presseur", "H")] == "F"
    rested = dataclasses.replace(near_tired, condition=PlayerCondition())
    roles = DefensiveRoles()
    roles.update([holder, rested, far_fresh], BallState(position=holder.position, velocity=Vec2(0.0, 0.0), holder="H"),
                 None, 0.0)
    assert roles.holders[("presseur", "H")] == "N"


def _line(defender_energy: float, striker_energy: float) -> float:
    """Dernière ligne à 18 m, attaquant isolé à 30 m : hauteur de la ligne de `home` (même Pace partout)."""
    team = [_p("GK", 5.0, 34.0, poste="GK", energy=defender_energy)]
    team += [_p(f"D{i}", 18.0, y, poste="DC", energy=defender_energy) for i, y in enumerate((16, 28, 40, 52))]
    team += [_p(f"M{i}", 32.0, y, energy=defender_energy) for i, y in enumerate((16, 28, 40, 52))]
    players = [*team, _p("H", 52.5, 34.0, team="away"), _p("S", 30.0, 34.0, poste="BU", team="away", energy=striker_energy)]
    bloc = Bloc.from_players(players)
    bloc.update(players, BallState(position=Vec2(52.5, 34.0), velocity=Vec2(0.0, 0.0), holder=None))
    return bloc.lines["home"]


def test_a_tired_last_line_drops_and_a_tired_striker_lets_it_hold() -> None:
    even = _line(1.0, 1.0)
    assert math.isclose(even, 30.0 + TRAP_DEPTH_M)  # mêmes vitesses : la ligne tient au-dessus de l'attaquant
    tired_line = _line(0.2, 1.0)
    assert tired_line < even - 5.0  # défenseurs vidés : la ligne redescend derrière l'attaquant frais
    assert math.isclose(_line(1.0, 0.2), even)  # attaquant vidé : la ligne n'a pas à reculer (gain nul)
    assert math.isclose(_line(0.2, 0.2), even)  # tous aussi fatigués : rien ne change
