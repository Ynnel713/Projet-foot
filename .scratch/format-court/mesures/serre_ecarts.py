"""Écarts appariés entre deux relevés de `serre.py`. python serre_ecarts.py AVANT APRES (dossier, ou fichier réuni) : moyenne avant -> après ; écart ± demi-intervalle à 95 %, mêmes graines."""
import glob,json,statistics as st,sys
def charger(d): return {r['k']:r for f in ([d] if d.endswith('.json') else glob.glob(d+'/**/serre-*.json',recursive=True)) for r in json.load(open(f,encoding='utf-8'))}
def pris(r): e=r['evenements']; return sum(v for k,v in e.items() if k=='perte tacle' or k in('tacle contré debout','tacle contré glissé'))
M={**{q:(lambda r,q=q:r[q]) for q in('buts','tirs','fautes','penaltys','pertes')},'ballons pris ou contrés au tacle':pris,**{'tacles '+q:(lambda r,q=q:r.get('tacles',{}).get(q,0)) for q in('tentés','fautes')},
   **{'perdus serré, '+z:(lambda r,z=z:r['serre'].get(z+' | perdu',0)) for z in('chez soi','axe du milieu','côtés','devant le but')}}
def comparer(avant,apres):
    A,B=charger(avant),charger(apres); K=sorted(set(A)&set(B)); assert len(K)>1; print(len(K),'matchs communs ; * : intervalle excluant 0')
    for n,f in M.items():
        d=[f(B[k])-f(A[k]) for k in K]; m=st.fmean(d); e=1.96*st.stdev(d)/len(d)**.5; print(f"  {n} : {st.fmean(f(A[k]) for k in K):.2f} -> {st.fmean(f(B[k]) for k in K):.2f} ; {m:+.2f} ± {e:.2f}{' *' if abs(m)>e else ''}")
if __name__=='__main__': comparer(*sys.argv[1:3])
