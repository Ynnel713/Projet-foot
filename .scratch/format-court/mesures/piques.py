"""Ballons piqués et passes en profondeur au sol (`format-court/03d`) : ce qu'ils deviennent (repris par qui, hors-jeu, sortie). python piques.py jouer DEBUT N DOSSIER [réglages] | lire DOSSIER"""
import sys,os,json,glob,random; sys.path[:0]=['.','src']
import scripts.processus
from collections import Counter,defaultdict
def un(a):
    import importlib
    from ligue1sim.clubs import load_clubs; from ligue1sim.season import CLUBS_PATH
    from v2engine import match
    k,*reg=a
    for r in reg: n,v=r.split('='); q,n=n.split('.'); z=importlib.import_module('v2engine.'+q); assert hasattr(z,n); setattr(z,n,float(v))
    V=[]; vrai=match.choose_action
    def ch(h,players,*x,**y):
        act=vrai(h,players,*x,**y)
        if act is not None and act.through: V.append((h.name,act.target.name,act.lofted,act.spot.x,act.spot.y))
        return act
    match.choose_action=ch; c=load_clubs(CLUBS_PATH,'Ligue 1'); random.seed(20260923+k); t=match.simulate_match(c[(2*k)%len(c)],c[(2*k+1)%len(c)],record_every=2); match.choose_action=vrai
    E=[e for e in t.events if e.kind=='passe']; dt=t.tick_seconds; team={p.name:(p.team,p.poste) for p in t.ticks[0].players}; L=[]; j=0
    HJ=[e.minute*60 for e in t.events if e.kind=='hors-jeu']
    for h,g,lo,sx,sy in V:
        n=next((n for n in range(j,min(len(E),j+200)) if E[n].player==h and E[n].other==g and (E[n].detail=='ballon piqué')==lo and E[n].detail in('ballon piqué','passe en profondeur',"passe d'anticipation","anticipation non lue")),None)
        if n is None: continue
        j=n+1; i=int(E[n].minute*60/dt); s=t.ticks[i].ball.position if hasattr(t.ticks[i].ball,'position') else t.ticks[i].ball; d=((s.x-sx)**2+(s.y-sy)**2)**.5; fin='rien'; land=None
        for x in t.ticks[i+3:i+int(8/dt)]:
            if land is None and (getattr(x.ball,'z',0) or 0)<=0.05: land=((x.ball.x-sx)**2+(x.ball.y-sy)**2)**.5 if hasattr(x.ball,'x') else ((x.ball.position.x-sx)**2+(x.ball.position.y-sy)**2)**.5
            if x.ball.dead: fin='hors-jeu' if any(-1<x.minute*60-m<3 for m in HJ) else 'sortie'; break
            if x.ball.holder and x.ball.holder!=h: o=x.ball.holder; q=team.get(o,(None,None)); fin='visé' if o==g else 'partenaire' if q[0]==team[h][0] else 'gardien adverse' if q[1]=='GK' else 'adversaire'; break
        L.append((lo,E[n].detail,round(d),fin,land))
    return L
def dire(R):
    D=defaultdict(Counter); X=defaultdict(list)
    for L in R:
        for lo,s,d,f,e in L: D[s][f]+=1; X[s].append((d,e))
    for s,c in D.items(): n=sum(c.values()); print(s,n,f'{n/len(R):.2f} par match',{k:f'{100*v/n:.0f} %' for k,v in c.most_common()},'longueur',sorted(d for d,_ in X[s])[n//2],'écart au point (premier sol)',round(sorted(e or 0 for _,e in X[s])[n//2],1))
if __name__=='__main__':
    if sys.argv[1]=='lire':
        for d in sys.argv[2:]: print(d); dire([m for f in glob.glob(d+'/**/piques-*.json',recursive=True) for m in json.load(open(f))])
    else:
        from concurrent.futures import ProcessPoolExecutor
        a,n,d=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        with ProcessPoolExecutor(4,max_tasks_per_child=1) as e: R=list(e.map(un,[(k,*sys.argv[5:]) for k in range(a,a+n)]))
        json.dump(R,open(os.path.join(d,f'piques-{a}.json'),'w')); dire(R)
