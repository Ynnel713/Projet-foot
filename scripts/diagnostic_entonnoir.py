r"""Entonnoir, renversements et passes qui cassent une ligne (V2, lot v2-collectif/L43a, diagnostic) : sans changer le
moteur, relève pour chaque décision du porteur en jeu (hors coups de pied arrêtés) :

- la saturation de sa zone : adversaires de champ à `bloc.FREE_M` (9 m) de lui ; saturée à `SATURATED` (3) ou plus,
  définition du `L42b` ;
- pour une passe : la saturation de la zone du receveur, le renversement (receveur de l'autre côté de l'axe, à plus de
  `SWITCH_M` en largeur : 40 yards, définition Opta du « switch »), la passe qui casse une ligne (au moins `PROGRESS_M`
  gagnés vers le but et au moins `LINE_PLAYERS` adversaires de champ dépassés en profondeur), la passe en retrait ;
- ce qui suit : ballon perdu par l'équipe dans les `LOST_S` secondes (premier porteur adverse, piste du ballon).

Branchement : `match._record_decision` enveloppé, lecture seule, sans tirage (mêmes empreintes, test
`tests/test_diagnostic_entonnoir.py`).

Usage (PC) : .venv\Scripts\python.exe -m scripts.diagnostic_entonnoir 100 --processus 19 [--json f.json]"""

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
from v2engine.bloc import FREE_M
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M

SATURATED = 3
SWITCH_M = 36.6  # 40 yards en largeur (Opta)
PROGRESS_M = 10.0
LINE_PLAYERS = 3
BACK_M = 5.0  # passe en retrait : au moins 5 m perdus vers son but
LOST_S = 5.0
SECONDS_PER_MATCH = 75.0
PARALLEL_EFFICIENCY = 0.65


def depth(team: str, x: float) -> float:
    """Distance à son propre but dans l'axe (domicile défend x = 0)."""
    return x if team == "home" else PITCH_LENGTH_M - x


def crowd(point, team: str, players) -> int:
    return sum(p.team != team and p.poste != "GK" and p.position.distance_to(point) < FREE_M for p in players)


class FunnelProbe:
    def __init__(self) -> None:
        self.records: list[dict] = []

    def install(self):
        real_record = match._record_decision

        def record_decision(decisions, memory, holder, rivals, action, now_s, set_piece):
            real_record(decisions, memory, holder, rivals, action, now_s, set_piece)
            if set_piece or holder.poste == "GK":
                return
            rec = {"instant": now_s, "équipe": holder.team, "joueur": holder.name, "type": action.kind,
                   "saturée": crowd(holder.position, holder.team, rivals) >= SATURATED}
            target = getattr(action, "target", None)
            point = getattr(action, "point", None)
            if action.kind in ("dribble", "take_on", "hook") and point is not None:
                rec["point saturé"] = crowd(point, holder.team, rivals) >= SATURATED
            if action.kind == "pass" and target is not None and not getattr(action, "cross", False):
                spot = getattr(action, "spot", None) or target.position
                d0, d1 = depth(holder.team, holder.position.x), depth(holder.team, spot.x)
                field = [o for o in rivals if o.poste != "GK"]
                passed = sum(d0 < depth(holder.team, o.position.x) < d1 for o in field)
                rec.update({
                    "en l'air": bool(getattr(action, "lofted", False)),
                    "receveur saturé": crowd(spot, holder.team, rivals) >= SATURATED,
                    "renversement": (holder.position.y - PITCH_WIDTH_M / 2) * (spot.y - PITCH_WIDTH_M / 2) < 0
                    and abs(spot.y - holder.position.y) >= SWITCH_M,
                    "casse une ligne": d1 - d0 >= PROGRESS_M and passed >= LINE_PLAYERS,
                    "retrait": d0 - d1 >= BACK_M})
            self.records.append(rec)

        match._record_decision = record_decision

        def restore() -> None:
            match._record_decision = real_record
        return restore


def outcomes(trace, records: list[dict]) -> None:
    track = Track(trace)
    for rec in records:
        rec["perdue 5 s"] = track.first_opponent(rec["instant"], rec["instant"] + LOST_S, rec["équipe"]) is not None
        if "renversement" in rec:  # passe reçue par un coéquipier : la reperte qui suit, hors interception
            rec["reçue"] = bool(track.received(rec["instant"], rec["équipe"], rec["joueur"]))


def play(i: int, duration_minutes: float = 90.0, probe: bool = True) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    collector = FunnelProbe()
    restore = collector.install() if probe else (lambda: None)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes)
    finally:
        restore()
    if probe:
        outcomes(trace, collector.records)
    return {"match": i, "empreinte": fingerprint(trace), "décisions": collector.records}


def _share(rows: list[dict], key: str) -> str:
    return f"{sum(r[key] for r in rows) / max(1, len(rows)):.1%} (n = {len(rows)})"


def aggregate(results: list[dict]) -> dict:
    n = len(results)
    pool = [d for r in results for d in r["décisions"]]
    passes = [d for d in pool if "renversement" in d]
    sat = [d for d in pool if d["saturée"]]
    free = [d for d in pool if not d["saturée"]]
    sat_passes = [d for d in passes if d["saturée"]]
    out = {"matchs": n,
           "décisions par match (joueurs de champ)": round(len(pool) / n, 1),
           "passes par match (hors centres)": round(len(passes) / n, 1),
           "renversements par match (40 yards, deux équipes)": round(sum(d["renversement"] for d in passes) / n, 2),
           "passes qui cassent une ligne par match": round(sum(d["casse une ligne"] for d in passes) / n, 2),
           "passes en retrait (part des passes)": _share(passes, "retrait"),
           "porteur en zone saturée (part des décisions)": f"{len(sat) / max(1, len(pool)):.1%}",
           "perdu dans les 5 s : zone saturée / non saturée": f"{_share(sat, 'perdue 5 s')} / {_share(free, 'perdue 5 s')}"}
    for label, rows in (("zone saturée", sat), ("zone non saturée", free)):
        kinds = {k: sum(d["type"] == k for d in rows) / max(1, len(rows)) for k in ("pass", "dribble", "take_on",
                                                                                     "hook", "shot")}
        out[f"choix, {label}"] = {k: f"{v:.1%}" for k, v in kinds.items()}
    for label, key in (("vers une zone saturée", "receveur saturé"), ("renversement", "renversement"),
                       ("casse une ligne", "casse une ligne"), ("retrait", "retrait")):
        rows = [d for d in sat_passes if d[key]]
        out[f"passes depuis une zone saturée : {label}"] = (
            f"{len(rows) / max(1, len(sat_passes)):.1%} des passes, perdu 5 s {_share(rows, 'perdue 5 s')}")
    for label, flag in (("receveur en zone saturée", True), ("receveur hors zone saturée", False)):
        rows = [d for d in passes if d["reçue"] and d["receveur saturé"] == flag and not d["en l'air"]]
        out[f"passes au sol reçues, {label} : perdu dans les 5 s"] = _share(rows, "perdue 5 s")
    carries = [d for d in pool if "point saturé" in d]
    for label, flag in (("point atteint en zone saturée", True), ("point atteint hors zone saturée", False)):
        rows = [d for d in carries if d["point saturé"] == flag]
        out[f"conduites et gestes, {label} : perdu dans les 5 s"] = _share(rows, "perdue 5 s")
    out["toutes décisions : perdu dans les 5 s"] = _share(pool, "perdue 5 s")
    rows = [d for d in passes if d["renversement"]]
    out["renversements : perdu dans les 5 s"] = _share(rows, "perdue 5 s")
    rows = [d for d in passes if d["casse une ligne"]]
    out["passes qui cassent une ligne : perdu dans les 5 s"] = _share(rows, "perdue 5 s")
    per_match = [sum(d["renversement"] for d in r["décisions"] if "renversement" in d) for r in results]
    if len(per_match) > 1:
        out["renversements par match, IC 95 %"] = (
            f"{statistics.mean(per_match):.2f} ± {1.96 * statistics.stdev(per_match) / n ** 0.5:.2f}")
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
