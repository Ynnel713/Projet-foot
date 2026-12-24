r"""Porte 2 (`v2-realisme/L54a`), rejeu sur les graines 100 à 199 des lignes rouges ou en alerte sur 0 à 99. Règle écrite
avant la lecture (contrat, `docs/agents/portes.md`) : chaque ligne seule à 95 %, rouge confirmé si significatif et hors de
sa bande (ou de son seuil absolu) dans le mauvais sens ; 200 graines en contexte. Lecture de relevés seulement.
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L54a-rejeu.py "14." "15. Course ... DC " [role=relevé]
(`role=relevé` : relevé des graines 100 à 199 d'une sonde, par exemple trace-ref=... trace-cand=... ; `A:role=relevé` :
relevé des graines 0 à 99 d'un autre candidat, ajouté pour le rejeu de la porte du 24/12/2026)"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from scripts.porte import PORTES, paired, p_value, values, wrong_side
M = '.scratch/v2-realisme/mesures/'
load = lambda f: json.load(open(f if os.path.exists(f) else M + f, encoding='utf-8'))  # noqa: E731
A = {"banc-ref": "L142-cand-banc-100.json", "banc-l188": "L188-apres-100.json", "banc-cand": "L57b-apres2-100.json",
     "ligne-ref": "L142-cand-ligne-100.json", "ligne-cand": "L54a-cand-ligne-100.json",
     "trace-ref": "L142-cand-trace-100.json", "trace-cand": "L54a-cand-trace-100.json",
     "suivi-ref": "L142-cand-suivi-100.json", "suivi-cand": "L54a-cand-suivi-100.json",
     "bloc-ref": "L142-cand-bloc-100.json", "bloc-cand": "L54a-cand-bloc-100.json",
     "alignement-ref": "L54a-ref-alignement-100.json", "alignement-cand": "L54a-cand-alignement-100.json"}
B = {"banc-ref": "L142-cand-banc-g100-199.json", "banc-l188": "L188-apres-rejeu-100-199.json",
     "banc-cand": "L57b-apres2-g100-199.json"}
names = [a for a in sys.argv[1:] if "=" not in a]
A.update(a[2:].split("=", 1) for a in sys.argv[1:] if a.startswith("A:"))
B.update(a.split("=", 1) for a in sys.argv[1:] if "=" in a and not a.startswith("A:"))
docs = {}


def doc(f):
    if f not in docs:
        docs[f] = load(f)
    return docs[f]


for l in PORTES["2"]:
    if not l.nom.startswith(tuple(names)) or (l.info and "(info" not in " ".join(names)):
        continue
    rb, cb = values(doc(B[l.ref]), l.extract), values(doc(B[l.cand]), l.extract)
    r, c, s = paired(rb, cb)
    p = p_value(s)
    verdict = "ROUGE confirmé" if p < 0.05 and wrong_side(l, r, s['moyenne']) else "non confirmé"
    print(f"{l.nom}\n  graines 100 à 199 : référence {r:.4g} ; candidat {c:.4g} ; écart {s['moyenne']:+.4g} ± "
          f"{(s['ic95'][1] - s['ic95'][0]) / 2:.2g} ({s['moyenne'] / r:+.1%}) ; p = {p:.3g} ; n = {s['n']} ; {verdict}")
    ra, ca = values(doc(A[l.ref]), l.extract), values(doc(A[l.cand]), l.extract)
    r2, c2, s2 = paired({**ra, **rb}, {**ca, **cb})
    print(f"  contexte, graines 0 à 199 : {r2:.4g} -> {c2:.4g} ({s2['moyenne'] / r2:+.1%} [{s2['ic95'][0] / r2:+.1%} ; "
          f"{s2['ic95'][1] / r2:+.1%}]) ; p = {p_value(s2):.3g} ; n = {s2['n']}")
