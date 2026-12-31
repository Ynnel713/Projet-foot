"""Remesure de la table de coupe des passes au sol (`possession._CUT_*`, méthode du L38b : vraisemblance sur l'issue de chaque passe).
python coupes.py jouer DEBUT N DOSSIER | ajuster DOSSIER"""
import sys,os,json,glob,random,math; sys.path[:0]=[os.getcwd(),os.getcwd()+'/src']
def tranche(P,s,e,o):
    px,py=e.x-s.x,e.y-s.y; L=math.hypot(px,py)
    if L<1e-9: return None
    dx,dy=px/L,py/L; a=(o.x-s.x)*dx+(o.y-s.y)*dy
    if a>=L: t,g,n=P._CUT_NEAR_RECEIVER,math.hypot(o.x-e.x,o.y-e.y),'r'
    elif a<=0: return None
    else: g=math.hypot(o.x-s.x-dx*a,o.y-s.y-dy*a); t,n=(P._CUT_NEAR_PASSER,'p') if a<=P._NEAR_PASSER_M else (P._CUT_ON_PATH,'t')
    return next((n+str(i) for i,(m,_) in enumerate(t) if g<m),None)
def un(k):
    import scripts.processus
    from ligue1sim.clubs import load_clubs; from ligue1sim.season import CLUBS_PATH
    from v2engine import match, possession as P
    L=[]; R=[]; vrai=match.choose_action
    def ch(h,players,*x,**y):
        act=vrai(h,players,*x,**y)
        if act is not None and act.kind=='pass' and act.target and not act.lofted and not act.through and not act.one_touch and not act.backheel:
            op=[p for p in players if p.team!=h.team]; e=act.target.position
            L.append((h.name,h.team,act.target.name,h.position.distance_to(e),P.pass_accuracy_probability(h,act.target,op),[b for b in(tranche(P,h.position,e,o.position) for o in op) if b],P.pass_success_probability(h,act.target,op)))
        return act
    match.choose_action=ch
    c=load_clubs(CLUBS_PATH,'Ligue 1'); random.seed(20260923+k); t=match.simulate_match(c[(2*k)%len(c)],c[(2*k+1)%len(c)],record_every=2); match.choose_action=vrai
    team={p.name:p.team for x in (t.ticks[0],t.ticks[-1]) for p in x.players}; dt=t.tick_seconds; E=[e for e in t.events if e.kind=='passe']; j=0
    for h,tm,tg,d,a,b,p in L:
        n=next((n for n in range(j,min(len(E),j+12)) if E[n].player==h and E[n].other==tg),None)
        if n is None: continue
        i=int(E[n].minute*60/dt); j=n+1; q=None
        for x in t.ticks[i+3:i+int(6/dt)]:
            if x.ball.dead: q=0; break
            if x.ball.holder and x.ball.holder!=h: q=team.get(x.ball.holder)==tm; break
        if q is not None: R.append((round(d,2),round(a,4),b,round(p,4),int(q)))
    return R
def ajuster(d):
    import numpy as np
    from v2engine import possession as P
    A=[r for f in sorted(glob.glob(d+'/**/coupes-*.json',recursive=True)) for m in json.load(open(f)) for r in m]; random.Random(1).shuffle(A)
    T={n+str(i):c for n,t in(('p',P._CUT_NEAR_PASSER),('t',P._CUT_ON_PATH),('r',P._CUT_NEAR_RECEIVER)) for i,(_,c) in enumerate(t)}; K=sorted(T); U0,NL=P.UNFORESEEN_CUT,P._MISS_NOT_LOST
    n=len(A); m=max(len(r[2]) for r in A); X=np.full((n,max(1,m)),len(K)); 
    for i,r in enumerate(A): X[i,:len(r[2])]=[K.index(b) for b in r[2]]
    acc=np.array([r[1] for r in A]); lon=np.array([r[0] for r in A]); q=np.array([r[4] for r in A])
    def p(v,u,s,l):
        C=np.append(v,0.)[X]; C=-np.sort(-C,axis=1); w=P.CUT_SHADOW**np.arange(C.shape[1]); k=np.exp((np.log1p(-np.minimum(C,.999))*w).sum(1)); return np.clip(k*(acc*(1-u)+(1-acc)*np.where(lon<10,s,l)),1e-4,1-1e-6)
    ap=np.arange(n)<n//2
    def ll(v,u,s,l,z): x=p(v,u,s,l)[z]; y=q[z]; return (y*np.log(x)+(1-y)*np.log(1-x)).sum()
    v=np.array([T[k] for k in K]); u,s,l=U0,NL[0][1],NL[1][1]; print(n,'passes ; gardées',round(q.mean(),4),'; prévues avec la table actuelle',round(p(v,u,s,l).mean(),4))
    def fit(z):
        x=np.array([*v,u,s,l]); f=lambda x:ll(x[:-3],*x[-3:],z); b=f(x); pas=.5
        while pas>.02:
            ok=False
            for i in range(len(x)):
                for g in(1+pas,1/(1+pas)):
                    y=x.copy(); y[i]=(min(.97,y[i]*g) if i<len(x)-2 else 1-min(.9,(1-y[i])*g))
                    e=f(y)
                    if e>b+1e-6: x,b,ok=y,e,True
            if not ok: pas/=2
        return x
    x=fit(ap); y=fit(np.ones(n,bool)); nb={k:int((X==i).any(1).sum()) for i,k in enumerate(K)}
    print('tranche : passes, table actuelle, ajustée sur la moitié, ajustée sur tout'); [print(' ',k,nb[k],round(T[k],4),round(x[i],4),round(y[i],4)) for i,k in enumerate(K)]
    print('  imprévue',U0,round(x[-3],4),round(y[-3],4),'; ratée non perdue, courte',NL[0][1],round(x[-2],3),round(y[-2],3),'; longue',NL[1][1],round(x[-1],3),round(y[-1],3))
    z=~ap; a,b=p(v,u,s,l),p(x[:-3],*x[-3:]); print('contrôle sur l autre moitié : gardées',round(q[z].mean(),4),'actuelle',round(a[z].mean(),4),'ajustée',round(b[z].mean(),4))
    for c0,c1 in((0,8),(8,16),(16,24),(24,32),(32,99)):
        w=z&(lon>=c0)&(lon<c1); print(f'  {c0}-{c1} m',int(w.sum()),'gardées',round(q[w].mean(),3),'actuelle',round(a[w].mean(),3),'ajustée',round(b[w].mean(),3))
if __name__=='__main__':
    if sys.argv[1]=='ajuster': ajuster(sys.argv[2])
    else:
        from concurrent.futures import ProcessPoolExecutor
        a,n,d=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        with ProcessPoolExecutor(4) as e: json.dump(list(e.map(un,range(a,a+n))),open(os.path.join(d,f'coupes-{a}.json'),'w'))
