"""Place demandée aux joueurs qui tiennent leur place, avant d'être ramenée en jeu (`format-court/1.13b`), sur le moteur de la révision 14c9445 : python place_naturelle.py SORTIE.json (4 matchs)."""
import sys,os,random,json,statistics as st; sys.path[:0]=[os.getcwd(),os.getcwd()+'/src']
def un(k):
    import scripts.processus
    from v2engine import match,cerveau,offside
    from ligue1sim.clubs import load_clubs; from ligue1sim.season import CLUBS_PATH
    v=cerveau.clamp_to_onside; I={}
    def clamp(team,point,line,margin=offside.ONSIDE_MARGIN_M):
        f=sys._getframe(1).f_locals
        if f.get('role')==cerveau.TENIR:
            s=round(f['minute']*60,1)
            if abs(s-round(s))<.01: I.setdefault((team,round(s)),[]).append((round(max(line,52.5)-offside.progress(team,point.x),2),f['player'].poste,round(point.y,1),f['player'].role))
        return v(team,point,line,margin)
    cerveau.clamp_to_onside=clamp; c=load_clubs(CLUBS_PATH,'Ligue 1'); random.seed(20260923+k); match.simulate_match(c[(2*k)%len(c)],c[(2*k+1)%len(c)]); return [sorted(x) for x in I.values()]
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4,max_tasks_per_child=1) as ex: R=[x for L in ex.map(un,range(4)) for x in L]
    json.dump(R,open(sys.argv[1],'w')); q=lambda v:[round(z,1) for z in st.quantiles(v,n=10)][::2]; print(len(R),'images')
    for i in range(4): print(i+1,'e place naturelle derrière la ligne',q([x[i][0] for x in R if len(x)>i]))
    print('nombre au-delà de la limite (1 m)',{n:round(sum(sum(p[0]<1 for p in x)==n for x in R)/len(R),2) for n in range(6)})
