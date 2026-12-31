import csv,glob
from collections import Counter,defaultdict
E=[];P=[];n=0
for f in glob.glob('/home/user/Projet-foot/data/externe/skillcorner/*/*dynamic_events.csv'):
    R=list(csv.DictReader(open(f,encoding='utf-8'))); n+=1
    pos={r['event_id']:r for r in R if r['event_type']=='player_possession'}
    for r in R:
        if r['event_type']=='on_ball_engagement': r['_p']=pos.get(r['associated_player_possession_event_id']); E.append(r)
    P+=pos.values()
print('matchs',n,'possessions/m',len(P)/n,'engagements/m',len(E)/n)
print(Counter(r['event_subtype'] for r in E).most_common(), {k for r in E[:300] for k,v in r.items() if v and ('press' in k or 'engag' in k or 'regain' in k or 'stop' in k or 'force' in k or 'indiv' in k or 'chain' in k)})
f=lambda v:float(v) if v else None
for k in sorted({r['event_subtype'] for r in E}):
    L=[r for r in E if r['event_subtype']==k]
    d=sorted(f(r['duration']) for r in L if r['duration']); 
    x=[f(r['x_start'])+52.5 for r in L if r['x_start']]
    print(k,len(L)/n,'/m durée méd',d[len(d)//2],'x méd',sorted(x)[len(x)//2] if x else None,Counter(r['end_type'] for r in L).most_common(8))
# possessions : engagées ou non, selon la direction de la passe reçue, le début et le tiers
eng=defaultdict(set)
for r in E: eng[id(r['_p'])].add(r['event_subtype'])
def part(nom,cle):
    T=defaultdict(lambda:[0,0,0])
    for p in P:
        k=cle(p); 
        if k is None: continue
        T[k][0]+=1; T[k][1]+=bool(eng[id(p)]); T[k][2]+=p['end_type'] in('possession_loss','unsuccessful_pass') or p['pass_outcome']=='unsuccessful'
    print(nom); [print('   ',k,v[0],f"engagé {v[1]/v[0]:.0%} perdu {v[2]/v[0]:.0%}") for k,v in sorted(T.items(),key=lambda q:-q[1][0]) if v[0]>100]
part('passe reçue',lambda p:p['pass_direction_received'] or None); part('tiers',lambda p:p['third_start']); part('couloir',lambda p:p['channel_start']); part('phase',lambda p:p['team_out_of_possession_phase_type']); part('fin',lambda p:p['end_type'])
part('engagé ou non',lambda p:'engagé' if eng[id(p)] else 'libre')
print(Counter(p['pass_outcome'] for p in P))
