import sys; sys.path.insert(0,'.')
import scripts.processus, json
from concurrent.futures import ProcessPoolExecutor
from scripts import sonde_derniere_ligne as s
def f(i): 
    r=s.play(i,15.0); return i,r["contrôle"],r["empreinte"],len(r["rythme"]),sum(v for k,v in r["partage"].items() if k.startswith("retard|25") and k.endswith("|n"))
if __name__=="__main__":
    with ProcessPoolExecutor(8) as p:
        for x in p.map(f,range(8)): print(x)
