r"""Gain à positions inchangées, par nombre de centraux (ticket v2-realisme/L197, DEC-275 ; la ligne « toutes lignes, 1,5 m, 25-40 m » décide).
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L197-confirmation.py serie.json"""
import os
import sys

sys.path.insert(0, os.getcwd())
from scripts import rapport_defensif as rd  # noqa: E402
from scripts import sonde_derniere_ligne as dl  # noqa: E402
from scripts import sonde_largeur as sl  # noqa: E402

rows = rd._load(sys.argv[1])["matchs"]
w = dl.weights_of(len(rows), 1)
print(f"{len(rows)} matchs, graines {rows[0]['match']} à {rows[-1]['match']}")
for zone in dl.ZONES:
    for places in (("axe", "hors de l'axe"), ("axe",), ("hors de l'axe",)):
        for label, kinds in (("toutes lignes", range(4)), ("deux centraux", (2,)), ("trois centraux", (3,))):
            cell = lambda r, f: sum(r["partage"].get(f"écart|{zone}|{p}|{k} centraux|{f}", 0.0) for p in places for k in kinds)  # noqa: E731
            gains = [sl.ratio(rows, lambda r: cell(r, "m") - cell(r, f"m, centraux rapprochés de {m:g}"), lambda r: cell(r, "n"), w) for m in sl.CEILINGS_M]
            print(f"  ballon à {zone}, {' et '.join(places)}, {label} ({sum(cell(r, 'n') for r in rows):.0f}) : " + " ; ".join(
                f"{m:g} m {dl._text(sl.interval(g))}" for m, g in zip(sl.CEILINGS_M, gains)))
