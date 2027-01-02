"""Tous les relevés d'un lot sur les mêmes matchs, joués une seule fois (propriétaire, 01/01/2027 : « raccourcis pour les prochaines »).
python tout.py jouer DEBUT N DOSSIER [réglages de cotes.py] | tout.py verifier K. Chaque relevé garde son programme et son fichier (buts-0.json…) : son
appel à `match.simulate_match` passe la main au relevé suivant, tous posés, puis le match est joué une fois et chacun relit la même trace."""
import sys,os,json,dataclasses,importlib; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.getcwd(),os.getcwd()+'/src']
RELEVES=('cotes','couloirs','buts','imprudence','face_au_but','passes_hautes','lobees_prevues','places_centre','centres','serre','variete','ligne')
TRACE=('cote','hors_jeu')  # relus sur la trace, sans rejouer (`format-court/1.06`, DEC-398)
def un(a):
    k,*reg=a; import scripts.processus
    from v2engine import match
    for n in ('serre','variete','ligne',*TRACE): importlib.import_module(n)  # avant les relevés qui mettent le dossier du moteur en tête : une révision ancienne prêterait ses outils
    import cotes; lit={'cotes':(cotes.lire,cotes.grappe)}; import couloirs; lit['couloirs']=(cotes.lire,cotes.grappe); cotes.lire,cotes.grappe=lit['cotes']
    vrai=match.simulate_match; R={}; T=[]
    def suivant(i):
        def joue(*x,record_every=1,**y):
            y.pop('duration_minutes',None)
            if i<len(RELEVES): lance(i,reg if i==0 else [])
            if not T: T.append(vrai(*x,record_every=1,**y))
            t=T[0]
            if i and RELEVES[i-1] in lit: cotes.lire,cotes.grappe=lit[RELEVES[i-1]]
            return dataclasses.replace(t,ticks=t.ticks[::record_every],tick_seconds=t.tick_seconds*record_every)
        return joue
    def lance(i,r):
        n=RELEVES[i]; m=importlib.import_module(n); match.simulate_match=suivant(i+1); f=cotes.moteur if n in('cotes','couloirs') else getattr(m,'un',None) or m.moteur
        R[n]=f((k,*r) if n!='centres' else k)
    try: lance(0,reg)
    finally: match.simulate_match=vrai
    for n in TRACE: R[n]=importlib.import_module(n).moteur(k,T[0])
    return R
def seul(a):
    n,k=a; import scripts.processus; import cotes
    if n=='couloirs': import couloirs
    m=importlib.import_module(n); return (cotes.moteur if n in('cotes','couloirs') else getattr(m,'un',None) or m.moteur)((k,) if n!='centres' else k)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    if sys.argv[1]=='verifier':
        k=int(sys.argv[2])
        with ProcessPoolExecutor(4,max_tasks_per_child=1) as e:
            A=e.submit(un,(k,)); B={n:e.submit(seul,(n,k)) for n in RELEVES+TRACE}; A=A.result(); J=lambda o:json.dumps(o,sort_keys=True,default=str)
            for n in RELEVES+TRACE: print(n,'identique' if J(A[n])==J(B[n].result()) else 'DIFFÉRENT')
    else:
        a,n,d=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; noms=dict(imprudence='impr',face_au_but='face',passes_hautes='hautes',lobees_prevues='lobees',places_centre='places',hors_jeu='hj')
        with ProcessPoolExecutor(4,max_tasks_per_child=1) as e: R=list(e.map(un,[(k,*sys.argv[5:]) for k in range(a,a+n)]))
        for m in RELEVES+TRACE:
            json.dump([r[m] for r in R],open(os.path.join(d,f"{dict(noms,imprudence='imprudence',face_au_but='face').get(m,m)}-{a}.json"),'w'))
