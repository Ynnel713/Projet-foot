"""D'où vient la hausse des tirs du `L100c` : lecture après coup des deux séries, sans verdict.
Usage : python .scratch/v2-realisme/mesures/l100c_hausse.py (relevés L100c-avant.json et L100c-apres.json)."""
import json
import random
from pathlib import Path

HERE = Path(__file__).parent
MATCHS = {k: json.loads((HERE / f"L100c-{k}.json").read_text(encoding="utf-8"))["matchs"] for k in ("avant", "apres")}
assert [r["graine"] for r in MATCHS["avant"]] == [r["graine"] for r in MATCHS["apres"]]


def chance(s: dict) -> float:
    return s["p"] * s["v"][0] + (1 - s["p"]) * s["v"][1]


def ligne(nom: str, f) -> None:
    a, b = ([f(r) for r in MATCHS[k]] for k in ("avant", "apres"))
    d = [y - x for x, y in zip(a, b)]
    rng, n = random.Random(1), len(d)
    boot = sorted(sum(rng.choices(d, k=n)) / n for _ in range(4000))
    print(f"{nom:48s} {sum(a) / n:7.3f} -> {sum(b) / n:7.3f} ; écart {sum(d) / n:+.3f} [{boot[100]:+.3f} ; {boot[3900]:+.3f}]")


ligne("tirs hors de la surface, par match", lambda r: sum(not s["surface"] for s in r["tous"]))
ligne("tirs dans la surface, par match", lambda r: sum(s["surface"] for s in r["tous"]))
ligne("buts attendus des tirs, par match", lambda r: sum(map(chance, r["tous"])))
ligne("buts sur tir, par match", lambda r: r["issues"].get("but", 0))
ligne("buts balle au pied, sans tir, par match", lambda r: r["buts"] - r["issues"].get("but", 0))
for k, matchs in MATCHS.items():
    for nom, dedans in (("dans la surface", True), ("hors de la surface", False)):
        tirs = [chance(s) for r in matchs for s in r["tous"] if s["surface"] is dedans]
        print(f"{k} : qualité moyenne d'un tir {nom} : {sum(tirs) / len(tirs):.4f} ({len(tirs)} tirs)")
