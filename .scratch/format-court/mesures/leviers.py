"""Essais de l'étape 2 (buts et rythme) : un levier par processus, match court complet, lecture de la trace seule. Jamais une règle proposée telle quelle.
  python leviers.py jouer LEVIER[+LEVIER] DEBUT N DOSSIER        python leviers.py lire DOSSIER"""
import glob, json, math, os, random, statistics as st, sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
import scripts.processus  # noqa: E402,F401
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from v2engine import attaque_surface, decision, match  # noqa: E402

def envie(gain, perte): decision._TRANSITION_WEIGHTS[None] = (gain, perte)
def conserve(gain, perte): decision._TRANSITION_WEIGHTS[decision.CONSERVATION] = (gain, perte)
def surface(n): attaque_surface.BASE_COUNT = n
def centre(m): decision.CROSS_ZONE_DEPTH_M = m
def poser(module, **valeurs):
    for nom, v in valeurs.items():
        assert hasattr(module, nom), nom
        setattr(module, nom, v)
LEVIERS = {"profond": lambda: poser(decision, THROUGH_SPACE_M=5.0, THROUGH_RACE_MARGIN_S=0.1), "centre65": lambda: poser(decision, LONG_BALL_WON=0.65),
           "coureurs3": lambda: poser(decision, CROSS_RUNNER_HORIZON_S=3.0), "contre4": lambda: poser(decision, COUNTER_MAX_EXCESS=4), "espace80": lambda: poser(decision, SPACE_SHARE=0.8),
           "temoin": lambda: None, "envie15": lambda: envie(1.15, 0.87), "envie30": lambda: envie(1.3, 0.77), "conserve0": lambda: conserve(1.0, 1.0),
           "surface3": lambda: surface(3), "centre45": lambda: centre(45.0)}

def un(args):
    nom, k = args
    for n in nom.split("+"): LEVIERS[n]()
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(20260923 + k)
    t = match.simulate_match(clubs[(2 * k) % len(clubs)], clubs[(2 * k + 1) % len(clubs)], record_every=50)
    but = {"home": (105.0, 34.0), "away": (0.0, 34.0)}
    d = [math.hypot(s.x - but[s.team][0], s.y - but[s.team][1]) for s in t.shots]
    return {"k": k, "levier": nom, "buts": t.home_goals + t.away_goals, "score": [t.home_goals, t.away_goals], "tirs": len(t.shots), "issues": dict(Counter(s.outcome for s in t.shots)),
            "origines": dict(Counter(str(getattr(s, "origin", "")) for s in t.shots)), "tirs 0-11": sum(x < 11 for x in d), "tirs 11-18": sum(11 <= x < 18 for x in d), "tirs 18+": sum(x >= 18 for x in d),
            "xG": sum(getattr(s, "xg", 0) or 0 for s in t.shots), "têtes": sum(bool(getattr(s, "header", False)) for s in t.shots),
            "remises": dict(Counter(r.kind for r in t.restarts)), "événements": dict(Counter(e.kind for e in t.events)), "passes en l'air": sum(x.lofted for x in t.decisions), "actions": dict(Counter(x.action for x in t.decisions)),
            "minutes": t.ticks[-1].minute}

def lire(dossier, base="temoin"):
    R = defaultdict(dict)
    for f in glob.glob(os.path.join(dossier, "**", "leviers-*.json"), recursive=True):
        for r in json.load(open(f, encoding="utf-8")): R[r["levier"]][r["k"]] = r
    def v(r, c):
        for p in c.split("/"): r = r.get(p, 0) if isinstance(r, dict) else r
        return float(r or 0)
    cles = ["buts", "tirs", "xG", "tirs 0-11", "tirs 11-18", "tirs 18+", "remises/corner", "remises/touche", "événements/passe", "événements/perte", "passes en l'air", "origines/centre", "origines/dribble", "événements/hors-jeu", "événements/faute", "minutes"]
    noms = sorted(R, key=lambda n: (n != base, n))
    print("n", {n: len(R[n]) for n in noms})
    for c in cles:
        ligne = f"{c:22}"
        for n in noms:
            ks = sorted(set(R[n]) & set(R[base])); d = [v(R[n][k], c) - v(R[base][k], c) for k in ks]; m = st.fmean(v(R[n][k], c) for k in ks)
            ligne += f" {m:8.2f}" + (f" ({st.fmean(d):+.2f}±{1.96 * st.stdev(d) / len(d) ** .5:.2f})" if n != base else "")
        print(ligne)
    for n in noms: print(n, "conversion %.3f" % (sum(r["buts"] for r in R[n].values()) / sum(r["tirs"] for r in R[n].values())), dict(sum((Counter(r["origines"]) for r in R[n].values()), Counter())))

if __name__ == "__main__":
    if sys.argv[1] == "lire": lire(*sys.argv[2:4])
    else:
        nom, debut, n, dossier = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
        with ProcessPoolExecutor(4) as ex: rs = list(ex.map(un, [(nom, k) for k in range(debut, debut + n)]))
        json.dump(rs, open(os.path.join(dossier, f"leviers-{nom}-{debut}.json"), "w", encoding="utf-8"), ensure_ascii=False)
