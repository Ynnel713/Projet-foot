"""Photo du jeu, une fois par seconde de possession tenue par un joueur de champ, mêmes calculs au réel (20 matchs) et chez nous ; et chaque possession individuelle.
  photo.py reel OUT | photo.py jouer DEBUT N OUT [LEVIER] | photo.py lire REEL OUT..."""
import json, math, sys, os
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.getcwd()]
import scripts.processus  # noqa
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from scripts import sonde_espace_receveur as se, suivi_reel as sr, sonde_choix_passeur as cp
FPS=10
def snap(men, who, past, ball_v=None):
    """Une image : porteur, 10 partenaires, 10 adversaires de champ."""
    me=men[who]; w=1 if me.team=='home' else -1
    mates=[(n,m) for n,m in men.items() if m.team==me.team and not m.keeper and n!=who]; foes=[(n,m) for n,m in men.items() if m.team!=me.team and not m.keeper]
    if len(mates)<8 or len(foes)<8: return None
    dm=sorted(se.gap(me,m) for _,m in mates); df=sorted(se.gap(me,m) for _,m in foes)
    X=lambda m:(m.x if w>0 else 105-m.x); o={}
    o['adv 1']=df[0]; o['adv 2']=df[1]; o['adv 3']=df[2]; o['part 1']=dm[0]; o['part 2']=dm[1]; o['part 3']=dm[2]
    for r in (10,20): o[f'adv <{r}']=sum(d<r for d in df); o[f'part <{r}']=sum(d<r for d in dm)
    at=[me]+[m for _,m in mates]; de=[m for _,m in foes]
    for lab,g in(('att',at),('déf',de)):
        ys=sorted(m.y for m in g); xs=sorted(X(m) for m in g)
        o[f'{lab} largeur']=ys[-1]-ys[0]; o[f'{lab} longueur']=xs[-1]-xs[0]; o[f'{lab} dispersion']=math.sqrt(np.var([m.x for m in g])+np.var([m.y for m in g]))
    dx=sorted(105-X(m) for m in de)  # hauteur de la défense depuis son but
    o['déf ligne (m du but)']=dx[0]; o['déf ligne − ballon']=(105-X(me))-dx[0]
    o['déf derrière ballon']=sum(X(m)>X(me) for m in de); o['centre déf − ballon, travers']=abs(np.mean([m.y for m in de])-me.y)
    o['porteur, écart à l’axe']=abs(me.y-34); o['porteur, hauteur']=X(me)
    o['part libre à 8 m']=sum(min(se.gap(m,f) for _,f in foes)>=8 for _,m in mates)/len(mates); o['part, adv plus proche']=np.mean([min(se.gap(m,f) for _,f in foes) for _,m in mates])
    if past:
        def v(n,m):
            p=past.get(n); return ((m.x-p.x)/.3,(m.y-p.y)/.3) if p else None
        for lab,g in(('part',mates),('adv',foes)):
            sp=[];to=[];up=[]
            for n,m in g:
                q=v(n,m)
                if q is None or math.hypot(*q)>12: continue
                d=max(.5,se.gap(m,me)); sp.append(math.hypot(*q)); to.append((q[0]*(me.x-m.x)+q[1]*(me.y-m.y))/d); up.append(q[0]*w)
            if sp: o[f'{lab} vitesse']=np.mean(sp); o[f'{lab} vers le ballon (m/s)']=np.mean(to); o[f'{lab} vers le but adverse (m/s)']=np.mean(up); o[f'{lab} > 4 m/s']=np.mean([s>4 for s in sp])
        q=v(who,me)
        if q: o['porteur vitesse']=math.hypot(*q)
    return o
def near(men,who):
    f=se.rivals(men,men[who].team); return se.gap(men[who],f[se.nearest(men[who],f)]) if f else math.nan
TIRS=[]
AG=(0,5,10,15,20,30)
def spell(dur,adv,end): return {'durée':dur,'fin':end,**{f'adv à {a/10:g} s':adv.get(a,math.nan) for a in AG},'adv fin':adv.get('fin',math.nan)}
def passe(me,him,got):
    w=1 if me.team=='home' else -1; dx=w*(him.x-me.x)
    return {'passes reçues':got,'passes vers une aile':abs(him.y-34)>20.16,'passes, passeur sur une aile':abs(me.y-34)>20.16,'passes, retrait 10 m ou plus':dx<=-10,'passes, avance 10 m ou plus':dx>=10,'passes, longueur':se.gap(me,him)}
def ajoute(r,ps):
    for k in (ps[0] if ps else {}): r['s'][k]=[float(sum(p[k] for p in ps)),len(ps)]
    return r
def real(mid):
    ev=se.possessions(mid); frames={f.number:({p.id:se.Man(p.team,p.x,p.y,p.role=='GK',p.detected) for p in f.players}) for f in sr.read_skillcorner(mid)}
    shots=[];sp=[]
    for a in ev:
        if se.after_stoppage(a): continue
        s,e,w=int(a['frame_start']),int(a['frame_end']),a['player_id']
        if s not in frames or w not in frames[s] or frames[s][w].keeper: continue
        for k in range(s,e+1):
            if k%10==0 and k in frames and w in frames[k]:
                o=snap(frames[k],w,frames.get(k-3))
                if o: shots.append(o)
        if a['start_type']=='pass_reception':
            adv={i:near(frames[s+i],w) for i in AG if s+i<=e and s+i in frames and w in frames[s+i]}
            if e in frames and w in frames[e]: adv['fin']=near(frames[e],w)
            sp.append(spell((e-s)/10,adv,a['end_type']))
    mort={int(x['frame_end']) for x in ev if se.after_stoppage(x)}
    ps=[passe(frames[a][b],frames[a][c],k is not None) for a,b,c,k in cp.aimed_passes(ev,se.ball_heights(mid)) if a not in mort and a in frames and b in frames[a] and c in frames[a] and not frames[a][b].keeper and not frames[a][c].keeper]
    return ajoute(pack(shots,sp)|{'match':mid},ps)
def pack(shots,sp):
    ks=sorted({k for o in shots for k in o}); s={k:[float(np.nansum([o.get(k,np.nan) for o in shots])),int(np.sum([k in o for o in shots]))] for k in ks}
    for k in ['durée','adv fin']+[f'adv à {a/10:g} s' for a in AG]:
        v=np.array([x[k] for x in sp],float); v=v[np.isfinite(v)]; s['poss. '+k]=[float(v.sum()),len(v)]
    v=np.array([x['adv à 1 s'] for x in sp]); v=v[np.isfinite(v)]
    for m in (2,3,5): s[f'poss. adv à {m} m ou moins à 1 s']=[float((v<=m).sum()),len(v)]
    d=np.array([x['durée'] for x in sp]); s['poss. sous 1 s']=[float((d<1).sum()),len(d)]; s['poss. plus de 3 s']=[float((d>3).sum()),len(d)]
    return {'s':s,'durées':d.round(1).tolist()}
class Probe(se.PassProbe):
    def __init__(s,i): super().__init__(i); s.h=[]; s.shots=[]; s.sp=[]; s.cur=None; s.last=None; s.got=False; s.ctl=[]; s.ps=[]; s.tirs=0
    def settle(s,holder,men,now):
        passer,target,before,_=s.open; ok=holder is not None and holder!=passer and men[holder].team==before[passer].team; him=holder if ok else target
        if holder!=passer and not before[passer].keeper and not before[him].keeper: s.ps.append(passe(before[passer],before[him],ok))
        super().settle(holder,men,now)
    def end(s,now,how):
        if s.cur and s.cur['reçu']:
            c=s.cur; s.sp.append(spell(round(c['k']/10,1),c['adv']|{'fin':c['now']},how)); s.ctl.append(c['ctl'] if c['ctl'] is not None else c['k']/10)
        s.cur=None
    def __call__(s,now,players,ball,sc):
        rec=ball.receiver; super().__call__(now,players,ball,sc)
        men=se.photo(players); s.h.append(men); s.h=s.h[-4:]
        h=ball.holder; dead=ball.restart is not None or sc is not None
        if s.cur and (dead or h!=s.cur['who']): s.end(now,'')
        if dead or h is None: 
            if dead: s.flight=False; s.camp=None
            return
        if s.cur is None: s.cur={'who':h,'k':0,'adv':{},'now':math.nan,'reçu':ball.receiving and s.flight and not men[h].keeper and men[h].team==s.camp,'ctl':None}
        s.camp=men[h].team; c=s.cur
        if c['k'] in AG: c['adv'][c['k']]=near(men,h)
        c['now']=near(men,h)
        if c['ctl'] is None and not ball.receiving: c['ctl']=c['k']/10
        c['k']+=1; s.flight=True
        if round(now*10)%10==0 and not men[h].keeper:
            o=snap(men,h,s.h[0] if len(s.h)==4 else None)
            if o: s.shots.append(o)
    flight=False; camp=None
def ours(job):
    i,lev=job
    if lev: import amont_leviers; amont_leviers.poser(lev)
    from v2engine import match as me_; TIRS.clear(); vrai=me_._execute; n=[0]
    def ex(ball,holder,action,*a,**k):
        n[0]+=action.kind=='shot'; return vrai(ball,holder,action,*a,**k)
    me_._execute=ex
    try: p=Probe(i); out=se.play(i,90.0,collector=p)
    finally: me_._execute=vrai
    TIRS.append(n[0]); r=pack(p.shots,p.sp)|{'match':i,'score':out['score']}
    r['s']['poss. contrôle (s)']=[float(np.sum(p.ctl)),len(p.ctl)]; r['s']['buts']=[float(sum(out['score'])),1]; r['s']['passes tentées']=[float(p.counts['passes']),1]
    r['s']['tirs (les deux équipes)']=[float(TIRS.pop(0)),1]
    return ajoute(r,p.ps)
def lire(real,outs):
    def tab(rs): 
        ks=sorted({k for r in rs for k in r['s']}); return ks,{k:np.array([r['s'].get(k,[0,0]) for r in rs],float) for k in ks}
    kr,R=tab(real); O=[(n,tab(o)[1]) for n,o in outs]
    rng=np.random.default_rng(1); print(f"{'':34}{'réel':>8}"+''.join(f'{n[:11]:>12}' for n,_ in O)+'   écart (en écarts-types entre vrais matchs)')
    rows=[]
    for k in O[0][1]:
        f=lambda t:t[:,0].sum()/max(t[:,1].sum(),1e-9)
        if k not in R: rows.append((0,k,None,[f(o[k]) for _,o in O],None)); continue
        per=R[k][:,0]/np.maximum(R[k][:,1],1e-9); sd=per.std(ddof=1); v=[f(o[k]) for _,o in O]; rows.append((abs(v[0]-f(R[k]))/sd,k,f(R[k]),v,sd))
    for z,k,r,v,sd in sorted(rows,key=lambda x:-x[0]): print(f"{k:34}"+(f'{r:8.2f}' if r is not None else '        ')+''.join(f'{x:12.2f}' for x in v)+(f"   {(v[0]-r)/sd:+.1f}" if sd else ''))
if __name__=='__main__':
    a=sys.argv
    if a[1]=='reel':
        with ProcessPoolExecutor(4) as e: json.dump(list(e.map(real,sr.skillcorner_ids())),open(a[2],'w'))
    elif a[1]=='jouer':
        lev=a[5] if len(a)>5 else ''
        with ProcessPoolExecutor(min(4,int(a[3]))) as e: json.dump(list(e.map(ours,[(i,lev) for i in range(int(a[2]),int(a[2])+int(a[3]))],chunksize=1)),open(a[4],'w'))
    else: lire(json.load(open(a[2])),[(os.path.basename(f)[:-5],json.load(open(f))) for f in a[3:]])
