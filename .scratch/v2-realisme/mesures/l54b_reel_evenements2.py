"""L54b, repere 10 corrige (24/12/2026, avis de Fred, avant tout code de sonde) : ballons perdus dans le jeu courant et
recuperes par l'adversaire pres du but de l'equipe qui perd ; suite : tir adverse en 10 s. StatsBomb 2015/16, 1 517 matchs.
Perte : la derniere action balle au pied (passe, conduite, dribble, tir exclu) est a une equipe, la suivante a l'autre, sans
remise en jeu ni gardien entre les deux ; lieu : la premiere action de celle qui recupere. Le numero de possession de
StatsBomb ne convient pas : il fond une perte aussitot reprise dans la meme possession (2,1 par match seulement).
Controle : a 40 m ou moins, repere Opta du projet, 11,5 a 16,7 par match (scripts/mesure_recuperations.py).
Usage : .venv\\Scripts\\python.exe -I .scratch/v2-realisme/mesures/l54b_reel_evenements2.py"""
import zipfile, sys, json, collections, math
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
sys.stdout.reconfigure(encoding='utf-8')
Z = Path(__file__).resolve().parents[3] / 'data/externe/statsbomb/open-data-master.zip'; R = 'open-data-master/data/'
PIED = {'Pass', 'Carry', 'Dribble', 'Shot'}
REMISE = {'Corner', 'Free Kick', 'Throw-in', 'Goal Kick', 'Kick Off'}
LIMITES = (35, 40)
def T(e): h, m, s = e['timestamp'].split(':'); return int(h) * 3600 + int(m) * 60 + float(s)
def one(ids):
    z = zipfile.ZipFile(Z); rows = []
    for i in ids:
        E = [e for e in json.loads(z.read(R + f'events/{i}.json')) if e['type']['name'] in PIED and 'location' in e and e['period'] <= 4]
        C = collections.Counter()
        for k in range(1, len(E)):
            a, f = E[k - 1], E[k]; A, B = a['team']['id'], f['team']['id']
            if A == B or a['period'] != f['period'] or a['type']['name'] == 'Shot': continue
            if f['type']['name'] == 'Pass' and (f['pass'].get('type') or {}).get('name') in REMISE: continue
            if f['type']['name'] == 'Shot' and f['shot']['type']['name'] in ('Penalty', 'Free Kick', 'Corner'): continue
            if (f.get('position') or {}).get('name') == 'Goalkeeper': continue
            d = (120 - f['location'][0]) * 105 / 120; t = T(f); shot = False
            for e in E[k:k + 40]:
                if e['period'] != f['period'] or T(e) - t > 10: break
                if e['type']['name'] == 'Shot' and e['team']['id'] == B: shot = True
            for m in LIMITES:
                if d <= m: C[f'perte {m}'] += 1; C[f'perte {m} tir10'] += shot
        rows.append(dict(C))
    return rows
if __name__ == '__main__':
    z = zipfile.ZipFile(Z); J = lambda p: json.loads(z.read(R + p)); ids = []
    for c in J('competitions.json'):
        if c['season_name'] == '2015/2016' and c['competition_name'] in ('Ligue 1', 'Premier League', 'La Liga', 'Serie A'):
            ids += [m['match_id'] for m in J(f"matches/{c['competition_id']}/{c['season_id']}.json")]
    with ProcessPoolExecutor(18) as ex: rows = [r for x in ex.map(one, [ids[i::72] for i in range(72)]) for r in x]
    n = len(rows); print('matchs', n); s = lambda k: sum(r.get(k, 0) for r in rows)
    for k in ('perte 35', 'perte 40'): print(f"{k} : {s(k) / n:.2f} par match, tir adverse en 10 s {s(k + ' tir10') / s(k):.1%}")
