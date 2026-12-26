"""Diagnostic : quand l'attaquant de pointe est sous 45 m, ballon adverse à moins de 25 m de son but, que fait-il ?"""
import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from v2engine import match
from v2engine.bloc import STAY_HIGH_POSTES, STAY_HIGH_ROLES

SEED = 20260923


def prog(team, x):
    return x if team == "home" else 105.0 - x


def one(k):
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(SEED + k)
    t = match.simulate_match(clubs[(2 * k) % len(clubs)], clubs[(2 * k + 1) % len(clubs)])
    acts, n = Counter(), Counter()
    first = t.ticks[0].players
    outlets = {}
    for team in ("home", "away"):
        fw = [p for p in first if p.team == team and p.poste in STAY_HIGH_POSTES and p.role in STAY_HIGH_ROLES]
        if fw:
            outlets[team] = min(fw, key=lambda p: (-prog(team, p.position.x), p.name)).name
    for tick in t.ticks:
        h = tick.ball.holder
        if not h:
            continue
        hp = next((p for p in tick.players if p.name == h), None)
        if hp is None:
            continue
        team = "away" if hp.team == "home" else "home"
        if team not in outlets or prog(team, tick.ball.position.x) >= 25:
            continue
        o = next(p for p in tick.players if p.name == outlets[team])
        n["total"] += 1
        if prog(team, o.position.x) < 45:
            n["sous 45"] += 1
            a = o.intention.action if o.intention else "?"
            acts[a] += 1
            band = "40-45" if prog(team, o.position.x) >= 40 else "<40"
            acts[a + " | " + band] += 1
    return acts, n


if __name__ == "__main__":
    n = int(sys.argv[1])
    acts, tot = Counter(), Counter()
    with ProcessPoolExecutor(min(n, 19)) as ex:
        for a, t in ex.map(one, range(n)):
            acts.update(a)
            tot.update(t)
    print(tot, f"part sous 45 : {tot['sous 45'] / tot['total']:.0%}")
    for k, v in acts.most_common(30):
        print(f"{v:6d} {v / tot['sous 45']:.0%}  {k}")
