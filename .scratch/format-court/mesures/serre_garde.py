"""Où passe le temps de garde d'un receveur pressé (adversaire à 2-4 m à la prise), `format-court/1.04` : attente avant la première décision, première action choisie, rotation, suite. python serre_garde.py N [module.NOM=valeur]"""
import os, random, sys, statistics as st
from collections import Counter, defaultdict
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src"), os.path.dirname(os.path.abspath(__file__))]
moy = lambda v: st.fmean(v) if (v := list(v)) else float("nan")
def un(a):
    k, *reg = a; import importlib, scripts.processus, bisect
    for r in reg: n, v = r.split("="); m, n = n.split("."); setattr(importlib.import_module("v2engine." + m), n, float(v))
    from ligue1sim.clubs import load_clubs; from ligue1sim.season import CLUBS_PATH; from v2engine import match
    c = load_clubs(CLUBS_PATH, "Ligue 1"); random.seed(20260923 + k); t = match.simulate_match(c[(2 * k) % len(c)], c[(2 * k + 1) % len(c)], record_every=1); M = [x.minute for x in t.ticks]; D = defaultdict(list); L = []
    for d in t.decisions: D[d.player].append(d)
    for r in t.receptions:
        if r.poste == "GK": continue
        i = bisect.bisect_left(M, r.minute); i = next((j for j in range(i, min(len(M), i + 5)) if t.ticks[j].ball.holder == r.player), None)
        if i is None: continue
        h = next(p for p in t.ticks[i].players if p.name == r.player); d0 = min(h.position.distance_to(p.position) for p in t.ticks[i].players if p.team != h.team and p.poste != "GK")
        j = i
        while j < len(M) and t.ticks[j].ball.holder == r.player: j += 1
        suite = [d for d in D[r.player] if r.minute - 1e-6 <= d.minute <= M[min(j, len(M) - 1)] + 1e-6]
        L.append((d0, (j - i) * .1, (suite[0].minute - r.minute) * 60 if suite else None, suite[0].action if suite else "aucune", suite[0].rotation_s if suite else 0, len(suite), suite[-1].action if suite else "aucune", "1" if r.first_time else "o" if r.oriented else "n"))
    return L
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4, max_tasks_per_child=1) as e: T = [x for l in e.map(un, [(k, *sys.argv[2:]) for k in range(int(sys.argv[1]))]) for x in l]
    for nom, lo, hi in (("2-4 m", 2, 4), ("7 m +", 7, 99)):
        Q = [x for x in T if lo < x[0] <= hi]; n = len(Q) or 1; print(f"== {nom} : {n} prises, garde {moy(x[1] for x in Q):.2f} s ; décisions par prise {moy(x[5] for x in Q):.2f}")
        for a, v in Counter(x[3] for x in Q).most_common(6):
            W = [x for x in Q if x[3] == a]; print(f"   première action {a} {v / n:.0%} : décidée à {moy(x[2] or 0 for x in W):.2f} s, rotation {moy(x[4] for x in W):.2f} s, garde {moy(x[1] for x in W):.2f} s, puis finit par {[(b, f'{c / v:.0%}') for b, c in Counter(x[6] for x in W).most_common(3)]}")
        for q in "1on": W = [x for x in Q if x[7] == q]; print(f"   contrôle {q} {len(W) / n:.0%} : première décision à {moy(x[2] or 0 for x in W):.2f} s, garde {moy(x[1] for x in W):.2f} s")
