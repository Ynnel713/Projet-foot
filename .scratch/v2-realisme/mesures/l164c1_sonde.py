r"""Sonde du `L164c1` (mesure seule ; contrat à la fiche, écrit avant la série).

Enveloppes sans tirage et sans effet : chaque original est appelé une fois, avec ses propres arguments, et son résultat
est rendu tel quel. La sonde copie les situations de choix (échantillon régulier) ; tout est jugé ensuite, hors match,
par `l164c1_analyse.py`. Sont suivis à chaque pas : la règle du titulaire rejouée (D-44), les départs au pressing
d'équipe (D-22) et les demi-tours après une prise de rôle.

  .venv\Scripts\python.exe .scratch\v2-realisme\mesures\l164c1_sonde.py 100 --processus 18 \
      --sortie .scratch\v2-realisme\mesures\L164c1-serie-100.pkl.gz \
      --empreintes .scratch\v2-realisme\mesures\L54a2-cand-grappes-100.json"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..")))
sys.path.insert(1, os.path.abspath(os.path.join(HERE, "..", "..", "..", "src")))

import scripts.processus  # noqa: E402,F401  (en premier : un seul fil de calcul numérique, L159)

import argparse  # noqa: E402
import copy  # noqa: E402
import gzip  # noqa: E402
import json  # noqa: E402
import linecache  # noqa: E402
import math  # noqa: E402
import pickle  # noqa: E402
import random  # noqa: E402
import time  # noqa: E402
from collections import Counter  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import anticipation, cerveau, defense, freinage, gardien, match, movement  # noqa: E402
from v2engine.anticipation import READING_LANE_M, loose_ball_target, reaction_delay_s  # noqa: E402
from v2engine.defense import (COMPENSATION, COUVERTURE, MARQUAGE, PRESSEUR, DefensiveRoles,  # noqa: E402
                              own_goal)
from v2engine.geometry import Vec2  # noqa: E402
from v2engine.movement import time_to_reach_s  # noqa: E402

time_to_meet_s = getattr(movement, "time_to_meet_s", None)  # presseur seul, depuis le `L164d` ; absent d'un moteur d'avant
from v2engine.portee import LEG_REACH_M  # noqa: E402

FAMILIES = ("presseur", "couvreur", "sortie couverte", "compensation", "chasseur", "dans le dos", "lecteur", "gardien")
# un appel sur N, fixé à l'essai avant la série (environ 40 décisions par famille et par match) ; nombres premiers : pas
# d'accord avec l'alternance des équipes ou des joueurs
EVERY = {"presseur": 1103, "couvreur": 653, "sortie couverte": 17011, "compensation": 1499, "chasseur": 953, "dans le dos": 373, "lecteur": 113,
         "gardien": 17}
RETURN_S = 2.0  # reprise : le titulaire revient en 2 s ou moins (contrat)
TURN_WINDOW_S = 1.0  # demi-tour dans la seconde (contrat)
TURN_MIN_MPS = movement.LATERAL_FREE_MPS  # sous cette vitesse, le joueur pivote librement (moteur)


def kept_momentum_s(player, point: Vec2, delay: float, law=time_to_reach_s) -> float:
    """Temps d'arrivée si le joueur garde son élan pendant `delay`, puis suit `law`. S'il passe à portée de jambe du
    point pendant ce délai, il y est à cet instant."""
    v, rel = player.velocity, point - player.position
    square = v.x * v.x + v.y * v.y
    if square > 0.0:
        t = min(delay, (rel.x * v.x + rel.y * v.y) / square)
        if t > 0.0 and (rel - v * t).length() <= LEG_REACH_M:
            return t
    moved = copy.copy(player)
    moved.position = player.position + v * delay
    return delay + law(moved, point)


class Shadow:
    """Règle du titulaire (`L117`) rejouée à blanc à chaque pas, sous un modèle du délai. `speed` (`L164d`) : vitesse du porteur
    pressé, lue par le seul modèle « actuelle » ; « élan gardé » reste au point fixe (information du `L164c1`)."""

    def __init__(self, delayed, meets=False):
        self.delayed, self.meets, self.holder, self.history = delayed, meets, {}, {}
        self.calls = self.changes = self.returns = self.same = self.ousted = 0
        self.ousting = set()

    def holds(self, kept, best, point: Vec2, speed) -> bool:
        if self.meets and speed is not None:
            return time_to_meet_s(kept, point, speed) <= time_to_meet_s(best, point, speed) + reaction_delay_s(best)
        return time_to_reach_s(kept, point) <= self.delayed(best, point)

    def one_step(self, key, held: str | None, free, point: Vec2, best, real: str, speed=None) -> None:
        """Le modèle délogerait-il le titulaire RÉEL là où le moteur le garde ? Une suite de pas compte une fois."""
        kept = next((p for p in free if p.name == held), None)
        out = kept is not None and real == held and best.name != held \
            and not self.holds(kept, best, point, speed)
        self.ousted += out and key not in self.ousting
        (self.ousting.add if out else self.ousting.discard)(key)

    def step(self, key, held: str | None, free, point: Vec2, best, now_s: float, real: str,
             speed=None) -> None:
        self.one_step(key, held, free, point, best, real, speed)
        known = held is not None
        name = self.holder.get(key) if known else None
        incumbent = next((p for p in free if p.name == name), None)
        chosen = best
        if incumbent is not None and self.holds(incumbent, best, point, speed):
            chosen = incumbent
        self.calls += 1
        self.same += chosen.name == real
        if name is not None and chosen.name != name:
            self.changes += 1
            left = self.history.setdefault(key, {})
            self.returns += now_s - left.get(chosen.name, -math.inf) <= RETURN_S
            left[name] = now_s
        elif not known:
            self.history.pop(key, None)
        self.holder[key] = chosen.name


def shadows() -> dict:
    return {"actuelle": Shadow(lambda p, at: time_to_reach_s(p, at) + reaction_delay_s(p), meets=True),
            "élan gardé": Shadow(lambda p, at: kept_momentum_s(p, at, reaction_delay_s(p)))}


class Probe:
    def __init__(self, every: dict):
        self.every, self.calls, self.kept, self.mismatch = every, Counter(), [], Counter()
        self.shadow = {family: shadows() for family in ("presseur", "couvreur", "chasseur")}
        self.now_s, self.ball, self.gap = 0.0, None, None
        self.presses, self.press = [], {}  # D-22 : épisodes, épisode en cours par équipe
        self.roles, self.turning, self.turns, self.period = {}, [], Counter(), None
        self.pool = ()  # noms du dernier groupe où le candidat au pressing est choisi

    def sample(self, family: str) -> bool:
        self.calls[family] += 1
        return self.calls[family] % self.every[family] == 0

    def keep(self, family: str, **record) -> None:
        self.kept.append({"famille": family, "t": self.now_s, "ballon": self.ball, **record})

    def press_pool(self, real):
        def _press_pool(*args):
            out = real(*args)
            self.pool = {p.name for p in out}
            return out
        return staticmethod(_press_pool)

    # presseur, couvreur -----------------------------------------------------------------------------------------------
    def keep_role(self, real):
        def _keep(roles, previous, role, mate, free, point, best, *speed):
            out = real(roles, previous, role, mate, free, point, best, *speed)
            run = speed[0] if speed else None
            family = {PRESSEUR: "presseur", COUVERTURE: "couvreur"}.get(role)
            if family is not None:
                held = previous.get((role, mate))
                for shadow in self.shadow[family].values():
                    shadow.step((id(roles), role, mate), held, free, point, best, self.now_s, out.name, run)
                if self.sample(family):
                    self.keep(family, joueurs=[copy.copy(p) for p in free], point=point, titulaire=held, retenu=out.name,
                              # titulaire hors zone : gardé possible, mais jamais candidat (`DefensiveRoles.update`)
                              **({"hors": held} if role == PRESSEUR and held not in self.pool else {}),
                              **({} if run is None else {"vitesse": run}))
            return out
        return _keep

    # sortie couverte, compensation : dans les deux fonctions, le premier temps lu est l'échéance de l'attaquant, les suivants les siens
    def gap_test(self, real, label: str):
        def wrapped(roles, *args, **kwargs):
            compensation = label == "compensation"  # arguments : (players, ball, holder, team, goal, free, bloc, previous...)
            before, self.gap = self.gap, {"où": label, "échéance": None, "libre": kwargs.get("incumbent", False),
                                          "équipe": args[3] if compensation else args[0].team}
            try:
                return real(roles, *args, **kwargs)
            finally:
                self.gap = before
        return wrapped

    def arrival(self, real):
        def arrival_time_s(player, point, *velocity):
            out = real(player, point, *velocity)
            gap = self.gap
            if gap is not None:
                if player.team != gap["équipe"]:
                    gap["échéance"] = player  # l'attaquant qui menace la place
                elif self.sample(gap["où"]):
                    # compensation : le titulaire du trou ne paie pas son délai, les autres si ; lu à la ligne appelante
                    caller = sys._getframe(1)
                    line = linecache.getline(caller.f_code.co_filename, caller.f_lineno)
                    free = gap["libre"] if gap["où"] == "sortie couverte" else "reaction_delay_s" not in line
                    self.keep(gap["où"], joueurs=[copy.copy(player), copy.copy(gap["échéance"])], point=point,
                              délai=0.0 if free else reaction_delay_s(player))
            return out
        return arrival_time_s

    # chasseur ---------------------------------------------------------------------------------------------------------
    def chasers(self, real):
        def designate_chasers(ball, players):
            out = real(ball, players)
            for team, name in out.items():
                field = [p for p in players if p.team == team and p.poste != "GK"]
                best = min(field, key=lambda p: (time_to_reach_s(p, ball.position), p.name))
                held = ball.chasers.get(team)
                for shadow in self.shadow["chasseur"].values():
                    shadow.step(team, held, field, ball.position, best, self.now_s, name)
                if self.sample("chasseur"):
                    self.keep("chasseur", joueurs=[copy.copy(p) for p in field], point=ball.position, titulaire=held,
                              retenu=name)
            return out
        return designate_chasers

    # receveur pris dans le dos ----------------------------------------------------------------------------------------
    def pinned(self, real):
        def pinned_from_behind(receiver, point, opponents, remaining_s, contact_m, reacted_s=0.0):
            out = real(receiver, point, opponents, remaining_s, contact_m, reacted_s)
            if self.sample("dans le dos"):
                goal, rivals, near = own_goal("away" if receiver.team == "home" else "home"), [], False
                for p in opponents:
                    d = p.position - point
                    if p.poste == "GK" or d.x * (goal.x - point.x) + d.y * (goal.y - point.y) <= 0.0:
                        continue
                    near = near or d.length() <= contact_m
                    if d.length() > contact_m and remaining_s > 0.0:
                        rivals.append((copy.copy(p), point + d * (contact_m / d.length()),
                                       max(0.0, reaction_delay_s(p) - reacted_s)))
                self.keep("dans le dos", rivaux=rivals, contact=near, reste=remaining_s, retenu=out)
            return out
        return pinned_from_behind

    # lecteur de passe -------------------------------------------------------------------------------------------------
    def reading(self, real):
        def reading_point(start, velocity, aim, opponent):
            out = real(start, velocity, aim, opponent)
            path = aim - start
            length, speed = path.length(), velocity.length()
            if length >= 1e-9 and speed >= 1e-9:
                u, rel = path * (1.0 / length), opponent.position - start
                along = min(length, max(0.0, rel.x * u.x + rel.y * u.y))
                point = start + u * along
                if opponent.position.distance_to(point) <= READING_LANE_M and self.sample("lecteur"):
                    self.keep("lecteur", joueurs=[copy.copy(opponent)], point=point,
                              reste=freinage.travel_time_s(along, speed), retenu=out is not None)
            return out
        return reading_point

    # sortie du gardien (première condition de `race`) -----------------------------------------------------------------
    def race(self, real):
        def race(player, ball, players, engaged=False):
            out = real(player, ball, players, engaged)
            if engaged:  # déjà sorti : `race` ne lit pas la première condition
                return out
            point, note = loose_ball_target(player, ball.position, ball.velocity), gardien.rushing_out(player)
            if point.distance_to(own_goal(player.team)) <= gardien.rush_max_from_goal_m(note) and self.sample("gardien"):
                rivals = [copy.copy(p) for p in players if p.team != player.team and p.poste != "GK"]
                self.keep("gardien", joueurs=[copy.copy(player)] + rivals, point=point, marge=gardien.rush_margin_s(note),
                          temps=(out.keeper_s, out.rival_s))
            return out
        return race

    # départs au pressing d'équipe (D-22) ------------------------------------------------------------------------------
    def team_press(self, real):
        def start_team_press(roles, team, players, now_s, excluded=frozenset()):
            if roles.trigger_until.get(team, 0.0) <= now_s:  # ouvre un épisode ; sinon, relance
                # joueurs de champ à l'ouverture : position, vitesse, distance au ballon, délai ; puis, à la fin du délai
                # de chacun, l'écart avec ce qu'il aurait fait en gardant son élan
                self.press[team] = {"t": now_s, "contre-pressing": bool(excluded), "départs": {}, "presseurs": set(),
                                    "écarts": {}, "complet": False, "rôles": id(roles),
                                    "départ de": {p.name: (p.position, p.velocity, p.position.distance_to(self.ball),
                                                           reaction_delay_s(p))
                                                  for p in players if p.team == team and p.poste != "GK"}}
                self.presses.append(self.press[team])
            return real(roles, team, players, now_s, excluded)
        return start_team_press

    def update(self, real):
        def update(roles, players, ball, bloc, now_s, situations=None, memory=None):
            self.now_s, self.ball = now_s, ball.position
            out = real(roles, players, ball, bloc, now_s, situations, memory)
            by_name = {p.name: p for p in players}
            for name in roles.followed:
                player = by_name.get(name)
                episode = self.press.get(player.team) if player is not None else None
                if episode is not None and roles.trigger_until.get(player.team, 0.0) > now_s:
                    episode["départs"].setdefault(name, (now_s - episode["t"], reaction_delay_s(player)))
            for episode in self.press.values():
                self._moved(episode, roles, by_name, now_s)
            self._half_turns(roles, by_name, now_s)
            return out
        return update

    def _moved(self, episode: dict, roles, by_name: dict, now_s: float) -> None:
        if episode["complet"] or episode["rôles"] != id(roles):  # mi-temps passée : épisode abandonné
            return
        since = now_s - episode["t"]
        for name, (position, velocity, _, delay) in episode["départ de"].items():
            if name in episode["écarts"] or name not in by_name:
                continue
            if since >= delay - 1e-9:
                episode["écarts"][name] = by_name[name].position.distance_to(position + velocity * since)
            elif name in roles.assignments and roles.assignments[name].role == PRESSEUR:
                episode["presseurs"].add(name)
        episode["complet"] = len(episode["écarts"]) == len(episode["départ de"])

    def _half_turns(self, roles, by_name: dict, now_s: float) -> None:
        if id(roles) != self.period:  # mi-temps : positions et vitesses remises à neuf
            self.period, self.turning, self.roles = id(roles), [], {}
        still = []
        for name, role, start, until in self.turning:
            player = by_name.get(name)
            if player is None:
                continue
            v = player.velocity
            if v.x * start.x + v.y * start.y < 0.0:  # plus d'un quart de tour ; un arrêt n'en est pas un
                self.turns[(role, "demi-tour")] += 1
            elif now_s < until - 1e-9:
                still.append((name, role, start, until))
            elif v.x == 0.0 and v.y == 0.0:
                self.turns[(role, "arrêt")] += 1
        self.turning = still
        roles_now = {n: (a.role, a.mate) for n, a in roles.assignments.items()
                     if a.role in (PRESSEUR, COUVERTURE, COMPENSATION, MARQUAGE)}
        for name, taken in roles_now.items():
            v = by_name[name].velocity
            if self.roles.get(name) != taken and v.length() >= TURN_MIN_MPS:
                self.turns[(taken[0], "prises")] += 1
                self.turning.append((name, taken[0], v, now_s + TURN_WINDOW_S))
        self.roles = roles_now

    def result(self) -> dict:
        return {"décisions": self.kept, "appels": dict(self.calls), "pressings": self.presses, "tours": dict(self.turns),
                "titulaires": {f: {k: (s.calls, s.same, s.changes, s.returns, s.ousted) for k, s in v.items()}
                               for f, v in self.shadow.items()}}


def patches(probe: Probe) -> list:
    return [(DefensiveRoles, "_press_pool", probe.press_pool(DefensiveRoles._press_pool)),
            (DefensiveRoles, "_keep", probe.keep_role(DefensiveRoles._keep)),
            (DefensiveRoles, "_leaves_uncovered", probe.gap_test(DefensiveRoles._leaves_uncovered, "sortie couverte")),
            (DefensiveRoles, "_compensate", probe.gap_test(DefensiveRoles._compensate, "compensation")),
            (DefensiveRoles, "start_team_press", probe.team_press(DefensiveRoles.start_team_press)),
            (DefensiveRoles, "update", probe.update(DefensiveRoles.update)),
            (defense, "arrival_time_s", probe.arrival(defense.arrival_time_s)),
            (match, "designate_chasers", probe.chasers(match.designate_chasers)),
            (match, "pinned_from_behind", probe.pinned(match.pinned_from_behind)),
            (anticipation, "reading_point", probe.reading(anticipation.reading_point)),
            (gardien, "race", probe.race(gardien.race))]


def play(job: tuple) -> dict:
    i, minutes, every = job
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe(every)
    saved = [(where, name, where.__dict__[name]) for where, name, _ in patches(probe)]
    for where, name, wrapped in patches(probe):
        setattr(where, name, wrapped)
    started = time.time()
    try:
        random.seed(AUDIT_SEED + i)
        trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=minutes)
    finally:
        for where, name, original in saved:
            setattr(where, name, original)
    return {"match": i, "empreinte": fingerprint(trace), "secondes": time.time() - started, **probe.result()}


def bare(job: tuple) -> str:
    i, minutes, _ = job
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    random.seed(AUDIT_SEED + i)
    return fingerprint(match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)],
                                            duration_minutes=minutes))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("matchs", type=int)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--processus", type=int, default=18)
    parser.add_argument("--minutes", type=float, default=90.0)
    parser.add_argument("--sortie", required=True)
    parser.add_argument("--empreintes", help="série de référence du moteur nu ; sinon, matchs rejoués sans la sonde")
    args = parser.parse_args()
    jobs = [(i, args.minutes, EVERY) for i in range(args.debut, args.debut + args.matchs)]
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=args.processus) as pool:
        nude = None if args.empreintes else [pool.submit(bare, job) for job in jobs]
        results = list(pool.map(play, jobs))
        if nude is None:
            with open(args.empreintes, encoding="utf-8") as f:
                known = {m["match"]: m["empreinte"] for m in json.load(f)}
        else:
            known = {job[0]: future.result() for job, future in zip(jobs, nude)}
    same = sum(known.get(r["match"]) == r["empreinte"] for r in results)
    with gzip.open(args.sortie, "wb", compresslevel=5) as f:
        pickle.dump(results, f)
    print(f"{len(results)} matchs en {time.time() - t0:.0f} s ; empreintes identiques {same} sur {len(results)}")
    total = Counter()
    for r in results:
        total.update(r["appels"])
    for family in FAMILIES:
        kept = sum(d["famille"] == family for r in results for d in r["décisions"])
        print(f"  {family:14s} {total[family] / len(results):9.0f} appels par match, relevés {kept / len(results):7.1f}")
    return 0 if same == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
