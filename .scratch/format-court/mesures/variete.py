"""Variété du jeu, sur des matchs de Ligue 1 (`format-court/03`). python variete.py jouer DEBUT N DOSSIER [CONSTANTE=valeur module.NOM=valeur]  |  lire DOSSIER [DOSSIER…]
Chaque action a une sorte (nom du geste, sinon longueur et sens de la passe) ; un circuit est la suite des trois dernières actions de l'équipe avant un tir."""
import glob, importlib, json, math, os, random, statistics as st, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
import scripts.processus  # noqa: E402,F401
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from v2engine import match  # noqa: E402

def un(args):
    k, *reglages = args
    for r in reglages:
        nom, v = r.split("=")
        if nom == "envie":  # ce que vaut un gain de danger, et une perte, hors transition
            from v2engine import decision; decision._TRANSITION_WEIGHTS[None] = (float(v), 1.0 / float(v)); continue
        import aeration
        if aeration.poser(nom, float(v)): continue
        module, nom = nom.split("."); m = importlib.import_module("v2engine." + module); assert hasattr(m, nom), r; setattr(m, nom, float(v))
    clubs = load_clubs(CLUBS_PATH, "Ligue 1"); random.seed(20260923 + k)
    t = match.simulate_match(clubs[(2 * k) % len(clubs)], clubs[(2 * k + 1) % len(clubs)], record_every=5)
    def ou(m, n): return next((p.position for p in t.ticks[min(len(t.ticks) - 1, int(m * 60 / t.tick_seconds))].players if p.name == n), None)
    def sorte(e):
        if e.kind != "passe" or e.detail: return e.detail if e.kind == "passe" else e.kind
        a, b = ou(e.minute, e.player), ou(e.minute, e.other) if e.other else None
        if not a or not b: return "passe"
        d, x = math.hypot(b.x - a.x, b.y - a.y), (b.x - a.x) * (1 if e.team == "home" else -1)
        return ("passe courte" if d < 12 else "passe moyenne" if d < 25 else "passe longue au sol") + (" vers l'avant" if x > 0.5 * d else " en retrait" if x < -0.5 * d else " latérale")
    ev = [(e.minute, e.team, e.player, sorte(e)) for e in t.events if e.kind not in ("tir", "arrêt", "but", "hors-jeu", "faute")]
    porte = {}
    for d in t.decisions:
        if d.action == "dribble": porte[d.player] = porte.get(d.player, []) + [d.minute]
    tirs = []
    for s in t.shots:
        avant = [x for x in ev if x[1] == s.team and s.minute - 20 / 60 <= x[0] <= s.minute][-3:]
        seul = sum(s.minute - 6 / 60 <= m <= s.minute for m in porte.get(s.player, []))
        dist = math.hypot((105 if s.team == "home" else 0) - s.x, 34 - s.y)
        tirs.append({"circuit": [x[3] for x in avant] + ["porte" if seul >= 3 else "enchaîne"], "origine": s.origin, "zone": ("près" if dist < 11 else "surface" if dist < 18 else "loin") + (" axe" if abs(s.y - 34) < 7 else " côté"), "but": s.outcome == "but", "xg": s.xg})
    return {"k": k, "tirs": tirs, "actions": dict(Counter(x[3] for x in ev)), "buts": t.home_goals + t.away_goals, "score": [t.home_goals, t.away_goals], "corners": sum(r.kind == "corner" for r in t.restarts), "pertes": sum(e.kind == "perte" for e in t.events)}

def equivalent(c):
    n = sum(c.values()); return math.exp(-sum(v / n * math.log(v / n) for v in c.values())) if n else 0.0

def lire(dossiers):
    for d in dossiers:
        R = [r for f in sorted(glob.glob(os.path.join(d, "**", "variete-*.json"), recursive=True)) for r in json.load(open(f, encoding="utf-8"))]
        n = len(R); T = [t for r in R for t in r["tirs"]]; B = [t for t in T if t["but"]]
        ic = lambda v: f"{st.fmean(v):.2f} ± {1.96 * st.stdev(v) / len(v) ** .5:.2f}"
        print(f"\n== {os.path.basename(d)} : {n} matchs ; buts {ic([r['buts'] for r in R])} ; tirs {ic([len(r['tirs']) for r in R])} ; corners {ic([r['corners'] for r in R])} ; pertes {ic([r['pertes'] for r in R])}")
        a = sum((Counter(r["actions"]) for r in R), Counter())
        pas = {k: v for k, v in a.items() if k.startswith("passe") or k in ("une-deux", "renversement", "ballon piqué", "relance longue", "centre", "talonnade", "appel servi dans les pieds")}
        print(f"  passes en arrière {sum(v for k, v in pas.items() if 'en retrait' in k) / sum(pas.values()):.0%} (réel 31 %) ; en l'air {sum(a[k] for k in ('renversement', 'ballon piqué', 'relance longue', 'centre')) / sum(pas.values()):.1%} (réel 7,5 %)")
        print("  actions par match :", {k: round(v / n, 1) for k, v in a.most_common(26)})
        for nom, L in (("tirs", T), ("buts", B)):
            for q, f in (("circuits", lambda t: " > ".join(t["circuit"])), ("façons de finir", lambda t: (t["origine"], t["zone"], t["circuit"][-1]))):
                c = Counter(map(f, L)); m = sum(c.values())
                print(f"  {nom}, {q} : équivalent à {equivalent(c):.1f} également fréquents ({m} relevés) ; le plus fréquent {c.most_common(1)[0][1] / m:.0%} ; deux de suite pareils {sum((v / m) ** 2 for v in c.values()):.1%}")
            print("    origines :", {k: f"{v / len(L):.0%}" for k, v in Counter(t["origine"] for t in L).most_common()}, "; porté avant le tir :", f"{sum(t['circuit'][-1] == 'porte' for t in L) / len(L):.0%}")

if __name__ == "__main__":
    if sys.argv[1] == "lire": lire(sys.argv[2:])
    else:
        debut, n, dossier = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
        with ProcessPoolExecutor(4) as ex: rs = list(ex.map(un, [(k, *sys.argv[5:]) for k in range(debut, debut + n)]))
        json.dump(rs, open(os.path.join(dossier, f"variete-{debut}.json"), "w", encoding="utf-8"), ensure_ascii=False)
