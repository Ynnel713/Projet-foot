r"""Changements de rôle et sauts de place (V2, ticket v2-realisme/L98b, diagnostic), moteur inchangé.

Lecture seule, à chaque pas de jeu, avec les enveloppes de `scripts.sonde_bloc.Probe` (instance du bloc, rôle, action
et situation perçue de chaque joueur). Place = `Bloc.reference` (sans l'erreur de Positioning, lecture sans tirage).

Relevés (joueurs de champ) :
- changements de rôle : par paire (rôle quitté, rôle pris), par poste et par situation perçue ; durée de tenue de
  chaque rôle ; allers-retours (rôle quitté repris en 2 s ou moins) ; au changement, joueur « en route » (action de
  replacement ou de repli) ou non, et distance à sa place ;
- changements de situation perçue : par paire et par poste ; saut de la place à l'instant du changement, et part des
  changements entre la forme avec ballon et la forme sans ballon ; pour chaque équipe, part du temps où ses joueurs
  ne perçoivent pas tous la même situation ;
- coulissement par rôle : déplacement en largeur du joueur et de sa place (forme sans ballon) rapporté à celui du
  ballon, sur 2 s et sur 5 s, pour l'équipe sans ballon, ballon déplacé d'au moins 5 m (2 s) ou 8 m (5 s) ;
- transitions : tirs (hors penalty), xG (qualité du tir) et buts de l'équipe qui récupère le ballon dans le jeu, dans
  les 15 s et avant la récupération suivante (même définition que `scripts.sonde_transitions`).

Usage (PC) :
  relevé : .venv\Scripts\python.exe -m scripts.sonde_bascules 100 --processus 19 --json f.json
  analyse : .venv\Scripts\python.exe -m scripts.sonde_bascules --analyse f.json
  comparaison : .venv\Scripts\python.exe -m scripts.sonde_bascules --comparer avant.json apres.json"""

from __future__ import annotations

import argparse
import bisect
import json
import math
import random
import statistics
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.graines_validation import check_series
from scripts.mesure_conduite_surface import _print
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from scripts.sonde_bloc import Probe as BlocProbe
from v2engine import bloc as bloc_module
from v2engine import match
from v2engine.situation import DEFENSE_PLACEE, TRANSITION_DEFENSIVE

WITHOUT_BALL = (DEFENSE_PLACEE, TRANSITION_DEFENSIVE)  # formes sans ballon de `Bloc.reference`
EN_ROUTE = ("se replacer", "se replier", "repasser derrière le ballon")
REVERSAL_S = 2.0
JUMP_M = 9.0
WINDOWS = ((2.0, 5.0), (5.0, 8.0))  # (durée, déplacement minimal du ballon en largeur)
SAMPLE_S = 0.5
SECONDS_PER_MATCH = 95.0
PARALLEL_EFFICIENCY = 0.65
COUNTER_WINDOW_S = 15.0


class Probe(BlocProbe):
    def __init__(self) -> None:
        super().__init__()
        self.last: dict[str, tuple] = {}  # joueur -> (rôle, depuis, situation, place)
        self.left: dict[str, tuple[str, float]] = {}  # joueur -> (dernier rôle quitté, instant)
        self.role_pairs: Counter = Counter()
        self.role_by: Counter = Counter()  # (poste, situation) -> changements de rôle
        self.held = defaultdict(list)  # rôle -> durées de tenue (s), bornées au relevé
        self.reversals: Counter = Counter()  # rôle repris
        self.on_change = defaultdict(lambda: [0, 0, 0.0])  # rôle quitté -> [n, en route, somme distance]
        self.sit_pairs: Counter = Counter()
        self.sit_by: Counter = Counter()  # poste -> changements de situation
        self.jumps: list[tuple[float, int]] = []  # (saut de la place, changement de forme)
        self.player_s: Counter = Counter()  # poste -> secondes de jeu relevées
        self.mixed = [0, 0]  # pas où une équipe perçoit plusieurs situations, pas relevés (par équipe)
        self.windows = {w: [] for w, _ in WINDOWS}
        self.snaps: list[tuple] = []  # (instant, équipe sans ballon, ballon y, {joueur: (y, place y, rôle)})
        self.next_snap = 0.0
        self.last_t: float | None = None
        self.recoveries: list[tuple[float, str]] = []  # (instant, équipe qui récupère) dans le jeu

    def _open_loss(self, now_s, team, field, ball) -> None:
        super()._open_loss(now_s, team, field, ball)
        self.recoveries.append((now_s, "away" if team == "home" else "home"))

    def __call__(self, now_s: float, players, ball, scoring_team) -> None:
        super().__call__(now_s, players, ball, scoring_team)
        if self.bloc is None:
            return
        dt = 0.0 if self.last_t is None else now_s - self.last_t
        self.last_t = now_s
        field = [p for p in players if p.poste != "GK"]
        teams = defaultdict(set)
        for p in field:
            role, action, _, situation = self.intent.get(p.name, ("", "", 0.0, None))
            if situation is None:
                continue
            teams[p.team].add(situation)
            self.player_s[p.poste] += dt
            place = self.bloc.reference(p, ball.position, situation, now_s)
            before = self.last.get(p.name)
            if before is None:
                self.last[p.name] = (role, now_s, situation, place)
                continue
            role0, since, situation0, place0 = before
            if role != role0:
                self.role_pairs[(role0, role)] += 1
                self.role_by[(p.poste, situation)] += 1
                self.held[role0].append(round(now_s - since, 1))
                back = self.left.get(p.name)
                if back is not None and back[0] == role and now_s - back[1] <= REVERSAL_S + 1e-9:
                    self.reversals[role] += 1
                self.left[p.name] = (role0, now_s)
                cell = self.on_change[role0]
                cell[0] += 1
                cell[1] += self._last_action.get(p.name, "") in EN_ROUTE
                cell[2] += p.position.distance_to(place0)
                since = now_s
            if situation != situation0:
                self.sit_pairs[(situation0, situation)] += 1
                self.sit_by[p.poste] += 1
                shape = (situation0 in WITHOUT_BALL) != (situation in WITHOUT_BALL)
                self.jumps.append((round(place.distance_to(place0), 1), int(shape)))
            self.last[p.name] = (role, since, situation, place)
            self._last_action[p.name] = action
        for situations in teams.values():
            self.mixed[0] += len(situations) > 1
            self.mixed[1] += 1
        if now_s + 1e-9 >= self.next_snap:
            self.next_snap = now_s + SAMPLE_S
            self._snap(now_s, field, ball)

    @property
    def _last_action(self) -> dict[str, str]:
        if not hasattr(self, "_actions"):
            self._actions: dict[str, str] = {}
        return self._actions

    def _snap(self, now_s, field, ball) -> None:
        if self.holder_team is None:
            self.snaps = []
            return
        defending = "away" if self.holder_team == "home" else "home"
        snap = {p.name: (p.position.y, self.bloc.reference(p, ball.position, DEFENSE_PLACEE, now_s).y,
                         self.intent.get(p.name, ("",))[0]) for p in field if p.team == defending}
        self.snaps = [s for s in self.snaps if s[1] == defending and now_s - s[0] <= max(w for w, _ in WINDOWS) + 1e-9]
        for (window, minimum) in WINDOWS:
            old = next((s for s in self.snaps if abs(now_s - s[0] - window) < 1e-6), None)
            if old is None or abs(ball.position.y - old[2]) < minimum:
                continue
            sign = 1.0 if ball.position.y > old[2] else -1.0
            moved = abs(ball.position.y - old[2])
            for name, (y, place_y, _) in snap.items():
                if name in old[3]:
                    y0, place_y0, role0 = old[3][name]
                    self.windows[window].append((role0, round(sign * (y - y0) / moved, 3),
                                                 round(sign * (place_y - place_y0) / moved, 3)))
        self.snaps.append((now_s, defending, ball.position.y, snap))

    def result(self) -> dict:
        return {"paires de rôles": {f"{a}|{b}": v for (a, b), v in self.role_pairs.items()},
                "rôles par poste et situation": {f"{a}|{b}": v for (a, b), v in self.role_by.items()},
                "tenue": {r: v for r, v in self.held.items()},
                "allers-retours": dict(self.reversals),
                "au changement": {r: v for r, v in self.on_change.items()},
                "paires de situations": {f"{a}|{b}": v for (a, b), v in self.sit_pairs.items()},
                "situations par poste": dict(self.sit_by),
                "sauts": self.jumps,
                "secondes par poste": {k: round(v, 1) for k, v in self.player_s.items()},
                "situations mêlées": self.mixed,
                "coulissement": {f"{w:g}": v for w, v in self.windows.items()}}


def play(i: int, duration_minutes: float = 90.0) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    real_think, real_update = match.think, bloc_module.Bloc.update
    match.think = probe.think(real_think)
    bloc_module.Bloc.update = probe.bloc_update(real_update)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=probe)
    finally:
        match.think, bloc_module.Bloc.update = real_think, real_update
    out = {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
           "empreinte": fingerprint(trace), **probe.result(), "transitions": _transitions(trace, probe.recoveries)}
    del trace
    return out


def _transitions(trace, recoveries: list[tuple[float, str]]) -> list:
    """[récupérations dans le jeu, tirs, xG, buts] de l'équipe qui récupère, dans les 15 s et avant la suivante."""
    shots = sorted((s.minute * 60.0, s.team, s.quality, s.outcome == "but") for s in trace.shots
                   if s.origin != "penalty")
    times = [s[0] for s in shots]
    total = [len(recoveries), 0, 0.0, 0]
    for k, (t, team) in enumerate(recoveries):
        end = min(t + COUNTER_WINDOW_S, recoveries[k + 1][0] if k + 1 < len(recoveries) else math.inf)
        for m in range(bisect.bisect_right(times, t), bisect.bisect_right(times, end)):
            if shots[m][1] == team:
                total[1] += 1
                total[2] += shots[m][2]
                total[3] += shots[m][3]
    total[2] = round(total[2], 3)
    return total


# --- analyse ----------------------------------------------------------------------------------------------------------

def _sum(results, key) -> Counter:
    total: Counter = Counter()
    for m in results:
        total.update(m[key])
    return total


def _minutes(results) -> float:
    return sum(sum(m["secondes par poste"].values()) for m in results) / 60.0


def analyse(results: list[dict]) -> dict:
    out: dict = {"matchs": len(results)}
    n = max(1, len(results))
    tr = [sum(m["transitions"][j] for m in results) for j in range(4)]
    out["transitions (récupération dans le jeu, 15 s)"] = (
        f"récupérations {tr[0] / n:.1f}, tirs {tr[1] / n:.2f}, xG {tr[2] / n:.2f}, buts {tr[3] / n:.2f} par match")
    minutes = _minutes(results)
    pairs = _sum(results, "paires de rôles")
    changes = sum(pairs.values())
    out["changements de rôle par joueur et par minute"] = round(changes / minutes, 2)
    by_poste: Counter = Counter()
    by_situation: Counter = Counter()
    for k, v in _sum(results, "rôles par poste et situation").items():
        poste, situation = k.split("|")
        by_poste[poste] += v
        by_situation[situation] += v
    seconds = Counter()
    for m in results:
        seconds.update(m["secondes par poste"])
    out["changements de rôle par minute, par poste"] = {
        p: round(v / (seconds[p] / 60.0), 1) for p, v in sorted(by_poste.items(), key=lambda kv: -kv[1])}
    out["changements de rôle, par situation perçue (part)"] = {
        s: f"{v / changes:.0%}" for s, v in by_situation.most_common()}
    out["paires de rôles les plus fréquentes (part)"] = {
        k.replace("|", " → "): f"{v / changes:.1%}" for k, v in pairs.most_common(15)}
    held = defaultdict(list)
    for m in results:
        for r, v in m["tenue"].items():
            held[r].extend(v)
    reversals = _sum(results, "allers-retours")
    left = Counter()
    for k, v in pairs.items():
        left[k.split("|")[0]] += v
    out["tenue d'un rôle (médiane, quartiles) et allers-retours en 2 s"] = {
        r: (f"{statistics.median(v):.1f} s ({statistics.quantiles(v, n=4)[0]:.1f} / "
            f"{statistics.quantiles(v, n=4)[2]:.1f}), repris en 2 s : {reversals[r] / max(1, len(v)):.0%}")
        for r, v in sorted(held.items(), key=lambda kv: -len(kv[1]))[:12] if len(v) >= 4}
    out["allers-retours en 2 s (part des changements)"] = f"{sum(reversals.values()) / changes:.0%}"
    on_change = defaultdict(lambda: [0, 0, 0.0])
    for m in results:
        for r, v in m["au changement"].items():
            for j in range(3):
                on_change[r][j] += v[j]
    out["au changement de rôle : en route vers sa place, distance à sa place"] = {
        r: f"en route {v[1] / v[0]:.0%}, {v[2] / v[0]:.1f} m (n = {v[0]})"
        for r, v in sorted(on_change.items(), key=lambda kv: -kv[1][0])[:10]}
    sit = _sum(results, "paires de situations")
    n_sit = sum(sit.values())
    out["changements de situation perçue par joueur et par minute"] = round(n_sit / minutes, 2)
    out["paires de situations (par joueur et par minute)"] = {
        k.replace("|", " → "): round(v / minutes, 2) for k, v in sit.most_common(10)}
    sit_poste = _sum(results, "situations par poste")
    out["changements de situation par minute, par poste"] = {
        p: round(v / (seconds[p] / 60.0), 2) for p, v in sorted(sit_poste.items(), key=lambda kv: -kv[1])}
    jumps = [j for m in results for j in m["sauts"]]
    if len(jumps) >= 4:
        sizes = [j[0] for j in jumps]
        shape = [j[0] for j in jumps if j[1]]
        same = [j[0] for j in jumps if not j[1]]
        out["saut de la place au changement de situation"] = (
            f"médiane {statistics.median(sizes):.1f} m, quartile haut {statistics.quantiles(sizes, n=4)[2]:.1f} m, "
            f"plus de {JUMP_M:g} m : {sum(s > JUMP_M for s in sizes) / len(sizes):.0%}")
        out["sauts entre forme avec et sans ballon"] = (
            f"{len(shape) / len(jumps):.0%} des changements, médiane {statistics.median(shape):.1f} m, "
            f"part des sauts de plus de {JUMP_M:g} m : "
            f"{sum(s > JUMP_M for s in shape) / max(1, sum(s > JUMP_M for s in sizes)):.0%}" if shape else "aucun")
        if len(same) >= 4:
            out["sauts dans la même forme"] = f"médiane {statistics.median(same):.1f} m"
    mixed = [sum(m["situations mêlées"][j] for m in results) for j in range(2)]
    out["temps où une équipe ne perçoit pas une seule situation"] = f"{mixed[0] / max(1, mixed[1]):.0%}"
    for window, _ in WINDOWS:
        rows = [r for m in results for r in m["coulissement"][f"{window:g}"]]
        groups = defaultdict(list)
        for r in rows:
            groups[r[0]].append(r)
        if rows:
            block = {"tous": f"joueur {statistics.fmean(r[1] for r in rows):.2f}, "
                             f"place {statistics.fmean(r[2] for r in rows):.2f} (n = {len(rows)})"}
            for role, rs in sorted(groups.items(), key=lambda kv: -len(kv[1]))[:8]:
                block[role] = (f"part {len(rs) / len(rows):.0%}, joueur {statistics.fmean(r[1] for r in rs):.2f}, "
                               f"place {statistics.fmean(r[2] for r in rs):.2f}")
            out[f"coulissement sur {window:g} s (part du déplacement du ballon en largeur), par rôle au départ"] = block
    return out


def compare(before: list[dict], after: list[dict]) -> dict:
    a, b = analyse(before), analyse(after)
    keys = ("transitions (récupération dans le jeu, 15 s)", "changements de rôle par joueur et par minute", "allers-retours en 2 s (part des changements)",
            "changements de situation perçue par joueur et par minute", "saut de la place au changement de situation",
            "sauts entre forme avec et sans ballon", "temps où une équipe ne perçoit pas une seule situation")
    out = {k: f"{a.get(k)}  →  {b.get(k)}" for k in keys}
    for window, _ in WINDOWS:
        k = f"coulissement sur {window:g} s (part du déplacement du ballon en largeur), par rôle au départ"
        if k in a and k in b:
            out[k] = {r: f"{a[k].get(r)}  →  {b[k].get(r)}" for r in b[k]}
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
    parser.add_argument("--comparer", nargs=2)
    args = parser.parse_args(argv)
    if args.analyse:
        _print(analyse(_load(args.analyse)))
        return
    if args.comparer:
        _print(compare(_load(args.comparer[0]), _load(args.comparer[1])))
        return
    check_series(args.debut, args.matchs)
    workers = max(1, min(args.processus, args.matchs))
    expected = args.matchs * SECONDS_PER_MATCH / (1 if workers == 1 else workers * PARALLEL_EFFICIENCY) / 60.0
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
