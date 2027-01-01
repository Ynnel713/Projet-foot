import sys,json,glob,math,random
from collections import defaultdict
R=[r for f in glob.glob(sys.argv[1]+'/**/loi-*.json',recursive=True) for m in json.load(open(f)) for r in m]
X=[(d[0],d[2],d[3]**2,float(bool(q) and d[-1] is not False),d[4]) for d,p,q in R if d[0] in('lobée','relance') and q!=.5]
print(len(R),len(X))
def fit(X):
    w=[.9,.6,.7,.4]
    def ll(w):
        t=0
        for s,a,g,q,_ in X:
            p=a*(w[0]-(w[0]-w[1])*g)+(1-a)*(w[2]-(w[2]-w[3])*g); p=min(.999,max(.001,p)); t+=math.log(p if q else 1-p)
        return t
    b=ll(w); st=.1
    while st>.004:
        mv=False
        for i in range(4):
            for e in(st,-st):
                v=w[:]; v[i]=min(.999,max(.0,v[i]+e)); l=ll(v)
                if l>b+1e-9: w,b,mv=v,l,True
        if not mv: st/=2
    return w
P=lambda w,a,g:a*(w[0]-(w[0]-w[1])*g)+(1-a)*(w[2]-(w[2]-w[3])*g)
random.seed(1); random.shuffle(X); h=len(X)//2
w=fit(X[:h]); B=X[h:]; print('moitié',[round(v,3) for v in w]); W=fit(X); print('tout',[round(v,3) for v in W])
def t(nom,f):
    D=defaultdict(list)
    for x in B: D[f(x)].append((P(w,x[1],x[2]),x[3]))
    for k,v in sorted(D.items()): print(nom,k,len(v),f"{100*sum(p for p,_ in v)/len(v):.0f} {100*sum(q for _,q in v)/len(v):.0f}")
t('tout',lambda x:0); t('sorte',lambda x:x[0]); t('gêne',lambda x:round(x[2]**(1/2)*4)/4); t('précision',lambda x:int(x[1]*5)/5); t('longueur',lambda x:min(45,int(x[4]/10)*10))
