r"""Sonde du `L175`, palier d'entrée (garde-fou du ticket, réserve A1 de l'expert au `L171`) : combien de joueurs pressent
**réellement** ensemble pendant un pressing d'équipe, à chaque pas (et non en cumul depuis le lancement, comme la lecture
C du `L171`). Moteur inchangé : lecture seule, aucun tirage ajouté (enveloppe de `DefensiveRoles.update`).

Définitions (déclarées avant la série, ticket `L175`, section « Palier d'entrée ») : à chaque pas où l'équipe T a un
pressing d'équipe actif (`trigger_until[T]` au-delà de l'instant) et où l'adversaire a un porteur, après la mise à jour
des rôles :
- presseurs : joueurs de T au rôle `PRESSEUR` ;
- suiveurs actifs : joueurs de T au rôle `MARQUAGE` dont `followed[nom]` est le partenaire marqué (suiveur du pressing
  d'équipe à ce pas) ;
- engagés : presseurs + suiveurs actifs ; part réellement engagée : engagés / joueurs de champ de T ;
- receveurs proches : coéquipiers de champ du porteur à `FOLLOW_M` ou moins ; non marqués : sans aucun rôle de T sur eux ;
- volontaires libres : joueurs de T au tirage d'engagement positif (`follows`) sans rôle à ce pas.
Par moitié du porteur (moitié adverse / propre, comme au `L172`).

Usage (PC) :
  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l175_sonde_engagement.py 100 --processus 18 --json f.json
  analyse seule : ... --analyse f.json [--empreintes L182-sonde-100.json]"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
sys.path.insert(1, os.path.abspath(os.path.join(HERE, "..", "..", "..", "src")))
sys.path.insert(2, HERE)

import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul numérique, L159)

import argparse  # noqa: E402
import json  # noqa: E402
import random  # noqa: E402
import time  # noqa: E402
from collections import defaultdict  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

import l172_sonde_couvreur as l172  # noqa: E402
from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import defense as defense_module  # noqa: E402
from v2engine import match  # noqa: E402
from v2engine.defense import FOLLOW_M, MARQUAGE, PRESSEUR, own_goal  # noqa: E402
from v2engine.geometry import PITCH_LENGTH_M, Vec2  # noqa: E402

FIELDS = ("pas", "joueurs de champ", "presseurs", "suiveurs", "receveurs proches", "receveurs proches non marqués",
          "volontaires libres")
MAX_ENGAGED = 11


class Probe:
    def __init__(self) -> None:
        self.sums: dict[str, list[float]] = defaultdict(lambda: [0.0] * len(FIELDS))  # moitié -> sommes
        self.hist: dict[str, list[int]] = defaultdict(lambda: [0] * MAX_ENGAGED)  # moitié -> pas par nombre d'engagés

    def step(self, roles, players, ball, now_s) -> None:
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        if holder is None:
            return
        team = "away" if holder.team == "home" else "home"
        if roles.trigger_until.get(team, 0.0) <= now_s:
            return
        goal = own_goal(team)
        half = l172.PROPRE if holder.position.distance_to(Vec2(goal.x, holder.position.y)) <= PITCH_LENGTH_M / 2.0 \
            else l172.ADVERSE
        mine = [p for p in players if p.team == team and p.poste != "GK"]
        names = {p.name for p in mine}
        pressers = followers = 0
        for name, a in roles.assignments.items():
            if name not in names:
                continue
            if a.role == PRESSEUR:
                pressers += 1
            elif a.role == MARQUAGE and roles.followed.get(name) == a.mate:
                followers += 1
        marked = {a.mate for n, a in roles.assignments.items() if n in names}
        near = [p for p in players if p.team == holder.team and p.name != holder.name and p.poste != "GK"
                and p.position.distance_to(holder.position) <= FOLLOW_M]
        free_volunteers = sum(1 for p in mine if roles.follows.get(p.name) and p.name not in roles.assignments)
        row = (1, len(mine), pressers, followers, len(near), sum(1 for p in near if p.name not in marked),
               free_volunteers)
        acc = self.sums[half]
        for k, v in enumerate(row):
            acc[k] += v
        self.hist[half][min(MAX_ENGAGED - 1, pressers + followers)] += 1

    def update(self, real):
        probe = self

        def wrapped(self, players, ball, bloc, now_s, situations=None, memory=None):
            real(self, players, ball, bloc, now_s, situations, memory)
            probe.step(self, players, ball, now_s)
        return wrapped


def play(i: int) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    cls = defense_module.DefensiveRoles
    real = cls.update
    cls.update = probe.update(real)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=90.0)
    finally:
        cls.update = real
    return {"match": i, "empreinte": fingerprint(trace), "sommes": dict(probe.sums), "histogramme": dict(probe.hist)}


# --- lecture -------------------------------------------------------------------------------------------------------

def analyse(results: list[dict], prints: str | None = None) -> None:
    print(f"matchs : {len(results)}")
    if prints:
        with open(prints, encoding="utf-8") as f:
            data = json.load(f)
        rows = data["matchs"] if isinstance(data, dict) else data
        ref = {m["match"]: m["empreinte"] for m in rows}
        same = sum(1 for m in results if ref.get(m["match"]) == m["empreinte"])
        print(f"empreintes identiques à la référence ({os.path.basename(prints)}) : {same} / {len(results)}")
    for half in (l172.ADVERSE, l172.PROPRE, None):
        label = half or "les deux moitiés"
        keys = [half] if half else [l172.ADVERSE, l172.PROPRE]
        tot = [sum(m["sommes"].get(k, [0] * len(FIELDS))[j] for m in results for k in keys) for j in range(len(FIELDS))]
        steps = tot[0]
        if not steps:
            continue
        print(f"\n== {label} : {int(steps)} pas de pressing d'équipe avec porteur adverse ({steps / 10 / 60 / len(results):.1f} "
              "min par match, deux équipes)")
        for j in range(1, len(FIELDS)):
            print(f"   {FIELDS[j]:32s} {tot[j] / steps:6.2f} par pas")
        engaged = (tot[2] + tot[3]) / steps
        print(f"   engagés (presseurs + suiveurs)   {engaged:6.2f} par pas")
        # part réellement engagée, ratio regroupé et intervalle par grappes (match)
        p = l172._cluster([(sum(m["sommes"].get(k, [0] * len(FIELDS))[2] + m["sommes"].get(k, [0] * len(FIELDS))[3]
                                for k in keys),
                            sum(m["sommes"].get(k, [0] * len(FIELDS))[1] for k in keys)) for m in results])
        print(f"   part réellement engagée          {l172._fmt(p)}   (bande cible 25–40 %)")
        hist = [sum(m["histogramme"].get(k, [0] * MAX_ENGAGED)[n] for m in results for k in keys)
                for n in range(MAX_ENGAGED)]
        print("   pas par nombre d'engagés : " + " ; ".join(f"{n} : {100 * h / steps:.1f} %" for n, h in enumerate(hist)
                                                         if h))
        two_four = sum(hist[2:5]) / steps
        print(f"   part des pas avec 2 à 4 engagés  {100 * two_four:5.1f} %")


def main(argv: list[str]) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=10)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    parser.add_argument("--empreintes")
    args = parser.parse_args(argv)
    if args.analyse:
        with open(args.analyse, encoding="utf-8") as f:
            analyse(json.load(f), args.empreintes)
        return
    started = time.perf_counter()
    indices = list(range(args.debut, args.debut + args.matchs))
    workers = max(1, min(args.processus, args.matchs))
    if workers == 1:
        results = [play(i) for i in indices]
    else:
        with ProcessPoolExecutor(workers) as pool:
            results = list(pool.map(play, indices))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False)
    analyse(results, args.empreintes)
    print(f"durée : {(time.perf_counter() - started) / 60.0:.1f} min")


if __name__ == "__main__":
    main(sys.argv[1:])
