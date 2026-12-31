"""Vitesse moyenne des passes au sol réussies, par longueur, 20 vrais matchs SkillCorner (fin de possession du passeur, début de celle du
receveur, 10 images par s) ; à côté, notre loi selon la vitesse d'arrivée visée. Vitesse d'arrivée réelle : ballon suivi, 0,3 s avant la réception."""
import csv,glob,math,json,sys,statistics as st
from collections import defaultdict
sys.path[:0]=['.','src']
V=defaultdict(list); A=defaultdict(list)
for f in sorted(glob.glob('/home/user/Projet-foot/data/externe/skillcorner/*/*dynamic_events.csv')):
    R=[r for r in csv.DictReader(open(f,encoding='utf-8')) if r['event_type']=='player_possession']; R.sort(key=lambda r:int(r['frame_start']))
    B={}
    for l in open(glob.glob(f.rsplit('/',1)[0]+'/*tracking_extrapolated.jsonl')[0]):
        q=json.loads(l); b=q.get('ball_data') or {}
        if b.get('x') is not None and b.get('is_detected',True): B[q['frame']]=(b['x'],b['y'],b.get('z') or 0)
    for p,n in zip(R,R[1:]):
        if p['end_type']!='pass' or p['pass_outcome']!='successful' or p['high_pass']=='True' or p['team_id']!=n['team_id']: continue
        a,b=int(p['frame_end']),int(n['frame_start']); t=(b-a)/10
        if t<=.2: continue
        P,Q=B.get(a),B.get(b)
        if not P or not Q: continue
        d=math.dist(P[:2],Q[:2]); k=int(d//5)*5
        if 5<=d<45 and d/t<35:
            V[k].append(d/t); u,v=B.get(b-6),B.get(b-2)
            if u and v and b-6>=a: A[k].append(math.dist(u[:2],v[:2])/.4)
from v2engine.possession import pass_travel_s as T
print('longueur | passes | vitesse moyenne réelle (médiane, quarts) | vitesse à l arrivée réelle | la nôtre selon la vitesse d arrivée visée 6, 7, 8, 9, 10')
for k in sorted(V):
    q=st.quantiles(V[k],n=4); c=k+2.5; a=st.median(A[k]) if len(A[k])>20 else float('nan')
    print(f"{k}-{k+5} m | {len(V[k])} | {q[1]:.1f} ({q[0]:.1f} ; {q[2]:.1f}) | {a:.1f} |",*(f"{c/T(c,arrival_mps=v):.1f}" for v in(6.,7.,8.,9.,10.)))
