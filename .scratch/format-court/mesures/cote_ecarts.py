"""Écarts appariés entre deux relevés de `cote.py` (`format-court/1.06`). python cote_ecarts.py AVANT APRES [DEBUT FIN] : mêmes graines, intervalle à 95 % par rééchantillonnage des matchs."""
import os, sys
import numpy as np
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import cote
def part(i, k): return lambda ms: sum(m["offre"].get(k, [0] * 9)[i] for m in ms) / max(1, sum(m["offre"].get(k, [0] * 9)[0] for m in ms))
def prise(c, z, f=np.median): return lambda ms: float(f([p[c] for m in ms for p in m["prises"] if p["z"] == z and p["vol"] is not None and p[c] is not None]))
L = {"côté, adversaire au départ de la passe (m)": prise("dr", "côtés"), "côté, adversaire à la prise (m)": prise("d0", "côtés"), "côté, serré à 2 m (%)": lambda ms: 100 * float(np.mean([p["m"] <= 2 for m in ms for p in m["prises"] if p["z"] == "côtés"])),
     **{f"partenaires, ballon {k}, adversaire (m)": part(1, k) for k in ("même côté | 35-60", "même côté | 60-90", "axe | 35-60", "autre côté | 35-60", "autre côté | 60-90")},
     **{f"partenaires, ballon {k}, adversaire à plus de 10 m (%)": (lambda k: lambda ms: 100 * part(4, k)(ms))(k) for k in ("même côté | 35-60", "autre côté | 35-60", "autre côté | 60-90")}}
if __name__ == "__main__":
    A, B = ({m["k"]: m for m in cote.charger(d)} for d in sys.argv[1:3]); d, f = map(int, sys.argv[3:5]) if len(sys.argv) > 4 else (0, 10**9); K = sorted(k for k in set(A) & set(B) if d <= k <= f)
    g = np.random.default_rng(20260923); T = [g.choice(K, len(K)) for _ in range(1000)]; print(len(K), "matchs communs ; * : intervalle excluant 0")
    for n, h in L.items():
        a, b = h([A[k] for k in K]), h([B[k] for k in K]); lo, hi = np.percentile([h([B[k] for k in t]) - h([A[k] for k in t]) for t in T], [2.5, 97.5])
        print(f"  {n:62} {a:6.2f} -> {b:6.2f} ; {b - a:+.2f} [{lo:+.2f} ; {hi:+.2f}]{' *' if lo > 0 or hi < 0 else ''}")
