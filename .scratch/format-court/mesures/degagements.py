"""Dégagements par match (deux équipes) selon leur geste, et qui touche ensuite. python degagements.py N [réglages] | jouer DEBUT N DOSSIER [réglages] | lire DOSSIER"""
import sys,random; sys.path[:0]=['.','src','.scratch/format-court/mesures']
import scripts.processus
from collections import Counter
from ligue1sim.clubs import load_clubs; from ligue1sim.season import CLUBS_PATH
from v2engine import match
from v2engine.restart import GOAL_KICK
def un(a):
    k,*reg=a; import lateral
    for r in reg: n,v=r.split('='); assert lateral.poser(n,float(v))
    c=load_clubs(CLUBS_PATH,'Ligue 1'); random.seed(20260923+k); t=match.simulate_match(c[(2*k)%len(c)],c[(2*k+1)%len(c)],record_every=2); C=Counter(matchs=1); dt=t.tick_seconds
    for e in t.events:
        if e.kind!='dégagement': continue
        C[e.detail]+=1; i=int(e.minute*60/dt); w=next((p.team for x in t.ticks[i+2:i+int(8/dt)] if not x.ball.dead and x.ball.holder for p in x.players if p.name==x.ball.holder),None); C[e.detail+' : gardé par son équipe']+=w==e.team
    for r in t.restarts:  # `format-court/1.04` : longues sorties de but, ballon à l'équipe 3 s après la première prise
        if r.kind!=GOAL_KICK or not r.long: continue
        i=next((i for i in range(int(r.minute*60/dt)+2,len(t.ticks)) if not t.ticks[i].ball.dead and not t.ticks[i].ball.holder),None)
        if i is None: continue
        E={p.name:p.team for p in t.ticks[i].players}; j=next((j for j in range(i,min(len(t.ticks),i+int(10/dt))) if t.ticks[j].ball.dead or t.ticks[j].ball.holder),None)
        if j is None or t.ticks[j].ball.dead: continue
        w=E.get(t.ticks[min(len(t.ticks)-1,j+int(3/dt))].ball.holder); C['remise longue']+=1; C['remise longue gardée']+=w==r.team; C['remise longue perdue']+=w not in (None,r.team)
    C['buts']=t.home_goals+t.away_goals; return C
if __name__=='__main__':
    import json,glob,os
    from concurrent.futures import ProcessPoolExecutor
    def dire(R):
        T=Counter()
        for c in R: T.update(c)
        print({k:round(v/T['matchs'],2) for k,v in T.items()}); n=sum(v for k,v in T.items() if k not in('matchs','buts') and not k.startswith('remise') and not k.endswith('équipe')); g=sum(v for k,v in T.items() if k.endswith('équipe')); print(T['matchs'],'matchs, dégagements par match',round(n/T['matchs'],1),'repris par son équipe',f'{100*g/max(1,n):.0f} %')
    if sys.argv[1]=='lire': dire([c for f in glob.glob(sys.argv[2]+'/**/degagements-*.json',recursive=True) for c in json.load(open(f))]); raise SystemExit
    a,n,d,reg=(int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],sys.argv[5:]) if sys.argv[1]=='jouer' else (0,int(sys.argv[1]),None,sys.argv[2:])
    with ProcessPoolExecutor(4,max_tasks_per_child=1) as e: R=list(e.map(un,[(k,*reg) for k in range(a,a+n)]))
    if d: json.dump(R,open(os.path.join(d,f'degagements-{a}.json'),'w'))
    dire(R)
