"""Où s'arrête le duel, 4 matchs (`format-court/1.03`) : secondes au contact (1,5 m), place du mieux placé, facteur de tentative, issues, par zone."""
# où s'arrête le duel : temps au contact, candidats, facteur, tentatives, issues, par zone
import sys,os,random,math; sys.path[:0]=[os.getcwd()+'/.scratch/format-court/mesures',os.getcwd(),os.getcwd()+'/src']
from collections import Counter
def un(k):
    import scripts.processus
    from ligue1sim.clubs import load_clubs; from ligue1sim.season import CLUBS_PATH
    from v2engine import match, duel
    import serre
    C=Counter(); vrai=match.best_placed_tackler; res=match.resolve_tackle; etat={}
    def z(h): return serre.zone(*((h.position.x,h.position.y) if h.team=='home' else (105-h.position.x,68-h.position.y)))
    def best(holder,cands,r,*a):
        q=vrai(holder,cands,r,*a)
        if r==match.TACKLE_RADIUS_M: etat['tous']=cands
        return q
    def pas(aggr,dt): return True
    def reso(t,h,**kw):
        x=res(t,h,**kw); Z=z(h); C[Z+' tentés'+(' glissés' if kw.get('sliding') else ' debout')]+=1; C[Z+' gagnés']+=x.won; C[Z+' fautes']+=x.foul; C[Z+' propres']+=x.won and x.clean; C[Z+' chance']+=duel.tackle_probabilities(t,h,bool(kw.get('sliding')))[0]; return x
    fac=match.tackle_attempt_factor
    def factor(t,h,u,b=False):
        f=fac(t,h,u,b); Z=z(h)
        if t.position.distance_to(h.position)<match.TACKLE_RADIUS_M:
            C[Z+' s mieux placé']+=.1; C[Z+' s facteur']+=.1*f; C[Z+' s urgence']+=.1*u; C[Z+' s surface']+=.1*b; a=duel.tackle_approach_angle_deg(t,h); C[Z+(' s de face' if a<60 else ' s de côté' if a<120 else ' s par derrière')]+=.1; C[Z+' taux attendu']+=.1*f*duel.attempt_tackle_probability(duel.effective_rating(t,'Aggression'))
        return f
    match.best_placed_tackler=best; match.resolve_tackle=reso; match.tackle_attempt_factor=factor
    c=load_clubs(CLUBS_PATH,'Ligue 1'); random.seed(20260923+k)
    def obs(t,players,ball,*a):
        h=next((p for p in players if p.name==ball.holder),None)
        if h is None or h.poste=='GK': return
        Z=z(h); C[Z+' s porteur']+=.1; d=[p for p in players if p.team!=h.team and p.poste!='GK' and p.position.distance_to(h.position)<1.5]
        C[Z+' s contact 1,5 m']+=.1*bool(d)
        if d:
            libre=[p for p in d if p.name not in ball.engaged and ball.tackle_ban_until_s.get(p.name,0)<=t and ball.unsettled_until_s.get(p.name,0)<=t]; C[Z+' s contact sans personne qui puisse tacler']+=.1*(not libre)
            C[Z+' s porteur reçoit']+=.1*bool(ball.receiving)
    match.simulate_match(c[(2*k)%len(c)],c[(2*k+1)%len(c)],record_every=10,observer=obs); return C
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4,max_tasks_per_child=1) as e: T=sum(e.map(un,range(4)),Counter())
    import serre
    for Z in serre.ZONES: print(Z,{k[len(Z)+1:]:round(v/4,2) for k,v in sorted(T.items()) if k.startswith(Z)})
