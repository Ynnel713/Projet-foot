r"""D-73 : part des instants marqués où le marqueur est à 5 m ou plus (attaquant à 25 m ou moins), avant et après, graines appariées (DEC-273).
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L54b2b-marqueurs.py L192-moteur-100.json L54b2b-marqueurs-100.json"""
import json
import sys

import numpy as np

sides = []
for path in sys.argv[1:3]:
    with open(f".scratch/v2-realisme/mesures/{path}", encoding="utf-8") as f:
        rows = json.load(f)["matchs"]
    sides.append({m["match"]: (len(m["retards"]), m["marques"]) for m in rows})
before, after = sides
assert before.keys() == after.keys(), "séries non appariées"
keys = sorted(before)
a, b = (np.array([side[k] for k in keys], dtype=float) for side in sides)
w = np.vstack([np.ones(len(keys)), np.random.default_rng(3).multinomial(len(keys), [1.0 / len(keys)] * len(keys), size=2000)])
share = [(w @ x)[:, 0] / (w @ x)[:, 1] for x in (a, b)]
gap = share[1] - share[0]
se = gap[1:].std()
band = max(0.05 * share[0][0], 1.96 * se)
show = lambda v, f=".2%": f"{v[0]:{f}} [{np.quantile(v[1:], 0.025):{f}} ; {np.quantile(v[1:], 0.975):{f}}]"  # noqa: E731
print(f"{len(keys)} matchs ; avant {show(share[0])}, après {show(share[1])} ; écart apparié {show(gap)}, SE {se:.2%}, bande {band:.2%}")
print("issue :", "hausse hors bande : rejeu sur 100 à 199" if gap[0] > band else "baisse hors bande : base actualisée" if gap[0] < -band else "dans la bande : base actualisée")
