r"""Valeur des conduites et des passes, annoncée contre réalisée (V2, ticket v2-realisme/53) : sans changer le moteur,
pour chaque décision du porteur jouée en jeu (conduite, passe au sol, passe en l'air ; hors coups de pied arrêtés et
contacts de la tête), relève la valeur que le moteur annonçait (`Action.value`, valeur réelle de l'option choisie, dans
la monnaie commune de `decision.option_value`) et ses composantes, puis lit dans la piste du ballon (`trace.ball_track`,
un point par pas du moteur) ce que la décision a rapporté à `HORIZONS_S` (1,5 / 3 / 5 s) :

- l'équipe marque dans la fenêtre : 1 (le danger est une probabilité de marquer) ;
- un adversaire prend le ballon dans la fenêtre : moins le coût de la perte (`danger.loss_cost`) là où il le prend ;
- sinon, le ballon à l'équipe à l'horizon : son danger (`danger.danger`) ; ballon en l'air ou libre à l'horizon : le
  prochain porteur (dans les `RESOLVE_S` qui suivent) décide, danger du ballon à l'horizon s'il est de l'équipe, coût de
  la perte là où l'adversaire le prend sinon ; personne : décision non résolue, écartée et comptée.

Composantes. Conduite : chance de garder annoncée (`keep_ball_probability`) contre ballon non perdu par le porteur
pendant sa conduite dans les 1,5 s ; danger au point libre réel (`free_point`, direction la plus proche de celle
choisie) contre danger du porteur à la fin de sa conduite (il lâche le ballon ou 1,5 s) ; distance au point libre contre
distance parcourue. Passe : chance de réussite annoncée (`pass_success_probability`, en l'air x `LONG_BALL_WON`) contre
premier porteur suivant coéquipier.

Valeur annoncée et valeur réalisée se comparent dans la même monnaie quand la transition est neutre (mode `None`,
poids 1 et 1) : analyse principale sur ces décisions ; les autres sont relevées à part. Les branchements enveloppent
`match.choose_action` et `match._record_decision` et n'appellent que des fonctions sans tirage : mêmes empreintes
(test `tests/test_mesure_valeur_conduites.py`).

Seuils validés par le propriétaire le 03/12/2026 (ticket `.scratch/v2-realisme/issues/53-*.md`).

Usage (PC) : .venv\Scripts\python.exe -m scripts.mesure_valeur_conduites 100 --processus 19 [--debut 0] [--json f.json]"""

from __future__ import annotations

import argparse
import hashlib
import inspect
import json
import math
import random
import statistics
import sys
import time
from bisect import bisect_left, bisect_right
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.graines_validation import check_series
from v2engine import decision, match
from v2engine.danger import danger, loss_cost
from v2engine.geometry import Vec2
from v2engine.possession import pass_success_probability, pressure
from v2engine.trace import BUT

AUDIT_SEED = 20260923  # graines du banc (`scripts.measure_v2`)
HORIZONS_S = (1.5, 3.0, 5.0)
MAIN_HORIZON_S = 3.0
CARRY_S = decision.DRIBBLE_REFERENCE_S  # horizon de la chance de garder annoncée (1,5 s)
RESOLVE_S = 3.0  # ballon en l'air ou libre à l'horizon : prochain porteur cherché dans les 3 s
PASS_RESOLVE_S = 6.0  # réception d'une passe : premier porteur dans les 6 s
QUANTILES = 5
# seuils validés (ticket 53)
RELATIVE_GAP = 0.10  # conduite trop valorisée : 10 % de la valeur annoncée moyenne des conduites
KEEP_POINTS = 0.05  # hypothèse 1 : chance de garder réelle 5 points sous l'annoncée
DANGER_SHARE = 0.20  # hypothèse 2 : danger réel 20 % sous l'annoncé
SECONDS_PER_MATCH = 120.0  # un match relevé, un processus
PARALLEL_EFFICIENCY = 0.65
KINDS = ("conduite", "passe au sol", "passe en l'air")
SLIM_DROP = ("joueur", "départ", "cible", "instant")  # inutiles à l'agrégation


def kind_of(action) -> str | None:
    if action.kind == "dribble":
        return "conduite"
    if action.kind == "pass" and not getattr(action, "cross", False):
        return "passe en l'air" if getattr(action, "lofted", False) else "passe au sol"
    return None


def chosen_direction(holder, point: Vec2) -> Vec2:
    """Direction de conduite (`DRIBBLE_DIRECTIONS_DEG`) la plus proche du point choisi (le moteur rend le point perçu)."""
    forward = 1.0 if holder.team == "home" else -1.0
    dx, dy = point.x - holder.position.x, point.y - holder.position.y
    norm = math.hypot(dx, dy) or 1.0
    headings = [Vec2(forward * math.cos(math.radians(a)), math.sin(math.radians(a)))
                for a in decision.DRIBBLE_DIRECTIONS_DEG]
    return max(headings, key=lambda h: (h.x * dx + h.y * dy) / norm)


class ValueProbe:
    """Décisions jouées et valeur annoncée (branchements sans tirage)."""

    def __init__(self) -> None:
        self.pending: tuple[object, dict] | None = None
        self.records: list[dict] = []

    def install(self):
        real_choose, real_record = match.choose_action, match._record_decision
        signature = inspect.signature(real_choose)

        def choose_action(holder, players, *args, **kwargs):
            action = real_choose(holder, players, *args, **kwargs)
            call = signature.bind(holder, players, *args, **kwargs)
            call.apply_defaults()
            a = call.arguments
            self.pending = None if a["header"] or a["set_piece"] else (action, {"mode": a["mode"]})
            return action

        def record_decision(decisions, memory, holder, rivals, action, now_s, set_piece):
            real_record(decisions, memory, holder, rivals, action, now_s, set_piece)
            if self.pending is not None and self.pending[0] is action and not set_piece:
                rec = self.announce(holder, rivals, action, now_s, self.pending[1]["mode"])
                if rec is not None:
                    self.records.append(rec)
            self.pending = None

        match.choose_action = choose_action
        match._record_decision = record_decision

        def restore() -> None:
            match.choose_action = real_choose
            match._record_decision = real_record
        return restore

    @staticmethod
    def announce(holder, rivals, action, now_s: float, mode) -> dict | None:
        kind = kind_of(action)
        if kind is None:
            return None
        rec = {"instant": now_s, "joueur": holder.name, "équipe": holder.team, "type": kind, "mode": mode,
               "annoncée": action.value, "départ": (holder.position.x, holder.position.y),
               "danger départ": danger(holder.position, holder.team)}
        gene = pressure(holder, rivals)
        if kind == "conduite":
            heading = chosen_direction(holder, action.point)
            # rien de libre : le moteur valorise le danger au porteur (`danger(reached or holder.position)`), distance
            # nulle (réserve A1 du ticket 53, corrigée au 54)
            point = decision.free_point(holder, rivals, heading, 1.0, decision.dribble_speed_factor(holder, gene)) \
                or holder.position
            rec.update({"garder annoncé": decision.keep_ball_probability(holder, gene),
                        "danger annoncé": danger(point, holder.team),
                        "distance annoncée": holder.position.distance_to(point)})
        else:
            target = action.target
            lofted = kind == "passe en l'air"
            chance = pass_success_probability(holder, target, rivals, getattr(action, "backheel", False),
                                              getattr(action, "one_touch", False), lofted=lofted)
            rec.update({"cible": target.name, "réussite annoncée": chance * (decision.LONG_BALL_WON if lofted else 1.0)})
        return rec


class Track:
    """Piste du ballon : instants (s), porteurs, positions ; équipe de chaque joueur ; buts."""

    def __init__(self, trace) -> None:
        self.t = [p.minute * 60.0 for p in trace.ball_track]
        self.holder = [p.holder for p in trace.ball_track]
        self.pos = [p.position for p in trace.ball_track]
        self.team = {pl.name: pl.team for tick in trace.ticks for pl in tick.players}
        self.goals = [(e.minute * 60.0, e.team) for e in trace.events if e.kind == BUT]

    def first_opponent(self, t0: float, t1: float, team: str) -> int | None:
        for k in range(bisect_right(self.t, t0), bisect_right(self.t, t1)):
            h = self.holder[k]
            if h is not None and self.team.get(h) not in (None, team):
                return k
        return None

    def next_holder(self, t0: float, t1: float) -> int | None:
        for k in range(bisect_left(self.t, t0), bisect_right(self.t, t1)):
            if self.holder[k] is not None:
                return k
        return None

    def realized(self, t0: float, horizon: float, team: str) -> float | None:
        end = t0 + horizon
        if any(t0 < tg <= end and tm == team for tg, tm in self.goals):
            return 1.0
        k = self.first_opponent(t0, end, team)
        if k is not None:
            return -loss_cost(self.pos[k], team)
        at = min(bisect_right(self.t, end) - 1, len(self.t) - 1)
        if at < 0:
            return None
        if self.holder[at] is not None:
            return danger(self.pos[at], team)  # à l'équipe (aucun adversaire ne l'a eu)
        nxt = self.next_holder(end, end + RESOLVE_S)
        if nxt is None:
            return None
        if self.team.get(self.holder[nxt]) == team:
            return danger(self.pos[at], team)
        return -loss_cost(self.pos[nxt], team)

    def carry(self, t0: float, player: str) -> tuple[bool, Vec2 | None, bool]:
        """Conduite de `player` depuis `t0` sur `CARRY_S` : (ballon perdu par lui pendant sa conduite, dernière position
        tenue par lui, conduite terminée avant l'horizon parce qu'il a lâché le ballon)."""
        start, stop = bisect_left(self.t, t0), bisect_right(self.t, t0 + CARRY_S)
        last, released = None, False
        for k in range(start, stop):
            h = self.holder[k]
            if h == player:
                last = self.pos[k]
                continue
            if h is None:  # ballon lâché : passe, tir, touche trop longue ou dégagement
                released = True
                break
            lost = self.team.get(h) != self.team.get(player)
            return lost, last, True
        if released:  # ballon lâché : perdu en conduite si un adversaire le prend ensuite (touche trop longue)
            nxt = self.next_holder(self.t[k], self.t[k] + RESOLVE_S)
            took = nxt is not None and self.team.get(self.holder[nxt]) != self.team.get(player)
            # lâché volontairement (passe, tir) : la conduite n'est pas perdue ; touche trop longue : perdue. La piste ne
            # le dit pas ; un adversaire qui prend le ballon à 3 m au plus du porteur compte comme une perte en conduite.
            near = took and last is not None and self.pos[nxt].distance_to(last) <= 3.0
            return near, last, True
        return False, last, False

    def received(self, t0: float, team: str, passer: str) -> bool | None:
        """Passe : le premier porteur après le départ du ballon (dans `PASS_RESOLVE_S`) est un coéquipier."""
        start, stop = bisect_left(self.t, t0), bisect_right(self.t, t0 + PASS_RESOLVE_S)
        left = False
        for k in range(start, stop):
            h = self.holder[k]
            if not left:
                left = h != passer
                if not left:
                    continue
            if h is not None:
                return self.team.get(h) == team
        return None


def outcomes(trace, records: list[dict]) -> None:
    track = Track(trace)
    for rec in records:
        t0, team = rec["instant"], rec["équipe"]
        rec["réalisée"] = {f"{h:g}": track.realized(t0, h, team) for h in HORIZONS_S}
        if rec["type"] == "conduite":
            lost, last, ended = track.carry(t0, rec["joueur"])
            start = Vec2(*rec["départ"])
            rec["perdue en conduite"] = lost
            rec["fin avant 1,5 s"] = ended
            rec["danger atteint"] = None if last is None else danger(last, team)
            rec["distance parcourue"] = None if last is None else start.distance_to(last)
        else:
            rec["reçue"] = track.received(t0, team, rec["joueur"])


def fingerprint(trace) -> str:
    key = repr((trace.home_goals, trace.away_goals, trace.shots, trace.fouls, trace.restarts, trace.offsides))
    return hashlib.sha256(key.encode()).hexdigest()


def play(i: int, duration_minutes: float = 90.0, probe: bool = True) -> dict:
    """Un match du banc (graine `AUDIT_SEED + i`), relevé ou non."""
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    collector = ValueProbe()
    restore = collector.install() if probe else (lambda: None)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes)
    finally:
        restore()
    if probe:
        outcomes(trace, collector.records)
    # allégé avant de revenir au processus principal (mémoire du PC : 19 processus ont manqué de mémoire)
    records = [{k: v for k, v in r.items() if k not in SLIM_DROP} for r in collector.records]
    fp, score = fingerprint(trace), f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}"
    del trace
    return {"match": i, "affiche": score, "empreinte": fp, "décisions": records}


def _mean_ci(values: list[float]) -> tuple[float, float]:
    """Moyenne et demi-largeur de l'intervalle à 95 % (approximation normale)."""
    if not values:
        return math.nan, math.nan
    if len(values) < 2:
        return values[0], math.nan
    return statistics.mean(values), 1.96 * statistics.stdev(values) / math.sqrt(len(values))


def _fmt(mean: float, half: float, digits: int = 4) -> str:
    return f"{mean:.{digits}f} ± {half:.{digits}f} [{mean - half:.{digits}f} ; {mean + half:.{digits}f}]"


def per_match_gap(results: list[dict], kind: str, horizon: str, neutral: bool = True) -> list[float]:
    """Par match : moyenne de (annoncée - réalisée) des décisions du type, résolues, transition neutre."""
    out = []
    for res in results:
        gaps = [r["annoncée"] - r["réalisée"][horizon] for r in res["décisions"]
                if r["type"] == kind and r["réalisée"][horizon] is not None and (not neutral or r["mode"] is None)]
        if gaps:
            out.append(statistics.mean(gaps))
    return out


def aggregate(results: list[dict]) -> dict:
    pool = [r for res in results for r in res["décisions"]]
    neutral = [r for r in pool if r["mode"] is None]
    out: dict = {"matchs": len(results), "décisions relevées": len(pool),
                 "dont transition neutre (analyse principale)": f"{len(neutral)} ({len(neutral) / max(1, len(pool)):.1%})",
                 "par type": dict(sorted((k, sum(r["type"] == k for r in neutral)) for k in KINDS))}
    unresolved = {f"{h:g}": sum(r["réalisée"][f"{h:g}"] is None for r in neutral) for h in HORIZONS_S}
    out["non résolues par horizon"] = unresolved
    # 1) annoncée contre réalisée, par type et horizon (moyennes des décisions ; IC sur les moyennes par match)
    table = {}
    gaps_main: dict[str, tuple[float, float]] = {}
    for kind in KINDS:
        rows = [r for r in neutral if r["type"] == kind]
        if not rows:
            continue
        line = {"annoncée": round(statistics.mean(r["annoncée"] for r in rows), 4)}
        for h in HORIZONS_S:
            key = f"{h:g}"
            done = [r for r in rows if r["réalisée"][key] is not None]
            line[f"réalisée {key} s"] = round(statistics.mean(r["réalisée"][key] for r in done), 4) if done else None
            m, half = _mean_ci(per_match_gap(results, kind, key))
            line[f"annoncée - réalisée {key} s (IC par match)"] = _fmt(m, half)
            if h == MAIN_HORIZON_S:
                gaps_main[kind] = (m, half)
        table[kind] = line
    out["valeur annoncée et réalisée (transition neutre)"] = table
    # 2) conduite contre passe au sol, à chaque horizon : différence appariée par match des écarts
    verdicts = {}
    for h in HORIZONS_S:
        key = f"{h:g}"
        diffs = []
        for res in results:
            d = per_match_gap([res], "conduite", key)
            p = per_match_gap([res], "passe au sol", key)
            if d and p:
                diffs.append(d[0] - p[0])
        m, half = _mean_ci(diffs)
        out[f"écart conduite - écart passe au sol, {key} s (IC par match)"] = _fmt(m, half)
        verdicts[key] = (m, half)
    dribble_ann = statistics.mean(r["annoncée"] for r in neutral if r["type"] == "conduite") if any(
        r["type"] == "conduite" for r in neutral) else math.nan
    m, half = verdicts[f"{MAIN_HORIZON_S:g}"]
    out["conduite trop valorisée par rapport à la passe (10 % de l'annoncée des conduites, IC excluant 0)"] = bool(
        m - half > 0 and m >= RELATIVE_GAP * abs(dribble_ann))
    for kind, (gm, gh) in gaps_main.items():
        out[f"{kind} surestimée à 3 s (IC excluant 0)"] = bool(gm - gh > 0)
    if "passe au sol" in gaps_main:
        gm, gh = gaps_main["passe au sol"]
        out["hypothèse 3 (passe au sol sous-évaluée : réalisée > annoncée, IC excluant 0)"] = bool(gm + gh < 0)
    signs = {k: (v[0] > 0) for k, v in verdicts.items()}
    out["hypothèse 4 (classement conduite / passe inversé entre 1,5 s et 5 s)"] = signs.get("1.5") != signs.get("5")
    # 3) calibration par quantiles de valeur annoncée, à 3 s
    key = f"{MAIN_HORIZON_S:g}"
    for kind in KINDS:
        rows = sorted((r for r in neutral if r["type"] == kind and r["réalisée"][key] is not None),
                      key=lambda r: r["annoncée"])
        if len(rows) < QUANTILES:
            continue
        cells = {}
        for q in range(QUANTILES):
            part = rows[q * len(rows) // QUANTILES:(q + 1) * len(rows) // QUANTILES]
            cells[f"Q{q + 1}"] = (f"annoncée {statistics.mean(r['annoncée'] for r in part):.4f} / réalisée "
                                  f"{statistics.mean(r['réalisée'][key] for r in part):.4f} (n = {len(part)})")
        out[f"calibration à 3 s, {kind}"] = cells
    # 4) composantes de la conduite (toutes transitions : elles ne dépendent pas des poids)
    carries = [r for r in pool if r["type"] == "conduite"]
    if carries:
        keep_ann = statistics.mean(r["garder annoncé"] for r in carries)
        keep_real = 1.0 - statistics.mean(r["perdue en conduite"] for r in carries)
        out["conduite : chance de garder annoncée / réelle (1,5 s)"] = f"{keep_ann:.3f} / {keep_real:.3f}"
        out["hypothèse 1 (garder réel à plus de 5 points sous l'annoncé)"] = keep_real < keep_ann - KEEP_POINTS
        reached = [r for r in carries if r["danger atteint"] is not None]
        d_ann = statistics.mean(r["danger annoncé"] for r in reached)
        d_real = statistics.mean(r["danger atteint"] for r in reached)
        d_start = statistics.mean(r["danger départ"] for r in reached)
        out["conduite : danger au départ / annoncé au point libre / atteint"] = (
            f"{d_start:.4f} / {d_ann:.4f} / {d_real:.4f}")
        gain_ann, gain_real = d_ann - d_start, d_real - d_start
        out["conduite : gain de danger annoncé / atteint"] = f"{gain_ann:.4f} / {gain_real:.4f}"
        out["hypothèse 2 (danger atteint à plus de 20 % sous l'annoncé)"] = d_real < (1.0 - DANGER_SHARE) * d_ann
        out["conduite : distance annoncée / parcourue (m)"] = (
            f"{statistics.mean(r['distance annoncée'] for r in reached):.2f} / "
            f"{statistics.mean(r['distance parcourue'] for r in reached):.2f}")
        out["conduite : terminée avant 1,5 s (ballon lâché ou perdu)"] = (
            f"{statistics.mean(r['fin avant 1,5 s'] for r in carries):.1%}")
    passes = [r for r in pool if r["type"] != "conduite" and r["reçue"] is not None]
    for kind in KINDS[1:]:
        rows = [r for r in passes if r["type"] == kind]
        if rows:
            out[f"{kind} : réussite annoncée / reçue par un coéquipier"] = (
                f"{statistics.mean(r['réussite annoncée'] for r in rows):.3f} / "
                f"{statistics.mean(r['reçue'] for r in rows):.3f} (n = {len(rows)})")
    return out


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=10)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    args = parser.parse_args(argv)
    check_series(args.debut, args.matchs)
    workers = max(1, min(args.processus, args.matchs))
    expected = args.matchs * SECONDS_PER_MATCH / (1 if workers == 1 else workers * PARALLEL_EFFICIENCY) / 60.0
    print(f"{args.matchs} matchs, {workers} processus : environ {expected:.0f} min", flush=True)
    started = time.perf_counter()
    indices = range(args.debut, args.debut + args.matchs)
    if workers == 1:
        results = [play(i) for i in indices]
    else:
        with ProcessPoolExecutor(workers) as pool:
            results = list(pool.map(play, indices))
    for r in results:
        print(f"  {r['match']:3d} {r['affiche']}  décisions {len(r['décisions'])}", flush=True)
    out = aggregate(results)
    out["durée (min)"] = round((time.perf_counter() - started) / 60.0, 1)
    for k, v in out.items():
        if isinstance(v, dict):
            print(f"{k} :")
            for kk, vv in v.items():
                print(f"    {kk} : {vv}")
        else:
            print(f"{k} : {v}")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"série": out, "matchs": [{k: v for k, v in r.items() if k != "décisions"} for r in results]},
                      f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
