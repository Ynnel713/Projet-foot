"""Dégagements par match (deux équipes) selon leur geste, et qui touche ensuite. python degagements.py N [réglages]"""
import sys,random; sys.path[:0]=['.','src','.scratch/format-court/mesures']
import scripts.processus
from collections import Counter
from ligue1sim.clubs import load_clubs; from ligue1sim.season import CLUBS_PATH
from v2engine import match
def un(a):
    k,*reg=a; import lateral
    for r in reg: n,v=r.split('='); assert lateral.poser(n,float(v))
    c=load_clubs(CLUBS_PATH,'Ligue 1'); random.seed(20260923+k); t=match.simulate_match(c[(2*k)%len(c)],c[(2*k+1)%len(c)],record_every=2); C=Counter(matchs=1); dt=t.tick_seconds
    for e in t.events:
        if e.kind!='dégagement': continue
        C[e.detail]+=1; i=int(e.minute*60/dt); w=next((p.team for x in t.ticks[i+2:i+int(8/dt)] if not x.ball.dead and x.ball.holder for p in x.players if p.name==x.ball.holder),None); C[e.detail+' : gardé par son équipe']+=w==e.team
    C['buts']=t.home_goals+t.away_goals; return C
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    T=Counter()
    with ProcessPoolExecutor(4,max_tasks_per_child=1) as e:
        for c in e.map(un,[(k,*sys.argv[2:]) for k in range(int(sys.argv[1]))]): T.update(c)
    print({k:round(v/T['matchs'],2) for k,v in T.items()})
