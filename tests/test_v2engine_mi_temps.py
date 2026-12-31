"""Mi-temps dans le moteur V2 (ticket v2-coach-et-gestion-de-match/07) : arrêt à la moitié du match, replacement de
chacun à sa place de départ, engagement par l'équipe qui n'a pas engagé la 1re période, tirée au sort."""

from __future__ import annotations

import random

from ligue1sim.clubs import load_clubs
from ligue1sim.lineup import pick_best_formation
from ligue1sim.season import CLUBS_PATH
from v2engine.formation import initial_positions
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2
from v2engine.match import simulate_match
from v2engine.restart import KICKOFF


def _clubs():
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    return clubs[4], clubs[5]


def test_half_time_resets_everyone_and_the_other_team_kicks_off() -> None:
    home, away = _clubs()
    random.seed(20260932)
    trace = simulate_match(home, away, duration_minutes=2.0, record_every=1)
    half = trace.second_half_start_minute  # une minute jouée, plus le temps additionnel et les attentes sautées
    assert half >= 1.0

    kickoffs = [r for r in trace.restarts if r.kind == KICKOFF]
    first, second = kickoffs[0], next(r for r in kickoffs if r.minute == half)
    assert first.minute == 0.0 and first.team != second.team
    # dès la première image, la courte passe en retrait : un partenaire est déjà près du ballon (`format-court/03b`)
    opening = trace.ticks[0]
    near = sorted(p.position.distance_to(Vec2(PITCH_LENGTH_M / 2, PITCH_WIDTH_M / 2)) for p in opening.players if p.team == first.team)
    assert near[1] < 10.5 and near[2] < 10.5

    # première image de la 2e période (un pas de 0,1 s après le replacement) : chacun à sa place de départ
    start = {**initial_positions(pick_best_formation(home), attacking_right=True),
             **initial_positions(pick_best_formation(away), attacking_right=False)}
    center = Vec2(PITCH_LENGTH_M / 2, PITCH_WIDTH_M / 2)
    tick = next(t for t in trace.ticks if t.minute >= half)
    moved = [p.name for p in tick.players if p.position.distance_to(start[p.name]) >= 1.0]
    # l'engageur, posé sur le point central, et ses deux partenaires, derrière lui dans leur camp (`format-court/03b`)
    gaps = sorted(p.position.distance_to(center) for p in tick.players if p.name in moved)
    assert len(moved) == 3 and gaps[0] < 1.0 and all(8.0 < g < 10.5 for g in gaps[1:])
    assert {p.team for p in tick.players if p.name in moved} == {second.team}
    assert tick.ball.position.distance_to(center) < 5.0


def test_half_time_is_deterministic_for_a_given_seed() -> None:
    home, away = _clubs()
    runs = []
    for _ in range(2):
        random.seed(20260925)
        trace = simulate_match(home, away, duration_minutes=2.0)
        runs.append((trace.second_half_start_minute,
                     [(p.name, round(p.position.x, 6), round(p.position.y, 6)) for t in trace.ticks for p in t.players]))
    assert runs[0] == runs[1]


def test_first_kickoff_is_drawn_by_lot() -> None:
    home, away = _clubs()
    teams = set()
    for seed in range(10):
        random.seed(seed)
        trace = simulate_match(home, away, duration_minutes=0.05)
        teams.add(next(r.team for r in trace.restarts if r.kind == KICKOFF))
    assert teams == {"home", "away"}
