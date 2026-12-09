r"""Prudence balle au pied par poste (V2, lot v2-realisme/L94, diagnostic) : sans changer le moteur, relève par famille
de postes (gardien, centraux, latéraux, milieux, attaquants) :

- mètres conduits par possession (piste du ballon : somme des déplacements du ballon tant que le même joueur le tient,
  ballon au pied ou en main : la piste ne les distingue pas, le gardien ballon en main se déplace peu) ;
- décisions de conduite, et part qui sort de sa zone (gardien : point visé hors de sa surface ; central : point visé
  au-delà de la ligne médiane) ;
- gestes du duel tentés (contournement `take_on`, crochet `hook`) ;
- pertes en conduite ou sur un geste (premier porteur suivant adverse, à 3 m au plus de la dernière position tenue,
  dans les 1,5 s ; règle de `mesure_valeur_conduites.Track.carry`) et buts encaissés dans les 15 s qui suivent.

Branchement : `match._record_decision` enveloppé, lecture seule, sans tirage (mêmes empreintes que le moteur nu,
test `tests/test_diagnostic_prudence_defenseurs.py`).

Usage (PC) : .venv\Scripts\python.exe -m scripts.diagnostic_prudence_defenseurs 100 --processus 19 [--json f.json]"""

from __future__ import annotations

import argparse
import json
import random
import statistics
import time
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.graines_validation import check_series
from scripts.mesure_valeur_conduites import AUDIT_SEED, Track, fingerprint
from v2engine import match
from v2engine.geometry import PITCH_LENGTH_M, in_penalty_area
from v2engine.trace import BUT

FAMILIES = ("GK", "DC", "LAT", "MIL", "ATT")
_FAMILY = {"GK": "GK", "DC": "DC", "LB": "LAT", "RB": "LAT", "MDC": "MIL", "MC": "MIL", "MOC": "MIL"}
CARRY_KINDS = ("dribble", "take_on", "hook")
CONCEDED_AFTER_S = 15.0
SECONDS_PER_MATCH = 75.0
PARALLEL_EFFICIENCY = 0.65


def family(poste: str) -> str:
    return _FAMILY.get(poste, "ATT")


def _other(team: str) -> str:
    return "away" if team == "home" else "home"


def in_own_box(team: str, x: float, y: float) -> bool:
    from v2engine.geometry import Vec2
    return in_penalty_area(_other(team), Vec2(x, y))


def beyond_halfway(team: str, x: float) -> bool:
    return (x if team == "home" else PITCH_LENGTH_M - x) > PITCH_LENGTH_M / 2.0


class DecisionProbe:
    """Décisions du porteur en jeu (hors coups de pied arrêtés), lues sans tirage."""

    def __init__(self) -> None:
        self.records: list[dict] = []
        self.postes: dict[str, str] = {}

    def install(self):
        real_record = match._record_decision

        def record_decision(decisions, memory, holder, rivals, action, now_s, set_piece):
            real_record(decisions, memory, holder, rivals, action, now_s, set_piece)
            self.postes[holder.name] = holder.poste
            if set_piece:
                return
            point = getattr(action, "point", None)
            self.records.append({
                "instant": now_s, "joueur": holder.name, "équipe": holder.team, "famille": family(holder.poste),
                "type": action.kind, "en l'air": bool(getattr(action, "lofted", False)),
                "départ": (holder.position.x, holder.position.y),
                "point": None if point is None else (point.x, point.y),
                "adversaire le plus proche": min((holder.position.distance_to(o.position) for o in rivals),
                                                 default=None)})

        match._record_decision = record_decision

        def restore() -> None:
            match._record_decision = real_record
        return restore


def carried_metres(trace, postes: dict[str, str]) -> dict[str, dict]:
    """Par famille : mètres conduits, possessions, mètres du gardien hors de sa surface."""
    out = {f: {"mètres": 0.0, "possessions": 0, "mètres hors zone": 0.0} for f in FAMILIES}
    team = {pl.name: pl.team for tick in trace.ticks for pl in tick.players}
    prev = None
    for p in trace.ball_track:
        h = p.holder
        if h is None or p.dead or h not in postes:
            prev = None
            continue
        f = family(postes[h])
        if prev is None or prev.holder != h:
            out[f]["possessions"] += 1
        else:
            step = prev.position.distance_to(p.position)
            out[f]["mètres"] += step
            t = team[h]
            if (f == "GK" and not in_own_box(t, p.position.x, p.position.y)) or (
                    f == "DC" and beyond_halfway(t, p.position.x)):
                out[f]["mètres hors zone"] += step
        prev = p
    return out


def outcomes(trace, records: list[dict]) -> None:
    track = Track(trace)
    goals = [(e.minute * 60.0, e.team) for e in trace.events if e.kind == BUT]
    for rec in records:
        if rec["type"] not in CARRY_KINDS:
            continue
        lost, _, _ = track.carry(rec["instant"], rec["joueur"])
        rec["perdue"] = lost
        t0, rival = rec["instant"], _other(rec["équipe"])
        rec["but encaissé 15 s"] = lost and any(t0 < tg <= t0 + CONCEDED_AFTER_S and tm == rival for tg, tm in goals)


def play(i: int, duration_minutes: float = 90.0, probe: bool = True) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    collector = DecisionProbe()
    restore = collector.install() if probe else (lambda: None)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes)
    finally:
        restore()
    metres = {}
    if probe:
        outcomes(trace, collector.records)
        metres = carried_metres(trace, collector.postes)
    fp, score = fingerprint(trace), f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}"
    return {"match": i, "affiche": score, "empreinte": fp, "mètres": metres, "décisions": collector.records}


def _per_match_mean(results: list[dict], value) -> str:
    xs = [value(r) for r in results]
    xs = [x for x in xs if x is not None]
    if not xs:
        return "n/a"
    m = statistics.mean(xs)
    half = 1.96 * statistics.stdev(xs) / len(xs) ** 0.5 if len(xs) > 1 else float("nan")
    return f"{m:.2f} ± {half:.2f}"


def aggregate(results: list[dict]) -> dict:
    n = len(results)
    out: dict = {"matchs": n}
    for f in FAMILIES:
        rows = [d for r in results for d in r["décisions"] if d["famille"] == f]
        carries = [d for d in rows if d["type"] == "dribble"]
        gestures = [d for d in rows if d["type"] in ("take_on", "hook")]
        attempts = [d for d in rows if d["type"] in CARRY_KINDS]
        metres = sum(r["mètres"][f]["mètres"] for r in results)
        possessions = sum(r["mètres"][f]["possessions"] for r in results)
        outside = sum(r["mètres"][f]["mètres hors zone"] for r in results)
        line = {
            "décisions en jeu par match": round(len(rows) / n, 1),
            "possessions par match": round(possessions / n, 1),
            "mètres conduits par possession": round(metres / max(1, possessions), 2),
            "mètres conduits par match (équipe de 2 x famille)": _per_match_mean(
                results, lambda r, f=f: r["mètres"][f]["mètres"]),
            "part conduite des décisions": f"{len(carries) / max(1, len(rows)):.1%}",
            "contournements par match": round(sum(d["type"] == "take_on" for d in rows) / n, 2),
            "crochets par match": round(sum(d["type"] == "hook" for d in rows) / n, 2),
            "pertes en conduite ou geste par match": round(sum(d["perdue"] for d in attempts) / n, 2),
            "buts encaissés dans les 15 s après une perte (total)": sum(d["but encaissé 15 s"] for d in attempts),
            "dégagements par match": round(sum(d["type"] == "clearance" for d in rows) / n, 2),
            "passes en l'air, part des passes": f"{sum(d['en l\'air'] for d in rows if d['type'] == 'pass') / max(1, sum(d['type'] == 'pass' for d in rows)):.1%}",
        }
        if f == "GK":
            out_box = [d for d in carries if d["point"] and not in_own_box(d["équipe"], *d["point"])]
            started_out = [d for d in carries if not in_own_box(d["équipe"], *d["départ"])]
            line["conduites visant hors de sa surface par match"] = round(len(out_box) / n, 2)
            line["conduites commencées hors de sa surface par match"] = round(len(started_out) / n, 2)
            line["mètres conduits hors de sa surface par match"] = round(outside / n, 1)
            line["gestes tentés hors de sa surface"] = sum(not in_own_box(d["équipe"], *d["départ"]) for d in gestures)
        if f == "DC":
            line["conduites visant au-delà de la ligne médiane par match"] = round(
                sum(bool(d["point"]) and beyond_halfway(d["équipe"], d["point"][0]) for d in carries) / n, 2)
            line["mètres conduits au-delà de la ligne médiane par match"] = round(outside / n, 1)
            line["gestes tentés dans son tiers par match"] = round(sum(
                (d["départ"][0] if d["équipe"] == "home" else PITCH_LENGTH_M - d["départ"][0]) < PITCH_LENGTH_M / 3
                for d in gestures) / n, 2)
        out[f] = line
    out["empreintes"] = [r["empreinte"] for r in results]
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
    out = aggregate(results)
    out["durée (min)"] = round((time.perf_counter() - started) / 60.0, 1)
    for k, v in out.items():
        if k == "empreintes":
            continue
        if isinstance(v, dict):
            print(f"{k} :")
            for kk, vv in v.items():
                print(f"    {kk} : {vv}")
        else:
            print(f"{k} : {v}")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(out, fh, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
