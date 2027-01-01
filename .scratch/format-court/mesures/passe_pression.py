"""Passes selon la pression sur le passeur (`format-court/1.04`) : longueur, hauteur, sens, réussite ; et la part de l'écart au réel due au choix des passes ou à leur réussite.
python passe_pression.py jouer DEBUT N DOSSIER [réglages de serre.py] | reel DOSSIER | lire DOSSIER_REEL DOSSIER [DOSSIER…]
Une ligne par passe (pied et tête) : pression au départ (plus proche adversaire de champ), longueur jusqu'au partenaire visé, en l'air (plus de 1,8 m), sens, réussie (premier joueur à tenir
ou jouer le ballon ensuite : un partenaire), de première. Remises en jeu et gardiens écartés."""
import csv, glob, json, math, os, random, sys
from bisect import bisect_left
from collections import Counter, defaultdict
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd(), os.path.join(os.getcwd(), "src")]
def presse(d): return "0-2 m" if d <= 2 else "2-4 m" if d <= 4 else "4-7 m" if d <= 7 else "7 m +"
def sorte(l, haute, dx): return (("courte" if l < 12 else "moyenne" if l < 25 else "longue") + (" en l'air" if haute else " au sol"), "avant" if dx > .5 * l else "arrière" if dx < -.5 * l else "côté")
def un(a):
    k, *reg = a; import serre; garde = []
    lecture = serre.relever; serre.relever = lambda k, t: garde.append(t) or lecture(k, t)
    releve = serre.un((k, *reg)); t = garde[0]; dt = t.tick_seconds; M = [x.minute for x in t.ticks]; L = []
    J = [(d.minute, d.player, d.target, bool(d.one_touch)) for d in t.decisions if d.action == "pass" and d.target] + [(h.minute, h.player, h.target, True) for h in t.headers if h.gesture == "remise" and h.target]
    suite = sorted([(r.minute, r.player) for r in t.receptions] + [(h.minute, h.player) for h in t.headers] + [(e.minute, e.player) for e in t.events if e.kind in ("dégagement", "contrôle raté", "arrêt")])
    E = {p.name: p.team for x in (t.ticks[0], t.ticks[-1]) for p in x.players}
    for m, qui, cible, prem in sorted(J):
        i = min(len(M) - 1, bisect_left(M, m)); x = t.ticks[i]; P = {p.name: p for p in x.players}; a, b = P.get(qui), P.get(cible)
        if a is None or b is None or a.poste == "GK" or any(y.ball.dead for y in t.ticks[max(0, i - 2):i + 1]): continue
        haut, apres = 0., None; fin = next((s for s in suite[bisect_left(suite, (m, "")):] if s[0] > m + 1e-9 and s[1] != qui), (math.inf, None))
        for y in t.ticks[i + 1:i + int(6 / dt)]:
            if y.minute > fin[0] + 1e-9: apres = E.get(fin[1]); break
            if y.ball.dead: break
            haut = max(haut, y.ball.z or 0.)
            if y.ball.holder and y.ball.holder != qui: apres = E.get(y.ball.holder); break
        s = 1 if a.team == "home" else -1; l = a.position.distance_to(b.position)
        L.append((presse(min(a.position.distance_to(p.position) for p in x.players if p.team != a.team and p.poste != "GK")), *sorte(l, haut > 1.8, s * (b.position.x - a.position.x)), apres == a.team, prem, min(b.position.distance_to(p.position) for p in x.players if p.team != a.team and p.poste != "GK")))
    return L, releve
def reel(m):
    from scripts.suivi_reel import read_skillcorner
    R = sorted((r for r in csv.DictReader(open(glob.glob(f"data/externe/skillcorner/{m}/*dynamic_events.csv")[0], encoding="utf-8")) if r["event_type"] == "player_possession"), key=lambda r: int(r["frame_start"])); fins = {int(r["frame_end"]) for r in R}; F = {}; Z = {}; L = []
    for q in read_skillcorner(m):
        if q.number in fins: F[q.number] = q.players
    for l in open(glob.glob(f"data/externe/skillcorner/{m}/*tracking_extrapolated.jsonl")[0]):
        q = json.loads(l); b = q.get("ball_data") or {}
        if b.get("z") is not None: Z[q["frame"]] = b["z"]
    for r, n in zip(R, R[1:] + [None]):
        f = int(r["frame_end"]); P = F.get(f)
        if r["end_type"] != "pass" or r["pass_outcome"] not in ("successful", "unsuccessful") or r["player_position"] == "GK" or not P or not r["player_targeted_x_pass"]: continue
        h = next((p for p in P if p.id == r["player_id"]), None)
        if h is None: continue
        c = next((p for p in P if p.id == r["player_targeted_id"]), None)
        d = min(math.hypot(h.x - p.x, h.y - p.y) for p in P if p.team != h.team and p.role != "GK"); dx, dy = float(r["player_targeted_x_pass"]) - float(r["x_end"]), float(r["player_targeted_y_pass"]) - float(r["y_end"])
        z = max((Z.get(k, 0.) for k in range(f, min(f + 60, int(n["frame_start"]) if n else f + 60) + 1)), default=0.)
        L.append((presse(d), *sorte(math.hypot(dx, dy), z > 1.8, dx), r["pass_outcome"] == "successful", r["one_touch"] == "True" or r["is_header"] == "True", min((math.hypot(c.x - p.x, c.y - p.y) for p in P if p.team != h.team and p.role != "GK"), default=99.) if c else None))
    return L
def lire(vrai, dossiers):
    def charger(d): return [tuple(p) for f in glob.glob(os.path.join(d, "**", "passes-*.json"), recursive=True) for m in json.load(open(f, encoding="utf-8")) for p in m]
    V = charger(vrai)
    for d in dossiers:
        X = charger(d); print("==", d.rstrip("/").split("/")[-1], len(X), "passes ; réel", len(V))
        for c in ("0-2 m", "2-4 m", "4-7 m", "7 m +"):
            A, B = [p for p in X if p[0] == c], [p for p in V if p[0] == c]
            if not A or not B: continue
            ra, rb = (sum(p[3] for p in Q) / len(Q) for Q in (A, B)); ca, cb = (Counter(p[1:3] for p in Q) for Q in (A, B)); S = set(ca) | set(cb)
            T = lambda Q, k: [p[3] for p in Q if p[1:3] == k]; ta, tb = {k: (sum(T(A, k)) / len(T(A, k)) if T(A, k) else None) for k in S}, {k: (sum(T(B, k)) / len(T(B, k)) if T(B, k) else None) for k in S}
            choix = sum((ca[k] / len(A) - cb[k] / len(B)) * ((ta[k] if ta[k] is not None else tb[k]) + (tb[k] if tb[k] is not None else ta[k])) / 2 for k in S)
            haut = lambda Q: f"{sum(p[1].endswith('l\'air') for p in Q) / len(Q):.1%}, longs {sum(p[1] == 'longue en l\'air' for p in Q) / len(Q):.1%}"
            print(f"  passeur pressé à {c} : en l'air {haut(A)} (réel {haut(B)})")
            print(f"  passeur pressé à {c} : réussies {ra:.0%} (réel {rb:.0%}) ; écart {ra - rb:+.1%} dont choix des passes {choix:+.1%}, réussite à passe égale {ra - rb - choix:+.1%} ; de première {sum(p[4] for p in A) / len(A):.0%} (réel {sum(p[4] for p in B) / len(B):.0%})")
            for l in ("courte au sol", "moyenne au sol", "longue au sol", "courte en l'air", "moyenne en l'air", "longue en l'air"):
                a, b = [p for p in A if p[1] == l], [p for p in B if p[1] == l]
                if b: print(f"     {l:17} {len(a) / len(A):4.0%} (réel {len(b) / len(B):4.0%}), vers l'avant {sum(p[2] == 'avant' for p in a) / max(1, len(a)):.0%} ({sum(p[2] == 'avant' for p in b) / len(b):.0%}), réussies {sum(p[3] for p in a) / max(1, len(a)):.0%} (réel {sum(p[3] for p in b) / len(b):.0%})")
    for d in dossiers:
        X = charger(d); print("== réussite selon l'adversaire de la cible au départ,", d.rstrip("/").split("/")[-1])
        for h in ("au sol", "en l'air"):
            for q, bas, haut in (("serrée 0-2 m", 0, 2), ("2-4 m", 2, 4), ("4-7 m", 4, 7), ("libre 7 m +", 7, 1e9)):
                A, B = ([p for p in Q if p[1].endswith(h) and p[5] is not None and bas < p[5] <= haut] for Q in (X, V)); na, nb = (sum(p[1].endswith(h) for p in Q) for Q in (X, V))
                print(f"  {h:8} cible {q:12} {len(A) / max(1, na):4.0%} (réel {len(B) / max(1, nb):4.0%}) réussies {sum(p[3] for p in A) / max(1, len(A)):.0%} (réel {sum(p[3] for p in B) / max(1, len(B)):.0%})")
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    quoi, *a = sys.argv[1:]
    if quoi == "lire": lire(a[0], a[1:])
    else:
        F = [(k, *a[3:]) for k in range(int(a[0]), int(a[0]) + int(a[1]))] if quoi == "jouer" else sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob("data/externe/skillcorner/*/*_match.json"))
        with ProcessPoolExecutor(4, max_tasks_per_child=1) as ex: rs = list(ex.map(un if quoi == "jouer" else reel, F))
        d = a[2] if quoi == "jouer" else a[0]; os.makedirs(d, exist_ok=True); 
        if quoi == "jouer": json.dump([r for _, r in rs], open(os.path.join(d, f"serre-{a[0]}.json"), "w", encoding="utf-8"), ensure_ascii=False); rs = [L for L, _ in rs]
        json.dump(rs, open(os.path.join(d, f"passes-{a[0] if quoi == 'jouer' else 'reel'}.json"), "w", encoding="utf-8"), ensure_ascii=False)
