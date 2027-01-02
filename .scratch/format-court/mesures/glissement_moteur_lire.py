import json,sys,statistics as st,collections
S='/tmp/claude-0/s/603955549624/scratchpad/m2'; V=json.load(open(S+'-reel.json')); M=json.load(open(S+'-moteur.json'))
m=lambda v:f"{st.fmean(v):6.1f}" if v else '     -'
print("milieux (rangs 5-8 en profondeur) ballon à 45-65 m, rangés depuis le ballon ; ballon côté depuis")
def mil(r,i=3):
    c=1 if r[1]>=34 else -1; O=sorted(r[3],key=lambda j:-j[i])[4:8]; return sorted(((j[i+1]-34)*c,j) for j in O)[::-1]
B=((0,1),(1,3),(3,6),(6,99))
for lo,hi in B:
    f=lambda Z:[r for g in Z for r in g if 45<=r[0]<65 and abs(r[1]-34)>=24 and lo<=r[2]<hi]
    P=f(V);Q=f(M); print(f"{lo}-{hi}s réel {len(P):5}",*[m([mil(r)[k][0] for r in P]) for k in range(4)],f"| moteur {len(Q):5}",*[m([mil(r)[k][0] for r in Q]) for k in range(4)],"| places",*[m([mil(r,5)[k][0] for r in Q]) for k in range(4)])
print("joueur qui a la 1re puis la 2e place de milieu : écart en largeur (joueur - place), cible - place, par rôle et temps")
for k in(0,1,2):
    G=collections.defaultdict(list)
    for g in M:
        for r in g:
            if 45<=r[0]<65 and abs(r[1]-34)>=24:
                c=1 if r[1]>=34 else -1; j=mil(r,5)[k][1]; G[j[2]].append((r[2],(j[4]-j[6])*c,(j[8]-j[6])*c,j[3]-j[5]))
    n=sum(map(len,G.values()))
    for ro,v in sorted(G.items(),key=lambda a:-len(a[1])): print(f" {k+1}e {ro:14}{len(v)/n:5.0%} écart {m([a[1] for a in v])} ; cible {m([a[2] for a in v])} ; profondeur {m([a[3] for a in v])} |",*[f"{lo}-{hi}s {m([a[1] for a in v if lo<=a[0]<hi])} ({sum(lo<=a[0]<hi for a in v)})" for lo,hi in B])
print("part suivie par poste : joueur, place")
C={'DC':'centraux','LB':'latéraux','RB':'latéraux','LWB':'latéraux','RWB':'latéraux','MDC':'axiaux','MC':'axiaux','MOC':'axiaux','BU':'pointe','ATT':'pointe'}
T=collections.defaultdict(lambda:collections.defaultdict(list))
for a,g in enumerate(M):
    for r in g:
        if 20<=r[0]<85:
            for j in r[3]: T[C.get(j[1],'côté '+j[1])][(a,j[0])].append((r[1],j[4],j[6],j[2]))
for p,d in sorted(T.items()):
    o=[]
    for i in(1,2):
        n=e=0
        for v in d.values():
            if len(v)<100: continue
            b=st.fmean(x[0] for x in v); y=st.fmean(x[i] for x in v); n+=sum((x[0]-b)*(x[i]-y) for x in v); e+=sum((x[0]-b)**2 for x in v)
        o.append(n/e if e else 0)
    print(f"  {p:12} {len(d):3} joueurs : {o[0]:.2f} {o[1]:.2f} ; rôles {dict(collections.Counter(x[3] for v in d.values() for x in v).most_common(5))}")
