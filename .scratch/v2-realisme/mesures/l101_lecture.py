r"""`L101`, étape 1 : relecture de la série avec le filtre écrit au ticket avant son ouverture (ballons sortis avant que le gardien
ne puisse les toucher, écartés de B), avance encore disponible quand il se pose la question, et sorties réelles. ... l101_lecture.py F.json"""
import json
import statistics
import sys

import l101_sonde as sonde

with open(sys.argv[1], encoding="utf-8") as f:
    games = json.load(f)
out = 0
for g in games:
    for e in g["épisodes"]:
        gone = e["issue"].startswith("personne") and len(e["pas"]) * sonde.STEP_S < e["t"]
        out += e["B"] and gone
        e["B"] = e["B"] and not gone
print(f"écartés de B, ballon sorti avant lui : {out}")
sonde.decide(games)
rows = [e for g in games for e in g["épisodes"] if e["B"]]
asked = [e["question"][0] for e in rows if e["question"]]
print(f"question posée : {len(asked)} sur {len(rows)}, après {statistics.median(asked):.1f} s (médiane) ; ballon prenable à {statistics.median(e['t'] for e in rows):.1f} s")
back = [e["pas"][0][2] - min(p[2] for p in e["pas"]) for e in rows]
print(f"recul médian {statistics.median(back):.1f} m ; avance médiane {statistics.median(e['avance'] for e in rows):.1f} s ; point à {statistics.median(e['lieu'] for e in rows):.1f} m du but ; hors de la surface {100 * statistics.mean(not e['dans la surface'] for e in rows):.0f} %")
both = [e for e in rows if (e["question"] is None or not e["question"][1]) and e["sans condition"] != sonde.GRANTED]
print(f"les deux à la fois, question trop tard et course refusée au départ : {100 * len(both) / len(rows):.0f} %")
