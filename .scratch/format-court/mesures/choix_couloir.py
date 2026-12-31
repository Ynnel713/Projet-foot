"""Pourquoi le porteur de l'axe ne sert pas le partenaire libre dans un couloir : vu ou non, chance de réussir, valeur contre le meilleur choix."""
import sys,random,math; sys.path[:0]=['.','src']
import scripts.processus
from collections import Counter
from ligue1sim.clubs import load_clubs; from ligue1sim.season import CLUBS_PATH
from v2engine import match, decision as D
from v2engine.possession import pass_success_probability as ps
def un(k):
    C=Counter(); ev=D.evaluate_options
    def e(holder,players,goal,keeper,*a,**q):
        o=ev(holder,players,goal,keeper,*a,**q)
        x=holder.position.x if holder.team=='home' else 105-holder.position.x
        if holder.poste=='GK' or not 35<=x<=75 or abs(holder.position.y-34)>20.2: return o
        op=[p for p in players if p.team!=holder.team]; z='axe' if abs(holder.position.y-34)<=9.2 else 'demi'
        W=[p for p in players if p.team==holder.team and p.name!=holder.name and abs(p.position.y-34)>20.2 and min(p.position.distance_to(r.position) for r in op)>=5]
        C[z+' n']+=1
        if not W: return o
        C[z+' large libre']+=1
        L=[a for a in o if a.kind=='pass' and a.target is not None and a.target.name in {w.name for w in W}]
        dist=min(w.position.distance_to(holder.position) for w in W); C[z+' distance']+=dist
        if not L: C[z+' pas vu']+=1; C[z+' distance non vu']+=dist; return o
        b=max(L,key=lambda a:a.value); m=max(o,key=lambda a:a.value); C[z+' vu']+=1; C[z+' premier']+=b is m or m in L
        w=next(p for p in W if p.name==b.target.name); C[z+' réussite']+=ps(holder,w,op); C[z+' valeur']+=b.value*1000; C[z+' meilleur']+=m.value*1000; C[z+' distance vu']+=w.position.distance_to(holder.position)
        C[z+' le meilleur est '+m.kind]+=1
        if m.kind=='pass' and m not in L:
            t=m.target.position; C[z+' mp n']+=1; C[z+' mp réussite']+=ps(holder,m.target,op); C[z+' mp longueur']+=t.distance_to(holder.position); C[z+' mp avant']+=(t.x-holder.position.x)*(1 if holder.team=='home' else -1); C[z+' mp large']+=abs(t.y-34)
        return o
    D.evaluate_options=e
    c=load_clubs(CLUBS_PATH,'Ligue 1'); random.seed(20260923+k); match.simulate_match(c[(2*k)%len(c)],c[(2*k+1)%len(c)],record_every=20,duration_minutes=12.0); return C
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    T=Counter()
    with ProcessPoolExecutor(4,max_tasks_per_child=1) as e:
        for r in e.map(un,range(4)): T.update(r)
    for z in('axe','demi'):
        g=lambda a,b:T[f'{z} {a}']/max(1,T[f'{z} {b}'])
        print(z,'décisions',T[z+' n'],f"; un partenaire libre au large {g('large libre','n'):.0%}, à {g('distance','large libre'):.0f} m ; pas vu {g('pas vu','large libre'):.0%} (à {g('distance non vu','pas vu'):.0f} m) ; vu : à {g('distance vu','vu'):.0f} m, réussite {g('réussite','vu'):.2f}, valeur {g('valeur','vu'):.1f} contre {g('meilleur','vu'):.1f}, meilleur choix {g('premier','vu'):.0%}")
        print('   le meilleur est',{k.split('est ')[1]:round(v/T[z+' vu'],2) for k,v in T.items() if k.startswith(z+' le meilleur')},f"; autre passe : réussite {g('mp réussite','mp n'):.2f}, {g('mp longueur','mp n'):.0f} m, avance {g('mp avant','mp n'):+.0f} m, à {g('mp large','mp n'):.0f} m de l axe")
