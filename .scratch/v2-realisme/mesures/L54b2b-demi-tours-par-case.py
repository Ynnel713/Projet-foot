r"""D-84 (b), lecture faite APRÈS la série (Fred, 24/12/2026) : demi-tours en plus de la cadence sans l'événement, par camp et par
distance au ballon, l'autre événement tenu égal, positions lissées. Même formule que `beyond_chance`, sans la pondération du réel.
Ne décide rien : la règle de DEC-273 porte sur le total. Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L54b2b-demi-tours-par-case.py"""
import json
import sys

import numpy as np

sys.path.insert(0, ".")
from scripts import sonde_coulissement as sc  # noqa: E402
from scripts import sonde_derniere_ligne as dl  # noqa: E402
from scripts import suivi_lateral as sl  # noqa: E402

M = ".scratch/v2-realisme/mesures/"
engine = json.load(open(M + "L54b2b-moteur-100.json", encoding="utf-8"))["matchs"]
real = json.load(open(M + "L54b2b-reel.json", encoding="utf-8"))["skillcorner"]
T, C = sc.TIME, sc.TURNS
total = np.tensordot(dl.weights_of(len(engine), 1), sc.turn_table(engine, sl.SMOOTH), axes=1)
seen = np.tensordot(dl.weights_of(len(real), 2), sc.turn_table(real, sl.SMOOTH), axes=1).sum(axis=(2, 3))
show = lambda v: f"{v[0]:.0f} [{np.quantile(v[1:], 0.025):.0f} ; {np.quantile(v[1:], 0.975):.0f}]"  # noqa: E731
share = seen[0, :, T] / seen[0, :, T].sum()
mean = {name: 0.0 for name in sc.EVENTS}
print(f"{len(engine)} matchs, {len(real)} SkillCorner ; demi-tours par joueur et par 90 min de ballon en jeu")
for k, (camp, label) in enumerate(sc.CLASSES):
    seconds = total[:, k, :, :, T].sum(axis=(1, 2))
    excess = total[:, k, :, :, C].sum(axis=(1, 2)) / seconds * 5400.0 - seen[:, k, C] / seen[:, k, T] * 5400.0
    out = {}
    for name, axis in sc.EVENTS.items():
        cells = np.moveaxis(total[:, k], axis - 1, 1)
        extra = cells[:, 1, :, C] - cells[:, 0, :, C] / cells[:, 0, :, T] * cells[:, 1, :, T]
        out[name] = np.nansum(extra, axis=1) / seconds * 5400.0
        mean[name] += share[k] * out[name][0]
    a, b = out.values()
    print(f"{camp}, {label} : excès au réel {show(excess)} ; " + " ; ".join(f"{n} {show(v)}, {v[0] / excess[0]:.0%} de l'excès" for n, v in out.items())
          + f" ; rôle moins place {show(a - b)}")
print("contrôle, moyenne au temps du réel :", {n: round(float(v), 2) for n, v in mean.items()}, "(à comparer à L54b2b-lecture.log)")
