r"""`L164c2`, critère C1 : part des vrais choix du moteur en désaccord avec l'instrument, huit familles ensemble, avec
l'intervalle à 95 % par rééchantillonnage des matchs. Lit les sorties `--json` de `l164c1_analyse.py`, qui rejuge chaque
choix avec la loi du moteur du dépôt : la série « après » se rejuge avec le nouveau moteur.

  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l164c2_c1.py AVANT.json APRES.json"""

import json
import os
import random
import statistics
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from l164c1_analyse import interval, pct  # noqa: E402

LIMIT = 0.0118  # contrat : la moitié de la base (2,35 %)


def main() -> None:
    series = []
    for path in sys.argv[1:]:
        with open(path, encoding="utf-8") as f:
            rows = json.load(f)
        lost = sum("non résolu" in r for r in rows)
        series.append([r for r in rows if "non résolu" not in r and r["choix"]])
        print(f"{os.path.basename(path)} : {len({r['match'] for r in rows})} matchs, {len(series[-1])} vrais choix, "
              f"{lost} non résolus, décision du moteur retrouvée {sum(r['moteur'] is True for r in rows)} sur "
              f"{sum(r['moteur'] is not None for r in rows)}")
    rng = random.Random(20260923)
    for family in [*dict.fromkeys(r["famille"] for r in series[0]), None]:
        shares = [interval([r for r in rows if family in (None, r["famille"])], lambda r: r["change"], rng) for rows in series]
        print(f"  {family or 'ENSEMBLE':16s}", "  ->  ".join(pct(s) for s in shares))
    verdict = shares[-1][2]
    for rows in series:  # information : population du chasseur (passes en vol) à part ; mélange des familles figé à la base
        print("  sans le chasseur ", pct(interval([r for r in rows if r["famille"] != "chasseur"], lambda r: r["change"], rng)))
    for rows in series:  # `L164d`, K3 : le presseur (cible en mouvement) sort du verdict, sept familles
        seven = interval([r for r in rows if r["famille"] != "presseur"], lambda r: r["change"], rng)
        print("  sans le presseur ", pct(seven), "K3/C1", "TENU" if seven[2] <= LIMIT else "MANQUÉ")
    if len(series) > 1:
        weights = Counter(r["famille"] for r in series[0])
        fixed = sum(n * statistics.mean(r["change"] for r in series[1] if r["famille"] == f) for f, n in weights.items())
        print(f"  après, familles aux poids de la base : {100 * fixed / len(series[0]):.2f} %")
    print("C1", "TENU" if verdict <= LIMIT else "MANQUÉ", f"(borne haute {100 * verdict:.2f} %, limite {100 * LIMIT:.2f} %)")


if __name__ == "__main__":
    main()
