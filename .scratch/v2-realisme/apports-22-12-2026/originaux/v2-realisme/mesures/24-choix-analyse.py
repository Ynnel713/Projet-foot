import json,glob,sys,collections,statistics as s
R=[]
for f in sorted(glob.glob(sys.argv[1]+"/p*.json")):
    for r in json.load(open(f)): r["m"]=f; R.append(r)
val=lambda r:r["opt"][r["c"]][1]; best=lambda r:max(o[1] for o in r["opt"]); loss=lambda r:max(0,best(r)-val(r))
T=sum(map(loss,R)); print("decisions",len(R),"valeur perdue totale",round(T,2),"par equipe et 90 min",round(T/7/2*3,2))
def typ(r):
    b=max(r["opt"],key=lambda o:o[1])[0]; c=r["opt"][r["c"]]
    k=c[0] if c[0]!="pass" else "passe retrait" if c[2]<=-10 else "passe avant" if c[2]>=5 else "passe laterale"
    return f"{b} -> {k}"
C=collections.defaultdict(list)
for r in R:
    if loss(r)>.1*abs(best(r)): C[typ(r)].append(loss(r))
for k,v in sorted(C.items(),key=lambda kv:-sum(kv[1]))[:10]: print(f"  {k:28} n={len(v):4} part de la valeur perdue {sum(v)/T:.0%}")
for z,a,b in(("0-35",0,35),("35-70",35,70),("70-105",70,106)): print("  zone",z,f"{sum(loss(r) for r in R if a<=r['x']<b)/T:.0%} de la perte, {sum(a<=r['x']<b for r in R)/len(R):.0%} des decisions")
print("par Decisions : bon choix (<10 % perdu) ; erreur grossiere (>50 % perdu) ; perte moyenne / meilleure valeur")
for a,b in((0,55),(55,65),(65,72),(72,80),(80,100)):
    Q=[r for r in R if a<=r["dec"]<b]
    if Q: print(f"  {a}-{b}: n={len(Q)} joueurs {len({r['n'] for r in Q})} | {sum(r['gap']<.1 for r in Q)/len(Q):.0%} | {sum(r['gap']>.5 for r in Q)/len(Q):.0%} | {sum(map(loss,Q))/sum(abs(best(r)) for r in Q):.1%} | erreur {s.mean(r['err'] for r in Q):.2f}")
D=sorted({(r["n"],r["dec"]) for r in R},key=lambda t:t[1]); v=[d for _,d in D]; print("Decisions des joueurs: min",v[0],"q10",v[len(v)//10],"med",s.median(v),"q90",v[9*len(v)//10],"max",v[-1])
