"""Écarts appariés entre deux relevés de `cote.py` (`format-court/1.06`). python cote_ecarts.py AVANT APRES [DEBUT FIN] : mêmes graines, intervalle à 95 % par rééchantillonnage des matchs."""
import os, sys
import numpy as np
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import cote
OFFRE = [f"{a} | {b}" for a, b in (("même côté", "35-60"), ("même côté", "60-90"), ("axe", "35-60"), ("autre côté", "35-60"), ("autre côté", "60-90"))]
def resume(m):  # un match : listes de distances et sommes, lues une fois
    Q = [p for p in m["prises"] if p["z"] == "côtés"]; V = [p for p in Q if p["vol"] is not None]
    return [np.array([p[c] for p in V if p[c] is not None]) for c in ("dr", "d0")], np.array([sum(p["m"] <= 2 for p in Q), len(Q)]), np.array([m["offre"].get(k, [0.0] * 9) for k in OFFRE])
def lire(ms):
    o = sum(m[2] for m in ms); s = sum(m[1] for m in ms)
    return np.array([*(np.median(np.concatenate([m[0][i] for m in ms])) for i in (0, 1)), 100 * s[0] / s[1], *(o[:, 1] / o[:, 0]), *(100 * o[[0, 3, 4], 4] / o[[0, 3, 4], 0])])
NOMS = ["côté, adversaire au départ de la passe (m)", "côté, adversaire à la prise (m)", "côté, serré à 2 m (%)", *(f"partenaires, ballon {k}, adversaire (m)" for k in OFFRE), *(f"partenaires, ballon {OFFRE[i]}, adversaire à plus de 10 m (%)" for i in (0, 3, 4))]
if __name__ == "__main__":
    A, B = ({m["k"]: resume(m) for m in cote.charger(d)} for d in sys.argv[1:3]); d, f = map(int, sys.argv[3:5]) if len(sys.argv) > 4 else (0, 10**9); K = sorted(k for k in set(A) & set(B) if d <= k <= f)
    g = np.random.default_rng(20260923); E = []
    for _ in range(1000): t = g.choice(K, len(K)); E.append(lire([B[k] for k in t]) - lire([A[k] for k in t]))
    lo, hi = np.percentile(E, [2.5, 97.5], axis=0); a, b = lire([A[k] for k in K]), lire([B[k] for k in K]); print(len(K), "matchs communs ; * : intervalle excluant 0")
    for i, n in enumerate(NOMS): print(f"  {n:62} {a[i]:6.2f} -> {b[i]:6.2f} ; {b[i] - a[i]:+.2f} [{lo[i]:+.2f} ; {hi[i]:+.2f}]{' *' if lo[i] > 0 or hi[i] < 0 else ''}")
