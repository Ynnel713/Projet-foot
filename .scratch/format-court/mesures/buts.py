"""Où entrent les tirs cadrés, à quelle distance du gardien, avec quel geste. python buts.py jouer DEBUT N DOSSIER [réglages] | lire DOSSIER"""
import sys,os,math,json,glob,random,dataclasses,statistics as st
from collections import Counter
sys.path[:0]=[os.getcwd(),os.getcwd()+'/src']
def un(a):
    import scripts.processus
    k,*reg=a; sys.path.insert(0,'.scratch/format-court/mesures'); import lateral
    for z in reg: n,v=z.split('='); assert lateral.poser(n,float(v))
    from ligue1sim.clubs import load_clubs
    from ligue1sim.season import CLUBS_PATH
    from v2engine import match
    if not hasattr(match,'_y'):  # arrivée visée sur la ligne, une seule pose par processus
        match._y=[]; vrai=match.draw_shot_error
        def note(h,g,*a,**q):
            e=vrai(h,g,*a,**q); y=None
            if e is not None:
                d=math.atan2(g.y-h.position.y,g.x-h.position.x)+e[0]; dx=g.x-h.position.x; y=h.position.y+math.tan(d)*dx if dx*math.cos(d)>0 else None
            match._y.append(y); return e
        match.draw_shot_error=note
    match._y.clear()
    c=load_clubs(CLUBS_PATH,'Ligue 1'); random.seed(20260923+k)
    t=match.simulate_match(c[(2*k)%len(c)],c[(2*k+1)%len(c)],record_every=5); S=[dataclasses.asdict(s) for s in t.shots]; L=[s for s in S if s['origin']!='penalty']; ok=len(L)==len(match._y)
    for i,s in enumerate(L): s['line_y_m']=match._y[i] if ok else None
    return S
def lire(d):
    T=[s for f in glob.glob(d+'/**/buts-*.json',recursive=True) for m in json.load(open(f)) for s in m if s['origin']!='penalty']
    C=[s for s in T if s['outcome'] in('but','capté','repoussé','claqué') and s['line_y_m'] is not None]; print(len(T),'tirs hors penalty,',len(C),'cadrés',Counter(s['outcome'] for s in C))
    for nom,f in(('écart au centre du but',lambda s:min(3,int(abs(s['line_y_m']-34)/.915))),('écart au gardien (m)',lambda s:None if s['keeper_gap_m'] is None else min(5,int(s['keeper_gap_m']/.5))),('distance du tir',lambda s:min(5,int(((s['x']-(105 if s['team']=='home' else 0))**2+(s['y']-34)**2)**.5/5))),('geste',lambda s:s['keeper_reaction'])):
        print(nom)
        for z in sorted({f(s) for s in C},key=str):
            L=[s for s in C if f(s)==z]; b=[s for s in L if s['outcome']=='but']; print('  ',z,f"{len(L)/len(C):.0%} des cadrés, {len(b)/len(L):.0%} marqués, {len(b)/max(1,sum(s['outcome']=='but' for s in C)):.0%} des buts")
if sys.argv[1]=='lire': lire(sys.argv[2])
elif __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    a,n,d=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    with ProcessPoolExecutor(4,max_tasks_per_child=1) as e: json.dump(list(e.map(un,[(k,*sys.argv[5:]) for k in range(a,a+n)])),open(os.path.join(d,f'buts-{a}.json'),'w'))
