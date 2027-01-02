"""Glissement en largeur de chaque ligne sans ballon (`format-court/1.06`) : la ligne se déplace-t-elle d'un bloc, et de quelle part du décalage du ballon ? python glissement.py
20 matchs SkillCorner, une image par seconde, ballon tenu par un joueur de champ adverse à 20-85 m du but défendu, dix défenseurs de champ. Lignes : quatre plus reculés, quatre suivants, deux plus hauts ; en largeur, côté du ballon positif,
rangés du plus proche du ballon au plus éloigné. Pour chaque ligne : centre et largeur = a + b x (écart du ballon à l'axe) ; intervalles à 95 % par rééchantillonnage des matchs."""
import csv, glob, os, sys
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
def reel(m):
    from scripts.suivi_reel import read_skillcorner
    H, L = {}, []
    for r in csv.DictReader(open(glob.glob(f"data/externe/skillcorner/{m}/*dynamic_events.csv")[0], encoding="utf-8")):
        if r["event_type"] == "player_possession" and r["player_position"] != "GK":
            for f in range(int(r["frame_start"]), int(r["frame_end"]) + 1): H[f] = r["player_id"]
    for q in read_skillcorner(m):
        if q.number % 10 or q.number not in H or q.phase is None: continue
        h = next((p for p in q.players if p.id == H[q.number]), None)
        if h is None: continue
        g = (lambda x: 105 - x) if h.team == "home" else (lambda x: x); D = sorted((g(p.x), p.y - 34) for p in q.players if p.team != h.team and p.role != "GK"); c = 1 if h.y >= 34 else -1
        if len(D) == 10 and 20 <= g(h.x) < 85: L.append([(h.y - 34) * c] + [y for a, b in ((0, 4), (4, 8), (8, 10)) for y in sorted((d[1] * c for d in D[a:b]), reverse=True)])
    return L
if __name__ == "__main__":
    import numpy as np
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: M = [np.array(l) for l in ex.map(reel, sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob("data/externe/skillcorner/*/*_match.json")))]
    G = (("défense", 1, 5), ("milieu", 5, 9), ("devant", 9, 11))
    def loi(ms):
        A = np.concatenate(ms); X = np.c_[np.ones(len(A)), A[:, 0]]; f = lambda y: np.linalg.lstsq(X, y, rcond=None)[0]
        return np.array([v for _, a, b in G for y in (A[:, a:b].mean(1), A[:, a] - A[:, b - 1]) for v in f(y)] + [v for j in range(1, 11) for v in f(A[:, j])])
    c = loi(M); g = np.random.default_rng(20260923); B = np.array([loi([M[i] for i in g.integers(0, len(M), len(M))]) for _ in range(500)]); lo, hi = np.percentile(B, [2.5, 97.5], axis=0); s = lambda i: f"{c[i]:.2f} [{lo[i]:.2f} ; {hi[i]:.2f}]"
    print(f"{len(M)} matchs, {sum(map(len, M))} images")
    for k, (n, _, _) in enumerate(G): print(f"  {n:8} centre, ballon dans l'axe {s(4 * k)} m, part du ballon suivie {s(4 * k + 1)} ; largeur, ballon dans l'axe {s(4 * k + 2)} m, par mètre de ballon {s(4 * k + 3)}")
    for j in range(10): print(f"  {('défense', 'milieu', 'devant')[min(2, j // 4)]} {j % 4 + 1}e depuis le ballon : {s(12 + 2 * j)} m + {s(13 + 2 * j)} x ballon")
