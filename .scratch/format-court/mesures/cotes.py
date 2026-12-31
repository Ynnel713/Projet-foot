"""Jeu sur les côtés et pressing, même lecteur : réel (SkillCorner) et moteur. python cotes.py reel|moteur N [réglages]
Lu toutes les 0,5 s ballon en jeu avec un porteur de champ, positions dans le sens de l'attaque."""
import sys,os,json,glob,csv,math,random,statistics as st
from collections import defaultdict,Counter
sys.path[:0]=[os.getcwd(),os.getcwd()+'/src']
def lire(suite):
    """suite : [(t, equipe, porteur, b, partenaires, adversaires{nom:pos})] ; b et positions vers le but adverse"""
    r=Counter(); prec=None; debut=None
    for t,e,h,b,at,op in suite:
        z='1er tiers' if b[0]<35 else 'milieu' if b[0]<70 else 'dernier tiers'
        cote=abs(b[1]-34)>20.2  # couloir extérieur : hors de la largeur de la surface
        r['n']+=1; r['contact 1,5 m']+=min(math.dist(b,o) for o in op.values())<=1.5; r['n '+z]+=1; r['couloir']+=cote; r['couloir '+z]+=cote
        r['le long de la touche (8 m)']+=abs(b[1]-34)>26
        ds=sorted(math.dist(b,o) for o in op.values()); r['somme adversaire le plus proche '+z]+=ds[0]; r['à 2 m ou moins '+z]+=ds[0]<=2; r['à 4 m ou moins '+z]+=ds[0]<=4; r['deux à 6 m ou moins '+z]+=ds[1]<=6
        r['bout de ligne']+=cote and b[0]>88.5
        # partenaire large et haut disponible côté ballon ou opposé
        r['ailier large à gauche et à droite']+=any(m[1]<13.8 for m in at) and any(m[1]>54.2 for m in at)
        if prec and prec[1]==e and prec[2]==h and .3<t-prec[0]<.8:
            v=[(math.dist(prec[5][n],prec[3])-math.dist(o,b))/(t-prec[0]) for n,o in op.items() if n in prec[5] and math.dist(prec[5][n],prec[3])<15]
            sp=[math.dist(prec[5][n],o)/(t-prec[0]) for n,o in op.items() if n in prec[5] and math.dist(prec[5][n],prec[3])<15 and math.dist(prec[5][n],prec[3])>math.dist(o,b)]
            r['m '+z]+=1; r['un adversaire fonce sur lui (4 m/s) '+z]+=any(x>4 for x in sp); r['deux adversaires viennent (3 m/s) '+z]+=sum(x>3 for x in sp)>=2
        prec=(t,e,h,b,at,op)
    return r
def grappe(suite,actions=None):
    r=Counter()
    for t,e,h,b,at,op in suite:
        if len(at)!=9: continue
        z=int(b[0]//15); r[f'R{z} n']+=1
        for i,x in enumerate(sorted(m[0]-b[0] for m in at)): r[f'R{z} p{i}']+=x
        for i,x in enumerate(sorted(m[0]-b[0] for m in op.values())[-10:]): r[f'R{z} o{i}']+=x
    for i,(t,e,h,b,at,op) in enumerate(suite):
        d=sorted(math.dist(b,m) for m in at); a=sorted(math.dist(b,o) for o in op.values()); tous=sorted(d+a)
        for j in (0,1,2): r[f'G coéquipier {j+1} (m)']+=d[j]; r[f'G adversaire {j+1} (m)']+=a[j]
        for m in (5,10,15): r[f'G coéquipiers à {m} m']+=sum(x<=m for x in d); r[f'G adversaires à {m} m']+=sum(x<=m for x in a)
        r['G trois joueurs à 2 m (%)']+=100*(sum(x<=2 for x in tous)>=2); r['G cinq joueurs à 8 m (%)']+=100*(sum(x<=8 for x in tous)>=4)
        y=[m[1] for m in at]+[b[1]]; r['G largeur équipe (m)']+=max(y)-min(y); X=[m[0] for m in at]+[b[0]]; r['G longueur équipe (m)']+=max(X)-min(X)
        y=[m[1] for m in op.values()]; r['G largeur adverse (m)']+=max(y)-min(y)
        for ac,ami,p in (actions[i] if actions else ()):
            if math.dist(p,b)<=10: r[('A ami : ' if ami else 'A adverse : ')+ac]+=1
    return r
def montre(q,c):
    if c['matchs']: print('=====',q,{k:round(c[k]/c['matchs'],2) for k in ('buts','tirs','corners','pertes','centres')})
    for z in range(1,6):
        n=c[f'R{z} n']
        if n>100: print(f"  ballon {15*z}-{15*z+15} m : partenaires",*(round(c[f'R{z} p{i}']/n) for i in range(9)),'| adversaires',*(round(c[f'R{z} o{i}']/n) for i in range(10)))
    print('  grappes :',{k[2:]:round(v/c['n'],2) for k,v in c.items() if k[:2]=='G '}); print('  à 10 m, par action :',{k[2:]:round(v/c['n'],2) for k,v in c.most_common() if k[:2]=='A ' and v/c['n']>.02})
    n=c['n']; print('==',q,n)
    for k in ('couloir','le long de la touche (8 m)','bout de ligne','ailier large à gauche et à droite'): print(f"  {k} : {c[k]/n:.1%}")
    for z in ('1er tiers','milieu','dernier tiers'):
        N,M=max(1,c['n '+z]),max(1,c['m '+z]); print(f"  {z} ({N/n:.0%}) : couloir {c['couloir '+z]/N:.0%} ; plus proche {c['somme adversaire le plus proche '+z]/N:.1f} m ; <=2 m {c['à 2 m ou moins '+z]/N:.0%} ; <=4 m {c['à 4 m ou moins '+z]/N:.0%} ; deux <=6 m {c['deux à 6 m ou moins '+z]/N:.0%} ; un fonce {c['un adversaire fonce sur lui (4 m/s) '+z]/M:.0%} ; deux viennent {c['deux adversaires viennent (3 m/s) '+z]/M:.0%}")
def reel(m):
    d=f'/home/user/Projet-foot/data/externe/skillcorner/{m}/{m}_'
    J=json.load(open(d+'match.json')); eq={p['id']:p['team_id'] for p in J['players']}; gk={p['id'] for p in J['players'] if p['player_role']['acronym']=='GK'}
    home=J['home_team']['id']; sens={}
    # sens d'attaque par équipe et période : position moyenne des deux gardiens
    F=[]; acc=defaultdict(list)
    for l in open(d+'tracking_extrapolated.jsonl'):
        f=json.loads(l)
        if f['frame']%5 or not f.get('period') or len(f['player_data'])<18: continue
        P={p['player_id']:(p['x'],p['y']) for p in f['player_data']}
        for k in P:
            if k in gk: acc[(eq[k],f['period'])].append(P[k][0])
        F.append((f['frame']/10,f['period'],(f.get('possession') or {}).get('player_id'),P))
    out=[]
    for t,per,h,P in F:
        if h not in P or h in gk: continue
        s=1 if st.fmean(acc[(eq[h],per)])<0 else -1; T=lambda q:(s*q[0]+52.5,s*q[1]+34)
        op={k:T(v) for k,v in P.items() if eq.get(k)!=eq[h]}
        if len(op)<8: continue
        out.append((t,eq[h],h,T(P[h]),[T(v) for k,v in P.items() if eq.get(k)==eq[h] and k!=h and k not in gk],op))
    r=lire(out); r.update(grappe(out)); return r
def moteur(a):
    k,*reg=a
    import scripts.processus,importlib
    from ligue1sim.clubs import load_clubs
    from ligue1sim.season import CLUBS_PATH
    from v2engine import match,decision
    for r in reg:
        n,v=r.split('=')
        if n=='ancien':  # déclencheur d'avant le 03c : passe en retrait
            import inspect,textwrap; from v2engine import defense as D
            if not hasattr(D,'_ancien'):
                D._ancien=1; q=textwrap.dedent(inspect.getsource(D.DefensiveRoles._watch_triggers)); a_,b_='progress > previous[2] + BACKWARD_PASS_M','progress < previous[2] - BACKWARD_PASS_M'; assert a_ in q; exec(q.replace(a_,b_),D.__dict__); D.DefensiveRoles._watch_triggers=D.__dict__.pop('_watch_triggers')
            continue
        if n=='envie': decision._TRANSITION_WEIGHTS[None]=(float(v),1/float(v)); continue
        v=float(v); from v2engine import bloc; import aeration
        if aeration.poser(n,v): continue
        import lateral
        if lateral.poser(n,v): continue
        import sorties
        if sorties.poser(n,v): continue
        if n=='lateraux': bloc.ROLE_PLACE_WITH_BALL.update({'latéral':(5+v,1.),'latéral défensif':(-3+v,-2.),'piston':(12+v,4.)}); continue
        if n=='milieux': bloc.GAP_DEF_MID_M=(10+v,15+v); bloc.GAP_MID_ATT_M=(max(5.,10-v),20-v); continue
        if n=='longueur_sans': bloc.SHAPE_WITHOUT_BALL=(v,40.); continue
        if n=='largeur': bloc.SHAPE_WITH_BALL=(42.,v); continue
        q,n=n.split('.'); m_=importlib.import_module('v2engine.'+q); assert hasattr(m_,n); setattr(importlib.import_module('v2engine.'+q),n,float(v))
    if not hasattr(match,'_tentes'):  # tacles tentés et gagnés, comptés à la source, une seule pose par processus
        match._tentes=[]; vrai=match.resolve_tackle
        def compte(*x,**y): q=vrai(*x,**y); match._tentes.append(q.won); return q
        match.resolve_tackle=compte
    match._tentes.clear()
    c=load_clubs(CLUBS_PATH,'Ligue 1'); random.seed(20260923+k)
    t=match.simulate_match(c[(2*k)%len(c)],c[(2*k+1)%len(c)],record_every=5)
    out=[]; actions=[]; dt=t.tick_seconds; pas=max(1,round(.5/dt))
    for i in range(0,len(t.ticks),pas):
        x=t.ticks[i]; h=next((p for p in x.players if p.name==x.ball.holder),None)
        if x.ball.dead or not h or h.poste=='GK': continue
        s=(lambda q:(q.x,q.y)) if h.team=='home' else (lambda q:(105-q.x,68-q.y))
        out.append((i*dt,h.team,h.name,s(h.position),[s(p.position) for p in x.players if p.team==h.team and p.name!=h.name and p.poste!='GK'],{p.name:s(p.position) for p in x.players if p.team!=h.team}))
        actions.append([((p.intention.action if p.intention else '?'),p.team==h.team,s(p.position)) for p in x.players if p.name!=h.name and p.poste!='GK'])
    import appuis; ap=appuis.releve(t)
    r=lire(out); r.update(grappe(out,actions)); r['centres']=sum(e.detail=='centre' for e in t.events); r['matchs']=1; r['tacles tentés']=len(match._tentes); r['tacles gagnés']=sum(match._tentes); r['buts']=t.home_goals+t.away_goals; r['tirs']=len(t.shots); r['corners']=sum(q.kind=='corner' for q in t.restarts); r['pertes']=sum(e.kind=='perte' for e in t.events); r['tacles']=sum(e.kind.startswith('tacle') for e in t.events); r['fautes']=sum(e.kind=='faute' for e in t.events); return {'cotes':r,'appuis':{z:dict(v) for z,v in ap.items()}}
def relire(d):
    T=Counter(); A=defaultdict(Counter)
    for f in glob.glob(d+'/**/cotes-*.json',recursive=True):
        for r in json.load(open(f)):
            T.update(r['cotes'])
            for z,v in r['appuis'].items(): A[z].update(v)
    montre(os.path.basename(d),T); print('  centres par match',round(T['centres']/T['matchs'],1),'sur',T['matchs'])
    for z in sorted(A): n=A[z]['n']; print('  passes',z,n,{k:round(v/n,2) for k,v in sorted(A[z].items()) if k!='n'})
if __name__=='__main__' and sys.argv[1]=='lire':
    for d in sys.argv[2:]: relire(d)
elif __name__=='__main__' and sys.argv[1]=='jouer':
    from concurrent.futures import ProcessPoolExecutor
    a,n,d=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    with ProcessPoolExecutor(4) as e: json.dump(list(e.map(moteur,[(k,*sys.argv[5:]) for k in range(a,a+n)])),open(os.path.join(d,f'cotes-{a}.json'),'w'))
elif __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    q=sys.argv[1]; T=Counter()
    with ProcessPoolExecutor(2) as e:
        for o in (e.map(reel,[os.path.basename(p) for p in sorted(glob.glob('/home/user/Projet-foot/data/externe/skillcorner/[0-9]*'))][:int(sys.argv[2])]) if q=='reel' else e.map(moteur,[(k,*sys.argv[3:]) for k in range(int(sys.argv[2]))])): T.update(o)
    montre(q,T)
