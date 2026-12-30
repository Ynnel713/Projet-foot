"""200 graines réunies (ticket v2-realisme/L207) : C1 contre le `L205`, gardes du banc et stabilité de la cible. Arguments : dossier des relevés."""
import json
import sys

import numpy as np

S = sys.argv[1].rstrip("/") + "/"
banc = lambda *p: [json.load(open(S + q))["par match"] for q in p]
L205, L206 = banc("l206/base/L206-base-banc.json", "l206r/base-r/L206-r-base-banc.json"), banc("l206/deux/L206-deux-banc.json", "l206r/deux-r/L206-r-deux-banc.json")
REGLE = banc("l207s/regle/L207-regle-banc.json", "l207s/regle-r/L207-regle-r-banc.json")


def ecart(a, b, cle):
    x, y = (np.array([np.nan if v is None else v for d in s for v in d[cle]], float) for s in (a, b))
    d = (y - x)[np.isfinite(y - x)]
    ref, half = np.nanmean(x), 1.96 * d.std(ddof=1) / len(d) ** 0.5
    return f"{ref:9.3f} -> {np.nanmean(y):9.3f}  {d.mean():+8.3f} ({100 * d.mean() / ref:+6.2f} %) ; 1,96·SE {100 * half / abs(ref):5.2f} % ; bande {max(5.0, 100 * half / abs(ref)):5.2f} % ; n {len(d)}"


for cle in ("gardien : face-à-face par match", "face-à-face : tirs par match", "hors-jeu par match", "buts par match", "tirs par équipe", "passes par match"):
    print(f"{cle:36s} contre L205 {ecart(L205, REGLE, cle)}\n{'':36s} contre L206 {ecart(L206, REGLE, cle)}")
for part, noms in (("0-99", ("l206", "regle")), ("100-199", ("l206-r", "regle-r"))):
    c = [json.load(open(f"{S}l207s/{n}/L207-{n}-cible.json"))["matchs"] for n in noms]
    for cle in ("changements de côté", "sauts", "côté but"):
        x, y = (np.array([1000.0 * m[cle] / m["pas"] for m in s]) for s in c)
        d = y - x
        print(f"cible, {cle}, pour 1 000 pas, {part} : {x.mean():.2f} -> {y.mean():.2f}  {d.mean():+.2f} ± {1.96 * d.std(ddof=1) / len(d) ** 0.5:.2f}")
    z = [np.sum([m["zones"] for m in json.load(open(f"{S}l207s/{n}/L207-{n}-zone.json"))["matchs"]], axis=0) for n in noms]
    print(f"personne devant à 12-25 m du but, {part} : " + " -> ".join(f"{100 * t[1:3, 2].sum() / t[1:3, 0].sum():.1f} %" for t in z))
