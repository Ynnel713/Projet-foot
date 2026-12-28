"""Réel (StatsBomb, Ligue 1 2015/16) : tirs de la tête. Description, avant le contrat du L56."""
import json, glob, math, sys
from collections import Counter, defaultdict
rows=[]; n=0
for p in glob.glob('data/externe/statsbomb/events/**/*.json',recursive=True):
    ev=json.load(open(p,encoding='utf-8')); n+=1
    for e in ev:
        if e['type']['name']=='Shot':
            s=e['shot']; x,y=e['location'][:2]; X=(120-x)*105/120; Y=(y-40)*68/80
            end=s.get('end_location'); fr=s.get('freeze_frame') or []
            near=min([math.hypot((f['location'][0]-x)*105/120,(f['location'][1]-y)*68/80) for f in fr if not f['teammate'] and f['position']['name']!='Goalkeeper'] or [99])
            rows.append(dict(head=s['body_part']['name']=='Head',t=s['type']['name'],o=s['outcome']['name'],d=math.hypot(X,Y),dur=e.get('duration'),aw=bool(s.get('aerial_won')),press=bool(e.get('under_pressure')),xg=s.get('statsbomb_xg'),near=near,end=end,x=X,y=Y,play=e['play_pattern']['name']))
print(n,'matchs',len(rows),'tirs')
def show(name,R):
    k=len(R)
    if not k: return
    on=sum(r['o'] in('Goal','Saved','Saved to Post') for r in R); g=sum(r['o']=='Goal' for r in R); b=sum(r['o']=='Blocked' for r in R)
    print(f"{name:<34}{k:6d} {k/n:6.2f}/match  cadrés {on/k:.3f}  buts {g/k:.3f}  contrés {b/k:.3f}  xG {sum(r['xg'] for r in R)/k:.3f}  d méd {sorted(r['d'] for r in R)[k//2]:.1f}")
H=[r for r in rows if r['head']]; F=[r for r in rows if not r['head'] and r['t']!='Penalty']
show('tête',H); show('pied hors penalty',F)
show('tête, jeu',[r for r in H if r['play'] not in('From Corner','From Free Kick')]); show('tête, corner/CF',[r for r in H if r['play'] in('From Corner','From Free Kick')])
for a,b in((0,4),(4,6),(6,8),(8,10),(10,12),(12,16),(16,40)):
    show(f'tête {a}-{b} m',[r for r in H if a<=r['d']<b]); show(f'   pied {a}-{b} m',[r for r in F if a<=r['d']<b])
show('tête aerial_won',[r for r in H if r['aw']]); show('tête sans aerial_won',[r for r in H if not r['aw']])
print(Counter(r['o'] for r in H))
# vitesse moyenne ballon jusqu'au point d'arrivée, buts et arrêtés
import statistics as st
def v(R):
    out=[]
    for r in R:
        if r['end'] and r['dur'] and r['dur']>0.05 and r['o'] in('Goal','Off T'):
            D=math.hypot((120-r['end'][0])*105/120-r['x'],(r['end'][1]-40)*68/80-r['y']); out.append(D/r['dur'])
    return out
for nme,R in(('tête',H),('pied',F)):
    q=sorted(v(R)); print(nme,'vitesse moyenne vol (m/s) n',len(q),[round(q[int(len(q)*k)],1) for k in(.1,.25,.5,.75,.9)])
hz=[r['end'][2] for r in H if r['o']=='Goal' and r['end'] and len(r['end'])>2]; fz=[r['end'][2] for r in F if r['o']=='Goal' and len(r['end'])>2]
print('hauteur yards buts méd tête/pied',round(st.median(hz),2),round(st.median(fz),2))
