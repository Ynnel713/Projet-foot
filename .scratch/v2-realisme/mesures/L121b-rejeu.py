r"""Porte A, rejeu sur les graines 100 à 199 (ticket v2-realisme/L121b ; contrat : docs/agents/portes.md). Hors moteur :
lecture des relevés JSON seulement, tests appariés par graine (`scripts.porte`).

Usage (racine du dépôt) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L121b-rejeu.py"""
import json
import os
import sys

sys.path.insert(0, os.getcwd())
from scripts.porte import paired, p_value, values  # noqa: E402

M = '.scratch/v2-realisme/mesures/'


def load(f):
    with open(M + f, encoding='utf-8') as h:
        return json.load(h)


def row(name, ref, cand, key):
    r, c, s = paired(values(ref, key), values(cand, key))
    print(f"{name} : référence {r:.4g} ; candidat {c:.4g} ; écart {s['moyenne']:+.4g} ± "
          f"{(s['ic95'][1] - s['ic95'][0]) / 2:.2g} ({s['moyenne'] / r:+.1%}) ; p = {p_value(s):.3g} ; n = {s['n']}")


def share(m, q=None):
    u = m.get("replacements urgents", {})
    ks = [k.split('|')[0] for k in u if k.endswith('|décisions') and (q is None or k.startswith(q + '|'))]
    d = sum(u[f"{k}|décisions"] for k in ks)
    return sum(u.get(f"{k}|urgentes", 0) for k in ks) / d if d else None


main, av, ca = load('L121b-50b077c-banc-g100-199.json'), load('L121b-16bdc2d-banc-g100-199.json'), \
    load('L121b-cand-banc-g100-199.json')
print("Porte A, rejeu sur les graines 100 à 199 (PC), banc ; commande : ce script, relevés L121b-*-g100-199.json\n")
print("== Ligne rouge sur 0-99 : course au-dessus de 19,8 km/h des DC, main 50b077c -> eeded09")
row("DC (m par joueur)", main, ca, 'distance au-dessus de 19,8 km/h par joueur (m) : DC')
print("\n== Écarts du L105, 16bdc2d -> eeded09 (critères déclarés, chacun à 95 %)")
for k in ('gardien : face-à-face par match', 'attaque de la surface, rôle qui suit : repli (part)',
          'rendement par tranche de 15 min : 90 et plus : hauteur du bloc sans ballon (m)',
          'joueur libre, Vision 65 et plus, gardien : passes de plus de 30 m (part des passes)',
          'rendement par tranche de 15 min : Stamina 0-40 : 0-15 : contrôles ratés pour 100 passes visées'):
    row(k, av, ca, k)
print("\n== Contexte, 16bdc2d -> eeded09")
for k in ('face-à-face : tirs par match', 'buts par match', 'distance au-dessus de 19,8 km/h par joueur (m) : DC'):
    row(k, av, ca, k)
print("\n== Part du temps de décision en replacement sans ballon jugé urgent (sonde du bloc), 16bdc2d -> eeded09")
ba, bc = load('L121b-16bdc2d-bloc-g100-199.json'), load('L121b-cand-bloc-g100-199.json')
row("tous postes", ba, bc, lambda m: share(m))
row("DC", ba, bc, lambda m: share(m, 'DC'))
row("figés par match (tous postes)", ba, bc, lambda m: sum(m['figés'].values()))
row("figés par match (DC)", ba, bc, lambda m: sum(v for k, v in m['figés'].items() if k.startswith('DC|')))
