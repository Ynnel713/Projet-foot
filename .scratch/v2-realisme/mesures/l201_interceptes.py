"""L201, réserve A1 de l'expert : ballon conduit vers une ligne qu'un adversaire touche dans le pas où il la franchit.
Que devient-il ? Lancé depuis le dossier du moteur : python l201_interceptes.py DEBUT N. Jeu inchangé (relais qui note)."""
import os
import random
import sys

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
import scripts.processus  # noqa: E402,F401
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from v2engine import match  # noqa: E402


def one(i: int) -> list[tuple]:
    place, taken, state, rows = match._place_at_foot, match._touch_intercepted, {}, []

    def placed(ball, holder, now_s):
        state["out"] = place(ball, holder, now_s)
        return state["out"]

    def intercepted(ball, holder, *args, **kwargs):
        taker = taken(ball, holder, *args, **kwargs)
        if taker is not None and state.get("out") is not None:
            line, point = state["out"]
            goal = line == "but" and abs(point.y - match.GOAL_CENTER_Y) < match.GOAL_WIDTH_M / 2.0
            state["wait"] = [round(args[-1], 1), "entre les poteaux" if goal else line, holder.team, taker.team, taker.poste]
        return taker

    def seen(now_s, players, ball, scoring_team):
        case = state.get("wait")
        if case is None or now_s < case[0] + 0.05:
            return
        got = f"remise : {ball.restart.kind} pour {ball.restart.team}" if ball.restart is not None else (
            "contrôlé par " + ("l'adversaire" if any(p.name == ball.holder and p.team == case[3] for p in players) else "son équipe")
            if ball.holder is not None else None)
        if got is not None:
            rows.append((i, *case, got, scoring_team, round(now_s - case[0], 1)))
            state["wait"] = None

    match._place_at_foot, match._touch_intercepted = placed, intercepted
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(20260923 + i)
    try:
        match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0, observer=seen)
    finally:
        match._place_at_foot, match._touch_intercepted = place, taken
    return rows


if __name__ == "__main__":
    start, n = int(sys.argv[1]), int(sys.argv[2])
    with ProcessPoolExecutor(18) as pool:
        rows = [r for got in pool.map(one, range(start, start + n)) for r in got]
    print(f"{n} matchs, {len(rows)} ballons touchés par un adversaire dans le pas où ils franchissent une ligne ({len(rows) / n:.2f} par match)")
    for r in rows:
        print("  ", r)
