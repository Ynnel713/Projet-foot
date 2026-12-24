r"""Attaquants laissés libres avant la surface et marqueurs en retard (V2, ticket v2-realisme/L192, mesure seule).

Contrat de Fred (niveau 2, DEC-241). Lecture seule, moteur inchangé, aucun tirage. Même définition de la réception pour le
moteur et pour le suivi réel (20 matchs SkillCorner, `scripts.suivi_reel`) : le porteur change au profit d'un coéquipier
du porteur connu précédent, dans la même période ; le receveur, joueur de champ, garde le ballon au moins `HOLD_FRAMES`
images (10 par seconde) ; libre : aucun défenseur de champ à moins de 5 m, à la première image.
- A : E1 = part libre moteur moins part libre réelle, réceptions à 25-40 m du centre du but ; E2 = part de la qualité des
  tirs du match (hors coups de pied arrêtés) due au caractère libre, par strate ; description des attaquants sans ballon
  de la zone (marqués, libres, côté du ballon, accès à une passe).
- B : E1b = même écart à 25 m ou moins ; pour chaque marqueur à 5 m ou plus de son attaquant (à 25 m ou moins du but),
  une cause : perception, allure, relais, désignation tardive, distance de départ (loi `movement.time_to_reach_s`).

Usage (PC) :
  réel : .venv\Scripts\python.exe -m scripts.diagnostic_attaquants_libres --reel --processus 18 --json reel.json
  moteur : .venv\Scripts\python.exe -m scripts.diagnostic_attaquants_libres 100 --processus 18 --json moteur.json
  analyse : .venv\Scripts\python.exe -m scripts.diagnostic_attaquants_libres --analyse moteur.json reel.json"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import json
import math
import random
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts import suivi_reel as sr
from scripts.graines_validation import check_series
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from v2engine import match
from v2engine.decision import OPEN_LANE_PROBABILITY
from v2engine.defense import (COMPENSATION, DANGER_M, MARQUAGE, OPTION_RANGE_M, ZONE_SURFACE, DefensiveRoles,
                              own_goal)
from v2engine.geometry import PENALTY_AREA_WIDTH_M, Vec2
from v2engine.movement import time_to_reach_s
from v2engine.offside import is_offside_position
from v2engine.possession import pass_success_probability
from v2engine.restart import CORNER, FREE_KICK
from v2engine.situation import TRANSITION_DEFENSIVE

FREE_M = 5.0
ZONE_M = (25.0, 40.0)
HOLD_FRAMES = 3
SET_PIECE_S = 5.0  # médiane réelle de la phase `set_play` : 4,8 s (contrat)
FOLLOW_S = 10.0
FOLLOW_MAX_S = 15.0  # sensibilité
MIN_CONTESTED = 30
MIN_RECEPTIONS = 300
SAMPLE_TICKS = 5
BOOTSTRAP = 2000
LATER_ROLES = (COMPENSATION, ZONE_SURFACE)
REAL_TRANSITION = ("quick_break", "transition")
SET_PIECE_ORIGINS = ("coup franc", "penalty")
CAUSES = ("perception", "allure", "relais", "désignation tardive", "distance de départ")
SECONDS_PER_MATCH = 95.0
PARALLEL_EFFICIENCY = 0.65


def nearest(point, others) -> float:
    return min((math.hypot(point[0] - x, point[1] - y) for x, y in others), default=99.0)


# --- Réceptions : règle commune -------------------------------------------------------------------------------------


class ReceptionTracker:
    """Une image à la fois : (porteur, équipe) ou None. Rend la réception commencée quand elle atteint `HOLD_FRAMES`
    images ; `make` construit l'enregistrement à la première image. `brief` : réceptions plus courtes, gardées à part."""

    def __init__(self) -> None:
        self.last: tuple[str, str] | None = None  # dernier porteur connu
        self.current: str | None = None
        self.frames = 0
        self.pending: dict | None = None
        self.done: list[dict] = []

    def reset(self) -> None:
        self._close()
        self.last = self.current = None

    def _close(self) -> None:
        if self.pending is not None:
            self.pending["images"] = self.frames
            self.done.append(self.pending)
        self.pending = None
        self.frames = 0

    def feed(self, holder: str | None, team: str | None, make) -> None:
        if holder != self.current:
            self._close()
            self.current = holder
            if holder is not None:
                if self.last is not None and self.last[0] != holder and self.last[1] == team:
                    self.pending = make()
                self.last = (holder, team)
        if holder is not None:
            self.frames += 1


# --- Suivi réel -----------------------------------------------------------------------------------------------------


def real_match(match_id: str) -> dict:
    pitch = sr.skillcorner_match(match_id)
    tracker = ReceptionTracker()
    period = None
    zone = [0, 0]  # attaquants-instants à 25-40 m, sans ballon : libres, tous (ajout après la première lecture, sans vote)
    for i, frame in enumerate(sr.read_skillcorner(match_id)):
        if frame.period != period:
            tracker.reset()
            period = frame.period
        holder = next((p for p in frame.players if p.id == frame.holder), None) if frame.holder else None

        def make(frame=frame, holder=holder):
            if holder.role == "GK" or not holder.detected or frame.phase == "set_play":
                return None
            goal = (pitch.length_m if holder.team == sr.HOME else 0.0, pitch.width_m / 2.0)
            rivals = [p for p in frame.players if p.team != holder.team and p.role != "GK"]
            here = (holder.x, holder.y)
            return {"d": round(math.hypot(here[0] - goal[0], here[1] - goal[1]), 2),
                    "ecart": round(nearest(here, [(p.x, p.y) for p in rivals]), 2),
                    "ecart detecte": round(nearest(here, [(p.x, p.y) for p in rivals if p.detected]), 2),
                    "axe": abs(here[1] - goal[1]) <= PENALTY_AREA_WIDTH_M / 2.0,
                    "transition": frame.phase in REAL_TRANSITION}
        if i % SAMPLE_TICKS == 0 and holder is not None and holder.role != "GK" and frame.phase != "set_play":
            goal = (pitch.length_m if holder.team == sr.HOME else 0.0, pitch.width_m / 2.0)
            rivals = [(p.x, p.y) for p in frame.players if p.team != holder.team and p.role != "GK"]
            for p in frame.players:
                if p.team == holder.team and p.id != holder.id and p.role != "GK" \
                        and ZONE_M[0] < math.hypot(p.x - goal[0], p.y - goal[1]) <= ZONE_M[1]:
                    zone[0] += nearest((p.x, p.y), rivals) >= FREE_M
                    zone[1] += 1
        tracker.feed(None if holder is None else holder.id, None if holder is None else holder.team, make)
    tracker.reset()
    return {"match": match_id, "receptions": tracker.done, "zone": zone}


# --- Moteur ---------------------------------------------------------------------------------------------------------


class Stint:
    """Un marquage continu : marqueur, instant et état à la désignation, autre marqueur juste avant."""

    def __init__(self, marker: str, start_s: float, state, relay: bool) -> None:
        self.marker, self.start_s, self.state, self.relay = marker, start_s, state, relay


class Probe:
    def __init__(self) -> None:
        self.trace = None
        self.defense = None
        self.situations = None
        self.seen: dict[tuple[str, str], Vec2] = {}  # (marqueur, attaquant) -> place perçue à l'attribution
        self.tracker = ReceptionTracker()
        self.open: list[dict] = []  # réceptions dont la suite est encore observée
        self.set_piece_s = -99.0
        self.n_restarts = self.n_shots = 0
        self.total = 0.0
        self.zone: Counter = Counter()
        self.entry: dict[str, tuple[float, dict]] = {}  # attaquant -> (entrée dans les 25 m, états des défenseurs)
        self.unassigned: dict[str, bool] = {}  # attaquant sans marqueur depuis l'entrée : un défenseur était sans rôle
        self.stints: dict[str, Stint] = {}
        self.marked_instants = 0
        self.late: list[list] = []  # [n° d'épisode, distance, seul, cause, causes non exclusives, sous-cause]
        self.late_open: dict[tuple[str, str], int] = {}
        self.episodes = 0

    def install(self):
        real_step, real_seen = match._step_player, DefensiveRoles._seen_at
        probe = self

        def step(p, ball, dt, minute, players=None, runs=None, intentions=None, situations=None, bloc=None,
                 defense=None, *a, **k):
            probe.defense, probe.situations = defense, situations
            return real_step(p, ball, dt, minute, players, runs, intentions, situations, bloc, defense, *a, **k)

        def seen_at(marker, attacker, memory, now_s):
            out = real_seen(marker, attacker, memory, now_s)
            probe.seen[(marker.name, attacker.name)] = out[0]
            return out
        match._step_player, DefensiveRoles._seen_at = step, staticmethod(seen_at)

        def restore() -> None:
            match._step_player, DefensiveRoles._seen_at = real_step, staticmethod(real_seen)
        return restore

    def __call__(self, now_s: float, players, ball, scoring_team) -> None:
        if self.trace is None or self.defense is None:
            return
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        self._shots(now_s, holder, ball)
        for r in self.trace.restarts[self.n_restarts:]:
            if r.kind in (CORNER, FREE_KICK):
                self.set_piece_s = now_s
            else:  # touche, sortie de but, engagement : le lanceur est le porteur précédent, comme côté réel
                self.tracker.last = ("", r.team)
        self.n_restarts = len(self.trace.restarts)
        dead = ball.restart is not None or ball.set_piece is not None
        if dead:
            self.tracker.reset()
        else:
            self.tracker.feed(None if holder is None else holder.name, None if holder is None else holder.team,
                              lambda: self._reception(now_s, holder, players))
        self._marking(now_s, players, ball, dead)
        if not dead and holder is not None and holder.poste != "GK" and round(now_s * 10) % SAMPLE_TICKS == 0:
            self._zone(players, ball, holder)

    # réceptions et tirs
    def _reception(self, now_s: float, holder, players) -> dict | None:
        if holder.poste == "GK" or now_s - self.set_piece_s <= SET_PIECE_S:
            return None
        defending = "away" if holder.team == "home" else "home"
        goal = own_goal(defending)
        here = (holder.position.x, holder.position.y)
        rivals = [(p.position.x, p.position.y) for p in players if p.team == defending and p.poste != "GK"]
        gap = round(nearest(here, rivals), 2)
        record = {"t": round(now_s, 1), "equipe": holder.team, "joueur": holder.name,
                  "d": round(holder.position.distance_to(goal), 2), "ecart": gap, "ecart detecte": gap,
                  "axe": abs(here[1] - goal.y) <= PENALTY_AREA_WIDTH_M / 2.0,
                  "transition": self.situations.current.get(defending) == TRANSITION_DEFENSIVE, "tirs": []}
        self.open.append(record)
        return record

    def _shots(self, now_s: float, holder, ball) -> None:
        for s in self.trace.shots[self.n_shots:]:
            if s.origin in SET_PIECE_ORIGINS or now_s - self.set_piece_s <= SET_PIECE_S:
                continue
            self.total += s.quality
            for r in self.open:
                if r["equipe"] == s.team:
                    r["tirs"].append([round(now_s - r["t"], 1), round(s.quality, 4)])
        self.n_shots = len(self.trace.shots)
        lost = ball.restart is not None
        self.open = [r for r in self.open if not lost and now_s - r["t"] <= FOLLOW_MAX_S
                     and (holder is None or holder.team == r["equipe"])]

    # attaquants sans ballon de la zone
    def _zone(self, players, ball, holder) -> None:
        defending = "away" if holder.team == "home" else "home"
        goal = own_goal(defending)
        rivals = [p for p in players if p.team == defending]
        field = [(p.position.x, p.position.y) for p in rivals if p.poste != "GK"]
        marked = {a.mate for a in self.defense.assignments.values() if a.role == MARQUAGE}
        for p in players:
            if p.team != holder.team or p.poste == "GK" or p.name == holder.name:
                continue
            if not ZONE_M[0] < p.position.distance_to(goal) <= ZONE_M[1]:
                continue
            aside, ball_aside = p.position.y - goal.y, ball.position.y - goal.y
            side = "axe" if abs(aside) <= PENALTY_AREA_WIDTH_M / 2.0 else \
                "côté du ballon" if aside * ball_aside > 0.0 else "côté opposé"
            reach = (p.position.distance_to(holder.position) <= OPTION_RANGE_M
                     and not is_offside_position(p.team, p.position, ball.position, rivals)
                     and pass_success_probability(holder, p, rivals) >= OPEN_LANE_PROBABILITY)
            self.zone[(side, reach, p.name in marked,
                       nearest((p.position.x, p.position.y), field) >= FREE_M)] += 1

    # marqueurs en retard
    def _marking(self, now_s: float, players, ball, dead: bool) -> None:
        pressed = self.defense.pressed_holder
        if dead or pressed is None:  # ballon mort ou libre : aucun rôle ; l'entrée est gardée ballon libre
            self.stints, self.late_open = {}, {}
            if dead:
                self.entry, self.unassigned = {}, {}
            return
        defending = "away" if pressed.team == "home" else "home"
        goal = own_goal(defending)
        by_name = {p.name: p for p in players}
        defenders = [p for p in players if p.team == defending and p.poste != "GK"]
        assignments = self.defense.assignments
        marker_of = {a.mate: name for name, a in assignments.items() if a.role == MARQUAGE}
        sample = round(now_s * 10) % SAMPLE_TICKS == 0
        # disponible quand les marqueurs ont été choisis : sans rôle, ou rôle donné après le marquage
        idle = any(d.name not in ball.readers and (d.name not in assignments or assignments[d.name].role in LATER_ROLES)
                   for d in defenders)
        for p in players:
            near = p.team == pressed.team and p.poste != "GK" and p.position.distance_to(goal) <= DANGER_M
            if not near or p.name == pressed.name:
                self.stints.pop(p.name, None)
                if not near:
                    self.entry.pop(p.name, None)
                    self.unassigned.pop(p.name, None)
                continue
            if p.name not in self.entry:
                self.entry[p.name] = (now_s, {d.name: replace(d) for d in defenders})
            name = marker_of.get(p.name)
            previous = self.stints.get(p.name)
            if name is None:
                self.stints.pop(p.name, None)
                self.unassigned[p.name] = self.unassigned.get(p.name, False) or idle
                continue
            if previous is None or previous.marker != name:
                self.stints[p.name] = Stint(name, now_s, replace(by_name[name]), previous is not None)
                self.late_open.pop((p.name, name), None)
            if not sample:
                continue
            self.marked_instants += 1
            marker = by_name[name]
            gap = marker.position.distance_to(p.position)
            if gap < FREE_M:
                self.late_open.pop((p.name, name), None)
                continue
            if (p.name, name) not in self.late_open:
                self.late_open[(p.name, name)] = self.episodes
                self.episodes += 1
            alone = all(d.position.distance_to(p.position) >= FREE_M for d in defenders)
            place = self.seen.get((name, p.name), p.position)
            cause, all_causes, sub = late_cause(self.stints[p.name], self.entry[p.name], marker, p.position, place,
                                                now_s, self.unassigned.get(p.name))
            self.late.append([self.late_open[(p.name, name)], round(gap, 1), alone, cause, all_causes, sub])

    def result(self) -> dict:
        self.tracker.reset()
        return {"receptions": self.tracker.done, "qualite": self.total,
                "zone": [[*k, n] for k, n in self.zone.items()],
                "marques": self.marked_instants, "retards": self.late}


def could_arrive(state, point: Vec2, elapsed_s: float) -> bool:
    """Depuis `state`, à pleine vitesse, aurait-il pu être à `FREE_M` de `point` en `elapsed_s` ?"""
    gap = state.position.distance_to(point)
    if gap <= FREE_M:
        return True
    short = state.position + (point - state.position) * ((gap - FREE_M) / gap)
    return time_to_reach_s(state, short) <= elapsed_s


def late_cause(stint: Stint, entry: tuple[float, dict], marker, attacker: Vec2, perceived: Vec2, now_s: float,
               idle: bool | None) -> tuple[str, list[str], str]:
    """Cause exclusive du retard, dans l'ordre de `CAUSES`, causes vraies sans exclusivité, et sous-cause d'une
    désignation tardive. `idle` : un défenseur était sans rôle pendant que l'attaquant n'était pas marqué."""
    entry_s, states = entry
    state = states.get(marker.name)
    true = {"perception": marker.position.distance_to(perceived) < FREE_M,
            "allure": could_arrive(stint.state, attacker, now_s - stint.start_s),
            "relais": stint.relay,
            "désignation tardive": state is not None and could_arrive(state, attacker, now_s - entry_s)}
    cause = next((c for c in CAUSES[:-1] if true[c]), CAUSES[-1])
    sub = "" if cause != "désignation tardive" else "ballon libre" if idle is None else \
        "défenseur sans rôle" if idle else "aucun libre"
    return cause, [c for c in CAUSES[:-1] if true[c]], sub


def play(i: int, duration_minutes: float = 90.0, probe: bool = True) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    collector = Probe()
    restore = collector.install() if probe else (lambda: None)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes,
                                     observer=collector if probe else None,
                                     on_start=lambda t: setattr(collector, "trace", t))
    finally:
        restore()
    out = {"match": i, "empreinte": fingerprint(trace), "tirs": len(trace.shots), **collector.result()}
    del trace
    return out


# --- Analyse --------------------------------------------------------------------------------------------------------


def select(m: dict, low: float, high: float, min_frames: int = HOLD_FRAMES) -> list[dict]:
    return [r for r in m["receptions"] if low < r["d"] <= high and r["images"] >= min_frames]


def bootstrap(stat, *samples: list, n: int = BOOTSTRAP) -> tuple[float, float, float]:
    """Valeur et intervalle à 95 % de `stat(*échantillons)`, matchs rééchantillonnés dans chaque échantillon."""
    rng = random.Random(192)
    value = stat(*samples)
    draws = sorted(stat(*[[s[rng.randrange(len(s))] for _ in s] for s in samples]) for _ in range(n))
    return round(value, 4), round(draws[int(0.025 * n)], 4), round(draws[int(0.975 * n) - 1], 4)


def ratio(pairs: list[tuple[float, float]]) -> float:
    total = sum(b for _, b in pairs)
    return sum(a for a, _ in pairs) / total if total else 0.0


def free_counts(matches: list[dict], low: float, high: float, radius: float = FREE_M, min_frames: int = HOLD_FRAMES,
                key: str = "ecart", keep=lambda r: True) -> list[tuple[int, int]]:
    out = []
    for m in matches:
        rows = [r for r in select(m, low, high, min_frames) if keep(r)]
        out.append((sum(r[key] >= radius for r in rows), len(rows)))
    return out


def gap_free(engine: list[dict], real: list[dict], *a, **k) -> dict:
    e, r = free_counts(engine, *a, **k), free_counts(real, *a, **k)
    return {"moteur": bootstrap(ratio, e), "réel": bootstrap(ratio, r),
            "écart": bootstrap(lambda x, y: ratio(x) - ratio(y), e, r),
            "réceptions moteur (libres, toutes)": [sum(x) for x in zip(*e)],
            "réceptions réelles (libres, toutes)": [sum(x) for x in zip(*r)]}


def attributed(m: dict, horizon_s: float) -> tuple[Counter, Counter, float]:
    """Par (phase, distance, axe, libre) : réceptions et qualité des tirs attribués à la dernière réception de la zone."""
    rows = select(m, *ZONE_M)
    count, quality = Counter(), Counter()
    owner: dict[tuple, tuple] = {}  # tir (équipe, instant, qualité) -> (instant de la réception, strate)
    for r in rows:
        band = min(int((r["d"] - ZONE_M[0]) // 5), 2)
        stratum = (r["transition"], band, r["axe"], r["ecart"] >= FREE_M)
        count[stratum] += 1
        for delay, q in r["tirs"]:
            if delay <= horizon_s:
                shot = (r["equipe"], round(r["t"] + delay, 1), q)
                if shot not in owner or owner[shot][0] < r["t"]:
                    owner[shot] = (r["t"], stratum)
    for (_, _, q), (_, stratum) in owner.items():
        quality[stratum] += q
    return count, quality, m["qualite"]


def free_share_of_quality(parts: list[tuple[Counter, Counter, float]]) -> float:
    """E2 (contrat) : qualité des tirs due au caractère libre, en part de la qualité du match."""
    count, quality, total = Counter(), Counter(), 0.0
    for c, q, t in parts:
        count.update(c)
        quality.update(q)
        total += t
    due = 0.0
    for stratum in [s for s in count if s[3]]:
        contested = (*stratum[:3], False)
        n, q = count[contested], quality[contested]
        if n < MIN_CONTESTED:  # trop peu de réceptions non libres : celles de la phase
            same = [s for s in count if s[0] == stratum[0] and not s[3]]
            n, q = sum(count[s] for s in same), sum(quality[s] for s in same)
        due += quality[stratum] - count[stratum] * (q / n if n else 0.0)
    return due / total if total else 0.0


def zone_description(engine: list[dict]) -> dict:
    cells = Counter()
    for m in engine:
        for side, reach, marked, free, n in m["zone"]:
            cells[(side, reach, marked, free)] += n
    total = sum(cells.values()) or 1

    def share(test, among=lambda k: True) -> float:
        base = sum(n for k, n in cells.items() if among(k)) or 1
        return round(sum(n for k, n in cells.items() if among(k) and test(k)) / base, 3)
    per = [(sum(r[4] for r in m["zone"] if r[3]), sum(r[4] for r in m["zone"])) for m in engine]
    return {"attaquants-instants": total, "marqués": share(lambda k: k[2]), "libres": bootstrap(ratio, per),
            "libres et accessibles": share(lambda k: k[3] and k[1]),
            "par côté : part, libres, accessibles parmi les libres": {
                s: [share(lambda k: k[0] == s), share(lambda k: k[3], lambda k: k[0] == s),
                    share(lambda k: k[1], lambda k: k[0] == s and k[3])]
                for s in ("côté du ballon", "axe", "côté opposé")}}


def late_description(engine: list[dict]) -> dict:
    rows = [r for m in engine for r in m["retards"]]
    out = {"instants marqués": sum(m["marques"] for m in engine),
           "marqueur à 5 m ou plus": bootstrap(ratio, [(len(m["retards"]), m["marques"]) for m in engine]),
           "dont attaquant vraiment seul": bootstrap(
               ratio, [(sum(r[2] for r in m["retards"]), len(m["retards"])) for m in engine])}
    out["cause, par instant"] = {c: bootstrap(
        ratio, [(sum(r[3] == c for r in m["retards"]), len(m["retards"])) for m in engine]) for c in CAUSES}
    out["cause, attaquant vraiment seul"] = {c: bootstrap(
        ratio, [(sum(r[3] == c and r[2] for r in m["retards"]), sum(r[2] for r in m["retards"])) for m in engine])
        for c in CAUSES}
    episodes = []
    for m in engine:
        causes: dict[int, Counter] = {}
        for r in m["retards"]:
            causes.setdefault(r[0], Counter())[r[3]] += 1
        episodes.append(Counter(max(CAUSES, key=lambda c: k[c]) for k in causes.values()))
    out["cause, par épisode"] = {c: bootstrap(ratio, [(e[c], sum(e.values())) for e in episodes]) for c in CAUSES}
    n = len(rows) or 1
    out["causes sans exclusivité"] = {c: round(sum(c in r[4] for r in rows) / n, 3) for c in CAUSES[:-1]}
    out["sous-causes de la désignation tardive"] = dict(Counter(r[5] for r in rows if r[5]))
    return out


def verdict_a(e1: dict, e2: tuple[float, float, float]) -> str:
    gap = e1["écart"]
    enough = all(min(n[0], n[1] - n[0]) >= MIN_RECEPTIONS for n in (e1["réceptions moteur (libres, toutes)"],
                                                                     e1["réceptions réelles (libres, toutes)"]))
    if not enough:
        return "ambiguë (échantillon)"
    if gap[2] < 0.10 or e2[2] < 0.10:
        return "négative"
    if gap[0] >= 0.10 and gap[1] > 0.0 and e2[0] >= 0.10 and e2[1] > 0.05:
        return "positive"
    return "ambiguë"


def verdict_b(e1b: dict, late: dict) -> str:
    gap = e1b["écart"]
    enough = all(min(n[0], n[1] - n[0]) >= MIN_RECEPTIONS for n in (e1b["réceptions moteur (libres, toutes)"],
                                                                      e1b["réceptions réelles (libres, toutes)"]))
    if not enough:
        return "ambiguë (échantillon)"
    if gap[2] < 0.10:
        return "négative"
    by_instant, by_episode = late["cause, par instant"], late["cause, par épisode"]
    top = max(CAUSES, key=lambda c: by_instant[c][0])
    if gap[0] >= 0.10 and gap[1] > 0.0 and by_instant[top][0] >= 0.50 and by_instant[top][1] >= 0.40 \
            and top == max(CAUSES, key=lambda c: by_episode[c][0]):
        return f"positive ({top})"
    return "ambiguë"


def analyse(engine: list[dict], real: list[dict]) -> dict:
    e1, e1b = gap_free(engine, real, *ZONE_M), gap_free(engine, real, 0.0, ZONE_M[0])
    e2 = bootstrap(free_share_of_quality, [attributed(m, FOLLOW_S) for m in engine])
    late = late_description(engine)
    out: dict = {"matchs (moteur, réel)": [len(engine), len(real)],
                 "A. E1, réceptions à 25-40 m": e1, "A. E2, qualité des tirs due au caractère libre": e2,
                 "A. issue": verdict_a(e1, e2), "A. attaquants sans ballon à 25-40 m": zone_description(engine),
                 "B. E1b, réceptions à 25 m ou moins": e1b, "B. issue": verdict_b(e1b, late),
                 "B. marqueurs en retard": late}
    if all(m.get("zone") for m in real):
        out["après lecture, sans vote : attaquants sans ballon libres à 25-40 m, réel"] = bootstrap(
            ratio, [tuple(m["zone"]) for m in real])
    out["sans vote : E1 par strate (moteur, réel, écart)"] = {
        name: gap_free(engine, real, *ZONE_M, keep=keep) for name, keep in (
            ("défense placée", lambda r: not r["transition"]), ("transition", lambda r: r["transition"]),
            ("axe", lambda r: r["axe"]), ("côté", lambda r: not r["axe"]),
            ("25-30 m", lambda r: r["d"] <= 30.0), ("30-35 m", lambda r: 30.0 < r["d"] <= 35.0),
            ("35-40 m", lambda r: r["d"] > 35.0))}
    for label, zone in (("E1", ZONE_M), ("E1b", (0.0, ZONE_M[0]))):
        out[f"sans vote : sensibilités de {label} (écart)"] = {
            "3 m": gap_free(engine, real, *zone, radius=3.0)["écart"],
            "4,6 m": gap_free(engine, real, *zone, radius=4.6)["écart"],
            "sans filtre de durée": gap_free(engine, real, *zone, min_frames=1)["écart"],
            "défenseurs détectés": gap_free(engine, real, *zone, key="ecart detecte")["écart"]}
    out["sans vote : E2 à 5 s et 15 s"] = [bootstrap(free_share_of_quality, [attributed(m, h) for m in engine])
                                           for h in (5.0, FOLLOW_MAX_S)]
    out["sans vote : réceptions à 25-40 m par match (moteur, réel)"] = [
        round(sum(len(select(m, *ZONE_M)) for m in s) / len(s), 1) for s in (engine, real)]
    return out


def _load(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)["matchs"]


def _save(path: str | None, results: list[dict]) -> None:
    if path:
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"matchs": results}, f, ensure_ascii=False)


def print_report(out: dict, indent: str = "") -> None:
    """Affiche un rapport imbriqué, une ligne par valeur."""
    for key, value in out.items():
        if isinstance(value, dict):
            print(f"{indent}{key} :")
            print_report(value, indent + "    ")
        else:
            print(f"{indent}{key} : {value}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=2)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--minutes", type=float, default=90.0)
    parser.add_argument("--json")
    parser.add_argument("--reel", action="store_true")
    parser.add_argument("--analyse", nargs=2, metavar=("MOTEUR", "REEL"))
    args = parser.parse_args(argv)
    if args.analyse:
        print_report(analyse(*(_load(p) for p in args.analyse)))
        return
    started = time.perf_counter()
    if args.reel:
        ids = sr.skillcorner_ids()
        with ProcessPoolExecutor(min(args.processus, len(ids))) as pool:
            results = list(pool.map(real_match, ids))
    else:
        check_series(args.debut, args.matchs)
        workers = max(1, min(args.processus, args.matchs))
        expected = args.matchs * SECONDS_PER_MATCH / (1 if workers == 1 else workers * PARALLEL_EFFICIENCY) / 60.0
        print(f"{args.matchs} matchs, {workers} processus : environ {expected:.0f} min", flush=True)
        indices = range(args.debut, args.debut + args.matchs)
        with ProcessPoolExecutor(workers) as pool:
            results = list(pool.map(play, indices, [args.minutes] * args.matchs))
    _save(args.json, results)
    print(f"{len(results)} matchs, durée {(time.perf_counter() - started) / 60.0:.1f} min", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
