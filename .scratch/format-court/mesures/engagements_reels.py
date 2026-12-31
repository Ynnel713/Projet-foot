"""Vrais coups d'envoi (20 matchs SkillCorner) : ballon au point central après 3 s d'arrêt au moins ; où sont l'engageur et ses partenaires quand il
joue, où va la première passe."""
import json,glob,math,statistics as st
from collections import Counter
R=[]
for f in sorted(glob.glob('/home/user/Projet-foot/data/externe/skillcorner/*/*tracking_extrapolated.jsonl')):
    J=json.load(open(f.replace('tracking_extrapolated.jsonl','match.json'))); eq={p['id']:p['team_id'] for p in J['players']}; gk={p['id'] for p in J['players'] if p['player_role']['acronym']=='GK'}
    F=[json.loads(l) for l in open(f)]; F=[q for q in F if q.get('period')]
    last=-999; per=None
    for i,q in enumerate(F):
        b=q.get('ball_data') or {}; P={p['player_id']:(p['x'],p['y']) for p in q['player_data']}
        if b.get('x') is None or len(P)<20: continue
        if math.hypot(b['x'],b['y'])>1.5 or i-last<300: continue
        # tout le monde dans son camp : un engagement
        cote=Counter()
        for k,(x,y) in P.items():
            if k in eq: cote[(eq[k],x>1.5)]+=1
        T=sorted(set(eq[k] for k in P if k in eq))
        if len(T)!=2 or not all(min(cote[(t,True)],cote[(t,False)])<=2 for t in T): continue
        # départ : le ballon quitte 2 m
        j=next((j for j in range(i,min(i+400,len(F))) if (F[j].get('ball_data') or {}).get('x') is not None and math.hypot(F[j]['ball_data']['x'],F[j]['ball_data']['y'])>2),None)
        if j is None: continue
        q0=F[max(i,j-3)]; P={p['player_id']:(p['x'],p['y']) for p in q0['player_data']}
        if sum(k in eq for k in P)<18: continue
        h=min((k for k in P if k in eq),key=lambda k:math.hypot(*P[k]))
        if math.hypot(*P[h])>3: continue
        s=1 if st.fmean(P[k][0] for k in P if eq.get(k)==eq[h])>0 else -1  # côté de son camp
        M=sorted((math.dist(P[k],P[h]),s*(P[k][0]-P[h][0]),abs(P[k][1]-P[h][1])) for k in P if eq.get(k)==eq[h] and k!=h and k not in gk)
        # première passe : premier autre joueur au ballon (à 1,5 m, ballon suivi) dans les 6 s
        d=None
        for z in F[j:j+60]:
            bb=z.get('ball_data') or {}; 
            if bb.get('x') is None: continue
            k=min((p for p in z['player_data'] if p['player_id'] in eq and p['player_id']!=h),key=lambda p:math.hypot(p['x']-bb['x'],p['y']-bb['y']))
            if math.hypot(k['x']-bb['x'],k['y']-bb['y'])<1.5: d=(math.hypot(bb['x'],bb['y']),s*bb['x'],eq[k['player_id']]==eq[h],bb.get('z') or 0); break
        R.append((M,d)); last=i
q=lambda v:'médiane %.1f (quarts %.1f ; %.1f)'%(st.median(v),*st.quantiles(v,n=4)[::2])
print(len(R),'engagements')
for n in(0,1,2,3): print(f'partenaire {n+1} : distance',q([m[n][0] for m,_ in R]),'; derrière',q([m[n][1] for m,_ in R]),'; de côté',q([m[n][2] for m,_ in R]))
D=[d for _,d in R if d]; print(len(D),'premières passes suivies : longueur',q([d[0] for d in D]),'; en retrait',q([d[1] for d in D]),'; à un partenaire',sum(d[2] for d in D)); L=[d[0] for d in D]
print('longueur moins de 5, 10, 15, 20, 25, 30 m :',[f'{sum(x<m for x in L)/len(L):.0%}' for m in(5,10,15,20,25,30)]); print('toutes :',sorted(round(x) for x in L))
