import json, sys, glob, random, statistics as s, collections
R=[]
for f in sorted(glob.glob(sys.argv[1]+"/p*.json")):
    for r in json.load(open(f)): r["m"]=f; R.append(r)
recul=lambda o:o[0]=="pass" and o[2]<=-10
long_=lambda o:recul(o) and o[3]>=15
best=lambda r:max(o[1] for o in r["opt"])
ch=lambda r:r["opt"][r["c"]]
allp=[r for r in R if ch(r)[0]=="pass"]
print(f"decisions {len(R)}, passes {len(allp)}, passes reculant de 10 m et plus {sum(recul(ch(r)) for r in allp)/len(allp):.1%}")
def bloc(nom,Q):
    P=[r for r in Q if ch(r)[0]=="pass"]; B=[r for r in P if recul(ch(r))]
    if not B: print(nom,"aucune"); return
    vrai=sum(recul(max(r["opt"],key=lambda o:o[1])) for r in B)
    n=collections.Counter(max(r["opt"],key=lambda o:o[1])[0] for r in B)
    pos=len({(r["m"],r["pid"]) for r in Q})
    print(f"{nom}: decisions {len(Q)}, possessions {pos}, passes {len(P)}, retrait>=10 m {len(B)} ({len(B)/len(P):.0%} des passes, {len(B)/pos:.0%} des possessions), dont >=15 m de long {sum(long_(ch(r)) for r in B)}")
    print(f"   le retrait etait la meilleure option reelle {vrai/len(B):.0%} ; quasi equivalente (<10 % perdu) {sum(r['gap']<.1 for r in B)/len(B):.0%} ; valeur perdue mediane {s.median(r['gap'] for r in B):.0%} ; >50 % perdu {sum(r['gap']>.5 for r in B)/len(B):.0%} ; meilleure option etait {dict(n)}")
    print(f"   vers MDC/DC/GK {sum(ch(r)[4] in('MDC','DC','GK') for r in B)/len(B):.0%} ; options {s.mean(len(r['opt']) for r in B):.1f} ; Decisions med {s.median(r['dec'] for r in B):.0f} (toutes {s.median(r['dec'] for r in Q):.0f}) ; gene moy {s.mean(r['gene'] for r in B):.2f} (toutes {s.mean(r['gene'] for r in Q):.2f}) ; erreur moy {s.mean(r['err'] for r in B):.2f}")
H=[r for r in R if r["x"]>=70]
V=sorted(best(r) for r in H); seuil=V[len(V)//2]
F=[r for r in H if best(r)>=seuil]
bloc("haut (70 m+)",H); bloc(f"haut et bonne situation (valeur >= {seuil:.3f})",F); bloc("surface/abords (85 m+)",[r for r in R if r["x"]>=85])
for lo,hi in((0,60),(60,75),(75,100)): bloc(f"  bonne situation, Decisions {lo}-{hi}",[r for r in F if lo<=r["dec"]<hi])
for g0,g1 in((0,.4),(.4,.7),(.7,1.01)): bloc(f"  bonne situation, gene {g0}-{g1}",[r for r in F if g0<=r["gene"]<g1])
rng=random.Random(1)
def sim(Q,mode,N=60):
    """part des possessions finissant par un retrait >=10 m perdant plus de 30 % de valeur, et taux de bon choix"""
    poss=collections.defaultdict(list)
    for r in Q: poss[(r["m"],r["pid"])].append(r)
    bad=good=tot=dec=pas=0
    for _ in range(N):
        for L in poss.values():
            tot+=1; keep={}
            for r in L:
                b=best(r); sg=r["err"]*max(abs(b),1e-3)
                dr=max((o for o in r["opt"] if o[0]=="dribble"),key=lambda o:o[1],default=None)
                O=([dr] if dr else [])+[o for o in r["opt"] if o[0]!="dribble"]
                res=[]
                for o in O:
                    key=(o[0],o[4],round(o[2]/12)) if mode=="garde" else None
                    e=keep.setdefault(key,rng.gauss(0,1)) if mode=="garde" else rng.gauss(0,1)
                    k=0 if mode=="sans" else 1
                    if mode=="propre": sg2=r["err"]*max(abs(o[1]),1e-3)
                    elif mode=="reduite": sg2=sg*.5
                    else: sg2=sg
                    res.append((o[1]+k*e*sg2,o))
                o=max(res,key=lambda t:t[0])[1]; dec+=1; good+=(b-o[1])/max(abs(b),1e-9)<.1
                if o[0]=="pass": pas+=1
                if recul(o) and (b-o[1])/max(abs(b),1e-9)>.3: bad+=1
                if o[0]!="dribble": break
    return f"retraits mauvais {bad/tot:.1%} des possessions, {bad/max(1,pas):.0%} des passes ; bon choix {good/dec:.0%}"
for nom,Q in(("bonne situation",F),("tout le terrain",R)):
    print(nom); [print("  ",k,sim(Q,k,60 if Q is F else 8)) for k in("actuel","sans","garde","propre","reduite")]
print("--- hors conduite")
for nom,Q in(("haut 70+",H),("bonne situation",F)):
    B=[r for r in Q if recul(ch(r))]; gaps=[]; first=0
    for r in B:
        N=[o[1] for o in r["opt"] if o[0]!="dribble"]; b=max(N); g=(b-ch(r)[1])/max(abs(b),1e-9); gaps.append(g); first+=g<1e-9
    print(nom,f"n={len(B)} ; retrait meilleure passe/tir {first/len(B):.0%}, a moins de 10 % {sum(g<.1 for g in gaps)/len(B):.0%}, valeur perdue mediane {s.median(gaps):.0%}, >30 % perdu {sum(g>.3 for g in gaps)/len(B):.0%}")
    print("   cibles",collections.Counter(ch(r)[4] for r in B).most_common(), "auteurs",collections.Counter(r["poste"] for r in B).most_common(6))
    print("   recul median",round(s.median(-ch(r)[2] for r in B),1),"m, longueur mediane",round(s.median(ch(r)[3] for r in B),1),"m ; une option passe/tir valant 2x mieux existait", f"{sum(max(o[1] for o in r['opt'] if o[0]!='dribble')>2*max(ch(r)[1],1e-4) for r in B)/len(B):.0%}")
    print("   retraits disponibles par decision",round(s.mean(sum(recul(o) for o in r["opt"]) for r in Q),1),"sur",round(s.mean(len(r["opt"]) for r in Q),1),"options ; decisions par possession",round(len(Q)/len({(r['m'],r['pid']) for r in Q}),1), "; plan tenu",sum(r["plan"]=="tenu" for r in B),"mode",collections.Counter(str(r["mode"]) for r in B))
def simnd(Q,mode,N=60):
    bad=pas=0
    for _ in range(N):
        for r in Q:
            O=[o for o in r["opt"] if o[0]!="dribble"]
            if len(O)<2: continue
            b=max(o[1] for o in O); sg=r["err"]*max(abs(b),1e-3)
            o=max(O,key=lambda o:o[1]+rng.gauss(0,1)*(sg if mode=="actuel" else r["err"]*max(abs(o[1]),1e-3) if mode=="propre" else sg*.5)); pas+=1; bad+=recul(o) and (b-o[1])/max(abs(b),1e-9)>.3
    return f"{bad/pas:.1%}"
print("sans conduite possible, retrait perdant >30 %, par decision, bonne situation:",{k:simnd(F,k) for k in("actuel","propre","reduite")})
