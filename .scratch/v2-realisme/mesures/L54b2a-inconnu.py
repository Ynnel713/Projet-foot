r"""Part du mouvement « inconnu » dans l'écart à la place, ballon à 25-40 m, rôles qui rejoignent leur place (moyenne par défenseur).
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L54b2a-inconnu.py L54b2a-moteur-100b.json"""
import json
import os
import sys

sys.path.insert(0, os.getcwd())
from scripts import sonde_derniere_ligne as s  # noqa: E402
from scripts.sonde_ligne_reelle import interval  # noqa: E402

with open(f".scratch/v2-realisme/mesures/{sys.argv[1]}", encoding="utf-8") as f:
    rows = json.load(f)["matchs"]
keys, table = s.place_table(rows, s.MAIN, "écart")
part = table[:, [i for i, (role, move) in enumerate(keys) if move == "inconnu" and role in s.RUNNING]].sum(axis=1)
counts = {m: sum(v for r in rows for k, v in r["partage"].items() if k.startswith(f"place|{s.MAIN}|") and k.endswith(f"|{m}|n")) for m in s.MOVES}
print("inconnu, rejoint sa place : %.4f m [%.4f ; %.4f]" % interval(part))
print(" ; ".join(f"{m} {n / sum(counts.values()):.1%}" for m, n in counts.items()))
