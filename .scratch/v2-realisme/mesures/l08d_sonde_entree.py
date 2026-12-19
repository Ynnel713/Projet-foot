r"""Sonde d'entrée du `L08d` (C0, DEC-128), moteur inchangé : lecture seule, aucun tirage ajouté.

Enveloppes qui rendent le résultat du moteur tel quel : `DefensiveRoles.update`, `_counter_press`, `start_team_press`.
Pour chaque nouvelle affectation d'un suiveur du pressing d'équipe (rôle `MARQUAGE`, `followed[suiveur]` changé à ce
pas), la sonde dit si elle passerait la condition de DEC-128 : `time_to_reach_s(suiveur, point de l'affectation,
délai) <= pass_travel_s(distance porteur -> receveur)`, délai = reste du délai de réaction d'Anticipation depuis la
perte au contre-pressing, 0 aux déclencheurs. Porteur : celui du moteur (ballon tenu, sinon receveur à son point de
réception). Relevés : distance du suiveur à son point, nature de l'épisode, famille de poste, Pace, Acceleration,
Teamwork. À chaque contre-pressing : `rest_defense_count` (09g) contre 2 (`REST_DEFENDERS`), et suiveurs engagés que
la règle 09g aurait gardés derrière.

Usage (PC) : .venv\Scripts\python.exe -m .scratch... n'est pas un module : lancer par
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l08d_sonde_entree.py 100 --processus 18 --json f.json
  analyse seule : ... l08d_sonde_entree.py --analyse f.json"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
sys.path.insert(1, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "src")))

import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul numérique, L159)

import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from dataclasses import replace  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.anticipation import reaction_delay_s, receiving_point  # noqa: E402
from v2engine.condition import effective_rating  # noqa: E402
from v2engine.defense import MARQUAGE, REST_DEFENDERS, own_goal, rest_defense_count  # noqa: E402
from v2engine.geometry import Vec2, clamp_to_pitch  # noqa: E402
from v2engine.movement import time_to_reach_s  # noqa: E402
from v2engine.possession import pass_travel_s  # noqa: E402

DIST_BANDS = (1.0, 3.0, 6.0, 10.0)
RATING_BANDS = (60.0, 75.0)
DEFENDERS = frozenset({"DC", "LB", "RB", "LWB", "RWB"})
MIDFIELDERS = frozenset({"MDC", "MC", "MOC", "MG", "MD"})


def _band(value: float, bands: tuple[float, ...]) -> str:
    for i, b in enumerate(bands):
        if value < b:
            return f"< {b:g}" if i == 0 else f"{bands[i - 1]:g}-{b:g}"
    return f">= {bands[-1]:g}"


def _family(poste: str) -> str:
    return "défenseur" if poste in DEFENDERS else "milieu" if poste in MIDFIELDERS else "attaquant"


class Probe:
    def __init__(self) -> None:
        self.loss_at: dict[str, float] = {}  # équipe -> début du contre-pressing en cours
        self.kind: dict[str, str] = {}  # équipe -> nature de l'épisode en cours
        self.in_counter = False
        self.rows: list[list] = []  # [passe, bande de distance, nature, famille, Pace, Acceleration, Teamwork, marge]
        self.counter: list[list] = []  # [rest_defense_count, engagés que 09g aurait gardés derrière]

    def counter_press(self, real):
        probe = self

        def wrapped(self, team, players, ball, now_s):
            probe.in_counter = True
            try:
                real(self, team, players, ball, now_s)
            finally:
                probe.in_counter = False
            probe.loss_at[team] = now_s
            probe.kind[team] = "contre-pressing"
            goal = own_goal(team)
            field = sorted((p for p in players if p.team == team and p.poste != "GK"), key=lambda p: abs(p.position.x - goal.x))
            count = rest_defense_count(team, ball.position, players)
            extra = [p.name for p in field[REST_DEFENDERS:count]]
            probe.counter.append([count, sum(1 for n in extra if self.follows.get(n))])
        return wrapped

    def start_team_press(self, real):
        probe = self

        def wrapped(self, team, players, now_s, excluded=frozenset()):
            real(self, team, players, now_s, excluded)
            if not probe.in_counter:
                probe.kind[team] = "déclencheur"
                probe.loss_at.pop(team, None)
        return wrapped

    def update(self, real):
        probe = self

        def wrapped(self, players, ball, bloc, now_s, *args, **kwargs):
            before = dict(self.followed)
            real(self, players, ball, bloc, now_s, *args, **kwargs)
            new = {m: r for m, r in self.followed.items() if before.get(m) != r}
            if not new:
                return
            holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
            if holder is None:
                receiver = next((p for p in players if p.name == ball.receiver), None) if ball.receiver else None
                if receiver is None:
                    return
                holder = replace(receiver, position=clamp_to_pitch(receiving_point(receiver, ball)), velocity=Vec2(0.0, 0.0))
            team = "away" if holder.team == "home" else "home"
            by_name = {p.name: p for p in players}
            for marker_name, receiver_name in new.items():
                a = self.assignments.get(marker_name)
                marker, receiver = by_name.get(marker_name), by_name.get(receiver_name)
                if a is None or a.role != MARQUAGE or a.mate != receiver_name or marker is None or receiver is None \
                        or marker.team != team:
                    continue
                kind = probe.kind.get(team, "déclencheur")
                delay = 0.0
                if kind == "contre-pressing" and team in probe.loss_at:
                    delay = max(0.0, probe.loss_at[team] + reaction_delay_s(marker) - now_s)
                arrive = time_to_reach_s(marker, a.target, delay)
                flight = pass_travel_s(holder.position.distance_to(receiver.position))
                probe.rows.append([arrive <= flight, _band(marker.position.distance_to(a.target), DIST_BANDS), kind,
                                   _family(marker.poste), _band(effective_rating(marker, "Pace"), RATING_BANDS),
                                   _band(effective_rating(marker, "Acceleration"), RATING_BANDS),
                                   _band(effective_rating(marker, "Teamwork"), RATING_BANDS), round(flight - arrive, 2)])
        return wrapped


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    cls = defense_module.DefensiveRoles
    real = (cls.update, cls._counter_press, cls.start_team_press)
    cls.update, cls._counter_press, cls.start_team_press = probe.update(real[0]), probe.counter_press(real[1]), \
        probe.start_team_press(real[2])
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0)
    finally:
        cls.update, cls._counter_press, cls.start_team_press = real
    return {"match": i, "empreinte": fingerprint(trace), "lignes": probe.rows, "contre": probe.counter}


def _share(rows) -> str:
    n = len(rows)
    if not n:
        return "—"
    k = sum(1 for r in rows if r[0])
    p = k / n
    half = 1.96 * math.sqrt(p * (1 - p) / n)
    return f"{100 * p:.1f} % [{100 * (p - half):.1f} ; {100 * (p + half):.1f}] (n = {n})"


def analyse(results: list[dict]) -> None:
    rows = [r for m in results for r in m["lignes"]]
    print(f"matchs : {len(results)} ; nouvelles affectations de suiveurs : {len(rows)}")
    print(f"temps de passe (pass_travel_s) : 5 m {pass_travel_s(5):.2f} s ; 10 m {pass_travel_s(10):.2f} s ; "
          f"15 m {pass_travel_s(15):.2f} s ; 20 m {pass_travel_s(20):.2f} s")
    print("passeraient la condition :", _share(rows))
    for col, label, keys in ((2, "nature", None), (1, "distance au point (m)", None), (3, "famille", None),
                             (4, "Pace", None), (5, "Acceleration", None), (6, "Teamwork", None)):
        print(f"-- par {label}")
        for key in sorted({r[col] for r in rows}):
            sub = [r for r in rows if r[col] == key]
            print(f"   {key} : {_share(sub)} ; part des affectations {100 * len(sub) / len(rows):.1f} %")
    margins = sorted(r[7] for r in rows if not r[0])
    if margins:
        q = lambda f: margins[min(len(margins) - 1, int(f * len(margins)))]  # noqa: E731
        print(f"marge des affectations refusées (passe - arrivée, s) : médiane {q(0.5)} ; quartiles {q(0.25)} / {q(0.75)}")
    counter = [c for m in results for c in m["contre"]]
    if counter:
        dist = {k: sum(1 for c in counter if c[0] == k) for k in sorted({c[0] for c in counter})}
        print(f"contre-pressings : {len(counter)} ; rest_defense_count : " +
              ", ".join(f"{k} : {100 * v / len(counter):.1f} %" for k, v in dist.items()))
        print(f"suiveurs engagés que 09g aurait gardés derrière : {sum(c[1] for c in counter)} "
              f"({sum(c[1] for c in counter) / len(counter):.2f} par contre-pressing)")


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=10)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    args = parser.parse_args(argv)
    if args.analyse:
        with open(args.analyse, encoding="utf-8") as f:
            analyse(json.load(f)["matchs"])
        return
    started = time.perf_counter()
    workers = max(1, min(args.processus, args.matchs))
    if workers == 1:
        results = [play(i) for i in range(args.matchs)]
    else:
        with ProcessPoolExecutor(workers) as pool:
            results = list(pool.map(play, range(args.matchs)))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"matchs": results}, f, ensure_ascii=False)
    analyse(results)
    print(f"durée : {(time.perf_counter() - started) / 60.0:.1f} min")


if __name__ == "__main__":
    main(sys.argv[1:])
