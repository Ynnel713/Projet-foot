"""L54b : reperes reels des evenements defensifs (24/12/2026, avant tout code de sonde), StatsBomb, donnees ouvertes,
Ligue 1, Premier League, Liga et Serie A 2015/16 (1 517 matchs), lues dans larchive ; distances ramenees a 105 x 68 m.
Usage : .venv\\Scripts\\python.exe -I .scratch/v2-realisme/mesures/l54b_reel_evenements.py"""
import zipfile,sys,json,collections,math,time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path; sys.stdout.reconfigure(encoding='utf-8'); Z=Path(__file__).resolve().parents[3]/'data/externe/statsbomb/open-data-master.zip';R='open-data-master/data/'
SP={'From Corner':'corner','From Free Kick':'coup franc','From Throw In':'touche','From Goal Kick':'sortie de but','From Keeper':'gardien','From Kick Off':'engagement','From Counter':'contre','Regular Play':'jeu','Other':'autre'}
DEF={'Right Back','Left Back','Right Center Back','Left Center Back','Center Back','Right Wing Back','Left Wing Back'}
def T(e): h,m,s=e['timestamp'].split(':'); return int(h)*3600+int(m)*60+float(s)
def one(ids):
    z=zipfile.ZipFile(Z);C=collections.Counter()
    for i in ids:
        E=json.loads(z.read(R+f'events/{i}.json'));C['m']+=1
        for k,e in enumerate(E):
            t=e['type']['name']; x=e.get('location',[None])[0]
            if t=='Foul Committed' and x is not None:
                y=e['location'][1]; C['faute']+=1
                own=x*105/120
                C['faute '+('surface' if own<=16.5 and abs(y-40)*68/80<=20.16 else '0-35' if own<=35 else '35-70' if own<=70 else '70-105')]+=1
                c=(e.get('foul_committed') or {}).get('card')
                if c: C['carton '+c['name']]+=1
            if t=='Bad Behaviour' and (e.get('bad_behaviour') or {}).get('card'): C['carton autre '+e['bad_behaviour']['card']['name']]+=1
            if t=='Offside': C['hj ev']+=1
            if t=='Pass':
                o=(e['pass'].get('outcome') or {}).get('name')
                if o=='Pass Offside': C['hj passe']+=1
                if e.get('position',{}).get('name') in DEF and e['pass'].get('type',{}).get('name') not in('Corner','Free Kick','Throw-in','Goal Kick','Kick Off') and o not in('Unknown','Injury Clearance'):
                    C['passe def']+=1; C['passe def ok']+=o is None
                    if x*105/120<=35: C['passe def tiers']+=1; C['passe def tiers ok']+=o is None
            if t=='Shot' and e['shot']['outcome']['name']=='Goal' and e['period']<=4:
                C['but']+=1
                kind=e['shot']['type']['name']; p=e['possession']; 
                st=next(a for a in E if a['possession']==p and a['period']==e['period'])
                dt=T(e)-T(st); pp=SP.get(e['play_pattern']['name'],e['play_pattern']['name'])
                if kind=='Penalty': o='penalty'
                elif kind=='Free Kick': o='coup franc direct'
                elif pp in('corner','coup franc') and dt<=15: o='cpa <=15'
                elif pp in('corner','coup franc','touche','sortie de but','engagement','gardien','autre'): o='apres '+pp+(' <=15' if dt<=15 else ' >15')
                else: o='recuperation <=15' if dt<=15 else 'recuperation >15'
                C['but '+o]+=1
        # pertes dans son tiers : possession qui change, dernier evenement d'equipe
        prev=None
        for k,e in enumerate(E):
            if e['type']['name'] in('Pass','Dispossessed','Miscontrol','Dribble') and 'location' in e and e['team']['id']==e['possession_team']['id'] and e['location'][0]*105/120<=35:
                t=e['type']['name']; lost=t in('Dispossessed','Miscontrol') or (t=='Pass' and (e['pass'].get('outcome') or {}).get('name') in('Incomplete',)) or (t=='Dribble' and e['dribble']['outcome']['name']=='Incomplete')
                if not lost: continue
                nx=next((a for a in E[k+1:k+12] if a['possession']!=e['possession']),None)
                if nx is None or nx['possession_team']['id']==e['team']['id'] or nx['play_pattern']['name'] in('From Throw In',): continue
                C['perte tiers']+=1; t0=T(e)
                C['perte tiers tir10']+=any(a['type']['name']=='Shot' and a['team']['id']!=e['team']['id'] and a['period']==e['period'] and 0<=T(a)-t0<=10 for a in E[k+1:k+60])
    return C
if __name__=='__main__':
    t=time.time();z=zipfile.ZipFile(Z);J=lambda p:json.loads(z.read(R+p));ids=[]
    for c in J('competitions.json'):
        if c['season_name']=='2015/2016' and c['competition_name'] in('Ligue 1','Premier League','La Liga','Serie A'): ids+=[m['match_id'] for m in J(f"matches/{c['competition_id']}/{c['season_id']}.json")]
    C=collections.Counter()
    with ProcessPoolExecutor(18) as ex:
        for c in ex.map(one,[ids[i::72] for i in range(72)]): C+=c
    n=C['m'];print('matchs',n)
    for k,v in sorted(C.items()): print(f'{k:32s} {v:8d} {v/n:8.3f}/match')
    print('passes def reussies',C['passe def ok']/C['passe def'],'dans son tiers',C['passe def tiers ok']/C['passe def tiers'],'tir 10s',C['perte tiers tir10']/C['perte tiers'],'min',(time.time()-t)/60)
