"""Ballon à l'intérieur (hors des couloirs), équipe qui attaque : où sont les joueurs de couloir par rapport au ballon, par tiers du
ballon. python avant_couloir.py reel 20 | moteur N [réglages]. Rang 1 : le partenaire le plus avancé de chaque couloir."""
import sys,os,json,glob; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.getcwd(),os.getcwd()+'/src']
from collections import Counter
import cotes
def lire(suite):
    r=Counter()
    for t,e,h,b,at,op in suite:
        if abs(b[1]-34)>20.2: continue
        z='1er' if b[0]<35 else 'mil' if b[0]<70 else 'der'; r['n '+z]+=1; last=sorted((o[0] for o in op.values()),reverse=True)[1] if len(op)>1 else 105
        r['ligne '+z]+=last-b[0]
        for f in(lambda m:m[1]<13.8,lambda m:m[1]>54.2):
            W=sorted((m for m in at if f(m)),key=lambda m:-m[0]); r[f'nb {min(2,len(W))} '+z]+=1
            if W:
                a=W[0]; d=a[0]-b[0]; r['w '+z]+=1; r['av '+z]+=d; r['loin '+z]+=d>10; r['derrière '+z]+=d<0; r['à la ligne '+z]+=a[0]>last-8
    return r
cotes.lire=lire; cotes.grappe=lambda *a:Counter()
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    q,n=sys.argv[1],int(sys.argv[2]); T=Counter()
    with ProcessPoolExecutor(4) as e:
        for o in (e.map(cotes.reel,[os.path.basename(p) for p in sorted(glob.glob('/home/user/Projet-foot/data/externe/skillcorner/[0-9]*'))][:n]) if q=='reel' else e.map(cotes.moteur,[(k,*sys.argv[3:]) for k in range(n)])): T.update(o['cotes'] if 'cotes' in o else o)
    print(q,n)
    for z in('1er','mil','der'):
        m,w=max(1,T['n '+z]),max(1,T['w '+z]); print(f"  ballon {z} : aucun/un/deux partenaires ou plus par couloir {' '.join(f'{T[f'nb {i} {z}']/2/m:.0%}' for i in(0,1,2))} ; le plus avancé à {T['av '+z]/w:+.1f} m du ballon, plus de 10 m devant {T['loin '+z]/w:.0%}, derrière {T['derrière '+z]/w:.0%}, à 8 m ou moins de la ligne adverse {T['à la ligne '+z]/w:.0%} ; ligne adverse à {T['ligne '+z]/m:.0f} m du ballon")
