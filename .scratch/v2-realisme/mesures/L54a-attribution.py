r"""Porte 2 (`v2-realisme/L54a`) : moteur qui a fait bouger les lignes rouges 2 et 6. Description, sans verdict : écart
apparié entre moteurs successifs, graines 100 à 135, PC. Écrit avant la lecture des relevés.
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L54a-attribution.py"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from scripts.porte import PORTES, paired, p_value, values
M = '.scratch/v2-realisme/mesures/'
STEPS = ["ref", "L164b", "L188", "L191", "cand"]
for line in PORTES["2"]:
    if line.info or not line.nom.startswith(("2.", "6.")):
        continue
    kind = "trace" if line.cand.startswith("trace") else "suivi"
    data = {}
    for s in STEPS:
        name = f"L54a-{s}-{kind}-g100-199.json" if s in ("ref", "cand") else f"L54a-{s}-{kind}-g100-135.json"
        data[s] = values(json.load(open(M + name, encoding='utf-8')), line.extract)
    common = set.intersection(*(set(v) for v in data.values()))
    data = {s: {k: x for k, x in v.items() if k in common} for s, v in data.items()}
    print(f"{line.nom} ; {len(common)} matchs")
    base = sum(data["ref"].values()) / len(common)
    print(f"  ref {base:.4g}")
    for a, b in zip(STEPS, STEPS[1:]):
        r, c, d = paired(data[a], data[b])
        lo, hi = d["ic95"]
        print(f"  {a} -> {b} : {c:.4g} ; {d['moyenne'] / base:+.1%} de la référence [{lo / base:+.1%} ; {hi / base:+.1%}] ; p = {p_value(d):.2g}")
