"""Test d'amont du côté (`format-court/1.06`, DEC-394) : un joueur prend le ballon sur un côté ; d'où vient-il, qui est près de lui, et la défense sort-elle sur lui ? Même lecture pour le moteur et le réel.
python cote.py jouer DEBUT N DOSSIER [réglages de serre.py] | reel DOSSIER | lire REEL DOSSIER… | cas N (prises réelles à vérifier à l'œil)
Une ligne par prise d'un joueur de champ (5 images par seconde), zones de `serre.py` : z zone ; x, l place (l : distance à l'axe) ; vol durée depuis le dernier porteur de la même équipe (None sinon), de : distance à
l'axe de celui-ci, comptée négative de l'autre côté, long : longueur ; d0 adversaire de champ le plus proche à la prise ; dp le plus proche du point de prise au départ de la passe ; dr adversaire le plus proche du receveur à ce moment ;
d1, d2, d3 : 1, 2, 3 s après la prise s'il a encore le ballon ; m plus petite distance ; t2 instant où un adversaire est à 2 m ; garde ; fin distance au lâcher ; der adversaires entre le ballon et leur but ;
av avance du ballon ; sort : vitesse (m/s) à laquelle le plus proche à la prise s'est rapproché du porteur pendant la première seconde ; gx, gy : au départ de la passe, place du plus proche adversaire du
receveur, vers son but (+) et vers l'axe (+). Offre, une image par seconde : tous les partenaires d'un côté (16 m de l'axe et plus, x 35 à 90, porteur à 5 m et plus), servis ou non, selon la place du ballon (même côté,
axe, autre côté) ; [nombre, distance au plus proche adversaire, à 4 m ou moins, à plus de 7 m, à plus de 10 m, gx, gy, largeur du partenaire, largeur de l'adversaire le plus excentré de ce côté]."""
import glob, json, math, os, statistics as st, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd(), os.path.join(os.getcwd(), "src")]
import serre
def prises(I):
    """`I` : (t, équipe, porteur, {joueur: (équipe, x, y, gardien)}, arrêt)."""
    L, prec, i = [], None, 0
    while i < len(I):
        t, e, h, J, mort = I[i]
        if mort: prec = None
        if mort or h is None or h not in J or J[h][3]: i += 1; continue
        s = lambda q: (q[1], q[2]) if e == "home" else (105 - q[1], 68 - q[2])
        adv = lambda J: {n: s(q) for n, q in J.items() if q[0] != e and not q[3]}
        a = s(J[h]); A = adv(J)
        if not A: i += 1; continue
        j = fin = i; D = []
        while j < len(I) and not I[j][4] and I[j][2] in (h, None) and I[j][0] - I[fin][0] < 1.0:
            if I[j][2] == h and h in I[j][3]:
                fin = j; p = s(I[j][3][h]); D.append((I[j][0] - t, min((math.dist(p, q) for q in adv(I[j][3]).values()), default=99)))
            j += 1
        cote = 1 if a[1] >= 34 else -1; r = lambda v: None if v is None else round(v, 1); proche = min(A, key=lambda n: math.dist(a, A[n]))
        d = lambda u: next((v for w, v in D if abs(w - u) < 0.11), None); vol = de = long = dp = dr = gx = gy = None
        if prec is not None and prec[0] == e and t - prec[1] < 6 and prec[2] != h:
            K = I[prec[3]][3]; b = s(K[prec[2]]); B = adv(K).values(); vol = t - prec[1]; de = (b[1] - 34) * cote; long = math.dist(a, b); dp = min(math.dist(a, q) for q in B); dr = min((math.dist(s(K[h]), q) for q in B), default=None) if h in K else None
            if h in K: w = s(K[h]); v = min(B, key=lambda q: math.dist(w, q)); gx, gy = v[0] - w[0], (w[1] - v[1]) * cote
        u = next((k for k in range(i, min(i + 8, len(I))) if I[k][0] - t > 0.95), None); sort = None
        if d(1.0) is not None and u and proche in I[u][3]: sort = math.dist(a, A[proche]) - math.dist(s(I[u][3][h]), s(I[u][3][proche])) if h in I[u][3] else None
        z = s(I[fin][3][h]); L.append(dict(z=serre.zone(*a), x=r(a[0]), l=r(abs(a[1] - 34)), vol=r(vol), de=r(de), long=r(long), d0=r(math.dist(a, A[proche])), dp=r(dp), dr=r(dr), d1=r(d(1.0)), d2=r(d(2.0)), d3=r(d(3.0)), m=r(min(v for _, v in D)),
            t2=r(next((w for w, v in D if v <= 2), None)), garde=r(D[-1][0]), fin=r(D[-1][1]), der=sum(q[0] > a[0] for q in A.values()), av=r(z[0] - a[0]), sort=r(sort), gx=r(gx), gy=r(gy), t=r(t), h=h))
        prec = (e, I[fin][0], h, fin); i = max(i + 1, fin + 1)
    return L
def offre(I):
    R = {}
    for t, e, h, J, mort in I[::5]:
        if mort or h is None or h not in J or J[h][3]: continue
        s = lambda q: (q[1], q[2]) if e == "home" else (105 - q[1], 68 - q[2])
        A = [s(q) for q in J.values() if q[0] != e and not q[3]]; b = s(J[h])
        if not A: continue
        for n, q in J.items():
            if q[0] != e or q[3] or n == h: continue
            p = s(q); l = p[1] - 34; c = 1 if l >= 0 else -1
            if abs(l) < 16 or not 35 <= p[0] < 90 or math.dist(p, b) < 5: continue
            o = (b[1] - 34) * c; v = min(A, key=lambda w: math.dist(p, w)); d = math.dist(p, v)
            k = f"{'même côté' if o >= 16 else 'autre côté' if o <= -16 else 'axe'} | {'35-60' if p[0] < 60 else '60-90'}"; x = R.setdefault(k, [0.0] * 9)
            for i, y in enumerate((1, d, d <= 4, d > 7, d > 10, v[0] - p[0], (p[1] - v[1]) * c, abs(l), max((w[1] - 34) * c for w in A))): x[i] += y
    return {k: [round(y, 1) for y in x] for k, x in R.items()}
def un(a):
    k, *reg = a; garde = []; serre.relever = lambda k, t: garde.append(t) or {"k": k}; serre.un((k, *reg)); return moteur(k, garde[0])
def moteur(k, t):
    I = [(x.minute * 60, next((p.team for p in x.players if p.name == x.ball.holder), None), x.ball.holder, {p.name: (p.team, p.position.x, p.position.y, p.poste == "GK") for p in x.players}, x.ball.dead) for x in t.ticks[::round(serre.PAS_S / t.tick_seconds)]]
    return {"k": k, "jeu": sum(not i[4] for i in I) * serre.PAS_S / 60, "prises": prises(I), "offre": offre(I)}
def reel(m):
    import csv; from scripts.suivi_reel import read_skillcorner
    R = [r for r in csv.DictReader(open(glob.glob(f"data/externe/skillcorner/{m}/*dynamic_events.csv")[0], encoding="utf-8")) if r["event_type"] == "player_possession"]; porteur = {}
    for r in R:
        for f in range(int(r["frame_start"]), int(r["frame_end"]) + 1): porteur[f] = r["player_id"]
    I = []
    for q in read_skillcorner(m):
        if q.number % 2: continue
        J = {p.id: (p.team, p.x, p.y, p.role == "GK") for p in q.players}; h = porteur.get(q.number, porteur.get(q.number + 1)) if q.phase is not None else None
        I.append((q.period * 10000 + q.time_s, J[h][0] if h in J else None, h if h in J else None, J, q.phase is None))
    return {"k": int(m), "jeu": sum(not i[4] for i in I) * serre.PAS_S / 60, "prises": prises(I), "offre": offre(I)}
GROUPES = (("côtés", lambda p: p["z"] == "côtés"), ("… près de la touche (l > 24 m)", lambda p: p["z"] == "côtés" and p["l"] > 24), ("… demi-espace (16-24 m)", lambda p: p["z"] == "côtés" and p["l"] <= 24),
           ("… x 35-60", lambda p: p["z"] == "côtés" and p["x"] < 60), ("… x 60-80", lambda p: p["z"] == "côtés" and 60 <= p["x"] < 80), ("… x > 80", lambda p: p["z"] == "côtés" and p["x"] >= 80),
           ("axe du milieu", lambda p: p["z"] == "axe du milieu"))
def charger(d): return [m for f in glob.glob(os.path.join(d, "**", "cote-*.json"), recursive=True) for m in json.load(open(f, encoding="utf-8"))]
def lire(dossiers):
    for g, f in GROUPES:
        print("\n" + g)
        for d in dossiers:
            M = charger(d); P = [p for m in M for p in m["prises"] if f(p)]; n = len(P); me = lambda c, Q=P: (lambda v: st.median(v) if v else 0)([p[c] for p in Q if p[c] is not None]); moy = lambda c, Q=P: (lambda v: st.fmean(v) if v else 0)([p[c] for p in Q if p[c] is not None]); par = lambda h, Q=P: sum(map(bool, map(h, Q))) / max(1, len(Q))
            V = [p for p in P if p["vol"] is not None]; L = [p for p in P if p["d0"] > 4]
            print(f"  {os.path.basename(d.rstrip('/')):8} {len(M)} m. ; {n / sum(m['jeu'] for m in M):.2f} prises/min ; serrées {par(lambda p: p['m'] <= 2):.0%}, à la prise {par(lambda p: p['d0'] <= 2):.0%} | à la prise {me('d0'):.1f} m ({' '.join(f'{par(lambda p: a < p["d0"] <= b):.0%}' for a, b in ((-1, 2), (2, 4), (4, 7), (7, 99)))}) ; au départ : du receveur {me('dr', V):.1f}, du point {me('dp', V):.1f} ; vol {me('vol', V):.1f} s, {me('long', V):.0f} m ; de l'axe {par(lambda p: abs(p['de']) < 16, V):.0%}, de l'autre côté {par(lambda p: p['de'] <= -16, V):.0%} ; sans passe {1 - len(V) / max(1, n):.0%}")
            print(f"           1, 2, 3 s après {me('d1'):.1f} {me('d2'):.1f} {me('d3'):.1f} ; garde {me('garde'):.1f} s (moy. {moy('garde'):.1f}) ; au lâcher {me('fin'):.1f} m ; avance {moy('av'):+.1f} m ; pris à plus de 4 m ({len(L) / max(1, n):.0%}) : serré ensuite {par(lambda p: p['m'] <= 2, L):.0%}, rapproché en 1 s {moy('sort', L):+.1f} m, garde {moy('garde', L):.1f} s ; derrière {moy('der'):.1f} ; largeur {me('l'):.0f} m ; au départ, plus proche adversaire du receveur : vers son but {moy('gx', V):+.1f}, vers l'axe {moy('gy', V):+.1f}")
    print("\noffre : partenaires d'un côté, servis ou non")
    for k in (f"{a} | {b}" for a in ("même côté", "axe", "autre côté") for b in ("35-60", "60-90")):
        for d in dossiers:
            M = charger(d); x = [sum(m["offre"].get(k, [0] * 9)[i] for m in M) for i in range(9)]; n = x[0] or 1; i = sum(sum(v[0] for v in m["offre"].values()) for m in M) or 1
            print(f"  ballon {k:20} {os.path.basename(d.rstrip('/')):8} {x[0] / i:4.0%} ; adversaire à {x[1] / n:.1f} m, 4 m ou moins {x[2] / n:.0%}, plus de 7 m {x[3] / n:.0%}, plus de 10 m {x[4] / n:.0%} ; vers son but {x[5] / n:+.1f}, vers l'axe {x[6] / n:+.1f} ; partenaire à {x[7] / n:.1f} m de l'axe, adversaire le plus excentré {x[8] / n:.1f}")
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    quoi, *a = sys.argv[1:]; tous = sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob("data/externe/skillcorner/*/*_match.json"))
    if quoi == "lire": lire(a)
    elif quoi == "cas":
        for m in tous[:int(a[0])]:
            for p in [p for p in reel(m)["prises"] if p["z"] == "côtés"][5::60]: print(m, p)
    else:
        F = [(k, *a[3:]) for k in range(int(a[0]), int(a[0]) + int(a[1]))] if quoi == "jouer" else tous
        with ProcessPoolExecutor(4, max_tasks_per_child=1) as ex: rs = list(ex.map(un if quoi == "jouer" else reel, F))
        d = a[2] if quoi == "jouer" else a[0]; os.makedirs(d, exist_ok=True); json.dump(rs, open(os.path.join(d, f"cote-{a[0] if quoi == 'jouer' else 'reel'}.json"), "w", encoding="utf-8"), ensure_ascii=False)
