import sys,math,itertools; sys.path[:0]=['.','src']
from v2engine import shooting as s; from v2engine.movement import PlayerState; from v2engine.geometry import Vec2 as V
from v2engine.gardien import placement
from concurrent.futures import ProcessPoolExecutor
G=V(105,34); D=((8,0),(11,0),(14,0),(17,0),(20,0),(23,0),(26,0),(29,0),(11,7),(16,9))
def p(n,t,at,poste,**a): return PlayerState(n,t,poste,at,V(0,0),60.,60.,60.,V(0,0),attributes=a)
def un(a):
    aim,dv,sg,r=a; s.AIM_INSIDE_POST_M=aim; s.KEEPER_DIVE_MPS=dv; s.SHOT_ERROR_SIGMA_RAD=sg; s.KEEPER_REACTION_S=r; R=[]
    for d,y in D:
        at=V(105-d,34+y); k=p("g","away",V(103,34),"GK",Reflexes=75,Agility=65,**{"Jumping Reach":60,"One on Ones":75}); k.position=placement(k,at,40.)
        h=p("h","home",at,"BU",Finishing=60,Composure=60,**{"Long Shots":60}); w,u=s.on_target_axes(h,G,[])
        R.append(s.physical_shot_chance(h,G,k,[k])/s.base_chance(at,G))
    e=sum(math.log(max(x,.05))**2 for x in R)**.5
    return e,a,[round(x,2) for x in R]
if __name__=='__main__':
    L=[(2.5,4.5,.18,.3)]+list(itertools.product((2.2,1.9,1.6,1.3,1.),(4.,4.5,5.,6.),(.10,.13,.155,.18),(.3,)))
    with ProcessPoolExecutor(4) as e: X=list(e.map(un,L,chunksize=4))
    print(D); print(X[0]); [print(round(x[0],2),*x[1:]) for x in sorted(X)[:16]]
