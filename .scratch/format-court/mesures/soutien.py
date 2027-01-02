"""Partenaires proches du porteur laissés libres (`format-court/1.14a`) : place des défenseurs ou marquage ?
python soutien.py jouer DEBUT N DOSSIER | reel DOSSIER | lire REEL DOSSIER…
Une image par seconde, ballon tenu par un joueur de champ. Par tiers : adversaires autour du ballon, soutiens à 15 m ou moins devant ou à hauteur (écart de l'adversaire le plus proche) ; moteur : rôle de cet adversaire, écart à sa place, pressing d'équipe."""
import csv, glob, json, math, os, sys, statistics as st
from collections import Counter, defaultdict
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd(), os.path.join(os.getcwd(), "src")]
TIERS = (("35 premiers m", -9, 35), ("milieu", 35, 70), ("35 derniers m", 70, 120)); RAYONS = (5, 10, 15, 20, 25, 30)
def image(h, mates, adv):
    """`h`, `mates`, `adv` : positions dans le sens de l'attaque -> (x du ballon, adversaires par rayon, adversaires entre le ballon et leur but, [(écart de l'adversaire, son rang)] par soutien)."""
    d = [math.dist(h, q) for q in adv]; s = []
    for m in mates:
        if math.dist(h, m) <= 15 and m[0] - h[0] >= -8: e = [math.dist(m, q) for q in adv]; s.append((round(min(e), 1), e.index(min(e)), round(m[0] - h[0], 1)))
    return round(h[0], 1), [sum(x <= r for x in d) for r in RAYONS], sum(q[0] > h[0] for q in adv), s, round(min(d), 1)
def un(arg):
    k, *reg = arg; import importlib, random, scripts.processus  # noqa: F401
    from v2engine import defense, match
    for r in reg: n, v = r.split("="); m, n = n.split("."); m = importlib.import_module("v2engine." + m); assert hasattr(m, n); setattr(m, n, float(v))
    from ligue1sim.clubs import load_clubs; from ligue1sim.season import CLUBS_PATH
    L = []; vrai = defense.DefensiveRoles.update; dernier = [-9.0]
    def update(self, players, ball, bloc, now_s, *a, **p):
        x = vrai(self, players, ball, bloc, now_s, *a, **p); h = next((q for q in players if q.name == ball.holder), None)
        if h is None or h.poste == "GK" or now_s - dernier[0] < 1.0: return x
        dernier[0] = now_s; s = (lambda q: (q.x, q.y)) if h.team == "home" else (lambda q: (105 - q.x, 68 - q.y)); A = [q for q in players if q.team != h.team and q.poste != "GK"]; eq = A[0].team
        z, n, entre, S, near = image(s(h.position), [s(q.position) for q in players if q.team == h.team and q is not h and q.poste != "GK"], [s(q.position) for q in A]); T = []
        for e, i, dx in S:
            q = A[i]; r = self.assignments.get(q.name); place = r.reference if r is not None and r.reference is not None else None if bloc is None else bloc.reference(q, h.position, defense.DEFENSE_PLACEE, now_s)
            T.append((e, r.role if r is not None else "bloc", round(q.position.distance_to(place), 1) if place is not None else None, dx))
        L.append((z, n, entre, T, near, self.trigger_until.get(eq, 0.0) > now_s)); return x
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
        h = next((p for p in q.players if p.id == H[q.number]), None)
        if h is None: continue
        s = (lambda p: (p.x, p.y)) if h.team == "home" else (lambda p: (105 - p.x, 68 - p.y))
        z, n, e, S, near = image(s(h), [s(p) for p in q.players if p.team == h.team and p.id != h.id and p.role != "GK"], [s(p) for p in q.players if p.team != h.team and p.role != "GK"]); L.append((z, n, e, [(a, "réel", None, dx) for a, _, dx in S], near, False))
    return L
def ecarts(avant, apres):
    """Par match, même graine : points de partenaires proches libres en plus, hors des 35 derniers mètres puis dedans."""
    R = [{int(f.rsplit("-", 1)[1][:-5]) + i: m for f in glob.glob(os.path.join(d, "**", "soutien-*.json"), recursive=True) for i, m in enumerate(json.load(open(f, encoding="utf-8")))} for d in (avant, apres)]
    for g, lo, hi in (("ballon à moins de 70 m de son but", -9, 70), ("35 derniers m", 70, 120)):
        part = lambda m: [s[0] > 7 for x in m if lo <= x[0] < hi for s in x[3]]; K = [k for k in R[0] if k in R[1] and part(R[0][k]) and part(R[1][k])]
        if len(K) > 1: yield g, [100 * (st.fmean(part(R[1][k])) - st.fmean(part(R[0][k]))) for k in K]
def lire(vrai, dossiers):
    ch = lambda d: [x for f in glob.glob(os.path.join(d, "**", "soutien-*.json"), recursive=True) for m in json.load(open(f, encoding="utf-8")) for x in m]; V = ch(vrai); moy = lambda v: sum(v) / max(1, len(v))
    for d in dossiers:
        X = ch(d); print("==", d, len(X), "images ; réel", len(V))
        for g, e in ecarts(dossiers[0], d) if d != dossiers[0] else ():
            print(f"  écart apparié contre {dossiers[0].rstrip('/').split('/')[-1]}, {len(e)} matchs, {g}, libres à 7 m : {st.fmean(e):+.1f} ± {1.96 * st.stdev(e) / len(e) ** .5:.1f} points")
        for t, lo, hi in TIERS:
            for nom, Q in (("réel", V), ("moteur", X)):
                Q = [x for x in Q if lo <= x[0] < hi]; T = [s for x in Q for s in x[3]]
                if not T: continue
                print(f"  {t:14} {nom:6} {len(Q):6} images ; adversaires à " + ", ".join(f"{r} m {moy([x[1][i] for x in Q]):.2f}" for i, r in enumerate(RAYONS)) + f" ; derrière le ballon {moy([x[2] for x in Q]):.1f} ; soutiens {len(T) / len(Q):.2f}, libres à 7 m {moy([s[0] > 7 for s in T]):.0%}, à 4 m {moy([s[0] > 4 for s in T]):.0%}, écart moyen {moy([s[0] for s in T]):.1f} m")
            Q = [x for x in X if lo <= x[0] < hi]
            for p in (False, True):
                T = [s for x in Q if x[5] == p for s in x[3]]; C = Counter(s[1] for s in T)
                if T: print(f"       moteur, pressing d'équipe {'oui' if p else 'non'} ({moy([x[5] == p for x in Q]):.0%} des images) : libres {moy([s[0] > 7 for s in T]):.0%} ; adversaire le plus proche : " + " ; ".join(f"{r} {n / len(T):.0%} (écart {moy([s[0] for s in T if s[1] == r]):.1f} m, à {moy([s[2] for s in T if s[1] == r and s[2] is not None]):.1f} m de sa place)" for r, n in C.most_common(6)))
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    quoi, *a = sys.argv[1:]
    if quoi == "lire": lire(a[0], a[1:])
    else:
        F = [(k, *a[3:]) for k in range(int(a[0]), int(a[0]) + int(a[1]))] if quoi == "jouer" else sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob("data/externe/skillcorner/*/*_match.json"))
        with ProcessPoolExecutor(4, max_tasks_per_child=1) as ex: rs = list(ex.map(un if quoi == "jouer" else reel, F))
        d = a[2] if quoi == "jouer" else a[0]; os.makedirs(d, exist_ok=True); json.dump(rs, open(os.path.join(d, f"soutien-{a[0] if quoi == 'jouer' else 'reel'}.json"), "w", encoding="utf-8"), ensure_ascii=False)
