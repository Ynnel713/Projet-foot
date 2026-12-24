"""Relecture à la main (ECRAN-01) : dix cas à pas régulier, cinq par film ; positions brutes toutes les 0,5 s autour de l'instant."""
import json, math, sys
sys.stdout.reconfigure(encoding="utf-8")
ind, films = sys.argv[1], sys.argv[2:]
d = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1])
for f in films:
    F = json.load(open(f, encoding="utf-8")); cas = F["cas"][ind]; pas = len(cas) / 5
    for j in range(5):
        c = cas[int((j + .5) * pas)]; n0 = round(c[0] * 10); nom = c[2] if ind == "4" else c[1]; k = F["noms"].index(nom); eq = F["équipes"][k]
        print(f"\n## {f.split('film-')[-1]} t={c[0]} s, joueur {k} ({eq}), relevé {[x for x in c if not isinstance(x, str)]}")
        for n in range(n0 - 10, n0 + 21, 5):
            if not 0 <= n < len(F["pos"]): continue
            P, B, h = F["pos"][n], F["ballon"][n], F["porteur"][n]
            v = d(P[k], F["pos"][n - 5][k]) * 2 if n >= 5 else 0
            adv = [m for m, e in enumerate(F["équipes"]) if e != eq and not F["gardiens"][m]]
            pr = min(adv, key=lambda m: d(P[m], P[k]))
            print(f"  {'>' if n == n0 else ' '} {n / 10:7.1f} joueur ({P[k][0]:5.1f},{P[k][1]:5.1f}) {v:4.1f} m/s | ballon ({B[0]:5.1f},{B[1]:5.1f}) à {d(P[k], B):4.1f} m | "
                  f"porteur {'-' if h is None else ('lui' if h == k else ('partenaire' if F['équipes'][h] == eq else 'adversaire') + ' à %.1f m' % d(P[h], P[k]))} | "
                  f"adversaire le plus proche ({P[pr][0]:5.1f},{P[pr][1]:5.1f}) à {d(P[pr], P[k]):4.1f} m{' | MORT' if F['mort'][n] else ''}")
