"""Portrait des passes du réel (StatsBomb, Ligue 1 2015/16, 120 matchs tirés au hasard), définitions du banc.

Lecture simple du 29/12/2026, sans intervalle ni contrôle de sonde : ordres de grandeur pour cadrer la suite du `L190`.
    uv run python .scratch/v2-realisme/mesures/l190_portrait_passes.py [jeu]     # jeu : sans touches ni coups de pied arrêtés
    uv run python .scratch/v2-realisme/mesures/l190_portrait_passes.py sol relevé.json...
`sol` : relevés de `scripts.sonde_choix_passeur` (`reel` ou `jouer`), passes au sol en jeu vers un joueur de champ, reçues ou non, image du départ non
décalée ; recul : longueur x cos(angle) <= - 10 m ; avant : >= 10 m ; de côté : longueur x |sin(angle)| >= 20 m ; angle 0 vers le but adverse.
"""
import json,glob,sys,random,math
if sys.argv[1:2] == ['sol']:
    for f in sys.argv[2:]:
        done = [(q['reçue'], c[1], math.radians(c[2])) for m in json.load(open(f))['matchs'] for q in m['passes']['0'] for c in q['candidats'] if c[0] == 1.0]
        n, share = len(done), lambda test: sum(map(test, done)) / len(done)
        size = [sum(a <= d[1] < b for d in done) / n for a, b in ((0, 8), (8, 15), (15, 25), (25, 32), (32, 999))]
        print(f, n, 'reçues %.3f' % share(lambda d: d[0]), 'recul10 %.3f avant10 %.3f lateral20 %.3f' % (share(lambda d: d[1] * math.cos(d[2]) <= -10), share(lambda d: d[1] * math.cos(d[2]) >= 10),
              share(lambda d: d[1] * abs(math.sin(d[2])) >= 20)), 'longueur %.1f' % (sum(d[1] for d in done) / n), [round(x, 3) for x in size])
    sys.exit()
sys.path.insert(0, '.')
from collections import Counter
from v2engine import couloirs
fs=sorted(glob.glob('data/externe/statsbomb/events/*.json')); random.Random(1).shuffle(fs); fs=fs[:120]
c=Counter()
def sec(e): h,m,s=e['timestamp'].split(':'); return int(h)*3600+int(m)*60+float(s)
for f in fs:
    ev=sorted(json.load(open(f)),key=lambda e:e['index']); P=[]
    for e in ev:
        if e['type']['name']!='Pass': continue
        p=e['pass']; t=p.get('type',{}).get('name',''); out=p.get('outcome',{}).get('name')
        if 'jeu' in sys.argv and t not in ('','Recovery','Interception'): continue
        if out in ('Injury Clearance','Unknown'): continue
        x,y=e['location'][0]*105/120,e['location'][1]*68/80; u,v=p['end_location'][0]*105/120,p['end_location'][1]*68/80
        L=((u-x)**2+(v-y)**2)**.5; ok=out is None; h=p['height']['name']
        c['passes']+=1; c['ok']+=ok; c['long']+=L>32; c['long ok']+=ok and L>32; c['centre']+=bool(p.get('cross')); c['centre ok']+=bool(p.get('cross')) and ok
        c['haute']+=h=='High Pass'; c['basse']+=h=='Low Pass'; c['sol']+=h=='Ground Pass'
        c['recul 10']+=u-x<=-10; c['avant 10']+=u-x>=10; c['tete']+=p.get('body_part',{}).get('name')=='Head'
        c['prof']+=p.get('technique',{}).get('name')=='Through Ball' or bool(p.get('through_ball')); c['switch']+=abs(v-y)>=34
        for a,b in ((0,8),(8,15),(15,25),(25,32),(32,200)): c[f'L{a}-{b}']+=a<=L<b
        jeu=t in ('','Recovery','Interception')
        if ok:
            c['reçues']+=1; c['couloir '+couloirs.LANES[couloirs.lane('home',v)]]+=1
        P.append((e['possession'],e['team']['id'],e['player']['id'],p.get('recipient',{}).get('id'),sec(e),x,u,ok,e['period'],e.get('duration',0)))
    run=1
    for a,b in zip(P,P[1:]):
        if a[7] and a[1]==b[1] and a[0]==b[0] and a[8]==b[8]:
            c['paires']+=1
            if b[3]==a[2] and a[3]==b[2]:
                if b[4]-a[4]<=3: c['retour 3 s']+=1; c['une-deux']+=b[6]-a[5]>=5
    n=len(fs)
    pos=Counter(); 
    for a in P: 
        if a[7]: pos[a[0],a[8]]+=1
    for v in pos.values(): c['séq']+=1; c['séq passes']+=v; c['séq 10+']+=v>=10
n=len(fs); N=c['passes']
print(n,'matchs')
for k,v in c.items(): print(f"{k:32s} {v/n:8.1f}/match  {v/N:.3f}")
print('réussite',c['ok']/N,'longues réussies',c['long ok']/c['long'],'centres ok',c['centre ok']/c['centre'])
