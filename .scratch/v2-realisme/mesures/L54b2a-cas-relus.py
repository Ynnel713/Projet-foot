# cas relus a la main : positions, places et cibles brutes, sans passer par le partage
import sys; sys.path.insert(0,'.')
import statistics
from scripts import sonde_derniere_ligne as s, rapport_defensif as rd
from v2engine.defense import own_goal
from v2engine.situation import DEFENSE_PLACEE
out=[]
old=s.LineProbe.split
def split(self,team,names):
    parts=old(self,team,names); g=own_goal(team)
    if len(out)<400:
        rows=[]
        for p in self.players:
            if p.name in names:
                b,n=self.decided[p.name]
                rows.append((p.name,p.poste,abs(p.position.x-g.x),self.intent[p.name][0],abs(self.target[p.name].x-g.x),abs(self.bloc.reference(p,b,DEFENSE_PLACEE,n).x-g.x),self.bloc.depth_cover.get(team)==p.name,parts[p.name][3],[round(x,2) for x in parts[p.name][0]]))
        out.append((round(self.now_s,1),abs(self.ball_position.x-g.x),self.bloc.lines[team],rows))
    return parts
s.LineProbe.split=split
s.play(5,14.0)
near=[o for o in out if 25<=o[1]<40]
for o in (near[3],near[len(near)//2],near[-3]):
    d=sorted(r[2] for r in o[3]); print(f"t={o[0]} s, ballon a {o[1]:.1f} m, ligne {o[2]:.1f} m, retard {statistics.median(d)-d[0]:.2f} m")
    for r in sorted(o[3],key=lambda r:r[2]): print(f"  {r[0]} ({r[1]}) a {r[2]:.2f} m, role {r[3]}, cible {r[4]:.2f}, place {r[5]:.2f}, couvreur {r[6]}, place {r[7]} ; termes {r[8]}")
