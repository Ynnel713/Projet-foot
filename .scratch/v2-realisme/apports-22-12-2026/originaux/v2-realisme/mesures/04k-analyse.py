import json, sys, glob, statistics as st
G=[json.load(open(f)) for f in sorted(glob.glob(sys.argv[1]+"/p*.json"))]
grp=lambda q:"GK" if q=="GK" else "DC" if q=="DC" else "lateral" if q in("DD","DG","LB","RB","DL","DR","WBL","WBR","AILD","AILG") else "autre"
print("postes",sorted({q["poste"] for g in G for q in g["poss"]}))
P=[]
for g in G:
    L=g["poss"]
    for a,b in zip(L,L[1:]):
        a["dur"]=a["t1"]-a["t0"]; a["lost"]=b["team"]!=a["team"] and a["end"]!="shot" and b["t0"]-a["t1"]<10
        a["how"]="passe" if a["end"]=="pass" else "conduite/tacle"
        a["xga"]=sum(s[2] for s in g["shots"] if s[1]!=a["team"] and 0<=s[0]-a["t1"]<=15) if a["lost"] else 0
        a["xg0"]=sum(s[2] for s in g["shots"] if s[1]!=a["team"] and 0<=s[0]-a["t1"]<=15); a["shot"]=a["xga"]>0
        P.append(a)
for z,lo,hi in(("son tiers",0,35),("tout",0,106)):
  for k in("GK","DC","lateral","autre"):
    Q=[a for a in P if grp(a["poste"])==k and lo<=a["x0"]<hi and a["dec"]]
    if not Q: continue
    n=len(Q); nd=[x["dec"].count("dribble") for x in Q]
    print(f"{z:9} {k:8} poss={n:4} duree moy {st.mean(x['dur'] for x in Q):.1f}s med {st.median(x['dur'] for x in Q):.1f} >6s {sum(x['dur']>6 for x in Q)/n:.0%} | passe a la 1re decision {sum(x['dec'][0]=='pass' for x in Q)/n:.0%} | conduites/poss {st.mean(nd):.1f} | avance med {st.median(x['x1']-x['x0'] for x in Q):.1f} m, >15m {sum(x['x1']-x['x0']>15 for x in Q)/n:.0%} | gene 1re dec {st.mean(x['gene'][0] for x in Q):.2f} | perdu en conduisant {sum(x['lost'] and x['how']!='passe' for x in Q)/n:.0%} sur passe {sum(x['lost'] and x['how']=='passe' for x in Q)/n:.0%}")
print("perte dans son tiers (lieu x1<35): cout compte par le moteur / xG adverse reel 15 s")
for h in("conduite/tacle","passe"):
  for c0,c1 in((0,1),(2,3),(4,10),(0,10)):
    Q=[a for a in P if a["lost"] and a["x1"]<35 and a["how"]==h and c0<=a["cover"]<=c1]
    if Q: print(f"  {h:15} couverture {c0}-{c1}: n={len(Q):3} cout {st.mean(a['cost'] for a in Q):.3f} reel {st.mean(a['xga'] for a in Q):.3f} tir {sum(a['shot'] for a in Q)/len(Q):.0%}")
Q=[a for a in P if not a["lost"] and a["x1"]<35]; print("  temoin non perdu: xG adverse 15 s",round(st.mean(a["xg0"] for a in Q),3))
DD=[x for g in G for x in g["dec"] if not x["sp"] and x["x"]<35]
def share(Q,k,hz,f=0):
    c=0
    for x in Q:
        best=(-9,"")
        for kind,v,keep,cost,dist in x["opt"]:
            val=v-(1-keep)*(k-1)*cost
            if kind=="dribble" and hz>1:
                gk=(v+(1-keep)*cost)/keep; q=keep**hz; val=q*gk-(1-q)*k*cost
            best=max(best,(val,kind))
        c+=best[1]=="dribble"
    return c/len(Q)
print("part des decisions ou conduire est le meilleur choix REEL, son tiers")
for k in("GK","DC","lateral","autre"):
    Q=[x for x in DD if grp(x["poste"])==k]
    if not Q: continue
    pas=[max((o for o in x["opt"] if o[0]=="pass"),key=lambda o:o[2],default=None) for x in Q]; pas=[o for o in pas if o]
    dr=[next(o for o in x["opt"] if o[0]=="dribble") for x in Q]
    print(f"  {k:8} n={len(Q):4} choisi {sum(x['kind']=='dribble' for x in Q)/len(Q):.0%} | base {share(Q,1,1):.0%} | perte x3 {share(Q,3,1):.0%} x6 {share(Q,6,1):.0%} x10 {share(Q,10,1):.0%} | horizon 3s {share(Q,1,2):.0%} 4,5s {share(Q,1,3):.0%} | x3+3s {share(Q,3,2):.0%} x3+4,5s {share(Q,3,3):.0%} | garde conduite {st.mean(o[2] for o in dr):.2f} passe la plus sure {st.mean(o[2] for o in pas):.2f} ; gene>=.7 {sum(x['gene']>=.7 for x in Q)/len(Q):.0%}")
print("conduire = meilleur choix si la conduite vaut 'garder, puis jouer la meilleure passe actuelle, plus le terrain gagne'")
def suite(Q,k=1,bonus=0):
    c=0
    for x in Q:
        pv=[v-(1-kp)*(k-1)*co for kd,v,kp,co,_ in x["opt"] if kd!="dribble"]
        if not pv: c+=1; continue
        V=max(pv)
        best=max(kp*(V+((v+(1-kp)*co)/kp-x["here"]))-(1-kp)*k*co for kd,v,kp,co,_ in x["opt"] if kd=="dribble")
        c+=best>V
    return c/max(1,len(Q))
for nom,F in(("son tiers",lambda x:x["x"]<35),("milieu 35-70",lambda x:35<=x["x"]<70),("haut 70+",lambda x:x["x"]>=70)):
    A=[x for g in G for x in g["dec"] if not x["sp"] and F(x)]
    for k in("GK","DC","lateral","autre"):
        Q=[x for x in A if grp(x["poste"])==k]
        if len(Q)<20: continue
        libre=[x for x in Q if x["gene"]<.4]; serre=[x for x in Q if x["gene"]>=.7]
        print(f"  {nom:12} {k:8} n={len(Q):4} actuel {share(Q,1,1):.0%} -> {suite(Q):.0%} (perte x2,5 : {suite(Q,2.5):.0%}) | libre n={len(libre)} {share(libre,1,1) if libre else 0:.0%} -> {suite(libre):.0%} | presse n={len(serre)} {share(serre,1,1) if serre else 0:.0%} -> {suite(serre):.0%}")
import collections
print("clubs/joueurs distincts DC:",len({(i,q["n"]) for i,g in enumerate(G) for q in g["poss"] if q["poste"]=="DC"}))
print("dosage : part a de la suite (0 = moteur actuel, 1 = suite entiere), conduire = meilleur choix")
def dose(Q,a):
    c=0
    for x in Q:
        V=max((v for kd,v,*_ in x["opt"] if kd!="dribble"),default=-9)
        W=V if V>-9 else x["here"]; best=-9
        for kd,v,kp,co,_ in x["opt"]:
            if kd=="dribble":
                g=(v+(1-kp)*co)/kp-x["here"]
                best=max(best,kp*((1-a)*x["here"]+a*W+g)-(1-kp)*co)
        c+=best>V
    return c/max(1,len(Q))
A=[x for g in G for x in g["dec"] if not x["sp"]]
for nom,Q in(("DC tiers",[x for x in A if x["poste"]=="DC" and x["x"]<35]),("DC tiers libre (gene<.4)",[x for x in A if x["poste"]=="DC" and x["x"]<35 and x["gene"]<.4]),("DC tiers presse (>=.7)",[x for x in A if x["poste"]=="DC" and x["x"]<35 and x["gene"]>=.7]),("GK tiers",[x for x in A if x["poste"]=="GK" and x["x"]<35]),("autre haut 70+",[x for x in A if grp(x["poste"])=="autre" and x["x"]>=70])):
    print(f"  {nom:26} n={len(Q):4} "+" ".join(f"a={a}: {dose(Q,a):.0%}" for a in(0,.25,.5,.75,1)))
