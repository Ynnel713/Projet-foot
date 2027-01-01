"""Gardien et centraux balle au pied (D-71, `03b` puis `03h`) : temps dehors, adversaire le plus proche au lâcher, ballons perdus.
python imprudence.py jouer DEBUT N DOSSIER [réglages] | lire DOSSIER..."""
import sys,os,json,glob,random,math; sys.path[:0]=[os.getcwd(),os.getcwd()+'/src']
from collections import Counter
def un(a):
    k,*reg=a; sys.path.insert(0,'.scratch/format-court/mesures'); import lateral
    for z in reg: n,v=z.split('='); assert lateral.poser(n,float(v))
    import scripts.processus
    from ligue1sim.clubs import load_clubs; from ligue1sim.season import CLUBS_PATH
    from v2engine import match
    c=load_clubs(CLUBS_PATH,'Ligue 1'); random.seed(20260923+k); t=match.simulate_match(c[(2*k)%len(c)],c[(2*k+1)%len(c)],record_every=2)
    r=Counter(matchs=1); dt=t.tick_seconds; ep=None
    def clore(ep,suite):
        if ep is None: return
        q=ep['q']; r[q+' prises']+=1; r[q+' s']+=ep['s']; r[q+' avance']+=ep['x1']-ep['x0']
        if ep['dehors']: r[q+' sorties']+=1; r[q+' s dehors']+=ep['dehors']; r[q+' sorties, adversaire à 3 m au lâcher']+=ep['d']<=3; r[q+' sorties, à 5 m']+=ep['d']<=5; r[q+' sorties perdues']+=suite is False; r[q+' le plus loin']+=ep['max']
        r[q+' reçu hors surface']+=ep['x0']>16.5; r[q+' lâché hors surface']+=ep['x1']>16.5; r[q+' lâché à 25 m et plus']+=ep['x1']>25; r[q+' avance de 8 m et plus']+=ep['x1']-ep['x0']>=8
        r[q+' lâcher à 2 m']+=ep['d']<=2; r[q+' perdues']+=suite is False
    for x in t.ticks:
        h=next((p for p in x.players if p.name==x.ball.holder),None)
        if x.ball.dead: clore(ep,None); ep=None; continue
        if h is None: continue
        if ep and h.name!=ep['n']: clore(ep,h.team==ep['e']); ep=None
        if h.poste not in('GK','DC'): continue
        X=h.position.x if h.team=='home' else 105-h.position.x; d=min(math.dist((h.position.x,h.position.y),(p.position.x,p.position.y)) for p in x.players if p.team!=h.team)
        if ep is None: ep=dict(n=h.name,e=h.team,q='gardien' if h.poste=='GK' else 'central',s=0,dehors=0,x0=X,x1=X,d=d,max=X)
        ep['s']+=dt; ep['x1']=X; ep['d']=d; ep['max']=max(ep['max'],X)
        if X>16.5 and h.poste=='GK': ep['dehors']+=dt
    return r
if __name__=='__main__':
    if sys.argv[1]=='lire':
        for d in sys.argv[2:]:
            T=Counter(); [T.update(m) for f in glob.glob(d+'/**/imprudence-*.json',recursive=True) for m in json.load(open(f))]; n=T['matchs']; g=max(1,T['gardien sorties'])
            print('==',os.path.basename(d),n,'matchs, deux équipes'); print('  gardien :',{k[8:]:round(v/n,2) for k,v in sorted(T.items()) if k.startswith('gardien ')},'; par sortie : plus loin à',round(T['gardien le plus loin']/g,1),'m du but')
            print('  centraux :',{k[8:]:round(v/n,2) for k,v in sorted(T.items()) if k.startswith('central ')})
    else:
        from concurrent.futures import ProcessPoolExecutor
        a,n,d=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        with ProcessPoolExecutor(4,max_tasks_per_child=1) as e: json.dump(list(e.map(un,[(k,*sys.argv[5:]) for k in range(a,a+n)])),open(os.path.join(d,f'imprudence-{a}.json'),'w'))
