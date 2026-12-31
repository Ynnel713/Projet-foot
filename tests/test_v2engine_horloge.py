"""Horloge du match court (`format-court/01`) : 12 minutes d'écran par période, chrono sur 45, arrêtée pendant les attentes
que l'écran saute."""

from __future__ import annotations

import random
from pathlib import Path

import pytest

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from v2engine.geometry import Vec2
from v2engine.horloge import HALF_S, MATCH_MINUTES, SHOWN_DEAD_S, SHOWN_GOAL_S, PLAYBACK_SPEED, MatchClock
from v2engine.match import simulate_match
from v2engine.trace import BallSnapshot, MatchTrace


def _run(clock: MatchClock, seconds: float, dead: bool = False, scored: bool = False) -> None:
    for k in range(round(seconds * 10)):
        clock.advance(0.1, dead, scored and k == 0)


def test_twelve_minutes_on_screen_show_forty_five() -> None:
    assert MATCH_MINUTES / PLAYBACK_SPEED == pytest.approx(24.0)  # à l'écran
    clock = MatchClock()
    _run(clock, HALF_S / 2)
    assert clock.shown_s == pytest.approx(22.5 * 60) and not clock.reached()
    _run(clock, HALF_S / 2)
    assert clock.reached() and not clock.reached(2)
    _run(clock, 2 * 60 / 3.75 * PLAYBACK_SPEED + 0.1)  # deux minutes affichées : 32 s à l'écran
    assert clock.reached(2)


def test_the_screen_plays_at_the_speed_the_engine_counts_on() -> None:
    hook = Path("ui/src/hooks/useMatchPlayback.js").read_text(encoding="utf-8")
    assert f"PLAYBACK_SPEED = {PLAYBACK_SPEED};" in hook


def test_the_clock_stops_during_the_waits_the_screen_skips() -> None:
    clock = MatchClock()
    _run(clock, 30.0, dead=True)
    assert clock.played_s == pytest.approx(SHOWN_DEAD_S)
    _run(clock, 10.0)
    assert clock.played_s == pytest.approx(SHOWN_DEAD_S + 10.0)
    _run(clock, 45.0, dead=True, scored=True)  # la célébration
    assert clock.played_s == pytest.approx(SHOWN_DEAD_S + 10.0 + SHOWN_GOAL_S)
    _run(clock, 0.1)
    _run(clock, 30.0, dead=True)  # l'arrêt suivant n'hérite pas de la célébration
    assert clock.played_s == pytest.approx(2 * SHOWN_DEAD_S + 10.1 + SHOWN_GOAL_S)


def _trace(clocks, start=None) -> MatchTrace:
    trace = MatchTrace(home="A", away="B", tick_seconds=1.0, second_half_start_minute=start)
    for k, c in enumerate(clocks):
        trace.record(k / 60.0, [], BallSnapshot(position=Vec2(0.0, 0.0)), clock=c)
    return trace


def test_the_displayed_minute_follows_the_clock_and_never_slides_across_half_time() -> None:
    trace = _trace([2690.0, 2694.0, 2701.0, 0.0, 4.0], start=2.5 / 60)
    assert trace.clock_at(0.5 / 60) == (False, pytest.approx(2692.0))
    assert trace.display_minute(1.0 / 60) == "44'"
    assert trace.clock_at(2.4 / 60) == (False, 2701.0)
    assert trace.display_minute(2.0 / 60) == "45+1'"
    assert trace.clock_at(2.6 / 60) == (True, 0.0)
    assert trace.display_minute(3.0 / 60) == "45'"
    assert trace.clock_at(9.0) == (True, 4.0)  # après la dernière image
    assert trace.second_half_minute(45.0) == pytest.approx(3.0 / 60)  # première image de la 2e période
    assert trace.second_half_minute(45.05) == pytest.approx(4.0 / 60)
    assert trace.second_half_minute(70.0) == pytest.approx(4.0 / 60)  # jamais atteinte : la fin


def test_a_trace_without_clock_keeps_the_old_reading() -> None:
    assert _trace([None, None]).clock_at(0.0) is None
    assert _trace([None, None]).display_minute(67.0) == "45+23'"


def test_a_match_always_shows_ninety_minutes_whatever_its_length() -> None:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(20261231)
    trace = simulate_match(clubs[4], clubs[5], duration_minutes=1.0)
    first = [t.clock for t in trace.ticks if t.minute < trace.second_half_start_minute]
    second = [t.clock for t in trace.ticks if t.minute >= trace.second_half_start_minute]
    for clocks, added in zip((first, second), trace.added_minutes):
        assert clocks == sorted(clocks) and clocks[-1] >= 2700 + 60 * added - 100  # une image : 90 s affichées ici
    assert trace.display_minute(trace.ticks[-1].minute).startswith("90+")


def test_readers_of_the_seventieth_minute_follow_the_displayed_clock() -> None:
    from scripts import scenarios, v2_resultats
    trace = _trace([0.0, 2700.0, 0.0, 1400.0, 1500.0, 2700.0], start=1.5 / 60)  # 70e affichée : 25 min dans la 2e période
    assert v2_resultats._seventy(trace) == pytest.approx(4.0 / 60)
    assert scenarios.window_start(trace, 70.0) == pytest.approx(4.0 / 60)


def test_in_a_match_the_clock_stops_after_three_seconds_of_dead_ball_or_six_after_a_goal() -> None:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    scale = 2700.0 / 120.0
    for seed in range(18, 40):  # premier match court avec un but et trois longs arrêts : la graine change avec le moteur
        random.seed(seed)
        trace = simulate_match(clubs[0], clubs[13], duration_minutes=4.0, record_every=1)
        runs = _dead_runs(trace, scale)
        if len(runs) >= 3 and SHOWN_GOAL_S in runs:
            return
    raise AssertionError("aucun match avec un but et trois longs arrêts")


def _dead_runs(trace, scale: float) -> list[float]:
    """Temps compté par le chrono à chaque long arrêt du match, vérifié ; en jeu, le chrono avance."""
    goals, runs, k = {round(g.minute * 600) for g in trace.goals}, [], 0
    while k < len(trace.ticks):
        end = k
        while end < len(trace.ticks) and trace.ticks[end].ball.dead:
            end += 1
        same_half = end < len(trace.ticks) and trace.ticks[end].clock >= trace.ticks[k].clock
        if end - k > 100 and k > 0 and same_half:  # plus de 10 s de ballon mort, dans une même période
            shown = SHOWN_GOAL_S if any(abs(g - k) <= 1 for g in goals) else SHOWN_DEAD_S
            assert (trace.ticks[end].clock - trace.ticks[k].clock) / scale == pytest.approx(shown, abs=0.11)
            runs.append(shown)
        elif end == k and k + 1 < len(trace.ticks) and trace.ticks[k + 1].clock > trace.ticks[k].clock:
            assert (trace.ticks[k + 1].clock - trace.ticks[k].clock) / scale == pytest.approx(0.1)  # en jeu, il avance
        k = max(end, k + 1)
    return runs
