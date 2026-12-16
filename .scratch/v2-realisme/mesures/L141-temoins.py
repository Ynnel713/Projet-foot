r"""Porte 0 (L141), critère 5 : témoins de la règle 4 (buts, tirs, face-à-face), lecture seule, sans verdict.
Référence par défaut : L133-apres-100.json (moteur b0d3924) ; candidat : L156-B-apres-100.json (df572f6) ; graines 0 à 99,
PC ; appariés par graine (`scripts.porte`). Hors moteur. Usage (racine) :
.venv\Scripts\python.exe .scratch\v2-realisme\mesures\L141-temoins.py"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from scripts.porte import paired, p_value, values
M = '.scratch/v2-realisme/mesures/'
ref, cand = (json.load(open(M + f, encoding='utf-8')) for f in ('L133-apres-100.json', 'L156-B-apres-100.json'))
for k in ('buts par match', 'tirs par équipe', 'face-à-face : tirs par match', 'gardien : face-à-face par match'):
    r, c, s = paired(values(ref, k), values(cand, k))
    print(f"{k} : référence {r:.4g} ; candidat {c:.4g} ; écart {s['moyenne']:+.4g} ± "
          f"{(s['ic95'][1] - s['ic95'][0]) / 2:.2g} ({s['moyenne'] / r:+.1%}) ; p = {p_value(s):.3g} ; n = {s['n']}")
v = [x for x in cand['par match']['gardien : en face-à-face (part du temps)'] if x is not None]
print(f"gardien : en face-à-face (part du temps), candidat seul (compteur du L153, absent de la référence) : "
      f"{sum(v) / len(v):.4%} ; n = {len(v)}")
