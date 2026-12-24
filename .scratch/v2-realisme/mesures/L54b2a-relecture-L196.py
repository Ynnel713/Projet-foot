r"""Retard moyen du plus reculé sur la médiane, matchs du `L196` (graines 100 à 135) : moteur tel quel, puis essai à 0,63.
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L54b2a-relecture-L196.py"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.getcwd())
from scripts.sonde_derniere_ligne import weights_of  # noqa: E402
from scripts.sonde_ligne_reelle import interval  # noqa: E402

KEY = "retard sur la médiane (m), ballon à 25-40 m|"


def cells(name):
    with open(f".scratch/v2-realisme/mesures/L196-{name}-36.json", encoding="utf-8") as f:
        rows = json.load(f)
    rows = rows["matchs"] if isinstance(rows, dict) else rows
    kept = [{float(k[len(KEY):]): v for k, v in r["histogrammes"].items() if k.startswith(KEY)} for r in rows]
    return [r["match"] for r in rows], np.array([[sum(h.values()), sum(x * v for x, v in h.items())] for h in kept])


(i, a), (j, b) = cells("base"), cells("essai")
assert i == j
w = weights_of(len(a), 1)
x, y = ((w @ c[:, 1]) / (w @ c[:, 0]) for c in (a, b))
print("retard moyen (m, classes arrondies au demi-mètre) : base %.2f, essai %.2f, baisse %.2f [%.2f ; %.2f] ; ligne 0,71 m plus basse" % (x[0], y[0], *interval(x - y)))
