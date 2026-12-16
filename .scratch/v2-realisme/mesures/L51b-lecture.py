r"""Lecture des critères 1 à 3 du ticket v2-realisme/L51b (hors moteur, relevés seulement), graines 0 à 99, PC, appariés
par graine (moyenne des taux par match : échelle propre, distincte des totaux imprimés par les sondes).
- critères 1 et 2 : `scripts/sonde_hauteur_ligne.py`, référence `df572f6` (`L141-cand-ligne-100.json`, moteur identique à
  la base `6b61a2b`) contre candidat (`L51b-apres-ligne-100.json`) ;
- critère 3 : ligne 2 de la porte A (`scripts/porte.py`, table « 0 »), référence `df572f6` (`L156-B-trace-100.json`)
  contre candidat (`L51b-apres-trace-100.json`) ; lignes 1, 3a, 3b et 4 de la même sonde en contexte. Holm sur la
  famille des lignes de cette sonde (comme le tableau de la porte).
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L51b-lecture.py"""
import json
import os
import sys

sys.path.insert(0, os.getcwd())
from scripts.porte import PORTES, paired, p_value, values  # noqa: E402

M = '.scratch/v2-realisme/mesures/'
PASSE = "pression : passe (porteur adverse perdu ou retrouvé)"


def load(f):
    return json.load(open(M + f, encoding='utf-8'))


lr = {m['match']: m for m in load('L141-cand-ligne-100.json')['matchs']}
lc = {m['match']: m for m in load('L51b-apres-ligne-100.json')['matchs']}
for name, f in (("sauts francs « passe », par minute d'équipe sans ballon",
                 lambda m: 60 * m['sauts francs'].get(PASSE, 0) / (m['pas'] * 0.1)),
                ("sauts francs de plus de 2 m, toutes causes, par minute d'équipe sans ballon",
                 lambda m: 60 * sum(m['sauts francs'].values()) / (m['pas'] * 0.1)),
                ("retournements en profondeur, dernière ligne, par joueur et par minute",
                 lambda m: 60 * m['retournements'] / m['temps dernière ligne (s)'])):
    r, c, s = paired({g: f(m) for g, m in lr.items()}, {g: f(m) for g, m in lc.items()})
    print(f"{name} : {r:.4g} -> {c:.4g} ({s['moyenne'] / r:+.1%}, IC [{s['ic95'][0] / r:+.1%} ; "
          f"{s['ic95'][1] / r:+.1%}]) ; p = {p_value(s):.3g} ; n = {s['n']}")

tr, tc = load('L156-B-trace-100.json'), load('L51b-apres-trace-100.json')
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
        tag = " ; critère 3 : " + ("TENU (baisse, IC sous 0, Holm)" if hi < 0 and holm[i] else "MANQUÉ")
    print(f"{nom}\n  {r:.4g} -> {c:.4g} ; écart {s['moyenne']:+.4g} [{lo:+.4g} ; {hi:+.4g}] ({s['moyenne'] / r:+.1%}) ; "
          f"p = {p:.3g} ; Holm {'oui' if holm[i] else 'non'} ; n = {s['n']}{tag}")
