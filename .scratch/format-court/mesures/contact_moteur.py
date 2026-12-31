import sys,random; sys.path[:0]=['.','src']
import scripts.processus
from collections import Counter
from ligue1sim.clubs import load_clubs; from ligue1sim.season import CLUBS_PATH
from v2engine import match, defense as d
def un(k):
    C=Counter(); maj=d.DefensiveRoles.update; etat={}
    def update(self,players,ball,bloc,now_s,*a,**kw):
        q=maj(self,players,ball,bloc,now_s,*a,**kw)
        h=next((p for p in players if p.name==ball.holder),None)
        if h is None or h.poste=='GK': return q
        if etat.get('h')!=h.name: etat.update(h=h.name,t=now_s)
        o=min((p for p in players if p.team!=h.team),key=lambda p:p.position.distance_to(h.position))
        C['n']+=1; eq=self.trigger_until.get(o.team,0)>now_s; C['pressing équipe']+=eq
        if o.position.distance_to(h.position)<=1.5:
            g=d.own_goal(o.team).distance_to(h.position); C['contact']+=1
            C['c '+('équipe' if eq else 'seul')+(' <25m' if g<25 else ' 25-50' if g<50 else ' >50')]+=1
            C['c depuis '+('0-1 s' if now_s-etat['t']<1 else '1-2 s' if now_s-etat['t']<2 else '2-4 s' if now_s-etat['t']<4 else '4 s+')]+=1
            C['c interdit de tacle']+= o.name in ball.engaged or ball.tackle_ban_until_s.get(o.name,0)>now_s
            C['c action '+str(getattr(getattr(o,'intention',None),'action',None))]+=1
            v=o.velocity; C['c défenseur <2 m/s']+=(v.x**2+v.y**2)**.5<2; w=h.velocity; C['c porteur <2 m/s']+=(w.x**2+w.y**2)**.5<2
            C['c facteur x100']+=100*match.tackle_attempt_factor(o,h,match.defensive_urgency(h,match._OPPONENT_GOAL[h.team],players,o),False) if o.poste!='GK' else 0
        return q
    d.DefensiveRoles.update=update
    c=load_clubs(CLUBS_PATH,'Ligue 1'); random.seed(20260923+k); match.simulate_match(c[(2*k)%len(c)],c[(2*k+1)%len(c)],record_every=5); return C
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    T=Counter()
    with ProcessPoolExecutor(4,max_tasks_per_child=1) as e:
        for r in e.map(un,range(4)): T.update(r)
    print('pressing équipe',round(T['pressing équipe']/T['n'],3),'contact',round(T['contact']/T['n'],3))
    for k,v in T.most_common():
        if k[:2]=='c ': print(k,round(v/T['contact'],2))
