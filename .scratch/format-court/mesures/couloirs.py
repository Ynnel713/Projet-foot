"""Jeu sur les côtés, même lecteur au réel (SkillCorner) et au moteur : qui occupe les couloirs, d'où et vers où va le ballon.
python couloirs.py reel N | moteur N [réglages de cotes.py] | jouer DEBUT N DOSSIER [réglages] | lire DOSSIER..."""
import sys,os,math,json,glob
from collections import Counter
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.getcwd(),os.getcwd()+'/src']
import cotes
Z=lambda y:'couloir' if abs(y-34)>20.2 else 'demi' if abs(y-34)>9.2 else 'axe'
def lire(suite):
    r=Counter(); prec=None
    for t,e,h,b,at,op in suite:
        O=list(op.values()); lib=lambda m:min(math.dist(m,o) for o in O); z='1er' if b[0]<35 else 'mil' if b[0]<70 else 'der'; zb=Z(b[1]); r['n']+=1; r[f'ballon {zb}']+=1; r[f'tiers {z}']+=1
        if zb!='couloir':  # ballon à l'intérieur : qui est au large ?
            r['int']+=1; r[f'int {z}']+=1
            for c,f in(('g',lambda m:m[1]<13.8),('d',lambda m:m[1]>54.2)):
                W=[m for m in at if f(m)]; r['int large']+=bool(W); r[f'int large {z}']+=bool(W)
                L=[m for m in W if lib(m)>=5]; r['int large libre']+=bool(L); r[f'int large libre {z}']+=bool(L)
                if W: a=max(W,key=lambda m:m[0]); r['int large n']+=1; r['int large avance']+=a[0]-b[0]; r['int large écart']+=min(abs(a[1]),abs(68-a[1])); r['int large distance']+=math.dist(a,b)
        ys=sorted((abs(m[1]-34) for m in at),reverse=True)
        for i in range(4): r[f'écart à l axe {i+1}']+=ys[i] if len(ys)>i else 0
        # bloc adverse : côté opposé au ballon
        s=1 if b[1]>34 else -1; f=[m for m in O if m[0]>b[0]-5]; D=sorted(O,key=lambda m:-m[0])[1:5]
        if zb!='axe' and D: r['faible n']+=1; r['faible']+=min(s*(m[1]-34) for m in D)
        if prec and prec[1]==e and prec[2]!=h and t-prec[0]<=4:  # passe : dernier point du passeur, premier du receveur
            pb=prec[3]; r['passes']+=1; r[f'P {Z(pb[1])}>{zb}']+=1; r[f'de {Z(pb[1])}']+=1
            rec=prec[6].get(h) if len(prec)>6 else None
            dx=b[0]-pb[0]; d=math.dist(b,pb); q='av' if dx>.5*d else 'ar' if dx<-.5*d else 'lat'; r[f'sens {q}']+=1; r[f'sens {z} {q}']+=1; r[f'passes {z}']+=1
            if Z(pb[1])!=zb and zb=='couloir': r['vers couloir longueur']+=d; r['vers couloir n']+=1
            if abs(b[1]-pb[1])>30: r['renversements']+=1
        elif prec and prec[1]==e and prec[2]==h and .3<t-prec[0]<.8: r['conduite n']+=1; r['conduite vers axe']+=(abs(prec[3][1]-34)-abs(b[1]-34))/(t-prec[0]) if zb!='axe' else 0; r['conduite avance']+=(b[0]-prec[3][0])/(t-prec[0])
        if prec and prec[1]==e and prec[2]!=h and t-prec[0]<=4: r['prise']+=1
        prec=(t,e,h,b,at,op)
    return r
cotes.lire=lire; cotes.grappe=lambda *a:Counter()
def montre(q,r):
    p=lambda a,b:round(100*r[a]/max(1,r[b])); print('==',q,r['n'])
    print('  ballon : couloir',p('ballon couloir','n'),'demi',p('ballon demi','n'),'axe',p('ballon axe','n'),'| tiers',*(p(f'tiers {z}','n') for z in('1er','mil','der')))
    print('  ballon à l intérieur, un partenaire dans un couloir donné :',round(50*r['int large']/r['int']),'% ; libre (5 m) :',round(50*r['int large libre']/r['int']),'% ; par tiers',*(f"{z} {round(50*r['int large '+z]/max(1,r['int '+z]))}/{round(50*r['int large libre '+z]/max(1,r['int '+z]))}" for z in('1er','mil','der')))
    n=max(1,r['int large n']); print(f"  ce partenaire : {r['int large avance']/n:+.1f} m devant le ballon, à {r['int large écart']/n:.1f} m de la touche, à {r['int large distance']/n:.1f} m du ballon ; les 4 plus larges à",*(f"{r[f'écart à l axe {i}']/r['n']:.1f}" for i in(1,2,3,4)),'m de l axe')
    for a in('axe','demi','couloir'): print(f"  passes de {a} ({p('de '+a,'passes')} %) vers",*(f"{b} {p(f'P {a}>{b}','de '+a)}" for b in('axe','demi','couloir')))
    print('  sens des passes : avant',p('sens av','passes'),'côté',p('sens lat','passes'),'arrière',p('sens ar','passes'),'| par tiers',*(f"{z} {p(f'sens {z} av','passes '+z)}/{p(f'sens {z} lat','passes '+z)}/{p(f'sens {z} ar','passes '+z)}" for z in('1er','mil','der')),'| de plus de 30 m en largeur',round(100*r['renversements']/max(1,r['passes']),1),'%')
    print(f"  conduite : {r['conduite avance']/max(1,r['conduite n']):+.2f} m/s vers le but, {r['conduite vers axe']/max(1,r['conduite n']):+.2f} m/s vers l axe ; passes vers un couloir {r['vers couloir longueur']/max(1,r['vers couloir n']):.0f} m ; défenseur le plus loin du ballon à {r['faible']/max(1,r['faible n']):+.1f} m de l axe (côté ballon +)")
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    q=sys.argv[1]
    if q=='lire':
        for d in sys.argv[2:]:
            T=Counter(); [T.update(r['cotes']) for f in glob.glob(d+'/**/couloirs-*.json',recursive=True) for r in json.load(open(f))]; montre(os.path.basename(d),T)
    elif q=='jouer':
        a,n,d=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        with ProcessPoolExecutor(4) as e: json.dump(list(e.map(cotes.moteur,[(k,*sys.argv[5:]) for k in range(a,a+n)])),open(os.path.join(d,f'couloirs-{a}.json'),'w'))
    else:
        T=Counter(); n=int(sys.argv[2])
        with ProcessPoolExecutor(3 if q=='reel' else 4) as e:
            for o in (e.map(cotes.reel,[os.path.basename(p) for p in sorted(glob.glob('/home/user/Projet-foot/data/externe/skillcorner/[0-9]*'))][:n]) if q=='reel' else e.map(cotes.moteur,[(k,*sys.argv[3:]) for k in range(n)])): T.update(o['cotes'] if q!='reel' else o)
        montre(q,T)
