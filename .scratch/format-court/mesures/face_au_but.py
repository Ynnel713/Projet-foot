"""Porteur seul face au gardien (aucun défenseur dans le cône vers le but, 35 m ou moins) : ce qu'il choisit, et pourquoi. python face_au_but.py N"""
import sys,random,math; sys.path[:0]=['.','src']
import scripts.processus
from collections import Counter
from ligue1sim.clubs import load_clubs; from ligue1sim.season import CLUBS_PATH
from v2engine import match, decision as D
def un(k):
    C=Counter(); X=[]; vrai=match.choose_action
    def ch(h,players,goal,keeper,*a,**q):
        act=vrai(h,players,goal,keeper,*a,**q)
        if act is None or h.poste=='GK': return act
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
    c=load_clubs(CLUBS_PATH,'Ligue 1'); random.seed(20260923+k); match.simulate_match(c[(2*k)%len(c)],c[(2*k+1)%len(c)],record_every=20); return C,X
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    T=Counter(); Y=[]; n=int(sys.argv[1])
    with ProcessPoolExecutor(4,max_tasks_per_child=1) as e:
        for c,x in e.map(un,range(n)): T.update(c); Y+=x
    for z in('<12','12-20','20-35'): print(z,'m :',round(T[z]/n,1),'par match',{k[len(z)+1:]:round(v/max(1,T[z]),2) for k,v in T.items() if k.startswith(z+' ')})
    print('passes en retrait : (distance au but, à l axe, adversaire, recul, valeurs x1000, choix)'); [print('  ',x) for x in Y[:18]]
