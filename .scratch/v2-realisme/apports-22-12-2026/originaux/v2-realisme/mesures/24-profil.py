import sys, json, random; sys.path.insert(0,".")
import scripts.measure_v2 as M, v2engine.match as m
from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from ligue1sim.lineup import pick_best_formation
SETS={"x":sys.argv[4].split(",")}
i=int(sys.argv[1]); mins=float(sys.argv[2]); clubs=load_clubs(CLUBS_PATH,"Ligue 1"); out={}
for nom,S in SETS.items():
    # meme affiche dans les deux sens : i pair/impair
    k=7+i//2; home,away=clubs[(2*k)%len(clubs)],clubs[(2*k+1)%len(clubs)]; high="home" if i%2==0 else "away"
    team={p.name:"home" for p in pick_best_formation(home).players}; team.update({p.name:"away" for p in pick_best_formation(away).players})
    un=[M._force_attribute(a,high,team) for a in S]; random.seed(20260923+k)
    pos={"home":0,"away":0}
    def obs(now,players,ball,sc):
        h=next((q.team for q in players if q.name==ball.holder),None)
        if h: pos[h]+=1
    t=m.simulate_match(home,away,duration_minutes=mins,observer=obs)
    for u in reversed(un): u()
    r={}
    for lv,tm in(("haut",high),("bas","away" if high=="home" else "home")):
        sh=[s for s in t.shots if s.team==tm]
        r[lv]=dict(tirs=len(sh),xg=sum(getattr(s,"xg",0) or 0 for s in sh),buts=sum(s.outcome=="but" for s in sh),pos=pos[tm])
    out[nom]=r
json.dump(out,open(sys.argv[3],"w"))
