"""L54b : reperes reels des indicateurs defensifs de position (24/12/2026, avant tout code de sonde), 20 matchs SkillCorner,
une image sur cinq (0,5 s), porteur connu, coups de pied arretes exclus (phase set_play), defenseurs detectes seulement.
Usage : .venv\\Scripts\\python.exe .scratch/v2-realisme/mesures/l54b_reel_positions.py"""
import sys; from pathlib import Path; RACINE=Path(__file__).resolve().parents[3]; sys.path[:0]=[str(RACINE),str(RACINE/'src')]; sys.stdout.reconfigure(encoding='utf-8')
import scripts.processus
import statistics as st, collections, json, time
from concurrent.futures import ProcessPoolExecutor
from scripts import suivi_reel as sr
BACK={'CB','LCB','RCB','LB','RB','LWB','RWB'}
def one(mid):
    m=sr.skillcorner_match(mid); L,W=m.length_m,m.width_m
    out=collections.defaultdict(list); roles=collections.Counter(); last=-9; per=None
    for i,f in enumerate(sr.read_skillcorner(mid)):
        if i==0: roles.update(p.role for p in f.players)
        if i%5 or f.ball is None or f.possession is None or f.holder is None or f.phase in(None,'set_play'): continue
        d='away' if f.possession=='home' else 'home'
        dep=lambda x: x if d=='home' else L-x
        D=[p for p in f.players if p.team==d and p.role!='GK']; A=[p for p in f.players if p.team!=d and p.role!='GK' and p.id!=f.holder]
        if len(D)<8: continue
        b=dep(f.ball[0]); band='<=25' if b<=25 else '25-40' if b<=40 else '40-70' if b<=70 else '>70'
        B=sorted((p for p in D if p.role in BACK),key=lambda p:p.y)
        side=abs(f.ball[1]-W/2)>20.16
        if len(B)>=4:
            for u,v in zip(B,B[1:]):
                if u.detected and v.detected: out[f'gap {band}'].append(v.y-u.y); 
                if u.detected and v.detected and {'CB','LCB','RCB'}>={u.role,v.role}: out[f'gapDC {band}'].append(v.y-u.y)
            if all(p.detected for p in B):
                z=[dep(p.x) for p in B]; out[f'retard {band}'].append(st.median(z)-min(z))
                g=max(v.y-u.y for u,v in zip(B,B[1:])); out[f'gapmax {band}'].append(g)
        if b<=70:
            ys=[p.y for p in D]; out[f"largeur {'cote' if side else 'axe'} {band}"].append(max(ys)-min(ys))
        if b<=40:
            box=[p for p in A if dep(p.x)<=16.5 and abs(p.y-W/2)<=20.16 and p.detected]
            for p in box:
                q=min(((p.x-e.x)**2+(p.y-e.y)**2)**.5 for e in D); out[f'surface dist {band}'].append(q)
            n=sum(16.5<=dep(p.x)<=30 and abs(p.y-W/2)<=11 for p in D)
            out[f'z14 def {band}'].append(n)
    return dict(out),roles
if __name__=='__main__':
    t=time.time(); tot=collections.defaultdict(list); R=collections.Counter()
    with ProcessPoolExecutor(18) as ex:
        for o,r in ex.map(one,sr.skillcorner_ids()):
            R+=r
            for k,v in o.items(): tot[k]+=v
    print(R)
    q=lambda v,p: sorted(v)[int(p*(len(v)-1))]
    for k in sorted(tot):
        v=tot[k]
        ex=''
        if 'gap' in k: ex=' '.join(f'>{s}m {sum(x>s for x in v)/len(v):.1%}' for s in(12,15,18,20,25))
        if 'retard' in k: ex=' '.join(f'>{s}m {sum(x>s for x in v)/len(v):.1%}' for s in(1,2,3,5))
        if 'surface' in k: ex=' '.join(f'>{s}m {sum(x>s for x in v)/len(v):.1%}' for s in(2,3,5))
        if 'z14' in k: ex=f'vide {sum(x==0 for x in v)/len(v):.1%}'
        print(f'{k:22s} n {len(v):6d} moy {st.mean(v):6.2f} q10 {q(v,.1):.1f} q50 {q(v,.5):.1f} q90 {q(v,.9):.1f} q95 {q(v,.95):.1f} {ex}')
    print('min',(time.time()-t)/60)
