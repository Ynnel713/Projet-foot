"""Reconnaît-on un joueur à son jeu ? (nouvel objectif du propriétaire, 31/12/2026.) Mêmes matchs, mêmes partenaires, même place : seul le joueur change.
  python identite.py jouer CAS DEBUT N DOSSIER [CONSTANTE=valeur …]    python identite.py lire DOSSIER
CAS : « milieu » (à la place de Pedri), « ailier » (Yamal), « buteur » (Raphinha, avant-centre du onze) ; « central », « relayeur », « avant-centre » (joueurs ordinaires, à Toulouse) ; et le joueur mis à la place : milieu:Pedri…
Relève aussi chaque tir (comment, d'où, quel geste, quelle issue) et la suite d'actions qui l'amène, pour la variété."""
import glob, json, math, os, random, statistics as st, sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
import scripts.processus  # noqa: E402,F401
from ligue1sim.clubs import load_all_clubs  # noqa: E402
from ligue1sim.lineup import pick_best_formation  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from v2engine import match  # noqa: E402

PLACES = {"milieu": ("Pedri", "MC"), "ailier": ("Lamine Yamal", "AD"), "buteur": ("Raphinha", "BU")}
JOUEURS = {"Pedri": "FC Barcelona", "Jude Bellingham": "Real Madrid", "Federico Valverde": "Real Madrid", "Lamine Yamal": "FC Barcelona", "Bukayo Saka": "Arsenal FC",
           "Michael Olise": "Bayern Munich", "Erling Haaland": "Manchester City", "Harry Kane": "Bayern Munich", "Kylian Mbappé": "Real Madrid"}
# Joueurs ordinaires (format-court/1.02) : titulaires de Ligue 1 notés 73 à 75, même poste, dans le onze de Toulouse. Choisis par règle, avant toute
# mesure : du plus proche de 74, puis par ordre alphabétique, le premier de chaque nouveau style calculé. Adversaires : clubs sans aucun des neuf, Paris SG exclu.
ORDINAIRES = {"central": "Rasmus Nicolaisen", "relayeur": "Thomas Jørgensen", "avant-centre": "Casper Tengstedt"}
PLACES |= {"central": (ORDINAIRES["central"], "DC"), "relayeur": (ORDINAIRES["relayeur"], "MC"), "avant-centre": (ORDINAIRES["avant-centre"], "BU")}
JOUEURS |= {"Ismaël Doukouré": "RC Strasbourg Alsace", "Rasmus Nicolaisen": "FC Toulouse", "Clinton Mata": "Olympique Lyon", "Arthur Avom": "FC Lorient", "Kévin Danois": "AJ Auxerre",
            "Mads Bidstrup": "Olympique Lyon", "Amine El Ouazzani": "Angers SCO", "Odsonne Édouard": "RC Lens", "Cameron Archer": "AJ Auxerre"}
# Vedettes : huit adversaires depuis le début ; deux autres noms, introuvables dans la base, étaient ignorés sans le dire (retirés au 1.02).
ADVERSES = ("Atlético de Madrid", "Real Sociedad", "Villarreal CF", "Valencia CF", "Sevilla FC", "Olympique Lyon", "AS Monaco", "LOSC Lille")
ADVERSES_L1 = ("AS Monaco", "ESTAC Troyes", "LOSC Lille", "Le Havre AC", "Le Mans FC", "OGC Nice", "Olympique Marseille", "Paris FC", "Stade Brestois 29", "Stade Rennais FC")

def clubs():
    c = load_all_clubs(CLUBS_PATH)
    return c if isinstance(c, list) else [x for v in c.values() for x in v]

def regler(reglages):
    """« FORCE=0.35 » : constante de `personnalite` changée dans le seul processus de mesure."""
    for r in reglages:
        from v2engine import personnalite
        nom, v = r.split("="); assert hasattr(personnalite, nom), nom; setattr(personnalite, nom, float(v))

def un(args):
    cas, k, *reglages = args
    regler(reglages)
    place, nom = cas.split(":")
    ancien, poste = PLACES[place]
    tous = clubs()
    barca = next(c for c in tous if c.name == ("FC Toulouse" if place in ORDINAIRES else "FC Barcelona"))
    nouveau = replace(next(p for c in tous if c.name == JOUEURS[nom] for p in c.players if p.name == nom), poste=poste)
    noms = ADVERSES_L1 if place in ORDINAIRES else ADVERSES
    adverses = sorted((c for c in tous if c.name in noms), key=lambda c: c.name); assert len(adverses) == len(noms), "club introuvable"
    adv = adverses[k % len(adverses)]
    vrai = pick_best_formation
    onze = vrai(barca)
    onze = replace(onze, players=[nouveau if p.name == ancien else p for p in onze.players], bands={nom if n == ancien else n: b for n, b in onze.bands.items()})
    from v2engine.formation import initial_positions
    assert len(onze.players) == 11 and set(initial_positions(onze, attacking_right=True)) == {p.name for p in onze.players}, "joueur sans place"
    match.pick_best_formation = lambda c: onze if c is barca else vrai(c)
    cote = "home" if k % 2 == 0 else "away"
    random.seed(31_000_000 + k)
    t = match.simulate_match(*((barca, adv) if cote == "home" else (adv, barca)), record_every=5)
    pas = t.tick_seconds
    ou = lambda m, n: next((p.position for p in t.ticks[min(len(t.ticks) - 1, int(m * 60 / pas))].players if p.name == n), None)
    sens = 1 if cote == "home" else -1
    c = Counter(); longueurs, avant = [], []
    for d in t.decisions:
        if d.player != nom: continue
        c[f"choix {d.action}"] += 1
        if d.action == "pass":
            a, b = ou(d.minute, nom), ou(d.minute, d.target) if d.target else None
            c["passes"] += 1; c["passes en l'air"] += d.lofted; c["de première"] += d.one_touch
            if a and b:
                longueurs.append(math.hypot(b.x - a.x, b.y - a.y)); avant.append(sens * (b.x - a.x))
                c["passes longues (25 m)"] += longueurs[-1] > 25; c["passes vers l'avant (8 m)"] += avant[-1] > 8
    pos = [p.position for x in t.ticks if not x.ball.dead for p in x.players if p.name == nom]
    X = [p.x if cote == "home" else 105 - p.x for p in pos]
    vit = [math.hypot(b.x - a.x, b.y - a.y) / pas for a, b in zip(pos, pos[1:])]; vit = [v for v in vit if v < 11]
    dans = [x > 88.5 and 13.8 < p.y < 54.2 for x, p in zip(X, pos)]
    tenu = sum(x.ball.holder == nom for x in t.ticks) * pas
    s = {**{k2: c[k2] for k2 in ("choix pass", "choix dribble", "choix take_on", "choix hook", "choix shot", "passes en l'air", "de première", "passes longues (25 m)", "passes vers l'avant (8 m)")},
         "longueur de passe (m)": st.fmean(longueurs) if longueurs else 0.0, "ballon au pied (s)": tenu, "hauteur moyenne (m)": st.fmean(X), "écart à l'axe (m)": st.fmean(abs(p.y - 34) for p in pos),
         "dispersion de position (m)": st.pstdev(X) + st.pstdev([p.y for p in pos]), "temps dans la surface adverse (s)": sum(dans) * pas, "distance (m)": sum(vit) * pas, "course rapide (m)": sum(v for v in vit if v > 5.5) * pas,
         "tirs": sum(x.player == nom for x in t.shots), "buts": sum(g.scorer == nom for g in t.goals), "tacles et contres": sum(e.player == nom and e.kind.startswith(("tacle", "contre")) for e in t.events),
         "fautes": sum(e.player == nom and e.kind == "faute" for e in t.events), "pressing (s)": sum(any(p.name == nom and p.intention and p.intention.action == "presser" for p in x.players) for x in t.ticks) * pas}
    tirs = []
    for x in t.shots:
        ev = [e for e in t.events if e.team == x.team and x.minute - 15 / 60 <= e.minute <= x.minute][-6:]
        tirs.append({"origine": x.origin, "issue": x.outcome, "x": round(x.x if x.team == "home" else 105 - x.x, 1), "y": round(x.y if x.team == "home" else 68 - x.y, 1), "gardien": x.keeper_reaction, "suite": [e.kind for e in ev],
                     "auteur": x.player, "hauteur": x.line_z_m})
    return {"cas": cas, "k": k, "stats": s, "tirs": tirs, "score": [t.home_goals, t.away_goals]}

def lire(dossier):
    R = defaultdict(dict)
    for f in glob.glob(os.path.join(dossier, "**", "identite-*.json"), recursive=True):
        for r in json.load(open(f, encoding="utf-8")): R[r["cas"]][r["k"]] = r
    for place in PLACES:
        noms = sorted(c for c in R if c.startswith(place + ":"))
        if not noms: continue
        print("\n==", place, {n.split(":")[1]: len(R[n]) for n in noms})
        cles = list(next(iter(R[noms[0]].values()))["stats"])
        sd = {c: st.pstdev([r["stats"][c] for n in noms for r in R[n].values()]) or 1.0 for c in cles}
        moy = {n: {c: st.fmean(r["stats"][c] for r in R[n].values()) for c in cles} for n in noms}
        for c in cles: print(f"  {c:36}" + "".join(f"{moy[n][c]:10.2f}" for n in noms) + f"   écart max en écarts-types d'un match : {(max(moy[n][c] for n in noms) - min(moy[n][c] for n in noms)) / sd[c]:.2f}")
        # reconnaissance à l'aveugle : un match (puis 5 matchs) du joueur, attribué au profil moyen le plus proche calculé sans ces matchs
        for bloc in (1, 5):
            juste = total = 0
            for n in noms:
                ks = sorted(R[n])
                for i in range(0, len(ks) - bloc + 1, bloc):
                    lot = set(ks[i:i + bloc]); v = {c: st.fmean(R[n][k]["stats"][c] for k in lot) for c in cles}
                    d = {m: sum(((v[c] - st.fmean(R[m][k]["stats"][c] for k in R[m] if m != n or k not in lot)) / sd[c]) ** 2 for c in cles) for m in noms}
                    juste += min(d, key=d.get) == n; total += 1
            print(f"  reconnu sur {bloc} match(s) : {juste / total:.0%} (hasard {1 / len(noms):.0%})")
    tirs = [x for v in R.values() for r in v.values() for x in r["tirs"]]
    def sorte(x):
        d = math.hypot(105 - x["x"], 34 - x["y"]); return (x["origine"], "près" if d < 11 else "surface" if d < 18 else "loin", "axe" if abs(x["y"] - 34) < 7 else "gauche" if x["y"] > 34 else "droite")
    for nom, lot in (("tirs", tirs), ("buts", [x for x in tirs if x["issue"] == "but"])):
        c = Counter(map(sorte, lot)); n = sum(c.values()); H = -sum(v / n * math.log(v / n) for v in c.values())
        print(f"\nvariété des {nom} : {n} ; {len(c)} sortes, équivalent à {math.exp(H):.1f} sortes également fréquentes ; deux à la suite de la même sorte : {sum((v / n) ** 2 for v in c.values()):.0%}")
        print("  les plus fréquentes :", [(" / ".join(k), f"{v / n:.0%}") for k, v in c.most_common(6)])
        for q in ("origine", "gardien"): cc = Counter(str(x[q]) for x in lot); print("  ", q, {k: f"{v / n:.0%}" for k, v in cc.most_common(9)})
        s = Counter(tuple(x["suite"][-4:]) for x in lot); print("   suites d'actions distinctes :", len(s), [(" > ".join(k), f"{v / n:.0%}") for k, v in s.most_common(4)])

if __name__ == "__main__":
    if sys.argv[1] == "lire": lire(sys.argv[2])
    else:
        cas, debut, n, dossier = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
        with ProcessPoolExecutor(4) as ex: rs = list(ex.map(un, [(cas, k, *sys.argv[6:]) for k in range(debut, debut + n)]))
        json.dump(rs, open(os.path.join(dossier, f"identite-{cas.replace(':', '-').replace(' ', '')}-{debut}.json"), "w", encoding="utf-8"), ensure_ascii=False)
