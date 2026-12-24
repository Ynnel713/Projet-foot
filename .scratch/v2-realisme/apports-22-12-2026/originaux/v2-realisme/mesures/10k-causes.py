import json, glob, sys, math, statistics as S
from collections import Counter, defaultdict
d, var = sys.argv[1], sys.argv[2]; team = sys.argv[3] if len(sys.argv) > 3 else None
pc = lambda l: round(100*sum(l)/len(l)) if l else None
g = defaultdict(lambda: defaultdict(list)); who = defaultdict(Counter); ep = defaultdict(list); epz = []
for f in sorted(glob.glob(f"{d}/{var}-*.json")):
    prev = None; seq = []
    for r in json.load(open(f))["rows"]:
        if team and r["team"] != team: continue
        h = next(a for a in r["at"] if a[0] == r["h"]); k = "1 <25" if h[2] < 25 else "2 25-40" if h[2] < 40 else "3 40-60" if h[2] < 60 else "4 >60"
        q = g[k]; deep = min(a[2] for a in r["at"])
        q["ligne prevue devant le ballon"].append(r["line"] > h[2]); q["ligne prevue au-dessus de l'attaquant le plus avance"].append(r["line"] > deep+.5)
        q["marge ligne-attaquant"].append(r["line"]-deep); q[f"situation {r['sit']}"].append(1)
        q["vitesse porteur m/s"].append(h[4]); beh = [a for a in r["df"] if a[2] > h[2] and a[4] in ("replacement", "repli")]
        q["depasses par le ballon (joueurs)"].append(sum(a[2] > h[2] for a in r["df"])); q["vitesse des depasses m/s"] += [a[8] for a in beh]
        back = [a for a in r["df"] if a[1] in ("DC", "LB", "RB")]
        if len(back) >= 3:
            m = S.median(a[2] for a in back); w = max(back, key=lambda a: abs(a[2]-m))
            if max(a[2] for a in back)-min(a[2] for a in back) > 10: who[k][w[4]+(" (trop haut)" if w[2] > m else " (trop bas)")] += 1
print("==", var, team or "")
for k in sorted(g):
    q = g[k]; n = len(q["marge ligne-attaquant"]); print(k, "n", n)
    for m, l in q.items():
        if m.startswith("situation"): print("   ", m, round(100*len(l)/n), "%")
        elif m.startswith("ligne"): print("   ", m, pc(l), "%")
        else: print("   ", m, "moyenne", round(S.mean(l), 1), "mediane", round(S.median(l), 1))
    t = sum(who[k].values()); print("    qui casse la ligne :", {a: round(100*b/t) for a, b in who[k].most_common(6)})
