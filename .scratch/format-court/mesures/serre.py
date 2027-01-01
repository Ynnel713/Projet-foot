"""Ballon disputé (`format-court/1.03`) : un adversaire arrive à 2 m du porteur ; qui a le ballon ensuite ? Mêmes définitions pour le moteur et le réel.

  python serre.py jouer DEBUT N DOSSIER [module.NOM=valeur …] | reel DOSSIER | lire DOSSIER [DOSSIER…]

Épisode : première image d'une possession de joueur de champ où un adversaire est à 2 m ou moins (porteur et adversaires à 5 images par seconde).
Issue à 5 s : « tir » si l'équipe tire avant ; sinon « perdu » si un adversaire est porteur, ou si l'adversaire a la remise en jeu qui suit un arrêt
(moteur : la remise ; réel : le premier porteur après l'arrêt) ; sinon « gardé », faute subie comprise. La part perdue se lit hors tirs. Zones, dans le sens de l'attaque : devant le but (x > 75, |y - 34| < 16), axe du milieu
(35 à 75 m, même largeur), côtés (le reste au-delà de 35 m), chez soi (moins de 35 m)."""
import glob, json, math, os, random, statistics as st, sys
from collections import Counter, defaultdict
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src"), os.path.dirname(os.path.abspath(__file__))]
SERRE_M, ISSUE_S, PAS_S = 2.0, 5.0, 0.2
ZONES = ("chez soi", "axe du milieu", "côtés", "devant le but")

def zone(x, y): return "chez soi" if x < 35 else ("devant le but" if x > 75 else "axe du milieu") if abs(y - 34) < 16 else "côtés"

def lire_images(images, tirs=()):
    """`images` : (t, équipe, porteur ou None, (x, y) du porteur dans le sens de l'attaque, distances des adversaires de champ triées (None : le gardien a le ballon), arrêt de jeu, équipe qui
    reprend ou None : lue sur le premier porteur après l'arrêt) ; `tirs` : (t, équipe). Rend par zone : épisodes, perdus, gardés, arrêts, temps à 2 m ou moins, temps de porteur, et durée serrée avant l'issue."""
    R, L, avant = Counter(), list(images), None
    for i, (t, e, h, p, d, mort, _) in enumerate(L):
        R["jeu effectif (s)"] += (not mort) * PAS_S
        if mort or h is None or d is None:  # le ballon du gardien finit la prise en cours et n'en est pas une
            if mort or d is None: avant = None
            continue
        z = zone(*p); R[z + " | temps porteur"] += PAS_S; R[z + " | temps à 2 m"] += bool(d and d[0] <= SERRE_M) * PAS_S; R[z + " | temps à 1,5 m"] += bool(d and d[0] <= 1.5) * PAS_S
        if avant and avant[0] != h: avant = None
        if avant is None: avant = [h, False]; R[z + " | prises"] += 1
        if avant[1] or not d or d[0] > SERRE_M: continue
        avant[1] = True; issue = "gardé"
        tir = min((u - t for u, f in tirs if f == e and 0 <= u - t <= ISSUE_S), default=math.inf)
        for u, f, g, _, _, m, reprend in L[i + 1:]:
            if u - t > ISSUE_S: break
            if u - t >= tir: issue = "tir"; break
            if m: issue = "arrêt" if reprend is None else "perdu" if reprend != e else "gardé"; break
            if g is not None and f != e: issue = "perdu"; break
        R[z + " | épisodes"] += 1; R[z + " | " + issue] += 1
        R[z + " | deux à 3 m"] += len(d) > 1 and d[1] <= 3.0
    return dict(R)

def un(args):
    k, *reglages = args; import importlib, scripts.processus  # noqa: F401
    from v2engine import duel
    for r in reglages:
        if r.startswith("diviseur="):  # essai : facteur de faute d'approche et de glissé divisé par sa moyenne, au tacle seulement
            d, chances = float(r[9:]), duel._tackle_chances; duel._tackle_chances = lambda *a: (chances(*a)[0], chances(*a)[1] / d); continue
        if r.startswith("avant="):  # essai 1.04 : il joue avant que le plus proche adversaire n'arrive sur lui (temps d'arrivée, moins `avant` secondes), plancher 0,2 s
            from v2engine import decision, match, movement, possession
            marge, attente = float(r[6:]), possession.reception_delay_s
            def presse(joueur, adversaires=(), *a, **k):
                d = attente(joueur, adversaires, *a, **k)
                return d if joueur.poste == "GK" or not adversaires else min(d, max(0.2, min(movement.time_to_reach_s(o, joueur.position) for o in adversaires) - marge))
            for m in (decision, match, possession): m.reception_delay_s = presse
            continue
        if r.startswith("premiere="):  # essai 1.04 : chance de penser à jouer en une touche x f, et gain de la pression g
            from v2engine import decision
            f, g = map(float, r[9:].split(",")); decision._ONE_TOUCH_IDEA_POINTS = tuple((n, p * f) for n, p in decision._ONE_TOUCH_IDEA_POINTS); decision.ONE_TOUCH_PRESSURE_GAIN = g; continue
        nom, v = r.split("="); m, nom = nom.split("."); m = importlib.import_module("v2engine." + m); assert hasattr(m, nom), r
        v = tuple(float(x) for x in v.split(",")) if "," in v else float(v); setattr(m, nom, v)
    from ligue1sim.clubs import load_clubs; from ligue1sim.season import CLUBS_PATH; from v2engine import match
    clubs = load_clubs(CLUBS_PATH, "Ligue 1"); random.seed(20260923 + k)
    T, vrai = Counter(), match.resolve_tackle  # tacles tentés, comptés au passage, sans tirage ajouté
    def compte(tacleur, porteur, **plus):
        brut = duel._tackle_chances(tacleur, porteur, bool(plus.get("sliding")))[1]; nu = duel.foul_probability(duel.effective_rating(tacleur, "Aggression"))
        # facteur d'approche et de glissé avant sa division par la moyenne (`duel.TACKLE_FOUL_APPROACH_MEAN`, 1.03) : c'est lui qui se remesure
        T["facteur de faute"] += brut / nu * getattr(duel, "TACKLE_FOUL_APPROACH_MEAN", 1.0); T["base de faute"] += nu; T["réussite pondérée"] += brut * duel.tackle_probabilities(tacleur, porteur, bool(plus.get("sliding")))[0]; T["faute brute"] += brut
        x = vrai(tacleur, porteur, **plus); h = porteur.position
        for q in ("", " | " + zone(*((h.x, h.y) if porteur.team == "home" else (105 - h.x, 68 - h.y)))): T["tentés" + q] += 1; T["gagnés" + q] += x.won; T["fautes" + q] += x.foul
        T["glissés"] += bool(plus.get("sliding")); return x
    match.resolve_tackle = compte
    return relever(k, match.simulate_match(clubs[(2 * k) % len(clubs)], clubs[(2 * k + 1) % len(clubs)], record_every=1)) | {"tacles": dict(T)}

def orientation(images, receptions):
    """Reçu avec un adversaire à 2 à 4 m, selon son contrôle (de première, orienté ou non) : combien, pris (serré à 2 m avant de lâcher le ballon), secondes de garde."""
    O = Counter(); debut = images[0][0] if images else 0.0
    for r in receptions:
        i = max(0, int((r.minute * 60 - debut) / PAS_S) - 1); fin = min(len(images), i + 5)
        while i < fin and images[i][2] != r.player: i += 1
        if i >= fin or r.poste == "GK" or not images[i][4] or not 2 < images[i][4][0] <= 4: continue
        q = "de première" if r.first_time else "orienté" if r.oriented else "non orienté"; j, pris = i, False
        while j < len(images) and images[j][2] == r.player and not images[j][5]: pris |= images[j][4][0] <= SERRE_M; j += 1
        O[q] += 1; O[q + " pris"] += pris; O[q + " s"] += (j - i) * PAS_S
    return dict(O)

def relever(k, t):
    pas = round(PAS_S / t.tick_seconds); images = []; remises = [(r.minute, r.team) for r in t.restarts]
    for x in t.ticks[::pas]:
        h = next((p for p in x.players if p.name == x.ball.holder and p.poste != "GK"), None); s = lambda q, e: (q.x, q.y) if e == "home" else (105 - q.x, 68 - q.y)
        gk = h is None and x.ball.holder is not None
        d = None if gk else [] if h is None else sorted(math.hypot(h.position.x - p.position.x, h.position.y - p.position.y) for p in x.players if p.team != h.team and p.poste != "GK")
        g = next((p for p in x.players if p.name == x.ball.holder), None) if gk else None
        reprend = next((e for m, e in remises if m >= x.minute - 0.01), None) if x.ball.dead else None
        images.append((x.minute * 60, h.team if h else g.team if g else None, x.ball.holder, s(h.position, h.team) if h else (0, 34), d, x.ball.dead, reprend))
    E = Counter((e.kind, e.detail) if e.kind in ("perte", "tacle glissé", "tacle contré") else e.kind for e in t.events)
    O = orientation(images, t.receptions)
    return {"k": k, "serre": lire_images(images, [(x.minute * 60, x.team) for x in t.shots]), "buts": t.home_goals + t.away_goals, "tirs": len(t.shots), "fautes": len(t.fouls), "penaltys": sum(f.outcome == "penalty" for f in t.fouls),
            "pertes": sum(v for q, v in E.items() if q[0] == "perte"), "orientation": O, "evenements": {" ".join(map(str, q)) if isinstance(q, tuple) else q: v for q, v in E.items()}}

def lignes_reelles(images, possessions, tirs):
    """Images du réel (t, n° d'image, {joueur: (équipe, x, y, gardien)}, jeu en cours) et possessions (début, fin en n° d'image, joueur) -> entrées de `lire_images`.
    Le porteur vient des possessions du fournisseur : dans le suivi, son nom manque souvent au début et à la fin (`format-court/1.04`)."""
    porteur = {}
    for a, b, h in possessions:
        for f in range(a, b + 1): porteur[f] = h
    L, suite = [], None; s = lambda x, y, e: (x, y) if e == "home" else (105 - x, 68 - y)
    for t, f, J, jeu in images:
        h = porteur.get(f, porteur.get(f + 1)) if jeu else None; q = J.get(h)
        if q is None: L.append((t, None, None, (0, 34), [], not jeu, None)); continue
        e, x, y, gk = q; d = None if gk else sorted(math.hypot(x - u, y - v) for g, u, v, k in J.values() if g != e and not k)
        L.append((t, e, h, (0, 34) if gk else s(x, y, e), d, False, None))
    for i in range(len(L) - 1, -1, -1):  # équipe qui reprend après l'arrêt : le premier porteur
        suite = L[i][1] or suite
        if L[i][5]: L[i] = L[i][:6] + (suite,)
    temps = {f: t for t, f, _, _ in images}
    return L, [(temps[f // 2 * 2] - PAS_S, e) for f, e in tirs if f // 2 * 2 in temps]

def reel(m):
    import csv; from scripts.suivi_reel import read_skillcorner
    images, cote = [], {}
    for q in read_skillcorner(m):
        cote.update({p.id: p.team for p in q.players})
        if q.number % 2 == 0: images.append((q.period * 10000 + q.time_s, q.number, {p.id: (p.team, p.x, p.y, p.role == "GK") for p in q.players}, q.phase is not None))
    R = [r for r in csv.DictReader(open(glob.glob(f"data/externe/skillcorner/{m}/*dynamic_events.csv")[0], encoding="utf-8")) if r["event_type"] == "player_possession"]
    L, tirs = lignes_reelles(images, [(int(r["frame_start"]), int(r["frame_end"]), r["player_id"]) for r in R], [(int(r["frame_end"]), cote.get(r["player_id"])) for r in R if r["end_type"] == "shot"])
    return {"k": int(m), "serre": lire_images(L, tirs), "tirs": len(tirs)}

def lire(dossiers):
    for d in dossiers:
        R = [r for f in sorted(glob.glob(os.path.join(d, "**", "serre-*.json"), recursive=True)) for r in json.load(open(f, encoding="utf-8"))]; n = len(R)
        print(f"\n== {os.path.basename(d.rstrip('/'))} : {n} matchs")
        ic = lambda v: f"{st.fmean(v):.2f}" + (f" ± {1.96 * st.stdev(v) / len(v) ** .5:.2f}" if len(v) > 1 else "")
        if "buts" in R[0]: print("  " + " ; ".join(f"{q} {ic([r[q] for r in R])}" for q in ("buts", "tirs", "fautes", "penaltys", "pertes")))
        if "evenements" in R[0]:
            E = sum((Counter(r["evenements"]) for r in R), Counter()); print("  par match :", {q: round(v / n, 2) for q, v in E.most_common() if "perte" in q or "tacle" in q or q in ("faute", "contre", "duel d'épaule", "touche longue")})
        if "tacles" in R[0]:
            T = sum((Counter(r["tacles"]) for r in R), Counter()); print(f"  tacles tentés {ic([r['tacles'].get('tentés', 0) for r in R])}, dont glissés {T['glissés'] / n:.1f} ; gagnés {T['gagnés'] / T['tentés']:.0%} ; en faute {T['fautes'] / T['tentés']:.0%} ; facteur de faute moyen {T['facteur de faute'] / T['tentés']:.3f} ; base de faute moyenne (Aggression) {T['base de faute'] / T['tentés']:.3f} ; réussite pondérée par la faute {T['réussite pondérée'] / T['faute brute']:.3f} ; par zone", {z: f"{T['tentés | ' + z] / n:.1f} ({T['gagnés | ' + z] / max(1, T['tentés | ' + z]):.0%}, faute {T['fautes | ' + z] / max(1, T['tentés | ' + z]):.0%})" for z in ZONES})
        S2 = lambda z, c: sum(r["serre"].get(z + c, 0) for r in R)
        for z in ZONES:
            def part(L, a=" | perdu", b=" | gardé"):
                x = sum(r["serre"].get(z + a, 0) for r in L); y = sum(r["serre"].get(z + b, 0) for r in L); return x / max(1e-9, x + y)
            q = part(R); B = [part(R[:i] + R[i + 1:]) for i in range(n)] if n > 1 else [q]; e = 1.96 * math.sqrt((n - 1) / n * sum((b - st.fmean(B)) ** 2 for b in B))
            S = lambda c: sum(r["serre"].get(z + c, 0) for r in R)
            jeu = sum(r["serre"]["jeu effectif (s)"] for r in R) / 60; P = max(1, S(" | prises"))
            print(f"  {z:14} perdu en 5 s {q:5.1%} ± {e:.1%} ; {S(' | épisodes') / P:4.0%} des prises sont serrées ; par minute de jeu effectif : {P / jeu:.2f} prises, {S(' | épisodes') / jeu:.2f} serrées, {S(' | perdu') / jeu:.3f} perdues ; finis par un tir {S(' | tir') / max(1, S(' | épisodes')):.0%}")
        print(f"  jeu effectif {jeu / n:.1f} min par match ; à 1,5 m d'un adversaire " + ", ".join(f"{z} {S2(z, ' | temps à 1,5 m') / max(1, S2(z, ' | temps porteur')):.0%}" for z in ZONES) + " du temps de porteur")

if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    quoi, *a = sys.argv[1:]
    if quoi == "lire": lire(a)
    else:
        F = [(k, *a[3:]) for k in range(int(a[0]), int(a[0]) + int(a[1]))] if quoi == "jouer" else sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob("data/externe/skillcorner/*/*_match.json"))
        with ProcessPoolExecutor(4, max_tasks_per_child=1) as ex: rs = list(ex.map(un if quoi == "jouer" else reel, F))
        d = a[2] if quoi == "jouer" else a[0]; os.makedirs(d, exist_ok=True)
        json.dump(rs, open(os.path.join(d, f"serre-{a[0] if quoi == 'jouer' else 'reel'}.json"), "w", encoding="utf-8"), ensure_ascii=False)
