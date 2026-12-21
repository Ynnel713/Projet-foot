"""Sonde du ticket v2-realisme/L20b3 : causes de D-45, D-46, D-47 et de H3 (sortir fort), mesure seule.

Composée par héritage des sondes `l20b1_sonde_entre.py` (pas S, DEC-183 / DEC-184) et `l20b2_sonde_temporiser.py`
(épisodes du `L20b2`), qui portent `l20b_sonde_cadrage.py` (H1 à H4), `l20a3_sonde_conduite.py` et
`l20a2_sonde_cause_ecart.py` (classes Q1). Lecture seule, aucun tirage. Contrat : fiche `L20b3`, DEC-216.

Ajouts :
- H-D45 : `follow_intensity` du marqueur au départ de la passe (C5 scindée en C5a, allure de suivi, et C5b, sprint) ;
- H-D46 : épisodes « porteur lancé, presseur entre lui et son but, à une distance dans ]5 ; 10] m », dépassé ou non ;
- H-D47 : identifiant de possession de chaque pas S (pertes) ; la position réelle du presseur est déjà relevée ;
- H3 : écart de l'adversaire le plus proche à sa distance d'arrêt, sa vitesse vers le receveur, son rôle.

Lancement (PC) :
  .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\l20b3_sonde_cause.py 100 --debut 0 --processus 18 \\
      --json .scratch\\v2-realisme\\mesures\\L20b3-sonde-0-99.json
  .venv\\Scripts\\python.exe .scratch\\v2-realisme\\mesures\\l20b3_sonde_cause.py --analyse A.json B.json
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
for _p in (ROOT, os.path.join(ROOT, "src"), HERE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import scripts.processus  # noqa: E402,F401  (en premier, L159)

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

import l20a_sonde_marquage as base  # noqa: E402
import l20b1_sonde_entre as lb1  # noqa: E402
import l20b2_sonde_temporiser as lb2  # noqa: E402
import l20b_sonde_cadrage as lb  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine.defense import MARQUAGE, PRESSEUR, follow_intensity, own_goal, stop_distance_m  # noqa: E402
from v2engine.match import TACKLE_RADIUS_M  # noqa: E402

GAP_M = 2.0            # H-D45 : écart à la distance de marquage (seuil de M2 / L20a2)
NEAR_M = 5.0           # H-D46 : borne basse de la distance d'ouverture (exclue), borne haute du `L20b2`
FAR_M = 10.0           # H-D46 : borne haute (incluse)
RUN_MPS = lb.RUN_MPS   # 3 m/s, porteur lancé
SUPPORT_M = lb.SUPPORT_M  # 10 m, soutien (strict, `L20b2`)
ENGAGE_S = lb.ENGAGE_S    # 1 s, information : rapprochement sur la première seconde
MIN_ALONE = 1000       # H-D46 : puissance, épisodes seuls retenus
MIN_STRATUM = 100      # H-D47 (pas par strate et par groupe) et H3 (réceptions dos au jeu par strate)
HALF = 0.5             # H-D45 : règle des 50 %
BOOT = 2000
BOOT_SEED = 20261221
D45_CLASSES = ("C1", "C2", "C3", "C4", "C5a", "C5b", "indéfini")
CAUSES = ("C1", "C2", "C3", "C4", "C5a")


def c5_split(cls: str, fi: float | None) -> str:
    """C5 du `L20a2` scindée : C5a en approche à l'allure de suivi (`follow_intensity` < 1), C5b au sprint."""
    if cls != "C5":
        return cls
    if fi is None:
        return "indéfini"
    return "C5a" if fi < 1.0 - 1e-9 else "C5b"


def d46_open(presser, holder, goal) -> bool:
    """Ouverture d'un épisode H-D46 : porteur lancé vers le but du presseur, presseur entre lui et son but, ]5 ; 10] m."""
    d = presser.position.distance_to(holder.position)
    return (lb.toward(holder.velocity, holder.position, goal) >= RUN_MPS
            and base.behind(presser.position, holder.position, goal) and NEAR_M < d <= FAR_M)


def role_of(roles, name: str) -> str:
    a = roles.assignments.get(name)
    if a is None:
        return "autre"
    return a.role if a.role in (PRESSEUR, MARQUAGE) else "autre"


class Probe(lb1.Probe, lb2.Probe):
    def __init__(self, geo3: bool = False) -> None:
        super().__init__()
        self.geo3 = geo3            # géométrie des catégories nouvelles, pour la vérification à la main
        self.geometry = geo3        # pas S avec géométrie (`L20b1`, colonne 11)
        self.fi_snap: dict[str, tuple[str, object]] = {}   # attaquant -> (marqueur, vitesse de l'affectation)
        self.d46: dict | None = None
        self.d46_rows: list = []
        self.seq = 0
        self.s_seq: list = []       # possession de chaque pas S (même ordre que self.s_rows)
        self.poss_seq: list = []    # possession de chaque ligne de self.poss_rows

    # ---------------------------------------------------------------- H-D45
    def _on_holder(self, roles, players, ball, now_s) -> None:
        super()._on_holder(roles, players, ball, now_s)
        self.fi_snap = {a.mate: (n, a.target_velocity) for n, a in roles.assignments.items() if a.role == MARQUAGE}

    def _on_departure(self, f, players, ball) -> None:
        n = len(self.l2rows)
        super()._on_departure(f, players, ball)
        if len(self.l2rows) == n:
            return
        snap = self.fi_snap.get(f["receveur"])
        m = next((p for p in players if p.name == f["marqueur"]), None)
        fi = None
        if snap is not None and m is not None and snap[0] == m.name:
            fi = round(follow_intensity(m, snap[1]), 4)
        self.l2rows[-1].append(fi)
        if self.geo3 and fi is not None:
            from v2engine.condition import effective_rating
            from v2engine.defense import replacement_intensity
            from v2engine.movement import max_speed_mps
            self.l2rows[-1].append({"marqueur": m.name, "vitesse attaquant": round(snap[1].length(), 3),
                                    "vmax marqueur": round(max_speed_mps(effective_rating(m, "Pace")), 3),
                                    "course sans ballon": round(replacement_intensity(m, False), 4)})

    # ---------------------------------------------------------------- H-D47 : possession des pas S
    def _end_poss(self) -> None:
        q = self.poss
        if q is not None and q["S"]:
            self.poss_seq.append(q.get("seq"))
        super()._end_poss()

    # ---------------------------------------------------------------- H3 : rec enrichi
    def _close_rec(self) -> None:
        r = self.rec
        n = len(self.h3)
        super()._close_rec()
        if r is not None and len(self.h3) > n:
            self.h3[-1] += r.get("x", [None, None, None])[:3]
            if self.geo3 and len(r.get("x", [])) > 3:
                self.h3[-1].append(r["x"][3])

    def _watch(self, roles, players, ball, now_s) -> None:
        old_rec = self.rec
        n_s = len(self.s_rows)
        super()._watch(roles, players, ball, now_s)
        if self.poss is not None and "seq" not in self.poss:
            self.poss["seq"] = self.seq
            self.seq += 1
        for _ in range(len(self.s_rows) - n_s):
            self.s_seq.append(self.poss["seq"] if self.poss is not None else None)
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        by_name = {p.name: p for p in players}
        if self.rec is not None and self.rec is not old_rec and holder is not None:
            o = by_name.get(self.rec["opp"])
            if o is not None:
                self.rec["x"] = [round(self.rec["d0"] - stop_distance_m(o), 3),
                                 round(lb2.closing(o.velocity, o.position, holder.position), 3),
                                 role_of(roles, o.name)]
                if self.geo3:
                    a = roles.assignments.get(o.name)
                    self.rec["x"].append({"adversaire": o.name, "xy": (o.position.x, o.position.y),
                                          "v": (o.velocity.x, o.velocity.y), "receveur xy": (holder.position.x,
                                          holder.position.y), "distance d'arrêt": round(stop_distance_m(o), 3),
                                          "affectation": None if a is None else (a.role, a.mate)})
        self._watch_d46(roles, holder, by_name, now_s)

    # ---------------------------------------------------------------- H-D46
    def _watch_d46(self, roles, holder, by_name, now_s) -> None:
        if holder is None or holder.poste == "GK":
            self._close_d46()
            return
        pname = next((n for n, a in roles.assignments.items() if a.role == PRESSEUR and a.mate == holder.name), None)
        presser = by_name.get(pname) if pname else None
        if presser is None:
            self._close_d46()
            return
        key = (presser.name, holder.name)
        if self.d46 is not None and self.d46["key"] != key:
            self._close_d46()
        goal = own_goal(presser.team)
        d = presser.position.distance_to(holder.position)
        if self.d46 is None:
            if not d46_open(presser, holder, goal):
                return
            mates = [p for p in by_name.values() if p.team == presser.team and p.poste != "GK" and p.name != presser.name]
            self.d46 = {"key": key, "t": now_s, "team": holder.team, "d0": d,
                        "v0": lb.toward(holder.velocity, holder.position, goal),
                        "alone": not any(m.position.distance_to(holder.position) < SUPPORT_M for m in mates),
                        "past": False, "dmin": d, "hit": False, "app": [], "t_last": now_s,
                        "geo": [] if self.geo3 else None,
                        "mates": sorted(round(m.position.distance_to(holder.position), 2) for m in mates)[:2]}
        e = self.d46
        e["t_last"] = now_s
        e["dmin"] = min(e["dmin"], d)
        e["hit"] = e["hit"] or d <= TACKLE_RADIUS_M
        e["past"] = e["past"] or not base.behind(presser.position, holder.position, goal)
        if now_s - e["t"] <= ENGAGE_S + 1e-6:
            e["app"].append(lb2.closing(presser.velocity, presser.position, holder.position))
        if e["geo"] is not None:
            e["geo"].append([round(now_s - e["t"], 2), round(presser.position.x, 2), round(presser.position.y, 2),
                             round(presser.velocity.x, 2), round(presser.velocity.y, 2), round(holder.position.x, 2),
                             round(holder.position.y, 2), round(holder.velocity.x, 2), round(holder.velocity.y, 2),
                             goal.x, goal.y])

    def _close_d46(self) -> None:
        e = self.d46
        if e is not None:
            app = e["app"]
            self.d46_rows.append([round(e["t"], 2), e["team"], e["alone"], round(e["d0"], 3), round(e["v0"], 3),
                                  e["past"], round(e["dmin"], 3), e["hit"],
                                  round(sum(app) / len(app), 4) if app else None, round(e["t_last"] - e["t"], 2)]
                                 + ([{"couple": e["key"], "coéquipiers au porteur": e["mates"], "pas": e["geo"]}]
                                    if e["geo"] is not None else []))
        self.d46 = None


# colonnes d'une ligne H-D46 (après play : + tir dans les 10 s)
DT0, DTEAM, DALONE, DD0, DV0, DPAST, DMIN, DHIT, DAPP, DDUR, DSHOT = range(11)


def play(i: int, geo3: bool = False) -> dict:
    clubs = base.load_clubs(base.CLUBS_PATH, "Ligue 1")
    probe = Probe(geo3)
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
    probe._close_d46()
    probe._end_poss()
    shots = [(s.minute * 60.0, s.team) for s in trace.shots]
    # H3 au format du `L20b` (+ trois colonnes : écart à la distance d'arrêt, vitesse vers le receveur, rôle)
    by_player: dict[str, list] = {}
    for r in probe.h3:
        by_player.setdefault(r[1], []).append(r)
    h3, missing = [], 0
    for ev in trace.receptions:
        if not ev.intended or ev.poste == "GK":
            continue
        t = ev.minute * 60.0
        cand = [r for r in by_player.get(ev.player, []) if abs(r[0] - t) <= base.TOL_S]
        if not cand:
            missing += 1
            continue
        r = min(cand, key=lambda r: abs(r[0] - t))
        h3.append([ev.kind, ev.poste, r[2], r[3], r[4]] + list(r[5:]))
    # H2 au format du `L20b` et épisodes au format du `L20b2`
    h2_l20b = [r[:5] + [r[6], any(team == r[5] and 0.0 <= st - r[0] <= lb.SHOT_S for st, team in shots)]
               for r in probe.h2]
    h2 = []
    for r, x in zip(probe.h2, probe.extra):
        t0, team = r[0], r[5]
        shot = any(tm == team and 0.0 <= st - t0 <= lb.SHOT_S for st, tm in shots)
        box = any(tm == team and 0.0 <= bt - t0 <= lb2.BOX_S for bt, tm in probe.boxes)
        ids = [k for k, (rt, tm) in enumerate(probe.recs) if tm != team and 0.0 < rt - t0 <= lb2.M1_S + 1e-6]
        d0, v0, alone, alone_p, alone_gs, d1, t_hit, app, n_app, cens, goal_d, in_box0, vmax, _g = x
        h2.append(r[:5] + [r[6], shot, d0, v0, alone, alone_p, alone_gs, d1, t_hit, app, n_app, cens, goal_d,
                           in_box0, box, vmax, bool(ids), ids])
    # pas S au format du `L20b1` ; issue de la possession de chaque pas S
    events = sorted(trace.events, key=lambda e: e.minute)
    issues = [lb1.outcome(r, events) for r in probe.poss_rows]
    by_seq = dict(zip(probe.poss_seq, issues))
    s_issue = [by_seq.get(q) for q in probe.s_seq]
    d46 = [r[:10] + [any(tm == r[DTEAM] and 0.0 <= st - r[DT0] <= lb.SHOT_S for st, tm in shots)] + r[10:]
           for r in probe.d46_rows]
    return {"match": i, "empreinte": base.fingerprint(trace), "buts": [trace.home_goals, trace.away_goals],
            "l2rows": probe.l2rows, "rows": probe.l3rows, "h2 l20b": h2_l20b, "h2": h2, "h3": h3,
            "h3 non appariées": missing, "s": probe.s_rows, "s issue": s_issue, "issues": issues, "d46": d46,
            "pas presseur": probe.steps}


# ---------------------------------------------------------------- statistiques

def terciles(values: list[float], is_diff: bool):
    """Groupes de DEC-198 : terciles (ex aequo sur une borne au groupe du dessous) ; repli autour du point de masse."""
    v = sorted(values)
    if not v:
        return (lambda x: 0), ("vide",)
    q1, q2 = v[(len(v) - 1) // 3], v[(2 * (len(v) - 1)) // 3]

    def g(x):
        return 0 if x <= q1 else (1 if x <= q2 else 2)
    counts = [0, 0, 0]
    for x in v:
        counts[g(x)] += 1
    if q1 == q2 or 0 in counts:
        m = 0.0 if is_diff else q1

        def g2(x):
            return 0 if x < m else (1 if x == m else 2)
        return g2, ("repli", m)
    return g, ("terciles", q1, q2)


def std_contrast(items: list[tuple]):
    """items : (match, groupe A ?, case, valeur). Contraste A - B standardisé, poids des deux groupes réunis ;
    seules entrent les cases où les deux groupes ont au moins un cas. Retourne (estimation, part écartée, cases)."""
    cells: dict = {}
    for _m, a, c, y in items:
        t = cells.setdefault(c, [0, 0.0, 0, 0.0])
        if a:
            t[0] += 1
            t[1] += y
        else:
            t[2] += 1
            t[3] += y
    kept = {c: t for c, t in cells.items() if t[0] > 0 and t[2] > 0}
    tot = sum(t[0] + t[2] for t in cells.values())
    n = sum(t[0] + t[2] for t in kept.values())
    if n == 0:
        return math.nan, 1.0, kept
    est = sum((t[0] + t[2]) / n * (t[1] / t[0] - t[3] / t[2]) for t in kept.values())
    return est, 1.0 - n / tot if tot else 0.0, kept


def boot(items: list[tuple], stat, seed: int = BOOT_SEED, n: int = BOOT):
    """Intervalle à 95 % par grappes de match (stat appelée sur la liste d'items rééchantillonnée)."""
    by_m: dict = {}
    for it in items:
        by_m.setdefault(it[0], []).append(it)
    ms = sorted(by_m)
    rng = random.Random(seed)
    vals = []
    for _ in range(n):
        pick = [m for m in (rng.choice(ms) for _ in ms)]
        sample = [it for m in pick for it in by_m[m]]
        v = stat(sample)
        if not math.isnan(v):
            vals.append(v)
    vals.sort()
    if not vals:
        return math.nan, math.nan
    return vals[int(0.025 * (len(vals) - 1))], vals[int(0.975 * (len(vals) - 1))]


def share_ci(items: list[tuple]):
    """items : (match, 0/1). Part et intervalle par grappes."""
    def st(s):
        return sum(y for _m, y in s) / len(s) if s else math.nan
    lo, hi = boot(items, st)
    return st(items), lo, hi


def rule_d45(ci: dict) -> tuple[str, str | None]:
    """ci : classe -> (part, bas, haut). Règle écrite au contrat (DEC-216)."""
    for c in CAUSES:
        if ci[c][1] > HALF:
            return "positive", c
    if ci["C5b"][1] > HALF:
        return "négative", "C5b"
    if ci["C2+C4"][1] > HALF:
        return "ambiguë", "C2+C4"
    return "négative", None


def rule_d46(lo: float, hi: float, n_alone: int) -> str:
    if n_alone < MIN_ALONE:
        return "ambiguë"
    return "positive" if lo > 0.0 else "négative"


def rule_d47(lo: float, hi: float, min_cell: int) -> str:
    if min_cell < MIN_STRATUM:
        return "ambiguë"
    return "positive" if hi < 0.0 else "négative"


def rule_h3(lo: float, hi: float, min_dos_stratum: int) -> str:
    if min_dos_stratum < MIN_STRATUM:
        return "ambiguë"
    return "défaut" if hi < 0.0 else "sélection"


def _pct(x):
    return f"{100 * x:.1f} %"


def _pts(e, lo, hi):
    return f"{100 * e:+.1f} [{100 * lo:+.1f} ; {100 * hi:+.1f}] points"


def analyse(res: list, prints=print) -> dict:
    out = {}
    nm = len(res)
    # ---------------- H-D45
    items = []
    for m in res:
        for r in m["l2rows"]:
            if r[1] - r[2] > GAP_M:
                items.append((m["match"], c5_split(r[6], r[18])))
    ci = {}
    for c in D45_CLASSES:
        ci[c] = share_ci([(mm, int(k == c)) for mm, k in items])
    ci["C2+C4"] = share_ci([(mm, int(k in ("C2", "C4"))) for mm, k in items])
    v45 = rule_d45(ci)
    out["D45"] = {"n": len(items), "classes": ci, "verdict": v45}
    prints(f"\nH-D45 : {len(items)} départs avec écart > 2 m ({len(items) / max(1, nm):.1f} par match)")
    for c in D45_CLASSES + ("C2+C4",):
        e, lo, hi = ci[c]
        prints(f"   {c:8s} {_pct(e)} [{_pct(lo)} ; {_pct(hi)}]")
    prints(f"   verdict : {v45[0]} ({v45[1]})")
    # ---------------- H-D46
    rows = [(m["match"], r) for m in res for r in m["d46"]]
    gd, bd = terciles([r[DD0] for _m, r in rows], False)
    gv, bv = terciles([r[DV0] for _m, r in rows], False)
    it46 = [(mm, r[DALONE], (gd(r[DD0]), gv(r[DV0])), float(r[DPAST])) for mm, r in rows]
    e46, ex46, kept46 = std_contrast(it46)
    lo46, hi46 = boot(it46, lambda s: std_contrast(s)[0])
    n_alone = sum(t[0] for t in kept46.values())
    v46 = rule_d46(lo46, hi46, n_alone)
    out["D46"] = {"n": len(rows), "seuls retenus": n_alone, "est": (e46, lo46, hi46), "verdict": v46,
                  "bornes": (bd, bv), "écartés": ex46}
    al = [r for _m, r in rows if r[DALONE]]
    so = [r for _m, r in rows if not r[DALONE]]
    prints(f"\nH-D46 : {len(rows)} épisodes ]5 ; 10] m ({len(al)} seuls, {len(so)} soutenus) ; strates d0 {bd}, "
           f"v0 {bv} ; écartés {_pct(ex46)} ; seuls retenus {n_alone}")
    prints(f"   dépassé brut : seul {_pct(sum(r[DPAST] for r in al) / max(1, len(al)))}, "
           f"soutenu {_pct(sum(r[DPAST] for r in so) / max(1, len(so)))}")
    prints(f"   contraste standardisé seul − soutenu : {_pts(e46, lo46, hi46)} ; verdict : {v46}")
    for lab, g in (("seul", al), ("soutenu", so)):
        apps = sorted(r[DAPP] for r in g if r[DAPP] is not None)
        mins = sorted(r[DMIN] for r in g)
        durs = sorted(r[DDUR] for r in g)
        med = (lambda v: v[len(v) // 2] if v else math.nan)
        prints(f"   information {lab} : rapprochement 1re seconde (médiane) {med(apps):.2f} m/s ; distance minimale "
               f"{med(mins):.2f} m ; à portée de tacle {_pct(sum(r[DHIT] for r in g) / max(1, len(g)))} ; durée "
               f"{med(durs):.1f} s ; tir dans les 10 s {_pct(sum(r[DSHOT] for r in g) / max(1, len(g)))}")
    # ---------------- H-D47
    s_items, l_items = [], []
    for m in res:
        for r, iss in zip(m["s"], m["s issue"]):
            if not r[0]:
                continue
            a = r[4] == "fermé"
            c = (bool(r[6]), r[7])
            s_items.append((m["match"], a, c, float(r[5])))
            l_items.append((m["match"], a, c, float(iss == "perte")))
    e47, ex47, kept47 = std_contrast(s_items)
    lo47, hi47 = boot(s_items, lambda s: std_contrast(s)[0])
    el, _x, _k = std_contrast(l_items)
    lol, hil = boot(l_items, lambda s: std_contrast(s)[0])
    min_cell = min((min(t[0], t[2]) for t in kept47.values()), default=0)
    v47 = rule_d47(lo47, hi47, min_cell)
    out["D47"] = {"n": len(s_items), "est": (e47, lo47, hi47), "pertes": (el, lol, hil), "verdict": v47,
                  "plus petite case": min_cell, "écartés": ex47}
    nf = sum(1 for it in s_items if it[1])
    prints(f"\nH-D47 : {len(s_items)} pas S ({nf} « fermé » en position réelle, {len(s_items) - nf} « libre ») ; "
           f"écartés {_pct(ex47)} ; plus petite case retenue {min_cell} pas")
    prints(f"   progression (S2) fermé − libre, standardisée : {_pts(e47, lo47, hi47)} ; verdict : {v47}")
    prints(f"   pertes fermé − libre, standardisées : {_pts(el, lol, hil)}")
    # ---------------- H3
    rows3 = [(m["match"], r) for m in res for r in m["h3"]
             if r[0] in ("dos au jeu", "de face") and 2.0 <= r[2] <= 8.0 and r[4] is not None and r[5] is not None]
    gg, bg = terciles([r[5] for _m, r in rows3], True)
    gw, bw = terciles([r[6] for _m, r in rows3], True)
    it3 = [(mm, r[0] == "dos au jeu", (gg(r[5]), gw(r[6]), r[7]), r[4]) for mm, r in rows3]
    raw = std_contrast([(mm, a, 0, y) for mm, a, _c, y in it3])[0]
    rlo, rhi = boot([(mm, a, 0, y) for mm, a, _c, y in it3], lambda s: std_contrast(s)[0])
    e3, ex3, _k3 = std_contrast(it3)
    lo3, hi3 = boot(it3, lambda s: std_contrast(s)[0])
    dos = [it for it in it3 if it[1]]
    marg = []
    for k in range(3):
        for val in sorted({it[2][k] for it in it3}, key=str):
            marg.append(sum(1 for it in dos if it[2][k] == val))
    v3 = rule_h3(lo3, hi3, min(marg) if marg else 0)
    out["H3"] = {"n": len(it3), "dos": len(dos), "brut": (raw, rlo, rhi), "est": (e3, lo3, hi3), "verdict": v3,
                 "strates dos": marg, "bornes": (bg, bw), "écartés": ex3}
    prints(f"\nH3 : {len(it3)} réceptions entre 2 et 8 m ({len(dos)} dos au jeu) ; écart à la distance d'arrêt {bg}, "
           f"vitesse {bw} ; réceptions dos au jeu par strate {marg} ; écartées {_pct(ex3)}")
    prints(f"   rapprochement / vmax dos − face : brut {raw:+.3f} [{rlo:+.3f} ; {rhi:+.3f}], standardisé "
           f"{e3:+.3f} [{lo3:+.3f} ; {hi3:+.3f}] ; verdict : {v3}")
    for role in (PRESSEUR, MARQUAGE, "autre"):
        sub = [it for it in it3 if it[2][2] == role]
        nd = sum(1 for it in sub if it[1])
        prints(f"   information rôle {role} : {len(sub)} réceptions, dont {nd} dos au jeu")
    # ---------------- H4 (information)
    import l20a3_sonde_conduite as l3
    h4 = [(m["match"], r) for m in res for r in m["rows"] if l3.held(r) and r[4] and l3.received(r) and len(r) > 17]
    if h4:
        e4, lo4, hi4 = share_ci([(mm, int(r[15])) for mm, r in h4])
        prints(f"\nH4 (information, population du L20b) : {len(h4)} cas ; ancien marqueur presseur au dernier pas "
               f"{_pct(e4)} [{_pct(lo4)} ; {_pct(hi4)}]")
    return out


# ---------------------------------------------------------------- vérification à la main

def cases(path: str, k: int = 10) -> None:
    """Tire k cas par catégorie nouvelle (graine fixe 20261221) et recalcule chaque grandeur depuis la géométrie brute,
    sans passer par les fonctions de la sonde (DEC-185, point 1)."""
    with open(path, encoding="utf-8") as fh:
        res = json.load(fh)
    rng = random.Random(20261221)
    bad = 0
    # H-D45 : follow_intensity = min(1, max(course sans ballon, vitesse attaquant / vmax + 0,10))
    rows = [r for m in res for r in m["l2rows"] if len(r) > 19 and r[1] - r[2] > GAP_M and r[6] == "C5"]
    for lab, sel in (("C5a", lambda r: r[18] < 1.0), ("C5b", lambda r: r[18] >= 1.0)):
        sub = [r for r in rows if sel(r)]
        print(f"H-D45 {lab} : {len(sub)} cas dans le fichier")
        for r in rng.sample(sub, min(k, len(sub))):
            g = r[19]
            fi = min(1.0, max(g["course sans ballon"], g["vitesse attaquant"] / g["vmax marqueur"] + 0.10))
            ok = abs(fi - r[18]) < 1e-3 and (fi < 1.0) == (lab == "C5a")
            bad += not ok
            print(f"   {g['marqueur']} : écart {r[1] - r[2]:.2f} m, attaquant {g['vitesse attaquant']:.2f} m/s, vmax "
                  f"{g['vmax marqueur']:.2f}, sans ballon {g['course sans ballon']:.3f} -> {fi:.4f} (sonde {r[18]}) "
                  f"{'OK' if ok else 'ÉCART'}")
    # H-D46 : ouverture ]5 ; 10] m, porteur vers le but >= 3 m/s, presseur côté but ; dépassé = projection <= 0
    eps = [r for m in res for r in m["d46"] if len(r) > 11]
    for lab, sel in (("seul dépassé", lambda r: r[DALONE] and r[DPAST]), ("seul non dépassé", lambda r: r[DALONE] and not r[DPAST]),
                     ("soutenu dépassé", lambda r: not r[DALONE] and r[DPAST]),
                     ("soutenu non dépassé", lambda r: not r[DALONE] and not r[DPAST])):
        sub = [r for r in eps if sel(r)]
        print(f"H-D46 {lab} : {len(sub)} épisodes dans le fichier")
        for r in rng.sample(sub, min(k // 2 if k > 4 else k, len(sub))):
            g = r[11]
            t, px, py, pvx, pvy, hx, hy, hvx, hvy, gx, gy = g["pas"][0]
            d0 = math.hypot(px - hx, py - hy)
            ux, uy = gx - hx, gy - hy
            n = math.hypot(ux, uy)
            v0 = (hvx * ux + hvy * uy) / n
            side = (px - hx) * ux + (py - hy) * uy > 0.0
            past = any((s[1] - s[5]) * (s[9] - s[5]) + (s[2] - s[6]) * (s[10] - s[6]) <= 0.0 for s in g["pas"])
            alone = not g["coéquipiers au porteur"] or g["coéquipiers au porteur"][0] >= SUPPORT_M
            ok = (NEAR_M < d0 <= FAR_M and v0 >= RUN_MPS and side and past == r[DPAST] and alone == r[DALONE]
                  and abs(d0 - r[DD0]) < 0.02)
            bad += not ok
            print(f"   {g['couple'][0]} sur {g['couple'][1]} : d0 {d0:.2f} m, v0 {v0:.2f} m/s, côté but {side}, "
                  f"coéquipier le plus proche {g['coéquipiers au porteur'][:1]}, {len(g['pas'])} pas, dépassé {past} "
                  f"{'OK' if ok else 'ÉCART'}")
    # H-D47 : position réelle du presseur, recalcul déjà validé au L20b1 (même fonction classify) : décompte seulement
    s = [r for m in res for r in m["s"] if r[0] and len(r) > 11]
    for lab in ("fermé", "côté", "derrière"):
        sub = [r for r in s if r[4] == lab]
        print(f"H-D47 position réelle « {lab} » : {len(sub)} pas S dans le fichier")
        for r in rng.sample(sub, min(k if lab == "fermé" else k // 2, len(sub))):
            g = r[11]
            hx, hy = g["porteur xy"]
            cx, cy = g["conduite"]
            px, py = g["presseur xy"]
            sx, sy, qx, qy = cx - hx, cy - hy, px - hx, py - hy
            n = math.hypot(sx, sy)
            t = (qx * sx + qy * sy) / n
            perp = abs(sx * qy - sy * qx) / n
            c = "derrière" if t <= 0.0 else ("fermé" if t <= n + 1e-9 and perp <= TACKLE_RADIUS_M else "côté")
            ok = c == lab
            bad += not ok
            print(f"   {g['porteur']} : projection {t:.2f} m sur {n:.2f}, écart au chemin {perp:.2f} m -> {c} "
                  f"(progresse {r[5]}) {'OK' if ok else 'ÉCART'}")
    # H3 : écart à la distance d'arrêt, vitesse vers le receveur, rôle
    h3 = [r for m in res for r in m["h3"] if len(r) > 8 and r[0] in ("dos au jeu", "de face") and 2.0 <= r[2] <= 8.0]
    for role in (PRESSEUR, MARQUAGE, "autre"):
        sub = [r for r in h3 if r[7] == role]
        print(f"H3 rôle {role} : {len(sub)} réceptions dans le fichier")
        dos = [r for r in sub if r[0] == "dos au jeu"]
        face = [r for r in sub if r[0] != "dos au jeu"]
        for r in rng.sample(dos, min(2, len(dos))) + rng.sample(face, min(2, len(face))):
            g = r[8]
            ox, oy = g["xy"]
            hx, hy = g["receveur xy"]
            d0 = math.hypot(ox - hx, oy - hy)
            vin = (g["v"][0] * (hx - ox) + g["v"][1] * (hy - oy)) / d0
            aff = g["affectation"]
            role2 = aff[0] if aff and aff[0] in (PRESSEUR, MARQUAGE) else "autre"
            ok = abs(d0 - g["distance d'arrêt"] - r[5]) < 0.01 and abs(vin - r[6]) < 0.01 and role2 == r[7]
            bad += not ok
            print(f"   {r[0]}, {g['adversaire']} à {d0:.2f} m (arrêt {g['distance d\'arrêt']:.2f}) : écart "
                  f"{d0 - g['distance d\'arrêt']:.2f}, vitesse vers le receveur {vin:.2f} m/s, affectation {aff} "
                  f"{'OK' if ok else 'ÉCART'}")
    print(f"vérification à la main : {'aucun écart' if bad == 0 else str(bad) + ' écart(s)'}")


# ---------------------------------------------------------------- autotests

def autotest() -> None:
    assert c5_split("C5", 0.6) == "C5a" and c5_split("C5", 1.0) == "C5b" and c5_split("C5", None) == "indéfini"
    assert c5_split("C2", 0.4) == "C2"
    from v2engine.geometry import Vec2

    class P:
        def __init__(self, x, y, vx=0.0, vy=0.0):
            self.position, self.velocity = Vec2(x, y), Vec2(vx, vy)
    goal = Vec2(0.0, 34.0)
    # porteur lancé vers le but (x décroissant), presseur côté but à 7 m : ouvre ; à 4 m ou 11 m : non ; derrière : non
    h = P(40.0, 34.0, -4.0)
    assert d46_open(P(33.0, 34.0), h, goal)
    assert not d46_open(P(36.0, 34.0), h, goal) and not d46_open(P(29.0, 34.0), h, goal)
    assert not d46_open(P(47.0, 34.0), h, goal)
    assert not d46_open(P(33.0, 34.0), P(40.0, 34.0, -2.0), goal)   # porteur trop lent
    # terciles et repli (DEC-198)
    g, b = terciles([1, 2, 3, 4, 5, 6], False)
    assert b[0] == "terciles" and [g(x) for x in (1, 2, 3, 4, 5, 6)] == [0, 0, 1, 1, 2, 2]
    g, b = terciles([0, 0, 0, 0, 1, -1], True)
    assert b[0] == "repli" and g(-1) == 0 and g(0) == 1 and g(1) == 2
    # contraste standardisé : poids réunis, case à un seul groupe écartée
    it = [(0, True, "a", 1.0), (0, False, "a", 0.0), (1, True, "b", 1.0), (1, True, "c", 1.0), (1, False, "c", 1.0)]
    e, ex, kept = std_contrast(it)
    assert abs(e - 0.5) < 1e-9 and abs(ex - 0.2) < 1e-9 and set(kept) == {"a", "c"}
    # règles
    base_ci = {c: (0.1, 0.05, 0.15) for c in D45_CLASSES + ("C2+C4",)}
    assert rule_d45({**base_ci, "C4": (0.6, 0.55, 0.65)}) == ("positive", "C4")
    assert rule_d45({**base_ci, "C5b": (0.6, 0.55, 0.65)}) == ("négative", "C5b")
    assert rule_d45({**base_ci, "C2+C4": (0.6, 0.55, 0.65)}) == ("ambiguë", "C2+C4")
    assert rule_d45({**base_ci, "C4": (0.5, 0.45, 0.55)}) == ("négative", None)
    assert rule_d46(0.01, 0.05, 1500) == "positive" and rule_d46(-0.01, 0.05, 1500) == "négative"
    assert rule_d46(0.01, 0.05, 999) == "ambiguë"
    assert rule_d47(-0.05, -0.01, 150) == "positive" and rule_d47(-0.05, 0.01, 150) == "négative"
    assert rule_d47(-0.05, -0.01, 99) == "ambiguë"
    assert rule_h3(-0.05, -0.01, 150) == "défaut" and rule_h3(-0.05, 0.01, 150) == "sélection"
    assert rule_h3(-0.05, -0.01, 50) == "ambiguë"
    print("autotest L20b3 : 21 contrôles verts")


def main(argv) -> None:
    pa = argparse.ArgumentParser()
    pa.add_argument("matchs", type=int, nargs="?", default=2)
    pa.add_argument("--debut", type=int, default=0)
    pa.add_argument("--processus", type=int, default=1)
    pa.add_argument("--json")
    pa.add_argument("--empreintes")
    pa.add_argument("--autotest", action="store_true")
    pa.add_argument("--analyse", nargs="+")
    pa.add_argument("--geo", action="store_true")
    pa.add_argument("--cas")
    a = pa.parse_args(argv)
    if a.cas:
        cases(a.cas)
        return
    if a.analyse:
        res = []
        for p in a.analyse:
            with open(p, encoding="utf-8") as fh:
                res += json.load(fh)
        analyse(res)
        return
    autotest()
    lb2.autotest()
    lb1.autotest()
    lb.autotest()
    if a.autotest:
        return
    t0 = time.perf_counter()
    idx = list(range(a.debut, a.debut + a.matchs))
    w = max(1, min(a.processus, a.matchs))
    if w == 1:
        res = [play(i, a.geo) for i in idx]
    else:
        with ProcessPoolExecutor(w) as pool:
            res = list(pool.map(play, idx, [a.geo] * len(idx)))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as fh:
            json.dump(res, fh, ensure_ascii=False)
    if a.empreintes:
        with open(a.empreintes, encoding="utf-8") as fh:
            d = json.load(fh)
        ref = {m["match"]: m["empreinte"] for m in (d["matchs"] if isinstance(d, dict) else d)}
        print(f"empreintes identiques à {os.path.basename(a.empreintes)} : "
              f"{sum(1 for m in res if ref.get(m['match']) == m['empreinte'])} / {len(res)}")
    analyse(res)
    print(f"durée : {(time.perf_counter() - t0) / 60.0:.1f} min")


if __name__ == "__main__":
    main(sys.argv[1:])
