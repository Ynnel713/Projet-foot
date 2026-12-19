r"""Ticket v2-realisme/L53b2 (critère 2) : emploi de chaque ligne de la table « Paires déclarées » sur l'échantillon
d'intégration (graines de scène 0 à 31) : cas « confirmé » et « conditionnel » de la décision, cas de la résolution ;
paires non déclarées restantes ; durée. Lancé avant et après la correction de méthode, même moteur, même machine.
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L53b2-table.py"""
import os
import sys
import time

sys.path.insert(0, os.getcwd())
from tests import test_attribut_99_contre_11 as T  # noqa: E402

start = time.time()
seeds = T.INTEGRATION_SEEDS
kept, conditional = T.engine_pairs(seeds)
resolution = T.resolution_double_counts(T.engine_resolution_effects(seeds), T.engine_r3(seeds)[0])
declared = T._declared()


def count(pairs, quantity):
    found = {}
    for key, cases in pairs.items():
        for case in cases:
            found[(key, quantity(case))] = found.get((key, quantity(case)), 0) + 1
    return found


c_kept, c_cond, c_res = count(kept, T.think_quantity), count(conditional, T.think_quantity), count(resolution, T.resolution_quantity)
print("ligne déclarée | confirmé | conditionnel | résolution")
for key, quantity in sorted(declared, key=lambda kq: (sorted(kq[0]), kq[1])):
    k = (key, quantity)
    print(f"{' + '.join(sorted(key))} | {quantity} | {c_kept.get(k, 0)} | {c_cond.get(k, 0)} | {c_res.get(k, 0)}")
print("paires non déclarées (décision, confirmées) :")
for key, cases in sorted(T.undeclared_pairs(kept, T.think_quantity, declared).items(), key=lambda kv: sorted(kv[0])):
    print(f"  {' + '.join(sorted(key))} : {len(cases)} cas, {cases[:3]}")
print("paires non déclarées (résolution) :", {' + '.join(sorted(k)): len(v) for k, v in
                                               T.undeclared_pairs(resolution, T.resolution_quantity, declared).items()})
print("conditionnelles non déclarées :", {' + '.join(sorted(k)): len(v) for k, v in
                                          T.undeclared_pairs(conditional, T.think_quantity, declared).items()})
probe = getattr(T, "PROBE_STATS", None)
if probe is not None:
    print("sondes :", dict(probe))
print(f"durée : {time.time() - start:.0f} s")
