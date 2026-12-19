r"""Lecture des critères 4 et 5 du ticket v2-realisme/L53b (hors moteur, relevés seulement), PC, appariés par graine :
- critère 4 : retournements de la dernière ligne, par joueur et par minute, sonde `L53a-diag.py` (40 matchs), base
  `L53a-diag-40.json` (moteur `134a5f2`) contre candidat `L53b-diag-40.json` ; + 5 % au plus ;
- critère 5 : ligne 2 de la porte A (`scripts/porte.py`, table « 0 »), base `L51b-apres-trace-100.json` (même moteur)
  contre candidat `L53b-apres-trace-100.json` ; manqué si l'écart dépasse + 5 % et que la hausse est significative après
  Holm sur la famille des lignes de la sonde. Lignes 1, 3a, 3b et 4 en contexte.
Les critères 1 à 3 se lisent dans le relevé de la sonde (`L53b-diag-40.log`), comme au `L53a`.
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L53b-lecture.py"""
import json
import os
import sys

sys.path.insert(0, os.getcwd())
from scripts.porte import PORTES, paired, p_value, values  # noqa: E402

M = '.scratch/v2-realisme/mesures/'


def load(f):
    return json.load(open(M + f, encoding='utf-8'))


dr = {m['match']: m for m in load('L53a-diag-40.json')['matchs']}
dc = {m['match']: m for m in load('L53b-diag-40.json')['matchs']}
rate = lambda m: 60 * m['retournements'] / m['temps dernière ligne (s)']  # noqa: E731
r, c, s = paired({g: rate(m) for g, m in dr.items()}, {g: rate(m) for g, m in dc.items()})
ok = s['moyenne'] / r <= 0.05
print(f"retournements de la dernière ligne, par joueur et par minute : {r:.4g} -> {c:.4g} ({s['moyenne'] / r:+.1%}, "
      f"IC [{s['ic95'][0] / r:+.1%} ; {s['ic95'][1] / r:+.1%}]) ; p = {p_value(s):.3g} ; n = {s['n']} ; "
      f"critère 4 : {'TENU' if ok else 'MANQUÉ'}")

tr, tc = load('L51b-apres-trace-100.json'), load('L53b-apres-trace-100.json')
rows = []
for line in PORTES["0"]:
    if line.ref != "trace-ref":
        continue
    r, c, s = paired(values(tr, line.extract), values(tc, line.extract))
    rows.append((line.nom, r, c, s, p_value(s)))
order = sorted(range(len(rows)), key=lambda i: rows[i][4])
holm = {}
for rank, i in enumerate(order):
    holm[i] = rows[i][4] * (len(rows) - rank) < 0.05 and all(holm.get(j, True) for j in order[:rank])
for i, (nom, r, c, s, p) in enumerate(rows):
    lo, hi = s['ic95']
    tag = ""
    if nom.startswith("2."):
        missed = s['moyenne'] / r > 0.05 and lo > 0 and holm[i]
        tag = " ; critère 5 : " + ("MANQUÉ" if missed else "TENU")
    print(f"{nom}\n  {r:.4g} -> {c:.4g} ; écart {s['moyenne']:+.4g} [{lo:+.4g} ; {hi:+.4g}] ({s['moyenne'] / r:+.1%}) ; "
          f"p = {p:.3g} ; Holm {'oui' if holm[i] else 'non'} ; n = {s['n']}{tag}")
