r"""Sonde par équipe du `L08b` (lot `L08b-d`, DEC-073) : chaque match joué deux fois, même graine, style Pressing actif
(table `STYLE_LEVERS` du moteur) puis coupé (table vide, moteur d'avant à l'identique) ; relevés séparés pour les équipes
dont le coach a le style Pressing et pour les autres. Lecture seule : enveloppes qui rendent le résultat du moteur tel
quel (`DefensiveRoles.start_team_press`, `_counter_press`), observateur de `simulate_match`.

Définitions (déclarées avant la série, ticket `L08b-d`, partie `L08b`) :
- engagés par pressing d'équipe : joueurs de champ de l'équipe dont le tirage d'engagement est positif, à chaque
  pressing d'équipe lancé (déclencheur ou contre-pressing) ;
- récupération : le ballon passe d'un porteur d'une équipe à un porteur de l'autre sans ballon mort entre les deux ;
  « dans le tiers adverse » : à plus de 70 m de son propre but ;
- passes laissées par action défensive (PPDA) : passes adverses réussies (même équipe, porteur suivant) parties à moins
  de 63 m du but adverse (60 % de son terrain), divisées par les récupérations et fautes de l'équipe à plus de 42 m de
  son propre but ; plus petit = pressing plus intense ;
- distance à haute intensité : distance des joueurs de champ au-delà de 5,5 m/s (19,8 km/h, seuil usuel) ;
- occasions concédées dans le dos : grosses occasions (`trace.chances`) et tirs de l'adversaire dans les 10 s qui
  suivent un pressing d'équipe lancé par l'équipe ;
- témoins : buts, tirs ; pressings d'équipe et contre-pressings lancés.

Usage (PC) :
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l08b_sonde_equipes.py 200 --processus 18 --json f.json
  analyse seule : ... l08b_sonde_equipes.py --analyse f.json"""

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
import statistics  # noqa: E402
import time  # noqa: E402
from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from ligue1sim import coaches  # noqa: E402
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import consignes  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.defense import own_goal  # noqa: E402

THIRD_M = 70.0  # tiers adverse : à plus de 70 m de son but
PASS_ZONE_M = 63.0  # 60 % du terrain de l'équipe qui passe
ACTION_ZONE_M = 42.0  # actions défensives : au-delà de 40 % de son terrain
HIGH_INTENSITY_MPS = 5.5
BEHIND_S = 10.0
KEYS = ("pressings d'équipe", "contre-pressings", "engagés", "éligibles", "récupérations", "récupérations tiers adverse",
        "passes adverses zone", "actions défensives zone", "haute intensité (m)", "occasions concédées dans le dos",
        "tirs concédés dans le dos", "buts", "tirs")


def _other(team: str) -> str:
    return "away" if team == "home" else "home"


class Probe:
    def __init__(self) -> None:
        self.c = {"home": Counter(), "away": Counter()}
        self.press_times = {"home": [], "away": []}
        self.in_counter = False
        self.last: tuple[str, str, float] | None = None  # (porteur, équipe, distance à son but) au dernier pas tenu
        self.prev_now: float | None = None

    def counter_press(self, real):
        probe = self

        def wrapped(self, team, players, ball, now_s):
            probe.in_counter = True
            try:
                real(self, team, players, ball, now_s)
            finally:
                probe.in_counter = False
        return wrapped

    def start_team_press(self, real):
        probe = self

        def wrapped(self, team, players, now_s, excluded=frozenset(), lever=1.0):
            real(self, team, players, now_s, excluded, lever)
            c = probe.c[team]
            c["contre-pressings" if probe.in_counter else "pressings d'équipe"] += 1
            field = [p for p in players if p.team == team and p.poste != "GK"]
            c["éligibles"] += sum(1 for p in field if p.name not in excluded)
            c["engagés"] += sum(1 for p in field if self.follows.get(p.name))
            probe.press_times[team].append(now_s)
        return wrapped

    def observer(self, now_s, players, ball, scoring_team):
        dt = 0.0 if self.prev_now is None else max(0.0, now_s - self.prev_now)
        self.prev_now = now_s
        for p in players:
            if p.poste != "GK" and p.velocity.length() > HIGH_INTENSITY_MPS:
                self.c[p.team]["haute intensité (m)"] += p.velocity.length() * dt
        if ball.restart is not None or scoring_team is not None:
            self.last = None  # ballon mort : la possession suivante n'est ni une passe ni une récupération
            return
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        if holder is None:
            return
        depth = abs(holder.position.x - own_goal(holder.team).x)
        if self.last is not None and self.last[0] != holder.name:
            name, team, last_depth = self.last
            if team == holder.team:
                if last_depth < PASS_ZONE_M:
                    self.c[_other(team)]["passes adverses zone"] += 1
            else:
                c = self.c[holder.team]
                c["récupérations"] += 1
                c["récupérations tiers adverse"] += depth > THIRD_M
                c["actions défensives zone"] += depth > ACTION_ZONE_M
        self.last = (holder.name, holder.team, depth)

    def close(self, trace) -> None:
        for foul in trace.fouls:
            if abs(foul.x - own_goal(foul.team).x) > ACTION_ZONE_M:
                self.c[foul.team]["actions défensives zone"] += 1
        for side in ("home", "away"):
            self.c[side]["buts"] = trace.home_goals if side == "home" else trace.away_goals
            self.c[side]["tirs"] = sum(1 for s in trace.shots if s.team == side)
        for team in ("home", "away"):
            starts = self.press_times[team]
            attacker = _other(team)

            def behind(minute: float) -> bool:
                t = minute * 60.0
                return any(0.0 <= t - s <= BEHIND_S for s in starts)
            self.c[team]["occasions concédées dans le dos"] = sum(1 for ch in trace.chances
                                                                  if ch.team == attacker and behind(ch.start))
            self.c[team]["tirs concédés dans le dos"] = sum(1 for s in trace.shots if s.team == attacker
                                                            and behind(s.minute))


def _play_once(i: int, style: bool) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    cls = defense_module.DefensiveRoles
    real = (cls._counter_press, cls.start_team_press)
    saved = consignes.STYLE_LEVERS
    cls._counter_press, cls.start_team_press = probe.counter_press(real[0]), probe.start_team_press(real[1])
    if not style:
        consignes.STYLE_LEVERS = {}
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0, observer=probe.observer)
    finally:
        cls._counter_press, cls.start_team_press = real
        consignes.STYLE_LEVERS = saved
    probe.close(trace)
    pressing = {"home": consignes.PRESSING in coaches.coach_styles(home.name),
                "away": consignes.PRESSING in coaches.coach_styles(away.name)}
    return {"empreinte": fingerprint(trace),
            "équipes": {side: {"club": (home if side == "home" else away).name, "pressing": pressing[side],
                               **{k: probe.c[side][k] for k in KEYS}} for side in ("home", "away")}}


def play(i: int) -> dict:
    return {"match": i, "avec style": _play_once(i, True), "sans style": _play_once(i, False)}


# --- analyse ---------------------------------------------------------------------------------------------------------

def _ratio(a: float, b: float) -> float | None:
    return a / b if b else None


METRICS = {
    # nom -> fonction (relevé d'une équipe -> valeur ou None)
    "joueurs engagés par pressing d'équipe": lambda t: _ratio(t["engagés"], t["pressings d'équipe"] + t["contre-pressings"]),
    "part des éligibles engagés": lambda t: _ratio(t["engagés"], t["éligibles"]),
    "récupérations dans le tiers adverse": lambda t: t["récupérations tiers adverse"],
    "récupérations": lambda t: t["récupérations"],
    "passes laissées par action défensive (PPDA)": lambda t: _ratio(t["passes adverses zone"], t["actions défensives zone"]),
    "distance à haute intensité (km)": lambda t: t["haute intensité (m)"] / 1000.0,
    "occasions concédées dans le dos": lambda t: t["occasions concédées dans le dos"],
    "tirs concédés dans le dos": lambda t: t["tirs concédés dans le dos"],
    "pressings d'équipe lancés": lambda t: t["pressings d'équipe"],
    "contre-pressings lancés": lambda t: t["contre-pressings"],
    "buts marqués": lambda t: t["buts"],
    "tirs": lambda t: t["tirs"],
}


def _paired(results: list[dict], pressing: bool, metric) -> tuple[int, float, float, float, float]:
    """Écart apparié (avec - sans style) par équipe du type demandé : n, moyenne sans, moyenne avec, IC95 de l'écart."""
    before, after = [], []
    for m in results:
        for side in ("home", "away"):
            a, b = m["avec style"]["équipes"][side], m["sans style"]["équipes"][side]
            if a["pressing"] != pressing:
                continue
            va, vb = metric(a), metric(b)
            if va is None or vb is None:
                continue
            after.append(va)
            before.append(vb)
    diffs = [x - y for x, y in zip(after, before)]
    n = len(diffs)
    if n < 2:
        return n, math.nan, math.nan, math.nan, math.nan
    mean = statistics.fmean(diffs)
    half = 1.96 * statistics.stdev(diffs) / math.sqrt(n)
    return n, statistics.fmean(before), statistics.fmean(after), mean - half, mean + half


def analyse(results: list[dict]) -> None:
    same = sum(1 for m in results if m["avec style"]["empreinte"] == m["sans style"]["empreinte"])
    no_pressing = [m for m in results if not any(t["pressing"] for t in m["avec style"]["équipes"].values())]
    same_np = sum(1 for m in no_pressing if m["avec style"]["empreinte"] == m["sans style"]["empreinte"])
    print(f"matchs : {len(results)} ; empreintes identiques avec et sans style : {same} ; "
          f"matchs sans équipe Pressing : {len(no_pressing)}, dont identiques : {same_np}")
    for pressing in (True, False):
        print(f"-- équipes {'Pressing' if pressing else 'sans le style Pressing'} (écart apparié avec - sans style)")
        for name, metric in METRICS.items():
            n, b, a, lo, hi = _paired(results, pressing, metric)
            rel = 100.0 * (a - b) / b if b else math.nan
            print(f"   {name} : {b:.3f} -> {a:.3f} ({rel:+.1f} %), écart IC95 [{lo:+.3f} ; {hi:+.3f}] (n = {n})")
    print("-- écart entre équipes Pressing et non Pressing (moyenne par équipe ; sans style -> avec style)")
    for name, metric in METRICS.items():
        row = []
        for arm in ("sans style", "avec style"):
            vals = {True: [], False: []}
            for m in results:
                for t in m[arm]["équipes"].values():
                    v = metric(t)
                    if v is not None:
                        vals[t["pressing"]].append(v)
            row.append(statistics.fmean(vals[True]) - statistics.fmean(vals[False]))
        print(f"   {name} : {row[0]:+.3f} -> {row[1]:+.3f}")


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=4)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--analyse", nargs="*")
    args = parser.parse_args(argv)
    if args.analyse:
        results = []
        for path in args.analyse:
            with open(path, encoding="utf-8") as f:
                results += json.load(f)["matchs"]
        analyse(sorted(results, key=lambda m: m["match"]))
        return
    started = time.perf_counter()
    indices = list(range(args.debut, args.debut + args.matchs))
    workers = max(1, min(args.processus, args.matchs))
    if workers == 1:
        results = [play(i) for i in indices]
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(play, indices))
    print(f"durée : {(time.perf_counter() - started) / 60:.1f} min")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"matchs": results}, f, ensure_ascii=False)
    analyse(results)


if __name__ == "__main__":
    main(sys.argv[1:])
