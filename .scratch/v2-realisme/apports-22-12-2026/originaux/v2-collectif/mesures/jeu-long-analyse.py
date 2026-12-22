import json, sys, glob, statistics as st
R=[r for f in glob.glob(sys.argv[1]+"/p*.json") for r in json.load(open(f))]
V=["base","vision","air","air2nd","air2nd20","vis2nd20","perte3_base","perte3","perte3_air","perte3_air2nd"]
def best(r,v):
    L,S,D=r[v]; return L is not None and L[0]>max(S[0] if S else -9,D)
def show(t,Q):
    if not Q: return
    P=[r for r in Q if r["kind"]=="pass"]
    print(f"{t:26} n={len(Q):5} passes={len(P):4} longues jouees={sum((r['d']or 0)>32 for r in P):3} cond={sum(r['kind']=='dribble' for r in Q)/len(Q):.0%} | long existe {sum(r['nlong']>0 for r in Q)/len(Q):.0%} vu {sum(r['nseen']>0 for r in Q)/len(Q):.0%} | long = meilleur: "+" ".join(f"{v}={sum(best(r,v) for r in Q)/len(Q):.1%}" for v in V))
show("sa moitie",R)
T=[r for r in R if r["x"]<35]; show("son tiers",T)
for a,b in((0,.01),(.01,.4),(.4,.7),(.7,1.01)): show(f"tiers gene {a}-{b}",[r for r in T if a<=r["gene"]<b])
for k in("GK","DC"): show("tiers "+k,[r for r in T if r["poste"]==k])
DC=[r for r in T if r["poste"]=="DC"]
for a,b in((0,55),(55,65),(65,75),(75,100)): show(f"DC Passing {a}-{b}",[r for r in DC if a<=r["passing"]<b])
print("portee Vision mediane",{k:round(st.median([r["vis"] for r in T if r["poste"]==k]),1) for k in("GK","DC")})
for v in("vision","air"):
    X=[r for r in T if r[v][0] and r[v][1]]
    print(v,"mediane reussite/valeur longue",[round(st.median(r[v][0][j] for r in X),4) for j in(1,0)],"courte",[round(st.median(r[v][1][j] for r in X),4) for j in(1,0)],"conduite",round(st.median(r[v][2] for r in X),4))
