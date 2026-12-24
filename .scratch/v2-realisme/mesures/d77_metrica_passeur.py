"""Lecture indicative faite apres coup (24/12/2026) pour la dette D-77 : adversaire le plus proche du passeur au depart
de la passe, controle et une touche confondus. PASS ne contient que les passes reussies (toutes ont un receveur) ; les passes
interceptees (BALL LOST, sous-type INTERCEPTION) sont ajoutees dans une seconde lecture. Source : Metrica Sports, echantillon, 3 matchs anonymes,
22 joueurs suivis, lus dans l'archive. Usage : .venv\\Scripts\\python.exe -I <ce fichier> data/externe/metrica/sample-data-master.zip"""
import zipfile,sys,json,csv,io,math,re,collections,statistics as st
sys.stdout.reconfigure(encoding='utf-8')
z=zipfile.ZipFile(sys.argv[1]);R='sample-data-master/data/'
T=lambda p:z.read(R+p).decode('utf-8-sig')
f=lambda v:float('nan') if v in('','NaN') else float(v)
def g12(g):
    tr={}
    for side in('Home','Away'):
        rows=list(csv.reader(io.StringIO(T(f'Sample_Game_{g}/Sample_Game_{g}_RawTrackingData_{side}_Team.csv'))))
        h=rows[2];cols=[(h[i],i) for i in range(3,len(h)) if h[i] and h[i]!='Ball']
        bi=h.index('Ball') if 'Ball' in h else len(h)-2
        for r in rows[3:]:
            d=tr.setdefault(int(r[1]),{'Home':{},'Away':{}})
            for n,i in cols:
                x,y=f(r[i]),f(r[i+1])
                if x==x: d[side][n.replace(' ','')]=(x*105,y*68)
            if side=='Home': d['ball']=f(r[bi])==f(r[bi])
    ev=[(e['Team'],e['Type'],e['Subtype'],int(e['Start Frame']),e['From'].replace(' ','')) for e in csv.DictReader(io.StringIO(T(f'Sample_Game_{g}/Sample_Game_{g}_RawEventsData.csv')))]
    return tr,ev
def g3():
    m=T('Sample_Game_3/Sample_Game_3_metadata.xml')
    print('meta',re.findall(r'<(?:FieldSize|Width|Height|FrameRate)[^>]*>[^<]*',m)[:6],'postes',re.findall(r'Position[^<]{0,60}',m)[:4])
    pl=dict((a,b) for a,b in re.findall(r'<Player [^>]*?id="([^"]+)"[^>]*?teamId="([^"]+)"',m))
    spec=re.findall(r'<DataFormatSpecification.*?</DataFormatSpecification>',m,re.S);chan=[]
    for s in spec:
        a,b=re.search(r'startFrame="(\d+)"',s),re.search(r'endFrame="(\d+)"',s)
        ids=re.findall(r'playerChannelId="([^"]+)_x"',s);chan.append((int(a[1]),int(b[1]),ids))
    ch=dict(re.findall(r'<PlayerChannel [^>]*?id="([^"]+)_x" playerId="([^"]+)"',m))
    print('joueurs',len(pl),'plages',[(a,b,len(i)) for a,b,i in chan])
    ids=chan and None;tr={}
    for l in T('Sample_Game_3/Sample_Game_3_tracking.txt').splitlines():
        p=l.split(':');k=int(p[0]);c=next((i for a,b,i in chan if a<=k<=b),None)
        if c is None: continue
        d={'FIFATMA':{},'FIFATMB':{},'ball':'NaN' not in p[2]}
        for i,xy in zip(c,p[1].split(';')):
            x,y=map(f,xy.split(','))
            if x==x: q=ch.get(i,i);d.setdefault(pl.get(q),{})[q]=(x*105,y*68)
        tr[k]=d
    ev=[]
    for e in json.loads(T('Sample_Game_3/Sample_Game_3_events.json'))['data']:
        s=e['subtypes'];s=s if isinstance(s,list) else [s]
        ev.append((e['team']['id'],e['type']['name'],','.join(x['name'] for x in s if x),e['start']['frame'],(e['from'] or {}).get('id','')))
    return tr,ev
ALL=[];AVEC=[]
for g in(1,2,3):
    tr,ev=g12(g) if g<3 else g3()
    act=[d for d in tr.values() if d['ball']]
    n=[sum(len(v) for k,v in d.items() if k!='ball') for d in act]
    print(f'\nMatch {g}: images {len(tr)} ({len(tr)/25/60:.0f} min), ballon en jeu {len(act)/len(tr):.0%}, 22 joueurs {sum(a>=22 for a in n)/len(n):.1%}, événements {len(ev)}')
    print(collections.Counter(e[1] for e in ev).most_common(10))
    D=[];I=[];miss=0
    for t,ty,su,k,p in ev:
        perdue=ty=='BALL LOST' and 'INTERCEPTION' in su
        if ty!='PASS' and not perdue: continue
        d=tr.get(k);o=d and [v for kk,v in d.items() if kk not in('ball',t,None)]
        if not d or p not in d.get(t,{}) or not o or not o[0]: miss+=not perdue;continue
        a=d[t][p];(I if perdue else D).append(min(math.dist(a,b) for b in o[0].values()))
    ALL+=D;AVEC+=D+I
    if D: print('adversaire le plus proche à la passe : n',len(D),'manquants',miss,'médiane',round(st.median(D),2),'m ; 3 m ou moins',f'{sum(x<=3 for x in D)/len(D):.1%}')
print(f'\nTrois matchs, passes réussies : n {len(ALL)}, médiane {st.median(ALL):.2f} m ; 3 m ou moins {sum(x<=3 for x in ALL)/len(ALL):.1%}')
print(f'Avec les passes interceptées : n {len(AVEC)}, médiane {st.median(AVEC):.2f} m ; 3 m ou moins {sum(x<=3 for x in AVEC)/len(AVEC):.1%}')
