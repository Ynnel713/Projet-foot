"""Avec quoi le gardien arrête un tir (demande du propriétaire du 28/12/2026 : « Inclu également les arrêts du pied du gardien »).
StatsBomb, Ligue 1 2015/16, penaltys exclus. Par distance du tir, hauteur d'arrivée, face-à-face et suite. Description seule.
Lancement : sans argument."""
import glob
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PARTS = {"Both Hands": "mains", "Left Hand": "mains", "Right Hand": "mains", "Left Foot": "pied", "Right Foot": "pied",
         "Chest": "corps", "Head": "corps"}
rows, matches = [], 0
for path in glob.glob(str(ROOT / "data/externe/statsbomb/events/**/*.json"), recursive=True):
    events = json.load(open(path, encoding="utf-8"))
    matches += 1
    by_id = {e["id"]: e for e in events}
    for e in events:
        if e["type"]["name"] != "Shot" or e["shot"]["type"]["name"] == "Penalty" \
                or e["shot"]["outcome"]["name"] not in ("Saved", "Saved to Post"):
            continue
        for r in e.get("related_events", []):
            k = by_id.get(r)
            if k and k["type"]["name"] == "Goal Keeper":
                g, end = k["goalkeeper"], e["shot"]["end_location"]
                rows.append({"part": PARTS.get(g.get("body_part", {}).get("name"), "non noté"),
                             "d": math.hypot((120 - e["location"][0]) * 105 / 120, (e["location"][1] - 40) * 68 / 80),
                             "z": end[2] * 0.9144 if len(end) > 2 else None,
                             "seul": bool(e["shot"].get("one_on_one")), "tête": e["shot"]["body_part"]["name"] == "Head",
                             "suite": g.get("outcome", {}).get("name", "non noté")})
known = [r for r in rows if r["part"] != "non noté"]
print(f"{matches} matchs, {len(rows)} arrêts, partie du corps notée sur {len(known)}")


def show(name, keep):
    kept = [r for r in known if keep(r)]
    c = Counter(r["part"] for r in kept)
    n = len(kept)
    if n:
        p = c["pied"] / n
        e = 1.96 * math.sqrt(p * (1 - p) / n)
        print(f"  {name:<30}{n:5d}  mains {100 * c['mains'] / n:5.1f} %  corps {100 * c['corps'] / n:4.1f} %  "
              f"pied {100 * p:4.1f} % [{100 * max(0, p - e):.1f} ; {100 * (p + e):.1f}]")


show("tous", lambda r: True)
show("tir de la tête", lambda r: r["tête"])
show("face-à-face", lambda r: r["seul"])
for a, b in ((0, 6), (6, 11), (11, 16.5), (16.5, 25), (25, 60)):
    show(f"tir de {a} à {b} m", lambda r: a <= r["d"] < b)
for a, b in ((0, 0.3), (0.3, 0.6), (0.6, 1.0), (1.0, 1.5), (1.5, 3.0)):
    show(f"hauteur d'arrivée {a} à {b} m", lambda r: r["z"] is not None and a <= r["z"] < b)
after = defaultdict(Counter)
for r in known:
    after[r["part"]][r["suite"]] += 1
for part, c in after.items():
    n = sum(c.values())
    print(f"  suite, {part} ({n}) : " + ", ".join(f"{k} {100 * v / n:.1f} %" for k, v in c.most_common()))
