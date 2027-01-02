"""Hauteur de la dernière ligne au réel (`format-court/1.13`, DEC-400) : d'où viennent 32 m, 0,63 et 3,2 m. python hauteur_reelle.py
20 matchs SkillCorner, une image par seconde, ballon tenu par un joueur de champ adverse à 25-85 m du but défendu, dix défenseurs de champ. Hauteur : moyenne des quatre plus reculés.
Régression : hauteur = centre + pente x (ballon - 52,5) + touche x (écart du ballon à l'axe / 34) + pressé (adversaire à moins de 3 m) + libre (9 m et plus) ; intervalles à 95 % par rééchantillonnage des matchs."""
import csv, glob, math, os, sys
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
def reel(m):
    from scripts.suivi_reel import read_skillcorner
    H, L = {}, []
    for r in csv.DictReader(open(glob.glob(f"data/externe/skillcorner/{m}/*dynamic_events.csv")[0], encoding="utf-8")):
        if r["event_type"] == "player_possession" and r["player_position"] != "GK":
            for f in range(int(r["frame_start"]), int(r["frame_end"]) + 1): H[f] = r["player_id"]
    for q in read_skillcorner(m):
        if q.number % 10 or q.number not in H or q.phase is None: continue
        h = next((p for p in q.players if p.id == H[q.number]), None); D = [p for p in q.players if h is not None and p.team != h.team and p.role != "GK"]
        if len(D) != 10: continue
        g = (lambda x: 105 - x) if h.team == "home" else (lambda x: x)
        L.append((g(h.x), abs(h.y - 34), sum(sorted(g(p.x) for p in D)[:4]) / 4, min(math.dist((p.x, p.y), (h.x, h.y)) for p in D)))
    return L
if __name__ == "__main__":
    import numpy as np
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: M = [np.array(l) for l in ex.map(reel, sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob("data/externe/skillcorner/*/*_match.json")))]
    def loi(ms):
        A = np.concatenate(ms); A = A[(A[:, 0] > 25) & (A[:, 0] < 85)]; X = np.c_[np.ones(len(A)), A[:, 0] - 52.5, A[:, 1] / 34, A[:, 3] < 3, A[:, 3] >= 9]; return np.linalg.lstsq(X, A[:, 2], rcond=None)[0], len(A)
    c, n = loi(M); g = np.random.default_rng(20260923); B = np.array([loi([M[i] for i in g.integers(0, len(M), len(M))])[0] for _ in range(1000)]); lo, hi = np.percentile(B, [2.5, 97.5], axis=0)
    print(f"{len(M)} matchs, {n} images")
    for nom, v, a, b in zip(("centre (m)", "pente (m par m de ballon)", "touche (m)", "pressé (m)", "libre (m)"), c, lo, hi): print(f"  {nom:28} {v:6.2f} [{a:.2f} ; {b:.2f}]")
    A = np.concatenate(M)
    for a, b in ((16, 25), (25, 40), (40, 55), (55, 70), (70, 85)):
        print(f"  ballon à {a}-{b} : axe (< 16 m) {A[(A[:, 0] >= a) & (A[:, 0] < b) & (A[:, 1] < 16), 2].mean():.1f} m, côté {A[(A[:, 0] >= a) & (A[:, 0] < b) & (A[:, 1] >= 16), 2].mean():.1f} m")
