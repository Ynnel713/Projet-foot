"""Passes : part en l'air, longueur, sens, réussite, par tiers. python passes_hautes.py reel | jouer DEBUT N DOSSIER [réglages] | lire DOSSIER...
Une ligne par passe : (en l'air, longueur, avance vers le but, x de départ vers le but, réussie, sorte)."""
import sys,os,csv,glob,json,math,random,statistics as st
from collections import Counter
sys.path[:0]=[os.getcwd(),os.getcwd()+'/src',os.path.dirname(os.path.abspath(__file__))]
def reel():
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as e: return list(e.map(match_reel,sorted(glob.glob('/home/user/Projet-foot/data/externe/skillcorner/*/*dynamic_events.csv'))))
def match_reel(f):
    R=[r for r in csv.DictReader(open(f,encoding='utf-8')) if r['event_type']=='player_possession']; R.sort(key=lambda r:int(r['frame_start'])); Z={}; L=[]
    for l in open(glob.glob(f.rsplit('/',1)[0]+'/*tracking_extrapolated.jsonl')[0]):
        q=json.loads(l); b=q.get('ball_data') or {}
        if b.get('z') is not None: Z[q['frame']]=b['z']
    for r,n in zip(R,R[1:]):
        if r['end_type']!='pass' or r['pass_outcome'] not in ('successful','unsuccessful'): continue
        z=[Z[k] for k in range(int(r['frame_end']),min(int(r['frame_end'])+60,int(n['frame_start']))+1) if k in Z]
        if not z or not r['x_end']: continue
        try: dx,dy=float(r['player_targeted_x_pass'])-float(r['x_end']),float(r['player_targeted_y_pass'])-float(r['y_end'])
        except ValueError: dx=dy=None
        L.append((max(z)>1.8,None if dx is None else math.hypot(dx,dy),dx,float(r['x_end'])+52.5,r['pass_outcome']=='successful','notée haute' if r['high_pass']=='True' else 'notée au sol' if r['high_pass'] else 'non notée'))
    return L
def un(a):
    k,*reg=a; import scripts.processus,importlib
    from ligue1sim.clubs import load_clubs
    from ligue1sim.season import CLUBS_PATH
    from v2engine import match
    from v2engine import decision as D_
    for r in reg:
        m,v=r.split('=',1)
        if m=='envie': D_._TRANSITION_WEIGHTS[None]=(float(v),1/float(v)); continue
        q,n=m.split('.'); z=importlib.import_module('v2engine.'+q); assert hasattr(z,n); setattr(z,n,float(v))
    c=load_clubs(CLUBS_PATH,'Ligue 1'); random.seed(20260923+k); t=match.simulate_match(c[(2*k)%len(c)],c[(2*k+1)%len(c)],record_every=2); dt=t.tick_seconds; L=[]
    P=[(i,x) for i,x in enumerate(t.ticks)]; h=None; j=0
    from v2engine import trace
    s=lambda e,q:(q.x,q.y) if e=='home' else (105-q.x,68-q.y)
    ev=[d for d in t.decisions if d.action=='pass']
    for d in ev:
        i=min(range(max(0,int(d.minute*60/dt)-3),min(len(t.ticks),int(d.minute*60/dt)+4)),key=lambda i:abs(t.ticks[i].minute-d.minute)) if t.ticks else 0
        x=t.ticks[i]; a=next((p for p in x.players if p.name==d.player),None)
        if a is None: continue
        b=None; top=0.
        for y in t.ticks[i+1:i+int(9/dt)]:
            top=max(top,getattr(y.ball,'z',0) or 0)
            if y.ball.dead: break
            if y.ball.holder and y.ball.holder!=d.player: b=next((p for p in y.players if p.name==y.ball.holder),None); break
        if b is None: L.append((top>1.8,None,None,s(a.team,a.position)[0],False,'lobee' if d.lofted else 'sol')); continue
        u,v=s(a.team,a.position),s(a.team,b.position); L.append((top>1.8,math.dist(u,v),v[0]-u[0],u[0],b.team==a.team,'lobee' if d.lofted else 'sol'))
    L.append(('degagements',sum(d.action=='clearance' for d in t.decisions))); return L
def dire(nom,O):
    D=[p[1] for L in O for p in L if p[0]=='degagements']; O=[[p for p in L if p[0]!='degagements'] for L in O]
    if D: print(nom,'dégagements par match',round(sum(D)/len(D),1))
    T=[p for L in O for p in L]; H=[p for p in T if p[0]]; n=len(O); r=lambda L:f"{sum(p[4] for p in L)/max(1,len(L)):.0%}"
    print(f"{nom} : {len(O)} matchs, {len(T)/n:.0f} passes par match, en l'air {len(H)/len(T):.1%} ({r(H)} réussies), au sol {r([p for p in T if not p[0]])} ; sens avant/côté/arrière (5 m) {' '.join(f'{sum(1 for p in T if p[2] is not None and c(p[2]))/max(1,sum(p[2] is not None for p in T)):.0%}' for c in (lambda v:v>5,lambda v:abs(v)<=5,lambda v:v<-5))}")
    for z,a,b in(('1er tiers',-9,35),('milieu',35,70),('dernier tiers',70,120)):
        Z=[p for p in T if a<=p[3]<b]; h=[p for p in Z if p[0]]; print(f"   {z} : {len(Z)/n:.0f} passes, en l'air {len(h)/max(1,len(Z)):.1%}, {r(h)} réussies, longueur médiane {st.median([p[1] for p in h if p[1] is not None] or [0]):.0f} m")
    k=Counter(min(50,int(p[1]//10*10)) for p in H if p[1] is not None); print('   longueur des passes en l air :',{x:f"{k[x]/sum(k.values()):.0%}" for x in sorted(k)},'; sortes',dict(Counter((p[5]) for p in H)))
if __name__=='__main__':
    if sys.argv[1]=='reel': dire('réel',reel())
    elif sys.argv[1]=='lire':
        for d in sys.argv[2:]: dire(d[-22:],[m for f in sorted(glob.glob(d+'/**/hautes-*.json',recursive=True)) for m in json.load(open(f))])
    else:
        from concurrent.futures import ProcessPoolExecutor
        a,n,d=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        with ProcessPoolExecutor(4,max_tasks_per_child=1) as e: json.dump(list(e.map(un,[(k,*sys.argv[5:]) for k in range(a,a+n)])),open(os.path.join(d,f'hautes-{a}.json'),'w'))
