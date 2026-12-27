"""Diagnostic des face-à-face du moteur V2 (lot v2-realisme/L100) : combien, comment ils finissent, et si le gardien
est passé sans geste. Lecture seule : l'observateur de `simulate_match` lit les joueurs, le ballon et le journal des
événements ; les fonctions du tacle sont enveloppées le temps de la série (aucun tirage consommé). Graines du banc
(`AUDIT_SEED + i`, affiches de `scripts/measure_v2`).

Face-à-face : porteur adverse de champ seul face au gardien (`gardien.face_to_face`, ticket 03e). Un épisode court du
premier instant où la condition est vraie jusqu'à ce que ce porteur n'ait plus le ballon (tir, passe, perte, faute,
arrêt de jeu). Mesures, par épisode : issue (premier événement décisif du journal : tir et sa suite, ballon pris par le
gardien, par un défenseur, passe, faute), distance au but et au gardien au départ et à la fin, gardien dépassé (le
porteur passe plus près de la ligne de but que lui, ballon au pied), écart au gardien à ce moment, geste de duel
(contournement, crochet) tenté contre le gardien ; tacles tentés par le gardien sur ce porteur et leur issue.

Usage : .venv\\Scripts\\python.exe -m scripts.diagnostic_face_a_face 100 --processus 19 [--json chemin]
"""

from __future__ import annotations

import argparse
import json
import random
import statistics
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH

import v2engine.match as match
from v2engine.gardien import face_to_face, own_goal
from v2engine.trace import BUT, CONTOURNEMENT, CROCHET, FAUTE, PASSE, PERTE, PLONGEON, REMISE, TACLE_CONTRE, TIR, TOUCHE_LONGUE

from scripts.graines_validation import check_series

AUDIT_SEED = 20260923
PASSED_MARGIN_M = 0.5  # porteur plus près de la ligne que le gardien d'au moins 0,5 m : gardien dépassé (seuil de mesure)
CLOSE_PASS_M = 3.0  # gardien dépassé à moins de 3 m : il était devant lui (seuil de mesure)
DISTANCE_BANDS = ((6.0, "moins de 6 m"), (11.0, "6 à 11 m"), (16.5, "11 à 16,5 m"), (float("inf"), "16,5 m et plus"))
ISSUES = ("tir : but", "tir : sans but", "ballon pris par le gardien", "ballon pris par un défenseur", "passe",
          "faute du gardien", "faute d'un défenseur", "autre")


def band(distance: float) -> str:
    return next(label for limit, label in DISTANCE_BANDS if distance < limit)


def _depth(team: str, x: float) -> float:
    """Distance à la ligne de but défendue par `team`."""
    return abs(x - own_goal(team).x)


class Episode:
    def __init__(self, holder, keeper, first_event: int, now_s: float) -> None:
        self.holder, self.keeper = holder.name, keeper.name
        self.keeper_team = keeper.team
        self.first_event = first_event
        self.start_s = now_s
        goal = own_goal(keeper.team)
        self.start_goal_m = holder.position.distance_to(goal)
        self.start_keeper_m = holder.position.distance_to(keeper.position)
        self.last_goal_m = self.start_goal_m
        self.last_keeper_m = self.start_keeper_m
        self.min_keeper_m = self.start_keeper_m
        self.passed_gap_m: float | None = None  # écart au gardien quand il le dépasse
        self.keeper_tackles: list[str] = []
        self.last_event = first_event


class FaceDiagnostic:
    def __init__(self) -> None:
        self.count: Counter[str] = Counter()
        self.lists: dict[str, list[float]] = {}
        self.matches = 0
        self.open: Episode | None = None
        self.closed: list[Episode] = []
        self.ctx = None  # (gardien, porteur) du tirage de tentative en cours

    def add(self, key: str, value: float) -> None:
        self.lists.setdefault(key, []).append(value)

    # --- moteur (tacles) ---
    def on_context(self, tackler, holder) -> None:
        self.ctx = (tackler.name, holder.name) if tackler.poste == "GK" else None
        if self.ctx is not None:
            self.count["gardien à portée de tacle du porteur : tirages de tentative"] += 1

    def on_draw(self, attempted: bool) -> None:
        if self.ctx is not None and attempted:
            self.count["gardien : tacles tentés (tous porteurs)"] += 1
            ep = self.open
            if ep is not None and ep.keeper == self.ctx[0] and ep.holder == self.ctx[1]:
                ep.keeper_tackles.append("tenté")
        self.ctx = None

    def on_resolve(self, tackler, holder, result) -> None:
        if tackler.poste != "GK":
            return
        issue = "gagné" if result.won else "faute" if result.foul else "raté"
        self.count[f"gardien : tacles, {issue}"] += 1
        ep = self.open
        if ep is not None and ep.keeper == tackler.name and ep.holder == holder.name:
            ep.keeper_tackles.append(issue)

    # --- observateur ---
    def on_tick(self, now_s: float, players, ball) -> None:
        events = ball.log.events if ball.log is not None else []
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder is not None else None
        live = holder is not None and ball.restart is None and holder.poste != "GK"
        ep = self.open
        if ep is not None and (not live or holder.name != ep.holder):
            ep.last_event = len(events)
            self.closed.append(ep)
            self.open = ep = None
        if not live:
            return
        keeper = next((p for p in players if p.team != holder.team and p.poste == "GK"), None)
        if keeper is None:
            return
        if ep is None:
            if not face_to_face(keeper, holder, players):
                return
            self.open = ep = Episode(holder, keeper, len(events), now_s)
        goal = own_goal(keeper.team)
        ep.last_goal_m = holder.position.distance_to(goal)
        ep.last_keeper_m = holder.position.distance_to(keeper.position)
        ep.min_keeper_m = min(ep.min_keeper_m, ep.last_keeper_m)
        if ep.passed_gap_m is None and _depth(keeper.team, holder.position.x) < \
                _depth(keeper.team, keeper.position.x) - PASSED_MARGIN_M:
            ep.passed_gap_m = ep.last_keeper_m

    def end_match(self, events) -> None:
        if self.open is not None:
            self.open.last_event = len(events)
            self.closed.append(self.open)
            self.open = None
        for ep in self.closed:
            self._settle(ep, events)
        self.closed = []
        self.matches += 1

    def _issue(self, ep: Episode, events) -> tuple[str, str | None]:
        """Premier événement décisif de l'épisode ; un tir est suivi jusqu'à l'événement qui le conclut."""
        window = events[ep.first_event:ep.last_event + 1]
        for i, e in enumerate(window):
            if e.kind == TIR and e.player == ep.holder:
                # suite du tir : le premier événement du ballon qui le conclut (but, arrêt, contre, remise, perte...)
                after = next((a for a in events[ep.first_event + i + 1:] if a.kind != TIR), None)
                goal = after is not None and after.kind == BUT
                return ("tir : but" if goal else "tir : sans but"), (after.kind if after is not None else e.detail)
            if e.kind == FAUTE and e.other == ep.holder:
                return ("faute du gardien" if e.player == ep.keeper else "faute d'un défenseur"), e.detail
            if e.kind == PLONGEON and e.other == ep.holder and e.detail != match.DIVE_MISSED:  # dans ses pieds (v2-realisme/L100a1)
                return "ballon pris par le gardien", e.kind
            if e.kind in (PERTE, TOUCHE_LONGUE, TACLE_CONTRE) and e.player == ep.holder and e.other is not None:
                return ("ballon pris par le gardien" if e.other == ep.keeper else "ballon pris par un défenseur"), e.kind
            if e.kind in (PASSE, REMISE) and e.player == ep.holder:
                return "passe", None
        return "autre", None

    def _settle(self, ep: Episode, events) -> None:
        k = self.count
        issue, detail = self._issue(ep, events)
        gestures = [e for e in events[ep.first_event:ep.last_event]
                    if e.kind in (CONTOURNEMENT, CROCHET) and e.player == ep.holder]
        on_keeper = [e for e in gestures if e.other == ep.keeper]
        k["face-à-face"] += 1
        k[f"issue : {issue}"] += 1
        if issue.startswith("tir"):
            k[f"tir, issue détaillée : {detail}"] += 1
            self.add("tir : distance au but (m)", ep.last_goal_m)
            self.add("tir : distance au gardien (m)", ep.last_keeper_m)
            k[f"tir, distance au but : {band(ep.last_goal_m)}"] += 1
            k[f"tir, distance au but : {band(ep.last_goal_m)} : buts"] += issue == "tir : but"
        if issue.startswith("faute"):
            k[f"faute, détail : {detail}"] += 1
        self.add("départ : distance au but (m)", ep.start_goal_m)
        self.add("départ : distance au gardien (m)", ep.start_keeper_m)
        self.add("plus petite distance au gardien (m)", ep.min_keeper_m)
        k[f"départ, distance au but : {band(ep.start_goal_m)}"] += 1
        k["gestes du porteur pendant l'épisode"] += len(gestures)
        k["gestes du porteur contre le gardien"] += len(on_keeper)
        k["tacles du gardien sur ce porteur"] += sum(1 for t in ep.keeper_tackles if t != "tenté")
        for t in ep.keeper_tackles:
            if t != "tenté":
                k[f"tacles du gardien sur ce porteur : {t}"] += 1
        if ep.passed_gap_m is not None:
            close = ep.passed_gap_m < CLOSE_PASS_M
            k["gardien dépassé"] += 1
            k["gardien dépassé de près (moins de 3 m)"] += close
            k["gardien dépassé sans geste contre lui"] += not on_keeper
            k["gardien dépassé de près, sans geste contre lui"] += close and not on_keeper
            k[f"gardien dépassé : issue : {issue}"] += 1
            self.add("gardien dépassé : écart au gardien (m)", ep.passed_gap_m)
        if ep.min_keeper_m < match.TACKLE_RADIUS_M:
            k["porteur passé à portée de tacle du gardien"] += 1
            k[f"porteur passé à portée de tacle du gardien : issue : {issue}"] += 1


def hooked(diag: FaceDiagnostic):
    real_factor, real_draw, real_resolve = match.tackle_attempt_factor, match.should_attempt_tackle, match.resolve_tackle

    def tackle_attempt_factor(tackler, holder, urgent, in_own_box=False):
        diag.on_context(tackler, holder)
        return real_factor(tackler, holder, urgent, in_own_box)

    def should_attempt_tackle(aggression, dt):
        attempted = real_draw(aggression, dt)
        diag.on_draw(attempted)
        return attempted

    def resolve_tackle(tackler, holder, sliding=False):
        result = real_resolve(tackler, holder, sliding=sliding)
        diag.on_resolve(tackler, holder, result)
        return result

    match.tackle_attempt_factor, match.should_attempt_tackle = tackle_attempt_factor, should_attempt_tackle
    match.resolve_tackle = resolve_tackle

    def restore() -> None:
        match.tackle_attempt_factor, match.should_attempt_tackle, match.resolve_tackle = \
            real_factor, real_draw, real_resolve
    return restore


def run(n_matches: int, start: int = 0, duration_minutes: float = 90.0) -> FaceDiagnostic:
    check_series(start, n_matches)
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    diag = FaceDiagnostic()
    restore = hooked(diag)
    try:
        for i in range(start, start + n_matches):
            random.seed(AUDIT_SEED + i)
            home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
            def observer(now_s, players, ball, scoring_team):
                diag.on_tick(now_s, players, ball)
            trace = match.simulate_match(home, away, duration_minutes=duration_minutes, tick_seconds=match.TICK_SECONDS,
                                         observer=observer)
            diag.end_match(trace.events)
    finally:
        restore()
    return diag


def report(diag: FaceDiagnostic) -> dict[str, float]:
    n = max(1, diag.matches)
    k = diag.count
    total = max(1, k["face-à-face"])
    out: dict[str, float] = {"matchs": diag.matches, "face-à-face par match": k["face-à-face"] / n}
    for issue in ISSUES:
        out[f"issue : {issue} (part)"] = k[f"issue : {issue}"] / total
    shots = k["issue : tir : but"] + k["issue : tir : sans but"]
    out["tirs en face-à-face par match"] = shots / n
    out["buts en face-à-face par match"] = k["issue : tir : but"] / n
    out["réussite des face-à-face (buts / épisodes)"] = k["issue : tir : but"] / total
    out["réussite des tirs en face-à-face (buts / tirs)"] = k["issue : tir : but"] / max(1, shots)
    passed = max(1, k["gardien dépassé"])
    out["gardien dépassé (part des épisodes)"] = k["gardien dépassé"] / total
    out["gardien dépassé par match"] = k["gardien dépassé"] / n
    out["gardien dépassé de près, moins de 3 m (part des dépassements)"] = k["gardien dépassé de près (moins de 3 m)"] / passed
    out["gardien dépassé sans geste contre lui (part des dépassements)"] = k["gardien dépassé sans geste contre lui"] / passed
    out["gardien dépassé de près sans geste, par match"] = k["gardien dépassé de près, sans geste contre lui"] / n
    for issue in ISSUES:
        out[f"gardien dépassé : issue : {issue} (part)"] = k[f"gardien dépassé : issue : {issue}"] / passed
    reach = max(1, k["porteur passé à portée de tacle du gardien"])
    out["porteur passé à portée de tacle du gardien (part des épisodes)"] = k["porteur passé à portée de tacle du gardien"] / total
    for issue in ISSUES:
        out[f"porteur à portée du gardien : issue : {issue} (part)"] = \
            k[f"porteur passé à portée de tacle du gardien : issue : {issue}"] / reach
    out["gardien à portée de tacle d'un porteur : tirages par match"] = \
        k["gardien à portée de tacle du porteur : tirages de tentative"] / n
    out["gardien : tacles tentés par match"] = k["gardien : tacles tentés (tous porteurs)"] / n
    for issue in ("gagné", "raté", "faute"):
        out[f"gardien : tacles {issue} par match"] = k[f"gardien : tacles, {issue}"] / n
    out["tacles du gardien sur un porteur en face-à-face, par match"] = k["tacles du gardien sur ce porteur"] / n
    out["gestes du porteur pendant les face-à-face, par match"] = k["gestes du porteur pendant l'épisode"] / n
    out["gestes du porteur contre le gardien, par match"] = k["gestes du porteur contre le gardien"] / n
    for key, values in sorted(diag.lists.items()):
        out[f"{key}, moyenne"] = statistics.fmean(values)
        out[f"{key}, médiane"] = statistics.median(values)
    for _, label in DISTANCE_BANDS:
        out[f"départ, distance au but : {label} (part)"] = k[f"départ, distance au but : {label}"] / total
        tirs = k[f"tir, distance au but : {label}"]
        out[f"tirs à {label} (part des tirs)"] = tirs / max(1, shots)
        out[f"tirs à {label} : réussite"] = k[f"tir, distance au but : {label} : buts"] / max(1, tirs)
    for key in sorted(k):
        if key.startswith(("tir, issue détaillée", "faute, détail")):
            out[f"{key} (par match)"] = k[key] / n
    return out


def _one(args: tuple[int, float]) -> dict:
    i, duration = args
    diag = run(1, i, duration)
    return {"count": dict(diag.count), "lists": diag.lists}


def run_series(n_matches: int, processes: int = 1, start: int = 0, duration: float = 90.0) -> FaceDiagnostic:
    """Série répartie sur plusieurs processus, fusionnée dans l'ordre des matchs."""
    jobs = [(i, duration) for i in range(start, start + n_matches)]
    merged = FaceDiagnostic()
    pool = ProcessPoolExecutor(max_workers=processes) if processes > 1 else None
    try:
        for r in (pool.map(_one, jobs) if pool else map(_one, jobs)):
            merged.count.update(r["count"])
            for key, values in r["lists"].items():
                merged.lists.setdefault(key, []).extend(values)
            merged.matches += 1
    finally:
        if pool:
            pool.shutdown()
    return merged


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matches", nargs="?", type=int, default=50)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--duree", type=float, default=90.0)
    parser.add_argument("--json", default=None)
    args = parser.parse_args(argv)
    started = time.perf_counter()
    result = report(run_series(args.matches, args.processus, args.debut, args.duree))
    for key, value in result.items():
        print(f"{key} : {round(value, 4) if isinstance(value, float) else value}")
    print(f"durée machine : {(time.perf_counter() - started) / 60:.1f} min")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
