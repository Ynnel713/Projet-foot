import json,sys,os,statistics as st
sys.path.insert(0,os.getcwd())
import numpy as np
from scripts import sonde_marqueur as m, rapport_defensif as rd, sonde_derniere_ligne as dl
from collections import Counter
rows=json.load(open(sys.argv[1],encoding="utf-8"))["matchs"]
names=["tel quel","aligné tous","place tous","place, attaquant derrière la ligne","place, cible reculée (terme<0)","aligné, attaquant derrière la ligne","aligné, terme<0","place exacte ligne des places?"]
tot=np.zeros(8); n=0; who=Counter(); marks=Counter(); nm=[];trs=[];ys=[]
for r in rows:
    for f in r["images"]:
        if rd.band(f[3])!=dl.MAIN: continue
        b=m.back_men(f[5])
        if not b: continue
        att={a[0]:a[1] for a in f[6]}
        n+=1; o=sorted(b,key=lambda x:x[1]); who[o[0][5]]+=1
        nb=sum(x[5]==m.MARK for x in b); marks[nb]+=1
        L={x[0]:st.median(y[1] for y in b if y is not x) for x in b}
        mk=lambda x:x[5]==m.MARK
        beh=lambda x:mk(x) and x[6] in att and att[x[6]]<L[x[0]]
        for x in b:
            if mk(x): trs.append(x[7]); ys.append(x[1]-L[x[0]])
        v=[[x[1] for x in b],[L[x[0]] if mk(x) else x[1] for x in b],[x[1]-x[7]*mk(x) for x in b],[x[1]-x[7]*beh(x) for x in b],[x[1]-x[7]*(mk(x) and x[7]<0) for x in b],[L[x[0]] if beh(x) else x[1] for x in b],[L[x[0]] if mk(x) and x[7]<0 else x[1] for x in b],[0,0]]
        tot+=[m.lag(q) for q in v]
print(n); 
for a,b in zip(names,tot/n): print(f"{a}: {b:.2f}  gain {tot[0]/n-b:+.2f}")
print("plus reculé:",[(k,round(v/n,3)) for k,v in who.most_common()]); print("marqueurs dans la ligne:",sorted((k,round(v/n,2)) for k,v in marks.items()))
print("terme rôle (cible-place) quantiles",np.quantile(trs,[.1,.25,.5,.75,.9]).round(1)," y marqueurs",np.quantile(ys,[.1,.25,.5,.75,.9]).round(1), len(trs))
