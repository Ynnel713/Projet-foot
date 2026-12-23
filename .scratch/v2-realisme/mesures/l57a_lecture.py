"""L57a : lecture appariée avant (`L57-base-100.json`) / après (`L57a-apres-sonde-100.json`), bande DEC-155."""
import json
import statistics as st

H = ".scratch/v2-realisme/mesures/"
a, b = (json.load(open(H + f, encoding="utf-8"))["matchs"] for f in ("L57-base-100.json", "L57a-apres-sonde-100.json"))
for name, f in (("ballons laissés descendre", lambda m: len(m["drops"])), ("duels aériens", lambda m: len(m["second"])),
                ("dégagements de la tête", lambda m: sum(r["tete"] for r in m["clear"])),
                ("dégagements au pied", lambda m: sum(not r["tete"] for r in m["clear"])),
                ("buts", lambda m: m["buts"]), ("tirs", lambda m: m["tirs"]),
                ("laissés descendre puis perdus (adversaire)", lambda m: sum(r["fin"]["q"] == "eux" for r in m["drops"]))):
    x, y = [f(m) for m in a], [f(m) for m in b]
    d = [q - p for p, q in zip(x, y)]
    base, se = st.mean(x), st.stdev(d) / len(d) ** 0.5
    print(f"{name} par match : {base:.2f} -> {st.mean(y):.2f} ({100 * st.mean(d) / base:+.1f} %, bande ± "
          f"{100 * max(0.05, 1.96 * se / base):.1f} %)")
