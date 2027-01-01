"""Centres du moteur : d'où ils partent, vers où, qui les reprend. python centres.py N"""
import sys,random,math; sys.path[:0]=['.','src']
from collections import Counter
def un(k):
    k=k[0] if isinstance(k,tuple) else k
    import scripts.processus
    from ligue1sim.clubs import load_clubs; from ligue1sim.season import CLUBS_PATH
    from v2engine import match
    c=load_clubs(CLUBS_PATH,'Ligue 1'); random.seed(20260923+k); t=match.simulate_match(c[(2*k)%len(c)],c[(2*k+1)%len(c)],record_every=2); T=Counter(); dt=t.tick_seconds*1
    M=[x.minute for x in t.ticks]; import bisect
    for e in t.events:
        if e.kind!='passe' or e.detail!='centre': continue
        i=min(len(t.ticks)-1,max(0,bisect.bisect_left(M,e.minute)-1)); x=t.ticks[i]; h=next((p for p in x.players if p.name==e.player),None)
        if h is None: continue
        f=(lambda q:(q.x,abs(q.y-34))) if h.team=='home' else (lambda q:(105-q.x,abs(q.y-34))); a,b=f(h.position); T['centres']+=1; T['départ '+('bout de ligne (<6 m)' if a>99 else '6-16 m' if a>88.5 else 'plus loin')]+=1; T['départ large (surface dépassée)' if b>20.2 else 'départ devant la surface ou dedans']+=1; T['poste '+h.poste]+=1
        z=0; w=None
        for y in t.ticks[i+1:i+int(5/dt)]:
            z=max(z,y.ball.z or 0)
            if y.ball.dead: w='mort'; break
            if y.ball.holder and y.ball.holder!=h.name: w='gardé' if next(p.team for p in y.players if p.name==y.ball.holder)==h.team else 'perdu'; break
        T['issue '+str(w)]+=1; T['hauteur '+('basse <1,8' if z<1.8 else '1,8-4' if z<4 else 'haute')]+=1
    T['matchs']=1; return T
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    T=Counter()
    with ProcessPoolExecutor(4,max_tasks_per_child=1) as e:
        for r in e.map(un,range(int(sys.argv[1]))): T.update(r)
    n=T['centres']; print('par équipe et match',round(n/2/T['matchs'],1)); [print(k,f'{v/n:.0%}') for k,v in sorted(T.items()) if k not in('centres','matchs')]
