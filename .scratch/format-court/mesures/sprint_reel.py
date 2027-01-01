import json,glob,os,math,statistics as st
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
Q=dict(LCB='DC',RCB='DC',CB='DC',LB='LB/RB',RB='LB/RB',LWB='LB/RB',RWB='LB/RB',LW='AG/AD',RW='AG/AD',LF='AG/AD',RF='AG/AD',LM='AG/AD',RM='AG/AD',CF='BU',AM='MOC',DM='MDC',LDM='MDC',RDM='MDC',CM='MC',LCM='MC',RCM='MC')
def un(d):
    m=os.path.basename(d); J=json.load(open(f'{d}/{m}_match.json')); P={p['id']:Q.get(p['player_role']['acronym']) for p in J['players']}; H=defaultdict(list); D=defaultdict(float); T=defaultdict(int)
    for l in open(f'{d}/{m}_tracking_extrapolated.jsonl'):
        q=json.loads(l)
        if not q.get('period'): continue
        for p in q['player_data']:
            k=p['player_id']
            if not P.get(k): continue
            h=H[k]; h.append((q['frame'],p['x'],p['y']))
            if len(h)>7: h.pop(0)
            T[k]+=1
            if len(h)==7 and h[-1][0]-h[0][0]==6:
                v=math.hypot(h[-1][1]-h[0][1],h[-1][2]-h[0][2])/.6*3.6
                if 19.8<v<40: D[k]+=v/3.6*.1
    return [(P[k],D[k]/(T[k]/600)) for k in T if T[k]>600*30]
if __name__=='__main__':
    R=defaultdict(list)
    with ProcessPoolExecutor(4) as e:
        for r in e.map(un,sorted(glob.glob('/home/user/Projet-foot/data/externe/skillcorner/[0-9]*'))): [R[a].append(b) for a,b in r]
    for a in R: print(a,len(R[a]),'m par minute au-dessus de 19,8 km/h',round(st.fmean(R[a]),2),'soit en 24 min',round(24*st.fmean(R[a])),', en 36 min',round(36*st.fmean(R[a])))
