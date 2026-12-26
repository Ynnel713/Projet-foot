"""Une passe adverse est-elle jamais jugée « déjà lue » grâce à une passe précédente du même passeur ? 16 matchs, sans effet sur le jeu."""
import os,sys; sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"src")]
import scripts.processus
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
def one(i):
    from ligue1sim.clubs import load_clubs
    from ligue1sim.season import CLUBS_PATH
    from v2engine import gardien, match
    import random
    from v2engine.flux import seed_streams
    clubs=load_clubs(CLUBS_PATH,"Ligue 1"); n=Counter(); last={}; real=gardien.has_read_pass
    def spy(p,ball,now):
        before=ball.keeper_reads.get(p.name); out=real(p,ball,now); after=ball.keeper_reads.get(p.name)
        if after is not None and before is None: n["passes"]+=1
        if before is not None and after is before and now-last.get(p.name,now)>0.15: n["restée d'une autre action"]+=1; n[f"trou {now-last[p.name]:.1f} s"]+=1
        last[p.name]=now; return out
    gardien.has_read_pass=spy
    random.seed(9000+i); seed_streams(9000+i)
    match.simulate_match(clubs[(2*i)%len(clubs)],clubs[(2*i+1)%len(clubs)],duration_minutes=90.0)
    return n
if __name__=="__main__":
    t=Counter()
    with ProcessPoolExecutor(16) as p:
        for r in p.map(one,range(16)): t+=r
    print(dict(t))
