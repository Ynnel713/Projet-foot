"""Variété des têtes au but (demande du propriétaire du 28/12/2026) : réel StatsBomb Ligue 1 2015/16 et moteur du moment.
Description seule, aucun critère. StatsBomb ne note pas le rebond d'un tir : la part des têtes piquées n'est pas lisible.
Lancement : python l56_variete_tetes.py PHOTOS.json
"""
import glob
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
shots, keepers = Counter(), Counter()
place, height, n, matches = Counter(), Counter(), 0, 0
for path in glob.glob(str(ROOT / "data/externe/statsbomb/events/**/*.json"), recursive=True):
    events = json.load(open(path, encoding="utf-8"))
    matches += 1
    by_id = {e["id"]: e for e in events}
    for e in events:
        if e["type"]["name"] != "Shot" or e["shot"]["body_part"]["name"] != "Head":
            continue
        n += 1
        s = e["shot"]
        shots[s["outcome"]["name"]] += 1
        for r in e.get("related_events", []):
            k = by_id.get(r)
            if k and k["type"]["name"] == "Goal Keeper" and s["outcome"]["name"].startswith("Saved"):
                g = k["goalkeeper"]
                keepers[f"{g['type']['name']} / {g.get('outcome', {}).get('name', 'non noté')}"] += 1
        end = s["end_location"]
        if s["outcome"]["name"] in ("Goal", "Off T", "Post", "Saved", "Saved to Post"):
            dy = e["location"][1] - 40.0
            if abs(dy) > 2.0:  # tireur à plus de 1,7 m de l'axe
                place["croisée (côté opposé)" if (end[1] - 40.0) * dy < 0 else "décroisée (même côté)"] += 1
            if len(end) > 2 and s["outcome"]["name"] == "Goal":
                h = end[2] * 0.9144
                height["buts : moins de 0,6 m" if h < 0.6 else "buts : 0,6 à 1,5 m" if h < 1.5 else "buts : 1,5 m et plus"] += 1


def show(name, counter):
    total = sum(counter.values())
    print(f"{name} ({total})")
    for k, v in counter.most_common():
        print(f"  {k:<44}{v:6d}  {100 * v / total:5.1f} %")


print(f"Réel, {matches} matchs, {n} tirs de la tête ({n / matches:.2f} par match)")
show("Issue", shots)
show("Gardien, têtes arrêtées", keepers)
show("Côté, têtes parties à plus de 1,7 m de l'axe (contrées exclues)", place)
show("Hauteur des buts de la tête", height)
rows = json.load(open(sys.argv[1], encoding="utf-8"))
engine = [h for r in rows for h in r["tirs de la tête"]]
print(f"\nMoteur {rows[0]['moteur'][:16]}, {len(rows)} matchs, {len(engine)} tirs de la tête")
show("Issue (un montant touché n'est pas relevé à part)", Counter(str(h[3]) for h in engine))
