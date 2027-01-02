"""Glissement en largeur par poste fixe (`format-court/1.06`, lecture M1 de Fred) : `glissement.py` reclasse les joueurs à chaque image, un latéral qui sort y change de ligne. python glissement_poste.py
Mêmes images que `glissement.py`. Poste = celui de la feuille SkillCorner, fixe sur le match ; remplaçants (poste inconnu) écartés. Pour chaque poste : part du déplacement du ballon en largeur suivie par le joueur, à moyenne
propre à chaque joueur retirée ; puis la même part, ballon de son côté et ballon du côté opposé. Intervalles à 95 % par rééchantillonnage des matchs."""
import csv, glob, os, sys
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
GROUPES = {"centraux": {"CB", "LCB", "RCB"}, "latéraux": {"LB", "RB", "LWB", "RWB"}, "milieux axiaux": {"LM", "RM", "DM", "LDM", "RDM", "AM"}, "ailiers": {"LW", "RW", "LF", "RF"}, "avant-centre": {"CF"}}
def reel(m):
    from scripts.suivi_reel import read_skillcorner
    H, L, postes = {}, [], {}
    for r in csv.DictReader(open(glob.glob(f"data/externe/skillcorner/{m}/*dynamic_events.csv")[0], encoding="utf-8")):
        if r["event_type"] == "player_possession" and r["player_position"] != "GK":
            for f in range(int(r["frame_start"]), int(r["frame_end"]) + 1): H[f] = r["player_id"]
    for q in read_skillcorner(m):
        for p in q.players: postes.setdefault(p.team, {})[p.id] = p.role
        if q.number % 10 or q.number not in H or q.phase is None: continue
        h = next((p for p in q.players if p.id == H[q.number]), None)
        if h is None: continue
        g = (lambda x: 105 - x) if h.team == "home" else (lambda x: x); D = [p for p in q.players if p.team != h.team and p.role != "GK"]
        if len(D) == 10 and 20 <= g(h.x) < 85: L += [(p.id, p.team, p.role, h.y - 34, p.y - 34) for p in D]
    trois = {t for t, d in postes.items() if sum(r in GROUPES["centraux"] for r in d.values()) >= 3}
    return [(j, r, t in trois, b, y) for j, t, r, b, y in L]
if __name__ == "__main__":
    import numpy as np
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: M = list(ex.map(reel, sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob("data/externe/skillcorner/*/*_match.json"))))
    def sommes(l, garde):  # par match : somme des produits, moyenne de chaque joueur retirée ; tout, côté ballon, côté opposé
        J = {}
        for j, r, t, b, y in l:
            if garde(r, t): J.setdefault(j, []).append((b, y))
        S = np.zeros((3, 2)); n = 0
        for v in J.values():
            a = np.array(v)
            if len(a) < 100: continue
            n += 1; cote = np.sign(a[:, 1].mean()) or 1.0
            for k, mask in enumerate((np.ones(len(a), bool), a[:, 0] * cote > 0, a[:, 0] * cote < 0)):
                d = a[mask] - a[mask].mean(0); S[k] += (d[:, 0] * d[:, 1]).sum(), (d[:, 0] ** 2).sum()
        return S, n
    g = np.random.default_rng(20260923); T = [g.integers(0, len(M), len(M)) for _ in range(500)]
    cas = [(n, lambda r, t, p=p: r in p) for n, p in GROUPES.items()]
    cas += [("défense (tous)", lambda r, t: r in GROUPES["centraux"] | GROUPES["latéraux"]), ("milieu + ailiers", lambda r, t: r in GROUPES["milieux axiaux"] | GROUPES["ailiers"])]
    cas += [(f"{n}, {'trois' if k else 'deux'} centraux", lambda r, t, p=GROUPES[n], k=k: r in p and t == k) for n in ("centraux", "latéraux") for k in (False, True)]
    cas += [(f"rôle {n}", lambda r, t, p=p: r in p) for n, p in (("AM", {"AM"}), ("DM, LDM, RDM", {"DM", "LDM", "RDM"}), ("LM, RM", {"LM", "RM"}))]
    for nom, garde in cas:
        R = [sommes(l, garde) for l in M]; A = np.array([s for s, _ in R]); f = lambda s: s[:, 0] / s[:, 1]
        B = np.array([f(A[t].sum(0)) for t in T]); lo, hi = np.nanpercentile(B, [2.5, 97.5], axis=0); c = f(A.sum(0))
        e = [abs(np.mean([y for j, r, t, b, y in l if j == q])) for l in M for q in {x[0] for x in l if garde(x[1], x[2])}]; print(f"{nom:28} à {np.mean(e):4.1f} m de l'axe en moyenne | {sum(n for _, n in R):3} joueurs | " + " | ".join(f"{e} {c[k]:.2f} [{lo[k]:.2f} ; {hi[k]:.2f}]" for k, e in enumerate(("part suivie", "ballon de son côté", "côté opposé"))))
