"""L100e, M1, lecture APRÈS COUP (27/12/2026, une fois R lu) : le compte T rate-t-il des duels rangés ailleurs par StatsBomb ?
Compte large : T, plus toute sortie (« Keeper Sweeper »), tacle, interception, récupération ou ramassage du gardien, ou dribble adverse manqué,
quand un adversaire avait le ballon au pied (« Carry », « Dribble », « Miscontrol », « Dispossessed ») 1,5 s au plus avant, à 3 m au plus
du gardien. Au plus un par possession.
Second compte, encore plus large (après l'essai : dans le moteur, le plongeon suit surtout une réception) : le ballon reçu par l'adversaire
(« Ball Receipt* ») compte aussi, contrôle réussi ou non ; et toute prise de balle du gardien (« Collected », « Punch » exclus : ballons hauts)."""
import json
import math
import os
import random
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from l100e_statsbomb import ROOT, ids  # noqa: E402

FEET = {"Carry", "Dribble", "Miscontrol", "Dispossessed"}
NEAR = FEET | {"Ball Receipt*", "50/50", "Duel", "Shot"}
HANDS = {"Goal Keeper", "Duel", "Interception", "Ball Recovery", "Block", "Clearance", "50/50", "Dribbled Past"}


def clock(e):
    h, m, s = e["timestamp"].split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def one(mid):
    ev = json.loads((ROOT / f"events/{mid}.json").read_text(encoding="utf-8"))
    kinds, strict, wide, wider, where = Counter(), set(), set(), set(), Counter()
    for i, e in enumerate(ev):
        if e.get("position", {}).get("name") != "Goalkeeper" or e["type"]["name"] not in HANDS:
            continue
        kind = e["type"]["name"]
        sort = e["goalkeeper"].get("type", {}).get("name", "?") if kind == "Goal Keeper" else kind
        kinds[sort] += 1
        key = (e["possession"], e["team"]["id"])
        if sort in ("Smother", "Dribbled Past"):
            strict.add(key)
            wide.add(key)
            wider.add(key)
            continue
        if "Saved" in sort or sort in ("Shot Faced", "Goal Conceded", "Punch", "Collected", "Penalty Conceded") or "location" not in e:
            continue
        x, y = 120.0 - e["location"][0], 80.0 - e["location"][1]  # repère de l'adversaire
        for a in reversed(ev[max(0, i - 12):i]):
            if a["period"] != e["period"] or a["team"]["id"] == e["team"]["id"] or a["type"]["name"] not in NEAR:
                continue
            end = a.get("carry", {}).get("end_location", a.get("location"))
            t = clock(a) + (a.get("duration") or 0.0)
            if clock(e) - t <= 1.5 and math.hypot((end[0] - x) * 105 / 120, (end[1] - y) * 68 / 80) <= 3.0:
                wider.add(key)
                if a["type"]["name"] in FEET:
                    wide.add(key)
                    where[sort] += 1
                    break
    return len(strict), len(wide), kinds, where, len(wider), len(wider - wide)


if __name__ == "__main__":
    with ProcessPoolExecutor(int(os.environ.get("L100E_PROCESSUS", "4"))) as pool:
        rows = list(pool.map(one, ids(), chunksize=8))
    n, rng = len(rows), random.Random(1)
    for name, k in (("compte strict (T)", 0), ("compte large", 1), ("avec réceptions", 4), ("réceptions seules", 5)):
        v = [r[k] for r in rows]
        boots = sorted(sum(v[rng.randrange(n)] for _ in range(n)) / n for _ in range(4000))
        print(f"{name:<20}{sum(v) / n:6.3f} par match [{boots[100]:.3f} ; {boots[-101]:.3f}]   ({sum(v)} cas)")
    print("actions de gardien :", dict(sum((r[2] for r in rows), Counter()).most_common()))
    print("ajouts du compte large :", dict(sum((r[3] for r in rows), Counter()).most_common()))
