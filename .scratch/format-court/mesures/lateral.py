"""Essais du lot 03b, posés une seule fois par processus. gene=P : la gêne du receveur est lue à l'arrivée du ballon (chaque adversaire
s'est rapproché à 5 m/s après 0,4 s de réaction), poids P ; xtplat=1 : couloir aussi dangereux que l'axe hors du dernier tiers ;
vision=M : M m de portée en plus ; vide=C : prix, par seconde, du but laissé vide par un gardien qui conduit ; plonge=V : vitesse du plongeon ; vite=V : ballon qui arrive à V m/s au lieu de 6"""
POSES={}
def poser(n,v):
    if n not in('gene','xtplat','vision','vite','plonge','vide','lobe','pique','libre'): return False
    if n in POSES: return True
    POSES[n]=v
    from v2engine import decision as D, danger as G, possession as P
    if n=='plonge':
        from v2engine import shooting as T; k=v/T.KEEPER_DIVE_MPS; T.KEEPER_DIVE_MPS=v; T.KEEPER_DIVE_MPS_PER_POINT*=k; T.KEEPER_DIVE_BOUNDS_MPS=tuple(x*k for x in T.KEEPER_DIVE_BOUNDS_MPS)
    if n in('lobe','pique','libre'): setattr(D,{'lobe':'LOB','pique':'CHIP','libre':'AIR_FREE'}[n],v)
    if n=='vide': D.EMPTY_GOAL_COST_PER_S=v
    if n=='gene':
        vrai=D._pass_option; press=D.pressure; etat={}
        def option(holder,mate,opponents,*a,**k):
            etat['t']=D.pass_travel_s(holder.position.distance_to(mate.position)); etat['m']=mate
            try: return vrai(holder,mate,opponents,*a,**k)
            finally: etat.clear()
        def pression(p,ops,*a,**k):
            if etat.get('m') is not p or not ops: return press(p,ops,*a,**k)
            d=min(p.position.distance_to(o.position) for o in ops)-5.0*max(0.0,etat['t']-0.4)
            return max(0.0,min(1.0,1.0-d/P.PRESSURE_RADIUS_M))
        D._pass_option=option; D.pressure=pression; D.PRESSURE_KEEP_SHARE=v
    if n=='xtplat': G._XT=tuple(tuple(G._XT[3][c] if c<8 else r[c] for c in range(12)) for r in G._XT)
    if n=='vision': b=D._VISION_RANGE_M; D._VISION_RANGE_M=(b[0]+v,b[1],b[2]+v,b[3]+v)
    if n=='vite':
        import sys
        for m in [m for k,m in sys.modules.items() if k.startswith('v2engine.')]:
            if getattr(m,'IDEAL_ARRIVAL_MPS',None)==6.0: m.IDEAL_ARRIVAL_MPS=v
            for f in vars(m).values():
                if getattr(f,'__kwdefaults__',None) and 'arrival_mps' in f.__kwdefaults__: f.__kwdefaults__['arrival_mps']=v
                d=getattr(f,'__defaults__',None); c=getattr(f,'__code__',None)
                if d and c and 'arrival_mps' in c.co_varnames[:c.co_argcount]:
                    i=c.co_varnames[:c.co_argcount].index('arrival_mps')-(c.co_argcount-len(d))
                    if i>=0 and d[i]==6.0: f.__defaults__=d[:i]+(v,)+d[i+1:]
    return True
