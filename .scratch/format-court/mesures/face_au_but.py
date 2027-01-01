"""Porteur seul face au gardien (aucun défenseur dans le cône vers le but, 35 m ou moins) : ce qu'il choisit, et pourquoi. python face_au_but.py N"""
import sys,random,math; sys.path[:0]=['.','src']
import scripts.processus
from collections import Counter
from ligue1sim.clubs import load_clubs; from ligue1sim.season import CLUBS_PATH
from v2engine import match, decision as D
def un(a):
    k,*reg=a if isinstance(a,tuple) else (a,)
    from v2engine import match, decision as D
    sys.path.insert(0,'.scratch/format-court/mesures'); import lateral
    for r in reg: n,v=r.split('='); assert lateral.poser(n,float(v))
    C=Counter(); X=[]; vrai=match.choose_action
    def ch(h,players,goal,keeper,*a,**q):
        act=vrai(h,players,goal,keeper,*a,**q)
        from v2engine import flux; import random as _r; etats=(_r.getstate(),{k_:f.getstate() for k_,f in flux.STREAMS.items()})  # mesurer ne change pas le match
        try: return suite(act,h,players,goal,keeper,*a,**q)
        finally: _r.setstate(etats[0]); [flux.STREAMS[k_].setstate(e_) for k_,e_ in etats[1].items()]
    def suite(act,h,players,goal,keeper,*a,**q):
        if act is None: return act
        nt=int(h.attributes.get('Decisions',60)//20)*20 if h.attributes else 60; C[f'choix {nt}']+=1; C[f'bon {nt}']+=act.best; C['choix tous']+=1; C['bon tous']+=act.best; C['perte tous']+=act.gap or 0
        if h.poste in('GK','DC','LB','RB'):
            q='gardien' if h.poste=='GK' else 'défenseur'; C[q+' décisions']+=1; C[q+' '+act.kind]+=1; C[q+' passe longue en l air']+=act.kind=='pass' and act.lofted; C[q+' passe de 30 m et plus']+=act.kind=='pass' and act.target.position.distance_to(h.position)>=30
        if h.poste=='GK':
            X0=h.position.x if h.team=='home' else 105-h.position.x; C['gk']+=1; C['gk conduit']+=act.kind=='dribble'; C['gk conduit dehors']+=act.kind=='dribble' and X0>12; return act
        d=h.position.distance_to(goal)
        if d>35: return act
        gx=1 if goal.x>50 else -1
        op=[p for p in players if p.team!=h.team and p.poste!='GK']
        dev=[p for p in op if (p.position.x-h.position.x)*gx>0 and abs(p.position.y-34)<=abs(h.position.y-34)*(goal.x-p.position.x)/(goal.x-h.position.x+1e-9)+4+ (0)]
        near=min(p.position.distance_to(h.position) for p in op)
        if dev: return act
        z='<12' if d<12 else '12-20' if d<20 else '20-35'; C[z]+=1; C[z+' '+act.kind]+=1
        if act.kind=='pass':
            av=(act.target.position.x-h.position.x)*gx
            s='en retrait' if av<-3 else 'à côté' if av<3 else 'devant'; C[z+' passe '+s]+=1
            if av<-3:
                o=D.evaluate_options(h,players,goal,keeper); B={}
                for w in o: B[w.kind]=max(B.get(w.kind,-9),w.value)
                X.append((round(d),round(abs(h.position.y-34)),round(near,1),round(-av),{a:round(1000*b) for a,b in B.items()},'meilleur choix' if act.best else 'erreur'))
        return act
    match.choose_action=ch
    c=load_clubs(CLUBS_PATH,'Ligue 1'); random.seed(20260923+k); match.simulate_match(c[(2*k)%len(c)],c[(2*k+1)%len(c)],record_every=20); C['matchs']+=1; return C,X
def montre(T,Y):
    n=T['matchs']
    for q in('gardien','défenseur'): print(' ',q,{k[len(q)+1:]:round(v/n,1) for k,v in sorted(T.items()) if k.startswith(q+' ')})
    print('meilleur choix suivi',{k[6:]:round(T['bon '+k[6:]]/v,2) for k,v in sorted(T.items()) if k.startswith('choix ')},'valeur perdue',round(T['perte tous']/T['choix tous'],3),'; gardien : décisions',round(T['gk']/n,1),'conduites',round(T['gk conduit']/n,1),'dehors',round(T['gk conduit dehors']/n,1))
    for z in('<12','12-20','20-35'): print(z,'m :',round(T[z]/n,1),'par match',{k[len(z)+1:]:round(v/max(1,T[z]),2) for k,v in T.items() if k.startswith(z+' ')})
    print('passes en retrait, porteur seul face au but : (distance au but, à l axe, adversaire, recul, valeurs x1000, choix)'); [print('  ',x) for x in Y[:18]]
if __name__=='__main__':
    import json,glob,os
    from concurrent.futures import ProcessPoolExecutor
    if sys.argv[1]=='lire':
        for d in sys.argv[2:]:
            T=Counter(); Y=[]
            for f in glob.glob(d+'/**/face-*.json',recursive=True):
                for c,x in json.load(open(f)): T.update(c); Y+=x
            print('==',os.path.basename(d),T['matchs'],'matchs'); montre(T,Y[:4])
    else:
        a,n,d=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        with ProcessPoolExecutor(4,max_tasks_per_child=1) as e: json.dump(list(e.map(un,[(k,*sys.argv[5:]) for k in range(a,a+n)])),open(os.path.join(d,f'face-{a}.json'),'w'))
