"""Tirs et buts du `L100c` sur les 500 matchs par moteur joués (série 300, banc 0 à 99, rejeu 100 à 199) ; lecture après coup.
Usage : python .scratch/v2-realisme/mesures/l100c_ensemble.py"""
import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE.parents[2])]
from scripts import porte  # noqa: E402

lire = lambda nom: json.loads((HERE / nom).read_text(encoding="utf-8"))  # noqa: E731
a, b = (lire(f"L100c-{k}.json")["matchs"] for k in ("avant", "apres"))
assert [r["graine"] for r in a] == [r["graine"] for r in b]
bancs = (("L100b-banc-100.json", "L100c-banc-100.json"), ("L100c-rejeu-avant-banc-100.json", "L100c-rejeu-apres-banc-100.json"))
for nom, cle, f in (("buts par match", "buts par match", lambda r: r["buts"]), ("tirs par équipe", "tirs par équipe", lambda r: r["tirs"] / 2)):
    lots = [([f(r) for r in a], [f(r) for r in b])]
    for x, y in bancs:
        dx, dy = lire(x), lire(y)
        vx, vy = porte.values(dx, cle), porte.values(dy, cle)
        assert vx.keys() == vy.keys() and len(vx) == 100
        lots.append(([vx[g] for g in vx], [vy[g] for g in vx]))
    lots.append(tuple(sum((list(lot[i]) for lot in lots), []) for i in (0, 1)))
    for titre, (x, y) in zip(("300 matchs", "graines 0-99", "graines 100-199", "ensemble"), lots):
        d = [q - p for p, q in zip(x, y, strict=True)]
        m, se = statistics.mean(d), statistics.stdev(d) / len(d) ** 0.5
        print(f"{nom:16s} {titre:16s} n={len(d)} {statistics.mean(x):6.2f} -> {statistics.mean(y):6.2f} ; écart {m:+.2f} [{m - 1.96 * se:+.2f} ; {m + 1.96 * se:+.2f}]")
