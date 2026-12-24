"""L193 : trois passes réelles ratées classées « en l'air » puis prises en moins de 1 s, à relire à la main."""
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from l99_reel_passes_bloc import DATA, load_tracking  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
with open(os.path.join(HERE, "L193-reel.json"), encoding="utf-8") as f:
    pool = [(r["match"], p) for r in json.load(f) for p in r["passes"]
            if p["résultat"] == "unsuccessful" and not p["tête"] and not p["mains"] and p["zmax"] >= 1.0
            and p["suite"] and p["suite"][0] == "adverse" and p["suite"][3] < 1.0]
print(len(pool), "cas")
for mid, p in random.Random(193).sample(pool, 3):
    end = p["image"]
    fr = load_tracking(os.path.join(DATA, mid), mid, set(range(end, end + 11)))
    print("match", mid, "image", end, "longueur", p["d"], "suite", p["suite"], "| hauteur du ballon par 0,1 s :",
          [None if fr[k][1] is None else round(fr[k][1], 2) for k in sorted(fr)])
