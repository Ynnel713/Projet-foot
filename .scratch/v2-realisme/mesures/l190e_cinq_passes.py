"""Cinq passes de chaque côté : place lue dans la sonde contre place brute."""
import sys, json, random
sys.path.insert(0,'.')
import scripts.processus
from scripts import sonde_offre_choix as oc, sonde_choix_passeur as cp, sonde_espace_receveur as se, suivi_reel as sr
C=cp.C
real=json.load(open(sys.argv[1]))["matchs"][0]; mid=real["match"]
raw={}
ev=se.possessions(mid); ground=cp.aimed_passes(ev,se.ball_heights(mid))
pick=ground[40:45]; frames={g[0] for g in pick}
meta=json.load(open(sr.DATA_DIR/"skillcorner"/mid/f"{mid}_match.json")); home={str(p["id"]) for p in meta["players"] if p["team_id"]==meta["home_team"]["id"]}
for line in open(sr.DATA_DIR/"skillcorner"/mid/f"{mid}_tracking_extrapolated.jsonl"):
    d=json.loads(line)
    if d["frame"] in frames: raw[d["frame"]]=(d["period"],{str(p["player_id"]):(p["x"],p["y"]) for p in d["player_data"]})
print("réel, match",mid,"côtés",meta["home_team_side"])
for st,a,b,k in pick:
    per,m=raw[st]; one=[o for o in real["passes"]["0"]]
    sign=(1 if meta["home_team_side"][per-1]=="left_to_right" else -1)*(1 if a in home else -1)  # attaque vers x croissant : gauche = y brut > 0
    exp=(round(-sign*m[b][1],1),round(-sign*m[a][1],1))
    hit=[c for o in one for c in o["candidats"] if c[0]==1 and abs(c[C["côté"]]-exp[0])<.06 and abs(c[C["côté du passeur"]]-exp[1])<.06]
    print(" image",st,"receveur, passeur bruts",m[b],m[a],"-> attendu",exp,"sonde",[(c[C["côté"]],c[C["côté du passeur"]],c[C["avance"]]) for c in hit][:1])
probe=oc.OfferProbe(12100); seen={}
from ligue1sim.clubs import load_clubs
def watch(now,players,ball,_): pass
out=se.play(12100,6.0,collector=probe,keep_cases=False)
orig=probe.passes[:5]
log=[]; real_settle=oc.OfferProbe.settle
def settle(self,h,men,now):
    o=self.open; up=self.up; n=len(self.passes); real_settle(self,h,men,now)
    if not up and len(self.passes)>n and len(log)<5:
        w=h if self.passes[-1]["reçue"] else o[1]; c=next(x for x in self.passes[-1]["candidats"] if x[0]==1)
        log.append((o[0],o[2][o[0]][:3],w,o[2][w][:3],"sonde",c[C["côté"]],c[C["côté du passeur"]],c[C["avance"]]))
oc.OfferProbe.settle=settle
se.play(12100,3.0,collector=oc.OfferProbe(12100))
print("moteur"); [print(" ",x) for x in log]
rows=json.load(open(sys.argv[1]))["matchs"]
print("cas D-59 réels", oc.portrait(rows)["cas de D-59"][0])
