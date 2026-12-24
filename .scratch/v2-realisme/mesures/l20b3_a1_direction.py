"""L20b3, réserve A1 de l'expert (acceptée par le propriétaire le 21/12/2026) : direction du porteur (vers l'axe) presseur réel « fermé » − « libre », standardisée, et part « cible fermée, position libre », depuis les JSON de la série (aucune nouvelle série)."""
import json, sys
sys.path.insert(0, r"C:\simulafoot\.scratch\v2-realisme\mesures")
import l20b3_sonde_cause as s
res = []
for p in sys.argv[1:]:
    res += json.load(open(p, encoding="utf-8"))
ax, cf = [], []
for m in res:
    for r in m["s"]:
        if not r[0]:
            continue
        a = r[4] == "fermé"
        c = (bool(r[6]), r[7])
        ax.append((m["match"], a, c, float(r[8])))
        if not a:
            cf.append((m["match"], int(r[1] == "fermé")))
e, ex, k = s.std_contrast(ax)
lo, hi = s.boot(ax, lambda x: s.std_contrast(x)[0])
fa = sum(1 for it in ax if it[1] and it[3]) / max(1, sum(1 for it in ax if it[1]))
la = sum(1 for it in ax if not it[1] and it[3]) / max(1, sum(1 for it in ax if not it[1]))
print(f"A1 direction vers l'axe (> 0,5 m/s) : fermé {100*fa:.1f} %, libre {100*la:.1f} % brut ; fermé - libre standardisé {100*e:+.1f} [{100*lo:+.1f} ; {100*hi:+.1f}] points")
e2, lo2, hi2 = s.share_ci(cf)
print(f"A1 position réelle libre dont la cible était fermée : {100*e2:.1f} % [{100*lo2:.1f} ; {100*hi2:.1f}]")
