"""Solutions du porteur au moment de la passe, même lecteur : réel (SkillCorner) et moteur. python appuis.py reel|moteur N [réglages]"""
import sys,os,json,glob,csv,math,random
from collections import defaultdict,Counter
sys.path[:0]=[os.getcwd(),os.getcwd()+'/src']
def lire(b,at,op,dx=None,zone=None):
    """b : passeur (x vers le but adverse, 0-105) ; at : partenaires de champ ; op : adversaires"""
    r=Counter(n=1)
    near=min((math.dist(b,o) for o in op),default=99)
    r['adversaire à moins de 3 m']=near<3
    for m in at:
        d=math.dist(b,m); 
        if d>30 or d<3: continue
        s='devant' if m[0]-b[0]>.5*d else 'derrière' if m[0]-b[0]<-.5*d else 'à côté'
        libre=min(math.dist(m,o) for o in op)>3
        # ligne ouverte : aucun adversaire à moins de 1,5 m du segment
        L=min((abs((m[0]-b[0])*(o[1]-b[1])-(m[1]-b[1])*(o[0]-b[0]))/d if 0<((o[0]-b[0])*(m[0]-b[0])+(o[1]-b[1])*(m[1]-b[1]))<d*d else 99) for o in op)
        r[s]+=1; r[s+' libre et ligne ouverte']+=libre and L>1.5
    r['joué devant']=0;r['joué derrière']=0
    if dx: 
        d=math.hypot(*dx); r['joué devant']=dx[0]>.5*d; r['joué derrière']=dx[0]<-.5*d
        r['a une solution devant']=r['devant libre et ligne ouverte']>0
        r['joue devant quand il en a']=r['a une solution devant'] and r['joué devant']
        r['joue derrière quand il a une solution devant']=r['a une solution devant'] and r['joué derrière']
    return r
def reel(m):
    d=f'/home/user/Projet-foot/data/externe/skillcorner/{m}/{m}_'
    J=json.load(open(d+'match.json')); equipe={p['id']:p['team_id'] for p in J['players']}; gk={p['id'] for p in J['players'] if p['player_role']['acronym']=='GK'}
    ev={}
    for r in csv.DictReader(open(d+'dynamic_events.csv',encoding='utf-8')):
        if r['event_type']!='player_possession' or r['end_type']!='pass': continue
        try: x1,y1=float(r['player_targeted_x_reception'] or r['player_targeted_x_pass']),float(r['player_targeted_y_reception'] or r['player_targeted_y_pass']); ev[int(r['frame_end'])]=(int(r['player_id']),float(r['x_end']),float(r['y_end']),x1,y1,float(r['duration'] or 0))
        except ValueError: continue
    out=defaultdict(Counter)
    for l in open(d+'tracking_extrapolated.jsonl'):
        f=json.loads(l)
        if f['frame'] not in ev: continue
        pid,x,y,x1,y1,du=ev[f['frame']]; P={p['player_id']:(p['x'],p['y']) for p in f['player_data']}
        if pid not in P or pid in gk: continue
        s=1 if abs(P[pid][0]-x)<abs(-P[pid][0]-x) else -1
        T=lambda q:(s*q[0]+52.5,s*q[1]+34)
        at=[T(v) for k,v in P.items() if equipe.get(k)==equipe[pid] and k!=pid and k not in gk]; op=[T(v) for k,v in P.items() if equipe.get(k)!=equipe[pid]]
        if len(op)<8: continue
        b=T(P[pid]); r=lire(b,at,op,(x1-x,y1-y)); r['temps de ballon (s)']=du
        for z in ('tout','tiers %d'%min(2,int(b[0]//35))): out[z]+=r
    return out
def moteur(a):
    k,*reg=a
    import scripts.processus
    import importlib
    from ligue1sim.clubs import load_clubs
    from ligue1sim.season import CLUBS_PATH
    from v2engine import match,decision
    for r in reg:
        n,v=r.split('=')
        if n=='envie': decision._TRANSITION_WEIGHTS[None]=(float(v),1/float(v)); continue
        q,n=n.split('.'); setattr(importlib.import_module('v2engine.'+q),n,float(v))
    c=load_clubs(CLUBS_PATH,'Ligue 1'); random.seed(20260923+k)
    t=match.simulate_match(c[(2*k)%len(c)],c[(2*k+1)%len(c)],record_every=5)
    return releve(t)
def releve(t):
    out=defaultdict(Counter); dt=t.tick_seconds
    deb={}
    for i,x in enumerate(t.ticks):
        if i and x.ball.holder!=t.ticks[i-1].ball.holder: deb[i]=x.ball.holder
    for d in t.decisions:
        if d.action!='pass' or not d.target: continue
        i=min(len(t.ticks)-1,int(d.minute*60/dt)); ps=t.ticks[i].players
        h=next((p for p in ps if p.name==d.player),None); g=next((p for p in ps if p.name==d.target),None)
        if not h or not g or h.poste=='GK': continue
        s=(lambda q:(q.x,q.y)) if h.team=='home' else (lambda q:(105-q.x,68-q.y))
        b=s(h.position); e=s(g.position)
        r=lire(b,[s(p.position) for p in ps if p.team==h.team and p.name!=h.name and p.poste!='GK'],[s(p.position) for p in ps if p.team!=h.team],(e[0]-b[0],e[1]-b[1]))
        j=max((q for q,n in deb.items() if q<=i and n==d.player),default=i); r['temps de ballon (s)']=(i-j)*dt
        for z in ('tout','tiers %d'%min(2,int(b[0]//35))): out[z]+=r
    return out
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    q=sys.argv[1]; T=defaultdict(Counter)
    with ProcessPoolExecutor(2) as e:
        it=e.map(reel,[os.path.basename(p) for p in glob.glob('/home/user/Projet-foot/data/externe/skillcorner/[0-9]*')][:int(sys.argv[2])]) if q=='reel' else e.map(moteur,[(k,*sys.argv[3:]) for k in range(int(sys.argv[2]))])
        for o in it:
            for z,c in o.items(): T[z].update(c)
    for z in sorted(T):
        c=T[z]; n=c['n']; print(q,z,n,{k:round(v/n,2) for k,v in sorted(c.items()) if k!='n'})
