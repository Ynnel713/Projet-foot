"""Cumule deux séries de `bench_series` sur des matchs disjoints (graines 0-99 et 100-199) en une série de 200 matchs,
pour `bench_series --comparer` (écart apparié match par match). Seules les clés `paramètres`, `matchs` et `par match`
servent à la comparaison ; l'agrégé n'est pas recalculé (vidé). Usage : python 10m3-cumul.py a.json b.json sortie.json"""
import json
import sys

a, b = (json.load(open(p, encoding="utf-8")) for p in sys.argv[1:3])
assert a["paramètres"] == b["paramètres"] and not set(a["matchs"]) & set(b["matchs"])
keys = a["par match"].keys() & b["par match"].keys()
out = {"paramètres": a["paramètres"], "matchs": a["matchs"] + b["matchs"], "agrégé": {},
       "par match": {k: a["par match"][k] + b["par match"][k] for k in keys},
       "secondes par match": (a["secondes par match"] + b["secondes par match"]) / 2.0}
json.dump(out, open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False)
print(f"{len(out['matchs'])} matchs, {len(keys)} indicateurs")
