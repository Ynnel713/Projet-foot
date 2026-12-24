r"""Suivi de la ligne près du but (V2, ticket v2-realisme/L191, diagnostic), moteur inchangé.

Lecture seule. Toutes les 0,5 s de jeu en cours, quand un joueur de champ adverse tient le ballon à moins de 25 m (dans
la longueur) du but que l'équipe défend, pour chaque joueur de champ de l'équipe qui défend plus loin de son but que le
ballon : son rôle (`cerveau.Intention.role`, intentions du pas en cours) et, s'il est en « replacement », une seule
cause, dans cet ordre :
- R0 situation avec ballon perçue (il n'a pas encore vu la perte : sa place est celle du bloc avec ballon) ;
- sinon, son avance sur le ballon (dans la longueur) se décompose en quatre termes qui s'additionnent : R1 place du bloc
  sans retard de ligne (référence, ligne du moment) moins le ballon ; R2 retard de Teamwork (place avec le retard de
  ligne `bloc.line_lag_s` moins place sans retard) ; R3 cible décalée (cible de l'intention, erreur de Positioning ou
  ligne de passe lue, moins sa place) ; R4 en route (lui moins sa cible : chemin qui reste à faire). La cause de
  l'instant est le terme le plus grand ; les moyennes des quatre termes sont rapportées.
Les intentions sont celles du pas où elles ont été décidées (enveloppe de `match._step_player`) ; le relevé est fait à
l'observateur du même pas.

Usage (PC) :
  relevé : .venv\Scripts\python.exe -m scripts.sonde_suivi_ligne 100 --processus 18 --json f.json
  analyse : .venv\Scripts\python.exe -m scripts.sonde_suivi_ligne --analyse f.json"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)
from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.graines_validation import check_series
from scripts.mesure_conduite_surface import _print
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from v2engine import bloc as bloc_module
from v2engine import match
from v2engine.movement import reachable_speed_mps

NEAR_M = 25.0
SAMPLE_TICKS = 5
DEFENDERS = ("DC", "LB", "RB", "LWB", "RWB")
REPLACEMENT = "replacement"
SECONDS_PER_MATCH = 95.0
PARALLEL_EFFICIENCY = 0.65


class Probe:
    def __init__(self) -> None:
        self.state: dict = {}
        self.instants = 0
        self.defender_instants = 0  # instants x défenseurs (joueurs des postes de défense, devant ou derrière)
        self.ahead: Counter = Counter()  # (groupe, rôle) -> joueurs-instants devant le ballon
        self.causes: Counter = Counter()  # (groupe, cause) -> joueurs-instants en replacement devant le ballon
        self.terms: list[list] = []  # défenseurs en replacement devant, hors R0 : [R1, R2, R3, R4] (m)
        self.en_route: list[list] = []  # défenseurs R4 : [allure demandée, vitesse, vitesse atteignable, distance, porteur]

    def step_player(self, real):
        probe = self

        def wrapped(p, ball, dt, minute, players=None, runs=None, intentions=None, situations=None, bloc=None,
                    defense=None, *a, **k):
            probe.state.update(intentions=intentions, situations=situations, bloc=bloc)
            return real(p, ball, dt, minute, players, runs, intentions, situations, bloc, defense, *a, **k)
        return wrapped

    def __call__(self, now_s: float, players, ball, scoring_team) -> None:
        intentions, situations, bloc = (self.state.get(k) for k in ("intentions", "situations", "bloc"))
        if (round(now_s * 10) % SAMPLE_TICKS or intentions is None or bloc is None or situations is None
                or ball.restart is not None or ball.set_piece is not None or not ball.holder):
            return
        holder = next((p for p in players if p.name == ball.holder), None)
        if holder is None or holder.poste == "GK":
            return
        team = "away" if holder.team == "home" else "home"
        progress = bloc_module._progress
        b = progress(team, ball.position.x)
        line = bloc.lines.get(team)
        if b >= NEAR_M or line is None:
            return
        self.instants += 1
        for p in players:
            if p.team != team or p.poste == "GK":
                continue
            group = "défenseur" if p.poste in DEFENDERS else "autre"
            if group == "défenseur":
                self.defender_instants += 1
            if progress(team, p.position.x) <= b:
                continue
            it = intentions.get(p.name)
            role = it.role if it is not None else "?"
            self.ahead[(group, role)] += 1
            if role != REPLACEMENT:
                continue
            sit = situations.perceived(p, now_s)
            if sit not in bloc_module._WITHOUT_BALL:
                cause = "R0 situation avec ballon perçue"
            else:
                ref = progress(team, bloc.reference(p, ball.position, sit, now_s).x)
                seen = bloc._line_for(p, now_s)
                no_lag = ref - ((seen - line) if seen is not None else 0.0)
                tgt = progress(team, it.target.x)
                terms = {"R1 place du bloc": no_lag - b, "R2 retard de Teamwork": ref - no_lag,
                         "R3 cible décalée (Positioning, ligne de passe)": tgt - ref,
                         "R4 en route vers sa cible": progress(team, p.position.x) - tgt}
                cause = max(terms, key=terms.get)
                if group == "défenseur":
                    self.terms.append([round(v, 2) for v in terms.values()])
                    if cause.startswith("R4"):
                        self.en_route.append([round(it.intensity, 3), round(p.velocity.length(), 2),
                                              round(reachable_speed_mps(p), 2),
                                              round(p.position.distance_to(it.target), 2),
                                              round(holder.velocity.length(), 2)])
            self.causes[(group, cause)] += 1

    def result(self) -> dict:
        return {"instants": self.instants, "défenseurs-instants": self.defender_instants,
                "devant": [[g, r, n] for (g, r), n in self.ahead.items()],
                "causes": [[g, c, n] for (g, c), n in self.causes.items()], "en route": self.en_route,
                "termes": self.terms}


def play(i: int, duration_minutes: float = 90.0) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    real = match._step_player
    match._step_player = probe.step_player(real)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=probe)
    finally:
        match._step_player = real
    out = {"match": i, "empreinte": fingerprint(trace), **probe.result()}
    del trace
    return out


def _interval(values: list[float]) -> tuple[float, float, float]:
    n = len(values)
    if n == 0:
        return float("nan"), float("nan"), float("nan")
    mean = sum(values) / n
    se = math.sqrt(sum((v - mean) ** 2 for v in values) / (n - 1) / n) if n > 1 else 0.0
    return round(mean, 3), round(mean - 1.96 * se, 3), round(mean + 1.96 * se, 3)


def analyse(results: list[dict]) -> dict:
    instants = sum(r["instants"] for r in results) or 1
    out: dict = {"matchs": len(results), "instants (ballon à moins de 25 m)": instants}
    for group in ("défenseur", "autre"):
        ahead = Counter()
        for r in results:
            for g, role, n in r["devant"]:
                if g == group:
                    ahead[role] += n
        total = sum(ahead.values())
        out[f"{group}s devant le ballon, par instant"] = round(total / instants, 3)
        out[f"   rôles ({group}s devant le ballon, par instant)"] = {
            k: round(v / instants, 3) for k, v in ahead.most_common()}
        shares = [sum(n for g, role, n in r["devant"] if g == group and role == REPLACEMENT)
                  / max(1, sum(n for g, _, n in r["devant"] if g == group)) for r in results
                  if any(g == group for g, _, _ in r["devant"])]
        out[f"   part du replacement parmi les {group}s devant (IC 95 % par match)"] = _interval(shares)
        causes = Counter()
        for r in results:
            for g, c, n in r["causes"]:
                if g == group:
                    causes[c] += n
        rep = sum(causes.values()) or 1
        out[f"   causes ({group}s en replacement devant, part)"] = {k: round(v / rep, 3) for k, v in sorted(causes.items())}
        for cause in sorted(causes):
            per = [sum(n for g, c, n in r["causes"] if g == group and c == cause)
                   / max(1, sum(n for g, _, n in r["causes"] if g == group)) for r in results
                   if any(g == group for g, _, _ in r["causes"])]
            out[f"      {group}s, {cause} (IC 95 % par match)"] = _interval(per)
    terms = [x for r in results for x in r["termes"]]
    if terms:
        names = ("R1 place du bloc", "R2 retard de Teamwork", "R3 cible décalée", "R4 en route")
        out["défenseurs en replacement devant : avance sur le ballon (m, moyenne)"] = round(
            sum(sum(x) for x in terms) / len(terms), 2)
        out["   dont, par terme (m, moyenne)"] = {n: round(sum(x[i] for x in terms) / len(terms), 2)
                                                for i, n in enumerate(names)}
    route = [x for r in results for x in r["en route"]]
    if route:
        def med(i: int) -> float:
            return round(sorted(x[i] for x in route)[len(route) // 2], 2)
        out["défenseurs R4 : allure demandée (part de la vitesse max, médiane)"] = med(0)
        out["défenseurs R4 : vitesse (m/s, médiane) / atteignable / distance à la cible (m) / vitesse du porteur"] = [
            med(1), med(2), med(3), med(4)]
        out["défenseurs R4 : plus lents que le porteur (part)"] = round(sum(x[1] < x[4] for x in route) / len(route), 3)
    return out


def _load(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)["matchs"]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=10)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--minutes", type=float, default=90.0)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    args = parser.parse_args(argv)
    if args.analyse:
        _print(analyse(_load(args.analyse)))
        return
    check_series(args.debut, args.matchs)
    workers = max(1, min(args.processus, args.matchs))
    expected = args.matchs * SECONDS_PER_MATCH / (1 if workers == 1 else workers * PARALLEL_EFFICIENCY) / 60.0
    print(f"{args.matchs} matchs, {workers} processus : environ {expected:.0f} min", flush=True)
    started = time.perf_counter()
    indices = range(args.debut, args.debut + args.matchs)
    if workers == 1:
        results = [play(i, args.minutes) for i in indices]
    else:
        with ProcessPoolExecutor(workers) as pool:
            results = list(pool.map(play, indices, [args.minutes] * args.matchs))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"matchs": results}, f, ensure_ascii=False)
    out = analyse(results)
    out["durée (min)"] = round((time.perf_counter() - started) / 60.0, 1)
    _print(out)


if __name__ == "__main__":
    main(sys.argv[1:])
