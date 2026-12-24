"""L194, lecture APRÈS COUP (sans valeur de verdict) : qui bouge pendant la garde, et relecture à la main.

Passes au sol après un contrôle, adversaire le plus proche à la passe suivi depuis la réception."""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
import l194_analyse as A  # noqa: E402
import l194_partage as P  # noqa: E402


def vues(x, cote):
    """(porteur début, adversaire début, porteur fin, adversaire fin) ou None."""
    e = x[6]
    if cote == "moteur":
        if len(e["o0"]) != len(e["o1"]):
            return None
        k = min(range(len(e["o1"])), key=lambda i: math.dist(e["h1"], e["o1"][i]))
        return e["h0"], e["o0"][k], e["h1"], e["o1"][k]
    a, b = e["début"]["0"], e["fin_"]["0"]
    k = min(b[1], key=lambda i: math.dist(b[0], b[1][i][:2]))
    return None if k not in a[1] else (a[0], a[1][k][:2], b[0], b[1][k][:2])


def main(path):
    e = A.moteur(A.charge(path))
    r = A.reel(A.charge(os.path.join(HERE, "L194-reel.json")))
    print("Lecture après coup, sans valeur de verdict. Moyennes par classe de D0 : n ; T (s) ; déplacement du porteur, du "
          "défenseur (m) ; rapprochement dû au défenseur, au porteur (m) ; part des porteurs qui s'éloignent (< - 0,25 m), "
          "se rapprochent (> + 0,25 m)")
    noms = ("0-2", "2-3", "3-4", "4-6", "6-9", "9+")
    for cote, s in (("moteur", e), ("réel", r)):
        lignes = [[] for _ in noms]
        for m in s:
            for x in m:
                v = vues(x, cote) if A.CTRL(x) else None
                if v:
                    d, p = P.deplacements(*v)
                    lignes[P.classe_d(x[0])].append((x[1], math.dist(v[0], v[2]), math.dist(v[1], v[3]), d, p, p < -.25, p > .25))
        for nom, q in zip(noms, lignes):
            print(f"  {cote:6} {nom:4} {len(q):6} ; " + " ; ".join(f"{z:.2f}" for z in np.mean(q, axis=0)))
        for lo, hi in ((0.5, 1.0), (1.0, 1.5), (1.5, 2.5), (2.5, 4.0)):
            q = [z for l in lignes[3:] for z in l if lo <= z[0] < hi]
            if not q:
                print(f"  {cote:6} D0 4 m et plus, T {lo}-{hi} s : aucune")
                continue
            print(f"  {cote:6} D0 4 m et plus, T {lo}-{hi} s : {len(q):6} ; " + " ; ".join(f"{z:.2f}" for z in np.mean(q, axis=0)))
    print("\nRelecture à la main : 5 possessions de chaque côté (graine fixe)")
    rng = random.Random(194)
    for cote, s in (("moteur", e), ("réel", r)):
        xs = [x for m in s for x in m if A.CTRL(x)]
        for x in rng.sample(xs, 5):
            v = vues(x, cote)
            d, p = P.deplacements(*v)
            tr = x[3][::5]
            print(f"  {cote} D0 {x[0]:.2f} T {x[1]:.1f} D1 {x[2]:.2f} ; porteur {v[0]} -> {v[2]} ; adversaire {v[1]} -> {v[3]} ; "
                  f"défenseur {d:+.2f}, porteur {p:+.2f} ; relevés toutes les 0,5 s {tr}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1])
