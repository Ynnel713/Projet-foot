"""Fréquences réelles des suites d'un tir (demande du propriétaire du 28/12/2026 : « doivent avoir des fréquences réaliste »).
StatsBomb, Ligue 1 2015/16, penaltys exclus, pied et tête à part. Description seule. Non lisible : le rebond d'un tir avant le
gardien, et poteau ou barre (déduit de l'arrivée : barre si le ballon finit à 2,3 m ou plus). Lancement : sans argument."""
import glob
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
issue, keeper, wood, technique, n, matches = {}, {}, {}, {}, Counter(), 0
for path in glob.glob(str(ROOT / "data/externe/statsbomb/events/**/*.json"), recursive=True):
    events = json.load(open(path, encoding="utf-8"))
    matches += 1
    by_id = {e["id"]: e for e in events}
    for e in events:
        if e["type"]["name"] != "Shot" or e["shot"]["type"]["name"] == "Penalty":
            continue
        s = e["shot"]
        part = "tête" if s["body_part"]["name"] == "Head" else "pied"
        out = s["outcome"]["name"]
        n[part] += 1
        issue.setdefault(part, Counter())[out] += 1
        technique.setdefault(part, Counter())[s["technique"]["name"]] += 1
        if out in ("Post", "Saved to Post") and len(s["end_location"]) > 2:
            wood.setdefault(part, Counter())["barre" if s["end_location"][2] * 0.9144 >= 2.3 else "poteau"] += 1
        if out in ("Saved", "Saved to Post"):
            for r in e.get("related_events", []):
                k = by_id.get(r)
                if k and k["type"]["name"] == "Goal Keeper":
                    keeper.setdefault(part, Counter())[k["goalkeeper"].get("outcome", {}).get("name", "non noté")] += 1
print(f"{matches} matchs")
for part in ("pied", "tête"):
    print(f"\n{part} : {n[part]} tirs, {n[part] / matches:.2f} par match")
    for name, table in (("issue", issue), ("technique", technique), ("montant", wood), ("gardien, tirs arrêtés", keeper)):
        total = sum(table[part].values())
        print(f"  {name} ({total}) : " + ", ".join(f"{k} {100 * v / total:.1f} %" for k, v in table[part].most_common()))
