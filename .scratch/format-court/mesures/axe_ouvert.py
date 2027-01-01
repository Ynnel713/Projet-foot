"""L'axe est-il gardé ? Par zone de largeur et tiers du ballon : adversaire le plus proche du porteur et de ses partenaires libres, adversaires
entre le ballon et le but dans l'axe, perte dans les 5 s. python axe_ouvert.py reel 20 | moteur N [réglages]"""
import sys,os,glob,math; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.getcwd(),os.getcwd()+'/src']
from collections import Counter
import cotes
Z=lambda y:'couloir' if abs(y-34)>20.2 else 'demi' if abs(y-34)>9.2 else 'axe'
def lire(S):
    r=Counter(); pris=None
    for i,(t,e,h,b,at,op) in enumerate(S):
        q='1er' if b[0]<35 else 'mil' if b[0]<70 else 'der'; z=f'{q} {Z(b[1])}'; O=list(op.values()); r['n '+z]+=1; r['adv '+z]+=min(math.dist(b,o) for o in O); r['adv<3 '+z]+=min(math.dist(b,o) for o in O)<3
        D=[o for o in O if o[0]>b[0]-2]; r['bloc n '+q]+=1; r['bloc axe '+q]+=sum(abs(o[1]-34)<9.2 for o in D); r['bloc demi '+q]+=sum(9.2<=abs(o[1]-34)<20.2 for o in D); r['bloc couloir '+q]+=sum(abs(o[1]-34)>=20.2 for o in D)
        for m in at:
            if b[0]-5<m[0]<b[0]+25: w=Z(m[1]); r[f'p {q} {w}']+=1; r[f'plib {q} {w}']+=min(math.dist(m,o) for o in O)>=5; r[f'pdist {q} {w}']+=min(math.dist(m,o) for o in O)
        if pris!=(e,h):
            pris=(e,h); j=i; perdu=False
            while j<len(S) and S[j][0]-t<=5: perdu|=S[j][1]!=e; j+=1
            r['prise '+z]+=1; r['perdu '+z]+=perdu
    return r
cotes.lire=lire; cotes.grappe=lambda *a:Counter()
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    q_,n=sys.argv[1],int(sys.argv[2]); T=Counter()
    with ProcessPoolExecutor(4) as e:
        for o in (e.map(cotes.reel,[os.path.basename(p) for p in sorted(glob.glob('/home/user/Projet-foot/data/externe/skillcorner/[0-9]*'))][:n]) if q_=='reel' else e.map(cotes.moteur,[(k,*sys.argv[3:]) for k in range(n)])): T.update(o['cotes'] if 'cotes' in o else o)
    print(q_,n)
    for q in('1er','mil','der'):
        print(' ',q,'| adversaires devant : axe {:.1f} demi {:.1f} couloir {:.1f}'.format(*(T[f'bloc {z} {q}']/max(1,T['bloc n '+q]) for z in('axe','demi','couloir'))))
        for z in('axe','demi','couloir'):
            k=f'{q} {z}'; g=lambda a,b:T[a]/max(1,T[b]); print(f"     {z} : porteur, adversaire à {g('adv '+k,'n '+k):.1f} m, à moins de 3 m {g('adv<3 '+k,'n '+k):.0%}, perdu en 5 s {g('perdu '+k,'prise '+k):.0%} ({T['prise '+k]}) ; partenaires proches : {T['p '+k]/max(1,T['bloc n '+q]):.1f}, libres {g('plib '+k,'p '+k):.0%}, adversaire à {g('pdist '+k,'p '+k):.1f} m")
