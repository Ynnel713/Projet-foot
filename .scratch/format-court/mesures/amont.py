"""Test d'amont (`format-court/1.14`, DEC-394) : à situation semblable, un joueur pressé perd-il trop peu le ballon à cause des partenaires disponibles, de son choix, de la passe ou de la réception ?
python amont.py jouer DEBUT N DOSSIER [réglages de serre.py] | reel DOSSIER | lire REEL DOSSIER… | cas N (actions réelles à vérifier à l'œil)
Une ligne par passe : pression (m), x du passeur vers le but, partenaires de champ [(distance, avance, adversaire le plus proche, écart de l'adversaire à la ligne de passe, visé)], réussie (premier joueur à tenir le ballon ensuite : un partenaire, des deux côtés, et non le verdict du fournisseur), encore à l'équipe 5 s après, de première, en l'air."""
import csv, glob, json, math, os, sys
from bisect import bisect_left
from collections import Counter, defaultdict
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.join(os.getcwd(), ".scratch/format-court/mesures"), os.getcwd(), os.path.join(os.getcwd(), "src")]
def ligne(a, b, adv):
    """Plus petit écart d'un adversaire au segment a-b, hors du premier mètre et demi."""
    ux, uy = b[0] - a[0], b[1] - a[1]; l = math.hypot(ux, uy) or 1e-9; m = 99.0
    for x, y in adv:
        s = ((x - a[0]) * ux + (y - a[1]) * uy) / l
        if 1.5 < s < l: m = min(m, abs((x - a[0]) * uy - (y - a[1]) * ux) / l)
    return m
def offre(a, mates, adv, vise):
    return [(round(math.dist(a, p), 1), round(p[0] - a[0], 1), round(min(math.dist(p, q) for q in adv), 1), round(ligne(a, p, adv), 1), n == vise) for n, p in mates.items()]
def un(arg):
    k, *reg = arg; import serre; garde = []; serre.relever = lambda k, t: garde.append(t) or {"k": k}; serre.un((k, *reg)); t = garde[0]; dt = t.tick_seconds; T = t.ticks; M = [x.minute for x in T]; L = []
    J = [(d.minute, d.player, d.target, bool(d.one_touch)) for d in t.decisions if d.action == "pass" and d.target] + [(h.minute, h.player, h.target, True) for h in t.headers if h.gesture == "remise" and h.target]
    for m, qui, cible, prem in sorted(J):
        i = min(len(M) - 1, bisect_left(M, m)); x = T[i]; P = {p.name: p for p in x.players}; a = P.get(qui)
        if a is None or cible not in P or a.poste == "GK" or P[cible].poste == "GK" or any(y.ball.dead for y in T[max(0, i - 2):i + 1]): continue
        s = (lambda q: (q.x, q.y)) if a.team == "home" else (lambda q: (105 - q.x, 68 - q.y)); adv = [s(p.position) for p in x.players if p.team != a.team and p.poste != "GK"]; ici = s(a.position)
        mates = {n: s(p.position) for n, p in P.items() if p.team == a.team and n != qui and p.poste != "GK"}; haut = 0.0; recu = fin = None
        for y in T[i + 1:i + int(6 / dt)]:
            if y.ball.dead: recu = recu or "arrêt"; break
            haut = max(haut, y.ball.z or 0.0)
            if y.ball.holder and y.ball.holder != qui: recu = "oui" if P[y.ball.holder].team == a.team else "non"; break
        q = next((y for y in T[i + int(5 / dt):i + int(65 / dt)] if y.ball.holder and not y.ball.dead), None); fin = q is not None and P.get(q.ball.holder) is not None and P[q.ball.holder].team == a.team
        L.append((round(min(math.dist(ici, q) for q in adv), 1), round(ici[0], 1), offre(ici, mates, adv, cible), recu == "oui", fin, prem, haut > 1.8))
    return L
def reel(m, cas=0):
    from scripts.suivi_reel import read_skillcorner
    R = sorted((r for r in csv.DictReader(open(glob.glob(f"data/externe/skillcorner/{m}/*dynamic_events.csv")[0], encoding="utf-8")) if r["event_type"] == "player_possession"), key=lambda r: int(r["frame_start"])); fins = {int(r["frame_end"]) for r in R}; F = {}; Z = {}; B = {}; L = []; debuts = [int(r["frame_start"]) for r in R]; eq = {}
    for q in read_skillcorner(m):
        for p in q.players: eq[p.id] = p.team
        if q.number in fins: F[q.number] = q.players
    for l in open(glob.glob(f"data/externe/skillcorner/{m}/*tracking_extrapolated.jsonl")[0]):
        q = json.loads(l); b = q.get("ball_data") or {}
        if b.get("z") is not None: Z[q["frame"]] = b["z"]; B[q["frame"]] = (b["x"], b["y"])
    for i, r in enumerate(R):
        f = int(r["frame_end"]); P = F.get(f)
        if r["end_type"] != "pass" or r["pass_outcome"] not in ("successful", "unsuccessful") or r["player_position"] == "GK" or not P: continue
        a = next((p for p in P if p.id == r["player_id"]), None); c = next((p for p in P if p.id == r["player_targeted_id"]), None)
        if a is None or c is None or c.role == "GK" or c.team != a.team: continue
        s = (lambda q: (q.x, q.y)) if a.team == "home" else (lambda q: (105 - q.x, 68 - q.y)); adv = [s(p) for p in P if p.team != a.team and p.role != "GK"]; ici = s(a)
        j = bisect_left(debuts, f + 50); n = R[j - 1] if j and j - 1 > i and int(R[j - 1]["frame_end"]) >= f + 50 else R[j] if j < len(R) else None  # tenu à 5 s, sinon la prise suivante (remise en jeu comprise)
        z = max((Z.get(k, 0.0) for k in range(f, min(f + 60, debuts[i + 1] if i + 1 < len(R) else f + 60) + 1)), default=0.0)
        mates = {p.id: s(p) for p in P if p.team == a.team and p.id != a.id and p.role != "GK"}
        L.append((round(min(math.dist(ici, q) for q in adv), 1), round(ici[0], 1), offre(ici, mates, adv, c.id), i + 1 < len(R) and eq.get(R[i + 1]["player_id"]) == a.team, n is not None and eq.get(n["player_id"]) == a.team, r["one_touch"] == "True" or r["is_header"] == "True", z > 1.8))
        if cas and i % 60 == 7:
            nx = R[i + 1] if i + 1 < len(R) else None; b = B.get(f); print(f"match {m} image {f} : {r['player_name']} -> {r['player_targeted_name']} ; suivi {ici[0]:.0f},{ici[1]:.0f}, fournisseur {float(r['x_end']) + 52.5:.0f},{float(r['y_end']) + 34:.0f} ; pression {L[-1][0]} m, fournisseur « {r.get('overall_pressure_end')} » ; cible à {math.dist(ici, s(c)):.0f} m, fournisseur {r.get('pass_distance')} ; {r['pass_outcome']} ; ensuite {nx and nx['player_name']} ({'même équipe' if nx and eq.get(nx['player_id']) == a.team else 'adverse'})")
    return L
MARQ = (("0-2", 2), ("2-4", 4), ("4-7", 7), ("7+", 1e9)); classe = lambda o: (next(n for n, h in MARQ if o[2] <= h), "avant" if o[1] > 0.5 * o[0] else "autre", "courte" if o[0] < 12 else "moyenne" if o[0] < 25 else "longue", "ouverte" if o[3] > 2 else "fermée")
def charger(d): return [p for f in glob.glob(os.path.join(d, "**", "amont-*.json"), recursive=True) for m in json.load(open(f, encoding="utf-8")) for p in m]
def resume(Q):
    O, C, R, G = Counter(), Counter(), Counter(), Counter(); n = len(Q)
    for p in Q:
        for o in p[2]:
            k = classe(o); O[k] += 1 / n
            if o[4]: C[k] += 1; R[k] += p[3]; G[k] += p[4] and p[3]
    return n, O, C, R, G
def chaine(V, X):
    """Part perdue (prise par l'adversaire, ou perdue dans les 5 s) du réel au moteur, un maillon changé à la fois : offre, choix, passe, réception."""
    (nv, Ov, Cv, Rv, Gv), (nx, Ox, Cx, Rx, Gx) = resume(V), resume(X); K = [k for k in set(Ov) | set(Ox)]
    w = lambda C, O, n: {k: (C[k] + .5) / (O[k] * n + 1) for k in K}; taux = lambda R, C: {k: (R[k] + 3 * sum(R.values()) / sum(C.values())) / (C[k] + 3) for k in K}
    wv, wx, rv, rx, gv, gx = w(Cv, Ov, nv), w(Cx, Ox, nx), taux(Rv, Cv), taux(Rx, Cx), taux(Gv, Rv), taux(Gx, Rx)
    def perdu(O, W, r, g): s = sum(O[k] * W[k] for k in K); return 1 - sum(O[k] * W[k] / s * r[k] * g[k] for k in K)
    etapes = [perdu(Ov, wv, rv, gv), perdu(Ox, wv, rv, gv), perdu(Ox, wx, rv, gv), perdu(Ox, wx, rx, gv), perdu(Ox, wx, rx, gx)]; rebours = [perdu(Ov, wv, rv, gv), perdu(Ov, wv, rv, gx), perdu(Ov, wv, rx, gx), perdu(Ov, wx, rx, gx), perdu(Ox, wx, rx, gx)]
    return etapes, rebours
def lire(vrai, dossiers):
    V = charger(vrai)
    for d in dossiers:
        X = charger(d); print("==", d, len(X), "passes ; réel", len(V))
        for nom, a, b in (("pressé, 0-2 m", -1, 2), ("pressé, 2-4 m", 2, 4), ("4-7 m", 4, 7), ("libre, 7 m +", 7, 99)):
            for z, lo, hi in (("partout", -9, 120), ("35 premiers m", -9, 35), ("milieu", 35, 70), ("35 derniers m", 70, 120)):
                A, B = ([p for p in Q if a < p[0] <= b and lo <= p[1] < hi] for Q in (V, X))
                if len(A) < 80 or len(B) < 80: continue
                brut = [1 - sum(p[4] for p in Q) / len(Q) for Q in (A, B)]; e, r = chaine(A, B); f = [r[1] - r[0], r[2] - r[1], r[3] - r[2], r[4] - r[3]][::-1]; g = [e[i + 1] - e[i] for i in range(4)]
                print(f"  {nom}, {z} ({len(A)} / {len(B)}) : perdu réel {e[0]:.1%}, moteur {e[4]:.1%} (ballon plus à l'équipe 5 s après, sans autre condition : {brut[0]:.1%} et {brut[1]:.1%}) ; écart dû à : partenaires {100 * g[0]:+.1f} ({100 * f[0]:+.1f}), choix {100 * g[1]:+.1f} ({100 * f[1]:+.1f}), passe {100 * g[2]:+.1f} ({100 * f[2]:+.1f}), réception {100 * g[3]:+.1f} ({100 * f[3]:+.1f})")
                if z != "partout": continue
                for t, Q in (("réel", A), ("moteur", B)):
                    n = len(Q); ok = lambda f: sum(sum(1 for o in p[2] if f(o)) for p in Q) / n; v = [o for p in Q for o in p[2] if o[4]]; m = lambda f: sum(map(f, v)) / len(v)
                    print(f"     {t:6} partenaires à 25 m ou moins {ok(lambda o: o[0] <= 25):.1f}, dont libres (7 m +) {ok(lambda o: o[0] <= 25 and o[2] > 7):.1f}, libres et ligne ouverte {ok(lambda o: o[0] <= 25 and o[2] > 7 and o[3] > 2):.1f}, libres devant {ok(lambda o: o[0] <= 25 and o[2] > 7 and o[1] > .5 * o[0]):.1f} ; le plus proche {sum(min(o[0] for o in p[2]) for p in Q) / n:.1f} m | vise : libre {m(lambda o: o[2] > 7):.0%}, serré à 4 m {m(lambda o: o[2] <= 4):.0%}, ligne fermée {m(lambda o: o[3] <= 2):.0%}, vers l'avant {m(lambda o: o[1] > .5 * o[0]):.0%}, {m(lambda o: o[0]):.0f} m | réussie {sum(p[3] for p in Q) / n:.0%}, gardée ensuite {sum(p[3] and p[4] for p in Q) / max(1, sum(p[3] for p in Q)):.0%}")
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    quoi, *a = sys.argv[1:]; tous = sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob("data/externe/skillcorner/*/*_match.json"))
    if quoi == "lire": lire(a[0], a[1:])
    elif quoi == "cas": [reel(m, 1) for m in tous[:int(a[0])]]
    else:
        F = [(k, *a[3:]) for k in range(int(a[0]), int(a[0]) + int(a[1]))] if quoi == "jouer" else tous
        with ProcessPoolExecutor(4, max_tasks_per_child=1) as ex: rs = list(ex.map(un if quoi == "jouer" else reel, F))
        d = a[2] if quoi == "jouer" else a[0]; os.makedirs(d, exist_ok=True); json.dump(rs, open(os.path.join(d, f"amont-{a[0] if quoi == 'jouer' else 'reel'}.json"), "w", encoding="utf-8"), ensure_ascii=False)
