r"""`L164c1`, série de reprise : vérifie qu'elle est identique à la première, puis lit la seule base écran.

  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l164c1_base_ecran.py PREMIERE.pkl.gz REPRISE.pkl.gz"""

import gzip
import os
import pickle
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import l164c1_sonde  # noqa: E402,F401  (chemins du dépôt, pour relire les joueurs)

SAME = ("match", "empreinte", "appels", "décisions", "pressings", "titulaires")  # tout, sauf les tours et la durée


def content(result: dict) -> dict:
    kept = {key: result[key] for key in SAME}
    # `rôles` est une adresse mémoire, différente à chaque exécution
    kept["pressings"] = [{k: v for k, v in p.items() if k != "rôles"} for p in kept["pressings"]]
    return kept


def main() -> int:
    series = []
    for path in sys.argv[1:3]:
        with gzip.open(path, "rb") as f:
            series.append(pickle.load(f))
    first, again = series
    same = sum(content(a) == content(b) for a, b in zip(first, again))
    print(f"matchs identiques à la première série (hors demi-tours) : {same} sur {len(first)} et {len(again)}")
    if not same == len(first) == len(again):
        print("DIFFÉRENCE : rien n'est lu")
        return 1
    old, new = Counter(), Counter()
    for a, b in zip(first, again):
        old.update(a["tours"])
        new.update(b["tours"])
    for role in sorted({r for r, _ in new}):
        taken = new[(role, "prises")]
        print(f"  {role:14s} {taken / len(again):6.0f} prises par match, demi-tour dans la seconde "
              f"{100 * new[(role, 'demi-tour')] / taken:.1f} % (ancienne règle {100 * old[(role, 'demi-tour')] / old[(role, 'prises')]:.1f} %), "
              f"vitesse nulle à la fin de la seconde {100 * new[(role, 'arrêt')] / taken:.1f} %")
    return 0


if __name__ == "__main__":
    sys.exit(main())
