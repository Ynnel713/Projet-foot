"""Lot v2-attributs-contextes/L15 (copie du script du L14) : banc de profils d'un attribut (99 contre 11, affiche jouée deux fois, rôles inversés)
réparti sur plusieurs processus, écart haut - bas apparié des indicateurs cibles (`measure_v2.profile_tally`).
Usage : python <ce fichier> <attribut> <matchs pairs> <processus> <sortie.json>"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, ".")


def one(args):
    attribute, i = args
    from scripts.measure_v2 import run
    c = run(1, attribute, start=i)
    return c.profile_tallies


if __name__ == "__main__":
    attribute, n, nproc, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    from scripts.measure_v2 import profile_gaps
    with ProcessPoolExecutor(nproc) as ex:
        tallies = [t for chunk in ex.map(one, [(attribute, i) for i in range(n)]) for t in chunk]
    gaps = profile_gaps(tallies)
    json.dump({"attribut": attribute, "matchs": n, "relevés": tallies, "écarts": gaps}, open(out, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    for key, g in gaps.items():
        print(f"{key:40s} {g}")
