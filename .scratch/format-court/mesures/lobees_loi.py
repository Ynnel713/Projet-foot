"""En l'air et au sol (`format-court/03d`) : chaque passe est-elle gardée au premier contact, puis 3 s après, selon sa sorte et la gêne à l'arrivée ? Et part des ballons levés par poste. « chance lue » : réussite jugée au sol, précision seule en l'air."""
import sys,random; sys.path[:0]=['.','src']
import scripts.processus
from collections import defaultdict
from ligue1sim.clubs import load_clubs; from ligue1sim.season import CLUBS_PATH
from v2engine import match, decision as D
from v2engine.possession import pass_success_probability as ps
def un(a):
    k,*reg=a; L=[]; R=[]; N={}; vrai=match.choose_action
    for r in reg: n,v=r.split('='); q,n=n.split('.'); import importlib; setattr(importlib.import_module('v2engine.'+q),n,float(v))
    def ch(h,players,*x,**y):
        act=vrai(h,players,*x,**y)
        if act is not None and act.kind=='pass' and act.target:
            op=[p for p in players if p.team!=h.team]; z='gardien' if h.poste=='GK' else 'défenseur' if h.poste in ('DC','LB','RB') else 'autre'
            c=(z,'libre' if D.pressure(h,op)==0 else 'gêné'); n=N.setdefault(c,[0,0,0]); n[0]+=1; n[1]+=bool(act.lob or act.lofted and act.through); n[2]+=bool(act.lofted and not act.lob and not act.through)
        if act is not None and act.kind=='pass' and act.target and not (act.through and not act.lofted) and not act.anticipation:
            from dataclasses import replace
            op=[p for p in players if p.team!=h.team]; m=act.target if act.spot is None else replace(act.target,position=act.spot); d=h.position.distance_to(m.position)
            from v2engine.possession import pass_accuracy_probability as pa
            fl=D.pass_travel_s(d,arrival_mps=act.arrival_mps,lofted=act.lofted); g=D.pressure_on_arrival(m,op,fl); a_=ps(h,m,op,backheel=act.backheel,one_touch=act.one_touch) if not act.lofted else pa(h,m,op,lofted=True,cross=act.cross,through=act.through,arrival_mps=act.arrival_mps)
            L.append((h.name,h.team,act.target.name,((('sol' if d>=15 else 'sol court') if not act.lofted else 'centre' if act.cross else 'piqué' if act.through else 'lobée' if act.lob else 'relance'),'libre' if g==0 else 'gêné' if g<.6 else 'serré',round(a_,3),round(g,3),round(d,1)),0.0))
        return act
    match.choose_action=ch
    c=load_clubs(CLUBS_PATH,'Ligue 1'); random.seed(20260923+k); t=match.simulate_match(c[(2*k)%len(c)],c[(2*k+1)%len(c)],record_every=2,duration_minutes=24.0); match.choose_action=vrai
    team={p.name:p.team for p in t.ticks[0].players}; dt=t.tick_seconds; E=[e for e in t.events if e.kind=='passe']; j=0
    for h,tm,tg,d,p in L:
        n=next((n for n in range(j,min(len(E),j+4)) if E[n].player==h and E[n].other==tg and (E[n].detail in ("centre","relance longue","passe lobée","ballon piqué"))==(d[0][:3]!='sol')),None)
        if n is None: continue
        i=int(E[n].minute*60/dt); j=n+1; q=None
        for xi,x in enumerate(t.ticks[i+3:i+int(6/dt)],i+3):
            if x.ball.dead:
                w=next((y for y in t.ticks[xi:xi+int(60/dt)] if not y.ball.dead and y.ball.holder),None); q=0.5 if w is None else team.get(w.ball.holder)==tm; d=(*d,'mort'); break
            if x.ball.holder and x.ball.holder!=h:
                q=team.get(x.ball.holder)==tm; w=t.ticks[min(len(t.ticks)-1,xi+int(3/dt))].ball; d=(*d,team.get(w.holder)==tm if w.holder else None); break
        if q is not None: R.append((d,p,float(q)))
    R.append((('part',k),[[*c,*n] for c,n in N.items()],0.0))
    return R

def dire(R):
    B=defaultdict(list)
    R=[list(r) for r in R]; T=defaultdict(lambda:[0,0,0])
    for r in R:
        for c in r.pop()[1]: T[c[0],c[1]][0]+=c[2]; T[c[0],c[1]][1]+=c[3]; T[c[0],c[1]][2]+=c[4]
    for c,n in sorted(T.items()): print('levés',c,n,f'lobées et piqués {100*n[1]/n[0]:.1f} %, relances longues et centres {100*n[2]/n[0]:.1f} %')
    for r in R: [B[tuple(map(str,d[:2]))].append((d[2],q,q and (d[-1]=='mort' or d[-1] is not False))) for d,p,q in r]
    from v2engine.decision import AERIAL_MISSED as RA,AERIAL_WON as JU,CHIP_KEPT
    J=defaultdict(list)  # réussite jugée par le passeur (lois du moteur) contre ballon encore à l'équipe 3 s après
    for r in R:
        for d,p,q in r:
            if d[0] not in('lobée','relance','piqué'): continue
            g=float(d[3])**2; ju=(float(d[2])*(JU[0]-(JU[0]-JU[1])*g)+(1-float(d[2]))*(RA[0]-(RA[0]-RA[1])*g))*(CHIP_KEPT if d[0]=='piqué' else 1)
            for c in (d[0],'tous'),(d[0],d[1]): J[c].append((ju,float(q and (d[-1]=='mort' or d[-1] is not False))))
    for k,v in sorted(J.items()): print('jugé',k,len(v),f"jugé {sum(a for a,_ in v)/len(v):.3f} obtenu {sum(b for _,b in v)/len(v):.3f}")
    for k,v in sorted(B.items()): n=len(v); print(k,n,f"chance lue {sum(x[0] for x in v)/n:.3f} gardé {sum(x[1] for x in v)/n:.3f} encore 3 s après {sum(x[2] for x in v)/n:.3f}")
if __name__=='__main__':
    import json,glob,os
    from concurrent.futures import ProcessPoolExecutor
    if sys.argv[1]=='lire':
        for d in sys.argv[2:]: print(d); dire([r for f in glob.glob(d+'/**/loi-*.json',recursive=True) for r in json.load(open(f))])
    else:
        a,n,d=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        with ProcessPoolExecutor(4,max_tasks_per_child=1) as e: R=list(e.map(un,[(k,*sys.argv[5:]) for k in range(a,a+n)]))
        json.dump(R,open(os.path.join(d,f'loi-{a}.json'),'w')); dire(R)
