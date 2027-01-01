"""Profondeur du gardien (m devant sa ligne) à la frappe, selon la distance du tireur ; et vrais gardiens balle au pied. 20 matchs SkillCorner."""
import json,glob,math,csv,statistics as st
R=[];G=[];PERTE=[]
for f in sorted(glob.glob('/home/user/Projet-foot/data/externe/skillcorner/*/*tracking_extrapolated.jsonl')):
    J=json.load(open(f.replace('tracking_extrapolated.jsonl','match.json'))); gk={p['id'] for p in J['players'] if p['player_role']['acronym']=='GK'}
    F={}
    for l in open(f):
        q=json.loads(l); b=q.get('ball_data') or {}
        if b.get('x') is not None: F[q['frame']]=(b['x'],b['y'],{p['player_id']:(p['x'],p['y']) for p in q['player_data']})
    for e in csv.DictReader(open(f.replace('tracking_extrapolated.jsonl','dynamic_events.csv'))):
        if e['event_type']!='player_possession': continue
        b=F.get(int(e['frame_end'])); a=F.get(int(e['frame_start']))
        if b is None: continue
        if e['end_type']=='shot':
            s=1 if b[0]>0 else -1; K=[p for k,p in b[2].items() if k in gk and p[0]*s>20]
            if K:
                k=max(K,key=lambda p:p[0]*s)
                t=lambda p:(p[0]*s-b[0]*s)/max(.1,52.5-b[0]*s)  # seul : aucun défenseur à 3,5 m ni dans le triangle ballon-poteaux
                eq={p['id']:p['team_id'] for p in J['players']}; moi=eq.get(int(e['player_id'])); O=[p for q,p in b[2].items() if q not in gk and eq.get(q)!=moi]
                seul=not any(math.dist(p,b[:2])<3.5 or 0<t(p)<1 and abs(p[1]-b[1]*(1-t(p)))<3.66*t(p)+.5 for p in O)
                if K: R.append((math.dist(b[:2],(52.5*s,0)),52.5-k[0]*s,seul))
        if a and int(e['player_id']) in gk and int(e['player_id']) in a[2] and int(e['player_id']) in b[2]:
            p0,p1=a[2][int(e['player_id'])],b[2][int(e['player_id'])]; s=1 if p0[0]>0 else -1
            adv=min((math.dist(p1,p) for k,p in b[2].items() if k!=int(e['player_id']) and p[0]*s<p1[0]*s),default=99)
            G.append((52.5-p0[0]*s,52.5-p1[0]*s,(int(e['frame_end'])-int(e['frame_start']))/10,e['end_type']))
q=lambda v:f'{len(v)}, médiane {st.median(v):.1f}, quarts {st.quantiles(v,n=4)[0]:.1f} et {st.quantiles(v,n=4)[2]:.1f}'
if __name__=='__main__':
    for f in glob.glob('/home/user/Projet-foot/data/externe/skillcorner/*/*dynamic_events.csv'):
        J=json.load(open(f.replace('dynamic_events.csv','match.json'))); gk={str(p['id']) for p in J['players'] if p['player_role']['acronym']=='GK'}; E=[r for r in csv.DictReader(open(f)) if r['event_type']=='player_possession']
        PERTE+=[a['team_id']!=b['team_id'] for a,b in zip(E,E[1:]) if a['player_id'] in gk and a['period']==b['period']]
    print(f'ballons du gardien repris par l adversaire : {sum(PERTE)/len(PERTE):.1%} de {len(PERTE)}, soit {sum(PERTE)/20*28.8/90:.1f} par match court')
    for a,b in((0,8),(8,12),(12,16),(16,20),(20,25),(25,31)): print(f'frappe à {a}-{b} m : gardien à',q([p for d,p,_ in R if a<=d<b]),'m de sa ligne')
    for a,b in((0,10),(10,16),(16,31)): print(f'tireur seul, frappe à {a}-{b} m : gardien à',q([p for d,p,z in R if a<=d<b and z]),'m de sa ligne')
    print('gardien, ballon reçu au pied ou à la main :',q([g[0] for g in G]),'m ; lâché à',q([g[1] for g in G]),'m ; avance',q([g[1]-g[0] for g in G]),'; tenu',q([g[2] for g in G]),'s ; par match',len(G)/20)
    D=[g for g in G if g[1]>16.5]; print('lâché hors de sa surface (16,5 m) :',len(D)/20,'par match ; plus loin que 20 m',sum(g[1]>20 for g in G)/20,'; 25 m',sum(g[1]>25 for g in G)/20,'; avance de 8 m et plus',sum(g[1]-g[0]>=8 for g in G)/20)
