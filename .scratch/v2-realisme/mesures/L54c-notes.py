"""Relevé des notes des titulaires de Ligue 1 (L54c) : dixième centile, médiane, neuvième décile, par poste.
Usage : .venv\\Scripts\\python.exe .scratch/v2-realisme/mesures/L54c-notes.py"""
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts import sonde_profils as sp  # noqa: E402
from v2engine import match  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")
starters = [p for c in load_clubs(CLUBS_PATH, "Ligue 1") for p in match.pick_best_formation(c).players if p.poste in sp.GROUP]
for group in (sp.DC, sp.LAT):
    mine = [p for p in starters if sp.GROUP[p.poste] == group]
    print(f"{group} : {len(mine)} titulaires")
    for name, used in sp.RATINGS[group].items():
        values = [p.attributes[name] for p in mine]
        deciles = statistics.quantiles(values, n=10)
        print(f"  {name} : {deciles[0]:.1f} / {statistics.median(values):.1f} / {deciles[8]:.1f} ; employé {used}")
