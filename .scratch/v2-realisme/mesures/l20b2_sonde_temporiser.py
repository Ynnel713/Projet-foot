r"""Sonde du `L20b2` (étape 1, diagnostic, mesure seule ; contrat écrit le 20/12/2026 avant la série, DEC-191, Fred
niveau 1) : temporiser en un contre un, à situations comparables. Sous-classe de la sonde du `L20b`
(`l20b_sonde_cadrage.Probe`), lecture seule. Définitions et règles : ticket
`.scratch/v2-realisme/issues/L20b2-temporiser-en-un-contre-un.md`.

Effet attendu à l'écran (DEC-187) : seul face à un attaquant lancé, le défenseur ne monte pas sur lui, il tient ou cède
du terrain. Indicateur du verdict : part des épisodes où le presseur monte vers le porteur pendant sa phase d'approche
(moyenne de `presser.velocity · u`, u unitaire presseur -> porteur, sur les pas de l'ouverture au premier pas à 1,5 m ou
moins, coupée à 1 s ou à la fin de l'épisode ; > 0 : monte), seul moins soutenu, standardisé sur les cases d0 × v0.
Épisode : celui de H2 du `L20b`, inchangé. Soutien (verdict) : un autre joueur de champ de l'équipe du presseur à moins
de 10 m du porteur (strict) ; le « ≤ » du `L20b` est rejoué pour la validation.
Seuils de lecture (strates, 1 s, 10 s, 30, 1 000 épisodes, - 5 points, 50 %), jamais des constantes du moteur.

Usage (PC) : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l20b2_sonde_temporiser.py 100 --processus 18 \
    --json f.json --empreintes .scratch\v2-realisme\mesures\L20a3-sonde-100.json \
    --reference .scratch\v2-realisme\mesures\L20b-sonde-200.json"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
sys.path.insert(1, HERE)

import scripts.processus  # noqa: E402,F401  (en premier, L159)

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

import l20a_sonde_marquage as base  # noqa: E402
import l20b_sonde_cadrage as l20b  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine.defense import PRESSEUR, own_goal  # noqa: E402
from v2engine.geometry import Vec2, in_penalty_area  # noqa: E402
from v2engine.match import TACKLE_RADIUS_M  # noqa: E402
from v2engine.movement import reachable_speed_mps  # noqa: E402

ENGAGE_S = l20b.ENGAGE_S     # 1 s, fenêtre de l'engagement (H2 du `L20b`)
SUPPORT_M = l20b.SUPPORT_M   # 10 m, soutien (H2 du `L20b`)
BOX_S = 10.0                 # entrée dans la surface dans les 10 s (même fenêtre que le tir du `L20b`)
D_BANDS = ((1.5, 2.5), (2.5, 3.5), (3.5, 5.0))          # d0, intervalles ]a ; b]
V_BANDS = ((3.0, 5.0), (5.0, 7.0), (7.0, math.inf))     # v0, intervalles [a ; b[
G_BANDS = ((0.0, 30.0), (30.0, 50.0), (50.0, math.inf))  # distance au but à l'ouverture (sensibilité, DEC-183)
MIN_CELL = 30                # case retenue si au moins 30 épisodes dans chaque groupe
MIN_ALONE = 1000             # puissance : épisodes seuls retenus
THR = -0.05                  # seuil du `L20b` (- 5 points)
PREMISE = 0.5                # garde de prémisse : part qui monte chez les soutenus
BOOT = 2000                  # tirages du bootstrap par grappes de match
BOOT_SEED = 20261220

# colonnes d'une ligne d'épisode
T0, ALONE_LE, HIT1, HIT, PAST, BACK, SHOT, D0, V0, ALONE, ALONE_P, ALONE_GS, D1, T_HIT, APPROACH, N_APP, CENS, \
    GOAL_D, IN_BOX0, BOX, VMAX, REC10, REC_IDS, GEO = range(24)
M1_S = 10.0                  # M1 : récupération dans les 10 s après l'ouverture
M1_BAND = 0.05               # M1 : bande de la garde des récupérations (5 % des récupérations totales, L186)


def cell(d0: float, v0: float):
    """Case (i, j) de la strate, ou None si hors strates (d0 <= 1,5 m : déjà à portée à l'ouverture)."""
    i = next((k for k, (a, b) in enumerate(D_BANDS) if a < d0 <= b), None)
    j = next((k for k, (a, b) in enumerate(V_BANDS) if a <= v0 < b), None)
    return None if i is None or j is None else (i, j)


def cell_goal(r):
    c = cell(r[D0], r[V0])
    k = next((k for k, (a, b) in enumerate(G_BANDS) if a <= r[GOAL_D] < b), None)
    return None if c is None or k is None else c + (k,)


def closing(presser_v: Vec2, presser_p: Vec2, holder_p: Vec2) -> float:
    """Vitesse du presseur projetée vers le porteur (m/s) ; > 0 : il monte sur lui."""
    u = holder_p - presser_p
    n = u.length()
    return 0.0 if n < 1e-9 else (presser_v.x * u.x + presser_v.y * u.y) / n


def monte(approach_mean) -> bool:
    """Indicateur du verdict : la moyenne sur la phase d'approche est > 0 (zéro physique)."""
    return approach_mean is not None and approach_mean > 0.0


class Probe(l20b.Probe):
    def __init__(self, geo: bool = False) -> None:
        super().__init__()
        self.geo = geo
        self.boxes: list = []       # [instant, équipe] : entrée du porteur dans la surface qu'il attaque
        self.in_box: str | None = None
        self.extra: list = []       # une ligne par épisode H2, même ordre que self.h2
        self.steps = [0, 0]         # atteignabilité : pas PRESSEUR sur le porteur, dont « ne monte pas »
        self.recs: list = []        # M1 : [instant, équipe] des récupérations (définition du `L186`)
        self.last_team: str | None = None

    def _watch(self, roles, players, ball, now_s) -> None:
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        team_in = holder.team if holder is not None and holder.poste != "GK" \
            and in_penalty_area(holder.team, holder.position) else None
        if team_in is not None and team_in != self.in_box:
            self.boxes.append([round(now_s, 2), team_in])
        self.in_box = team_in
        if ball.restart is not None:   # M1 : ballon mort, le dernier porteur connu est effacé (remises en jeu exclues)
            self.last_team = None
        elif holder is not None:
            if self.last_team is not None and self.last_team != holder.team:
                self.recs.append([round(now_s, 2), holder.team])
            self.last_team = holder.team
        was = self.ep
        super()._watch(roles, players, ball, now_s)
        if holder is None or holder.poste == "GK":
            return
        by_name = {p.name: p for p in players}
        pname = next((n for n, a in roles.assignments.items() if a.role == PRESSEUR and a.mate == holder.name), None)
        if pname in by_name:
            pr = by_name[pname]
            self.steps[0] += 1
            self.steps[1] += int(closing(pr.velocity, pr.position, holder.position) <= 0.0)
        e = self.ep
        if e is None:
            return
        presser = by_name.get(e["key"][0])
        if presser is None:
            return
        goal = own_goal(presser.team)
        d = presser.position.distance_to(holder.position)
        c = closing(presser.velocity, presser.position, holder.position)
        if e is not was or "d0" not in e:  # ouverture de l'épisode à ce pas
            mates = [p for p in players if p.team == presser.team and p.poste != "GK" and p.name != presser.name]
            e["d0"] = d
            e["v0"] = l20b.toward(holder.velocity, holder.position, goal)
            e["alone"] = not any(m.position.distance_to(holder.position) < SUPPORT_M for m in mates)
            e["alone_p"] = not any(m.position.distance_to(presser.position) < SUPPORT_M for m in mates)
            e["alone_gs"] = not any(m.position.distance_to(holder.position) < SUPPORT_M
                                    and base.behind(m.position, holder.position, goal) for m in mates)
            e["goal_d"] = holder.position.distance_to(goal)
            e["in_box0"] = in_penalty_area(holder.team, holder.position)
            e["vmax"] = reachable_speed_mps(presser)
            e["d1"], e["t_hit"], e["app"], e["t_last"] = d, None, [], now_s
            if self.geo:
                e["geo"] = {"presseur": presser.name, "porteur": holder.name,
                            "coéquipiers au porteur": sorted(round(m.position.distance_to(holder.position), 2)
                                                             for m in mates)[:3],
                            "pas": []}
        e["t_last"] = now_s
        if now_s - e["t"] <= ENGAGE_S + 1e-6:
            e["d1"] = d
            if e["t_hit"] is None:      # phase d'approche : jusqu'au premier pas à portée, inclus
                e["app"].append(c)
                if d <= TACKLE_RADIUS_M:
                    e["t_hit"] = now_s
            if self.geo:
                e["geo"]["pas"].append([round(now_s - e["t"], 2), round(presser.position.x, 2),
                                        round(presser.position.y, 2), round(presser.velocity.x, 2),
                                        round(presser.velocity.y, 2), round(holder.position.x, 2),
                                        round(holder.position.y, 2), round(d, 2), round(c, 3)])

    def _close_ep(self) -> None:
        e = self.ep
        if e is not None:
            app = e.get("app") or []
            cens = e.get("t_hit") is None and e.get("t_last", e["t"]) - e["t"] < ENGAGE_S - 0.05
            self.extra.append([round(e.get("d0", math.nan), 3), round(e.get("v0", math.nan), 3),
                               e.get("alone", False), e.get("alone_p", False), e.get("alone_gs", False),
                               round(e.get("d1", math.nan), 3),
                               None if e.get("t_hit") is None else round(e["t_hit"] - e["t"], 2),
                               round(sum(app) / len(app), 4) if app else None, len(app), cens,
                               round(e.get("goal_d", math.nan), 2), e.get("in_box0", False),
                               round(e.get("vmax", math.nan), 3), e.get("geo")])
        super()._close_ep()


def play(i: int, geo: bool = False) -> dict:
    clubs = base.load_clubs(base.CLUBS_PATH, "Ligue 1")
    probe = Probe(geo)
    cls = defense_module.DefensiveRoles
    real = cls.update
    cls.update = probe.update(real)
    try:
        random.seed(base.AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = base.match.simulate_match(home, away, duration_minutes=90.0, observer=probe.observer)
    finally:
        cls.update = real
    probe._close_ep()
    probe._close_rec()
    shots = [(s.minute * 60.0, s.team) for s in trace.shots]
    rows = []
    for r, x in zip(probe.h2, probe.extra):
        t0, team = r[0], r[5]
        shot = any(tm == team and 0.0 <= st - t0 <= l20b.SHOT_S for st, tm in shots)
        box = any(tm == team and 0.0 <= bt - t0 <= BOX_S for bt, tm in probe.boxes)
        ids = [k for k, (rt, tm) in enumerate(probe.recs) if tm != team and 0.0 < rt - t0 <= M1_S + 1e-6]
        d0, v0, alone, alone_p, alone_gs, d1, t_hit, app, n_app, cens, goal_d, in_box0, vmax, g = x
        rows.append(r[:5] + [r[6], shot, d0, v0, alone, alone_p, alone_gs, d1, t_hit, app, n_app, cens, goal_d,
                             in_box0, box, vmax, bool(ids), ids] + ([g] if geo else []))
    teams = ("home", "away")
    return {"match": i, "empreinte": base.fingerprint(trace), "h2": rows, "pas presseur": probe.steps,
            "récupérations": {t: sum(1 for _, tm in probe.recs if tm == t) for t in teams},
            "entrées": {t: sum(1 for _, tm in probe.boxes if tm == t) for t in teams},
            **({"récup geo": probe.recs, "entrées geo": probe.boxes} if geo else {})}


def _play_geo(i: int) -> dict:
    return play(i, geo=True)


# --- lecture -------------------------------------------------------------------------------------------------------

def _rate(rows, sel, cond):
    return sum(1 for r in rows if sel(r) and cond(r)), sum(1 for r in rows if sel(r))


def _tables(results, cond, alone_key=ALONE, cell_of=None, sel=None):
    """Par match : case -> [[k, n] seuls, [k, n] soutenus]."""
    cell_of = cell_of or (lambda r: cell(r[D0], r[V0]))
    out = []
    for m in results:
        t = {}
        for r in m["h2"]:
            if sel is not None and not sel(r):
                continue
            c = cell_of(r)
            if c is not None:
                g = t.setdefault(c, [[0, 0], [0, 0]])[0 if r[alone_key] else 1]
                g[0] += int(cond(r))
                g[1] += 1
        out.append(t)
    return out


def _from_tables(tables):
    cells = {}
    for t in tables:
        for c, v in t.items():
            a = cells.setdefault(c, [[0, 0], [0, 0]])
            for g in (0, 1):
                a[g][0] += v[g][0]
                a[g][1] += v[g][1]
    kept = {c: v for c, v in cells.items() if v[0][1] >= MIN_CELL and v[1][1] >= MIN_CELL}
    n_alone = sum(v[0][1] for v in cells.values())
    w = sum(v[0][1] for v in kept.values())
    if not w:
        return math.nan, kept, 1.0, 0
    est = sum(v[0][1] * (v[0][0] / v[0][1] - v[1][0] / v[1][1]) for v in kept.values()) / w
    return est, kept, 1.0 - w / max(1, n_alone), w


def standardized(results, cond, **kw):
    """Contraste standardisé (seul moins soutenu) sur les cases retenues, poids = épisodes seuls de la case.
    Renvoie (contraste, cases retenues, part des épisodes seuls stratifiés écartés, épisodes seuls retenus)."""
    return _from_tables(_tables(results, cond, **kw))


def boot_ci(results, cond, **kw):
    """Intervalle à 95 % par bootstrap par grappes de match (percentiles), cases et poids recalculés à chaque tirage."""
    tables = _tables(results, cond, **kw)
    rng = random.Random(BOOT_SEED)
    vals = []
    for _ in range(BOOT):
        v = _from_tables([tables[rng.randrange(len(tables))] for _ in tables])[0]
        if not math.isnan(v):
            vals.append(v)
    vals.sort()
    if len(vals) < 2:
        return math.nan, math.nan
    return vals[int(0.025 * (len(vals) - 1))], vals[int(0.975 * (len(vals) - 1))]


def _pts(est, lo, hi):
    return "—" if math.isnan(est) else f"{100 * est:+.1f} [{100 * lo:+.1f} ; {100 * hi:+.1f}] points"


def issue(est, lo, hi, w) -> str:
    if w < MIN_ALONE or math.isnan(est):
        return "ambiguë (puissance)"
    if lo > THR:
        return "confirmé (le seul monte comme le soutenu : temporiser absent) -> étape 2"
    if hi < THR:
        return "non confirmé (il temporise déjà seul) -> mesure seule, D-46 acceptée"
    return "ambiguë -> graines 100 à 199, même règle, puis le propriétaire"


def per_seed_sd(results, sel, cond):
    """Taux par match et écart-type entre graines (base de la bande DEC-155 de l'étape 2)."""
    v = [k / n for k, n in (_rate(m["h2"], sel, cond) for m in results) if n]
    if len(v) < 2:
        return math.nan, math.nan
    mu = sum(v) / len(v)
    return mu, math.sqrt(sum((x - mu) ** 2 for x in v) / (len(v) - 1))


def analyse(results, prints=None, reference=None) -> None:
    main = [m for m in results if m["match"] < 100] or results
    n = len(main)
    rows = [r for m in main for r in m["h2"]]
    print(f"matchs : {len(results)} (lecture : {n})")
    print("== 0. validité de l'instrument")
    if prints:
        with open(prints, encoding="utf-8") as fh:
            ref = {m["match"]: m["empreinte"] for m in json.load(fh)}
        print(f"   empreintes identiques à la référence ({os.path.basename(prints)}) : "
              f"{sum(1 for m in main if ref.get(m['match']) == m['empreinte'])} / {n}")
    if reference:
        with open(reference, encoding="utf-8") as fh:
            old = {m["match"]: m["h2"] for m in json.load(fh)}
        same = sum(1 for m in main if [r[:7] for r in m["h2"]] == old.get(m["match"]))
        print(f"   lignes H2 identiques au L20b ({os.path.basename(reference)}), match par match : {same} / {n}")
    na = sum(1 for r in rows if r[ALONE_LE])
    a = base._cluster([_rate(m["h2"], lambda r: r[ALONE_LE], lambda r: r[HIT1]) for m in main])
    s = base._cluster([_rate(m["h2"], lambda r: not r[ALONE_LE], lambda r: r[HIT1]) for m in main])
    print(f"   H2 du L20b retrouvée (soutien <= 10 m) : épisodes sans soutien {na}, avec {len(rows) - na} ; à portée "
          f"dans 1 s : sans {base._fmt(a)}, avec {base._fmt(s)}")
    diff = sum(1 for r in rows if r[ALONE] != r[ALONE_LE])
    print(f"   soutien strict (< 10 m) contre <= 10 m : épisodes de groupe différent {diff}")
    st = [sum(m["pas presseur"][k] for m in main) for k in (0, 1)]
    print(f"   atteignabilité : pas PRESSEUR sur le porteur {st[0]}, dont « ne monte pas » "
          f"{100 * st[1] / max(1, st[0]):.1f} %")
    for lab, g in (("seul", True), ("soutenu", False)):
        sub = [r for r in rows if r[ALONE] == g and cell(r[D0], r[V0]) is not None]
        print(f"   {lab} : épisodes stratifiés {len(sub)} ; « ne monte pas » {sum(1 for r in sub if not monte(r[APPROACH]))}"
              f" ; censurés avant 1 s sans contact {100 * sum(1 for r in sub if r[CENS]) / max(1, len(sub)):.1f} % ;"
              f" pas d'approche médian {sorted(r[N_APP] for r in sub)[len(sub) // 2] if sub else '—'}")

    print("\n== VERDICT (critère déclaré) : part des épisodes où le presseur monte vers le porteur pendant l'approche, "
          "seul moins soutenu, standardisé d0 x v0 (d0 <= 1,5 m exclus)")
    cond = lambda r: monte(r[APPROACH])  # noqa: E731
    est, kept, dropped, w = standardized(main, cond)
    lo, hi = boot_ci(main, cond)
    print(f"   cases retenues {len(kept)} / 9 ; épisodes seuls retenus {w} ; part des seuls stratifiés écartés "
          f"{100 * dropped:.1f} %")
    for c in sorted(kept):
        (ka, na_), (ks, ns) = kept[c]
        print(f"      d0 {D_BANDS[c[0]]}, v0 {V_BANDS[c[1]]} : seul {100 * ka / na_:5.1f} % ({na_}) ; "
              f"soutenu {100 * ks / ns:5.1f} % ({ns})")
    print(f"   contraste : {_pts(est, lo, hi)}   <- critère (contre - 5 points)")
    print(f"   ISSUE : {issue(est, lo, hi, w)}")
    sup = [r for r in rows if not r[ALONE] and cell(r[D0], r[V0]) is not None]
    psup = sum(1 for r in sup if cond(r)) / max(1, len(sup))
    print(f"   garde de prémisse : part qui monte chez les soutenus {100 * psup:.1f} % "
          f"({'tenue' if psup >= PREMISE else 'EN DÉFAUT : retour à Fred avant le contrat de l étape 2'})")

    print("\n== Information (aucun effet sur le verdict)")
    for lab, c2 in (("proxy « à portée dans la seconde » (saturé dans les cases courtes et rapides)",
                     lambda r: r[HIT1]),):
        e2 = standardized(main, c2)
        b2 = boot_ci(main, c2)
        e3 = standardized(main, c2, sel=lambda r: not r[CENS])
        b3 = boot_ci(main, c2, sel=lambda r: not r[CENS])
        print(f"   {lab} : standardisé {_pts(e2[0], *b2)} ; non censurés {_pts(e3[0], *b3)}")
    for lab, key in (("soutien rapporté au presseur", ALONE_P), ("soutien côté but du porteur", ALONE_GS)):
        e2 = standardized(main, cond, alone_key=key)
        print(f"   sensibilité, {lab} : {_pts(e2[0], *boot_ci(main, cond, alone_key=key))}")
    e2 = standardized(main, cond, cell_of=cell_goal)
    print(f"   sensibilité, strate distance au but en plus (27 cases) : {_pts(e2[0], *boot_ci(main, cond, cell_of=cell_goal))}"
          f" ; cases {len(e2[1])}, seuls retenus {e2[3]}")
    for lab, g in (("seul", True), ("soutenu", False)):
        v = sorted(r[VMAX] for r in rows if r[ALONE] == g and cell(r[D0], r[V0]) is not None)
        if v:
            print(f"   vitesse atteignable du presseur, {lab} : {base._q(v)} m/s (quartiles)")
        sub = [r[APPROACH] for r in rows if r[ALONE] == g and r[APPROACH] is not None and cell(r[D0], r[V0])]
        if sub:
            print(f"   vitesse d'approche moyenne, {lab} : {base._q(sub)} m/s (quartiles)")
    outb = lambda r: not r[IN_BOX0] and cell(r[D0], r[V0]) is not None  # noqa: E731
    cb = lambda r: r[BOX]  # noqa: E731
    e2 = standardized(main, cb, cell_of=cell_goal, sel=lambda r: not r[IN_BOX0])
    print(f"   base de l'étape 2, entrée dans la surface dans les 10 s (ouvertures hors surface), seul moins soutenu, "
          f"d0 x v0 x distance au but : {_pts(e2[0], *boot_ci(main, cb, cell_of=cell_goal, sel=lambda r: not r[IN_BOX0]))}")
    for lab, g in (("seul", True), ("soutenu", False)):
        mu, sd = per_seed_sd(main, lambda r, g=g: outb(r) and r[ALONE] == g, cb)
        print(f"      {lab} : taux {100 * mu:.1f} % ; écart-type entre graines {100 * sd:.1f} points")
    print("   sélection non contrôlée, aucune inférence causale :")
    for lab, g in (("seul", True), ("soutenu", False)):
        sel = lambda r, g=g: r[ALONE] == g and cell(r[D0], r[V0]) is not None  # noqa: E731
        print(f"      {lab} : dépassé {base._fmt(base._cluster([_rate(m['h2'], sel, lambda r: r[PAST]) for m in main]))} ;"
              f" tir dans les 10 s {base._fmt(base._cluster([_rate(m['h2'], sel, lambda r: r[SHOT]) for m in main]))}")
    for lab, mv in (("seuls qui montent", True), ("seuls qui ne montent pas", False)):
        sel = lambda r, mv=mv: r[ALONE] and cell(r[D0], r[V0]) is not None and monte(r[APPROACH]) == mv  # noqa: E731
        print(f"      {lab} : dépassé {base._fmt(base._cluster([_rate(m['h2'], sel, lambda r: r[PAST]) for m in main]))} ;"
              f" entrée dans la surface {base._fmt(base._cluster([_rate(m['h2'], lambda r: sel(r) and not r[IN_BOX0], cb) for m in main]))}")


def _seul_monte(r) -> bool:
    return bool(r[ALONE]) and monte(r[APPROACH])


def m1_volume(m) -> int:
    """M1 : récupérations distinctes suivant dans les 10 s au moins un épisode « seul qui monte » (un match)."""
    return len({k for r in m["h2"] if _seul_monte(r) for k in r[REC_IDS]})


def _pct(vals, q):
    vals = sorted(vals)
    return vals[int(q * (len(vals) - 1))]


def m1_rates(tables):
    """Taux de récupération standardisés sur la répartition des « seuls qui montent » : (seul monte, soutenu, cases)."""
    est = _from_tables(tables)
    kept = est[1]
    w = sum(v[0][1] for v in kept.values())
    if not w:
        return math.nan, math.nan, kept
    a = sum(v[0][0] for v in kept.values()) / w
    b = sum(v[0][1] * v[1][0] / v[1][1] for v in kept.values()) / w
    return a, b, kept


def m1_decide(v_hi: float, band: float, a_ci, b_ci) -> tuple[bool, bool, str]:
    """A : vraie sauf si l'intervalle de V est entièrement sous la bande ; B : intervalles disjoints, soutenus en dessous."""
    A = not (v_hi < band)
    B = b_ci[1] < a_ci[0]
    return A, B, ("A et B : retour à Fred, le correctif ne se code pas" if A and B else "le code commence")


def analyse_m1(results, ref186=None) -> None:
    main = [m for m in results if m["match"] < 100] or results
    n = len(main)
    print("\n== M1 (pré-enregistrée, DEC-192) : récupérations portées par les « seuls qui montent »")
    if ref186:
        with open(ref186, encoding="utf-8") as fh:
            old = {m["match"]: m["l186"] for m in json.load(fh)}
        same = sum(1 for m in main for t in ("home", "away")
                   if old.get(m["match"], {}).get(t, {}).get("récupérations") == m["récupérations"][t])
        print(f"   validation : récupérations totales identiques au L186 ({os.path.basename(ref186)}) : {same} / {2 * n}")
    rec = [m["récupérations"]["home"] + m["récupérations"]["away"] for m in main]
    R = sum(rec) / (2 * n)
    band = M1_BAND * R
    vol = [m1_volume(m) for m in main]
    V = sum(vol) / (2 * n)
    rng = random.Random(BOOT_SEED)
    vb = []
    tables = _tables(main, lambda r: r[REC10], sel=lambda r: _seul_monte(r) or not r[ALONE])
    ab, bb = [], []
    for _ in range(BOOT):
        idx = [rng.randrange(n) for _ in range(n)]
        vb.append(sum(vol[k] for k in idx) / (2 * n))
        a, b, _ = m1_rates([tables[k] for k in idx])
        if not (math.isnan(a) or math.isnan(b)):
            ab.append(a)
            bb.append(b)
    v_ci = (_pct(vb, 0.025), _pct(vb, 0.975))
    a, b, kept = m1_rates(tables)
    a_ci, b_ci = (_pct(ab, 0.025), _pct(ab, 0.975)), (_pct(bb, 0.025), _pct(bb, 0.975))
    print(f"   récupérations totales : {R:.2f} par équipe et par match ; bande (5 %) : {band:.2f}")
    print(f"   épisodes « seul qui monte » : {sum(1 for m in main for r in m['h2'] if _seul_monte(r)) / (2 * n):.1f} par "
          f"équipe et par match (toutes distances)")
    print(f"   V, récupérations distinctes dans les 10 s après un « seul qui monte » : {V:.2f} [{v_ci[0]:.2f} ; "
          f"{v_ci[1]:.2f}] par équipe et par match")
    print(f"   taux de récupération dans les 10 s, standardisé (cases {len(kept)}) : seul qui monte {100 * a:.1f} % "
          f"[{100 * a_ci[0]:.1f} ; {100 * a_ci[1]:.1f}] ; soutenu {100 * b:.1f} % [{100 * b_ci[0]:.1f} ; {100 * b_ci[1]:.1f}]")
    A, B, out = m1_decide(v_ci[1], band, a_ci, b_ci)
    print(f"   A (part trop grosse) : {A} ; B (chemin différé moins efficace) : {B}")
    print(f"   ISSUE M1 : {out}")
    nm = [r for m in main for r in m["h2"] if r[ALONE] and not monte(r[APPROACH])]
    print(f"   information : seul qui ne monte pas, récupération dans les 10 s (brut) "
          f"{100 * sum(1 for r in nm if r[REC10]) / max(1, len(nm)):.1f} % ({len(nm)})")
    ent = [m["entrées"][t] for m in main for t in ("home", "away")]
    mu = sum(ent) / len(ent)
    sd = math.sqrt(sum((x - mu) ** 2 for x in ent) / (len(ent) - 1))
    print(f"   base de C3 : entrées du porteur de champ dans la surface {mu:.2f} par équipe et par match "
          f"(écart-type entre équipes-matchs {sd:.2f})")


def autotest() -> None:
    print("autotest L20b2 :")

    def row(alone, up, d0, v0, box=False, hit1=False, in_box0=False, cens=False):
        r = [0.0, alone, hit1, hit1, False, 0.0, False, d0, v0, alone, alone, alone, d0, None,
             (1.0 if up else -1.0), 3, cens, 40.0, in_box0, box, 7.0]
        return r
    # case (0, 0) seul 60 % contre soutenu 80 % ; case (2, 2) seul 20 % contre 20 % ; poids seuls 50 / 50
    m = [{"match": 0, "h2": [row(True, k < 30, 2.0, 4.0) for k in range(50)]
                           + [row(False, k < 40, 2.0, 4.0) for k in range(50)]
                           + [row(True, k < 10, 4.0, 8.0) for k in range(50)]
                           + [row(False, k < 10, 4.0, 8.0) for k in range(50)]
                           + [row(True, True, 1.0, 4.0) for _ in range(40)]       # déjà à portée : hors strates
                           + [row(True, True, 3.0, 6.0) for _ in range(10)]}]     # case trop petite : écartée
    est, kept, dropped, w = standardized(m, lambda r: monte(r[APPROACH]))
    est_in = standardized([{"match": 0, "h2": [row(True, True, 2.0, 4.0, box=True, in_box0=k < 40) for k in range(80)]
                            + [row(False, True, 2.0, 4.0, box=False) for _ in range(60)]}],
                          lambda r: r[BOX], sel=lambda r: not r[IN_BOX0])
    goal = Vec2(0.0, 34.0)
    P, H = Vec2(10.0, 34.0), Vec2(14.0, 34.0)
    checks = [
        ("case : d0 = 1,5 m (déjà à portée) hors strates", cell(1.5, 4.0), None),
        ("case : d0 = 2,5 m dans ]1,5 ; 2,5]", cell(2.5, 4.0), (0, 0)),
        ("case : v0 = 5 m/s dans [5 ; 7[", cell(3.0, 5.0), (1, 1)),
        ("case : v0 = 12 m/s dans [7 ; inf[", cell(4.9, 12.0), (2, 2)),
        ("case : d0 = 5,2 m hors strates", cell(5.2, 4.0), None),
        ("approche : presseur qui monte vers le porteur", closing(Vec2(3.0, 0.0), P, H) > 0.0, True),
        ("approche : presseur qui recule vers son but", closing(Vec2(-3.0, 0.0), P, H) > 0.0, False),
        ("approche : presseur arrêté compté « ne monte pas »", monte(closing(Vec2(0.0, 0.0), P, H)), False),
        ("approche : pas d'approche (None) compté « ne monte pas »", monte(None), False),
        ("approche : coupure au premier pas à portée (moyenne de [+2, +1] puis plus rien)",
         _approach_demo(), 1.5),
        ("but de référence du test", goal.x, 0.0),
        ("standardisé : (50 x -20 + 50 x 0) / 100 = -10 points", round(est, 6), -0.1),
        ("cases retenues : 2 (la case de 10 épisodes seuls est écartée)", len(kept), 2),
        ("part des seuls stratifiés écartés : 10 / 110", round(dropped, 6), round(10 / 110, 6)),
        ("épisodes seuls retenus : 100", w, 100),
        ("ouvertures dans la surface exclues : 40 seuls retenus sur 80, + 100 points",
         (round(est_in[0], 6), est_in[3]), (1.0, 40)),
        ("règle : intervalle au-dessus de - 5 points = confirmé", issue(0.0, -0.02, 0.02, 2000)[:8], "confirmé"),
        ("règle : intervalle sous - 5 points = non confirmé", issue(-0.2, -0.25, -0.15, 2000)[:12], "non confirmé"),
        ("règle : intervalle à cheval = ambiguë", issue(-0.05, -0.08, -0.02, 2000)[:7], "ambiguë"),
        ("règle : moins de 1 000 seuls = ambiguë (puissance)", issue(0.0, -0.01, 0.01, 999), "ambiguë (puissance)"),
        ("M1, V : deux épisodes « seul qui monte » avant la même récupération comptent une fois",
         m1_volume({"h2": [_m1row(True, 1.0, [3]), _m1row(True, 2.0, [3, 4]), _m1row(False, 1.0, [5]),
                           _m1row(True, -1.0, [6])]}), 2),
        ("M1, A : intervalle de V entièrement sous la bande -> A fausse", m1_decide(5.0, 5.44, (0.3, 0.4), (0.1, 0.2))[0],
         False),
        ("M1, A : intervalle qui touche la bande -> A vraie", m1_decide(5.5, 5.44, (0.3, 0.4), (0.1, 0.2))[0], True),
        ("M1, B : soutenus disjoints en dessous -> B vraie", m1_decide(6.0, 5.44, (0.3, 0.4), (0.1, 0.29))[1], True),
        ("M1, B : intervalles chevauchants -> B fausse", m1_decide(6.0, 5.44, (0.3, 0.4), (0.1, 0.31))[1], False),
        ("M1, règle : A et B -> pas de code", m1_decide(6.0, 5.44, (0.3, 0.4), (0.1, 0.2))[2][:6], "A et B"),
        ("M1, règle : A sans B -> le code commence", m1_decide(6.0, 5.44, (0.3, 0.4), (0.35, 0.5))[2],
         "le code commence"),
        ("M1, récupération : fenêtre ]t0 ; t0 + 10 s], autre équipe que le porteur", _m1_window_demo(), [1, 2]),
        ("M1, ballon mort efface le dernier porteur", _m1_dead_demo(), [["away", 3.0], ["home", 4.0]]),
    ]
    for label, got, want in checks:
        print(f"   {label} -> {'OK' if got == want else 'ÉCHEC'} ({got})")
        if got != want:
            raise SystemExit("autotest en échec")


def _m1row(alone, app, ids):
    r = [0.0] * 24
    r[ALONE], r[APPROACH], r[REC_IDS] = alone, app, ids
    return r


def _m1_window_demo():
    """Même calcul que `play` : récupérations de l'autre équipe que le porteur (« away ») dans ]0 ; 10 s]."""
    recs = [[0.0, "home"], [3.0, "home"], [10.0, "home"], [10.2, "home"], [5.0, "away"]]
    return [k for k, (rt, tm) in enumerate(recs) if tm != "away" and 0.0 < rt - 0.0 <= M1_S + 1e-6]


def _m1_dead_demo():
    """Logique de `_watch` : away porte, ballon mort (touche), home joue la touche : pas de récupération ; puis away
    reprend (récupération away, pas 3), puis home (récupération home, pas 4)."""
    class B:
        def __init__(self, restart):
            self.restart = restart
    seq = [("away", None), (None, "touche"), ("home", None), ("away", None), ("home", None)]
    last, out = None, []
    for k, (team, restart) in enumerate(seq):
        if B(restart).restart is not None:
            last = None
        elif team is not None:
            if last is not None and last != team:
                out.append([team, float(k)])
            last = team
    return out


def _approach_demo() -> float:
    """Phase d'approche simulée par la même logique que `_watch` : pas à 3 m (+2), à 1,4 m (+1, inclus, coupe), puis
    à 1,2 m (+5, ignoré)."""
    app, t_hit = [], None
    for d, c in ((3.0, 2.0), (1.4, 1.0), (1.2, 5.0)):
        if t_hit is None:
            app.append(c)
            if d <= TACKLE_RADIUS_M:
                t_hit = 1
    return sum(app) / len(app)


def main(argv) -> None:
    pa = argparse.ArgumentParser()
    pa.add_argument("matchs", type=int, nargs="?", default=2)
    pa.add_argument("--debut", type=int, default=0)
    pa.add_argument("--processus", type=int, default=1)
    pa.add_argument("--json")
    pa.add_argument("--analyse", nargs="+")
    pa.add_argument("--empreintes")
    pa.add_argument("--reference")
    pa.add_argument("--geo", action="store_true")
    pa.add_argument("--ref186")
    a = pa.parse_args(argv)
    if a.analyse:
        res = []
        for f in a.analyse:
            with open(f, encoding="utf-8") as fh:
                res += json.load(fh)
        analyse(res, a.empreintes, a.reference)
        if res and "récupérations" in res[0]:
            analyse_m1(res, a.ref186)
        return
    autotest()
    l20b.autotest()
    t0 = time.perf_counter()
    idx = list(range(a.debut, a.debut + a.matchs))
    w = max(1, min(a.processus, a.matchs))
    fn = _play_geo if a.geo else play
    if w == 1:
        res = [fn(i) for i in idx]
    else:
        with ProcessPoolExecutor(w) as pool:
            res = list(pool.map(fn, idx))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False)
    analyse(res, a.empreintes, a.reference)
    analyse_m1(res, a.ref186)
    print(f"durée : {(time.perf_counter() - t0) / 60.0:.1f} min")


if __name__ == "__main__":
    main(sys.argv[1:])
