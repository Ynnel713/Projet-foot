r"""Sonde du ticket v2-realisme/L138e (diagnostic, moteur inchangé, lecture seule) : bascules du drapeau de sprint
(`ThreatRead.sprinting`) du défenseur qui se replace sans ballon (`defense.retreat_urgent`, `proportional` vrai,
cerveau.py:579).

Critères déclarés avant la série (ticket) :
- C1 : parmi les départs au sprint avec la menace dans la zone, part des relances (départ à moins de 2 s d'un arrêt du
  même joueur dans le même épisode) ; hypothèse de l'expert confirmée si >= 50 %.
- C2 : relâchements du drapeau suivis d'un nouveau sprint au même pas (« rejugé et reparti »), par raison.
- C3 : arrêts par raison, durée des sprints, écart au départ des relances.

Enveloppes qui rendent le résultat du moteur tel quel : `cerveau.retreat_urgent`, et dans `defense` `threat_time_s`,
`reaction_delay_s`, `urgency_margin_s` (dernière valeur lue, comme la sonde M1 du L138c).

Usage (PC, depuis la racine) :
  relevé : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L138e-sonde-bascules.py 100 --processus 15 --json f.json
  analyse : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L138e-sonde-bascules.py --analyse f.json
  neutralité : .venv\Scripts\python.exe .scratch\v2-realisme\mesures\L138e-sonde-bascules.py --neutre"""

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
from v2engine.bloc import ARRIVAL_M  # noqa: E402

RELANCE_S = 2.0  # fenêtre déclarée avant la série (C1), celle des allers-retours de la porte A (ligne 2)


class Probe:
    def __init__(self) -> None:
        self.last: dict[str, float] = {}
        self.c: Counter = Counter()
        self.state: dict[str, dict] = {}  # par joueur : épisode (objet de lecture), départ du sprint, dernier arrêt
        self.departures: list[list] = []  # [zone, relance, écart, temps depuis l'arrêt, vitesse, marge>réaction]
        self.stops: list[list] = []  # [raison, durée du sprint, zone, vitesse]

    def spy(self, key, real):
        def wrapped(*args, **kwargs):
            value = real(*args, **kwargs)
            self.last[key] = value
            return value
        return wrapped

    def urgent(self, real):
        def wrapped(player, ball, players, place, calm_intensity, now_s, proportional=False):
            if not proportional:
                return real(player, ball, players, place, calm_intensity, now_s, proportional=proportional)
            read = ball.threat_reads.get(player.name)
            before = bool(read is not None and read.sprinting)
            forward = 1.0 if player.team == "home" else -1.0
            ahead = forward * (player.position.x - ball.position.x) > 0.0
            distance = player.position.distance_to(place)
            far = distance > ARRIVAL_M
            self.last.clear()
            result = real(player, ball, players, place, calm_intensity, now_s, proportional=proportional)
            after = ball.threat_reads.get(player.name)
            st = self.state.get(player.name)
            if after is None or st is None or st["read"] is not after:  # nouvel épisode (ou fin d'épisode)
                st = self.state[player.name] = {"read": after, "start": None, "stop": None}
            zone = self.last.get("threat", 1.0) <= 0.0
            speed = player.velocity.length()
            margin_gt = self.last.get("margin", 0.0) > self.last.get("reaction", 0.0)
            self.c["pas"] += 1
            self.c["pas sprint"] += bool(result)
            if before and not (ahead and far):  # drapeau relâché : il juge de nouveau au même pas
                reason = "à sa place" if not far else "derrière le ballon"
                key = f"{reason}|{'zone' if zone else 'hors zone'}"
                self.c[f"relâché|{key}"] += 1
                if result:
                    self.c[f"rejugé et reparti|{key}"] += 1
                else:
                    duration = now_s - st["start"] if st["start"] is not None else None
                    self.stops.append([reason, None if duration is None else round(duration, 2), zone, round(speed, 2)])
                    st["stop"], st["start"] = now_s, None
            elif not before and result:  # départ au sprint
                since = now_s - st["stop"] if st["stop"] is not None else None
                relance = since is not None and since < RELANCE_S
                self.departures.append([zone, relance, round(distance, 2), None if since is None else round(since, 2),
                                        round(speed, 2), margin_gt])
                st["start"] = now_s
            return result
        return wrapped


def play(i: int, duration_minutes: float = 90.0, probe_on: bool = True) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    saved = (cerveau.retreat_urgent, defense.threat_time_s, defense.reaction_delay_s, defense.urgency_margin_s)
    if probe_on:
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
            "compteurs": dict(probe.c), "départs": probe.departures, "arrêts": probe.stops}


def _share(n: int, d: int) -> str:
    return f"{n} / {d} ({100.0 * n / d:.1f} %)" if d else f"{n} / 0"


def _med(values) -> float | None:
    values = [v for v in values if v is not None]
    return round(statistics.median(values), 2) if values else None


def analyse(results: list[dict]) -> dict:
    c: Counter = Counter()
    for r in results:
        c.update(r["compteurs"])
    deps = [d for r in results for d in r["départs"]]
    stops = [s for r in results for s in r["arrêts"]]
    out: dict = {"matchs": len(results), "buts": sum(r["buts"] for r in results),
                 "pas de replacement sans ballon": c["pas"], "pas au sprint": _share(c["pas sprint"], c["pas"])}
    zone = [d for d in deps if d[0]]
    out["C1 : relances parmi les départs, menace dans la zone (décisif, >= 50 %)"] = _share(sum(d[1] for d in zone), len(zone))
    out["C1 bis : relances parmi les départs, hors zone"] = _share(sum(d[1] for d in deps if not d[0]),
                                                                   sum(not d[0] for d in deps))
    out["départs au sprint"] = len(deps)
    out["départs, menace dans la zone"] = _share(len(zone), len(deps))
    out["départs sans arrêt antérieur dans l'épisode"] = _share(sum(d[3] is None for d in deps), len(deps))
    c2: dict = {}
    for reason in ("à sa place", "derrière le ballon"):
        for z in ("zone", "hors zone"):
            key = f"{reason}|{z}"
            c2[f"{reason}, {z}"] = _share(c[f"rejugé et reparti|{key}"], c[f"relâché|{key}"])
    out["C2 : rejugé et reparti au même pas / relâchements"] = c2
    c3: dict = {"arrêts": len(stops)}
    for reason in ("à sa place", "derrière le ballon"):
        sel = [s for s in stops if s[0] == reason]
        c3[f"arrêts {reason}"] = _share(len(sel), len(stops))
        c3[f"durée médiane du sprint, arrêt {reason} (s)"] = _med(s[1] for s in sel)
    relances = [d for d in deps if d[1]]
    c3["écart médian au départ, relances (m)"] = _med(d[2] for d in relances)
    c3["écart médian au départ, autres départs (m)"] = _med(d[2] for d in deps if not d[1])
    c3["temps médian entre l'arrêt et la relance (s)"] = _med(d[3] for d in relances)
    c3["vitesse médiane au départ, relances (m/s)"] = _med(d[4] for d in relances)
    c3["vitesse médiane à l'arrêt (m/s)"] = _med(s[3] for s in stops)
    c3["relances avec marge > réaction"] = _share(sum(d[5] for d in relances), len(relances))
    out["C3"] = c3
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
    parser.add_argument("--neutre", action="store_true")
    args = parser.parse_args(argv)
    if args.analyse:
        with open(args.analyse, encoding="utf-8") as f:
            _print(analyse(json.load(f)["matchs"]))
        return
    if args.neutre:
        a, b = play(0, 10.0, True), play(0, 10.0, False)
        print("empreintes identiques avec et sans sonde (match 0, 10 min) :", a["empreinte"] == b["empreinte"])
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
