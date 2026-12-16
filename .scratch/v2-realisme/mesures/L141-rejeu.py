r"""Porte 0 (ticket v2-realisme/L141), critère 3 : rejeu sur les graines 100 à 199 de la ligne 2 de la porte A (rouge sur
0 à 99, + 5,6 %), règle commune de `docs/agents/portes.md`. Lignes 1, 3a, 3b et 4 (même sonde) rapportées en contexte.
Référence : moteur `b0d3924` ; candidat : `df572f6` ; sonde de trace identique entre les deux ; PC, 12 processus.
Ligne 2 testée seule à 95 % (une seule ligne rejouée) ; rouge confirmé si significatif et hors de + 5 %.
Hors moteur, lecture des relevés seulement. Usage (racine) :
.venv\Scripts\python.exe .scratch\v2-realisme\mesures\L141-rejeu.py"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from scripts.porte import PORTES, paired, p_value, values
M = '.scratch/v2-realisme/mesures/'
ref, cand = (json.load(open(M + f, encoding='utf-8')) for f in ('L141-ref-trace-g100-199.json', 'L141-cand-trace-g100-199.json'))
for l in PORTES["0"]:
    if l.ref != "trace-ref":
        continue
    r, c, s = paired(values(ref, l.extract), values(cand, l.extract))
    rel, p = s['moyenne'] / r, p_value(s)
    verdict = ("ROUGE confirmé" if p < 0.05 and rel > l.bande else "vert (non confirmé)") if l.nom.startswith("2.") else "contexte"
    print(f"{l.nom}\n  référence {r:.4g} ; candidat {c:.4g} ; écart {s['moyenne']:+.4g} ± "
          f"{(s['ic95'][1] - s['ic95'][0]) / 2:.2g} ({rel:+.1%}) ; p = {p:.3g} ; n = {s['n']} ; {verdict}")

# Garde de Fred (DEC-059) : écart apparié sur les 200 graines (0 à 99 : L130-main-trace-100 / L156-B-trace-100 ;
# 100 à 199 : relevés ci-dessus) ; borne basse de l'IC à 95 % au-dessus de + 5 % : diagnostic en fin de phase 0.
ref0, cand0 = (json.load(open(M + f, encoding='utf-8')) for f in ('L130-main-trace-100.json', 'L156-B-trace-100.json'))
l2 = next(l for l in PORTES["0"] if l.nom.startswith("2."))
rv, cv = values(ref0, l2.extract), values(cand0, l2.extract)
assert not set(rv) & set(values(ref, l2.extract)), "graines en double"
rv.update(values(ref, l2.extract)); cv.update(values(cand, l2.extract))
r, c, s = paired(rv, cv)
lo, hi = s['ic95'][0] / r, s['ic95'][1] / r
print(f"\nGarde, ligne 2 sur 200 graines : référence {r:.4g} ; candidat {c:.4g} ; écart {s['moyenne'] / r:+.1%} "
      f"[{lo:+.1%} ; {hi:+.1%}] ; p = {p_value(s):.3g} ; n = {s['n']} ; "
      f"{'borne basse > + 5 % : diagnostic en fin de phase 0' if lo > l2.bande else 'borne basse sous + 5 % : vert, dette n° 21'}")
