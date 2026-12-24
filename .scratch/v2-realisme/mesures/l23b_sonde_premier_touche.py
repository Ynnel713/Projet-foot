r"""Sonde du `L23b` (étape 1, mesure seule) : un ballon libre au sol atteint presque ensemble par deux adversaires
revient-il d'office au premier qui le touche (« premier touché, premier servi »), sans dépendre de l'avance, de
l'élan ni de la force de l'adversaire ? Protocole de Fred, niveau 1 (DEC-196), écrit au ticket avant la série.

Lecture seule, aucun tirage ajouté : enveloppes de `match._step_loose_ball` (état au début du pas) et de
`match.attempt_control` (résultat de l'original rendu tel quel) ; observateur du match pour les issues ; fonctions pures
seulement (`arrival_time_s`, `reaction_delay_s`, `reception_delay_s`, `effective_rating`).

Définitions (DEC-196) :
- épisode : première touche au sol (ballon ni en l'air ni rebondissant au début du pas : `z == 0` et `vz == 0`) d'un
  ballon libre en jeu (`_step_loose_ball`, contrôle tenté : `attempt_control`), sans tir en vol ; A joueur de champ ;
  population du verdict : A n'est pas le receveur désigné (`ball.receiver` au début du pas) ; receveurs rapportés à part ;
- B : adversaire de champ non écarté (hors-jeu écarté, `control_ban_until_s`, `unsettled_until_s`) au plus petit temps
  d'atteinte t_B = `arrival_time_s` jusqu'au point situé à R de la position du ballon (0 s'il est déjà à R ou moins)
  + `reaction_delay_s(B)` ; R = `TACKLE_RADIUS_M` (primaire ; D-43 référencée, non modifiée), sensibilité
  R = `CONTROL_RADIUS_M` (verdict identique exigé) ;
- T_A : délai de réception de A (contrôle réussi : `ball.next_decision_s - t0` ; raté : `reception_delay_s(A,
  adversaires)` à t0, sans tirage) ; disputé (D) si t_B <= T_A, sinon non disputé (N) ;
- issue (horizon événement) : contrôle réussi : état au tick de la première décision de A, ou au premier changement
  avant ; raté : premier porteur suivant ou arrêt ; issues A (équipe de A), B (équipe de B), libre, arrêt ; « contré » :
  un adversaire a touché le ballon sans le contrôler avant la résolution ; sensibilité : porteur à t0 + 2 s ;
- covariables à t0 : Strength de A et de B, Aggression de B, élan (vitesse vers le ballon) de A et de B, off_balance de
  A et de B, First Touch et Composure de A, t_B (deux références), T_A.

Usage (PC) :
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l23b_sonde_premier_touche.py 100 --processus 18 --json f.json \
      --empreintes .scratch\v2-realisme\mesures\L20a3-sonde-100.json
  analyse seule : ... --analyse f.json [--empreintes ...] ; autotest : ... --autotest ; essai avec traces : --geo"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
sys.path.insert(1, os.path.abspath(os.path.join(HERE, "..", "..", "..", "src")))

import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul numérique, L159)

import argparse  # noqa: E402
import json  # noqa: E402
import random  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.anticipation import reaction_delay_s  # noqa: E402
from v2engine.condition import effective_rating  # noqa: E402
from v2engine.defense import arrival_time_s  # noqa: E402
from v2engine.geometry import Vec2  # noqa: E402
from v2engine.match import CONTROL_RADIUS_M, TACKLE_RADIUS_M  # noqa: E402
from v2engine.possession import _SUCCESS, control_probability, reception_delay_s  # noqa: E402
from v2engine.trace import CONTROLE_RATE, TACLE_CONTRE, TOUCHE_LONGUE  # noqa: E402

REFS = (("tacle", TACKLE_RADIUS_M), ("contact", CONTROL_RADIUS_M))
HORIZON_S = 2.0  # sensibilité seulement (jamais lue pour le verdict)
# colonnes d'un épisode
COLS = ["t0", "receveur", "reussi", "tB_tacle", "tB_contact", "TA", "str_A", "str_B", "agg_B", "elan_A", "elan_B",
        "ob_A", "ob_B", "ft_A", "comp_A", "issue", "canal", "contre", "issue_2s", "B", "A", "x", "y", "p_A"]


def toward(p, point: Vec2) -> float:
    """Vitesse de `p` vers `point` (élan) ; au point même : sa vitesse."""
    d = point - p.position
    if d.length() < 1e-9:
        return p.velocity.length()
    u = d.normalized()
    return p.velocity.x * u.x + p.velocity.y * u.y


def reach_time_s(p, ball_at: Vec2, radius: float) -> float:
    """t_B : loi d'atteinte DEC-188 (`arrival_time_s` jusqu'au point à `radius` du ballon, 0 s'il y est déjà)
    + `reaction_delay_s`."""
    d = p.position.distance_to(ball_at)
    if d <= radius:
        arrive = 0.0
    else:
        point = ball_at + (p.position - ball_at).normalized() * radius
        arrive = arrival_time_s(p, point)
    return arrive + reaction_delay_s(p)


def excluded(p, ball, now_s: float) -> bool:
    return (now_s < ball.offside_out_until.get(p.name, 0.0) or now_s < ball.control_ban_until_s.get(p.name, 0.0)
            or now_s < ball.unsettled_until_s.get(p.name, 0.0))


def pick_b(a, players, ball, now_s: float, radius: float):
    """(B, t_B) : adversaire de champ non écarté au plus petit temps d'atteinte (à égalité, par nom)."""
    best = None
    for p in players:
        if p.team == a.team or p.poste == "GK" or excluded(p, ball, now_s):
            continue
        t = reach_time_s(p, ball.position, radius)
        if best is None or (t, p.name) < (best[1], best[0].name):
            best = (p, t)
    return best


class Probe:
    def __init__(self, geo: bool = False) -> None:
        self.rows: list[list] = []
        self.open: list[dict] = []
        self.ctx = None  # (ball, players, now_s, receveur, au sol) du pas de ballon libre en cours
        self.calls = {"tentatives": 0, "ratées": 0, "tentatives au sol": 0, "ratées au sol": 0}
        self.trace = None
        self.geo = geo
        self.traces: list[dict] = []

    # --- enveloppes ---
    def step_loose(self, real):
        probe = self

        def wrapped(ball, dt, players, now_s, *args, **kwargs):
            ground = ball.z == 0.0 and ball.vz == 0.0 and ball.shot_flight is None
            probe.ctx = (ball, players, now_s, ball.receiver, ground)
            try:
                return real(ball, dt, players, now_s, *args, **kwargs)
            finally:
                probe.ctx = None
        return wrapped

    def attempt(self, real):
        probe = self

        def wrapped(player, ball_velocity=Vec2(0.0, 0.0), opponents=()):
            ctx = probe.ctx
            pre = probe.before(player, opponents, ball_velocity) if ctx is not None else None
            ok = real(player, ball_velocity, opponents)
            if ctx is not None:
                probe.after(player, ok, pre)
            return ok
        return wrapped

    # --- épisodes ---
    def before(self, a, opponents, ball_velocity=Vec2(0.0, 0.0)):
        ball, players, now_s, receiver, ground = self.ctx
        self.calls["tentatives"] += 1
        self.calls["tentatives au sol"] += ground
        if not ground or a.poste == "GK":
            return None
        picks = {name: pick_b(a, players, ball, now_s, r) for name, r in REFS}
        if picks["tacle"] is None:
            return None
        b, tb = picks["tacle"]
        tb_c = picks["contact"][1] if picks["contact"] is not None else None
        return {"t0": now_s, "A": a.name, "teamA": a.team, "teamB": b.team, "B": b.name, "receveur": receiver == a.name,
                "tB": tb, "tB_c": tb_c, "TA_fail": reception_delay_s(a, list(opponents)),
                "str_A": effective_rating(a, "Strength"), "str_B": effective_rating(b, "Strength"),
                "agg_B": effective_rating(b, "Aggression"), "elan_A": toward(a, ball.position),
                "elan_B": toward(b, ball.position), "ob_A": a.off_balance, "ob_B": b.off_balance,
                "ft_A": effective_rating(a, "First Touch"), "comp_A": effective_rating(a, "Composure"),
                "x": ball.position.x, "y": ball.position.y, "touche_B": False, "issue_2s": None,
                "p_A": control_probability(a, ball_velocity, opponents),  # contrôle positif (DEC-197), sans tirage
                "geo": ([(p.name, p.team, round(p.position.x, 2), round(p.position.y, 2), round(p.velocity.x, 2),
                          round(p.velocity.y, 2)) for p in players if p.position.distance_to(ball.position) < 12.0]
                        if self.geo else None)}

    def after(self, a, ok: bool, pre) -> None:
        ground = self.ctx[4]
        if not ok:
            self.calls["ratées"] += 1
            self.calls["ratées au sol"] += ground
            for ep in self.open:  # un adversaire de A touche le ballon sans le contrôler : « contré »
                if a.team == ep["teamB"] and ep.get("issue") is None:
                    ep["touche_B"] = True
        if pre is None:
            return
        if ok:
            pre["dec"] = None  # lu au premier tick d'observation (`ball.next_decision_s`)
        pre["ok"] = ok
        pre["TA"] = None if ok else pre["TA_fail"]
        self.open.append(pre)

    def observe(self, now_s: float, players, ball, scoring) -> None:
        team_of = {p.name: p.team for p in players}
        fouls = len(self.trace.fouls) if self.trace is not None else 0
        still = []
        for ep in self.open:
            if ep.get("fouls0") is None:
                ep["fouls0"] = fouls
                ep["ev0"] = len(self.trace.events) if self.trace is not None else 0
                if ep["ok"]:
                    if ball.holder == ep["A"]:
                        ep["dec"] = ball.next_decision_s
                        ep["TA"] = max(0.0, ball.next_decision_s - ep["t0"])
                    else:  # le contrôle réussi n'a pas tenu le tick (cas imprévu) : rapporté à part
                        ep["TA"] = reception_delay_s(next(p for p in players if p.name == ep["A"]),
                                                     [p for p in players if p.team != ep["teamA"]])
                        ep["dec"] = ep["t0"] + ep["TA"]
            if ep["issue_2s"] is None and now_s >= ep["t0"] + HORIZON_S - 1e-9:
                ep["issue_2s"] = self.state(ep, ball, team_of)
            if ep.get("issue") is None:
                self.resolve(ep, now_s, ball, team_of, fouls)
            if ep.get("issue") is None or ep["issue_2s"] is None:
                still.append(ep)
            else:
                self.close(ep)
        self.open = still

    def state(self, ep, ball, team_of) -> str:
        if ball.restart is not None:
            return "arrêt"
        if ball.holder is None:
            return "libre"
        return "A" if team_of.get(ball.holder) == ep["teamA"] else "B"

    def resolve(self, ep, now_s, ball, team_of, fouls) -> None:
        foul_b = foul_a = False
        if fouls > ep["fouls0"] and self.trace is not None:
            for f in self.trace.fouls[ep["fouls0"]:]:
                foul_b |= f.team == ep["teamB"]
                foul_a |= f.team == ep["teamA"]
        if ep["ok"]:
            if ball.holder == ep["A"] and now_s < ep["dec"] - 1e-9:
                return  # A tient le ballon, avant sa décision
            s = self.state(ep, ball, team_of)
            if s == "arrêt":
                ep["issue"] = "arrêt"
                ep["canal"] = "faute de B" if foul_b else "faute de A" if foul_a else "arrêt (autre)"
            elif s == "B":
                ep["issue"], ep["canal"] = "B", "pris après le contrôle (tacle)"
            elif now_s >= ep["dec"] - 1e-9:  # A joue à sa décision (avantage compris après une faute de B)
                ep["issue"] = "A"
                ep["canal"] = "A joue à sa décision" + (" (faute de B, avantage)" if foul_b else "")
            else:  # ballon perdu avant sa décision : tacle contré (ballon contré) ou touche longue
                kinds = {e.kind for e in (self.trace.events[ep["ev0"]:] if self.trace is not None else ())
                         if getattr(e, "player", None) == ep["A"]}
                ep["issue"] = "libre"
                if TACLE_CONTRE in kinds:
                    ep["canal"], ep["touche_B"] = "tacle contré (ballon contré)", True
                elif TOUCHE_LONGUE in kinds:
                    ep["canal"] = "touche longue"
                else:
                    ep["canal"] = "ballon perdu avant sa décision (autre)"
        else:
            s = self.state(ep, ball, team_of)
            if s == "libre":
                return
            ep["issue"] = s
            ep["canal"] = {"A": "contrôle raté, repris par l'équipe de A", "B": "contrôle raté, pris par B"}.get(
                s, "faute de B" if foul_b else "faute de A" if foul_a else "arrêt (autre)")

    def close(self, ep) -> None:
        self.rows.append([round(ep["t0"], 2), ep["receveur"], ep["ok"], round(ep["tB"], 3),
                          None if ep["tB_c"] is None else round(ep["tB_c"], 3), round(ep["TA"], 3),
                          ep["str_A"], ep["str_B"], ep["agg_B"], round(ep["elan_A"], 2), round(ep["elan_B"], 2),
                          round(ep["ob_A"], 3), round(ep["ob_B"], 3), ep["ft_A"], ep["comp_A"], ep["issue"], ep["canal"],
                          ep["touche_B"], ep["issue_2s"], ep["B"], ep["A"], round(ep["x"], 1),
                          round(ep["y"], 1), round(ep["p_A"], 4)])
        if self.geo and ep["geo"] is not None:
            self.traces.append({"ligne": len(self.rows) - 1, "geo": ep["geo"]})


def play(i: int, geo: bool = False) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe(geo)
    real = (match._step_loose_ball, match.attempt_control)
    match._step_loose_ball, match.attempt_control = probe.step_loose(real[0]), probe.attempt(real[1])
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0, observer=probe.observe,
                                     on_start=lambda t: setattr(probe, "trace", t))
    finally:
        match._step_loose_ball, match.attempt_control = real
    rates = sum(1 for e in trace.events if getattr(e, "kind", None) == CONTROLE_RATE)
    out = {"match": i, "empreinte": fingerprint(trace), "rows": probe.rows, "appels": probe.calls,
           "evenements_controle_rate": rates, "ouverts_fin": len(probe.open)}
    if geo:
        out["traces"] = probe.traces
    return out


# --- analyse ---
# plafond de la chance de contrôle (`attributes._s_curve` à t = 1 : baseline + amplitude, borné à max_prob ; DEC-198)
P_CAP = min(_SUCCESS["max_prob"], _SUCCESS["baseline"] + _SUCCESS["amplitude"])
MASS_DEFAULT = {"Strength (A - B)": 0.0}  # point de masse déclaré d'avance pour une différence (DEC-198)


def _terciles(values):
    v = sorted(values)
    if len(v) < 3:
        return None
    return v[len(v) // 3], v[(2 * len(v)) // 3]


def grouping(var, values):
    """Groupes d'une variable (DEC-198), fixés sur les épisodes disputés de la série : contrôle positif en deux groupes
    (sous le plafond / au plafond) ; sinon terciles, un ex aequo sur une borne allant au groupe du bas (<= borne basse ;
    > borne haute pour le haut) ; terciles dégénérés (bornes égales ou groupe extrême vide) : trois groupes autour du
    point de masse (0 pour une différence, sinon la valeur commune des bornes)."""
    if var == PC:
        return ("cap", P_CAP)
    t = _terciles(values)
    if t is None:
        return None
    c0, c1 = t
    lo = sum(1 for x in values if x <= c0)
    hi = sum(1 for x in values if x > c1)
    if c0 == c1 or lo == 0 or hi == 0:
        return ("masse", MASS_DEFAULT.get(var, c0))
    return ("terciles", c0, c1)


def _bin(x, cuts) -> int:
    kind = cuts[0]
    if kind == "cap":
        return 2 if x >= cuts[1] - 1e-9 else 0
    if kind == "masse":
        return 0 if x < cuts[1] else 1 if x == cuts[1] else 2
    return 0 if x <= cuts[1] else 2 if x > cuts[2] else 1


VARS = {  # nom -> (valeur, sens : +1 si une valeur haute est favorable à B)
    "Strength (A - B)": (lambda r: r[6] - r[7], -1),
    "élan de B": (lambda r: r[10], +1),
    "avance (t_B)": (None, -1),  # t_B : une valeur basse est favorable à B
    "chance de contrôle de A (contrôle positif)": (lambda r: r[23], -1),
    "First Touch de A (secondaire)": (lambda r: r[13], -1),
    "Composure de A (secondaire)": (lambda r: r[14], -1),
}
PC = "chance de contrôle de A (contrôle positif)"


def _k(rows) -> tuple[int, int]:
    return sum(r[15] == "A" for r in rows), len(rows)


def tables(per_match, tb_idx, ta_idx, cuts_by_var) -> list[dict]:
    """Par match : var -> groupe (D, N) -> [gardés tercile bas, n bas, gardés tercile haut, n haut]."""
    out = []
    for m in per_match:
        t = {var: {"D": [0, 0, 0, 0], "N": [0, 0, 0, 0]} for var in cuts_by_var if cuts_by_var[var] is not None}
        for r in m:
            if r[tb_idx] is None:
                continue
            g = "D" if r[tb_idx] <= r[ta_idx] else "N"
            kept = r[15] == "A"
            for var, cells in t.items():
                fn = VARS[var][0] or (lambda row: row[tb_idx])
                b = _bin(fn(r), cuts_by_var[var])
                if b == 0:
                    cells[g][0] += kept
                    cells[g][1] += 1
                elif b == 2:
                    cells[g][2] += kept
                    cells[g][3] += 1
        out.append(t)
    return out


def contrast_from(tabs, var, group) -> float | None:
    """C_X(group) : K(tercile défavorable à B) - K(tercile favorable à B), sommes des tables données."""
    lo_k = lo_n = hi_k = hi_n = 0
    for t in tabs:
        c = t[var][group]
        lo_k, lo_n, hi_k, hi_n = lo_k + c[0], lo_n + c[1], hi_k + c[2], hi_n + c[3]
    if lo_n == 0 or hi_n == 0:
        return None
    k_lo, k_hi = lo_k / lo_n, hi_k / hi_n
    fav, unfav = (k_hi, k_lo) if VARS[var][1] > 0 else (k_lo, k_hi)
    return unfav - fav


def contrast(matches, tb_idx, ta_idx, var, cuts_by_var, group) -> float | None:
    return contrast_from(tables(matches, tb_idx, ta_idx, {var: cuts_by_var[var]}), var, group)


def analyse(results, prints=print) -> dict:
    per_match = [[r for r in m["rows"] if not r[1]] for m in results]  # population du verdict : hors receveur
    rec = sum(1 for m in results for r in m["rows"] if r[1])
    rows = [r for m in per_match for r in m]
    prints(f"matchs : {len(results)} ; épisodes au sol hors receveur : {len(rows)} ; receveurs désignés (à part) : {rec}")
    calls = {k: sum(m["appels"][k] for m in results) for k in results[0]["appels"]}
    prints(f"recoupement : tentatives de contrôle {calls['tentatives']}, ratées {calls['ratées']} ; événements "
           f"CONTROLE_RATE {sum(m['evenements_controle_rate'] for m in results)} ; au sol : {calls['tentatives au sol']}"
           f" tentatives, {calls['ratées au sol']} ratées ; épisodes ouverts en fin de match : "
           f"{sum(m['ouverts_fin'] for m in results)}")
    verdicts = {}
    for ref, tb_idx in (("tacle", 3), ("contact", 4)):
        d = [r for r in rows if r[tb_idx] is not None and r[tb_idx] <= r[5]]
        n = [r for r in rows if r[tb_idx] is not None and r[tb_idx] > r[5]]
        prints(f"\n== référence {ref} : disputés {len(d)} ({100 * len(d) / max(1, len(rows)):.1f} %), non disputés {len(n)}")
        for name, grp in (("disputés", d), ("non disputés", n)):
            if not grp:
                continue
            k = _k(grp)
            issues = {}
            for r in grp:
                issues[r[15]] = issues.get(r[15], 0) + 1
            prints(f"   {name} : K = {100 * k[0] / k[1]:.1f} % ; issues " +
                   ", ".join(f"{a} {100 * b / len(grp):.1f} %" for a, b in sorted(issues.items())) +
                   f" ; contrés {100 * sum(r[17] for r in grp) / len(grp):.1f} % ; contrôle réussi "
                   f"{100 * sum(r[2] for r in grp) / len(grp):.1f} %")
        if d:
            canals = {}
            for r in d:
                if r[15] != "A":
                    canals[r[16]] = canals.get(r[16], 0) + 1
            tot = max(1, sum(canals.values()))
            prints("   H3, canaux des issues non gardées (disputés) : " +
                   "; ".join(f"{c} {100 * v / tot:.1f} %" for c, v in sorted(canals.items(), key=lambda kv: -kv[1])))
        cuts = {}
        for var, (fn, _) in VARS.items():
            f = fn or (lambda r, i=tb_idx: r[i])
            cuts[var] = grouping(var, [f(r) for r in d]) if d else None
            if cuts[var] is not None:
                sizes = [0, 0, 0]
                for r in d:
                    sizes[_bin(f(r), cuts[var])] += 1
                prints(f"   groupes {var} : {cuts[var]} ; effectifs (bas, milieu, haut) {sizes}")
        rng = random.Random(20261220)
        point = {}
        boot = {}
        tabs = tables(per_match, tb_idx, 5, cuts)
        for var in VARS:
            if cuts[var] is None:
                continue
            cd = contrast_from(tabs, var, "D")
            cn = contrast_from(tabs, var, "N") if var != "avance (t_B)" else 0.0
            point[var] = (cd, cn)
            boot[var] = ([], [])
        for _ in range(2000):
            sample = [tabs[rng.randrange(len(tabs))] for _ in tabs]
            for var in boot:
                cd = contrast_from(sample, var, "D")
                cn = contrast_from(sample, var, "N") if var != "avance (t_B)" else 0.0
                if cd is not None and cn is not None:
                    boot[var][0].append(cd)
                    boot[var][1].append(cd - cn)

        def ci(v):
            v = sorted(v)
            return (v[int(0.025 * len(v))], v[int(0.975 * len(v)) - 1]) if v else (None, None)
        pc_ci = ci(boot[PC][0]) if PC in boot else (None, None)
        pc = point.get(PC, (None,))[0]
        prints(f"   contrôle positif C_PC(D) = {_pp(pc)} [{_pp(pc_ci[0])} ; {_pp(pc_ci[1])}]")
        for sec in ("First Touch de A (secondaire)", "Composure de A (secondaire)"):
            if sec in boot:
                sc = ci(boot[sec][0])
                prints(f"   {sec} : C(D) = {_pp(point[sec][0])} [{_pp(sc[0])} ; {_pp(sc[1])}] (hors règle)")
        status = {}
        for var in ("Strength (A - B)", "élan de B", "avance (t_B)"):
            if var not in boot:
                status[var] = "indéterminé"
                continue
            c_ci, did_ci = ci(boot[var][0]), ci(boot[var][1])
            cd, cn = point[var]
            # muette (DEC-197) : intervalle de DiD contenant 0, borne haute sous l'estimation de C_PC(D)
            mute = (did_ci[0] is not None and did_ci[0] <= 0.0 <= did_ci[1] and pc is not None
                    and did_ci[1] < pc)
            active = did_ci[0] is not None and did_ci[0] > 0.0
            status[var] = "muette" if mute else "active" if active else "indéterminée"
            placebo = "" if var == "avance (t_B)" else f" ; placebo C_X(N) = {_pp(cn)}"
            prints(f"   {var} : C_X(D) = {_pp(cd)} [{_pp(c_ci[0])} ; {_pp(c_ci[1])}] ; DiD = "
                   f"[{_pp(did_ci[0])} ; {_pp(did_ci[1])}]{placebo} -> {status[var]}")
        ft_ok = pc_ci[0] is not None and pc_ci[0] > 0.0  # instrument valide (DEC-197)
        if not ft_ok:
            prints("   contrôle positif non significatif : instrument en défaut (ambigu)")
        verdicts[ref] = (status, ft_ok)
    s_t, ok_t = verdicts["tacle"]
    s_c, ok_c = verdicts["contact"]
    if not (ok_t and ok_c) or s_t != s_c or "indéterminée" in s_t.values() or "indéterminé" in s_t.values():
        issue = "AMBIGU"
    elif any(v == "muette" for v in s_t.values()):
        issue = "POSITIF (défaut confirmé ; contrat limité aux variables muettes)"
    else:
        issue = "NÉGATIF (mesure seule, dette)"
    prints(f"\nverdict (règle DEC-196) : {issue}")
    return {"verdicts": {k: v[0] for k, v in verdicts.items()}, "issue": issue}


def _pp(x) -> str:
    return "—" if x is None else f"{100 * x:+.1f} pt"


def autotest() -> None:
    from v2engine.ball_state import BallState
    from v2engine.movement import PlayerState
    print("autotest :")

    def p(name, team, x, y, vx=0.0, poste="MC"):
        return PlayerState(name=name, team=team, poste=poste, position=Vec2(x, y), velocity=Vec2(vx, 0.0), pace=60,
                           acceleration=60, stamina=60, home_target=Vec2(x, y), attributes=None)
    ball = BallState(position=Vec2(50.0, 34.0), velocity=Vec2(0.0, 0.0))
    ball.position = Vec2(50.0, 34.0)
    a = p("A", "home", 49.6, 34.0)
    near = p("B1", "away", 51.0, 34.0)  # déjà à portée de tacle
    far = p("B2", "away", 60.0, 34.0)
    fast = p("B3", "away", 55.0, 34.0, vx=-6.0)  # lancé vers le ballon
    slow = p("B4", "away", 54.0, 34.0)  # un peu plus près, arrêté
    keeper = p("G", "away", 50.5, 34.5, poste="GK")
    checks = []
    b, t = pick_b(a, [a, near, far], ball, 0.0, TACKLE_RADIUS_M)
    checks.append(("B déjà à portée : choisi, t_B = délai de réaction", (b.name, round(t, 6)),
                   ("B1", round(reaction_delay_s(near), 6))))
    b, _ = pick_b(a, [a, far, fast, slow], ball, 0.0, TACKLE_RADIUS_M)
    checks.append(("B lancé à 5 m contre B arrêté à 4 m : le lancé arrive le premier", b.name, "B3"))
    ball.unsettled_until_s["B1"] = 1.0
    b, _ = pick_b(a, [a, near, far], ball, 0.0, TACKLE_RADIUS_M)
    checks.append(("B1 déséquilibré : écarté, B2 choisi", b.name, "B2"))
    ball.unsettled_until_s.clear()
    b, _ = pick_b(a, [a, keeper, far], ball, 0.0, TACKLE_RADIUS_M)
    checks.append(("gardien adverse jamais B", b.name, "B2"))
    checks.append(("élan : 6 m/s vers le ballon", round(toward(fast, ball.position), 6), 6.0))
    checks.append(("référence contact plus longue que tacle", reach_time_s(far, ball.position, CONTROL_RADIUS_M)
                   > reach_time_s(far, ball.position, TACKLE_RADIUS_M), True))
    # issue : contraste sur des lignes construites (Strength favorable à B => K plus bas)
    def row(sd, k, tb=0.1, ta=0.5):
        r = [0.0, False, True, tb, tb, ta, 50 + sd, 50, 50, 0, 0, 0, 0, 50, 50, k, "", False, k, "B", "A", 0, 0, 0.9]
        return r
    m = [[row(-20, "B"), row(-20, "B"), row(-20, "A"), row(0, "A"), row(0, "A"), row(20, "A"), row(20, "A"),
          row(20, "A")]]
    cuts = {"Strength (A - B)": grouping("Strength (A - B)", [r[6] - r[7] for r in m[0]])}
    c = contrast(m, 3, 5, "Strength (A - B)", cuts, "D")
    checks.append(("contraste Strength : 100 % (fort) - 33 % (faible) = + 66,7 pt", round(c, 3), round(1 - 1 / 3, 3)))
    nd = [[row(-20, "B", tb=1.0)]]
    checks.append(("t_B > T_A : non disputé (aucun disputé)", contrast(nd, 3, 5, "Strength (A - B)", cuts, "D"), None))
    checks.append(("groupes : point de masse (bornes égales) -> trois groupes autour de 0",
                   grouping("Strength (A - B)", [0, 0, 0, 0, 0, 0, -5, 5]), ("masse", 0.0)))
    checks.append(("groupes : masse, -5 / 0 / 5 dans bas / milieu / haut",
                   [_bin(x, ("masse", 0.0)) for x in (-5, 0, 5)], [0, 1, 2]))
    checks.append(("groupes : chance de contrôle au plafond -> groupe haut non vide",
                   [_bin(x, grouping(PC, [])) for x in (P_CAP, 0.9)], [2, 0]))
    checks.append(("groupes : terciles ordinaires, ex aequo sur une borne au groupe du dessous",
                   [_bin(x, grouping("élan de B", [1, 2, 3, 4, 5, 6])) for x in (3, 4, 5, 6)], [0, 1, 1, 2]))
    lone = control_probability(a, Vec2(0.0, 0.0), [far])
    pressed = control_probability(a, Vec2(0.0, 0.0), [p("B5", "away", 50.2, 34.0)])
    checks.append(("p_A : adversaire au contact < adversaire à 10 m (terciles extrêmes atteignables)", pressed < lone, True))
    a.off_balance = 0.5
    checks.append(("p_A : déséquilibré < stable", control_probability(a, Vec2(0.0, 0.0), [far]) < lone, True))
    a.off_balance = 0.0
    for label, got, want in checks:
        print(f"   {label} -> {'OK' if got == want else 'ÉCHEC'} ({got})")
        if got != want:
            raise SystemExit("autotest en échec")
    print("autotest vert")


def main(argv) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--empreintes")
    parser.add_argument("--analyse")
    parser.add_argument("--autotest", action="store_true")
    parser.add_argument("--geo", action="store_true")
    args = parser.parse_args(argv)
    if args.autotest:
        autotest()
        return
    if args.analyse:
        with open(args.analyse, encoding="utf-8") as f:
            results = json.load(f)["matchs"]
    else:
        started = time.perf_counter()
        indices = list(range(args.debut, args.debut + args.matchs))
        workers = max(1, min(args.processus, args.matchs))
        if workers == 1:
            results = [play(i, args.geo) for i in indices]
        else:
            with ProcessPoolExecutor(max_workers=workers) as pool:
                results = list(pool.map(play, indices, [args.geo] * len(indices)))
        print(f"durée : {(time.perf_counter() - started) / 60:.1f} min")
        if args.json:
            with open(args.json, "w", encoding="utf-8") as f:
                json.dump({"colonnes": COLS, "matchs": results}, f, ensure_ascii=False)
    if args.empreintes:
        with open(args.empreintes, encoding="utf-8") as f:
            ref = {m["match"]: m["empreinte"] for m in json.load(f)}
        same = sum(1 for m in results if ref.get(m["match"]) == m["empreinte"])
        print(f"empreintes identiques à la référence : {same} sur {len(results)}")
        if same != len(results):
            print("SONDE NON NEUTRE : aucune lecture du verdict")
            return
    analyse(results)


if __name__ == "__main__":
    main(sys.argv[1:])
