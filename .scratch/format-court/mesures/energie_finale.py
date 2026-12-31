import sys,random,statistics as st; sys.path[:0]=['.','src']
import scripts.processus
from collections import defaultdict
from ligue1sim.clubs import load_clubs; from ligue1sim.season import CLUBS_PATH
from v2engine import match
def un(k):
    L={}
    def obs(*a):
        for x in a:
            if isinstance(x,list) and x and hasattr(x[0],'condition'): L.update({p.name+p.team:(p.poste,p.condition.energy) for p in x})
    c=load_clubs(CLUBS_PATH,'Ligue 1'); random.seed(20260923+k); match.simulate_match(c[(2*k)%len(c)],c[(2*k+1)%len(c)],observer=obs,record_every=50); return list(L.values())
from concurrent.futures import ProcessPoolExecutor
if __name__=='__main__':
    D=defaultdict(list)
    with ProcessPoolExecutor(4) as e:
        for r in e.map(un,range(4)): [D[p].append(v) for p,v in r]
    print({p:round(st.fmean(v),3) for p,v in sorted(D.items())})
