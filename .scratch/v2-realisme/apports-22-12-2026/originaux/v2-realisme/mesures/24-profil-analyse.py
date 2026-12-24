import json,glob,sys,os,collections
G=collections.defaultdict(list)
for f in sorted(glob.glob(sys.argv[1]+"/*.json")): G[os.path.basename(f).rsplit("-",1)[0]].append(json.load(open(f))["x"])
for a,L in G.items():
    T={l:{k:sum(g[l][k] for g in L) for k in("tirs","xg","buts","pos")} for l in("haut","bas")}
    print(f"{a:22} n={len(L)} tirs {T['haut']['tirs']:3} / {T['bas']['tirs']:3} | xG {T['haut']['xg']:.2f} / {T['bas']['xg']:.2f} | possession {T['haut']['pos']/(T['haut']['pos']+T['bas']['pos']):.0%} | xG haut > bas {sum(g['haut']['xg']>g['bas']['xg'] for g in L)}/{len(L)}")
