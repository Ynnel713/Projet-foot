"""Vrais dégagements (20 matchs SkillCorner) : nombre, place, comment le ballon a été pris, durée."""
import csv,glob,statistics as st
from collections import Counter
C=Counter(); D=[]; A=Counter()
for f in glob.glob('/home/user/Projet-foot/data/externe/skillcorner/*/*dynamic_events.csv'):
    for r in csv.DictReader(open(f)):
        if r['event_type']=='player_possession' and r['end_type']=='clearance': C['n']+=1; C['tiers défensif']+=r['third_start']=='defensive_third'; A[r['start_type']]+=1; D.append((int(r['frame_end'])-int(r['frame_start']))/10)
print(f"{C['n']/20:.1f} par match de 90 min, soit {C['n']/20*28.8/90:.1f} par match court ; tiers défensif {C['tiers défensif']/20:.1f} ; durée médiane {st.median(D):.1f} s ; ballon pris par",{k:f'{v/C["n"]:.0%}' for k,v in A.most_common(6)})
