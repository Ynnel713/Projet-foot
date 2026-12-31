"""Deux séries de durées différentes, par match puis par minute jouée (lot 03i). python par_minute.py"""
import json,statistics as st,glob
def B(s): 
    X=[json.load(open(f'../{s}/{q}/FC2-banc.json'))['par match'] for q in('match','match2')]; return {k:X[0][k]+X[1][k] for k in X[0] if k in X[1]}
A,N=B('f34'),B('f36'); L=lambda d:[r['cotes'].get('buts',0) for f in sorted(glob.glob(d+'/**/cotes-*.json',recursive=True)) for r in json.load(open(f))]
A['buts (392 matchs)']=A['buts par match']+L('../f34/cotes200'); N['buts (392 matchs)']=N['buts par match']+L('../f36/cotes200')
print('200 matchs, mêmes graines, GitHub : 03c (26,4 min) -> 03i (28,8 min) ; par minute, écart en % [IC 95 %]')
for k in ['buts par match','buts (392 matchs)','tirs par équipe','passes par match','centres par équipe','corners par match','fautes par match','hors-jeu par match','tacles par match']+[k for k in A if k.startswith('distance au-dessus de 19,8') and k.endswith((': DC',': MDC'))]+[k for k in A if 'nergie' in k][:4]+['ballon libre : épisodes disputés par match']:
    if k not in A: continue
    a=[x for x in A[k] if x is not None]; b=[x for x in N[k] if x is not None]; ma,mb=st.fmean(a),st.fmean(b); q=(mb/28.8)/(ma/26.4)-1; s=1.96*((st.stdev(a)/ma)**2/len(a)+(st.stdev(b)/mb)**2/len(b))**.5
    print(f"{k} : {ma:.2f} -> {mb:.2f} ({mb/ma-1:+.1%}) ; par minute {q:+.1%} ± {s:.1%}")
