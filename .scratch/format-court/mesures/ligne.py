"""Dernière ligne et axe devant la surface (`format-court/1.05`), moteur contre réel, selon la distance du ballon au but défendu.
python ligne.py jouer DEBUT N DOSSIER [module.NOM=valeur] | reel DOSSIER | lire REEL DOSSIER… | causes DOSSIER… | ecarts AVANT APRES…
Une image par seconde, ballon tenu par un joueur de champ adverse. Ligne : médiane des quatre défenseurs de champ les plus proches de leur but (distance à leur ligne de but). Axe : rectangle de
16,5 à 30 m de la ligne de but, 20 m de large."""
import csv, glob, json, math, os, statistics as st, sys
from collections import defaultdict
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd(), os.path.join(os.getcwd(), "src")]
TRANCHES = ((16, 25), (25, 30), (30, 35), (35, 40), (40, 50), (50, 60), (60, 75))
def image(b, D, A):
    """`b` ballon, `D` défenseurs, `A` autres attaquants de champ : (distance à la ligne de but défendue, largeur depuis l'axe)."""
    d = sorted(D); q = d[:4]; y = sorted(p[1] for p in q); m = st.median(p[0] for p in q)
    axe = lambda E: [p for p in E if 16.5 <= p[0] <= 30 and abs(p[1]) <= 10]
    return {"b": round(b[0], 1), "by": round(b[1], 1), "ligne": round(m, 1), "retard": round(m - d[0][0], 1), "trou": round(max(v - u for u, v in zip(y, y[1:])), 1), "large": round(y[-1] - y[0], 1), "axe": len(axe(D)), "axe att": len(axe(A)),
            "derrière": sum(p[0] < b[0] - 1 for p in D), "axe libre": sum(min(math.dist(p, q) for q in D) > 5 for p in axe(A)), "pression": round(min(math.dist(b, p) for p in D), 1), "surface": sum(p[0] <= 16.5 and abs(p[1]) <= 20.16 for p in D),
            "remis": sum(d[0][0] - .1 <= p[0] < min(d[1][0], b[0], 52.5) - .1 for p in A)}
def un(arg):
    k, *reg = arg; import importlib, random, scripts.processus  # noqa: F401
    from v2engine import defense, match
    for r in reg: n, v = r.split("="); m, n = n.split("."); m = importlib.import_module("v2engine." + m); assert hasattr(m, n); setattr(m, n, tuple(float(x) for x in v.split(",")) if "," in v else float(v))
    from ligue1sim.clubs import load_clubs; from ligue1sim.season import CLUBS_PATH
    from v2engine.condition import effective_rating
    L = []; vrai = defense.DefensiveRoles.update; der = [-9.0]; avant, bascules, allure, tours = {}, [0], {}, [0, 0]
    def update(self, players, ball, bloc, now_s, *a, **p):
        x = vrai(self, players, ball, bloc, now_s, *a, **p); tient = getattr(self, "holding", {})
        for n, r in self.assignments.items():  # « tient / suit » : même marqueur, même attaquant, d'un pas à l'autre
            if r.role == defense.MARQUAGE:
                e = (r.mate, r.reference is not None and r.target.x == r.reference.x)
                if n in avant and avant[n][0] == e[0] and avant[n][2] > now_s - .5: bascules[0] += avant[n][1] != e[1]
                avant[n] = (*e, now_s)
        for q in players:  # demi-tours réels en profondeur d'un défenseur, ballon à 60 m ou moins de son but (1 m/s au moins de chaque côté)
            if q.poste not in ("DC", "LB", "RB") or abs(ball.position.x - defense.own_goal(q.team).x) > 60: continue
            v = q.velocity.x; s = 1 if v > 1 else -1 if v < -1 else 0; o = allure.get(q.name)
            if s and o and o[0] != s and now_s - o[2] < 2: tours[0] += 1; tours[1] += o[2] - o[1] < 1.0
            if s: allure[q.name] = (s, o[1] if o and o[0] == s and now_s - o[2] < 2 else now_s, now_s)
        h = next((q for q in players if q.name == ball.holder), None)
        if h is None or h.poste == "GK" or now_s - der[0] < 1.0: return x
        der[0] = now_s; but = 105.0 if h.team == "home" else 0.0; s = lambda q: (abs(q.x - but), q.y - 34.0); D = [q for q in players if q.team != h.team and q.poste != "GK"]
        r = image(s(h.position), [s(q.position) for q in D], [s(q.position) for q in players if q.team == h.team and q is not h and q.poste != "GK"])
        if bloc is not None: z = sorted(s(bloc.reference(q, h.position, defense.DEFENSE_PLACEE, now_s)) for q in D); r["place"] = round(st.median(p[0] for p in z[:4]), 1); r["axe place"] = sum(16.5 <= p[0] <= 30 and abs(p[1]) <= 10 for p in z)
        if bloc is not None:  # qui traîne derrière la ligne, et d'où vient le trou : les places ou les joueurs
            o = sorted(D, key=lambda q: abs(q.position.x - but))[:4]; w = o[0]; g = self.assignments.get(w.name); pl = {q.name: s(bloc.reference(q, h.position, defense.DEFENSE_PLACEE, now_s)) for q in D}
            r["traîne"] = [g.role if g is not None else "bloc", w.poste, round(st.median(pl[q.name][0] for q in o) - pl[w.name][0], 1), round(st.median(pl[q.name][0] for q in o) - abs((g.target.x if g is not None else w.position.x) - but), 1), w.name in getattr(self, "holding", ())]
            y = sorted(pl[q.name][1] for q in o); r["trou places"] = round(max(v - u for u, v in zip(y, y[1:])), 1); dq = sorted(o, key=lambda q: q.position.y); c = max(range(3), key=lambda i: dq[i + 1].position.y - dq[i].position.y); r["paire"] = "-".join(sorted((dq[c].poste, dq[c + 1].poste))); r["roles paire"] = "+".join(sorted((self.assignments[q.name].role if q.name in self.assignments else "bloc") for q in dq[c:c + 2]))
            dev = [q for q in D if s(q.position)[0] > s(h.position)[0] + 1]; r["devant"] = [[self.assignments[q.name].role if q.name in self.assignments else "bloc", q.poste, pl[q.name][0] < s(h.position)[0]] for q in dev]
        r["bascules"], bascules[0], r["tours"], tours[:] = bascules[0], 0, list(tours), [0, 0]; P = {q.name: q for q in players}  # marqueurs près du but : note Marking, distance à l'attaquant, tient la ligne
        r["marq"] = [[round(effective_rating(P[n], "Marking")), round(P[n].position.distance_to(P[g.mate].position), 1), n in tient] for n, g in self.assignments.items() if g.role == defense.MARQUAGE and g.mate in P and P[g.mate].position.distance_to(defense.own_goal(P[n].team)) <= defense.DANGER_M]
        L.append(r); return x
    defense.DefensiveRoles.update = update; c = load_clubs(CLUBS_PATH, "Ligue 1"); random.seed(20260923 + k); match.simulate_match(c[(2 * k) % len(c)], c[(2 * k + 1) % len(c)]); defense.DefensiveRoles.update = vrai
    return L
def reel(m):
    from scripts.suivi_reel import read_skillcorner
    H = {}; L = []
    for r in csv.DictReader(open(glob.glob(f"data/externe/skillcorner/{m}/*dynamic_events.csv")[0], encoding="utf-8")):
        if r["event_type"] == "player_possession" and r["player_position"] != "GK":
            for f in range(int(r["frame_start"]), int(r["frame_end"]) + 1): H[f] = r["player_id"]
    for q in read_skillcorner(m):
        if q.number % 10 or q.number not in H: continue
        h = next((p for p in q.players if p.id == H[q.number]), None); D = [p for p in q.players if h is not None and p.team != h.team and p.role != "GK"]
        if h is None or len(D) < 8: continue
        but = 105.0 if h.team == "home" else 0.0; s = lambda p: (abs(p.x - but), p.y - 34.0)
        L.append(image(s(h), [s(p) for p in D], [s(p) for p in q.players if p.team == h.team and p.id != h.id and p.role != "GK"]))
    return L
def lire(vrai, dossiers):
    ch = lambda d: [m for f in sorted(glob.glob(os.path.join(d, "**", "ligne-*.json"), recursive=True)) for m in json.load(open(f, encoding="utf-8"))]
    for d in [vrai, *dossiers]:
        X = ch(d); print("==", d, len(X), "matchs")
        for lo, hi in TRANCHES:
            Q = [x for m in X for x in m if lo <= x["b"] < hi]; f = lambda k: [x[k] for x in Q if k in x]
            if len(Q) < 50: continue
            P = [st.fmean(x["ligne"] for x in m if lo <= x["b"] < hi) for m in X if any(lo <= x["b"] < hi for x in m)]; e = 1.96 * st.stdev(P) / len(P) ** .5
            print(f"  ballon à {lo}-{hi} m ({len(Q)}) : ligne à {st.fmean(f('ligne')):.1f} ± {e:.1f} m" + (f" (place demandée {st.fmean(f('place')):.1f})" if f("place") else "") + f", {st.fmean(f('b')) - st.fmean(f('ligne')):.1f} m devant le ballon ; derrière le ballon {st.fmean(f('derrière')):.1f} ; axe vide {sum(x['axe'] == 0 for x in Q) / len(Q):.0%}" + (f" (places {sum(x['axe place'] == 0 for x in Q if 'axe place' in x) / len(Q):.0%})" if f("axe place") else "")
                  + f", défenseurs {st.fmean(f('axe')):.1f}, attaquants {st.fmean(f('axe att')):.1f} dont libres à 5 m {sum(f('axe libre')) / max(1, sum(f('axe att'))):.0%} ; le plus reculé {st.fmean(f('retard')):.1f} m derrière, à plus de 3 m {sum(v > 3 for v in f('retard')) / len(Q):.0%} ; plus grand trou {st.fmean(f('trou')):.1f} m, plus de 18 m {sum(v > 18 for v in f('trou')) / len(Q):.0%} ; largeur {st.fmean(f('large')):.1f} ; dans la surface {st.fmean(f('surface')):.1f}" + (f" ; attaquants remis en jeu par le seul dernier homme {st.fmean(f('remis')):.2f}" if f("remis") else ""))
def debuts(m, lo, hi):
    """Épisodes de `seul` commencés avec le ballon de `lo` à `hi` m de la ligne de but, pour 100 min de ballon tenu (une image par seconde) : à 25-40 m, les échappées (`format-court/1.13`)."""
    n = 0; p = False
    for x in m: q = x["b"] < 40 and x["derrière"] == 0; n += q and not p and lo <= x["b"] < hi; p = q
    return 6000 * n / len(m)
def seul(m, d_max=40):
    """Face-à-face de course : épisodes où le porteur, à moins de 40 m de la ligne de but, n'a plus aucun défenseur de champ plus près du but que lui (à 1 m près). Distinct du « gardien : face-à-face » du banc, qui compte les tirs."""
    n = 0; p = False
    for x in m: q = x["b"] < d_max and x["derrière"] == 0; n += q and not p; p = q
    return n
def pente(R):
    """Mètres gagnés sur l'attaquant pour 10 points de Marking (droite des moindres carrés sur toutes les images des marqueurs)."""
    n = sum(r[0] for r in R); x = sum(r[1] for r in R) / n; y = sum(r[2] for r in R) / n; return -10 * (sum(r[4] for r in R) / n - x * y) / (sum(r[3] for r in R) / n - x * x)
def marking(avant, apres, tirages=2000):
    """Effet de la note Marking avec et sans la règle, même rééchantillonnage des matchs communs (bornes à 95 %)."""
    import random
    D = [{int(f.rsplit("-", 1)[1][:-5]) + i: m for f in glob.glob(os.path.join(d, "**", "ligne-*.json"), recursive=True) for i, m in enumerate(json.load(open(f, encoding="utf-8")))} for d in (avant, apres)]; K = sorted(set(D[0]) & set(D[1])); g = random.Random(0)
    def sommes(m, garde): Q = [q for x in m for q in x.get("marq", ()) if garde(q)]; return (len(Q), sum(q[0] for q in Q), sum(q[1] for q in Q), sum(q[0] ** 2 for q in Q), sum(q[0] * q[1] for q in Q))
    Z, X, L = {k: sommes(D[0][k], lambda q: True) for k in K}, {k: sommes(D[1][k], lambda q: True) for k in K}, {k: sommes(D[1][k], lambda q: not q[2]) for k in K}; T = []
    for _ in range(tirages): E = [g.choice(K) for _ in K]; z, x, l = (pente([S[k] for k in E]) for S in (Z, X, L)); T.append((z, x, l, x / z, l / z))
    bornes = lambda i: (sorted(t[i] for t in T)[int(.025 * tirages)], sorted(t[i] for t in T)[int(.975 * tirages)]); z, x, l = (pente([S[k] for k in K]) for S in (Z, X, L))
    for n, v, i in (("sans la règle, m pour 10 points", z, 0), ("avec", x, 1), ("avec, quand il ne tient pas la ligne", l, 2), ("part gardée", x / z, 3), ("part gardée quand il ne tient pas", l / z, 4)): print(f"  effet de Marking, {n} : {v:.2f} [{bornes(i)[0]:.2f} ; {bornes(i)[1]:.2f}]")
def ecarts(avant, *apres):
    """Écarts appariés par match, mêmes graines : moyenne avant -> après ; écart ± demi-intervalle à 95 % ; * : exclut 0."""
    ch = lambda d: {int(f.rsplit("-", 1)[1][:-5]) + i: m for f in glob.glob(os.path.join(d, "**", "ligne-*.json"), recursive=True) for i, m in enumerate(json.load(open(f, encoding="utf-8")))}; Z = ch(avant)
    for d in apres:
        X = ch(d); print("==", d, len(set(X) & set(Z)), "matchs communs")
        def e(nom, f):
            K = [k for k in Z if k in X and f(Z[k]) is not None and f(X[k]) is not None]; v = [f(X[k]) - f(Z[k]) for k in K]; m = st.fmean(v); i = 1.96 * st.stdev(v) / len(v) ** .5
            print(f"  {nom} : {st.fmean(f(Z[k]) for k in K):.2f} -> {st.fmean(f(X[k]) for k in K):.2f} ; {m:+.2f} ± {i:.2f}{' *' if abs(m) > i else ''}")
        e("porteur seul devant la défense, épisodes par match", seul)
        for lo, hi in ((0, 16), (16, 25), (25, 40)): e(f"… commencés à {lo}-{hi} m, pour 100 min de ballon tenu", lambda m: debuts(m, lo, hi))
        for lo, hi in ((16, 25), (25, 40), (40, 60)):
            part = lambda g: (lambda m: (lambda v: st.fmean(v) if len(v) > 9 else None)([g(x) for x in m if lo <= x["b"] < hi]))
            for n, g in (("dernier homme à plus de 3 m (%)", lambda x: 100 * (x["retard"] > 3)), ("retard (m)", lambda x: x["retard"]), ("ligne (m)", lambda x: x["ligne"]), ("axe vide (%)", lambda x: 100 * (x["axe"] == 0)), ("défenseurs côté but", lambda x: x["derrière"]), ("remis en jeu par le seul dernier", lambda x: x["remis"]), ("trou de plus de 18 m (%)", lambda x: 100 * (x["trou"] > 18))): e(f"ballon à {lo}-{hi} m, {n}", part(g))
        if any("bascules" in x for m in X.values() for x in m): e("bascules « tient / suit » par match", lambda m: sum(x.get("bascules", 0) for x in m))
        if any("tours" in x for m in X.values() for x in m):
            e("demi-tours en profondeur d'un défenseur, par match", lambda m: sum(x["tours"][0] for x in m)); e("… après moins de 1 s dans un sens", lambda m: sum(x["tours"][1] for x in m))
        if all(any(x.get("marq") for m in D.values() for x in m) for D in (Z, X)): marking(avant, d)
    for d in (avant, *apres):  # effet de la note Marking sur la distance à l'attaquant, avec et sans la règle
        Q = [q for m in ch(d).values() for x in m for q in x.get("marq", ())]
        if Q: print("==", d, f"marqueurs près du but : {len(Q)} images, tient la ligne {sum(q[2] for q in Q) / len(Q):.0%} ; distance à l'attaquant selon la note Marking : " + " ; ".join(f"{a}-{b - 1} {st.fmean(q[1] for q in R):.2f} m ({len(R)} images)" for a, b in ((0, 55), (55, 65), (65, 75), (75, 100)) if (R := [q for q in Q if a <= q[0] < b])))
def causes(dossiers):
    """Moteur : le plus reculé (rôle, sa place et sa cible par rapport à la ligne), le plus grand trou (paire, rôles, trou des places), les défenseurs devant le ballon (rôle, place derrière ou non)."""
    from collections import Counter
    for d in dossiers:
        X = [x for f in glob.glob(os.path.join(d, "**", "ligne-*.json"), recursive=True) for m in json.load(open(f, encoding="utf-8")) for x in m if "traîne" in x]; print("==", d)
        for lo, hi in ((16, 25), (25, 40), (40, 60)):
            Q = [x for x in X if lo <= x["b"] < hi]; n = len(Q); T = [x["traîne"] for x in Q if x["retard"] > 3]; C = Counter(t[0] for t in T)
            print(f"  ballon à {lo}-{hi} m : plus de 3 m derrière {len(T) / n:.0%} : " + " ; ".join(f"{r} {c / len(T):.0%} (place {st.fmean(t[2] for t in T if t[0] == r):.1f} m derrière la ligne, cible {st.fmean(t[3] for t in T if t[0] == r):.1f}" + (f", tient la ligne {sum(t[4] for t in T if t[0] == r) / c:.0%}" if r == "marquage" and len(T[0]) > 4 else "") + ")" for r, c in C.most_common(5)) + f" ; postes {[(a, f'{b / len(T):.0%}') for a, b in Counter(t[1] for t in T).most_common(4)]}")
            G = [x for x in Q if x["trou"] > 18]; print(f"     trou de plus de 18 m {len(G) / n:.0%} : trou des places {st.fmean(x['trou places'] for x in G):.1f} m (hors trou {st.fmean(x['trou places'] for x in Q if x['trou'] <= 18):.1f}) ; paires {[(a, f'{b / len(G):.0%}') for a, b in Counter(x['paire'] for x in G).most_common(4)]} ; rôles {[(a, f'{b / len(G):.0%}') for a, b in Counter(x['roles paire'] for x in G).most_common(5)]}")
            V = [v for x in Q for v in x["devant"]]; print(f"     devant le ballon {len(V) / n:.1f} par image, dont place derrière le ballon {sum(v[2] for v in V) / max(1, len(V)):.0%} ; postes {[(a, round(b / n, 2)) for a, b in Counter(v[1] for v in V).most_common(6)]} ; rôles {[(a, f'{b / len(V):.0%}') for a, b in Counter(v[0] for v in V).most_common(4)]}")
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    quoi, *a = sys.argv[1:]
    if quoi == "lire": lire(a[0], a[1:])
    elif quoi == "causes": causes(a)
    elif quoi == "ecarts": ecarts(*a)
    else:
        F = [(k, *a[3:]) for k in range(int(a[0]), int(a[0]) + int(a[1]))] if quoi == "jouer" else sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob("data/externe/skillcorner/*/*_match.json"))
        with ProcessPoolExecutor(4, max_tasks_per_child=1) as ex: rs = list(ex.map(un if quoi == "jouer" else reel, F))
        d = a[2] if quoi == "jouer" else a[0]; os.makedirs(d, exist_ok=True); json.dump(rs, open(os.path.join(d, f"ligne-{a[0] if quoi == 'jouer' else 'reel'}.json"), "w", encoding="utf-8"), ensure_ascii=False)
