"""Ombre, jeu inchangé : que déciderait le gardien s'il ne lisait qu'une part de l'élan des adversaires ? 18 matchs."""
import os,sys; sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"src")]
import scripts.processus
from concurrent.futures import ProcessPoolExecutor
from collections import Counter,defaultdict
SEED=9100
def one(i):
    import random
    from dataclasses import replace
    from ligue1sim.clubs import load_clubs
    from ligue1sim.season import CLUBS_PATH
    from v2engine import gardien, match, decision
    from v2engine.condition import effective_rating
    clubs=load_clubs(CLUBS_PATH,"Ligue 1"); real=gardien.race; ep={}; done=[]; notes={}
    sh={n:min(1.0,decision._curve(n,decision._ANTICIPATION_SHARE)) for n in (11,40,55,70,85)}
    def race(p,ball,players,engaged=False,rival_lead_s=0.0,now_s=float("inf")):
        out=real(p,ball,players,engaged,rival_lead_s,now_s)
        notes[p.name]=effective_rating(p,"Anticipation")
        e=ep.get(p.name)
        if e is None or now_s-e["last"]>0.35:
            if e: done.append(e)
            e=ep[p.name]={"go":{}, "note":notes[p.name]}
        e["last"]=now_s
        if out.rush and "vrai" not in e["go"]: e["go"]["vrai"]=(now_s,out.keeper_s-out.rival_s,out.keeper_s)
        for k,share in list(sh.items())+[("sienne",decision.anticipation_share(p))]:
            if k in e["go"]: continue
            seen=[replace(q,velocity=q.velocity*share) if q.team!=p.team and q.poste!="GK" else q for q in players]
            r=real(p,ball,seen,False,0.0,now_s)
            if r.rush:
                t=real(p,ball,players,False,0.0,now_s); e["go"][k]=(now_s,t.keeper_s-t.rival_s,t.keeper_s)
        return out
    gardien.race=race; random.seed(SEED+i)
    try: match.simulate_match(clubs[(2*i)%len(clubs)],clubs[(2*i+1)%len(clubs)],duration_minutes=90.0)
    finally: gardien.race=real
    done+=ep.values()
    return done
if __name__=="__main__":
    n=18; E=[]
    with ProcessPoolExecutor(18) as p:
        for r in p.map(one,range(n)): E+=r
    ns=sorted(e["note"] for e in E); print("notes Anticipation gardiens (effectives) q10/50/90",[round(ns[int(q*len(ns))]) for q in (.1,.5,.9)])
    print("départs réels par match",round(sum("vrai" in e["go"] for e in E)/n,2))
    for k in (11,40,55,70,85,"sienne"):
        c=Counter()
        for e in E:
            v,j=e["go"].get("vrai"),e["go"].get(k)
            if j is None: c["manqué (ne part jamais)"]+=v is not None; continue
            if v is None or j[0]<v[0]-1e-6:
                lead=j[1]  # > 0 : l'adversaire est vraiment devant
                c["à tort, adversaire devant de plus de 0,3 s" if lead>0.3 else "à tort, devancé de 0 à 0,3 s" if lead>0 else "premier, sans sa marge"]+=1
                c["dont le vrai part plus tard"]+=v is not None and lead>0
            elif j[0]>v[0]+1e-6: c["part plus tard"]+=1
            else: c["identique"]+=1
        print(k,{a:round(b/n,2) for a,b in sorted(c.items())})
