r"""Jeu long des défenseurs (V2, lot v2-collectif/L43b, diagnostic) : sans changer le moteur, relève chaque décision
d'un défenseur (`bloc.BUILD_UP_BUILDERS` hors gardien) dans sa zone de construction (`bloc.builds_up`), hors coups de
pied arrêtés :

- le mode de transition de son équipe (aucun, contre-attaque, conservation : ticket v2-collectif/11) ;
- les solutions courtes sûres : coéquipiers de champ à `possession.LONG_PASS_M` au plus, dont la passe au sol réussit
  avec `SAFE_SHORT` ou plus (`possession.pass_success_probability`, sans tirage) : mesure du pressing par les
  solutions couvertes (ticket fusionné `15c`) ;
- la gêne du porteur (`possession.pressure`) ;
- son choix (relance longue en l'air, passe courte, conduite, autre) et ce qui suit : ballon perdu par l'équipe dans
  les `LOST_S` secondes ; pour une passe, reçue par un coéquipier.

Branchement : `match.choose_action` enveloppé, lecture seule, sans tirage (mêmes empreintes, test
`tests/test_diagnostic_jeu_long.py`).

Usage (PC) : .venv\Scripts\python.exe -m scripts.diagnostic_jeu_long 100 --processus 19 [--json f.json]"""

from __future__ import annotations

import argparse
import json
import random
import time
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.mesure_valeur_conduites import AUDIT_SEED, Track, fingerprint
from v2engine import match
from v2engine.bloc import BUILD_UP_BUILDERS, builds_up
from v2engine.possession import LONG_PASS_M, pass_success_probability, pressure

SAFE_SHORT = 0.75
LOST_S = 5.0
SECONDS_PER_MATCH = 75.0
PARALLEL_EFFICIENCY = 0.65
FAMILIES = {"DC": "central", "LB": "latéral", "RB": "latéral", "LWB": "latéral", "RWB": "latéral"}


def choice(action) -> str:
    if action.kind == "pass":
        if getattr(action, "cross", False):
            return "autre"
        return "longue" if getattr(action, "lofted", False) else "courte"
    if action.kind == "clearance":
        return "dégagement"
    return "conduite" if action.kind == "dribble" else "autre"


class LongBallProbe:
    def __init__(self) -> None:
        self.records: list[dict] = []
        self.pending: dict[int, tuple[dict, object]] = {}  # choix pas encore joué, par action (une seule à la fois)

    def install(self):
        real_choose = match.choose_action

        def choose_action(holder, players, goal, keeper, mode=None, *args, **kwargs):
            action = real_choose(holder, players, goal, keeper, mode, *args, **kwargs)
            self.pending.clear()  # un choix évalué sans être joué (receveur qui pense à la suite) ne compte pas
            if kwargs.get("set_piece") or kwargs.get("header") or holder.poste == "GK" \
                    or holder.poste not in BUILD_UP_BUILDERS or not builds_up(holder):
                return action
            opponents = [p for p in players if p.team != holder.team]
            safe = sum(1 for p in players if p.team == holder.team and p.name != holder.name and p.poste != "GK"
                       and holder.position.distance_to(p.position) <= LONG_PASS_M
                       and pass_success_probability(holder, p, opponents) >= SAFE_SHORT)
            self.pending[id(action)] = ({"instant": None, "équipe": holder.team, "joueur": holder.name,
                                 "famille": FAMILIES.get(holder.poste, "autre"), "mode": mode or "aucun",
                                 "sûres": min(safe, 2), "gêne": pressure(holder, opponents), "choix": choice(action)}, action)
            return action

        match.choose_action = choose_action
        real_record = match._record_decision

        def record_decision(decisions, memory, holder, rivals, action, now_s, set_piece):
            real_record(decisions, memory, holder, rivals, action, now_s, set_piece)
            found = self.pending.pop(id(action), None)
            if found is not None and found[1] is action and not set_piece:
                found[0]["instant"] = now_s
                self.records.append(found[0])

        match._record_decision = record_decision

        def restore() -> None:
            match.choose_action = real_choose
            match._record_decision = real_record
        return restore


def outcomes(trace, records: list[dict]) -> list[dict]:
    track = Track(trace)
    kept = [r for r in records if r["instant"] is not None]
    for r in kept:
        r["perdue 5 s"] = track.first_opponent(r["instant"], r["instant"] + LOST_S, r["équipe"]) is not None
        if r["choix"] in ("longue", "courte"):
            r["reçue"] = bool(track.received(r["instant"], r["équipe"], r["joueur"]))
    return kept


def play(i: int, duration_minutes: float = 90.0, probe: bool = True) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    collector = LongBallProbe()
    restore = collector.install() if probe else (lambda: None)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes)
    finally:
        restore()
    records = outcomes(trace, collector.records) if probe else []
    return {"match": i, "empreinte": fingerprint(trace), "décisions": records}


def _share(rows: list[dict], key: str) -> str:
    return f"{sum(bool(r.get(key)) for r in rows) / max(1, len(rows)):.1%} (n = {len(rows)})"


def _choices(rows: list[dict]) -> str:
    n = max(1, len(rows))
    return ", ".join(f"{k} {sum(r['choix'] == k for r in rows) / n:.1%}" for k in ("longue", "courte", "conduite", "dégagement",
                                                                                   "autre")) + f" (n = {len(rows)})"


def aggregate(results: list[dict]) -> dict:
    n = len(results)
    pool = [d for r in results for d in r["décisions"]]
    out = {"matchs": n, "décisions de défenseurs en zone de construction par match": round(len(pool) / n, 1),
           "choix, toutes": _choices(pool)}
    for fam in ("central", "latéral"):
        out[f"choix, {fam}"] = _choices([d for d in pool if d["famille"] == fam])
    for mode in ("aucun", "contre-attaque", "conservation"):
        rows = [d for d in pool if d["mode"] == mode]
        out[f"choix, mode {mode}"] = _choices(rows)
        for safe in (0, 1, 2):
            out[f"choix, mode {mode}, solutions courtes sûres {safe if safe < 2 else '2+'}"] = _choices(
                [d for d in rows if d["sûres"] == safe])
    for safe in (0, 1, 2):
        rows = [d for d in pool if d["sûres"] == safe]
        out[f"solutions courtes sûres {safe if safe < 2 else '2+'} : part des décisions"] = \
            f"{len(rows) / max(1, len(pool)):.1%}"
        for kind in ("longue", "courte", "conduite", "dégagement"):
            sub = [d for d in rows if d["choix"] == kind]
            out[f"solutions sûres {safe if safe < 2 else '2+'}, {kind} : perdu dans les 5 s"] = _share(sub, "perdue 5 s")
    for kind in ("longue", "courte"):
        sub = [d for d in pool if d["choix"] == kind]
        out[f"passes {kind}s : reçues"] = _share(sub, "reçue")
    out["relances longues par match (défenseurs)"] = round(sum(d["choix"] == "longue" for d in pool) / n, 2)
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("matchs", type=int)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    args = parser.parse_args()
    eta = args.matchs * SECONDS_PER_MATCH / (args.processus * PARALLEL_EFFICIENCY) / 60.0
    print(f"{args.matchs} matchs, {args.processus} processus : environ {eta:.0f} min", flush=True)
    start = time.time()
    with ProcessPoolExecutor(args.processus) as pool:
        results = list(pool.map(play, range(args.matchs)))
    out = aggregate(results)
    for key, value in out.items():
        print(f"{key} : {value}")
    print(f"durée (min) : {(time.time() - start) / 60:.1f}")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
