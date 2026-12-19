r"""Porte 1 (L142), contrôle des outils avant la série : graines 0 à 4 du moteur `df572f6` rejouées avec les scripts du
candidat (banc, sonde de trace, sonde de la ligne) ; valeurs des lignes de la table « 1 » de `scripts/porte.py`
comparées aux relevés de référence (mêmes graines), puis toutes les clés communes. Hors moteur, lecture seule.
Usage (racine) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L142-controle-g0-4.py"""
import json, os, sys
sys.path.insert(0, os.getcwd())
from scripts import porte
M = '.scratch/v2-realisme/mesures/'
load = lambda f: json.load(open(M + f, encoding='utf-8'))  # noqa: E731
pairs = {"banc-ref": ('L156-B-apres-100.json', 'L142-controle-df572f6-banc-g0-4.json'),
         "trace-ref": ('L156-B-trace-100.json', 'L142-controle-df572f6-trace-g0-4.json'),
         "ligne-ref": ('L141-cand-ligne-100.json', 'L142-controle-df572f6-ligne-g0-4.json')}
total = 0
for role, (ref_f, new_f) in pairs.items():
    ref, new = load(ref_f), load(new_f)
    lignes = [l for l in porte.PORTES["1"] if l.ref == role]
    diff = 0
    for l in lignes:
        a, b = porte.values(ref, l.extract), porte.values(new, l.extract)
        for g, v in b.items():
            if a.get(g) != v:
                diff += 1
                print('ÉCART', role, l.nom, g, a.get(g), v)
    if role == "banc-ref":
        common = [k for k in new['par match'] if k in ref['par match']]
        ra = {k: dict(zip(ref['matchs'], ref['par match'][k])) for k in common}
        other = sum(1 for k in common for g, v in zip(new['matchs'], new['par match'][k]) if ra[k].get(g) != v)
        extra = f" ; toutes clés communes ({len(common)}) : {other} valeur(s) différente(s)"
    else:
        ra = {m['match']: m for m in ref['matchs']}
        keys = [k for k in new['matchs'][0] if k in ra[0]]
        other = sum(1 for m in new['matchs'] for k in keys if ra[m['match']].get(k) != m[k])
        extra = f" ; toutes clés communes ({len(keys)}) : {other} valeur(s) différente(s)"
    print(f"{role} : {len(lignes)} lignes du contrat, graines {sorted(porte.values(new, lignes[0].extract))} : {diff} écart(s){extra}")
    total += diff
print(f"Total des écarts sur les lignes du contrat : {total}")
