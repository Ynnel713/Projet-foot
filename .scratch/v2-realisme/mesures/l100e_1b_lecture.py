"""`v2-realisme/L100e`, après la série : pourquoi le critère 1b est manqué. Description seule : aucun verdict, aucun critère changé.
Plongeons de classe D, par match, selon ce que montrait la décision qui les précède, avant et après la loi 2.
  python l100e_1b_lecture.py AVANT.json APRES.json"""
import json, sys
from collections import Counter

def kind(row, d):
    same = [c for c in row["décisions"] if c["joueur"] == d[3] and c["s"] is not None and abs(c["s"] - d[8]) < 0.15]
    if not same:
        return "aucune décision relevée juste avant (dont premières touches)"
    return "contact prévu dans la conduite jouée" if any(c["contact joué"] is not None for c in same) else "conduite ou choix jugé sans contact"

rows = [json.load(open(p, encoding="utf-8")) for p in sys.argv[1:3]]
for name, series in zip(("avant", "après"), rows):
    c = Counter(kind(r, d) for r in series for d in r["plongeons"] if d[7] == "D"); n = sum(c.values())
    print(f"{name} : {n} plongeons de classe D, {n / len(series):.3f} par match")
    for k, v in c.most_common():
        print(f"  {k:<62}{v:5d}  {v / n:.3f}  {v / len(series):.3f} par match")
    # exposition (relecture de clôture) : conduites jouées, selon le contact prévu ; taux de plongeons après une conduite sûre
    driven = [c["contact joué"] is None for r in series for c in r["décisions"] if c.get("geste") in ("dribble", "take_on", "hook")]
    safe, dived = sum(driven), c["conduite ou choix jugé sans contact"]
    print(f"  conduites jouées : contact prévu {len(driven) - safe}, jugées sans contact {safe} ; "
          f"plongeons après une conduite jugée sans contact {dived} sur {safe}, {dived / safe:.3f}")
