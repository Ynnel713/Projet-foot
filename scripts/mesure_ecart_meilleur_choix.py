r"""Décomposition de l'écart au meilleur choix (V2, ticket v2-realisme/51) : sans changer le moteur, pour chaque décision
du porteur qui a le choix (au moins deux options, hors contact de la tête), recalcule à côté du vrai choix ce qu'il
aurait choisi en ajoutant une à une les couches de son jugement (`decision.choose_action`) :

- (a)   Anticipation seule : conduites jugées avec la part d'élan des adversaires qu'il prolonge, sur leurs vraies
        positions ; passes et tir à leur valeur réelle ;
- (p)   perçu sans erreur : (a) et adversaires perçus (`08d`) : conduites, passes et tir sur leurs positions perçues ;
- (p+f) (p) et son erreur gardée sur les directions de conduite (`felt`) : il retient une direction, qu'il compare aux
        passes et au tir, sans tirage frais ;
- (g)   tirage seul sur les valeurs réelles, structure du moteur (erreur par direction, une conduite retenue, puis une
        erreur fraîche par option) : `TRIALS` tirages simulés par décision ;
- (g1)  variante de (g) : une erreur fraîche par option, chaque conduite comprise ;
- (c)   choix final du moteur (`best`).

Un choix est « le meilleur » s'il perd moins de `BEST_CHOICE_TOLERANCE` (10 %) de la valeur du meilleur choix réel,
comme le moteur. Les options sont celles du vrai choix (`decision.evaluate_options` enveloppé, aucun nouvel appel) ;
les conduites sont recalculées par `dribble_options` (sans tirage). L'état de tous les flux de hasard (`flux.STREAMS`,
module `random`) est sauvegardé puis restauré autour du recalcul ; les tirages simulés viennent d'un générateur à part,
semé par une clé stable (sha256 du match et du rang de la décision) : mêmes matchs, mêmes empreintes qu'à `measure_v2`
(test `tests/test_mesure_ecart_meilleur_choix.py`).

Seuils de mesure validés par le propriétaire le 03/12/2026 (ticket `.scratch/v2-realisme/issues/51-*.md`).

Usage (PC) : .venv\Scripts\python.exe -m scripts.mesure_ecart_meilleur_choix 100 --processus 19 [--debut 0]
[--json f.json]"""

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
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from functools import partial

import numpy as np

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.graines_validation import check_series
from v2engine import decision, flux, match
from v2engine.condition import effective_rating
from v2engine.geometry import in_penalty_area
from v2engine.possession import PRESSURE_RADIUS_M, pressure

AUDIT_SEED = 20260923  # graines du banc (`scripts.measure_v2`)
TOLERANCE = decision.BEST_CHOICE_TOLERANCE
TRIALS = 200  # tirages simulés par décision, (g) et (g1)
DECISIONS_BANDS = ((40.0, "0-40"), (55.0, "40-55"), (65.0, "55-65"), (75.0, "65-75"), (math.inf, "75-100"))
CURVE_TOLERANCE = 0.05  # (g) reproduit la courbe validée : 5 points au plus par tranche
MAIN_CAUSE = 0.40  # couche « cause principale » : fait quitter le meilleur choix dans 40 % des mauvais choix au moins
UNDERVALUED = 0.10  # conduites sous-évaluées : écart médian perçu - réel inférieur de 0,10 à celui des passes
STRUCTURE_POINTS = 0.05  # structure du tirage : (g) et (g1) diffèrent de 5 points de conduites choisies
SECONDS_PER_MATCH = 130.0  # un match relevé, un processus (repère du 50, recalcul compris)
PARALLEL_EFFICIENCY = 0.65

LAYERS = ("a", "p", "pf", "c")  # couches calculées décision par décision, dans l'ordre où elles s'ajoutent
CAUSES = {"a": "Anticipation sur les conduites", "p": "adversaires perçus", "pf": "erreur gardée sur les directions",
          "c": "tirage frais"}


def band(value: float, bands) -> str | None:
    return next((label for limit, label in bands if value < limit), None)


def pressure_class(n: int) -> str:
    return "0" if n == 0 else "1" if n == 1 else "2 ou plus"


@dataclass(frozen=True)
class Situation:
    """Une décision réduite à ses valeurs, en unités du moteur (après marge des tirs de loin)."""
    kinds: tuple[str, ...]  # "dribble", "pass", "shot" par option
    real: tuple[float, ...]  # valeur réelle
    anticipated: tuple[float, ...]  # (a) : Anticipation seule
    perceived: tuple[float, ...]  # (p) : Anticipation et adversaires perçus
    felt: tuple[float, ...]  # erreur gardée, en écarts-types (0 pour les passes et le tir)
    sigma: float  # écart-type de l'erreur fraîche (unités de valeur)

    @property
    def scale(self) -> float:
        return max(abs(max(self.real)), 1e-9)

    def gap(self, index: int) -> float:
        return (max(self.real) - self.real[index]) / self.scale

    def is_best(self, index: int) -> bool:
        return self.gap(index) < TOLERANCE


def pick(values, kinds, felt=None, sigma: float = 0.0) -> int:
    """Choix sans tirage frais : avec `felt`, une seule conduite retenue (la meilleure à ses yeux, erreur gardée
    comprise), comparée aux passes et au tir sur leur valeur (structure du moteur) ; sans, le maximum."""
    if felt is None:
        return max(range(len(values)), key=lambda i: values[i])
    dribbles = [i for i, k in enumerate(kinds) if k == "dribble"]
    others = [i for i, k in enumerate(kinds) if k != "dribble"]
    drive = [max(dribbles, key=lambda i: values[i] + felt[i] * sigma)] if dribbles else []
    return max(drive + others, key=lambda i: values[i])


def simulate(situation: Situation, rng: np.random.Generator, trials: int = TRIALS) -> dict[str, float]:
    """(g) et (g1) sur les valeurs réelles : part des tirages qui prennent le meilleur choix, et des conduites."""
    real = np.asarray(situation.real)
    kinds = np.asarray(situation.kinds)
    sigma = situation.sigma
    best_ok = (real.max() - real) / situation.scale < TOLERANCE
    is_dribble = kinds == "dribble"
    dribbles, others = np.flatnonzero(is_dribble), np.flatnonzero(~is_dribble)
    # (g) : erreur par direction, une conduite retenue, puis une erreur fraîche par option
    if dribbles.size:
        kept = real[dribbles] + rng.standard_normal((trials, dribbles.size)) * sigma
        drive = dribbles[kept.argmax(axis=1)]
        candidates = np.concatenate([drive[:, None], np.broadcast_to(others, (trials, others.size))], axis=1)
    else:
        candidates = np.broadcast_to(others, (trials, others.size))
    noisy = real[candidates] + rng.standard_normal(candidates.shape) * sigma
    chosen = candidates[np.arange(trials), noisy.argmax(axis=1)]
    # (g1) : une erreur fraîche par option
    chosen1 = (real + rng.standard_normal((trials, real.size)) * sigma).argmax(axis=1)
    return {"g": float(best_ok[chosen].mean()), "g1": float(best_ok[chosen1].mean()),
            "g conduite": float(is_dribble[chosen].mean()), "g1 conduite": float(is_dribble[chosen1].mean())}


def layers(situation: Situation) -> dict[str, int]:
    """Choix (a), (p), (p+f) : indice de l'option choisie."""
    return {"a": pick(situation.anticipated, situation.kinds),
            "p": pick(situation.perceived, situation.kinds),
            "pf": pick(situation.perceived, situation.kinds, situation.felt, situation.sigma)}


def first_cause(best: dict[str, bool]) -> str | None:
    """Première couche qui fait quitter le meilleur choix (None si le choix final est le meilleur)."""
    if best["c"]:
        return None
    return next(layer for layer in LAYERS if not best[layer])


def rng_for(match_index: int, rank: int) -> np.random.Generator:
    key = hashlib.sha256(f"v2-realisme/51:{match_index}:{rank}".encode()).digest()
    return np.random.default_rng(int.from_bytes(key[:8], "big"))


def _state():
    return random.getstate(), {name: s.getstate() for name, s in flux.STREAMS.items()}


def _restore(state) -> None:
    random.setstate(state[0])
    for name, s in flux.STREAMS.items():
        s.setstate(state[1][name])


class ChoiceProbe:
    """Recalcul des couches du choix à côté de chaque décision du porteur (branchements sans tirage)."""

    def __init__(self, match_index: int, export: bool = False) -> None:
        self.match_index = match_index
        self.export = export  # situations pour le banc du tirage (ticket v2-realisme/52a)
        self.records: list[dict] = []
        self.last_options: list | None = None
        self.mismatch = 0  # décisions où le recalcul ne retrouve pas le meilleur choix ou l'écart du moteur

    def situation(self, holder, players, options, call) -> Situation:
        set_piece = call["set_piece"]
        if set_piece:
            options = [o for o in options if o.kind != "dribble"] or options
        margin = 0.0 if set_piece or in_penalty_area(holder.team, holder.position) else decision.LONG_SHOT_MARGIN

        def cv(value: float, kind: str) -> float:
            return value - margin if kind == "shot" else value
        real = [cv(o.value, o.kind) for o in options]
        opponents = [p for p in players if p.team != holder.team]
        gene = pressure(holder, opponents)
        share = decision.anticipation_share(holder)
        mode = call["mode"]
        real_dribbles = decision.dribble_options(holder, opponents, gene, mode, 1.0)
        direction = {d.point: i for i, d in enumerate(real_dribbles)}
        seen_world = opponents if call["seen_opponents"] is None else call["seen_opponents"]
        anticipated = decision.dribble_options(holder, opponents, gene, mode, share)
        perceived = decision.dribble_options(holder, seen_world, gene, mode, share)
        felt_dict = call["felt"] or {}
        sigma = decision.perception_error(holder, gene) * max(abs(max(real)), 1e-3)
        a, p, f = [], [], []
        for o, value in zip(options, real):
            if o.kind == "dribble":
                i = direction.get(o.point)
                a.append(value if i is None else anticipated[i].value)
                p.append(value if i is None else perceived[i].value)
                f.append(0.0 if i is None else felt_dict.get(i, 0.0))
            else:
                seen = o.value if o.seen_value is None else o.seen_value
                a.append(value)
                p.append(cv(seen, o.kind))
                f.append(0.0)
        return Situation(tuple(o.kind for o in options), tuple(real), tuple(a), tuple(p), tuple(f), sigma)

    def record(self, holder, players, action, call) -> None:
        options = self.last_options
        # dégagement au pied (ticket v2-collectif/L43b) : ajouté après les options que la sonde recalcule, il n'y est pas ;
        # écarté comme le geste de la tête (vu au ticket v2-realisme/L108b, le déroulé du match 0 en produit un)
        if options is None or call["header"] or action.kind == "clearance":
            return
        if call["set_piece"]:
            options = [o for o in options if o.kind != "dribble"] or options
        if len(options) < 2:
            return
        situation = self.situation(holder, players, options, call)
        chosen = layers(situation)
        best = {k: situation.is_best(i) for k, i in chosen.items()}
        best["c"] = bool(action.best)
        engine_best = max(range(len(options)), key=lambda i: situation.real[i])
        # contrôle du recalcul : même meilleur choix que le moteur ; même écart pour une passe ou un tir choisis (une
        # conduite choisie porte le point perçu, pas celui de l'option ; plusieurs passes peuvent viser le même point :
        # au sol, en l'air, talonnade)
        same = [i for i, o in enumerate(options) if o.kind == action.kind and o.point == action.point]
        if options[engine_best].kind != action.best_kind or (
                action.kind != "dribble" and min((abs(situation.gap(i) - action.gap) for i in same),
                                                 default=1.0) > 1e-6):
            self.mismatch += 1
        sims = simulate(situation, rng_for(self.match_index, len(self.records)))
        rivals = [p for p in players if p.team != holder.team]
        near = sum(holder.position.distance_to(r.position) <= PRESSURE_RADIUS_M for r in rivals)
        scale = situation.scale
        gaps = {kind: [round((pv - rv) / scale, 4) for k, pv, rv in
                       zip(situation.kinds, situation.perceived, situation.real) if k == kind]
                for kind in ("dribble", "pass", "shot")}
        self.records.append({
            "decisions": effective_rating(holder, "Decisions"), "pression": pressure_class(near),
            "options": len(options), "meilleur type": options[engine_best].kind, "choix": action.kind,
            "types": {k: situation.kinds[i] for k, i in chosen.items()},
            "meilleur": best, "cause": first_cause(best), "simulé": sims,
            "écart perçu": {k: v for k, v in gaps.items() if v}})
        if self.export:
            # situation du banc (52a) : types (d, p, s), valeurs réelles en part de la meilleure (signe gardé),
            # multiplicateur de l'erreur sous pression (Composure) ; l'erreur de base se déduit de Decisions
            gene = pressure(holder, rivals)
            base = decision.perception_error(holder, 0.0)
            self.records[-1]["situation"] = {
                "types": "".join(k[0] for k in situation.kinds),
                "valeurs": [round(v / scale, 5) for v in situation.real],
                "échelle": round(max(abs(max(situation.real)), 1e-3) / scale, 5),  # écart-type : erreur x échelle
                "multiplicateur": round(decision.perception_error(holder, gene) / base, 5) if base > 0 else 1.0}

    def install(self):
        real_choose, real_evaluate = match.choose_action, decision.evaluate_options
        signature = inspect.signature(real_choose)

        def evaluate_options(*args, **kwargs):
            options = real_evaluate(*args, **kwargs)
            self.last_options = options
            return options

        def choose_action(holder, players, *args, **kwargs):
            self.last_options = None
            action = real_choose(holder, players, *args, **kwargs)
            bound = signature.bind(holder, players, *args, **kwargs)
            bound.apply_defaults()
            state = _state()
            try:
                self.record(holder, players, action, bound.arguments)
            finally:
                _restore(state)
                self.last_options = None
            return action

        decision.evaluate_options = evaluate_options
        match.choose_action = choose_action

        def restore() -> None:
            decision.evaluate_options = real_evaluate
            match.choose_action = real_choose
        return restore


def fingerprint(trace) -> str:
    """Empreinte d'un match : score, tirs, fautes, remises en jeu et hors-jeu (moteur inchangé)."""
    key = repr((trace.home_goals, trace.away_goals, trace.shots, trace.fouls, trace.restarts, trace.offsides))
    return hashlib.sha256(key.encode()).hexdigest()


def play(i: int, duration_minutes: float = 90.0, probe: bool = True, export: bool = False) -> dict:
    """Un match du banc (graine `AUDIT_SEED + i`), relevé ou non ; `export` : situations du banc (52a) comprises."""
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    collector = ChoiceProbe(i, export)
    restore = collector.install() if probe else (lambda: None)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes)
    finally:
        restore()
    return {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
            "empreinte": fingerprint(trace), "décisions": collector.records, "incohérences": collector.mismatch}


def _pct(x: float) -> str:
    return f"{100 * x:.1f} %"


def aggregate(results: list[dict]) -> dict:
    pool = [r for res in results for r in res["décisions"]]
    out: dict = {"matchs": len(results), "décisions relevées": len(pool),
                 "incohérences du recalcul (meilleur type ou écart)": sum(res["incohérences"] for res in results)}
    # 1) taux de meilleur choix par tranche de Decisions
    table, drift = {}, {}
    for _, label in DECISIONS_BANDS:
        rows = [r for r in pool if band(r["decisions"], DECISIONS_BANDS) == label]
        if not rows:
            continue
        n = len(rows)
        curve = statistics.mean(decision.best_choice_probability(r["decisions"]) for r in rows)
        rate = {k: sum(r["meilleur"][k] for r in rows) / n for k in LAYERS}
        rate["g"] = statistics.mean(r["simulé"]["g"] for r in rows)
        rate["g1"] = statistics.mean(r["simulé"]["g1"] for r in rows)
        table[label] = (f"n = {n} | courbe {_pct(curve)} | (a) {_pct(rate['a'])} | (p) {_pct(rate['p'])} | "
                        f"(p+f) {_pct(rate['pf'])} | (g) {_pct(rate['g'])} | (g1) {_pct(rate['g1'])} | "
                        f"(c) {_pct(rate['c'])}")
        drift[label] = rate["g"] - curve
    out["meilleur choix suivi, par Decisions"] = table
    out["(g) - courbe validée, par Decisions (points)"] = {k: round(100 * v, 1) for k, v in drift.items()}
    out["hypothèse D (tirage seul hors courbe, plus de 5 points dans une tranche)"] = any(
        abs(v) > CURVE_TOLERANCE for v in drift.values())
    # 2) première couche qui fait quitter le meilleur choix
    bad = [r for r in pool if r["cause"] is not None]
    causes = Counter(r["cause"] for r in bad)
    out["mauvais choix (c)"] = f"{len(bad)} / {len(pool)} ({len(bad) / max(1, len(pool)):.1%})"
    out["mauvais choix, première couche qui fait quitter le meilleur"] = {
        CAUSES[k]: f"{causes[k]} ({causes[k] / max(1, len(bad)):.1%})" for k in LAYERS}
    out["couche cause principale (40 % des mauvais choix au moins)"] = [
        CAUSES[k] for k in LAYERS if causes[k] >= MAIN_CAUSE * max(1, len(bad))]
    for _, label in DECISIONS_BANDS:
        rows = [r for r in bad if band(r["decisions"], DECISIONS_BANDS) == label]
        if rows:
            c = Counter(r["cause"] for r in rows)
            out[f"mauvais choix, première couche, Decisions {label}"] = {
                CAUSES[k]: f"{c[k] / len(rows):.1%}" for k in LAYERS}
    for p in ("0", "1", "2 ou plus"):
        rows = [r for r in bad if r["pression"] == p]
        if rows:
            c = Counter(r["cause"] for r in rows)
            out[f"mauvais choix, première couche, pression {p}"] = {
                CAUSES[k]: f"{c[k] / len(rows):.1%}" for k in LAYERS}
    # 3) écart perçu - réel par type d'option, en part de la meilleure valeur réelle
    medians = {}
    for kind in ("dribble", "pass", "shot"):
        values = [v for r in pool for v in r["écart perçu"].get(kind, ())]
        if values:
            medians[kind] = statistics.median(values)
            q = statistics.quantiles(values, n=4)
            out[f"écart perçu - réel, {kind} : médiane / quartiles / moyenne (n)"] = (
                f"{medians[kind]:.3f} / {q[0]:.3f} ; {q[2]:.3f} / {statistics.mean(values):.3f} (n = {len(values)})")
    out["hypothèse A (conduites sous-évaluées de 0,10 au moins par rapport aux passes)"] = (
        "dribble" in medians and "pass" in medians and medians["pass"] - medians["dribble"] >= UNDERVALUED)
    # 4) type choisi par couche, et structure du tirage
    for k in LAYERS[:-1]:
        out[f"type choisi ({k})"] = dict(Counter(r["types"][k] for r in pool).most_common())
    out["type choisi (c)"] = dict(Counter(r["choix"] for r in pool).most_common())
    out["meilleur choix réel (type)"] = dict(Counter(r["meilleur type"] for r in pool).most_common())
    g_drive = statistics.mean(r["simulé"]["g conduite"] for r in pool) if pool else 0.0
    g1_drive = statistics.mean(r["simulé"]["g1 conduite"] for r in pool) if pool else 0.0
    out["conduites choisies : (g) / (g1)"] = f"{_pct(g_drive)} / {_pct(g1_drive)}"
    out["hypothèse C (structure du tirage, 5 points de conduites au moins)"] = abs(g_drive - g1_drive) >= STRUCTURE_POINTS
    return out


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=10)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    parser.add_argument("--export", help="fichier des situations pour le banc du tirage (ticket 52a)")
    args = parser.parse_args(argv)
    check_series(args.debut, args.matchs)
    workers = max(1, min(args.processus, args.matchs))
    expected = args.matchs * SECONDS_PER_MATCH / (1 if workers == 1 else workers * PARALLEL_EFFICIENCY) / 60.0
    print(f"{args.matchs} matchs, {workers} processus : environ {expected:.0f} min", flush=True)
    started = time.perf_counter()
    indices = range(args.debut, args.debut + args.matchs)
    run = partial(play, export=bool(args.export))
    if workers == 1:
        results = [run(i) for i in indices]
    else:
        with ProcessPoolExecutor(workers) as pool:
            results = list(pool.map(run, indices))
    if args.export:
        with open(args.export, "w", encoding="utf-8") as f:
            json.dump([{"match": r["match"], "situations": [
                dict(d["situation"], decisions=round(d["decisions"], 3), meilleur=d["meilleur type"])
                for d in r["décisions"]]} for r in results], f, ensure_ascii=False)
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
