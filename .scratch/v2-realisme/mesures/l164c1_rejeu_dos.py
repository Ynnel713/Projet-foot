"""D-44, receveur pris dans le dos : rejeu 100 à 199 seul, puis 200 graines (fonctions de l164c1_analyse.py)."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import l164c1_analyse as a
import gzip, pickle, random
from concurrent.futures import ProcessPoolExecutor
if __name__ == "__main__":
    sets = []
    for path in sys.argv[1:]:
        with gzip.open(path, "rb") as f:
            res = pickle.load(f)
        jobs = [d | {"match": m["match"]} for m in res for d in m["décisions"] if d["famille"] == "dans le dos"]
        with ProcessPoolExecutor(18) as pool:
            sets.append(list(pool.map(a.judge, jobs, chunksize=20)))
    for label, rows in (*zip(("graines 0 à 99", "graines 100 à 199"), sets), ("200 graines (information)", sum(sets, []))):
        ok = [r for r in rows if "non résolu" not in r]
        share = a.interval(ok, lambda r: r["délai"], random.Random(20260923))
        print(f"{label:26s} n {len(ok)} sur {len(rows)}, moteur retrouvé {sum(r['moteur'] for r in rows)} ; {a.pct(share)} {a.verdict(share)}")
