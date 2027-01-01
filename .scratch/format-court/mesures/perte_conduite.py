"""Perte en conduite : prévue à la décision (1,5 s) contre réalisée, par gêne et par tiers (D-69, `format-court/03h`). Réalisée : pertes par
seconde de conduite, lâcher volontaire en sortie d'observation, ramenées à 1,5 s. python perte_conduite.py N"""
import sys,random,math; sys.path[:0]=['.','src']
import scripts.processus
from collections import Counter,defaultdict
from ligue1sim.clubs import load_clubs; from ligue1sim.season import CLUBS_PATH
from v2engine import match,decision as D
from v2engine.possession import pressure
def un(k):
    C=Counter(); cur={}; vrai=match.choose_action
    def ch(h,players,goal,keeper,*a,**q):
        r=vrai(h,players,goal,keeper,*a,**q)
        if cur: C[cur['z']+' s']+=.5
        cur.clear()
        if r is not None and r.kind=='dribble':
            o=[p for p in players if p.team!=h.team]; g=pressure(h,o); x=h.position.x if h.team=='home' else 105-h.position.x
            z=('def' if x<35 else 'milieu' if x<70 else 'att')+(' gêné' if g>=.5 else ' peu gêné' if g>0 else ' libre')
            sp=D.max_speed_mps(h.pace)*D.dribble_speed_factor(h,g); b=D.pressure_on_arrival(D.replace(h,position=r.point),o,h.position.distance_to(r.point)/sp)
            C[z+' n']+=1; C[z+' prévu']+=1-D.keep_ball_probability(h,g); C[z+' prévu avec gêne']+=1-D.keep_ball_probability(h,g)*(1-.3*b); cur.update(z=z,e=h.team,n=h.name)
        return r
    match.choose_action=ch
    log=match._log; P={match.TACLE,match.TACLE_GLISSE,match.TACLE_CONTRE,match.PERTE,match.TOUCHE_LONGUE} if hasattr(match,'TACLE') else {'tacle','tacle glissé','tacle contré','perte','touche longue'}
    def lg(ball,now,kind,team,*a,**q):
        if cur and kind in P and not(kind=='tacle glissé' and a and 'rat' in str(a[-1])): C[cur['z']+' pertes']+=1; C[cur['z']+' s']+=.25; cur.clear()
        return log(ball,now,kind,team,*a,**q)
    match._log=lg
    c=load_clubs(CLUBS_PATH,'Ligue 1'); random.seed(20260923+k); match.simulate_match(c[(2*k)%len(c)],c[(2*k+1)%len(c)],record_every=20); return C
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    T=Counter()
    with ProcessPoolExecutor(4,max_tasks_per_child=1) as e:
        for c in e.map(un,range(int(sys.argv[1]))): T.update(c)
    for z in sorted({k[:-2] for k in T if k.endswith(' n')}):
        n=T[z+' n']; s=T[z+' s']; print(f"{z:16s} {n:5d} décisions ; prévue {T[z+' prévu']/n:.1%} (avec la gêne à l'arrivée {T[z+' prévu avec gêne']/n:.1%}) ; réalisée en 1,5 s {1-math.exp(-1.5*T[z+' pertes']/max(s,1e-9)):.1%} ({T[z+' pertes']} pertes en {s:.0f} s)")
