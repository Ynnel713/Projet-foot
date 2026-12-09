"""L94 : pertes des centraux (conduite ou geste) suivies d'un but dans les 15 s, par tiers et contexte."""
import json, sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from scripts.diagnostic_prudence_defenseurs import play
from v2engine.geometry import PITCH_LENGTH_M

def one(i):
    r = play(i)
    out = []
    for d in r["décisions"]:
        if d["famille"] == "DC" and d["type"] in ("dribble", "take_on", "hook") and d.get("perdue"):
            x = d["départ"][0] if d["équipe"] == "home" else PITCH_LENGTH_M - d["départ"][0]
            out.append({"x": round(x, 1), "type": d["type"], "adv": d["adversaire le plus proche"],
                        "but": d["but encaissé 15 s"], "match": i})
    return out

if __name__ == "__main__":
    with ProcessPoolExecutor(19) as pool:
        rows = [x for part in pool.map(one, range(100)) for x in part]
    third = lambda x: "tiers déf" if x < 35 else ("milieu" if x < 70 else "tiers off")
    c = Counter((third(r["x"]), r["type"]) for r in rows)
    g = Counter((third(r["x"]), r["type"]) for r in rows if r["but"])
    for k in sorted(c): print(k, c[k], "buts", g[k])
    print("buts:", [r for r in rows if r["but"]])
    json.dump(rows, open(sys.argv[1], "w"))
