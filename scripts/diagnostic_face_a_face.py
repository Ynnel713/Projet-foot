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

Relevé de la porte 3 (`play`, lot v2-realisme/L106) : valeurs match par match, lues ensuite par
`scripts/lecture_face_a_face.py` avec leurs intervalles. Trois listes par match :
- `possessions` : tout porteur vu seul face au gardien, ou qui l'a traversé : issue, plongeon, gestes contre le gardien et contre
  un défenseur à part, direction de la passe (vitesse du ballon au départ, angle avec l'axe d'attaque), géométrie au dernier instant,
  traversée du gardien (définition du `L100a1`, D-113) ;
- `tirs` : tous les tirs hors penalty : géométrie à la frappe, gardien arrêté ou non (G1, définition du `L100b`), issue, montant,
  hauteur du ballon au gardien, suite de l'arrêt ;
- `plongeons` : chaque plongeon dans les pieds, son issue et sa suite.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import statistics
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH

import v2engine.match as match
from ligue1sim.pitch_geometry import GOAL_WIDTH_M
from v2engine import portee, shooting
from v2engine.condition import effective_rating
from v2engine.gardien import FACE_STOPPED_MPS, bisector_direction, face_depth, face_to_face, own_goal
from v2engine.trace import (BUT, CONTOURNEMENT, CROCHET, FAUTE, PASSE, PERTE, PLONGEON, REMISE, TACLE_CONTRE, TETE_TIR, TIR,
                            TOUCHE_LONGUE)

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


# --- relevé match par match de la porte 3 (lot v2-realisme/L106) ---------------------------------------------------------

LINE_M = 0.1  # porteur sur la ligne de but (seuil de mesure du `L100a1`)
SHOT_AGAIN_S = 5.0  # tir de l'attaque après un arrêt (seuil de mesure du `L100a1`, D-111)
RATINGS = {"tireur": ("Finishing", "Composure"), "gardien": ("One on Ones", "Positioning", "Reflexes", "Handling")}


def free_angle(shooter, keeper, standing_m: float) -> tuple[float, float]:
    """(angle sous lequel `shooter` voit le but, part de cet angle que le gardien, debout, bras à `standing_m`, ne cache pas) en
    degrés. Un gardien plus loin du but que le tireur ne cache rien."""
    goal, at = own_goal(keeper.team), shooter.position
    outward = 1.0 if goal.x > at.x else -1.0
    posts = sorted(math.atan2(goal.y + side * GOAL_WIDTH_M / 2.0 - at.y, abs(goal.x - at.x)) for side in (-1.0, 1.0))
    ahead, across = (keeper.position.x - at.x) * outward, keeper.position.y - at.y
    seen = posts[1] - posts[0]
    if ahead <= 0.0:
        return math.degrees(seen), math.degrees(seen)
    centre, distance = math.atan2(across, ahead), math.hypot(ahead, across)
    half = math.asin(min(1.0, standing_m / distance))
    hidden = max(0.0, min(posts[1], centre + half) - max(posts[0], centre - half))
    return math.degrees(seen), math.degrees(seen - hidden)


def geometry(holder, keeper) -> dict:
    """Place du gardien contre celle que son métier demande, à un instant."""
    goal = own_goal(keeper.team)
    way, off = bisector_direction(holder.position, goal), keeper.position - holder.position
    distance, depth = holder.position.distance_to(goal), _depth(keeper.team, keeper.position.x)
    seen, free = free_angle(holder, keeper, shooting.keeper_profile(keeper, True)[1])
    return {"but_m": round(distance, 2), "gardien_m": round(off.length(), 2), "profondeur_m": round(depth, 2),
            "visee_m": round(face_depth(distance), 2), "bissectrice_m": round(abs(way.x * off.y - way.y * off.x), 2),
            "angle_but": round(seen, 1), "angle_libre": round(free, 1), "vitesse": round(keeper.velocity.length(), 3),
            "depasse": depth >= distance - 1.0}


def direction(vx: float, vy: float, team: str) -> str | None:
    """Direction d'une passe : angle avec l'axe d'attaque, en avant jusqu'à 45 degrés, en retrait au-delà de 135."""
    if math.hypot(vx, vy) < 1e-6:
        return None
    angle = abs(math.degrees(math.atan2(vy, vx if team == "home" else -vx)))
    return "en avant" if angle <= 45.0 else "latérale" if angle < 135.0 else "en retrait"


class MatchReading:
    """Lecture d'un match : possessions face au gardien, tirs, arrêts et plongeons. Ne tire rien au hasard et n'écrit rien dans le jeu."""

    def __init__(self) -> None:
        self.issue, self.open, self.done = FaceDiagnostic(), None, []
        self.shots, self.dives, self.saves, self.waiting = [], [], [], []
        self.now, self.down, self.height = 0.0, {}, None
        self.whims, self.tempted = [], set()

    # --- ballons joués par le gardien : que deviennent-ils ? ---
    def follow(self, save: dict, keeper, velocity) -> None:
        save["cote"] = "latéral" if abs(velocity.y) > abs(velocity.x) else "axe"
        save |= {"s": round(self.now, 2), "gardien": keeper.name, "equipe": keeper.team, "suite": None}
        self.waiting.append(save)

    def settle(self, holder, ball) -> None:
        if not self.waiting or (holder is None and ball.restart is None):
            return
        for save in self.waiting:
            if holder is not None:
                save["suite"] = ("gardien" if holder.name == save["gardien"] else "défense" if holder.team == save["equipe"] else "attaque")
            else:
                save["suite"] = ball.restart.kind
            save["suite_s"] = round(self.now - save["s"], 1)
        self.waiting = []

    # --- sorties inattendues (`gardien.whim`) : la réponse que le moteur a tirée, relevée une fois par action ---
    def tempt(self, players, ball) -> None:
        for name, goes in ball.keeper_whims.items():
            if name not in self.tempted:
                keeper = next(p for p in players if p.name == name)
                row = {"s": round(self.now, 2), "gardien": name, "equipe": keeper.team, "sort": goes, "suite": None,
                       "ballon_but_m": round(ball.position.distance_to(own_goal(keeper.team)), 1)}
                self.whims.append(row)
                self.waiting.append(row)
        self.tempted = set(ball.keeper_whims)

    # --- observateur ---
    def tick(self, now_s: float, players, ball, scoring_team) -> None:
        self.now, self.down = now_s, ball.down_until_s
        events = ball.log.events if ball.log is not None else []
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder is not None else None
        self.settle(holder, ball)
        self.tempt(players, ball)
        live = holder is not None and ball.restart is None and holder.poste != "GK"
        if self.open is not None and (not live or holder.name != self.open["porteur"]):
            self.close(events, None if holder is not None or ball.restart is not None else ball.velocity)
        keeper = next((p for p in players if p.team != holder.team and p.poste == "GK"), None) if live else None
        if keeper is None:
            return
        p = self.open
        if p is None:
            p = self.open = {"porteur": holder.name, "equipe": holder.team, "gardien": keeper.name, "debut_s": round(now_s, 1), "episode": None,
                             "premier": len(events), "devant": False, "traverse_m": None, "sur_ligne": False, "ligne": False, "min_m": math.inf}
        if p["episode"] is None and face_to_face(keeper, holder, players):
            p["episode"], p["face_s"] = Episode(holder, keeper, len(events), now_s), round(now_s, 1)
            p["face_but_m"] = round(p["episode"].start_goal_m, 2)
        p["geometrie"], p["fin_s"] = (holder, keeper), round(now_s, 1)
        gap = holder.position.distance_to(keeper.position)
        p["min_m"] = min(p["min_m"], round(gap, 2))
        mine, his, goal = _depth(keeper.team, holder.position.x), _depth(keeper.team, keeper.position.x), own_goal(keeper.team)
        beyond = mine < his - PASSED_MARGIN_M
        p["devant"] |= not beyond
        if p["traverse_m"] is None and beyond and p["devant"] and (
                abs(holder.position.y - goal.y) <= GOAL_WIDTH_M / 2.0
                or holder.position.distance_to(goal) < keeper.position.distance_to(goal) - PASSED_MARGIN_M):
            p |= {"traverse_m": round(gap, 2), "sur_ligne": p["ligne"], "traverse_s": round(now_s, 1),
                  "au_sol": ball.down_until_s.get(keeper.name, 0.0) > now_s,
                  "plonge": any(e.kind == PLONGEON and e.other == holder.name for e in events[p["premier"]:])}
        p["ligne"] |= mine <= LINE_M

    def close(self, events, velocity) -> None:
        p, self.open = self.open, None
        if p["episode"] is None and p["traverse_m"] is None:
            return
        p["dernier"] = len(events)
        p["geometrie"] = geometry(*p["geometrie"])
        p["direction"] = None if velocity is None else direction(velocity.x, velocity.y, p["equipe"])
        self.done.append(p)

    # --- enveloppes du moteur ---
    def shot(self, real):
        def relay(shooter, goal, opponents, keeper=None, *rest, **named):
            row = {"joueur": shooter.name, "face": False, "surface": abs(shooter.position.x - goal.x) <= 16.5 and abs(shooter.position.y - goal.y) <= 20.16,
                   "but_m": round(shooter.position.distance_to(goal), 2)}
            if keeper is not None:
                row |= geometry(shooter, keeper) | {"gardien": keeper.name, "au_sol": self.now + match.TICK_SECONDS < self.down.get(keeper.name, 0.0)}
                row["face"] = shooting.one_on_one(shooter, goal, opponents)
                row["arrete"] = keeper.velocity.length() < FACE_STOPPED_MPS
                row["notes"] = {n: round(effective_rating(p, n), 1) for p, side in ((shooter, "tireur"), (keeper, "gardien")) for n in RATINGS[side]}
            self.shots.append(row)
            return real(shooter, goal, opponents, keeper, *rest, **named)
        return relay

    def reaches(self, real):
        """Arrêt au passage du ballon devant le gardien ; hauteur lue au premier appel de `hauteur.step_height` (comme au `L100b`)."""
        def relay(ball, flight, start, end, dt, players, now_s, shots):
            keeper = next((p for p in players if p.poste == "GK" and p.team != flight.team), None)
            step, heights = match.hauteur.step_height, []

            def seen(*args, **kwargs):
                out = step(*args, **kwargs)
                heights.append(out.z)
                return out
            match.hauteur.step_height = seen
            try:
                saved = real(ball, flight, start, end, dt, players, now_s, shots)
            finally:
                match.hauteur.step_height = step
            if saved:
                self.now = now_s
                e = shots[flight.rank] if shots is not None and flight.rank >= 0 else None
                save = {"geste": "tir", "z": None if not heights else round(heights[0], 2),
                        "epaule": round(portee.SHOULDER_SHARE * portee.player_height_m(keeper), 2), "tir": flight.rank,
                        "issue": None if e is None else "relâché" if e.fumbled else e.outcome}
                self.follow(save, keeper, ball.velocity)
                self.saves.append(save)
            return saved
        return relay

    def dive(self, real):
        def relay(ball, holder, players, start, dt, now_s, *rest):
            keeper = next((p for p in players if p.poste == "GK" and p.team != holder.team), None)
            place = None if keeper is None else geometry(holder, keeper)
            out = real(ball, holder, players, start, dt, now_s, *rest)
            if out is not None:
                self.now = now_s
                held = self.open["debut_s"] if self.open is not None and self.open["porteur"] == holder.name else now_s
                row = {"geste": "plongeon", "issue": out, "porteur": holder.name, "tenu_s": round(now_s - held, 1)} | place
                if out == match.DIVE_MISSED:
                    row |= {"s": round(now_s, 2), "gardien": keeper.name, "equipe": keeper.team}
                else:
                    self.follow(row, keeper, ball.velocity)
                self.dives.append(row)
            return out
        return relay

    # --- fin du match ---
    def finish(self, trace) -> dict:
        if self.open is not None:
            self.close(trace.events, None)
        played, again = [(k, e) for k, e in enumerate(trace.shots) if e.origin != "penalty"], trace.shots
        assert [e.player for _, e in played] == [s["joueur"] for s in self.shots], "tirs de la sonde et tirs du moteur différents"
        for save in self.saves + self.dives + self.whims:
            other = "away" if save["equipe"] == "home" else "home"
            save["tir_apres"] = any(e.team == other and save["s"] + 0.05 < e.minute * 60.0 <= save["s"] + SHOT_AGAIN_S for e in again)
        by_rank, heads = {s["tir"]: s for s in self.saves}, [(h.player, h.minute) for h in trace.headers if h.gesture == TETE_TIR]
        for (rank, e), s in zip(played, self.shots):
            s |= {"minute": round(e.minute, 3), "equipe": e.team, "issue": e.outcome, "origine": e.origin, "reaction": e.keeper_reaction,
                  "relache": e.fumbled, "montant": e.woodwork, "montant_suite": e.woodwork_exit, "vitesse_ballon": e.keeper_speed_mps,
                  "tete": any(name == e.player and abs(at - e.minute) < 0.01 for name, at in heads), "arret": by_rank.get(rank)}
        return {"possessions": [self.row(p, trace.events) for p in self.done], "tirs": self.shots, "plongeons": self.dives, "sorties": self.whims,
                "penaltys": sum(e.origin == "penalty" for e in again), "buts": len(trace.goals)}

    def row(self, p: dict, events) -> dict:
        ep, first = p.pop("episode"), p.pop("premier")
        # face-à-face : dès son début, pas depuis la prise du ballon ; sinon toute la possession. Même fin que `FaceDiagnostic._issue`
        window = events[first if ep is None else ep.first_event:p["dernier"] + 1]
        gestures = [e for e in window if e.kind in (CONTOURNEMENT, CROCHET) and e.player == p["porteur"]]
        dives = [e for e in window if e.kind == PLONGEON and e.other == p["porteur"]]
        out = {k: v for k, v in p.items() if k not in ("devant", "ligne", "dernier")} | {
            "face": ep is not None, "gestes_gardien": sum(e.other == p["gardien"] for e in gestures),
            "gestes_defenseur": sum(e.other != p["gardien"] for e in gestures), "gestes_reussis": sum((e.detail or "").startswith("réussi") for e in gestures),
            "plongeon_rate": any(e.detail == match.DIVE_MISSED for e in dives)}
        if ep is not None:
            ep.last_event = p["dernier"]
            issue, detail = self.issue._issue(ep, events)
            out |= {"issue": issue, "detail": detail}
            if issue == "ballon pris par le gardien" and detail == PLONGEON:
                out["detail"] = [e.detail for e in dives if e.detail != match.DIVE_MISSED][0]
            if issue.startswith("tir"):
                shot = next(e for e in events[ep.first_event:ep.last_event + 1] if e.kind == TIR and e.player == p["porteur"])
                near = [k for k, s in enumerate(self.shots) if s["joueur"] == p["porteur"] and abs(s["minute"] - shot.minute) < 0.002]
                out["tir"] = near[0] if len(near) == 1 else None
        return out


def play(i: int, duration_minutes: float = 90.0) -> dict:
    """Relevé du match de graine `i` (affiche et graine du banc)."""
    clubs, probe = load_clubs(CLUBS_PATH, "Ligue 1"), MatchReading()
    names = (("draw_shot_error", probe.shot), ("_keeper_reaches", probe.reaches), ("_keeper_dive", probe.dive))
    kept = [getattr(match, name) for name, _ in names]
    for (name, relay), real in zip(names, kept):
        setattr(match, name, relay(real))
    try:
        random.seed(AUDIT_SEED + i)
        trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=duration_minutes,
                                     tick_seconds=match.TICK_SECONDS, observer=probe.tick)
    finally:
        for (name, _), real in zip(names, kept):
            setattr(match, name, real)
    return {"graine": i} | probe.finish(trace)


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
