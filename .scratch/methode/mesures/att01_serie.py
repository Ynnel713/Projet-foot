"""Série du lot methode/ATT-01 (DEC-115) : pour chaque attribut, toute l'équipe à 80 contre toute l'équipe à 20,
indices 602 à 611 (affiches 301 à 305 jouées deux fois, rôles inversés). Un match par tâche, 18 processus au plus ;
chaque résultat est écrit à la suite (une ligne JSON) dès qu'il arrive. Aucun fichier du moteur modifié.

Usage (racine du dépôt) : .venv\\Scripts\\python.exe .scratch/methode/mesures/att01_serie.py SORTIE.jsonl [--processus 18]
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul numérique, L159)

import argparse  # noqa: E402
import json  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402

ATTRIBUTS = ["Passing", "Tackling", "Flair", "First Touch", "Dribbling", "Aggression", "Decisions", "Vision",
             "Anticipation", "Finishing", "Long Shots", "Work Rate", "Off the Ball", "Reflexes", "One on Ones",
             "Handling"]
INDICES = range(602, 612)
NIVEAUX = (80, 20)


def un_match(tache):
    attribut, i = tache
    from scripts.measure_v2 import report, run
    debut = time.perf_counter()
    c = run(1, attribut, start=i, levels=NIVEAUX)
    rapport = report(c)
    profil = {k: v for k, v in rapport.items()
              if isinstance(v, (int, float)) and k.startswith(("profil haut :", "profil bas :"))}
    return {"attribut": attribut, "match": i, "haute": "home" if i % 2 == 0 else "away",
            "tally": c.profile_tallies[0], "profil": profil, "secondes": time.perf_counter() - debut}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("sortie")
    parser.add_argument("--processus", type=int, default=18)
    args = parser.parse_args()
    taches = [(a, i) for a in ATTRIBUTS for i in INDICES]
    print(f"{len(taches)} matchs sur {args.processus} processus", flush=True)
    debut = time.perf_counter()
    with open(args.sortie, "w", encoding="utf-8") as out, ProcessPoolExecutor(args.processus) as pool:
        futurs = [pool.submit(un_match, t) for t in taches]
        for n, f in enumerate(as_completed(futurs), 1):
            r = f.result()
            out.write(json.dumps(r, ensure_ascii=False) + "\n")
            out.flush()
            print(f"{n}/{len(taches)} {r['attribut']} {r['match']} {r['secondes']:.0f} s "
                  f"(écoulé {(time.perf_counter() - debut) / 60:.1f} min)", flush=True)
    print("terminé", flush=True)


if __name__ == "__main__":
    main()
