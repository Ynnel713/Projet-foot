"""Mêmes alertes, rapportées aux passes arrivées ; 200 matchs."""
import json,math,statistics as st,sys
S = sys.argv[1] + '/'  # dossier des séries récupérées (l206/, l206r/)
def L(n,w):
    return json.load(open(f'{S}l206/{n}/L206-{n}-{w}.json')),json.load(open(f'{S}l206r/{n}-r/L206-r-{n}-{w}.json'))
D={}
for n in ('base','controle','deux'):
    ba=[x['par match'] for x in L(n,'banc')]; q=lambda k:[v or 0 for x in ba for v in x[k]]
    tr=[m for x in L(n,'trace') for m in x['matchs']]
    D[n]=dict(passes=q('passes par match'),hj=q('hors-jeu par match'),tirs=[2*x for x in q('tirs par équipe')],face=q('gardien : face-à-face par match'),buts=q('buts par match'),couv=q("couverture du presseur (part)"),
      roles=[sum(m['rôles par cause'].values()) if isinstance(next(iter(m['rôles par cause'].values())),(int,float)) else sum(sum(v.values()) for v in m['rôles par cause'].values()) for m in tr],
      ar=[sum(m['inv allers-retours'].values()) for m in tr],course=q('distance au-dessus de 19,8 km/h (part)'))
for n in ('controle','deux'):
    print(n)
    for k in D['base']:
        a,b=D['base'][k],D[n][k]; g=[y-x for x,y in zip(a,b)]; m=st.mean(a); h=1.96*st.stdev(g)/math.sqrt(len(g))
        pa,pb=[x/y for x,y in zip(a,D['base']['passes'])],[x/y for x,y in zip(b,D[n]['passes'])]; pg=[y-x for x,y in zip(pa,pb)]; ph=1.96*st.stdev(pg)/math.sqrt(len(pg)); pm=st.mean(pa)
        print(f'{k:7} {m:9.3f} -> {st.mean(b):9.3f} {100*st.mean(g)/m:+6.1f} % ± {100*h/m:4.1f} | par passe {100*st.mean(pg)/pm:+6.1f} % ± {100*ph/pm:4.1f}  n {len(g)}')
