import json, glob, sys, math, statistics as S
from collections import Counter, defaultdict
d, var = sys.argv[1], sys.argv[2]; team = sys.argv[3] if len(sys.argv) > 3 else None
rows, shots = [], []
for f in sorted(glob.glob(f"{d}/{var}-*.json")):
    j = json.load(open(f)); rows += [r for r in j["rows"] if not team or r["team"] == team]; shots += [s for s in j["shots"] if not team or s[0] == team]
G = (0, 34); dist = lambda a, b: math.hypot(a[0]-b[0], a[1]-b[1]); med = lambda l: S.median(l) if l else float("nan")
pc = lambda l: 100*sum(l)/len(l) if l else float("nan")
print(f"== {var} {team or 'deux equipes'} : {len(rows)} instants")
z = lambda x: "1 ballon <25 m" if x < 25 else "2 25-40 m" if x < 40 else "3 40-60 m" if x < 60 else "4 >60 m"
g = defaultdict(lambda: defaultdict(list)); roles = defaultdict(Counter); far = defaultdict(list); pas = defaultdict(list)
for r in rows:
    h = next(a for a in r["at"] if a[0] == r["h"]); k = z(h[2]); q = g[k]; pos = [(a[2], a[3]) for a in r["df"]]; H = (h[2], h[3])
    back = [a for a in r["df"] if a[1] in ("DC", "LB", "RB")]; dc = [a for a in back if a[1] == "DC"]
    q["presseur (m)"].append(min(dist(p, H) for p in pos)); q["% porteur a 5 m+ libre"].append(q["presseur (m)"][-1] > 5)
    near = [a for a in r["at"] if a[0] != r["h"] and a[2] < min(40, h[2]+15)]
    fr = [min(dist(p, (a[2], a[3])) for p in pos) for a in near]
    q["attaquants a 40 m du but"].append(len(near)); q["% attaquants libres 5 m+"] += [x > 5 for x in fr]; q["% instants 1+ attaquant libre 8 m+"].append(any(x > 8 for x in fr))
    q["% attaquants sans defenseur cote but a 5 m"] += [not any(p[0] < a[2]+1 and dist(p, (a[2], a[3])) < 5 for p in pos) for a in near]
    q["% instants attaquant derriere toute la defense"].append(any(a[2] < min(p[0] for p in pos) for a in near))
    if len(back) >= 3:
        ys = sorted(a[3] for a in back); q["plus grand ecart lateral entre 2 defenseurs (m)"].append(max(b-a for a, b in zip(ys, ys[1:])))
        xs = [a[2] for a in back]; q["ligne cassee : profondeur (m)"].append(max(xs)-min(xs)); q["% ligne cassee 10 m+"].append(max(xs)-min(xs) > 10)
        rx = [a[6] for a in back]; ry = sorted(a[7] for a in back); q["  meme ligne, places prevues : profondeur"].append(max(rx)-min(rx)); q["  meme ligne, places prevues : ecart lateral"].append(max(b-a for a, b in zip(ry, ry[1:])))
    q["% axe vide (aucun DC a 12 m de l'axe, entre ballon et but)"].append(not any(abs(a[3]-34) < 12 and a[2] < h[2] for a in dc))
    q["ballon : defenseurs derriere"].append(sum(p[0] < h[2] for p in pos))
    for a in back:
        roles[(k, a[1] if a[1] == "DC" else "lat")][a[4]] += 1; far[(k, a[4])].append(dist((a[2], a[3]), (a[6], a[7])))
    for a in r["df"]:
        if a[4] in ("replacement",):
            n = min((dist((a[2], a[3]), (b[2], b[3])) for b in near), default=99)
            free = [b for b in near if min(dist(p, (b[2], b[3])) for p in pos) > 5 and dist((a[2], a[3]), (b[2], b[3])) < 12]
            if a[2] < 45: pas[k].append((a[8] < 1.5, bool(free)))
keys = list(next(iter(g.values())))
zs = sorted(g); print(f"{'':62s}" + "".join(f"{x:>16s}" for x in zs))
print(f"{'instants':62s}" + "".join(f"{len(g[x]['presseur (m)']):16d}" for x in zs))
for m in keys:
    print(f"{m:62s}" + "".join(f"{(pc if '%' in m else (S.mean if m.startswith(('ball','att')) else med))(g[x][m]):16.1f}" for x in zs))
print("-- roles des centraux et lateraux, % du temps, et distance mediane a la place prevue")
for k in sorted(roles): t = sum(roles[k].values()); print(k, {a: round(100*n/t) for a, n in roles[k].most_common(6)})
for k in sorted(far): 
    if len(far[k]) > 80: print("  ", k, round(med(far[k]), 1), "m ; 10 m+ :", round(pc([x > 10 for x in far[k]])), "% n", len(far[k]))
for k in sorted(pas): l = pas[k]; w = [x for x in l if x[1]]; print("sans role,", k, "n", len(l), "| attaquant libre a 12 m :", round(pc([x[1] for x in l])), "% | dont immobile (<1,5 m/s) :", round(pc([x[0] for x in w])), "%")
s = [x for x in shots if x[1] < 30]
print("-- tirs", len(shots), "xG", round(sum(x[4] for x in shots), 1), "| defenseur le plus proche, mediane", round(med([x[2] for x in s]), 1), "m | tireur a 4 m+ libre", round(pc([x[2] > 4 for x in s])), "% | 0 defenseur devant le but", round(pc([x[3] == 0 for x in s])), "% | <=1", round(pc([x[3] <= 1 for x in s])), "%")
