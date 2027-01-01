"""Vitesse des vraies frappes (20 matchs SkillCorner, suivi à 10 images/s) : plus grande vitesse moyenne du ballon sur 0,3 s de vol, dans la
demi-seconde qui suit la frappe, ballon qui va vers le but ; vitesse ramenée au départ par le freinage du moteur."""
import json,glob,math,csv,statistics as st
R=[]
for f in sorted(glob.glob('/home/user/Projet-foot/data/externe/skillcorner/*/*tracking_extrapolated.jsonl')):
    F={}
    for l in open(f):
        q=json.loads(l); b=q.get('ball_data') or {}
        if b.get('x') is not None: F[q['frame']]=(b['x'],b['y'],b.get('z') or 0,b.get('is_detected'))
    for e in csv.DictReader(open(f.replace('tracking_extrapolated.jsonl','dynamic_events.csv'))):
        if e['event_type']!='player_possession' or e['end_type']!='shot': continue
        n=int(e['frame_end']); s=1 if float(e['x_end'])>0 else -1
        # les coordonnées d'évènement sont tournées vers la droite ; dans le suivi, le but visé est du côté du ballon
        b=F.get(n)
        if b is None: continue
        g=(52.5 if b[0]>0 else -52.5,0.)
        V=[]; W=[]
        for a in range(n-2,n+6):
            c=a+3
            if not all(k in F for k in range(a,c+1)): continue
            p,r=F[a],F[c]
            if abs(r[0])>52.5: continue
            d=math.dist(p[:3],r[:3]); av=math.dist(p[:2],g)-math.dist(r[:2],g)
            if av>.6*d: V.append(d/.3)
            if av>.6*d and all(F[k][3] for k in range(a,c+1)): W.append(d/.3)
        R.append((max(V) if V else None,max(W) if W else None,math.dist(b[:2],g),max(F[k][2] for k in range(n-2,n+1) if k in F)))
q=lambda v:f'{len(v)} frappes, moyenne {st.fmean(v):.1f}, dixièmes 10/25/50/75/90 % : '+' '.join(f'{sorted(v)[int(p*(len(v)-1))]:.1f}' for p in(.1,.25,.5,.75,.9))+' m/s'
print(len(R),'frappes relevées')
for nom,ok in(('ballon sous 1 m à la frappe (pied)',lambda r:r[3]<1.),('ballon à 1,3 m et plus (tête, le plus souvent)',lambda r:r[3]>=1.3)):
    X=[r for r in R if r[1] and ok(r)]; print(nom,q([r[1] for r in X]))
    for a,b in((0,8),(8,12),(12,16),(16,20),(20,25),(25,40)):
        v=[r[1] for r in X if a<=r[2]<b]
        if len(v)>4: print(f'   {a} à {b} m :',q(v))
