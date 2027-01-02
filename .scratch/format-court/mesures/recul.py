# quand le ballon avance vite vers le but, de combien les quatre derniers reculent-ils ? réel contre moteur
import sys,os,math,json,glob,statistics as st; sys.path[:0]=['/home/user/Projet-foot/.scratch/format-court/mesures',os.getcwd(),os.getcwd()+'/src']
def lire(I):
    """I : (t, équipe qui a ou a eu le ballon, x ballon, {nom:(eq,x,gk)}, arrêt) à 5 Hz"""
    L=[]; i=0
    while i+15<len(I):
        t,e,b,J,m=I[i]; F=I[i:i+16]
        if e is None or b is None or any(f[4] or f[1]!=e or f[2] is None for f in F) or F[15][0]-t>3.3: i+=1; continue
        g=(lambda x:105-x) if e=='home' else (lambda x:x); B=[g(f[2]) for f in F]
        if not 40<=B[0]<75 or B[0]-B[15]<10: i+=1; continue
        D=sorted(((g(q[1]),n) for n,q in J.items() if q[0]!=e and not q[2]))[:4]
        if len(D)<4 or any(n not in f[3] for f in F for _,n in D): i+=1; continue
        pos=[sum(g(f[3][n][1]) for _,n in D)/4 for f in F]; v0=(g(I[i+1][3][D[0][1]][1])-g(J[D[0][1]][1]))/.2 if i else 0
        A=[sum(1 for q in J.values() if q[0]!=e and not q[2] and g(q[1])<B[k]) for k in(0,)]
        L.append([B[0],*(B[0]-B[k] for k in(5,10,15)),pos[0],*(pos[0]-pos[k] for k in(5,10,15)),(pos[1]-pos[0])/.2]); i+=15
    return L
def un(a):
    k,*r=a; import serre; G=[]; serre.relever=lambda k,t:G.append(t) or {'k':k}; serre.un((k,*r)); t=G[0]; I=[]; e=None
    for x in t.ticks[::round(.2/t.tick_seconds)]:
        h=next((p.team for p in x.players if p.name==x.ball.holder),None); e=None if x.ball.dead else h or e
        I.append((x.minute*60,e,x.ball.position.x,{p.name:(p.team,p.position.x,p.poste=='GK') for p in x.players},x.ball.dead))
    return lire(I)
def reel(m):
    import csv; from scripts.suivi_reel import read_skillcorner
    H={};I=[];e=None;Z={}
    for r in csv.DictReader(open(glob.glob(f"data/externe/skillcorner/{m}/*dynamic_events.csv")[0],encoding='utf8')):
        if r['event_type']=='player_possession':
            for f in range(int(r['frame_start']),int(r['frame_end'])+1): H[f]=r['player_id']
    for l in open(glob.glob(f"data/externe/skillcorner/{m}/*tracking_extrapolated.jsonl")[0]):
        q=json.loads(l); b=q.get('ball_data') or {}
        if b.get('x') is not None: Z[q['frame']]=b['x']
    for q in read_skillcorner(m):
        if q.number%2: continue
        J={p.id:(p.team,p.x,p.role=='GK') for p in q.players}; h=H.get(q.number); mort=q.phase is None; e=None if mort else J[h][0] if h in J else e
        bx=q.ball[0] if q.ball else None
        if h in J and bx is None: bx=J[h][1]
        I.append((q.period*10000+q.time_s,e,bx,J,mort))
    return lire(I)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    T=sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob("data/externe/skillcorner/*/*_match.json"))
    with ProcessPoolExecutor(4,max_tasks_per_child=1) as ex: R=list(ex.map(reel,T)) if sys.argv[1]=='reel' else list(ex.map(un,[(k,) for k in range(4)]))
    X=[r for m in R for r in m]; print(sys.argv[1:],len(X),'avancées de 10 m ou plus en 3 s'); f=lambda i,Q:round(st.fmean(r[i] for r in Q),2)
    for lo,hi in((40,55),(55,75)):
        Q=[r for r in X if lo<=r[0]<hi]
        if Q: print(f"  ballon à {lo}-{hi} ({len(Q)}) : ballon avance 1/2/3 s {f(1,Q)} {f(2,Q)} {f(3,Q)} ; ligne à {f(4,Q)} m (ballon {f(0,Q)}), recule {f(5,Q)} {f(6,Q)} {f(7,Q)} ; déjà en train de reculer {f(8,Q)*-1:.2f} m/s")
