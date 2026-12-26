"""Ballons libres sortis entre les poteaux sans but (L201, constat de Fred) : hauteur et dernier événement."""
import os, random, sys
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
import scripts.processus  # noqa: F401
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from v2engine import match


def play(i):
    clubs, real, out = load_clubs(CLUBS_PATH, "Ligue 1"), match._ball_out, []

    def relay(ball, line, point, *a, **k):
        if line == "but" and abs(point.y - match.GOAL_CENTER_Y) < match.GOAL_WIDTH_M / 2.0:
            e = ball.log.events[-1]
            shot = trace_shot(ball)
            out.append((i, "sous la barre" if ball.z < 2.44 else "au-dessus", e.kind, e.detail, shot, round(ball.z, 1)))
        return real(ball, line, point, *a, **k)

    def trace_shot(ball):
        return "tir" if ball.shot_flight is not None else ""
    match._ball_out = relay
    try:
        random.seed(20260923 + i)
        match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0)
    finally:
        match._ball_out = real
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(18) as pool:
        rows = [r for g in pool.map(play, range(9400, 9418)) for r in g]
    print(len(rows), "sur 18 matchs")
    for key, n in Counter((r[1], r[2], r[3], r[4]) for r in rows).most_common(30):
        print(n, key)
