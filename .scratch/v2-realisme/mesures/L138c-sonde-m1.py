r"""Sonde M1 du ticket v2-realisme/L138c (diagnostic demandé par Fred, 14/12/2026), moteur inchangé, lecture seule.

Hypothèse : la majorité des départs au sprint du replacement sans ballon (`defense.retreat_urgent`, appelé avec
`proportional=True`, cerveau.py:579) ont lieu alors que la menace est déjà dans la zone de danger (`threat_time_s` = 0,
il reste `threat_s` = délai de réaction, et la marge de Work Rate peut le dépasser) et avec un écart à la place sous la
tolérance de Teamwork (étiquette « tenir sa place »). Lecture : confirmée si au moins 50 % des départs ont lieu avec
`threat_s` ≤ délai de réaction.

Enveloppes qui rendent le résultat du moteur tel quel : `cerveau.retreat_urgent` (départ au sprint = `read.sprinting`
passe de faux à vrai) et, dans `defense`, `threat_time_s`, `reaction_delay_s`, `urgency_margin_s` (dernière valeur lue).
Le repli (`proportional` faux, cerveau.py:564) est relevé à part, pour comparaison.

Usage (PC, depuis la racine) :
  relevé : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L138c-sonde-m1.py 100 --processus 19 --json f.json
  analyse : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L138c-sonde-m1.py --analyse f.json"""

from __future__ import annotations

import argparse
import json
import random
import statistics
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.graines_validation import check_series  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import cerveau, defense, match  # noqa: E402
from v2engine.bloc import return_time_s, teamwork_tolerance_m  # noqa: E402
from v2engine.condition import effective_rating  # noqa: E402
from v2engine.movement import max_speed_mps  # noqa: E402


class Probe:
    def __init__(self) -> None:
        self.last: dict[str, float] = {}
        self.departures: list[dict] = []
        self.steps: Counter = Counter()

    def spy(self, key, real):
        def wrapped(*args, **kwargs):
            value = real(*args, **kwargs)
            self.last[key] = value
            return value
        return wrapped

    def urgent(self, real):
        def wrapped(player, ball, players, place, calm_intensity, now_s, proportional=False):
            read = ball.threat_reads.get(player.name)
            before = bool(read is not None and read.sprinting)
            self.last.clear()
            result = real(player, ball, players, place, calm_intensity, now_s, proportional=proportional)
            kind = "replacement" if proportional else "repli"
            distance = player.position.distance_to(place)
            tolerance = teamwork_tolerance_m(player)
            label = "tenir" if distance <= tolerance else "se replacer"
            self.steps[f"{kind}|décisions"] += 1
            self.steps[f"{kind}|urgentes"] += bool(result)
            self.steps[f"{kind}|urgentes|{label}"] += bool(result)
            self.steps[f"{kind}|décisions|{label}"] += 1
            read = ball.threat_reads.get(player.name)
            if result and not before and read is not None and "threat" in self.last:
                raw = self.last["threat"]
                reaction = self.last.get("reaction", float("nan"))
                margin = self.last.get("margin", float("nan"))
                threat_s = raw * max(0.0, 1.0 + read.error) + reaction
                speed = calm_intensity * max_speed_mps(effective_rating(player, "Pace"))
                back_s = return_time_s(player, distance, speed) if proportional else distance / speed
                self.departures.append({
                    "type": kind, "poste": player.poste, "t": round(now_s, 1), "écart": round(distance, 2),
                    "tolérance": round(tolerance, 2), "étiquette": label, "menace brute": round(raw, 3),
                    "threat_s": round(threat_s, 3), "réaction": round(reaction, 3), "marge": round(margin, 3),
                    "retour": round(back_s, 3), "zone": raw <= 0.0,
                    "Anticipation": effective_rating(player, "Anticipation"),
                    "Work Rate": effective_rating(player, "Work Rate")})
            return result
        return wrapped


def play(i: int, duration_minutes: float = 90.0) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    saved = (cerveau.retreat_urgent, defense.threat_time_s, defense.reaction_delay_s, defense.urgency_margin_s)
    cerveau.retreat_urgent = probe.urgent(saved[0])
    defense.threat_time_s = probe.spy("threat", saved[1])
    defense.reaction_delay_s = probe.spy("reaction", saved[2])
    defense.urgency_margin_s = probe.spy("margin", saved[3])
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=None)
    finally:
        cerveau.retreat_urgent, defense.threat_time_s, defense.reaction_delay_s, defense.urgency_margin_s = saved
    return {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
            "empreinte": fingerprint(trace), "buts": trace.home_goals + trace.away_goals,
            "départs": probe.departures, "pas": dict(probe.steps)}


def _share(n: int, d: int) -> str:
    return f"{n} / {d} ({100.0 * n / d:.1f} %)" if d else f"{n} / 0"


def analyse(results: list[dict]) -> dict:
    steps: Counter = Counter()
    for r in results:
        steps.update(r["pas"])
    out: dict = {"matchs": len(results), "buts": sum(r["buts"] for r in results)}
    for kind in ("replacement", "repli"):
        deps = [d for r in results for d in r["départs"] if d["type"] == kind]
        inside = [d for d in deps if d["threat_s"] <= d["réaction"] + 1e-9]
        zone = [d for d in deps if d["zone"]]
        hold = [d for d in deps if d["étiquette"] == "tenir"]
        both = [d for d in inside if d["étiquette"] == "tenir"]
        block: dict = {
            "décisions": steps[f"{kind}|décisions"],
            "pas urgents": _share(steps[f"{kind}|urgentes"], steps[f"{kind}|décisions"]),
            "pas urgents, étiquette tenir": _share(steps[f"{kind}|urgentes|tenir"], steps[f"{kind}|décisions|tenir"]),
            "pas urgents, étiquette se replacer": _share(steps[f"{kind}|urgentes|se replacer"],
                                                         steps[f"{kind}|décisions|se replacer"]),
            "départs au sprint": len(deps),
            "départs avec threat_s ≤ réaction (critère M1)": _share(len(inside), len(deps)),
            "départs menace dans la zone (35 m)": _share(len(zone), len(deps)),
            "départs étiquette tenir": _share(len(hold), len(deps)),
            "départs threat_s ≤ réaction et tenir": _share(len(both), len(deps)),
        }
        if deps:
            block["écart à la place au départ (m), médiane"] = round(statistics.median(d["écart"] for d in deps), 2)
            block["écart, menace dans la zone, médiane"] = (round(statistics.median(d["écart"] for d in zone), 2)
                                                           if zone else None)
            block["marge > réaction (sprint inévitable dans la zone)"] = _share(
                sum(d["marge"] > d["réaction"] for d in deps), len(deps))
            by_post = Counter(d["poste"] for d in deps)
            by_post_inside = Counter(d["poste"] for d in inside)
            block["par poste (critère / départs)"] = {p: f"{by_post_inside[p]} / {n}" for p, n in by_post.most_common()}
        out[kind] = block
    return out


def _print(obj, indent: int = 0) -> None:
    for key, value in obj.items():
        if isinstance(value, dict):
            print(" " * indent + f"{key} :")
            _print(value, indent + 2)
        else:
            print(" " * indent + f"{key} : {value}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=1)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    args = parser.parse_args(argv)
    if args.analyse:
        with open(args.analyse, encoding="utf-8") as f:
            _print(analyse(json.load(f)["matchs"]))
        return
    check_series(args.debut, args.matchs)
    workers = max(1, min(args.processus, args.matchs))
    started = time.perf_counter()
    indices = range(args.debut, args.debut + args.matchs)
    if workers == 1:
        results = [play(i) for i in indices]
    else:
        with ProcessPoolExecutor(workers) as pool:
            results = list(pool.map(play, indices))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"matchs": results}, f, ensure_ascii=False)
    out = analyse(results)
    out["durée (min)"] = round((time.perf_counter() - started) / 60.0, 1)
    _print(out)


if __name__ == "__main__":
    main(sys.argv[1:])
