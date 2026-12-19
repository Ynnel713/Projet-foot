r"""Porte 1 (ticket v2-realisme/L142), rejeu sur les graines 100 à 199 des lignes rouges ou en alerte sur 0 à 99
(`L142-porte-1.log`) : 12 (buts sur second ballon, alerte), 13 (ballons libres disputés), 15 DC et 15 MDC (course au-dessus
de 19,8 km/h), règle commune de `docs/agents/portes.md`. Règle écrite avant la lecture des relevés (précédent de la porte 0,
`L141-rejeu.py`) : chaque ligne testée seule à 95 %, rouge confirmé si significatif et hors de sa bande (ou de son seuil
absolu) dans le mauvais sens ; sinon non confirmé. Les 200 graines (0 à 199) sont rapportées en contexte.
Référence : moteur `df572f6` (copie `C:\simulafoot-series\L142-ref`, scripts du candidat) ; candidat : moteur du `L163`
(`236986c`) ; banc ; PC, 18 processus. Hors moteur, lecture des relevés seulement. Usage (racine) :
.venv\Scripts\python.exe .scratch\v2-realisme\mesures\L142-rejeu.py"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from scripts.porte import PORTES, paired, p_value, values, wrong_side
M = '.scratch/v2-realisme/mesures/'
load = lambda f: json.load(open(M + f, encoding='utf-8'))  # noqa: E731
ref, cand = load('L142-ref-banc-g100-199.json'), load('L142-cand-banc-g100-199.json')
ref0, cand0 = load('L156-B-apres-100.json'), load('L142-cand-banc-100.json')
REJOUEES = ("12.", "13.", "15. Course au-dessus de 19,8 km/h, DC ", "15. Course au-dessus de 19,8 km/h, MDC ")
for l in PORTES["1"]:
    if l.info or not l.nom.startswith(REJOUEES):
        continue
    r, c, s = paired(values(ref, l.extract), values(cand, l.extract))
    p = p_value(s)
    verdict = "ROUGE confirmé" if p < 0.05 and wrong_side(l, r, s['moyenne']) else "non confirmé"
    print(f"{l.nom}\n  graines 100 à 199 : référence {r:.4g} ; candidat {c:.4g} ; écart {s['moyenne']:+.4g} ± "
          f"{(s['ic95'][1] - s['ic95'][0]) / 2:.2g} ({s['moyenne'] / r:+.1%}) ; p = {p:.3g} ; n = {s['n']} ; {verdict}")
    rv, cv = values(ref0, l.extract), values(cand0, l.extract)
    rv.update(values(ref, l.extract)); cv.update(values(cand, l.extract))
    r2, c2, s2 = paired(rv, cv)
    print(f"  contexte, graines 0 à 199 : écart {s2['moyenne']:+.4g} [{s2['ic95'][0] / r2:+.1%} ; {s2['ic95'][1] / r2:+.1%}] "
          f"({s2['moyenne'] / r2:+.1%}) ; p = {p_value(s2):.3g} ; n = {s2['n']}")
