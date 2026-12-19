r"""Sonde du `L171` (diagnostic « base pressing », DEC-131) : pourquoi environ 87 % des joueurs éligibles s'engagent dans
chaque pressing d'équipe. Style coupé (`STYLE_LEVERS` vide sur la branche) ; aucune série du style Pressing (DEC-131).
Chaque match est joué deux fois, même graine : moteur tel quel (« moteur ») et même tirage d'engagement sans aucun
partenaire engagé (« sans suiveurs », comme au `L44`), seulement pour la pente de Q4 (récupérations hautes perdues
quand l'engagement passe de la base à zéro). Lecture seule : enveloppes de `DefensiveRoles.start_team_press` et
`_counter_press`, observateur de `simulate_match`.

Définitions (déclarées avant la série, ticket `L171`, section « Lancement ») :
- éligible : joueur de champ de l'équipe qui presse, non exclu au lancement (exclusions : au contre-pressing, joueurs à
  plus de `FOLLOW_M` du ballon et les `REST_DEFENDERS` plus reculés) ; engagé : tirage d'engagement positif ;
  probabilité d'engagement : `defense.follow_probability` au lancement (Teamwork effectif) ;
- relance : pressing d'équipe lancé alors que celui de l'équipe est encore actif (`trigger_until` dépassant l'instant) ;
  épisode : suite de lancements sans interruption de la fenêtre ; durée d'un épisode : du premier lancement à la fin
  de la dernière fenêtre ;
- suiveurs réalisés : partenaires qui marquent un receveur pour le pressing (`followed`), par pas d'épisode actif
  avec porteur adverse ; receveurs proches : coéquipiers de champ du porteur à `FOLLOW_M` ou moins ;
- récupération dans le tiers adverse : le ballon passe d'un porteur à un porteur de l'autre équipe sans ballon mort,
  à plus de 70 m de son propre but (définition du `L08b`).

Usage (PC) :
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l171_sonde_base_pressing.py 100 --processus 18 --json f.json
  analyse seule : ... l171_sonde_base_pressing.py --analyse f.json"""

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
from collections import Counter, defaultdict  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import consignes  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.condition import effective_rating  # noqa: E402
from v2engine.defense import FOLLOW_M, TRIGGER_S, follow_probability, own_goal  # noqa: E402

THIRD_M = 70.0


def _other(team: str) -> str:
    return "away" if team == "home" else "home"


class Probe:
    def __init__(self, followers: bool) -> None:
        self.followers = followers
        self.c = {"home": Counter(), "away": Counter()}
        self.in_counter = False
        self.until = {"home": -1e9, "away": -1e9}
        self.episode_start = {"home": None, "away": None}
        self.roles = None
        self.players: dict[str, dict] = {}  # joueur -> {équipe, teamwork, p, tirages, engagés}
        self.last: tuple[str, str, float] | None = None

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

        def wrapped(self, team, players, now_s, excluded=frozenset()):
            active = self.trigger_until.get(team, -1e9) > now_s
            real(self, team, players, now_s, excluded)
            probe.roles = self
            c = probe.c[team]
            c["contre-pressings" if probe.in_counter else "pressings déclencheurs"] += 1
            c["relances"] += active
            c["relances (contre-pressing)"] += active and probe.in_counter
            if not active:
                if probe.episode_start[team] is not None:  # épisode précédent clos à sa fin de fenêtre
                    c["durée des épisodes (s)"] += probe.until[team] - probe.episode_start[team]
                probe.episode_start[team] = now_s
                c["épisodes"] += 1
            probe.until[team] = now_s + TRIGGER_S
            for p in players:
                if p.team != team or p.poste == "GK":
                    continue
                c["joueurs de champ"] += 1
                if p.name in excluded:
                    c["exclus"] += 1
                    continue
                prob = follow_probability(p)
                engaged = bool(self.follows.get(p.name))
                c["éligibles"] += 1
                c["engagés"] += engaged
                c["somme des probabilités"] += prob
                rec = probe.players.setdefault(p.name, {"équipe": team, "teamwork": effective_rating(p, "Teamwork"),
                                                        "p": prob, "tirages": 0, "engagés": 0})
                rec["tirages"] += 1
                rec["engagés"] += engaged
                if not probe.followers:
                    self.follows[p.name] = False
        return wrapped

    def observer(self, now_s, players, ball, scoring_team):
        if ball.restart is not None or scoring_team is not None:
            self.last = None
            return
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        if holder is None:
            return
        dfd = _other(holder.team)
        if self.until[dfd] > now_s and self.roles is not None:
            c = self.c[dfd]
            c["pas d'épisode"] += 1
            team_names = {p.name for p in players if p.team == dfd}
            c["suiveurs réalisés"] += sum(1 for name in self.roles.followed if name in team_names)
            c["engagés disponibles"] += sum(1 for p in players if p.team == dfd and p.poste != "GK"
                                            and self.roles.follows.get(p.name))
            c["receveurs proches"] += sum(1 for p in players if p.team == holder.team and p is not holder
                                          and p.poste != "GK" and p.position.distance_to(holder.position) <= FOLLOW_M)
        depth = abs(holder.position.x - own_goal(holder.team).x)
        if self.last is not None and self.last[0] != holder.name and self.last[1] != holder.team:
            self.c[holder.team]["récupérations"] += 1
            self.c[holder.team]["récupérations tiers adverse"] += depth > THIRD_M
        self.last = (holder.name, holder.team, depth)

    def close(self) -> None:
        for team in ("home", "away"):
            if self.episode_start[team] is not None:
                self.c[team]["durée des épisodes (s)"] += self.until[team] - self.episode_start[team]


def _play_once(i: int, followers: bool) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe(followers)
    cls = defense_module.DefensiveRoles
    real = (cls._counter_press, cls.start_team_press)
    assert not consignes.STYLE_LEVERS, "style Pressing actif : interdit au L171 (DEC-131)"
    cls._counter_press, cls.start_team_press = probe.counter_press(real[0]), probe.start_team_press(real[1])
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0, observer=probe.observer)
    finally:
        cls._counter_press, cls.start_team_press = real
    probe.close()
    teams = {side: {"club": (home if side == "home" else away).name, **probe.c[side]} for side in ("home", "away")}
    return {"empreinte": fingerprint(trace), "équipes": teams, "joueurs": probe.players if followers else {}}


def play(i: int) -> dict:
    return {"match": i, "moteur": _play_once(i, True), "sans suiveurs": _play_once(i, False)}


# --- analyse ---------------------------------------------------------------------------------------------------------

def _ratio(a, b):
    return a / b if b else math.nan


def _paired(results, metric):
    diffs, before, after = [], [], []
    for m in results:
        for side in ("home", "away"):
            a, b = metric(m["moteur"]["équipes"][side]), metric(m["sans suiveurs"]["équipes"][side])
            after.append(a)
            before.append(b)
            diffs.append(a - b)
    n = len(diffs)
    mean, sd = statistics.fmean(diffs), statistics.stdev(diffs)
    return n, statistics.fmean(before), statistics.fmean(after), mean, sd


def analyse(results: list[dict]) -> None:
    n = len(results)
    tot = Counter()
    for m in results:
        for t in m["moteur"]["équipes"].values():
            tot.update({k: v for k, v in t.items() if k != "club"})
    teams = 2 * n
    launches = tot["pressings déclencheurs"] + tot["contre-pressings"]
    print(f"matchs : {n} (moteur tel quel ; bras « sans suiveurs » pour la pente de Q4)")
    print("-- Q1 : engagement")
    print(f"   part des éligibles engagés : {_ratio(tot['engagés'], tot['éligibles']):.3f} ; probabilité moyenne au "
          f"tirage : {_ratio(tot['somme des probabilités'], tot['éligibles']):.3f}")
    print(f"   exclus : {_ratio(tot['exclus'], tot['joueurs de champ']):.3f} des joueurs de champ au lancement")
    players = {}
    for m in results:
        for name, r in m["moteur"]["joueurs"].items():
            key = (name, r["équipe"] == "home" and m["moteur"]["équipes"]["home"]["club"] or m["moteur"]["équipes"]["away"]["club"])
            acc = players.setdefault(key, {"tw": [], "p": [], "tirages": 0, "engagés": 0})
            acc["tw"].append(r["teamwork"])
            acc["p"].append(r["p"])
            acc["tirages"] += r["tirages"]
            acc["engagés"] += r["engagés"]
    tws = [statistics.fmean(a["tw"]) for a in players.values()]
    ps = [statistics.fmean(a["p"]) for a in players.values()]
    q = statistics.quantiles(tws, n=10)
    print(f"   Teamwork effectif des joueurs de champ tirés ({len(tws)} joueurs) : médiane {statistics.median(tws):.1f}, "
          f"déciles 1 et 9 : {q[0]:.1f} / {q[8]:.1f}, moyenne {statistics.fmean(tws):.1f}")
    print(f"   probabilité d'engagement par joueur : médiane {statistics.median(ps):.3f}, min {min(ps):.3f}, max {max(ps):.3f}")
    bands = Counter()
    for tw, p in zip(tws, ps):
        band = "moins de 50" if tw < 50 else "50-61" if tw < 62 else "62-69" if tw < 70 else "70-79" if tw < 80 else "80 et plus"
        bands[band] += 1
    print("   joueurs par tranche de Teamwork : " + ", ".join(f"{k} {v}" for k, v in sorted(bands.items())))
    print("-- Q2 : par club (moyenne des matchs)")
    clubs = defaultdict(Counter)
    for m in results:
        for t in m["moteur"]["équipes"].values():
            clubs[t["club"]].update({k: v for k, v in t.items() if k != "club"})
    rows = sorted(((_ratio(c["somme des probabilités"], c["éligibles"]), _ratio(c["engagés"], c["éligibles"]), name)
                   for name, c in clubs.items()), reverse=True)
    for p, e, name in rows:
        print(f"   {name} : probabilité moyenne {p:.3f}, part engagée {e:.3f}")
    print(f"   écart entre le plus et le moins collectif : {rows[0][0] - rows[-1][0]:.3f} (probabilité), "
          f"{rows[0][1] - rows[-1][1]:.3f} (part engagée)")
    print("-- Q3 : relances ou épisodes")
    print(f"   pressings lancés par équipe et par match : {launches / teams:.1f} (déclencheurs "
          f"{tot['pressings déclencheurs'] / teams:.1f}, contre-pressings {tot['contre-pressings'] / teams:.1f})")
    print(f"   part lancée pendant un épisode actif (relances) : {_ratio(tot['relances'], launches):.3f} ; "
          f"dont contre-pressings : {_ratio(tot['relances (contre-pressing)'], tot['relances']):.3f}")
    print(f"   épisodes distincts par équipe et par match : {tot['épisodes'] / teams:.1f} ; durée moyenne "
          f"{_ratio(tot['durée des épisodes (s)'], tot['épisodes']):.1f} s ; temps en épisode par match "
          f"{tot['durée des épisodes (s)'] / teams / 60:.1f} min ; tirages par joueur et par épisode "
          f"{_ratio(launches, tot['épisodes']):.2f}")
    print(f"   par pas d'épisode avec porteur adverse : engagés disponibles {_ratio(tot['engagés disponibles'], tot['pas d\'épisode']):.2f}, "
          f"receveurs proches {_ratio(tot['receveurs proches'], tot['pas d\'épisode']):.2f}, suiveurs réalisés "
          f"{_ratio(tot['suiveurs réalisés'], tot['pas d\'épisode']):.2f}")
    print("-- Q4 : pente des récupérations dans le tiers adverse (moteur - sans suiveurs, par équipe)")
    nn, b, a, mean, sd = _paired(results, lambda t: t["récupérations tiers adverse"])
    half = 1.96 * sd / math.sqrt(nn)
    print(f"   récupérations tiers adverse : {b:.3f} -> {a:.3f}, écart {mean:+.3f} IC95 [{mean - half:+.3f} ; {mean + half:+.3f}], "
          f"écart-type de l'écart apparié {sd:.3f} (n = {nn})")
    nn2, b2, a2, mean2, sd2 = _paired(results, lambda t: t["récupérations"])
    print(f"   récupérations : {b2:.2f} -> {a2:.2f}, écart {mean2:+.2f} (n = {nn2})")
    base = _ratio(tot["engagés"], tot["éligibles"])
    slope = mean / base if base else math.nan
    print(f"   pente supposée linéaire : {slope:.3f} récupération haute par équipe et par match pour 1,0 d'engagement")


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=2)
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
