r"""`L164c1` : désaccords retirés par les lois A et B, par famille, graines 0 à 49 (relevé pour le `L164c2`).

  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l164c1_lois.py .scratch\v2-realisme\mesures\L164c1-analyse-100.json"""

import json
import sys

with open(sys.argv[1], encoding="utf-8") as f:
    rows = [r for r in json.load(f) if "non résolu" not in r]
early = [r for r in rows if r["choix"] and r["match"] < 50]  # contrat : vrais choix, graines 0 à 49
for family in [*dict.fromkeys(r["famille"] for r in early), None]:
    mine = [r for r in early if family in (None, r["famille"])]
    changed, a, b = (sum(r[key] for r in mine) for key in ("change", "A", "B"))
    print(f"{family or 'ensemble':16s} n {len(mine):5d}  changées {changed:3d} ({100 * changed / len(mine):.1f} %)  "
          f"reste A {a:3d} (- {100 * (1 - a / changed):.0f} %)  B {b:3d} (- {100 * (1 - b / changed):.0f} %)")
straight = [r for r in early if "erreur" in r and r["contraire"] == 0 and r["côté"] < 0.05]
print(f"arrêté ou lancé droit : {len(straight)} cas, écart à la loi actuelle au plus "
      f"A {max(abs(r['erreur'] - r['erreur A']) for r in straight):.5f} s, B {max(abs(r['erreur'] - r['erreur B']) for r in straight):.5f} s")
