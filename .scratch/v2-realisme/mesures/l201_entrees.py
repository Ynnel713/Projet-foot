import os,sys,random,math
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"src")]
import scripts.processus
from concurrent.futures import ProcessPoolExecutor
from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from v2engine import match
def play(i):
    clubs=load_clubs(CLUBS_PATH,"Ligue 1"); hist=[]; out=[]
    def obs(t,players,ball,team):
        h=next((p for p in players if p.name==ball.holder),None)
        gk={p.team:p for p in players if p.poste=="GK"}
        snap=dict(t=t,h=h.name if h else None,rec=ball.receiving,b=(ball.position.x,ball.position.y),down=dict(ball.down_until_s),
                  gk={k:(g.position.x,g.position.y) for k,g in gk.items()},
                  rivals=[(p.poste,p.position.x,p.position.y,p.name) for p in players if h and p.team!=h.team], team=h.team if h else None,
                  pos=(h.position.x,h.position.y) if h else None, drib=bool(ball.dribble))
        if team is not None and ball.log.events[-1].detail=="balle au pied":
            who=ball.last_toucher; run=[s for s in hist if s["h"]==who]
            j=len(hist)-1
            while j>=0 and hist[j]["h"]==who: j-=1
            poss=hist[j+1:]
            if poss:
                a=poss[0]; gx=105 if team=="home" else 0; opp="away" if team=="home" else "home"
                def g(s): 
                    k=s["gk"][opp]; return dict(gk_but=round(abs(gx-k[0]),1),gk_por=round(math.dist(k,s["pos"]),1),por_but=round(math.hypot(gx-s["pos"][0],34-s["pos"][1]),1),
                                     ausol=s["t"]<max([v for n,v in s["down"].items() if any(r[0]=="GK" and r[3]==n for r in s["rivals"])] or [0]))
                mind=min(math.dist(s["gk"][opp],s["b"]) for s in poss)
                close=[s for s in poss if math.dist(s["gk"][opp],s["b"])<1.5]
                prev=ball.log.events[-6:-1]
                out.append((i,round(t,1),who[:14],"duree",round(t-a["t"],1),"debut",g(a),"fin",g(poss[-1]),"gk-ballon min",round(mind,1),"dont<1.5m",len(close),"evt",[(e.kind,e.detail) for e in prev[-3:]]))
        hist.append(snap)
        del hist[:-600]
    random.seed(20260923+i)
    match.simulate_match(clubs[(2*i)%len(clubs)],clubs[(2*i+1)%len(clubs)],duration_minutes=90.0,observer=obs)
    return out
if __name__=="__main__":
    with ProcessPoolExecutor(18) as p:
        for r in p.map(play,range(9400,9418)):
            for x in r: print(*x)
