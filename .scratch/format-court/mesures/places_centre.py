"""Qui est où au moment d'un centre : surface, abords, soutien, couverture, côté opposé. python places_centre.py reel | moteur N [réglages]
Centre : passe partie d'un couloir ou du bord (plus de 14 m de l'axe), à 35 m ou moins de la ligne, vers la surface hors de la zone du centreur."""
import sys,os,json,glob,csv,math,random,bisect; sys.path[:0]=[os.getcwd(),os.getcwd()+'/src']
from collections import Counter,defaultdict
ZONES=('premier poteau','axe du but','second poteau','point de penalty','abords (16-25 m)','soutien côté ballon','côté opposé haut','milieu en retrait','couverture')
def zone(x,y):  # x : vers le but adverse (105) ; y : écart à l'axe, positif du côté du centre
    d=105-x
    if d<=16.5 and abs(y)<=20.2: return 'premier poteau' if d<=9 and y>3.66 else 'second poteau' if d<=11 and y<-3.66 else 'axe du but' if d<=9 else 'point de penalty'
    if d<=27 and abs(y)<=20.2: return 'abords (16-25 m)'
    if d<=45 and y>14: return 'soutien côté ballon'
    if d<=40 and y<-20.2: return 'côté opposé haut'
    return 'milieu en retrait' if d<=52 else 'couverture'
def compte(r,at,op,poste):
    for n,(x,y) in at.items():
        z=zone(x,y); r[z]+=1; r[poste.get(n,'?')+' : '+z]+=1; r['p '+poste.get(n,'?')]+=1
    r['dans la surface']+=sum(105-x<=16.5 and abs(y)<=20.2 for x,y in at.values()); r['défenseurs dans la surface']+=sum(105-x<=16.5 and abs(y)<=20.2 for x,y in op.values()); r['n']+=1
def reel(f):
    d=f.rsplit('/',1)[0]; m=os.path.basename(d); J=json.load(open(f'{d}/{m}_match.json')); eq={p['id']:p['team_id'] for p in J['players']}; P={p['id']:p['player_role']['acronym'] for p in J['players']}
    R=[x for x in csv.DictReader(open(f,encoding='utf-8')) if x['event_type']=='player_possession' and x['end_type']=='pass' and x['x_end'] and x['player_targeted_x_pass']]; C=[]
    for x in R:
        a,b=float(x['x_end'])+52.5,float(x['y_end']); u,v=float(x['player_targeted_x_pass'])+52.5,float(x['player_targeted_y_pass'])
        if a>=70 and abs(b)>14 and u>88.5 and abs(v)<20.2 and not(a>88.5 and abs(b)<20.2): C.append((int(x['frame_end']),int(x['player_id']),a,b))
    W={c[0]:c for c in C}; r=Counter(); Q=dict(GK='G',LCB='DC',RCB='DC',CB='DC',LB='lat',RB='lat',LWB='lat',RWB='lat',LW='ail',RW='ail',CF='BU',LF='ail',RF='ail',AM='MOC',DM='MDC',LDM='MDC',RDM='MDC',LM='ail',RM='ail',LCM='MC',RCM='MC',CM='MC')
    for l in open(f'{d}/{m}_tracking_extrapolated.jsonl'):
        q=json.loads(l)
        if q['frame'] not in W: continue
        _,h,a,b=W[q['frame']]; pos={p['player_id']:(p['x'],p['y']) for p in q['player_data']}
        if h not in pos: continue
        s=1 if abs(pos[h][0]*1+52.5-a)<abs(-pos[h][0]+52.5-a) else -1; c=1 if b*1>0 else -1; T=lambda t:(s*t[0]+52.5,c*s*t[1])
        at={k:T(v) for k,v in pos.items() if eq.get(k)==eq[h] and k!=h and P.get(k)!='GK'}; op={k:T(v) for k,v in pos.items() if eq.get(k)!=eq[h] and P.get(k)!='GK'}
        po={k:Q.get(P[k],P[k]) for k in at}
        for k in at:
            if po[k]=='lat': po[k]='latéral côté ballon' if at[k][1]>0 else 'latéral opposé'
            if po[k]=='ail': po[k]='ailier côté ballon' if at[k][1]>0 else 'ailier opposé'
        compte(r,at,op,po); r['centreur '+Q.get(P[h],P[h])]+=1
    return r
def moteur(a):
    k,*reg=a; import scripts.processus,importlib
    from ligue1sim.clubs import load_clubs; from ligue1sim.season import CLUBS_PATH
    from v2engine import match
    for z in reg: m,v=z.split('='); q,n=m.split('.'); o=importlib.import_module('v2engine.'+q); assert hasattr(o,n); setattr(o,n,float(v))
    c=load_clubs(CLUBS_PATH,'Ligue 1'); random.seed(20260923+k); t=match.simulate_match(c[(2*k)%len(c)],c[(2*k+1)%len(c)],record_every=2); M=[x.minute for x in t.ticks]; r=Counter(); Q=dict(LB='lat',RB='lat',LWB='lat',RWB='lat',AG='ail',AD='ail',ATT='BU',SA='MOC')
    for e in t.events:
        if e.kind!='passe' or e.detail!='centre': continue
        x=t.ticks[max(0,bisect.bisect_left(M,e.minute)-1)]; h=next((p for p in x.players if p.name==e.player),None)
        if h is None or x.ball.dead: continue
        s=1 if h.team=='home' else -1; c_=1 if s*(h.position.y-34)>0 else -1; T=lambda p:((p.position.x if s>0 else 105-p.position.x),c_*s*(p.position.y-34))
        at={p.name:T(p) for p in x.players if p.team==h.team and p is not h and p.poste!='GK'}; op={p.name:T(p) for p in x.players if p.team!=h.team and p.poste!='GK'}; po={p.name:Q.get(p.poste,p.poste) for p in x.players}
        for n in at:
            if po[n]=='lat': po[n]='latéral côté ballon' if at[n][1]>0 else 'latéral opposé'
            if po[n]=='ail': po[n]='ailier côté ballon' if at[n][1]>0 else 'ailier opposé'
        compte(r,at,op,po); r['centreur '+Q.get(h.poste,h.poste)]+=1
    return r
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    T=Counter()
    with ProcessPoolExecutor(4,max_tasks_per_child=1) as e:
        for r in (e.map(reel,sorted(glob.glob('/home/user/Projet-foot/data/externe/skillcorner/*/*dynamic_events.csv'))) if sys.argv[1]=='reel' else e.map(moteur,[(k,*sys.argv[3:]) for k in range(int(sys.argv[2]))])): T.update(r)
    n=T['n']; print(sys.argv[1],n,'centres ; partenaires dans la surface',round(T['dans la surface']/n,2),', défenseurs',round(T['défenseurs dans la surface']/n,2)); print('  par zone :',', '.join(f'{z} {T[z]/n:.2f}' for z in ZONES)); print('  centreur :',{k[9:]:f'{v/n:.0%}' for k,v in T.most_common() if k.startswith('centreur')})
    for p in ('BU','ailier côté ballon','ailier opposé','MOC','MC','MDC','latéral côté ballon','latéral opposé','DC'):
        m=T['p '+p]
        if m: print(f'  {p} ({m}) :',', '.join(f'{z} {T[p+" : "+z]/m:.0%}' for z in sorted(ZONES,key=lambda z:-T[p+' : '+z])[:5]))
