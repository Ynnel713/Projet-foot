"""Quand le ballon file vers un côté, les défenseurs se mettent-ils à glisser aussi vite qu'en vrai ? (`format-court/1.06`, après l'essai G) python glissement_vitesse.py reel | moteur DEBUT N
Cinq images par seconde. Départ : le ballon bouge de 12 m ou plus vers un côté en 1,6 s, y arrive à 16 m de l'axe au moins, même équipe en possession pendant 4 s, ballon à 20-85 m du but défendu. Par poste : avance moyenne
des joueurs dans le sens du ballon 1, 2, 3, 4 s après le départ, part du déplacement du ballon, et vitesse latérale avant le départ. Les joueurs à moins de 6 m du point d'arrivée sont à part (sortie sur le receveur)."""
import csv, glob, json, os, statistics as st, sys
from collections import defaultdict
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd(), os.path.join(os.getcwd(), "src")]
P = {"DC": "centraux", "CB": "centraux", "LCB": "centraux", "RCB": "centraux", "LB": "latéraux", "RB": "latéraux", "LWB": "latéraux", "RWB": "latéraux", "MDC": "axiaux", "MC": "axiaux", "MOC": "axiaux", "LM": "axiaux", "RM": "axiaux", "DM": "axiaux",
     "LDM": "axiaux", "RDM": "axiaux", "AM": "axiaux", "AD": "ailiers", "AG": "ailiers", "MD": "ailiers", "MG": "ailiers", "LW": "ailiers", "RW": "ailiers", "LF": "ailiers", "RF": "ailiers", "BU": "pointe", "ATT": "pointe", "CF": "pointe"}
def lire(I):  # (équipe, (x, y) ballon, {joueur: (équipe, x, y, poste)}, arrêt)
    L, i = [], 5
    while i + 20 < len(I):
        e, b, J, m = I[i]; F = I[i - 5:i + 21]
        if e is None or any(f[3] or f[0] != e or f[1] is None for f in F): i += 1; continue
        d = I[i + 8][1][1] - b[1]; c = 1 if d > 0 else -1; g = (lambda x: 105 - x) if e == "home" else (lambda x: x)
        if abs(d) < 12 or (I[i + 8][1][1] - 34) * c < 16 or not 20 <= g(b[0]) < 85 or abs(I[i + 1][1][1] - b[1]) < .8: i += 1; continue
        for n, q in J.items():
            if q[0] == e or q[3] not in P or any(n not in f[2] for f in F): continue
            y = [f[2][n][2] * c for f in F]; B = [f[1][1] * c for f in F]; a = F[13][1]; x, z = J[n][1:3]
            L.append([P[q[3]], "près" if ((a[0] - x) ** 2 + (a[1] - z) ** 2) ** .5 < 6 else "loin", "côté ballon" if (z - 34) * c > 0 else "côté opposé", y[5] - y[0], *(y[5 + k] - y[5] for k in (5, 10, 15, 20)), *(B[5 + k] - B[5] for k in (5, 10, 15, 20))])
        i += 20
    return L
def un(k):
    import serre; G = []; serre.relever = lambda k, t: G.append(t) or {"k": k}; serre.un((k,)); t = G[0]; I = []; e = None
    for x in t.ticks[::round(.2 / t.tick_seconds)]:
        h = next((p.team for p in x.players if p.name == x.ball.holder), None); e = None if x.ball.dead else h or e
        I.append((e, (x.ball.position.x, x.ball.position.y), {p.name: (p.team, p.position.x, p.position.y, p.poste) for p in x.players}, x.ball.dead))
    return lire(I)
def reel(m):
    from scripts.suivi_reel import read_skillcorner
    H, I, e = {}, [], None
    for r in csv.DictReader(open(glob.glob(f"data/externe/skillcorner/{m}/*dynamic_events.csv")[0], encoding="utf-8")):
        if r["event_type"] == "player_possession":
            for f in range(int(r["frame_start"]), int(r["frame_end"]) + 1): H[f] = r["player_id"]
    for q in read_skillcorner(m):
        if q.number % 2: continue
        J = {p.id: (p.team, p.x, p.y, p.role) for p in q.players}; h = H.get(q.number); e = None if q.phase is None else J[h][0] if h in J else e
        b = (q.ball[0], q.ball[1]) if q.ball else J[h][1:3] if h in J else None; I.append((e, b, J, q.phase is None))
    return lire(I)
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    T = sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob("data/externe/skillcorner/*/*_match.json"))
    with ProcessPoolExecutor(4, max_tasks_per_child=1) as ex: R = list(ex.map(reel, T)) if sys.argv[1] == "reel" else list(ex.map(un, range(int(sys.argv[2]), int(sys.argv[2]) + int(sys.argv[3]))))
    X = [r for m in R for r in m]; f = lambda Q, i: st.fmean(r[i] for r in Q); print(sys.argv[1:], len(R), "matchs", len(X), "joueurs-départs")
    for z in ("loin", "près"):
        for p in ("centraux", "latéraux", "axiaux", "ailiers", "pointe"):
            for c in ("côté ballon", "côté opposé"):
                Q = [r for r in X if r[:3] == [p, z, c]]
                if len(Q) > 15: print(f"  {z} {p:9}{c:12}{len(Q):5} ; avant {f(Q, 3):+.2f} m en 1 s ; après 1, 2, 3, 4 s {f(Q, 4):+.1f} {f(Q, 5):+.1f} {f(Q, 6):+.1f} {f(Q, 7):+.1f} m ; ballon {f(Q, 8):.0f} {f(Q, 9):.0f} {f(Q, 10):.0f} {f(Q, 11):.0f} ; part {f(Q, 4) / f(Q, 8):.2f} {f(Q, 5) / f(Q, 9):.2f} {f(Q, 6) / f(Q, 10):.2f} {f(Q, 7) / f(Q, 11):.2f}")
