r"""Porte 0 (ticket v2-realisme/L141), dette n° 3 : sauts de la ligne sans ballon et retournements en profondeur de la
dernière ligne (`scripts/sonde_hauteur_ligne.py`, identique entre `eeded09`, `b0d3924` et `df572f6`), lecture seule,
non-régression. Référence `b0d3924` (`L141-ref-ligne-100.json`) contre candidat `df572f6` (`L141-cand-ligne-100.json`),
graines 0 à 99, PC, appariés par graine (moyenne des taux par match : échelle propre, distincte des totaux imprimés par la sonde) ; rappel porte A (`eeded09`, `L121b-cand-ligne-100.json`). Hors moteur.
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L141-ligne.py"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from scripts.porte import paired, p_value
M = '.scratch/v2-realisme/mesures/'
load = lambda f: {m['match']: m for m in json.load(open(M + f, encoding='utf-8'))['matchs']}  # noqa: E731
A, R, C = load('L121b-cand-ligne-100.json'), load('L141-ref-ligne-100.json'), load('L141-cand-ligne-100.json')
francs = lambda m: 60 * sum(m['sauts francs'].values()) / m['temps sans ballon (s)']  # noqa: E731
flips = lambda m: 60 * m['retournements'] / m['temps dernière ligne (s)']  # noqa: E731
for name, f in (("sauts francs de plus de 2 m, par minute d'équipe sans ballon", francs),
                ("retournements en profondeur, dernière ligne, par joueur et par minute", flips)):
    for lab, ref in (("porte A eeded09", A), ("référence b0d3924", R)):
        r, c, s = paired({g: f(m) for g, m in ref.items()}, {g: f(m) for g, m in C.items()})
        print(f"{name} ; {lab} -> df572f6 : {r:.4g} -> {c:.4g} ({s['moyenne'] / r:+.1%}, IC ± "
              f"{(s['ic95'][1] - s['ic95'][0]) / 2 / r:.1%}) ; p = {p_value(s):.3g} ; n = {s['n']}")
