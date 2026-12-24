import json,glob,math,statistics as S
for v in("base","ligne"):
    ahead=[];behind=[];shots=[];per=[];mk=[];fr=[]
    for f in sorted(glob.glob(v+"-*.json")):
        j=json.load(open(f));a=[]
        for r in j["rows"]:
            h=next(p for p in r["at"] if p[0]==r["h"])
            if h[2]<25 and r["line"] is not None: a.append(r["line"]>h[2]); behind.append(sum(d[2]<h[2] for d in r["df"]))
            for p in r["at"]:
                if p[0]!=r["h"] and 25<=math.hypot(p[2],p[3]-34)<40: mk.append(any(d[4].startswith("marqu") and d[5]==p[0] for d in r["df"])); fr.append(min(math.hypot(p[2]-d[2],p[3]-d[3]) for d in r["df"])>=5)
        ahead+=a;per.append(round(100*S.mean(a)) if a else None);shots+=[s for s in j["shots"] if s[1]<30]
    p=lambda l:round(100*S.mean(l)) if l else None
    print(v,"instants ballon<25 m",len(ahead),"| ligne prevue devant le ballon",p(ahead),"% par extrait",per,"| defenseurs derriere",round(S.mean(behind),1),"| tirs <30 m",len(shots),"dont <=1 defenseur",p([s[3]<=1 for s in shots]),"% | buts",sum(s[5]=="but" for s in shots),"| attaquants 25-40 m marques",p(mk),"% libres 5 m+",p(fr),"%")
import collections
print(collections.Counter(d[4] for f in glob.glob("base-*.json") for r in json.load(open(f))["rows"] for d in r["df"]))
P=[p for f in glob.glob("base-*.json") for p in json.load(open(f))["poss"]]
for nom,s in(("GK",("GK",)),("DC",("DC",)),("Lat",("LB","RB","LWB","RWB"))):
    q=[p for p in P if p["poste"] in s and p["x0"]<35]
    if q: d=[p["t1"]-p["t0"] for p in q]; print(nom,len(q),"duree moy",round(S.mean(d),1),"s | >6 s",round(100*S.mean(x>6 for x in d)),"% | avance mediane",round(S.median(p["x1"]-p["x0"] for p in q),1),"m")
n=0
for f in sorted(glob.glob("base-*.json")): j=json.load(open(f)); json.dump(j["dec"],open("p"+f[5:],"w")); n+=j["perdu"]
print("decisions non rattachees",n)
