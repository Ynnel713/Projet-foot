"""Mesure préalable du L01 (09f) : hauteur de l'attaquant le plus avancé quand son équipe défend."""
import random
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from ligue1sim.lineup import pick_best_formation
from v2engine import match

SEED = 20260923
HIGH_ROLES = {"avant-centre", "buteur axial", "pivot"}


def prog(team, x):
    return x if team == "home" else 105.0 - x


def one(k):
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(SEED + k)
    home, away = clubs[(2 * k) % len(clubs)], clubs[(2 * k + 1) % len(clubs)]
    bins = defaultdict(list)
    roles = Counter()
    state = {"n": 0}

    def obs(now_s, players, ball, scoring):
        state["n"] += 1
        if state["n"] % 10 or not ball.holder:
            return
        holder = next((p for p in players if p.name == ball.holder), None)
        if holder is None:
            return
        team = "away" if holder.team == "home" else "home"
        fwd = [p for p in players if p.team == team and p.role in HIGH_ROLES]
        if not fwd:
            bins["aucun"].append(0)
            return
        top = max(prog(team, p.position.x) for p in fwd)
        b = prog(team, ball.position.x)
        key = "<25" if b < 25 else "25-40" if b < 40 else "40-52.5" if b < 52.5 else ">52.5"
        bins[key].append(top)
        allf = max(prog(team, p.position.x) for p in players if p.team == team and p.poste != "GK")
        bins[key + " (tout joueur)"].append(allf)

    match.simulate_match(home, away, observer=obs)
    for lu in (pick_best_formation(home), pick_best_formation(away)):
        roles[tuple(sorted(p.poste for p in lu.players if p.poste in {"BU", "ATT", "SA"}))] += 1
    return dict(bins), roles


if __name__ == "__main__":
    n = int(sys.argv[1])
    allb, roles = defaultdict(list), Counter()
    with ProcessPoolExecutor(min(n, 19)) as ex:
        for b, r in ex.map(one, range(n)):
            for k, v in b.items():
                allb[k].extend(v)
            roles.update(r)
    for k in sorted(allb):
        v = sorted(allb[k])
        if k == "aucun":
            print(k, len(v)); continue
        q = lambda f: v[int(f * (len(v) - 1))]
        print(f"{k:28s} n={len(v):6d} p10={q(.1):5.1f} p25={q(.25):5.1f} med={q(.5):5.1f} p75={q(.75):5.1f} "
              f"part<45={sum(x < 45 for x in v)/len(v):.0%} part<40={sum(x < 40 for x in v)/len(v):.0%}")
    print(roles)
