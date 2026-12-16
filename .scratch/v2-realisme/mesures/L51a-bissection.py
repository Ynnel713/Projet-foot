r"""Diagnostic du ticket v2-realisme/L51a, Q2 (contrat DEC-060) : retournements en profondeur de la dernière ligne, par
joueur et par minute de dernière ligne, sur les graines 0 à 19 (PC, `scripts/sonde_hauteur_ligne.py`, identique sur les
trois révisions) : `eeded09` (porte A, `L121b-cand-ligne-100.json`), `a8f0f34` (+ `L128`, `L51a-a8f0f34-ligne-20.json`),
`b0d3924` (+ `L133`, `L141-ref-ligne-100.json`). Commit retenu si son saut est d'au moins 1,0. Appariés par graine.
Hors moteur. Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L51a-bissection.py"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from scripts.porte import paired, p_value
M = '.scratch/v2-realisme/mesures/'
load = lambda f: {m['match']: m for m in json.load(open(M + f, encoding='utf-8'))['matchs'] if m['match'] < 20}  # noqa: E731
flips = lambda m: 60 * m['retournements'] / m['temps dernière ligne (s)']  # noqa: E731
revs = [('eeded09 (porte A)', load('L121b-cand-ligne-100.json')), ('a8f0f34 (+ L128)', load('L51a-a8f0f34-ligne-20.json')),
        ('b0d3924 (+ L133)', load('L141-ref-ligne-100.json'))]
for (la, a), (lb, b) in zip(revs, revs[1:]):
    r, c, s = paired({g: flips(m) for g, m in a.items()}, {g: flips(m) for g, m in b.items()})
    print(f"{la} -> {lb} : {r:.3f} -> {c:.3f} ; saut {s['moyenne']:+.3f} [{s['ic95'][0]:+.3f} ; {s['ic95'][1]:+.3f}] ; "
          f"p = {p_value(s):.3g} ; n = {s['n']} ; {'retenu (>= 1,0)' if s['moyenne'] >= 1.0 else 'non retenu'}")
same = sum(revs[0][1][g]['empreinte'] == revs[1][1][g]['empreinte'] for g in revs[1][1])
print(f"empreintes identiques eeded09 / a8f0f34 : {same}/20 (attendu : différentes, le L128 change le jeu)")
