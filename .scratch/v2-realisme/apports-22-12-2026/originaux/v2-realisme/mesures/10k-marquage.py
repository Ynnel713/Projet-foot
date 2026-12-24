import json,glob,sys,math,statistics as S
d=sys.argv[1]
for v in ("base","elite","ligne","marq40"):
    R={"<25 m du but":[0,[],[],0],"25-40 m":[0,[],[],0]}
    for f in glob.glob(f"{d}/{v}-*.json"):
        for r in json.load(open(f))["rows"]:
            if v=="elite" and r["team"]!="home": continue
            for a in r["at"]:
                if a[0]==r["h"]: continue
                g=math.hypot(a[2],a[3]-34); k="<25 m du but" if g<=25 else "25-40 m" if g<=40 else None
                if not k: continue
                q=R[k]; q[0]+=1; near=min(math.hypot(a[2]-b[2],a[3]-b[3]) for b in r["df"]); 
                m=[b for b in r["df"] if b[4]=="marquage" and b[5]==a[0]]
                if m: q[1].append(math.hypot(a[2]-m[0][2],a[3]-m[0][3])); q[2].append((m[0][8],a[4],m[0][9]))
                q[3]+=near>5
    for k,q in R.items():
        print(v,k,"n",q[0],"| a un marqueur",round(100*len(q[1])/q[0]),"% | marqueur a",round(S.median(q[1]),1) if q[1] else None,"m (median), a 5 m+",round(100*sum(x>5 for x in q[1])/max(1,len(q[1]))),"% | intensite mediane",round(S.median(x[2] for x in q[2]),2) if q[2] else None,"| libre 5 m+",round(100*q[3]/q[0]),"%")
