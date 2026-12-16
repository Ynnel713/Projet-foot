r"""Porte 0 (L141), contrôle avant la série : graines 0 à 4 du moteur b0d3924 rejouées (scripts du candidat incompatibles : crochet `long_touch_velocity` du L151 absent de b0d3924 ; scripts de b0d3924, diff des scripts relu : aucune clé de la porte touchée) ;
clés du banc lues par la porte comparées à L133-apres-100.json (mêmes graines). Hors moteur, lecture seule.
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L141-controle-g0-4.py"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from scripts import porte
M = '.scratch/v2-realisme/mesures/'
ref = json.load(open(M + 'L133-apres-100.json', encoding='utf-8'))
new = json.load(open(M + 'L141-controle-b0d3924-g0-4.json', encoding='utf-8'))
keys = sorted({l.extract for l in porte.PORTES["0"] if isinstance(l.extract, str) and l.ref.startswith("banc")})
diff = 0
for k in keys:
    a = dict(zip(ref['matchs'], ref['par match'][k])); b = dict(zip(new['matchs'], new['par match'][k]))
    for g in b:
        if a.get(g) != b[g]:
            diff += 1; print('DIFF', k, g, a.get(g), b[g])
print(f"{len(keys)} clés du banc lues par la porte, graines {sorted(new['matchs'])} : {diff} écart(s)")
allk = [k for k in new['par match'] if k in ref['par match']]
d2 = sum(1 for k in allk for g, v in zip(new['matchs'], new['par match'][k]) if dict(zip(ref['matchs'], ref['par match'][k])).get(g) != v)
print(f"toutes clés communes ({len(allk)}) : {d2} valeur(s) différente(s)")
