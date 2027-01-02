"""Attaquants en position de hors-jeu, ballon tenu par un partenaire de champ (`format-court/1.06`, D-161) : moteur contre réel.
python hors_jeu.py jouer DEBUT N DOSSIER [module.NOM=valeur] | reel DOSSIER | lire DOSSIER… | ecarts AVANT APRES
Deux images par seconde. Écart : distance de l'attaquant au-delà de la ligne de la loi 11 (avant-dernier défenseur, gardien compris, ballon, ligne médiane). Par tranche de distance du ballon au but défendu : images, attaquants à plus de
0,5, 2 et 4 m hors-jeu, image où il y en a un à 2 m, hauteur des quatre derniers, du plus avancé. Épisodes : durée au-delà de 1 m. Moteur : ce que fait le hors-jeu et où est son but par rapport à la ligne."""
import glob, json, math, os, random, statistics as st, sys
from collections import Counter
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd(), os.path.join(os.getcwd(), "src")]
BANDES = ((0, 25), (25, 40), (40, 55), (55, 70), (70, 85))
def relever(I):
    """`I` : (t, équipe, porteur, {joueur: (équipe, x, y, gardien, rôle, x du but visé)}, arrêt)."""
    R, E, ouvert, quoi = Counter(), [], {}, Counter()
    for t, e, h, J, mort in I:
        if mort or h is None or h not in J or J[h][3]: ouvert = {}; continue
        g = (lambda x: 105 - x) if e == "home" else (lambda x: x); D = sorted(g(q[1]) for q in J.values() if q[0] != e); b = g(J[h][1])
        C = sorted(g(q[1]) for q in J.values() if q[0] != e and not q[3])
        if len(C) < 8: continue
        ligne = min(D[1], b, 52.5); k = next((f"{lo}-{hi}" for lo, hi in BANDES if lo <= b < hi), None); ici = {}; A = [g(q[1]) for n, q in J.items() if q[0] == e and not q[3] and n != h]
        for n, q in J.items():
            if q[0] != e or q[3] or n == h: continue
            o = ligne - g(q[1])
            if o > 1: ici[n] = ouvert.get(n, t)
            if k and o > 2 and len(q) > 4: quoi[f"{k} | {q[4]} | {'but visé au-delà' if q[5] is not None and ligne - g(q[5]) > 1 else 'but visé en jeu'}"] += 1
            if k:
                for s in (.5, 2, 4): R[f"{k} | {s}"] += o > s
        E += [round(t - v, 1) for n, v in ouvert.items() if n not in ici]; ouvert = ici
        if k: R[k + " | n"] += 1; R[k + " | un"] += any(ligne - x > 2 for x in A); R[k + " | quatre"] += sum(C[:4]) / 4; R[k + " | avancé"] += min(A); R[k + " | deuxième"] += sorted(A)[1]
    return {"R": dict(R), "E": E, "quoi": dict(quoi)}
def moteur(k, t):
    X = lambda p: (p.team, p.position.x, p.position.y, p.poste == "GK", getattr(p.intention, "role", "?") + " / " + getattr(p.intention, "action", "?") if p.intention else "?", getattr(getattr(p.intention, "target", None), "x", None))
    return {"k": k, "sifflés": len(t.offsides), "appels": appels(t)} | relever([(x.minute * 60, next((p.team for p in x.players if p.name == x.ball.holder), None), x.ball.holder, {p.name: X(p) for p in x.players}, x.ball.dead) for x in t.ticks[::round(.5 / t.tick_seconds)]])
def appels(t):
    """Appels dans le dos lancés : but visé à 1,5 m ou moins de la ligne, tenu une demi-seconde au moins ; un nouvel appel après 1 s sans viser la ligne."""
    n = 0; vu = {}
    for x in t.ticks[::round(.5 / t.tick_seconds)]:
        m = x.minute * 60; e = next((p.team for p in x.players if p.name == x.ball.holder), None)
        if e is None or x.ball.dead: continue
        g = (lambda v: 105 - v) if e == "home" else (lambda v: v); D = sorted(g(p.position.x) for p in x.players if p.team != e); ligne = min(D[1], g(x.ball.position.x), 52.5)
        for p in x.players:
            if p.team == e and p.intention is not None and p.intention.role == "appel" and abs(g(p.intention.target.x) - ligne) <= 1.5 and g(x.ball.position.x) - ligne > 3:
                n += m - vu.get(p.name, -9) > 1; vu[p.name] = m
    return n
def un(a):
    import serre; k, *reg = a; garde = []; serre.relever = lambda k, t: garde.append(t) or {"k": k}; serre.un((k, *reg)); return moteur(k, garde[0])
def reel(m):
    import csv; from scripts.suivi_reel import read_skillcorner
    H = {}; I = []
    for r in csv.DictReader(open(glob.glob(f"data/externe/skillcorner/{m}/*dynamic_events.csv")[0], encoding="utf-8")):
        if r["event_type"] == "player_possession":
            for f in range(int(r["frame_start"]), int(r["frame_end"]) + 1): H[f] = r["player_id"]
    for q in read_skillcorner(m):
        if q.number % 5: continue
        J = {p.id: (p.team, p.x, p.y, p.role == "GK") for p in q.players}; h = H.get(q.number); I.append((q.period * 10000 + q.time_s, J[h][0] if h in J else None, h, J, q.phase is None))
    return {"k": int(m)} | relever(I)
def lire(dossiers):
    for d in dossiers:
        M = [m for f in glob.glob(os.path.join(d, "**", "hj-*.json"), recursive=True) for m in json.load(open(f, encoding="utf-8"))]; R = sum((Counter(m["R"]) for m in M), Counter()); Q = sum((Counter(m["quoi"]) for m in M), Counter()); E = sorted(v for m in M for v in m["E"]); print(f"\n== {os.path.basename(d.rstrip('/'))} : {len(M)} matchs")
        for lo, hi in BANDES:
            k = f"{lo}-{hi}"; n = R[k + " | n"] or 1
            print(f"  ballon à {k:5} ({n:6}) : attaquants hors-jeu de plus de 0,5 / 2 / 4 m {R[k + ' | 0.5'] / n:.2f} {R[k + ' | 2'] / n:.2f} {R[k + ' | 4'] / n:.2f} ; au moins un à 2 m {R[k + ' | un'] / n:.0%} ; quatre derniers à {R[k + ' | quatre'] / n:.1f} m, le plus avancé à {R[k + ' | avancé'] / n:.1f}, le deuxième à {R[k + ' | deuxième'] / n:.1f}")
            q = Counter({x[len(k) + 3:]: v for x, v in Q.items() if x.startswith(k + " |")}); s = sum(q.values())
            if s: print("        " + " ; ".join(f"{x} {v / s:.0%}" for x, v in q.most_common(7)))
        if "sifflés" in M[0]: print("  par match : " + " ; ".join(f"{q} {st.fmean(m[q] for m in M):.2f}" + (f" ± {1.96 * st.stdev(m[q] for m in M) / len(M) ** .5:.2f}" if len(M) > 1 else "") for q in ("sifflés", "appels")))
        if E: print(f"  épisodes au-delà de 1 m : {len(E) / len(M):.0f} par match, médiane {st.median(E):.1f} s, moyenne {st.fmean(E):.1f}, à plus de 3 s {sum(v > 3 for v in E) / len(E):.0%}")
def ecarts(avant, apres):
    """Écarts appariés, mêmes graines : par match, moyenne avant -> après, différence ± demi-intervalle à 95 %."""
    A, B = ({m["k"]: m for f in glob.glob(os.path.join(d, "**", "hj-*.json"), recursive=True) for m in json.load(open(f, encoding="utf-8"))} for d in (avant, apres)); K = sorted(set(A) & set(B)); print(f"{len(K)} matchs appariés")
    def dit(nom, f, u=""):
        v = [(f(A[k]), f(B[k])) for k in K]; v = [(a, b) for a, b in v if a is not None and b is not None]; d = [b - a for a, b in v]
        print(f"  {nom:62} {st.fmean(a for a, _ in v):7.2f} -> {st.fmean(b for _, b in v):7.2f} ; {st.fmean(d):+.2f} ± {1.96 * st.stdev(d) / len(d) ** .5:.2f}{u}")
    for lo, hi in BANDES:
        q = lambda c, x=1, k=f"{lo}-{hi}": lambda m: x * m["R"].get(f"{k} | {c}", 0) / m["R"][k + " | n"] if m["R"].get(k + " | n") else None
        for nom, c, x in (("au moins un attaquant à plus de 2 m hors-jeu (%)", "un", 100), ("le plus avancé (m)", "avancé", 1), ("quatre derniers défenseurs (m)", "quatre", 1)): dit(f"ballon à {lo}-{hi} : {nom}", q(c, x))
    dit("hors-jeu sifflés", lambda m: m["sifflés"]); dit("appels dans le dos", lambda m: m["appels"])
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    quoi, *a = sys.argv[1:]
    if quoi == "lire": lire(a)
    elif quoi == "ecarts": ecarts(*a)
    else:
        F = [(k, *a[3:]) for k in range(int(a[0]), int(a[0]) + int(a[1]))] if quoi == "jouer" else sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob("data/externe/skillcorner/*/*_match.json"))
        with ProcessPoolExecutor(4, max_tasks_per_child=1) as ex: rs = list(ex.map(un if quoi == "jouer" else reel, F))
        d = a[2] if quoi == "jouer" else a[0]; os.makedirs(d, exist_ok=True); json.dump(rs, open(os.path.join(d, f"hj-{a[0] if quoi == 'jouer' else 'reel'}.json"), "w", encoding="utf-8"), ensure_ascii=False)
