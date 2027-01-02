# Lecture M2 de Fred (`format-court/1.06`). python glissement_moteur.py PREFIXE [DEBUT N] : écrit PREFIXE-reel.json et PREFIXE-moteur.json, lus par glissement_moteur_lire.py PREFIXE
# Écart joueur-place du milieu côté ballon, par rôle et temps depuis que le ballon est sur ce côté ; et glissement par poste du moteur
import sys,os,random,json,glob,csv; R=os.getcwd(); sys.path[:0]=[R,R+'/src',R+'/.scratch/format-court/mesures']
def un(k):
    import scripts.processus
    from v2engine import match,defense
    from ligue1sim.clubs import load_clubs; from ligue1sim.season import CLUBS_PATH
    vrai=defense.DefensiveRoles.update; der=[-9.]; L=[]; dep=[None,0.]
    def update(self,players,ball,bloc,now_s,situations=None,*a,**p):
        x=vrai(self,players,ball,bloc,now_s,situations,*a,**p)
        h=next((q for q in players if q.name==ball.holder),None)
        yb=ball.position.y-34; c=(1 if yb>0 else -1) if abs(yb)>=20 else 0
        if c!=dep[0]: dep[0]=c; dep[1]=now_s
        if h is None or h.poste=='GK' or now_s-der[0]<1 or bloc is None: return x
        der[0]=now_s; e='away' if h.team=='home' else 'home'; s=(lambda q:(q.x,q.y)) if h.team=='home' else (lambda q:(105-q.x,68-q.y))
        D=[q for q in players if q.team==e and q.poste!='GK']
        if len(D)!=10: return x
        b=s(h.position); J=[]
        for q in D:
            A=self.assignments.get(q.name); pl=s(bloc.reference(q,h.position,defense.DEFENSE_PLACEE,now_s)); J.append([q.name,q.poste,A.role if A else 'bloc',*s(q.position),*pl,*(s(A.target) if A else pl)])
        L.append([b[0],b[1],now_s-dep[1],J]); return x
    defense.DefensiveRoles.update=update; c=load_clubs(CLUBS_PATH,'Ligue 1'); random.seed(20260923+k); match.simulate_match(c[(2*k)%len(c)],c[(2*k+1)%len(c)]); return L
def reel(m):
    from scripts.suivi_reel import read_skillcorner
    H={};L=[];dep=[None,0.]
    for r in csv.DictReader(open(glob.glob(f"{R}/data/externe/skillcorner/{m}/*dynamic_events.csv")[0],encoding='utf8')):
        if r["event_type"]=="player_possession" and r["player_position"]!="GK":
            for f in range(int(r["frame_start"]),int(r["frame_end"])+1): H[f]=r["player_id"]
    for q in read_skillcorner(m):
        h=next((p for p in q.players if p.id==H.get(q.number)),None); t=q.period*10000+q.time_s
        if h is not None:
            yb=h.y-34; c=(1 if yb>0 else -1) if abs(yb)>=20 else 0
            if c!=dep[0]: dep[:]=[c,t]
        if q.number%10 or h is None or q.phase is None: continue
        s=(lambda q:(q.x,q.y)) if h.team=='home' else (lambda q:(105-q.x,68-q.y)); D=[p for p in q.players if p.team!=h.team and p.role!='GK']
        if len(D)==10: L.append([*s(h),t-dep[1],[[p.id,p.role,'?',*s(p)] for p in D]])
    return L
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4,max_tasks_per_child=1) as ex:
        V=list(ex.map(reel,sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob(R+"/data/externe/skillcorner/*/*_match.json")))); json.dump(V,open(sys.argv[1]+'-reel.json','w')); print('réel ok',flush=True)
        json.dump(list(ex.map(un,range(*((int(sys.argv[2]),int(sys.argv[2])+int(sys.argv[3])) if len(sys.argv)>3 else (696,708))))),open(sys.argv[1]+'-moteur.json','w')); print('fini')
