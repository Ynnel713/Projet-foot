"""Vitesse des frappes de 2 matchs Metrica (suivi à 25 images par seconde), plus grande moyenne sur 0,24 s."""
import csv,math,statistics as st
R=[]
for g in(1,2):
    d=f'/home/user/Projet-foot/data/externe/metrica/Sample_Game_{g}/Sample_Game_{g}_'
    T={}
    rows=list(csv.reader(open(d+'RawTrackingData_Home_Team.csv')))[3:]
    for r in rows:
        try:T[int(r[1])]=(float(r[-2])*105,float(r[-1])*68)
        except ValueError: pass
    for e in csv.DictReader(open(d+'RawEventsData.csv')):
        if e['Type']!='SHOT': continue
        n=int(e['Start Frame']); b=T.get(n)
        if not b or not math.isfinite(b[0]): continue
        gx=105 if b[0]>52.5 else 0; V=[]
        for a in range(n,n+15):
            p,r=T.get(a),T.get(a+6)
            if p and r and math.isfinite(p[0]+r[0]) and 0<=r[0]<=105 and abs(r[0]-gx)<abs(p[0]-gx): V.append(math.dist(p,r)/.24)
        R.append((max(V) if V else None,math.dist(b,(gx,34)),e['Subtype']))
v=sorted(x[0] for x in R if x[0]); print(len(v),'frappes Metrica moyenne',st.fmean(v),[round(v[int(p*(len(v)-1))],1) for p in(.1,.25,.5,.75,.9)]); print([(round(a or 0,1),round(b),c) for a,b,c in R])
