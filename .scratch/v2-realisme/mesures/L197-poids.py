r"""Moteur et réel à place égale du ballon (ticket v2-realisme/L197, réserves A1 et A2 de l'expert). Relecture des relevés, sans série.
A1 : écart au réel et variation manquante, chaque pas de 5 m ayant le même poids des deux côtés (poids du réel, puis du moteur).
A2 : gain des centraux si le ballon était dans l'axe aussi souvent qu'au réel. Descriptif : ne change aucun critère.
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L197-poids.py serie.json"""
import os
import sys

import numpy as np

sys.path.insert(0, os.getcwd())
from scripts import rapport_defensif as rd  # noqa: E402
from scripts import sonde_coulissement as sc  # noqa: E402
from scripts import sonde_derniere_ligne as dl  # noqa: E402
from scripts import sonde_largeur as sl  # noqa: E402

engine = rd._load(sys.argv[1])["matchs"]
real = rd._load(".scratch/v2-realisme/mesures/L197-reel.json")["skillcorner"]
text = lambda x: dl._text(sl.interval(x))  # noqa: E731
print(f"{len(engine)} matchs, graines {engine[0]['match']} à {engine[-1]['match']} ; réel : {len(real)} matchs SkillCorner")
first, last = int(sc.LANES[0][0] / sl.STEP_M), int(20.0 / sl.STEP_M)

print("A1. Défense placée : écart au réel en couloir (20 m et plus) et variation manquante (réel moins moteur, de l'axe au couloir)")
for zone in dl.ZONES:
    for side in sl.SIDES:
        f = sl.FIELDS.index(side)
        raw = {name: sl.curve(rows, who, zone, sc.PLACED) for name, rows, who in (("réel", real, sl.MEN), ("joueurs", engine, sl.MEN), ("places", engine, sl.PLACES))}
        drawn = {n: np.tensordot(dl.weights_of(len(c), 2 if n == "réel" else 1), c, axes=1) for n, c in raw.items()}
        count = {n: c.sum(axis=0)[:, 0] for n, c in raw.items()}
        kept = (count["réel"] >= sc.MIN_CELL) & (count["joueurs"] >= sc.MIN_CELL)
        for label, weight in (("chacun le sien", None), ("poids du réel", count["réel"]), ("poids du moteur", count["joueurs"])):
            def mean(name, part):
                steps = [k for k in range(len(kept)) if kept[k] and k in part]
                cells = drawn[name][:, steps]
                if weight is None:
                    return cells[:, :, f].sum(axis=1) / cells[:, :, 0].sum(axis=1)
                return (cells[:, :, f] / cells[:, :, 0]) @ (weight[steps] / weight[steps].sum())
            axis, wide = ({n: mean(n, part) for n in raw} for part in (range(first), range(last, len(kept))))
            print(f"  ballon à {zone}, {side}, {label} : " + " ; ".join(
                f"{who} en couloir {text(wide[who] - wide['réel'])}, manque {text((wide['réel'] - axis['réel']) - (wide[who] - axis[who]))}" for who in ("joueurs", "places")))

print("A2. Gain des centraux, 1,5 m chacun, toutes lignes, ballon dans l'axe aussi souvent qu'au réel")
w, v = dl.weights_of(len(engine), 1), dl.weights_of(len(real), 2)
FIELD = f"m, centraux rapprochés de {sl.CEILINGS_M[0]:g}"
for zone in dl.ZONES:
    n = lambda r, where: sum(r["partage"].get(f"écart|{zone}|{where}|{k} centraux|n", 0.0) for k in range(4))  # noqa: E731
    share = [sl.ratio(rows, lambda r: n(r, "axe"), lambda r: n(r, "axe") + n(r, "hors de l'axe"), k) for rows, k in ((engine, w), (real, v))]
    gain = {p: sl.split_gap(engine, zone, p, w) - sl.split_gap(engine, zone, p, w, FIELD) for p in ("axe", "hors de l'axe")}
    out = [s * gain["axe"] + (1.0 - s) * gain["hors de l'axe"] for s in share]
    print(f"  ballon à {zone} : ballon dans l'axe, moteur {dl._text(sl.interval(100 * share[0]), ' %')}, réel {dl._text(sl.interval(100 * share[1]), ' %')} ; "
          f"gain, moteur {text(out[0])}, à la répartition réelle {text(out[1])}")

print("Resserrement près du but des vrais joueurs (40-70 m moins 25-40 m), par côté, défense placée")
near, far = (sl.curve(real, sl.MEN, zone, sc.PLACED) for zone in dl.ZONES)
near_d, far_d = (np.tensordot(v, c, axes=1) for c in (near, far))
weight = near.sum(axis=0)[:, 0]
steps = [k for k in range(len(weight)) if min(weight[k], far.sum(axis=0)[k, 0]) >= sc.MIN_CELL]
for side in sl.SIDES:
    f = sl.FIELDS.index(side)
    by_step = far_d[:, steps, f] / far_d[:, steps, 0] - near_d[:, steps, f] / near_d[:, steps, 0]
    print(f"  {side} : ballon dans l'axe (10 m ou moins) {text(by_step[:, :first] @ (weight[:first] / weight[:first].sum()))} ; "
          f"toutes places du ballon, à distance égale {text(by_step @ (weight[steps] / weight[steps].sum()))}")
