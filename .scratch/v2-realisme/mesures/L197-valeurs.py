r"""Valeurs des deux essais (ticket v2-realisme/L197), tirées du réel : ajustées sur 10 matchs SkillCorner, vérifiées sur les 10 autres et Metrica.
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L197-valeurs.py"""
import os
import sys

sys.path.insert(0, os.getcwd())
from scripts import rapport_defensif as rd  # noqa: E402
from scripts import sonde_coulissement as sc  # noqa: E402
from scripts import sonde_derniere_ligne as dl  # noqa: E402
from scripts import sonde_largeur as sl  # noqa: E402
from v2engine import bloc as B  # noqa: E402

M = ".scratch/v2-realisme/mesures/"
real, engine = rd._load(M + "L197-reel.json"), rd._load(M + "L197-controle-18.json")["matchs"]
skill = real["skillcorner"]
HALVES = ((sl.FIT, skill[0::2]), (sl.CHECK, skill[1::2]), ("20 matchs", skill))
CELLS = [(z, w) for z in dl.ZONES for w in ("axe", "hors de l'axe")]


def pair(rows, zone, where, field):
    base = f"paire|{zone}|{where}|{sl.CENTRAL}|"
    return sum(r["partage"].get(base + field, 0.0) for r in rows) / sum(r["partage"].get(base + "n", 0.0) for r in rows)


sy = B.SHAPE_WITHOUT_BALL[1] / 40.0
print("Essai 1 : écart entre les places des deux centraux moins écart réel des joueurs (m), une case par zone et place du ballon")
for name, rows in HALVES:
    gaps = [pair(engine, *c, "places") - pair(rows, *c, "m") for c in CELLS]
    print(f"  {name} : " + " ; ".join(f"{z}, {w} {g:.2f}" for (z, w), g in zip(CELLS, gaps)) + f" ; moyenne des cases {sum(gaps) / 4:.2f}")
SCALE = 0.92  # échelle médiane de la forme sans ballon, équipes à deux centraux (premier pas, 18 clubs)
print("Essai 1, règle de Fred (joueurs contre joueurs, moindres carrés sur trois intervalles) : s = (C - L) / 3")
for name, rows in HALVES:
    excess = {}
    for kind in (sl.CENTRAL, sl.OUTER):
        gap = lambda rows, z, w, kind=kind: sum(r["partage"].get(f"paire|{z}|{w}|{kind}|m", 0.0) for r in rows) / sum(r["partage"].get(f"paire|{z}|{w}|{kind}|n", 0.0) for r in rows)  # noqa: E731
        excess[kind] = sum(gap(engine, *c) - gap(rows, *c) for c in CELLS) / 4
    s = (excess[sl.CENTRAL] - excess[sl.OUTER]) / 3
    print(f"  {name} : C {excess[sl.CENTRAL]:.2f}, L {excess[sl.OUTER]:.2f}, s {s:.2f} m sur le terrain, {s / SCALE:.2f} m dans la table")
print("Essai 2 : pente du côté opposé (m par m d'écart du ballon) et rentrée K correspondante, pente = -(0,3 + K x 20 / 34)")
for name, rows in (*HALVES, ("Metrica", real["metrica"])):
    situation = sc.ALL if name == "Metrica" else sc.PLACED
    for zone in dl.ZONES:
        cells = sl.curve(rows, sl.MEN, zone, situation)
        w = dl.weights_of(len(rows), 1)
        lo = sl.interval(sl.slope(cells, w, sl.WEAK))
        k = [(-x - B.BLOCK_SHIFT[1]) * 34.0 / 20.0 for x in lo]
        print(f"  {name}, ballon à {zone} : pente {lo[0]:.3f} [{lo[1]:.3f} ; {lo[2]:.3f}], K {k[0]:.2f} [{k[2]:.2f} ; {k[1]:.2f}] (moteur : {B.SLIDE_FAR_TUCK})")
