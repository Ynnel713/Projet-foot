"""Passeur à 7 m ou moins d'un adversaire : où sont les partenaires trop libres ?"""
import sys;sys.path[:0]=[__import__("os").path.dirname(__import__("os").path.abspath(__file__))]
import amont, statistics as st
V=amont.charger(sys.argv[1]);X=amont.charger(sys.argv[2])
for a,b,z in ((-9,35,"ballon 35 premiers"),(35,70,"ballon milieu"),(70,120,"ballon 35 derniers")):
    A,B=([p for p in Q if p[0]<=7 and a<=p[1]<b] for Q in (V,X)); print("==",z,len(A),len(B))
    for lo,hi,d in ((-99,-8,"derrière (8 m+)"),(-8,8,"à hauteur"),(8,99,"devant (8 m+)")):
        for r,rn in ((15,"à 15 m"),(30,"15-30 m"),(99,"30 m+")):
            r0={15:0,30:15,99:30}[r]; f=lambda Q:[o for p in Q for o in p[2] if lo<=o[1]<hi and r0<o[0]<=r]; u,v=f(A),f(B)
            if not u or not v: continue
            c=lambda Q,q:sum(o[4] for o in q)/len(Q)
            print(f"   {d:16} {rn:8} nombre {len(u)/len(A):.2f} / {len(v)/len(B):.2f} ; adversaire le plus proche, médiane {st.median(o[2] for o in u):.1f} / {st.median(o[2] for o in v):.1f} m ; libres 7 m+ {sum(o[2]>7 for o in u)/len(u):.0%} / {sum(o[2]>7 for o in v)/len(v):.0%} ; visé {c(A,u):.0%} / {c(B,v):.0%} ; quand visé, libre {sum(o[4] and o[2]>7 for o in u)/max(1,sum(o[4] for o in u)):.0%} / {sum(o[4] and o[2]>7 for o in v)/max(1,sum(o[4] for o in v)):.0%}")
