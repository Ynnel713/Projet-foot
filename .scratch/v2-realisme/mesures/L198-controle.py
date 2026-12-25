"""Contrôle de la série du L198 contre celle du L54b2a : empreintes, partage et sommes des mêmes graines."""
import json, sys
a = json.load(open(sys.argv[1], encoding="utf-8"))["matchs"]
b = {r["match"]: r for r in json.load(open(".scratch/v2-realisme/mesures/L54b2a-moteur-100.json", encoding="utf-8"))["matchs"]}
for key in ("empreinte", "partage", "sommes"):
    print(f"{key} : {sum(json.loads(json.dumps(r[key])) == b[r['match']][key] for r in a)} matchs identiques sur {len(a)} (graines {a[0]['match']} à {a[-1]['match']})")
gap = max(abs(r["partage"].get(k, 0.0) - b[r["match"]]["partage"].get(k, 0.0)) for r in a for k in {*r["partage"], *b[r["match"]]["partage"]})
print(f"partage, plus grand écart sur une somme : {gap:.2e}")
print("clés de partage différentes :", sorted({k for r in a for k in {*r["partage"], *b[r["match"]]["partage"]} if abs(r["partage"].get(k, 0.0) - b[r["match"]]["partage"].get(k, 0.0)) > 1e-6}))
moved = [r["match"] for r in a if any(abs(r["partage"].get(k, 0.0) - b[r["match"]]["partage"].get(k, 0.0)) > 1e-6 for k in {*r["partage"], *b[r["match"]]["partage"]})]
added = [r["match"] for r in a if r["match"] not in moved and {*r["partage"]} != {*b[r["match"]]["partage"]}]
print(f"matchs avec un écart de valeur : {moved} ; matchs où seule une clé de valeur nulle s'ajoute : {added}")
