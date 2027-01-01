import csv,glob,json
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
def m(f):
    R=[r for r in csv.DictReader(open(f,encoding='utf-8')) if r['event_type']=='player_possession']; R.sort(key=lambda r:int(r['frame_start'])); Z={}; L=[]
    for l in open(glob.glob(f.rsplit('/',1)[0]+'/*tracking_extrapolated.jsonl')[0]):
        q=json.loads(l); b=q.get('ball_data') or {}
        if b.get('z') is not None: Z[q['frame']]=b['z']
    for r,n in zip(R,R[1:]):
        if r['end_type']!='pass' or r['pass_outcome'] not in('successful','unsuccessful'): continue
        z=[Z[k] for k in range(int(r['frame_end']),min(int(r['frame_end'])+60,int(n['frame_start']))+1) if k in Z]
        if z: L.append((r['player_position'],r.get('overall_pressure_end') or r.get('n_opponents_ahead_end') and '?',max(z)>1.8,r['pass_outcome']=='successful'))
    return L
if __name__=='__main__':
    F=sorted(glob.glob('/home/user/Projet-foot/data/externe/skillcorner/*/*dynamic_events.csv')); print([c for c in next(csv.reader(open(F[0]))) if 'press' in c or 'position' in c or 'dist' in c])
    D=defaultdict(lambda:[0,0,0])
    with ProcessPoolExecutor(4) as e:
        for L in e.map(m,F):
            for p,g,h,o in L:
                z='gardien' if p=='GK' else 'défenseur' if p in('CB','LCB','RCB','LB','RB','LWB','RWB') else 'autre'
                d=D[z,g]; d[0]+=1; d[1]+=h; d[2]+=h and o
    for k,d in sorted(D.items(),key=str): print(k,d[0],f'{100*d[1]/d[0]:.0f} % levées, {100*d[2]/max(1,d[1]):.0f} % réussies')
