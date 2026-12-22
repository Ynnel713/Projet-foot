import json,glob,math
for v in("base","ligne"):
    d=[];per=[]
    for f in sorted(glob.glob(v+"-*.json")):
        e=[]
        for r in json.load(open(f))["rows"]:
            at={p[0]:p for p in r["at"]}
            for x in r["df"]:
                if x[4]=="marquage" and x[5] in at:
                    a=at[x[5]]
                    if math.hypot(a[2],a[3]-34)<=25: e.append(math.hypot(a[2]-x[2],a[3]-x[3]))
        d+=e;per.append(round(100*sum(z>=5 for z in e)/len(e)) if e else None)
    print(v,"marqueurs, attaquant a 25 m ou moins : n",len(d),"| a 5 m ou plus",round(100*sum(z>=5 for z in d)/len(d)),"% par extrait",per,"| mediane",round(sorted(d)[len(d)//2],1),"m")
