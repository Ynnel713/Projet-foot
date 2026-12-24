"""L93b : calage de D sur les contacts non préparés de la base (`L93b-base-100.json`), sans rejouer de match."""
import json
import sys
from pathlib import Path

sys.path.insert(0, ".")
import scripts.processus  # noqa: E402,F401
from v2engine.attributes import duel_probability  # noqa: E402
from v2engine.possession import _SUCCESS  # noqa: E402

M = Path(".scratch/v2-realisme/mesures")
base = json.loads((M / "L93b-base-100.json").read_text(encoding="utf-8"))
ref = {}
for line in (M / "L192-empreintes.log").read_text(encoding="utf-8").splitlines():
    p = line.split()
    if len(p) == 3 and p[0].isdigit():
        ref[int(p[0])] = p[1]
print("empreintes du L191 identiques :", sum(ref.get(r["match"]) == r["empreinte"] for r in base), "sur", len(base), "| références lues", len(ref))
E = [e for r in base for e in r["essais"] if e[0] == "non préparé" and not e[6]]
V = [e for r in base for e in r["essais"] if e[0] == "visée" and not e[6]]
p = lambda e, d: duel_probability(e[3], e[2] + d, **_SUCCESS) * (1 - e[4])  # noqa: E731
mean = lambda s, d: sum(p(e, d) for e in s) / max(1, len(s))  # noqa: E731
print(f"non préparés : {len(E) / len(base):.1f} par match, contrôlés {sum(e[5] for e in E) / len(E):.3f}, prévu {mean(E, 0):.3f}")
print(f"visées : contrôlées {sum(e[5] for e in V) / len(V):.3f} ; First Touch moyen {sum(e[3] for e in E) / len(E):.1f}, difficulté moyenne {sum(e[2] for e in E) / len(E):.1f}")
for t in (0.414, 0.436, 0.455, 0.51, 0.55, 0.60, 0.68, 0.75):
    lo, hi = 0.0, 120.0
    for _ in range(25):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if mean(E, mid) > t else (lo, mid)
    d = round(lo)
    cells = [[e for e in E if a <= e[3] < b] for a, b in ((0, 50), (50, 65), (65, 75), (75, 101))]
    v = [[e for e in E if a <= e[1] < b] for a, b in ((0, 8), (8, 14), (14, 45))]
    print(f"T {t:.3f} -> D {lo:.1f} | FT <50, 50-65, 65-75, 75+ : {[round(mean(c, d), 2) for c in cells]} | "
          f"ballon <8, 8-14, 14+ : {[round(mean(c, d), 2) for c in v]} | manqués par match {len(E) * (1 - mean(E, d)) / len(base):.0f}")
