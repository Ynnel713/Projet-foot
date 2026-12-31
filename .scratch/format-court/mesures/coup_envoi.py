"""Premières passes après chaque engagement : longueur, sens (négatif : en retrait), hauteur atteinte avant la passe suivante."""
import sys,random,math; sys.path[:0]=['.','./src']

import scripts.processus
from ligue1sim.clubs import load_clubs; from ligue1sim.season import CLUBS_PATH
from v2engine.match import simulate_match
def un(k):
    c=load_clubs(CLUBS_PATH,'Ligue 1'); random.seed(20260923+k); t=simulate_match(c[(2*k)%len(c)],c[(2*k+1)%len(c)],record_every=1,duration_minutes=8.0); o=[]
    P={p.name:p.poste for p in t.ticks[0].players}
    for r in t.restarts:
        if r.kind!='engagement': continue
        t0=r.minute*60+r.dead_s; i0=round(t0/t.tick_seconds); L=[]
        E=[e for e in t.events if e.minute*60>=t0-.05 and e.kind in('remise','passe')][:4]
        for e,f in zip(E,[*E[1:],None]):
            i=min(len(t.ticks)-1,round(e.minute*60/t.tick_seconds)); x=t.ticks[i]; a=next((p for p in x.players if p.name==e.player),None); b=next((p for p in x.players if p.name==e.other),None)
            if not a or not b: continue
            s=1 if a.team=='home' else -1; z=max((getattr(q.ball,'z',0) or 0) for q in t.ticks[i:min(i+150,round(f.minute*60/t.tick_seconds) if f else i+150)] or [x])
            L.append(f"{P[a.name]}>{P[b.name]} {math.dist((a.position.x,a.position.y),(b.position.x,b.position.y)):.0f} m ({s*(b.position.x-a.position.x):+.0f}) haut {z:.1f} m à +{e.minute*60-t0:.1f}s")
        o.append(' | '.join(L))
    return o
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as e:
        for r in e.map(un,range(10,18)): print(*r,sep='\n')
