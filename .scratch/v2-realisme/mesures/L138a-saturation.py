r"""Mesure du ticket v2-realisme/L138a (mesure seule) : couples (paire d'attributs, grandeur) que trouve le test
« attribut 99 contre 11 » (`tests/test_attribut_99_contre_11.py`, ticket L138) selon la graine de la scène, et
saturation de l'échantillon (règle déclarée dans le ticket avant la lecture : graines 0 à K - 1, K = 1, 2, 4, 8, 16 ;
K saturé quand l'ensemble des couples trouvé avec K graines est identique à celui trouvé avec 2K).

Les fonctions du test sont appelées telles quelles, sur l'échantillon d'une seule graine de scène (`seeds=(graine,)`).
Lancé à la racine du dossier dont on lit le moteur (dépôt, ou copie « main + L134 »).

  relevé  : <dossier>\.venv\Scripts\python.exe C:\simulafoot\.scratch\v2-realisme\mesures\L138a-saturation.py 32 --processus 16 --json f.json
  lecture : ... L138a-saturation.py --analyse f.json [--autre g.json]
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.getcwd())
os.environ.setdefault("PYTHONHASHSEED", "0")

KS = (1, 2, 4, 8, 16)


def one(seed: int) -> dict:
    import tests.test_attribut_99_contre_11 as t
    seeds = (seed,)  # échantillon d'une graine (API du test depuis le L138a : `seeds`)
    started = time.perf_counter()
    kept, conditional = t.engine_pairs(seeds)
    calm, faults = t.engine_r3(seeds)
    resolution = t.resolution_double_counts(t.engine_resolution_effects(seeds), calm)
    declared = t._declared()
    accepted = set(t.ACCEPTED_PAIRS)

    def couples(pairs, quantity):
        out = {}
        for key, cases in pairs.items():
            for case in cases:
                q = quantity(case)
                k = " + ".join(sorted(key)) + " | " + q
                entry = out.setdefault(k, {"cas": 0, "exemple": list(case), "déclarée": (key, q) in declared,
                                           "acceptée": (key, q) in accepted})
                entry["cas"] += 1
        return out
    return {"graine": seed, "durée (s)": round(time.perf_counter() - started, 1),
            "décision": couples(kept, t.think_quantity), "conditionnelles": couples(conditional, t.think_quantity),
            "résolution": couples(resolution, t.resolution_quantity), "R3 en défaut": sorted(faults)}


def analyse(path: str, other: str | None) -> None:
    runs = {r["graine"]: r for r in json.load(open(path, encoding="utf-8"))["graines"]}
    seeds = sorted(runs)
    print(f"{len(seeds)} graines ({seeds[0]} à {seeds[-1]}) ; durée par graine : "
          f"{min(r['durée (s)'] for r in runs.values()):.0f} à {max(r['durée (s)'] for r in runs.values()):.0f} s")

    def union(k: int, part: str) -> set[str]:
        return {c for s in seeds[:k] for c in runs[s][part]}  # les k premières graines du relevé
    for part in ("décision", "résolution"):
        print(f"\n-- {part} : couples (paire | grandeur) trouvés avec les K premières graines du relevé")
        saturated = None
        for k in KS:
            if 2 * k > len(seeds):
                break
            a, b = union(k, part), union(2 * k, part)
            same = a == b
            print(f"   K = {k:2d} : {len(a)} couples ; 2K = {2 * k} : {len(b)} couples ; {'identiques' if same else 'différents'}")
            if same and saturated is None:
                saturated = k
        print(f"   K saturé : {saturated if saturated is not None else 'aucun (critère d arrêt 1)'}")
    allk = max(k for k in KS if k <= len(seeds))
    for part in ("décision", "résolution", "conditionnelles"):
        found = {}
        for s in seeds:
            for c, e in runs[s][part].items():
                f = found.setdefault(c, {"graines": 0, "cas": 0, "déclarée": e["déclarée"], "acceptée": e["acceptée"],
                                         "exemple": [s] + e["exemple"]})
                f["graines"] += 1
                f["cas"] += e["cas"]
        print(f"\n-- {part}, toutes les graines ({len(seeds)}) : {len(found)} couples")
        for c, f in sorted(found.items()):
            tag = "déclarée" if f["déclarée"] else "acceptée" if f["acceptée"] else "NON DÉCLARÉE"
            print(f"   {c} : {f['graines']} graines, {f['cas']} cas ; {tag} ; ex. {f['exemple']}")
    faults = sorted({x for r in runs.values() for x in r["R3 en défaut"]})
    print(f"\nR3 en défaut (toutes graines) : {faults or 'aucune'}")
    if other:
        o = {r["graine"]: r for r in json.load(open(other, encoding="utf-8"))["graines"]}
        for part in ("décision", "résolution"):
            for k in KS:
                if 2 * k - 1 > min(seeds[-1], max(o)):
                    break
                a = {c for s in range(k) for c in runs[s][part]}
                b = {c for s in range(k) for c in o[s][part]}
                print(f"{part}, K = {k} : {'identiques' if a == b else 'DIFFÉRENTS'} entre les deux relevés"
                      + ("" if a == b else f" ; seulement ici : {sorted(a - b)} ; seulement dans l'autre : {sorted(b - a)}"))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("graines", type=int, nargs="?", default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    parser.add_argument("--autre")
    args = parser.parse_args()
    if args.analyse:
        analyse(args.analyse, args.autre)
        return
    started = time.perf_counter()
    seeds = range(args.debut, args.debut + args.graines)
    if args.processus == 1:
        results = [one(s) for s in seeds]
    else:
        with ProcessPoolExecutor(args.processus) as pool:
            results = list(pool.map(one, seeds))
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump({"graines": results}, f, ensure_ascii=False)
    print(f"{len(results)} graines ; durée {(time.perf_counter() - started) / 60.0:.1f} min")


if __name__ == "__main__":
    main()
