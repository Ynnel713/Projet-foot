r"""Courses des suiveurs du pressing d'équipe (V2, ticket v2-realisme/L08c, sonde d'entrée, DEC-074), moteur inchangé.

Lecture seule. Enveloppes qui rendent le résultat du moteur tel quel : `DefensiveRoles.update` (garde l'instance du
match), `DefensiveRoles._counter_press` et `DefensiveRoles.start_team_press` (nature de l'épisode). Aucun tirage.

À chaque changement de porteur (joueur de champ ou gardien, ballon tenu) pendant un pressing d'équipe actif de l'équipe
qui défend (`trigger_until` dans le futur), pour chaque suiveur engagé (`follows` vrai, joueur de champ) : receveurs
proches = adversaires de champ, porteur exclu, à `FOLLOW_M` ou moins du nouveau porteur. Course de la règle de DEC-074 :
temps d'arrivée du suiveur (`defense.arrival_time_s`, énergie incluse) à son point de marquage côté ballon (à
`marking_distance_m` du receveur, vers le porteur), contre temps de vol de la passe du porteur au receveur
(`freinage.travel_time_s` à `possession.launch_speed_mps` ; `None` : le ballon s'arrête avant, course gagnée). Le
receveur retenu est celui que le suiveur suivait (`followed`) s'il est encore proche, sinon celui où sa marge est la
meilleure. Relevés : marge (vol moins arrivée), famille de poste, fatigue (vitesse atteignable rapportée à la pointe de
Pace), minute, nature de l'épisode (contre-pressing ou déclencheur).

Critère (b) du `L163` (DEC-076) : à chaque pas, ballon tenu par un adversaire, presseur attribué (rôle `PRESSEUR` de
`DefensiveRoles.assignments`) : temps de pressing et changements de presseur pour un même porteur, par minute de
pressing ; taille du groupe de candidats au pressing (`DefensiveRoles._press_pool`, témoin).

Fin d'épisode simulée par la règle : premier changement de porteur de l'épisode où aucun suiveur engagé ne gagne sa
course (durée depuis le début de l'épisode), ou récupération, sinon fin du pressing actuel (5 s).

Moteur qui porte une sortie par condition (`DefensiveRoles.pressing_since` : règle DEC-074 essayée au `L08c`, retirée
par DEC-079 ; gardé pour la mesure d'une règle future) : plus de simulation ;
la durée est celle du moteur (fin lue quand l'équipe quitte `pressing_since` : récupération si elle tient le ballon,
sinon course perdue par tous ; épisodes ouverts au coup de sifflet : « fin du match »). Critère C2 : juste après chaque
`update` où l'équipe qui presse joue ses courses sur un nouveau porteur, chaque suiveur à qui le moteur attribue un
marquage d'un receveur proche du porteur est recompté par la course de cette sonde (marge non positive : violation).
Analyse : médiane, quartiles, 95e centile des durées, part au-delà de 10 s (seuil de C3, DEC-078).

Usage (PC) :
  relevé : .venv\Scripts\python.exe -m scripts.sonde_courses_pressing 10 --processus 10 --json f.json
  analyse : .venv\Scripts\python.exe -m scripts.sonde_courses_pressing --analyse f.json"""

from __future__ import annotations

import argparse
import json
import math
import random
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)
from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.graines_validation import check_series
from scripts.mesure_conduite_surface import _print
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from v2engine import defense as defense_module
from v2engine import match
from v2engine.defense import FOLLOW_M, MARQUAGE, PRESSEUR, arrival_time_s, marking_distance_m
from v2engine.freinage import travel_time_s
from v2engine.geometry import clamp_to_pitch
from v2engine.movement import max_speed_mps, reachable_speed_mps
from v2engine.possession import launch_speed_mps

SECONDS_PER_MATCH = 125.0  # PC, L159
PARALLEL_EFFICIENCY = 0.9
DEFENDERS = frozenset({"DC", "LB", "RB", "LWB", "RWB"})
MIDFIELDERS = frozenset({"MDC", "MC", "MOC", "MG", "MD"})
FATIGUE_BANDS = (0.90, 0.95, 0.98)  # vitesse atteignable / pointe : < 0,90, 0,90-0,95, 0,95-0,98, >= 0,98


def _family(poste: str) -> str:
    return "défenseur" if poste in DEFENDERS else "milieu" if poste in MIDFIELDERS else "attaquant"


def _band(ratio: float) -> str:
    labels = ("< 0,90", "0,90-0,95", "0,95-0,98", ">= 0,98")
    for limit, label in zip(FATIGUE_BANDS, labels):
        if ratio < limit:
            return label
    return labels[-1]


def _marking_spot(receiver, holder, distance: float):
    """Point de marquage côté ballon : à `distance` du receveur, vers le porteur (même construction que le moteur)."""
    to_holder = holder.position - receiver.position
    if to_holder.length() < 1e-9:
        return receiver.position
    return clamp_to_pitch(receiver.position + to_holder.normalized() * min(distance, to_holder.length()))


class Probe:
    def __init__(self) -> None:
        self.defense = None
        self.kind_next = "déclencheur"
        self.last_holder: str | None = None
        self.episodes: dict[str, dict] = {}  # équipe qui presse -> épisode ouvert
        # (minute, famille, fatigue, marge, nature, suivait déjà, ballon s'arrête avant, distance au point, vol)
        self.races: list[tuple] = []
        self.closed: list[tuple] = []  # (nature, durée simulée, fin, changements de porteur, durée actuelle)
        self.no_receiver = 0
        self.press_s = 0.0  # temps de pressing (porteur adverse, presseur attribué)
        self.press_changes = 0  # changements de presseur, même porteur
        self.last_press: tuple[str, str] | None = None  # (porteur, presseur) au pas précédent
        self.last_t: float | None = None
        self.pools: list[int] = []  # taille du groupe de candidats au pressing
        self.c2_checked = 0  # C2 (L08c) : marquages de suiveurs vérifiés au changement de porteur
        self.c2_violations = 0
        self.now_s = 0.0

    def defense_update(self, real):
        probe = self

        def wrapped(self, players, ball, *args, **kwargs):
            probe.defense = self
            before = dict(getattr(self, "press_carrier", {}))
            out = real(self, players, ball, *args, **kwargs)
            if hasattr(self, "pressing_since"):
                probe._check_c2(self, players, ball, before)
            return out
        return wrapped

    def _check_c2(self, d, players, ball, before: dict) -> None:
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        if holder is None:
            return
        team = "away" if holder.team == "home" else "home"
        if team not in d.pressing_since or d.press_carrier.get(team) != holder.name \
                or before.get(team) == holder.name:
            return
        by_name = {p.name: p for p in players}
        for name, a in d.assignments.items():
            f, r = by_name.get(name), by_name.get(a.mate)
            if a.role != MARQUAGE or not d.follows.get(name) or d.followed.get(name) != a.mate or f is None \
                    or r is None or r.poste == "GK" or r.position.distance_to(holder.position) > FOLLOW_M:
                continue
            pass_m = holder.position.distance_to(r.position)
            flight = travel_time_s(pass_m, launch_speed_mps(pass_m))
            self.c2_checked += 1
            if flight is not None and flight - arrival_time_s(f, _marking_spot(r, holder, marking_distance_m(f))) <= 0.0:
                self.c2_violations += 1

    def counter_press(self, real):
        probe = self

        def wrapped(self, *args, **kwargs):
            probe.kind_next = "contre-pressing"
            try:
                return real(self, *args, **kwargs)
            finally:
                probe.kind_next = "déclencheur"
        return wrapped

    def press_pool(self, real):
        probe = self

        def wrapped(*args, **kwargs):
            out = real(*args, **kwargs)
            probe.pools.append(len(out))
            return out
        return wrapped

    def start_team_press(self, real):
        probe = self

        def wrapped(self, team, players, now_s, *args, **kwargs):
            out = real(self, team, players, now_s, *args, **kwargs)
            probe._open(team, now_s, self.trigger_until[team] if hasattr(self, "trigger_until") else math.inf)
            return out
        return wrapped

    def _open(self, team: str, now_s: float, until: float) -> None:
        old = self.episodes.get(team)
        if old is not None:
            self._close(team, now_s, "relancé")
        self.episodes[team] = {"kind": self.kind_next, "t0": now_s, "until": until, "end": None, "changes": 0}

    def _close(self, team: str, now_s: float, why: str) -> None:
        ep = self.episodes.pop(team)
        actual = min(now_s, ep["until"]) - ep["t0"]
        simulated, reason = (ep["end"], "course perdue par tous") if ep["end"] is not None else (actual, why)
        self.closed.append((ep["kind"], simulated, reason, ep["changes"], actual))

    def __call__(self, now_s: float, players, ball, scoring_team) -> None:
        d = self.defense
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        dt = 0.0 if self.last_t is None else now_s - self.last_t
        self.last_t = now_s
        presser = None
        if d is not None and holder is not None:
            presser = next((n for n, a in d.assignments.items() if a.role == PRESSEUR and a.mate == holder.name), None)
        if presser is not None:
            self.press_s += dt
            if self.last_press is not None and self.last_press[0] == holder.name and self.last_press[1] != presser:
                self.press_changes += 1
            self.last_press = (holder.name, presser)
        else:
            self.last_press = None
        self.now_s = now_s
        conditional = d is not None and hasattr(d, "pressing_since")
        for team in list(self.episodes):
            ep = self.episodes[team]
            if holder is not None and holder.team == team:
                self._close(team, now_s, "récupération")
            elif conditional and team not in d.pressing_since:
                self._close(team, now_s, "course perdue par tous")
            elif now_s >= ep["until"]:
                self._close(team, ep["until"], "fin des 5 s")
        if holder is None or holder.name == self.last_holder:
            return
        self.last_holder = holder.name
        team = "away" if holder.team == "home" else "home"
        ep = self.episodes.get(team)
        if d is None or ep is None or ep["end"] is not None:
            return
        ep["changes"] += 1
        receivers = [p for p in players if p.team == holder.team and p.name != holder.name and p.poste != "GK"
                     and p.position.distance_to(holder.position) <= FOLLOW_M]
        followers = [p for p in players if p.team == team and p.poste != "GK" and d.follows.get(p.name)]
        if not receivers:
            self.no_receiver += 1
            return
        any_win = False
        for f in followers:
            distance = marking_distance_m(f)
            best = None
            for r in receivers:
                pass_m = holder.position.distance_to(r.position)
                flight = travel_time_s(pass_m, launch_speed_mps(pass_m))
                spot = _marking_spot(r, holder, distance)
                arrive = arrival_time_s(f, spot)
                margin = math.inf if flight is None else flight - arrive
                was = d.followed.get(f.name) == r.name
                key = (was, margin)
                if best is None or key > best[0]:
                    best = (key, margin, was, flight is None, f.position.distance_to(spot), flight)
            _, margin, was, stops, gap, flight = best
            any_win |= margin > 0.0
            ratio = reachable_speed_mps(f) / max_speed_mps(f.pace)
            self.races.append((now_s / 60.0, _family(f.poste), ratio, None if math.isinf(margin) else margin,
                               ep["kind"], was, stops, gap, flight))
        if followers and not any_win and not conditional:
            ep["end"] = now_s - ep["t0"]

    def result(self) -> dict:
        for team in list(self.episodes):
            self._close(team, self.now_s, "fin du match")
        return {"courses": self.races, "épisodes": self.closed, "sans receveur proche": self.no_receiver,
                "pressing (s)": self.press_s, "changements de presseur": self.press_changes,
                "groupe de presseurs": [sum(self.pools), len(self.pools)],
                "C2 vérifiés": self.c2_checked, "C2 violations": self.c2_violations}


def play(i: int, duration_minutes: float = 90.0) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    cls = defense_module.DefensiveRoles
    real = (cls.update, cls._counter_press, cls.start_team_press, cls._press_pool)
    cls._press_pool = staticmethod(probe.press_pool(real[3]))
    cls.update = probe.defense_update(real[0])
    cls._counter_press = probe.counter_press(real[1])
    cls.start_team_press = probe.start_team_press(real[2])
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=probe)
    finally:
        cls.update, cls._counter_press, cls.start_team_press = real[:3]
        cls._press_pool = staticmethod(real[3])
    out = {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
           "empreinte": fingerprint(trace), "buts": trace.home_goals + trace.away_goals, **probe.result()}
    del trace
    return out


def _ci(k: int, n: int) -> str:
    """Part k/n et son intervalle à 95 % (Wilson)."""
    if not n:
        return "n = 0"
    p, z = k / n, 1.96
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return f"{p:.1%} [{centre - half:.1%} ; {centre + half:.1%}] (n = {n})"


def _won(rows) -> str:
    return _ci(sum(1 for r in rows if r[3] is None or r[3] > 0.0), len(rows))


def _q(values: list[float], unit: str) -> str:
    if len(values) < 4:
        return f"n = {len(values)}"
    q = statistics.quantiles(values, n=4)
    return f"médiane {statistics.median(values):.2f} {unit}, quartiles {q[0]:.2f} / {q[2]:.2f} (n = {len(values)})"


def analyse(results: list[dict]) -> dict:
    races = [tuple(r) for m in results for r in m["courses"]]
    episodes = [tuple(e) for m in results for e in m["épisodes"]]
    out: dict = {"matchs": len(results), "buts par match": round(statistics.fmean(m["buts"] for m in results), 2),
                 "C0 : courses gagnées (suiveurs engagés, changements de porteur)": _won(races),
                 "dont le ballon s'arrête avant le receveur": _ci(sum(r[6] for r in races), len(races)),
                 "changements de porteur sans receveur proche": sum(m["sans receveur proche"] for m in results),
                 "marge vol moins arrivée (finie)": _q([r[3] for r in races if r[3] is not None], "s")}
    for kind in ("contre-pressing", "déclencheur"):
        out[f"courses gagnées, {kind}"] = _won([r for r in races if r[4] == kind])
    for lo, hi in ((0.0, 1.0), (1.0, 3.0), (3.0, 6.0), (6.0, 99.0)):
        out[f"courses gagnées, suiveur à {lo:g}-{hi:g} m de son point"] = _won([r for r in races if lo <= r[7] < hi])
    out["vol de la passe (fini)"] = _q([r[8] for r in races if r[8] is not None], "s")
    out["courses gagnées, receveur déjà suivi"] = _won([r for r in races if r[5]])
    out["courses gagnées, nouveau receveur"] = _won([r for r in races if not r[5]])
    for family in ("attaquant", "milieu", "défenseur"):
        rows = [r for r in races if r[1] == family]
        out[f"{family} : courses gagnées"] = _won(rows)
        for band in ("< 0,90", "0,90-0,95", "0,95-0,98", ">= 0,98"):
            sub = [r for r in rows if _band(r[2]) == band]
            if sub:
                out[f"{family}, fatigue {band}"] = _won(sub)
        for lo, hi in ((0, 15), (75, 95)):
            sub = [r for r in rows if lo <= r[0] < hi]
            out[f"{family}, minutes {lo}-{min(hi, 90)}"] = _won(sub)
    press_min = sum(m["pressing (s)"] for m in results) / 60.0
    changes = [m["changements de presseur"] / (m["pressing (s)"] / 60.0) for m in results if m["pressing (s)"] > 0]
    out["(b) changements de presseur par minute de pressing"] = (
        f"{sum(m['changements de presseur'] for m in results) / press_min:.2f} (moyenne des matchs "
        f"{statistics.fmean(changes):.2f} ± {1.96 * statistics.stdev(changes) / math.sqrt(len(changes)) if len(changes) > 1 else 0:.2f}"
        f" ; {press_min:.0f} min de pressing)")
    if any("C2 vérifiés" in m for m in results):
        out["C2 : suiveurs qui gardent un receveur inatteignable"] = (
            f"{sum(m.get('C2 violations', 0) for m in results)} sur {sum(m.get('C2 vérifiés', 0) for m in results)}"
            " marquages vérifiés au changement de porteur")
    pools = [m["groupe de presseurs"] for m in results]
    out["témoin : taille moyenne du groupe de candidats au pressing"] = round(
        sum(p[0] for p in pools) / max(1, sum(p[1] for p in pools)), 3)
    for kind in ("contre-pressing", "déclencheur"):
        sub = [e for e in episodes if e[0] == kind]
        if not sub:
            continue
        out[f"épisodes {kind}"] = len(sub)
        out[f"{kind} : durée actuelle"] = _q([e[4] for e in sub], "s")
        durations = sorted(e[4] for e in sub)
        if len(durations) >= 20:
            out[f"{kind} : durée actuelle, 95e centile"] = f"{statistics.quantiles(durations, n=20)[-1]:.2f} s"
        out[f"{kind} : C3, part au-delà de 10 s"] = _ci(sum(1 for d in durations if d > 10.0), len(durations))
        out[f"{kind} : durée simulée par la règle"] = _q([e[1] for e in sub], "s")
        reasons: dict[str, int] = {}
        for e in sub:
            reasons[e[2]] = reasons.get(e[2], 0) + 1
        out[f"{kind} : fins simulées"] = {k: f"{v} ({v / len(sub):.1%})" for k, v in sorted(reasons.items())}
        out[f"{kind} : changements de porteur par épisode"] = round(statistics.fmean(e[3] for e in sub), 2)
    return out


def _load(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)["matchs"]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=10)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    parser.add_argument("--analyse")
    args = parser.parse_args(argv)
    if args.analyse:
        _print(analyse(_load(args.analyse)))
        return
    check_series(args.debut, args.matchs)
    workers = max(1, min(args.processus, args.matchs))
    expected = math.ceil(args.matchs / workers) * SECONDS_PER_MATCH / (1 if workers == 1 else PARALLEL_EFFICIENCY) / 60.0
    print(f"{args.matchs} matchs, {workers} processus : environ {expected:.0f} min", flush=True)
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
