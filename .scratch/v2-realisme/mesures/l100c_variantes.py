"""Variantes de l'erreur de côté du L100c, recalculées sur les tirs relevés (aucun match rejoué) : Decisions seule, ou moyenne pondérée de
Decisions et de Finishing (Long Shots hors de la surface). Usage : python l100c_variantes.py L100c-diag.json"""
import json
import math
import sys
from pathlib import Path
from statistics import NormalDist, fmean
from types import SimpleNamespace

sys.path[:0] = [str(Path(__file__).resolve().parents[3]), str(Path(__file__).resolve().parents[3] / "src")]
from v2engine import decision  # noqa: E402

PHI = NormalDist().cdf
rows = json.load(open(sys.argv[1]))
shots = [s for r in rows for s in r["tirs lus"] if not s["tête"]]


def sigma(note: float) -> float:
    """`decision.perception_error` sans gêne, lue sur une note."""
    real, decision.effective_rating = decision.effective_rating, lambda who, name: note
    try:
        return decision.perception_error(SimpleNamespace(), 0.0)
    finally:
        decision.effective_rating = real


table = {n: sigma(float(n)) for n in range(0, 101)}


def err(note: float) -> float:
    low = min(99, max(0, int(note)))
    return table[low] + (table[low + 1] - table[low]) * (note - low)


def part(v, note: float) -> float:
    return PHI((v[0] - v[1]) / (math.sqrt(2.0) * err(note) * max(*v, 1e-3)))


def touch(s) -> str:
    x = s["place"][0]
    box = min(x, 105.0 - x) <= 16.5 and abs(s["place"][1] - 34.0) <= 20.16
    return "Finishing" if box else "Long Shots"


gap = max(abs(part(s["v"], s["notes"]["Decisions"]) - s["p"]) for s in shots)
print(f"{len(shots)} tirs au pied, {len(rows)} matchs ; plus grand écart avec la part relevée par la sonde : {gap:.4f}")
wide = [s for s in shots if abs(s["v"][0] - s["v"][1]) >= 0.15]
best = lambda v, p: p if v[0] >= v[1] else 1.0 - p
print("poids de Finishing | bon côté, tirs à côtés inégaux | buts attendus en plus par match | bon côté, Decisions 60 -> 85 | bon côté, note de tir 60 -> 85")
for w in (0.0, 0.3, 0.5, 0.7):
    mix = lambda s, d=None, f=None, w=w: (1 - w) * (s["notes"]["Decisions"] if d is None else d) + w * (s["notes"][touch(s)] if f is None else f)
    good = fmean(best(s["v"], part(s["v"], mix(s))) for s in wide)
    extra = sum((part(s["v"], mix(s)) - 0.5) * (s["v"][0] - s["v"][1]) for s in shots) / len(rows)
    d = [fmean(best(s["v"], part(s["v"], mix(s, d=n))) for s in wide) for n in (60, 85)]
    f = [fmean(best(s["v"], part(s["v"], mix(s, f=n))) for s in wide) for n in (60, 85)]
    print(f"{w:.1f} | {good:.3f} | {extra:.3f} | {d[0]:.3f} -> {d[1]:.3f} | {f[0]:.3f} -> {f[1]:.3f}")
print("par écart entre les deux côtés : tirs par match, part du bon côté (Decisions seule), buts attendus en plus par match")
for lo, hi in ((0, .02), (.02, .05), (.05, .1), (.1, .15), (.15, .3), (.3, 1)):
    k = [s for s in shots if lo <= abs(s["v"][0] - s["v"][1]) < hi]
    print(f"{lo:.2f} à {hi:.2f} | {len(k) / len(rows):.2f} | {fmean(best(s['v'], s['p']) for s in k):.3f} | {sum((s['p'] - .5) * (s['v'][0] - s['v'][1]) for s in k) / len(rows):.3f}")
notes = [s["notes"] for s in shots]
print("notes moyennes des tireurs :", {n: round(fmean(x[n] for x in notes), 1) for n in notes[0]})
