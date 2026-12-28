"""Témoins de volume du L204, 200 matchs réunis (calcul fait après coup, sans seuil) : écart apparié par graine, intervalle à 95 %.

Usage : python .scratch/v2-realisme/mesures/l204_volumes.py AVANT APRES [AVANT APRES ...]   (fichiers du banc, mêmes graines par couple)
"""
import statistics
import sys

sys.path[:0] = [".", "src"]
from scripts.porte import BATTERIE, _load, values  # noqa: E402

pairs = [(_load(a), _load(b)) for a, b in zip(sys.argv[1::2], sys.argv[2::2], strict=True)]
for line in (x for x in BATTERIE if x.nom.startswith(("10.", "11.", "12."))):
    before, after = [], []
    for a, b in pairs:
        x, y = values(a, line.extract), values(b, line.extract)
        assert x.keys() == y.keys(), "graines différentes"
        before += [x[k] for k in x]
        after += [y[k] for k in x]
    gaps = [q - p for p, q in zip(before, after)]
    base, mean, half = statistics.fmean(before), statistics.fmean(gaps), 1.96 * statistics.stdev(gaps) / len(gaps) ** .5
    print(f"{line.nom} : {base:.2f} -> {base + mean:.2f} ; {100 * mean / base:+.1f} % "
          f"[{100 * (mean - half) / base:+.1f} ; {100 * (mean + half) / base:+.1f}] ; n = {len(gaps)}")
