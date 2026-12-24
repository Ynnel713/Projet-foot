"""L193 : lectures APRÈS COUP (sans valeur de verdict) et passes à vérifier à la main (`--main`)."""
import json
import math
import os
import random
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import l193_analyse as A  # noqa: E402


def vers(co, opp):
    """Adversaires dans le repère de la ligne passeur -> coéquipier `co` (rotation du repère de la passe)."""
    d = math.hypot(*co) or 1e-9
    ux, uy = co[0] / d, co[1] / d
    return d, [(a * ux + g * uy, g * ux - a * uy) for a, g in opp]


def lire(nom, matches, dmax=40.0):
    """Offre : part de lignes de classe (a) parmi les coéquipiers à `dmax` au plus ; choix : ligne jouée."""
    n = joue = offre = 0
    proches, plus_proche, gene = Counter(), [], [0, 0, 0]
    for m in matches:
        for p in m:
            lignes = [A.classe(*vers(c, p["opp"])) for c in p["co"] if 2.0 < math.hypot(*c) <= dmax]
            if not lignes:
                continue
            n += 1
            joue += A.classe(p["d"], p["opp"]) == 0
            offre += sum(k == 0 for k in lignes) / len(lignes)
            r = min(math.hypot(*o) for o in p["opp"])
            plus_proche.append(r)
            for s in (1.0, 1.5, 2.0, 3.0, 5.0):
                proches[s] += r <= s
            if r <= 3.0:
                gene[0] += 1
                gene[1] += A.classe(p["d"], p["opp"]) == 0
                gene[2] += sum(k == 0 for k in lignes) / len(lignes)
    plus_proche.sort()
    print(f"{nom} : {n} passes ; ligne (a) jouée {joue / n:.3f}, offerte {offre / n:.3f}, rapport {joue / offre:.2f} ; "
          f"adversaire le plus proche médiane {plus_proche[n // 2]:.2f} m ; à moins de "
          + ", ".join(f"{s:g} m {proches[s] / n:.3f}" for s in (1.0, 1.5, 2.0, 3.0, 5.0))
          + f" ; adversaire à 3 m ou moins : jouée {gene[1] / gene[0]:.3f}, offerte {gene[2] / gene[0]:.3f}")


def main():
    with open(os.path.join(HERE, "L193-base-100.json"), encoding="utf-8") as f:
        eng = [[p for p in r["passes"] if not p["mains"]] for r in json.load(f)]
    with open(os.path.join(HERE, "L193-reel.json"), encoding="utf-8") as f:
        real = [[p for p in r["passes"] if not p["tête"] and not p["mains"] and A.touche_reelle(p, 1.0)[0]]
                for r in json.load(f)]
    if "--main" in sys.argv:
        rng = random.Random(193)
        for nom, src, hit in (("moteur", eng, lambda p: p["issue"] == "adversaire"),
                              ("réel", real, lambda p: A.touche_reelle(p, 1.0)[1])):
            pool = [(i, p) for i, m in enumerate(src) for p in m]
            for t in (True, False):
                for i, p in rng.sample([x for x in pool if hit(x[1]) == t], 5):
                    pr = sorted([round(a, 1), round(g, 1)] for a, g in p["opp"] if -1 < a < p["d"] + 2 and abs(g) < 8)
                    print(nom, "touchée" if t else "non touchée", "match", i, "d", p["d"], "classe",
                          A.CLASSES[A.classe(p["d"], p["opp"])], "| adversaires", pr, "|",
                          {k: p.get(k) for k in (("issue", "t", "contact_m", "portée", "écart", "v0", "dév") if nom == "moteur"
                                                 else ("résultat", "suite", "zmax", "image"))})
        return
    print("Lectures après coup, sans valeur de verdict")
    lire("moteur", eng)
    lire("réel  ", real)
    for bande in ((0, 10), (10, 25), (25, 99)):
        for nom, src in (("moteur", eng), ("réel  ", real)):
            s = [p for m in src for p in m if bande[0] <= p["d"] < bande[1]]
            print(f"  {bande} {nom} part (a) {sum(A.classe(p['d'], p['opp']) == 0 for p in s) / len(s):.3f}")
    n = sum(map(len, eng))
    c = [p for m in eng for p in m if p["issue"] == "adversaire"]
    pr = [p for p in c if p["contact_m"] < 3.0]
    print(f"moteur, {len(c)} touchées : lecteur {sum(p['lecteur'] for p in c) / len(c):.3f} ; permises par la seule portée de "
          f"1,0 m {sum(p['écart'] > 0.41 for p in c) / len(c):.3f} ; à moins de 3 m du passeur {len(pr) / len(c):.3f} "
          f"({len(pr) / n:.4f} des passes) ; de celles-ci : lecteur {sum(p['lecteur'] for p in pr) / len(pr):.3f}, instant "
          f"médian {sorted(p['t'] for p in pr)[len(pr) // 2]:.2f} s, adversaire à 3 m ou moins du passeur au départ "
          f"{sum(math.hypot(*p['opp'][p['qui']]) <= 3 for p in pr) / len(pr):.3f}")
    ch = sorted(p["chance"] for p in pr)
    print(f"  chance vraie de réussite au départ de ces passes : quartiles {ch[len(ch) // 4]:.2f} ; {ch[len(ch) // 2]:.2f} ; "
          f"{ch[3 * len(ch) // 4]:.2f} ; sous 0,5 {sum(x < 0.5 for x in ch) / len(ch):.3f}")
    for a, b in ((0, .4), (.4, .6), (.6, .8), (.8, 1.01)):
        s = [p for m in eng for p in m if a <= p["chance"] < b]
        print(f"  passes jouées avec chance {a}-{b} : {len(s) / n:.3f}, touchées {sum(p['issue'] == 'adversaire' for p in s) / len(s):.3f}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
