"""Variété du jeu (`format-court/1.02`) : un seul script pour passes, centres, contrôles, conduites, courses, duels, têtes, tirs, arrêts et circuits.

  python variete.py jouer DEBUT N DOSSIER          matchs de Ligue 1, graines de `tout.py` (qui lance aussi ce relevé)
  python variete.py reel DOSSIER                   20 vrais matchs SkillCorner, mêmes définitions, pour ce qui s'y voit
  python variete.py reunir FICHIER DOSSIER         un seul fichier, la référence (`REF.json`)
  python variete.py lire SOURCE [REEL]             tableau ; SOURCE : dossier ou fichier réuni
  python variete.py comparer AVANT APRES           mêmes matchs, écarts avec leur intervalle

Chaque action a une sorte ; une famille se lit par quatre nombres. « également fréquentes » : combien de sortes aussi fréquentes les unes
que les autres donneraient la même variété (exponentielle de l'entropie). « la plus fréquente » : sa part. « pareilles au hasard » : chance
que deux actions tirées au sort soient de la même sorte (sans biais d'effectif : la seule à lire quand les sortes sont très nombreuses, comme les circuits).
« pareilles de suite » : part des actions de la même sorte que la précédente du match. Intervalles à 95 % par jackknife sur des blocs de matchs.
Positions dans le sens de l'attaque (but adverse à x = 105) ; les deux côtés du terrain sont confondus, sauf pour les tirs."""
import csv, glob, json, math, os, random, statistics as st, sys
from bisect import bisect_left
from collections import Counter, defaultdict
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]

COMMUNES = ("passes", "centres", "conduites", "courses sans ballon", "enchaînements de passes", "circuits avant un tir")  # mesurées aussi au réel
FAMILLES = COMMUNES + ("contrôles", "dribbles", "gestes défensifs", "têtes", "tirs", "buts", "arrêts")
PAS_COURSE_S, VITE_MPS, HAUTE_M, CIRCUIT_S = 0.5, 5.5, 1.8, 20.0


# --- sortes : mêmes règles pour le moteur et le réel ---------------------------------------------------------------
def tiers(x): return "bas" if x < 35 else "milieu" if x < 70 else "haut"
def couloir(y): return "axe" if abs(y - 34) < 9.16 else "demi-espace" if abs(y - 34) < 20.16 else "couloir"
def longueur(d): return "courte" if d < 12 else "moyenne" if d < 25 else "longue"
def sens(dx, d): return "vers l'avant" if dx > 0.5 * d else "en retrait" if dx < -0.5 * d else "latérale"

def sorte_passe(p):
    d = math.dist(p["de"], p["vers"])
    return " ".join([longueur(d), sens(p["vers"][0] - p["de"][0], d), "en l'air" if p["haute"] else "au sol"] + ["de première"] * p["premiere"])

def sorte_centre(p):
    """Passe partie d'un côté, hors de la largeur de la surface et à 26 m du but ou moins, vers un partenaire dans la surface ; sinon None."""
    (x, y), (u, v) = p["de"], p["vers"]
    if x < 78.75 or abs(y - 34) < 20.16 or u < 88.5 or abs(v - 34) > 20.16: return None
    cote = (v - 34) * (1 if y > 34 else -1)
    ou = "en retrait" if u < 94 else "premier poteau" if cote > 3.66 else "second poteau" if cote < -3.66 else "devant le but"
    return " ".join([ou, "du bout de ligne," if x > 99 else "à hauteur de la surface," if x > 88.5 else "de plus loin,", "en l'air" if p["haute"] else "au sol"])

def direction(a, b):
    """Sens d'un déplacement : tout droit, en diagonale ou en travers (vers l'axe ou vers la touche), en retrait."""
    dx, dy = b[0] - a[0], abs(b[1] - 34) - abs(a[1] - 34); angle = math.degrees(math.atan2(math.hypot(0, b[1] - a[1]), dx))
    if angle > 105: return "en retrait"
    return "tout droit" if angle < 25 else ("en diagonale " if angle < 75 else "en travers ") + ("vers la touche" if dy > 0 else "vers l'axe")

def sorte_conduite(a, b):
    d = math.dist(a, b)
    return None if d < 3 else ("3 à 6 m " if d < 6 else "6 à 12 m " if d < 12 else "plus de 12 m ") + direction(a, b)

def sorte_course(a, b):
    d = math.dist(a, b); return f"{'moins de 10 m' if d < 10 else '10 à 20 m' if d < 20 else 'plus de 20 m'} {direction(a, b)}, du {couloir(a[1])} {tiers(a[0])}"

def geste(p):
    d = math.dist(p["de"], p["vers"]); return "centre" if sorte_centre(p) else longueur(d) + (" en l'air" if p["haute"] else "")

def circuits(passes, tirs, pertes):
    """Trois passes de suite d'une équipe (moins de 20 s entre la première et la dernière, sans perte), par leur geste et leur sens ; et les trois
    dernières au plus avant chaque tir, par leur geste et la zone d'où elles partent (tir sans passe avant lui : pas de circuit)."""
    def sens_de(p): return geste(p) + " " + sens(p["vers"][0] - p["de"][0], math.dist(p["de"], p["vers"]))
    def zone_de(p): return f"{geste(p)} ({'axe' if abs(p['de'][1] - 34) < 20.16 else 'côté'} {tiers(p['de'][0])})"
    suites, avant = [], []
    for e in {p["equipe"] for p in passes}:
        P = [p for p in passes if p["equipe"] == e]; X = sorted(t for t, q in pertes if q == e)
        for a, b, c in zip(P, P[1:], P[2:]):
            if c["t"] - a["t"] < CIRCUIT_S and bisect_left(X, a["t"]) == bisect_left(X, c["t"]): suites.append((a["t"], " > ".join(map(sens_de, (a, b, c)))))
        for t, q in tirs:
            if q == e: avant.append((t, " > ".join([zone_de(p) for p in P if t - CIRCUIT_S <= p["t"] <= t][-3:])))
    return [s for _, s in sorted(suites)], [s for _, s in sorted(avant) if s]

def courses(images):
    """Courses à plus de 5,5 m/s pendant 1 s au moins d'un joueur de champ sans ballon dont l'équipe a le ballon. `images` : tous les 0,5 s,
    (t, équipe qui a le ballon ou None, porteur, {joueur de champ: (équipe, x, y)})."""
    cours, L, avant = {}, [], None
    def finir(n):
        t, a, b, k = cours.pop(n)
        if k >= 2: L.append((t, sorte_course(a, b)))
    for t, e, h, J in images:
        suite = avant is not None and abs(t - avant[0] - PAS_COURSE_S) < 0.11
        for n in list(cours):
            if not suite or n not in J: finir(n)
        for n, (q, x, y) in J.items():
            if not suite or n not in avant[1]: continue
            a = avant[1][n][1:]; v = math.dist(a, (x, y)) / (t - avant[0])
            if VITE_MPS < v < 11 and n != h and (n in cours or q == e):
                d = cours.get(n, (t, a, None, 0)); cours[n] = (d[0], d[1], (x, y), d[3] + 1)
            elif n in cours: finir(n)
        avant = (t, J)
    for n in list(cours): finir(n)
    return [s for _, s in sorted(L)]

def compter(listes):
    """Une ligne de relevé : par famille, effectif de chaque sorte et nombre d'actions pareilles à la précédente."""
    return {f: {"c": dict(Counter(L)), "suite": sum(a == b for a, b in zip(L, L[1:]))} for f, L in listes.items()}


# --- le moteur ------------------------------------------------------------------------------------------------------
def relever(t):
    dt = t.tick_seconds; M = [x.minute for x in t.ticks]
    def image(m): i = min(len(M) - 1, bisect_left(M, m)); return i - 1 if i and abs(M[i - 1] - m) < abs(M[i] - m) else i
    def place(i, n, dom=None):
        p = next((p for p in t.ticks[i].players if p.name == n), None)
        if p is None: return None
        return (p.position.x, p.position.y) if (p.team if dom is None else dom) == "home" else (105 - p.position.x, 68 - p.position.y)
    # passes du pied (décisions) et remises de la tête (`HeaderRecord`), que le réel compte aussi ; une remise est jouée de première
    jouees = [(d.minute, d.team, d.player, d.target, bool(d.one_touch)) for d in t.decisions if d.action == "pass" and d.target]
    jouees = sorted(jouees + [(h.minute, h.team, h.player, h.target, True) for h in t.headers if h.gesture == "remise" and h.target])
    # toucher suivant, même sans prise de balle (dégagement, tête, contrôle raté) : la hauteur d'après n'est plus celle de la passe
    touches = sorted([(h.minute, h.player) for h in t.headers] + [(x.minute, x.player) for x in t.receptions]
                     + [(e.minute, e.other if e.kind == "perte" else e.player) for e in t.events if e.kind in ("perte", "dégagement", "contrôle raté", "arrêt")])
    passes = []
    for minute, equipe, joueur, cible, premiere in jouees:
        i = image(minute); a, b = place(i, joueur), place(i, cible)
        if a is None or b is None or any(x.ball.dead for x in t.ticks[max(0, i - 2):i + 1]): continue  # remise en jeu : SkillCorner ne la compte pas
        haut, fin = 0.0, next((m for m, q in touches[bisect_left(touches, (minute, "")):] if m > minute and q != joueur), math.inf)
        for y in t.ticks[i + 1:i + 1 + int(6 / dt)]:
            if y.minute > fin: break
            haut = max(haut, y.ball.z or 0.0)
            if y.ball.dead or (y.ball.holder and y.ball.holder != joueur): break
        passes.append({"t": minute * 60, "equipe": equipe, "de": a, "vers": b, "haute": haut > HAUTE_M, "premiere": premiere})
    gardiens = {p.name for x in t.ticks[:1] + t.ticks[-1:] for p in x.players if p.poste == "GK"}
    conduites, debut, fin = [], None, None  # le ballon échappé moins de 1 s et repris par le même joueur : même conduite
    for i, x in enumerate(t.ticks):
        h = x.ball.holder if x.ball.holder not in gardiens else None  # le gardien, ballon en main ou au pied, n'est pas compté
        if debut is not None and (x.ball.dead or (x.ball.holder and x.ball.holder != debut[0]) or i - fin > 1 / dt):
            conduites.append(sorte_conduite(place(debut[1], debut[0]), place(fin, debut[0]))); debut = None
        if h and not x.ball.dead:
            if debut is None: debut = (h, i)
            fin = i
    pas, images, equipe = round(PAS_COURSE_S / dt), [], None
    for i, x in enumerate(t.ticks):
        if x.ball.dead: equipe = None
        elif x.ball.holder: equipe = next(p.team for p in x.players if p.name == x.ball.holder)
        if i % pas == 0 and not x.ball.dead:
            images.append((i * dt, equipe, x.ball.holder, {p.name: (p.team, *((p.position.x, p.position.y) if p.team == "home" else (105 - p.position.x, 68 - p.position.y))) for p in x.players if p.poste != "GK"}))
    suites, avant = circuits(passes, [(s.minute * 60, s.team) for s in t.shots], [(e.minute * 60, e.team) for e in t.events if e.kind == "perte"])
    defense, dribbles = [], []
    for e in t.events:
        quoi = {"perte": {"passe interceptée": "interception", "tacle": "tacle gagné", "conduite": "ballon pris à la conduite"}.get(e.detail),
                "tacle contré": f"tacle {e.detail}, ballon contré", "tacle glissé": f"tacle glissé {e.detail}" if e.detail != "gagné" else None, "contre": "tir contré", "faute": "faute",
                "duel d'épaule": "duel d'épaule", "dégagement": f"dégagement {e.detail}"}.get(e.kind)
        qui = e.other if e.kind in ("perte", "tacle contré", "tacle glissé") else e.player
        ou = place(image(e.minute), qui) if quoi and qui else None
        if ou: defense.append(f"{quoi}, {tiers(ou[0])}")
        if e.kind in ("contournement", "crochet"):
            ou = place(image(e.minute), e.player); dribbles.append(f"{e.kind} {(e.detail or '').split(',')[0]}" + (f", {couloir(ou[1])} {tiers(ou[0])}" if ou else ""))
    def tir(s):
        x, y = (s.x, s.y) if s.team == "home" else (105 - s.x, 68 - s.y); d = math.hypot(105 - x, 34 - y)
        return " / ".join((s.origin, "près" if d < 11 else "surface" if d < 18 else "loin", "axe" if abs(y - 34) < 7 else "gauche" if y > 34 else "droite"))
    arrets = [f"{s.outcome}, {s.keeper_reaction or 'sans plongeon'}, ballon " + ("de hauteur inconnue" if s.keeper_z_m is None else "bas" if s.keeper_z_m < 0.5 else "à mi-hauteur" if s.keeper_z_m < 1.5 else "haut") for s in t.shots if s.outcome in ("capté", "repoussé", "claqué")]
    return compter({"passes": [sorte_passe(p) for p in passes], "centres": [s for s in map(sorte_centre, passes) if s], "conduites": [s for s in conduites if s], "courses sans ballon": courses(images),
                    "enchaînements de passes": suites, "circuits avant un tir": avant,
                    "contrôles": [f"{r.kind}, {r.band}, " + ("de première" if r.first_time else "orienté" if r.oriented else "simple") for r in t.receptions], "dribbles": dribbles, "gestes défensifs": defense,
                    "têtes": [f"{h.gesture}, {tiers(h.x if h.team == 'home' else 105 - h.x)}" for h in t.headers], "tirs": [tir(s) for s in t.shots], "buts": [tir(s) for s in t.shots if s.outcome == "but"], "arrêts": arrets})

def un(args):
    k = args[0]; import scripts.processus  # noqa: F401
    from ligue1sim.clubs import load_clubs; from ligue1sim.season import CLUBS_PATH; from v2engine import match
    clubs = load_clubs(CLUBS_PATH, "Ligue 1"); random.seed(20260923 + k)
    return {"k": k, "familles": relever(match.simulate_match(clubs[(2 * k) % len(clubs)], clubs[(2 * k + 1) % len(clubs)], record_every=1))}


# --- les vrais matchs (SkillCorner : événements calculés sur le suivi, un par possession de joueur) -----------------
def lignes_reelles(R, Z):
    """Passes, conduites, tirs et pertes des possessions `R` (lignes SkillCorner d'un match, dans l'ordre), `Z` : hauteur du ballon par image.
    Passes de la tête comprises, comme dans le moteur ; coups d'envoi écartés des passes, comme toute remise en jeu."""
    P = lambda r, a, b: (float(r[a]) + 52.5, float(r[b]) + 34.0) if r[a] and r[b] else None
    passes, conduites, tirs, pertes = [], [], [], []
    for avant, r, n in zip([None] + R, R, R[1:] + [None]):
        t, e = int(r["frame_end"]) / 10, r["team_id"]; a, b = P(r, "x_start", "y_start"), P(r, "x_end", "y_end")
        if a and b and sorte_conduite(a, b) and r["player_position"] != "GK": conduites.append(sorte_conduite(a, b))
        if r["end_type"] == "shot": tirs.append((t, e))
        if r["end_type"] in ("possession_loss", "clearance") or r["pass_outcome"] == "unsuccessful": pertes.append((t + 0.05, e))
        vers, envoi = P(r, "player_targeted_x_pass", "player_targeted_y_pass"), avant is None or avant["period"] != r["period"] or r["game_interruption_before"] in ("goal_for", "goal_against")
        if r["end_type"] == "pass" and b and vers and not envoi:
            fin = min(int(r["frame_end"]) + 60, int(n["frame_start"]) if n else 10 ** 9)
            passes.append({"t": t, "equipe": e, "de": b, "vers": vers, "haute": max((Z.get(k, 0.0) for k in range(int(r["frame_end"]), fin + 1)), default=0.0) > HAUTE_M, "premiere": r["one_touch"] == "True" or r["is_header"] == "True"})
    return passes, conduites, tirs, pertes

def reel(f):
    from scripts.suivi_reel import read_skillcorner
    R = sorted((r for r in csv.DictReader(open(f, encoding="utf-8")) if r["event_type"] == "player_possession"), key=lambda r: int(r["frame_start"]))
    m = os.path.basename(os.path.dirname(f)); Z = {}
    for l in open(os.path.join(os.path.dirname(f), f"{m}_tracking_extrapolated.jsonl")):
        q = json.loads(l); b = q.get("ball_data") or {}
        if b.get("z") is not None: Z[q["frame"]] = b["z"]
    passes, conduites, tirs, pertes = lignes_reelles(R, Z)
    images, equipe = [], None
    for q in read_skillcorner(m):
        equipe = None if q.phase is None else q.possession or equipe  # ballon en vol : à l'équipe qui l'a joué, comme pour le moteur
        if q.number % 5 or q.phase is None: continue
        images.append((q.period * 10000 + q.time_s, equipe, q.holder, {p.id: (p.team, *((p.x, p.y) if p.team == "home" else (105 - p.x, 68 - p.y))) for p in q.players if p.role != "GK"}))
    suites, avant = circuits(passes, tirs, pertes)
    return {"k": int(m), "familles": compter({"passes": [sorte_passe(p) for p in passes], "centres": [s for s in map(sorte_centre, passes) if s], "conduites": conduites, "courses sans ballon": courses(images),
                                              "enchaînements de passes": suites, "circuits avant un tir": avant})}


# --- lecture --------------------------------------------------------------------------------------------------------
MESURES = ("également fréquentes", "la plus fréquente", "pareilles au hasard", "pareilles de suite")
ASSEZ = 20  # relevés par sorte en dessous desquels le nombre de sortes également fréquentes dépend de l'effectif : il n'est pas comparé au réel

def charger(source):
    if os.path.isfile(source):
        D = json.load(open(source, encoding="utf-8")); S = D["sortes"]
        return {r["k"]: {f: {"c": {S[int(i)]: n for i, n in v["c"].items()}, "suite": v["suite"]} for f, v in r["familles"].items()} for r in D["matchs"]}
    R = {}
    for f in sorted(glob.glob(os.path.join(source, "**", "variete-*.json"), recursive=True)):
        for r in json.load(open(f, encoding="utf-8")):
            assert R.setdefault(r["k"], r["familles"]) == r["familles"], f"deux relevés différents du match {r['k']}"
    assert R, f"aucun relevé dans {source}"
    return R

def mesurer(lignes):
    """Les quatre nombres d'une famille, sur des matchs réunis ; None si rien à mesurer."""
    c = Counter(); suite = paires = 0
    for v in lignes:
        n = sum(v["c"].values()); c.update(v["c"]); suite += v["suite"]; paires += max(0, n - 1)
    n = sum(c.values())
    if n < 2 or not paires: return None
    return (math.exp(-sum(v / n * math.log(v / n) for v in c.values())), max(c.values()) / n, sum(v * (v - 1) for v in c.values()) / (n * (n - 1)), suite / paires)

def jackknife(ks, calcul, blocs=20):
    """Valeur et demi-largeur à 95 % de chaque nombre de `calcul(matchs)`, en retirant un bloc de matchs à la fois."""
    tout = calcul(ks); G = [ks[i::min(blocs, len(ks))] for i in range(min(blocs, len(ks)))]
    sans = [calcul([k for k in ks if k not in set(g)]) for g in G]
    if tout is None or len(G) < 2 or any(s is None for s in sans): return tout, None
    m = len(G); return tout, tuple(1.96 * math.sqrt((m - 1) / m * sum((s[i] - st.fmean(x[i] for x in sans)) ** 2 for s in sans)) for i in range(len(tout)))

ecrire = lambda i, v: f"{v:.1f}" if i == 0 else f"{100 * v:.{2 if i == 2 else 1}f} %"

def lire(source, vrai=None):
    R = charger(source); V = charger(vrai) if vrai else {}; ks = sorted(R)
    print(f"{len(ks)} matchs" + (f" ; réel : {len(V)} matchs" if V else ""))
    for f in FAMILLES:
        if f not in R[ks[0]]: continue
        L = [R[k][f] for k in ks]; c = sum((Counter(v["c"]) for v in L), Counter()); n = sum(c.values()); v, e = jackknife(ks, lambda q: mesurer([R[k][f] for k in q]))
        print(f"\n== {f} : {n / len(ks):.1f} par match, {n} relevés, {len(c)} sortes" + (f" ; réel {sum(sum(V[k][f]['c'].values()) for k in V) / len(V):.0f} par match de 90 min" if V and f in COMMUNES else ""))
        if v is None: print("  trop peu de relevés"); continue
        r = jackknife(sorted(V), lambda q: mesurer([V[k][f] for k in q])) if V and f in COMMUNES else None
        vc = sum((Counter(V[k][f]["c"]) for k in V), Counter()) if r else Counter(); vn = sum(vc.values())
        for i, nom in enumerate(MESURES):
            biais = i == 0 and r and min(n / len(c), vn / max(1, len(vc))) < ASSEZ
            print(f"  {nom:22} {ecrire(i, v[i]):>8}" + (f" ± {ecrire(i, e[i])}" if e else "") + ("   (trop de sortes pour l'effectif : lire « pareilles au hasard »)" if biais else f"   réel {ecrire(i, r[0][i])}" + (f" ± {ecrire(i, r[1][i])}" if r[1] else "") if r and r[0] else ""))
        print("  surtout :", " ; ".join(f"{s} {x / n:.0%}" + (f" (réel {vc[s] / vn:.0%})" if vn else "") for s, x in c.most_common(6)))
        if vn:
            E = sorted(set(c) | set(vc), key=lambda s: c[s] / n - vc[s] / vn)
            print("  trop rares :", " ; ".join(f"{s} {c[s] / n:.1%} (réel {vc[s] / vn:.1%})" for s in E[:3]), "\n  trop fréquentes :", " ; ".join(f"{s} {c[s] / n:.1%} (réel {vc[s] / vn:.1%})" for s in E[:-4:-1]))

def comparer(avant, apres):
    A, B = charger(avant), charger(apres); ks = sorted(set(A) & set(B)); assert len(ks) >= 2, "aucun match commun"
    print(f"{len(ks)} matchs communs ({len(A)} avant, {len(B)} après) ; * : l'intervalle exclut 0")
    for f in FAMILLES:
        if f not in A[ks[0]] or f not in B[ks[0]]: continue
        def ecart(q):
            a, b = mesurer([A[k][f] for k in q]), mesurer([B[k][f] for k in q]); return None if a is None or b is None else tuple(y - x for x, y in zip(a, b))
        a, b = mesurer([A[k][f] for k in ks]), mesurer([B[k][f] for k in ks]); d, e = jackknife(ks, ecart)
        print(f"\n== {f} ({sum(sum(A[k][f]['c'].values()) for k in ks)} -> {sum(sum(B[k][f]['c'].values()) for k in ks)})")
        if d is None: print("  trop peu de relevés"); continue
        for i, nom in enumerate(MESURES): print(f"  {nom:22} {ecrire(i, a[i])} -> {ecrire(i, b[i])}" + (f" ; écart {ecrire(i, d[i])} ± {ecrire(i, e[i])}{' *' if abs(d[i]) > e[i] else ''}" if e else ""))

def reunir(fichier, source):
    R = charger(source); S = sorted({s for r in R.values() for v in r.values() for s in v["c"]}); I = {s: i for i, s in enumerate(S)}
    json.dump({"sortes": S, "matchs": [{"k": k, "familles": {f: {"c": {I[s]: n for s, n in v["c"].items()}, "suite": v["suite"]} for f, v in R[k].items()}} for k in sorted(R)]}, open(fichier, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    assert charger(fichier) == R, "relecture différente"; print(len(R), "matchs,", os.path.getsize(fichier) // 1024, "Ko")

if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    quoi, *a = sys.argv[1:]
    if quoi == "jouer":
        assert len(a) == 3, "jouer DEBUT N DOSSIER : pas de réglage ici, un levier s'essaie par `tout.py`"
        with ProcessPoolExecutor(4, max_tasks_per_child=1) as ex: rs = list(ex.map(un, [(k,) for k in range(int(a[0]), int(a[0]) + int(a[1]))]))
        json.dump(rs, open(os.path.join(a[2], f"variete-{a[0]}.json"), "w", encoding="utf-8"), ensure_ascii=False)
    elif quoi == "reel":
        F = sorted(glob.glob("data/externe/skillcorner/*/*_dynamic_events.csv")); assert len(F) == 20, len(F)
        with ProcessPoolExecutor(4, max_tasks_per_child=1) as ex: rs = list(ex.map(reel, F))
        os.makedirs(a[0], exist_ok=True); json.dump(rs, open(os.path.join(a[0], "variete-reel.json"), "w", encoding="utf-8"), ensure_ascii=False)
    else: {"lire": lire, "comparer": comparer, "reunir": reunir}[quoi](*a)
