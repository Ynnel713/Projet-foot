import json, math, statistics as st, sys
sys.stdout.reconfigure(encoding="utf-8")
M = r"C:\simulafoot\.scratch\v2-realisme\mesures"
def J(p): return json.load(open(fr"{M}\{p}", encoding="utf-8"))
def report(name, xb, xa, worse):
    pairs = [(x, y) for x, y in zip(xb, xa) if x is not None and y is not None]
    d = [y - x for x, y in pairs]; mb = st.mean(x for x, _ in pairs); ma = st.mean(y for _, y in pairs)
    se = st.stdev(d) / math.sqrt(len(d)); md = st.mean(d); band = max(0.05 * abs(mb), 1.96 * se)
    sig = abs(md) > 1.96 * se
    out = abs(md) > band and ((worse == "hausse" and md > 0) or (worse == "baisse" and md < 0) or worse == "deux sens")
    print(f"| {name} | {mb:.4g} | {ma:.4g} | {md:+.4g} [{md-1.96*se:+.4g} ; {md+1.96*se:+.4g}] | ± {band:.3g} | {worse} | {'**sortie de bande**' if out else ('dans la bande' + (' (écart significatif)' if sig else ''))} |")
b, a = J("L186-avant-100.json"), J("L186-apres-100.json")
assert b["matchs"] == a["matchs"]
print("Banc `bench_series`, `L186-avant-100.json` contre `L186-apres-100.json`, 100 matchs, graines 0 à 99, PC ; bande DEC-155 max(± 5 %, ± 1,96·SE apparié)\n")
print("| Indicateur | Avant | Après | Écart apparié [IC 95 %] | Bande | Dégradation | Lecture |\n|---|---|---|---|---|---|---|")
bat = [("compacité autour du ballon (m)", "deux sens"), ("distance défense-milieu sans ballon (m)", "deux sens"),
       ("hauteur du bloc sans ballon (m)", "deux sens"), ("pressings suivis d'une récupération en 5 s (part)", "baisse"),
       ("couverture du presseur (part)", "baisse"),
       ("défense préventive, possession installée : un de plus que les attaquants restés haut (part)", "baisse"),
       ("tirs de l'adversaire dans les 15 s d'une perte, par match", "hausse"), ("hors-jeu par match", "deux sens"),
       ("distance au-dessus de 19,8 km/h (part)", "deux sens"), ("buts par match", "hausse"), ("tirs par équipe", "hausse"),
       ("gardien : face-à-face par match", "hausse")]
gardes = [("ballon libre : épisodes disputés par match", "deux sens"),
          ("distance au-dessus de 19,8 km/h par joueur (m) : DC", "deux sens"),
          ("distance au-dessus de 19,8 km/h par joueur (m) : MDC", "deux sens"),
          ("appels dans le dos par match", "hausse")]
for i, (k, w) in enumerate(bat + gardes, 1):
    if i == 13: print("| *gardes des dettes et du L185* | | | | | | |")
    if k not in b["par match"]: print(f"| {k} | clé absente | | | | | |"); continue
    report(f"{i if i <= 12 else ''} {k}".strip(), b["par match"][k], a["par match"][k], w)
# Sonde : espace dans le dos (h1, dernier champ), PPDA
B = {m["match"]: m for m in J("L186-base-100.json")}; A = {m["match"]: m for m in J("L186-apres-sonde-100.json")}
ids = sorted(B)
esp = lambda m: st.mean(r[-1] for r in m["h1"]) if m["h1"] else None
report("espace dans le dos (m, sonde du L185, moyenne par match)", [esp(B[i]) for i in ids], [esp(A[i]) for i in ids], "hausse")
pp = lambda m: m["ppda"]["passes adverses zone"] / m["ppda"]["actions défensives zone"]
report("PPDA (par match ; sens attendu hausse, garde dure baisse)", [pp(B[i]) for i in ids], [pp(A[i]) for i in ids], "baisse")
