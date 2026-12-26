"""Contrôle complet « attribut 99 contre 11 » (32 graines, DEC-034), réparti par graine (v2-realisme/L101).

Chaque processus calcule `engine_pairs` d'une seule graine (les instants sont figés et rejoués chacun pour soi) ; les rangs
d'instant sont décalés puis réunis, et les DEUX vrais tests d'intégration sont exécutés sur le résultat réuni. Contrôle :
sur les graines 0 et 1, le calcul d'origine en un seul bloc rend exactement la même chose que la réunion.

  .venv/Scripts/python.exe .scratch/v2-realisme/mesures/l101_controle_complet.py
"""
import os
import sys
import time

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
import scripts.processus  # noqa: E402,F401  un seul fil de calcul par processus
from concurrent.futures import ProcessPoolExecutor  # noqa: E402


def part(seeds):
    from tests import test_attribut_99_contre_11 as t
    from v2engine.flux import seed_streams
    seed_streams(0)
    return seeds, t.engine_pairs(seeds), len(t.instants(seeds))


def merge(parts, t):
    kept, conditional, offset = {}, {}, 0
    for _, pairs, count in parts:
        for target, source in zip((kept, conditional), pairs):
            for key, cases in source.items():
                target.setdefault(key, []).extend((c[0] + offset, *c[1:]) for c in cases)
        offset += count
    return kept, conditional


def as_sets(pairs):
    return [{k: sorted(v) for k, v in p.items()} for p in pairs]


if __name__ == "__main__":
    from tests import test_attribut_99_contre_11 as t
    from v2engine.flux import seed_streams
    begin = time.time()
    with ProcessPoolExecutor(17) as pool:
        whole = pool.submit(part, (0, 1))
        parts = list(pool.map(part, [(s,) for s in t.INTEGRATION_SEEDS]))
        reference = whole.result()[1]
    same = as_sets(reference) == as_sets(merge(parts[:2], t))
    print("graines 0 et 1, d'un bloc et réparties, identiques :", same, flush=True)
    merged = merge(parts, t)
    print("graines", len(parts), "; paires confirmées", len(merged[0]), "; cas", sum(map(len, merged[0].values())), flush=True)
    original = t.engine_pairs
    t.engine_pairs = lambda seeds=t.SCENE_SEEDS: merged if seeds == t.INTEGRATION_SEEDS else original(seeds)
    failed = not same
    for test in (t.test_integration_aucun_double_comptage_sur_32_graines, t.test_integration_paires_et_acceptations_servent_encore):
        seed_streams(0)
        try:
            test()
            print("PASSÉ", test.__name__, flush=True)
        except AssertionError as error:
            failed = True
            print("ÉCHEC", test.__name__, "\n", str(error)[:4000], flush=True)
    print(f"durée {time.time() - begin:.0f} s")
    sys.exit(failed)
