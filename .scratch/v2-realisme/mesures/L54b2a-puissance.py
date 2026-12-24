# demi-largeurs attendues a 100 matchs, sans afficher les moyennes
import json,sys; sys.path.insert(0,'.')
import numpy as np
from scripts import sonde_derniere_ligne as s
from scripts.sonde_ligne_reelle import interval
e=json.load(open(sys.argv[1],encoding='utf-8'))["matchs"]; r=json.load(open(sys.argv[2],encoding='utf-8'))
h=lambda v,k=1.: (interval(v)[2]-interval(v)[1])/2*k
k=(len(e)/100)**.5
for m in (s.LAG,s.GAP):
    x,n,p=s.excess_parts(e,r["skillcorner"],m,s.MAIN); g,q=s.mechanisms(n,p)
    print(m,"exces (moteur 18 matchs + reel) +-%.2f m ; mecanismes, a 100 matchs, +-%.2f m au plus"%(h(x),max(h(q[:,i],k) for i in range(len(g)) if "forme" not in g[i])))
keys,tab=s.place_table(e,s.MAIN,"écart"); d=[i for i,(a,b) in enumerate(keys) if a in s.RUNNING and b=="descend"]
print("place qui descend, a 100 matchs : +-%.3f m"%h(tab[:,d].sum(axis=1),k))
for src,read in (("skillcorner","métier"),("skillcorner","métier, tous vus"),("metrica","quatre derniers")):
    o=s.rhythm(e,r[src],read); a,b=o["défenseurs"]; print("rythme",src,read,o["cas"],"ecart +-%.1f points (18 matchs moteur)"%(100*h(a-b)))
c={}
for x in e:
    for a,v in x["partage"].items():
        if a.startswith("place|") and a.endswith("|n"): c[a.split("|")[3]]=c.get(a.split("|")[3],0)+v
print("mouvements atteints",c); print("controle",sum(x["contrôle"][0] for x in e),max(x["contrôle"][1] for x in e))
