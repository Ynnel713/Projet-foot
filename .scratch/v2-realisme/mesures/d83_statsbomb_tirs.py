"""Lecture indicative faite apres coup (24/12/2026) pour la dette D-83 : tirs reels par distance.
Source : StatsBomb (donnees ouvertes), Ligue 1, Premier League, Liga et Serie A 2015/16, lues dans l'archive sans la
decompresser ; reperes ramenes a 105 x 68 m. Tirs reels par distance : penaltys exclus. Moteur : serie CAL-BLANC, base,
graines 21 a 99 ;
ses tirs excluent deja les penaltys (measure_v2._new_shots), contres compris, comme au reel. Usage : .venv\\Scripts\\python.exe -I <ce fichier> data/externe/statsbomb/open-data-master.zip
.scratch/v2-realisme/mesures/L57b-apres2-100.json"""
import zipfile,sys,json,math,statistics as st
sys.stdout.reconfigure(encoding='utf-8')
z=zipfile.ZipFile(sys.argv[1]);R='open-data-master/data/'
J=lambda p:json.loads(z.read(R+p))
comp=J('competitions.json')
# repère StatsBomb 120x80 -> mètres 105x68
X=lambda p:(p[0]*105/120,p[1]*68/80)
rows=[];n=0;og=0
for c in comp:
    if c['season_name']!='2015/2016' or c['competition_name'] not in('Ligue 1','Premier League','La Liga','Serie A'): continue
    for m in J(f"matches/{c['competition_id']}/{c['season_id']}.json"):
        n+=1
        for e in J(f"events/{m['match_id']}.json"):
            if e['type']['name']=='Own Goal For': og+=1
            if e['type']['name']!='Shot' or e['period']>4: continue
            s=e['shot'];x,y=X(e['location']);d=math.hypot(105-x,34-y)
            gk=None;cone=0;near=99
            for f in s.get('freeze_frame',[]):
                if f['teammate']: continue
                fx,fy=X(f['location'])
                if f['position']['name']=='Goalkeeper': gk=(fx,fy);continue
                near=min(near,math.hypot(fx-x,fy-y))
                # dans le triangle ballon - poteaux
                a,b,p=(x,y),(105,34-3.66),(105,34+3.66)
                sg=lambda o,q,r:(q[0]-o[0])*(r[1]-o[1])-(q[1]-o[1])*(r[0]-o[0])
                v=[sg(a,b,(fx,fy)),sg(b,p,(fx,fy)),sg(p,a,(fx,fy))]
                if all(k>=0 for k in v) or all(k<=0 for k in v): cone+=1
            rows.append((s['type']['name'],s['body_part']['name'],d,s['outcome']['name'],s['statsbomb_xg'],cone,near,gk is not None and math.hypot(105-gk[0],34-gk[1]),bool(s.get('one_on_one')),s.get('freeze_frame') is not None))
print('matchs',n,'tirs',len(rows),'csc/match',round(og/n,3))
def L(t,r):
    if not r: return
    k=len(r);g=sum(a[3]=='Goal' for a in r);on=sum(a[3] in('Goal','Saved','Saved to Post') for a in r)
    print(f"{t:34s} {k/n:6.2f}/match  part {k/N:5.1%}  but {g/k:5.1%} ±{1.96*math.sqrt(g/k*(1-g/k)/k):.1%} cadrés {on/k:4.0%} contrés {sum(a[3]=='Blocked' for a in r)/k:4.0%} xG {st.mean(a[4] for a in r):.3f} buts/match {g/n:.2f}")
N=len(rows);L('tous',rows);L('penaltys',[a for a in rows if a[0]=='Penalty'])
r=[a for a in rows if a[0]!='Penalty'];N=len(r);L('hors penalty',r)
for lo,hi in((0,6),(6,11),(11,16),(16,20),(20,25),(25,30),(30,99)): L(f'{lo}-{hi} m',[a for a in r if lo<=a[2]<hi])
L('16 m ou moins',[a for a in r if a[2]<=16])
L('tête',[a for a in r if a[1]=='Head']);L('étiquette one_on_one',[a for a in r if a[8]])
f=[a for a in r if a[9]]
for k in(0,1,2): L(f'{k} déf. dans le triangle',[a for a in f if a[5]==k])
L('3+ déf.',[a for a in f if a[5]>=3])
for lo,hi in((0,1),(1,2),(2,3.5),(3.5,99)): L(f'adversaire {lo}-{hi} m',[a for a in f if lo<=a[6]<hi])
L('plus de 16 m',[a for a in r if a[2]>16])
d=json.load(open(sys.argv[2],encoding='utf-8'))
i=[j for j,m in enumerate(d['matchs']) if 21<=m<=99]
e=[{c:v[j] for c,v in d['par match'].items()} for j in i]
if len(e)!=79: sys.exit(f'{len(e)} matchs moteur au lieu de 79')
q='part des tirs de près (16 m)';k=len(e)
near=sum(2*a['tirs par équipe']*a[q] for a in e)/k;tot=sum(2*a['tirs par équipe'] for a in e)/k;b=sum(a['buts par match'] for a in e)/k
rate=lambda s:sum(a[3]=='Goal' for a in s)/len(s)
rn,rf=rate([a for a in r if a[2]<=16]),rate([a for a in r if a[2]>16]);pen=sum(a[0]=='Penalty' and a[3]=='Goal' for a in rows)/n
print(f"moteur, {k} matchs : tirs {tot:.2f}, 16 m ou moins {near:.2f}, plus loin {tot-near:.2f}, buts {b:.2f}")
print(f"tirs du moteur, réussite réelle par zone ({rn:.3f} ; {rf:.3f}), penaltys réels ajoutés ({pen:.2f}) : {near*rn+(tot-near)*rf+pen:.2f} buts")
