r"""Relevé des passes au sol contrées au départ (V2, ticket v2-realisme/45) : sans changer le moteur, pour chaque passe au
sol jouée en jeu après une décision du porteur, relève la décision (chance réelle et perçue, adversaires vus ou non,
option la meilleure ou non), la frappe (où sont les adversaires, combien de temps après la décision) et la suite dans la
trace : premier joueur à toucher le ballon et quand, passe gardée ou perdue, but encaissé dans les 15 s.

Une passe est « contrée au départ » si un adversaire la touche le premier dans les `CONTRE_S` (0,3 s) qui suivent la
frappe (aussi donné à `CONTRE_LARGE_S`, 0,5 s). Chaque passe contrée est rangée dans une des cinq hypothèses du ticket
(par priorité) : l'adversaire est entré dans l'axe après la décision ; la chance réelle ne comptait pas cet adversaire
(chiffrage) ; le passeur ne le voyait pas (perception) ; l'option n'était pas la meilleure (bruit de décision) ; le
risque était connu et l'option la mieux valorisée (valorisation).

« Coût » d'un adversaire pour une passe : ce que gagnerait la chance de réussite (`pass_success_probability`) sans lui,
à positions égales ; la décision le compte ainsi. Les branchements enveloppent `match.choose_action`,
`match._record_decision` et `match._execute`, et n'appellent que des fonctions sans tirage (`pass_success_probability`,
`vision.unseen`) : mêmes matchs qu'à `measure_v2` (graines `AUDIT_SEED + i`), mêmes empreintes (test
`tests/test_mesure_passes_contrees.py`).

Seuils de mesure validés par le propriétaire le 03/12/2026 (ticket `.scratch/v2-realisme/issues/45-*.md`).

Usage (PC) : .venv\Scripts\python.exe -m scripts.mesure_passes_contrees 100 --processus 19 [--debut 0] [--json f.json]"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import sys
import time
from bisect import bisect_right
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.graines_validation import check_series
from scripts.v2_indicators import long_ball_settler
from v2engine import match
from v2engine.bloc import BUILD_UP_ZONE_M
from v2engine.condition import effective_rating
from v2engine.decision import perception_error
from v2engine.geometry import PITCH_LENGTH_M, Vec2
from v2engine.possession import LONG_PASS_M, PRESSURE_RADIUS_M, pass_success_probability, pressure
from v2engine.trace import BUT, CONTROLE_RATE, PASSE, PERTE
from v2engine.vision import unseen

AUDIT_SEED = 20260923  # graines du banc (`scripts.measure_v2`)
# bruit de décision (ticket v2-realisme/50, seuils validés par le propriétaire le 03/12/2026)
DECISIONS_BANDS = ((40.0, "0-40"), (55.0, "40-55"), (65.0, "55-65"), (75.0, "65-75"), (math.inf, "75-100"))
COMPOSURE_BANDS = ((40.0, "0-40"), (60.0, "40-60"), (75.0, "60-75"), (math.inf, "75-100"))
OPTION_BANDS = ((6, "1-5"), (11, "6-10"), (16, "11-15"), (math.inf, "16 et plus"))
CONTRE_S = 0.3  # contrée au départ : touchée par un adversaire dans les 0,3 s après la frappe
CONTRE_LARGE_S = 0.5  # donné aussi à 0,5 s
FRONT_DEG = 30.0  # devant le passeur : à 30° ou moins de l'axe de la passe (comme `decision.LAUNCH_BLOCK_CONE_DEG`)
DIST_BANDS = ((1.0, "0-1 m"), (2.0, "1-2 m"), (3.0, "2-3 m"), (5.0, "3-5 m"), (math.inf, "5 m et plus"))
GAP_BANDS = ((0.5, "0-0,5 m"), (1.0, "0,5-1 m"), (1.5, "1-1,5 m"), (2.0, "1,5-2 m"), (3.0, "2-3 m"))
# ajustement de la table de coupe près du passeur (ticket v2-realisme/47) : tranches plus fines, jusqu'à 6 m (limite de
# `_CUT_NEAR_PASSER`)
FIT_BANDS = ((0.5, "0-0,5 m"), (1.0, "0,5-1 m"), (1.25, "1-1,25 m"), (1.5, "1,25-1,5 m"), (2.0, "1,5-2 m"),
             (3.0, "2-3 m"), (6.0, "3-6 m"))
NEAR_PASSER_M = 3.0  # calibration du contact près du passeur : avancée de 3 m au plus le long de la passe
OFF_AXIS_M = 1.0  # entré dans l'axe après la décision : à plus de 1 m de la trajectoire à la décision...
ON_AXIS_M = 0.5  # ... et à moins de 0,5 m à la frappe
KEPT_COST = 8.0  # adversaires gardés au détail : à 8 m ou moins du passeur, à la décision ou à la frappe
UNCOUNTED_COST = 0.05  # chiffrage : coût réel, à la décision, de l'adversaire qui contre au-dessous de 0,05 (non compté)
PERCEIVED_SHARE = 0.5  # perception : absent de sa perception, ou perçu à moins de la moitié de son coût réel (49)
SAFE_STRICT = 0.85  # passe courte sûre (comme le 44)
SHORT_MAX_M = LONG_PASS_M  # passe courte : 25 m au plus
ZONE_M = BUILD_UP_ZONE_M  # près de son but : 35 m ou moins
LINK_S = 3.0  # la passe part après la rotation du porteur : décision 3 s au plus avant
GOAL_WINDOW_S = 15.0
CALIBRATION_STEP = 0.10
CALIBRATION_MIN = 30
SECONDS_PER_MATCH = 110.0  # un match relevé, un processus (repère du 44)
PARALLEL_EFFICIENCY = 0.65

MOVED, UNCOUNTED, UNSEEN, NOT_BEST, VALUED = (
    "entré dans l'axe après la décision", "adversaire non compté par la chance réelle (chiffrage)",
    "adversaire mal perçu (perception)", "option qui n'était pas la meilleure (bruit de décision)",
    "risque connu, option la mieux valorisée (valorisation)")
HYPOTHESES = (MOVED, UNCOUNTED, UNSEEN, NOT_BEST, VALUED)

FAMILIES = {"GK": "gardien", "DC": "central", "LB": "latéral", "RB": "latéral", "LWB": "latéral", "RWB": "latéral",
            "MDC": "milieu défensif", "MC": "milieu"}


def family(poste: str) -> str:
    return FAMILIES.get(poste, "offensif")


def from_own_goal(team: str, x: float) -> float:
    """Distance à sa ligne de but (le domicile défend x = 0, sans changement de côté dans le moteur)."""
    return x if team == "home" else PITCH_LENGTH_M - x


def zone(team: str, x: float) -> str:
    d = from_own_goal(team, x)
    return "près de son but (35 m)" if d <= ZONE_M else "milieu" if d <= PITCH_LENGTH_M - ZONE_M else \
        "près du but adverse (35 m)"


def band(value: float, bands) -> str | None:
    return next((label for limit, label in bands if value < limit), None)


def pressure_class(n: int) -> str:
    return "0" if n == 0 else "1" if n == 1 else "2 ou plus"


def calibration_bin(chance: float) -> str:
    low = min(int(chance / CALIBRATION_STEP), int(1 / CALIBRATION_STEP) - 1) * CALIBRATION_STEP
    return f"{low:.1f}-{low + CALIBRATION_STEP:.1f}"


def axis_geometry(start: Vec2, end: Vec2, point: Vec2) -> tuple[float, float, float, float]:
    """Place de `point` par rapport à la passe de `start` vers `end` : (distance au passeur, avancée le long de la
    passe, écart à la trajectoire, angle à l'axe en degrés)."""
    dx, dy = end.x - start.x, end.y - start.y
    length = math.hypot(dx, dy)
    px, py = point.x - start.x, point.y - start.y
    dist = math.hypot(px, py)
    if length < 1e-9:
        return dist, 0.0, dist, 180.0
    ux, uy = dx / length, dy / length
    along = px * ux + py * uy
    gap = abs(-px * uy + py * ux)
    angle = 0.0 if dist < 1e-9 else math.degrees(math.acos(max(-1.0, min(1.0, along / dist))))
    return dist, along, gap, angle


def costs(holder, target, opponents, backheel: bool, one_touch: bool) -> tuple[float, dict[str, float]]:
    """Chance de réussite de la passe, et coût de chaque adversaire : chance sans lui moins chance avec tous."""
    full = pass_success_probability(holder, target, opponents, backheel, one_touch)
    out = {}
    for opp in opponents:
        others = [o for o in opponents if o.name != opp.name]
        out[opp.name] = pass_success_probability(holder, target, others, backheel, one_touch) - full
    return full, out


def misperceived(opp: dict) -> bool:
    """Le passeur ne l'avait pas dans sa perception, ou le croyait bien moins gênant (moins de la moitié de son coût
    réel). Hors de son champ de vision mais senti (ticket v2-realisme/48) ou bien mémorisé, il est perçu : ce n'est plus
    la vue qui compte (ticket v2-realisme/49, réserve A2 du 48)."""
    return opp["coût perçu"] is None or opp["coût perçu"] < PERCEIVED_SHARE * opp["coût réel"]


def hypothesis(rec: dict) -> str | None:
    """Hypothèse retenue pour une passe contrée, par priorité (ticket 45) ; None si pas contrée ou sans détail."""
    who = rec.get("contre")
    if who is None:
        return None
    opp = rec["adversaires"].get(who)
    if opp is None:
        return None
    if opp["écart décision"] > OFF_AXIS_M and opp["écart frappe"] < ON_AXIS_M:
        return MOVED
    if opp["coût réel"] < UNCOUNTED_COST:
        return UNCOUNTED
    if misperceived(opp):
        return UNSEEN
    if not rec["meilleure"]:
        return NOT_BEST
    return VALUED


def flags(rec: dict) -> list[str]:
    """Hypothèses vraies pour une passe contrée, sans priorité (elles peuvent se cumuler)."""
    who = rec.get("contre")
    opp = rec["adversaires"].get(who) if who is not None else None
    if opp is None:
        return []
    out = []
    if opp["écart décision"] > OFF_AXIS_M and opp["écart frappe"] < ON_AXIS_M:
        out.append(MOVED)
    if opp["coût réel"] < UNCOUNTED_COST:
        out.append(UNCOUNTED)
    if misperceived(opp):
        out.append(UNSEEN)
    if not rec["meilleure"]:
        out.append(NOT_BEST)
    return out


class PassProbe:
    """Contexte des passes au sol décidées en jeu (branchements sans tirage)."""

    def __init__(self) -> None:
        self.pending: tuple[object, dict] | None = None
        self.decided: dict[str, tuple[float, object, dict]] = {}  # porteur -> (instant, action, contexte)
        self.kicks: list[dict] = []

    @staticmethod
    def decision(holder, players, action, seen) -> dict | None:
        if action.kind != "pass" or getattr(action, "lofted", False) or getattr(action, "cross", False) \
                or getattr(action, "target", None) is None:
            return None
        backheel, one_touch = getattr(action, "backheel", False), getattr(action, "one_touch", False)
        rivals = [p for p in players if p.team != holder.team]
        gene = pressure(holder, rivals)
        mates = [p for p in players if p.team == holder.team and p.name != holder.name]
        target = action.target
        chance, real = costs(holder, target, rivals, backheel, one_touch)
        perceived_chance, perceived = (chance, real) if seen is None else costs(holder, target, seen, backheel,
                                                                              one_touch)
        hidden = {p.name for p in unseen(holder, rivals)}
        seen_names = None if seen is None else {p.name for p in seen}
        opponents = {}
        for opp in rivals:
            dist, along, gap, angle = axis_geometry(holder.position, target.position, opp.position)
            opponents[opp.name] = {"distance décision": dist, "avancée décision": along, "écart décision": gap,
                                   "angle décision": angle, "coût réel": real[opp.name],
                                   "coût perçu": perceived.get(opp.name) if seen_names is None or opp.name in seen_names
                                   else None, "non vu": opp.name in hidden}
        safe = sum(1 for m in mates if holder.position.distance_to(m.position) <= SHORT_MAX_M
                   and pass_success_probability(holder, m, rivals) >= SAFE_STRICT)
        return {"poste": holder.poste, "famille": family(holder.poste), "équipe": holder.team,
                "zone": zone(holder.team, holder.position.x), "cible": target.name,
                "longueur": holder.position.distance_to(target.position),
                "pression": pressure_class(sum(holder.position.distance_to(r.position) <= PRESSURE_RADIUS_M
                                               for r in rivals)),
                "chance réelle": chance, "chance perçue": perceived_chance, "sûres": safe,
                "meilleure": bool(getattr(action, "best", True)), "écart de valeur": getattr(action, "gap", 0.0),
                "options": getattr(action, "considered", 1), "rotation": getattr(action, "rotation_s", 0.0),
                "de première": bool(one_touch), "adversaires": opponents,
                # bruit de décision (ticket 50) : notes, gêne, écart-type relatif de l'erreur, meilleur choix réel
                "decisions": effective_rating(holder, "Decisions"), "composure": effective_rating(holder, "Composure"),
                "gêne": gene, "erreur": perception_error(holder, gene),
                "meilleur type": getattr(action, "best_kind", None)}

    def install(self):
        real = {"choose_action": match.choose_action, "_record_decision": match._record_decision,
                "_execute": match._execute}

        def choose_action(holder, players, *args, **kwargs):
            action = real["choose_action"](holder, players, *args, **kwargs)
            self.pending = None
            if not kwargs.get("header"):
                seen = kwargs.get("seen_opponents", args[6] if len(args) > 6 else None)
                snap = self.decision(holder, players, action, seen)
                if snap is not None:
                    self.pending = (action, snap)
            return action

        def record_decision(decisions, memory, holder, rivals, action, now_s, set_piece):
            real["_record_decision"](decisions, memory, holder, rivals, action, now_s, set_piece)
            if self.pending is not None and self.pending[0] is action and not set_piece:
                self.decided[holder.name] = (now_s, action, self.pending[1])
            else:
                self.decided.pop(holder.name, None)
            self.pending = None

        def execute(ball, holder, action, players, rivals, goal, keeper, now_s, set_piece, *args, **kwargs):
            if action.kind == "pass" and not set_piece and not kwargs.get("lost", False):
                self.kick(holder, action, players, now_s)
            return real["_execute"](ball, holder, action, players, rivals, goal, keeper, now_s, set_piece, *args,
                                    **kwargs)

        match.choose_action = choose_action
        match._record_decision = record_decision
        match._execute = execute

        def restore() -> None:
            for name, fn in real.items():
                setattr(match, name, fn)
        return restore

    def kick(self, holder, action, players, now_s: float) -> None:
        """Passe frappée : rattachée à la décision du porteur (même action, ou la même cible après sa rotation)."""
        link = self.decided.pop(holder.name, None)
        if link is None:
            return
        t_dec, decided, snap = link
        same = action is decided or (getattr(action, "target", None) is not None
                                     and action.target.name == snap["cible"] and now_s - t_dec <= LINK_S)
        if not same or getattr(action, "lofted", False) or getattr(action, "cross", False):
            return
        rivals = [p for p in players if p.team != holder.team]
        backheel, one_touch = getattr(action, "backheel", False), getattr(action, "one_touch", False)
        chance, real = costs(holder, action.target, rivals, backheel, one_touch)
        opponents = {}
        for opp in rivals:
            dist, along, gap, angle = axis_geometry(holder.position, action.target.position, opp.position)
            before = snap["adversaires"][opp.name]
            if min(dist, before["distance décision"]) > KEPT_COST:
                continue
            opponents[opp.name] = dict(before, **{"distance frappe": dist, "avancée frappe": along,
                                                  "écart frappe": gap, "angle frappe": angle,
                                                  "coût frappe": real[opp.name]})
        rec = {k: v for k, v in snap.items() if k != "adversaires"}
        rec.update({"instant": now_s, "joueur": holder.name, "délai": now_s - t_dec, "chance frappe": chance,
                    "adversaires": opponents})
        self.kicks.append(rec)


def touches(trace) -> list[tuple[float, str, str]]:
    """Contacts du ballon lus dans la trace, dans l'ordre : réception, tête, duel aérien, perte (récupérateur),
    contrôle raté ; (instant en s, joueur, équipe)."""
    names = {p.name: p.team for p in trace.ticks[0].players} if trace.ticks else {}
    found = [(r.minute * 60.0, r.player, r.team) for r in trace.receptions]
    found += [(h.minute * 60.0, h.player, h.team) for h in trace.headers]
    found += [(d.minute * 60.0, d.winner, d.team) for d in trace.aerial_duels]
    for e in trace.events:
        if e.kind == PERTE and e.other is not None:
            found.append((e.minute * 60.0, e.other, names.get(e.other, "")))
        elif e.kind == CONTROLE_RATE:
            found.append((e.minute * 60.0, e.player, e.team))
    return sorted(found)


def outcomes(trace, kicks: list[dict]) -> None:
    """Complète chaque passe : premier contact (qui, quand), contrée ou non, gardée ou perdue, but encaissé."""
    found = touches(trace)
    times = [f[0] for f in found]
    passes = {(e.player, round(e.minute * 60.0, 3)): e for e in trace.events if e.kind == PASSE}
    goals = [(e.minute * 60.0, e.team) for e in trace.events if e.kind == BUT]
    for rec in kicks:
        t0 = rec["instant"]
        k = bisect_right(times, t0 + 1e-6)
        first = found[k] if k < len(found) else None
        rec["contact"] = None if first is None else first[0] - t0
        rec["premier"] = None if first is None else "adversaire" if first[2] != rec["équipe"] else \
            "cible" if first[1] == rec["cible"] else "coéquipier"
        rec["contrée"] = first is not None and rec["premier"] == "adversaire" and rec["contact"] <= CONTRE_S + 1e-6
        rec["contrée 0,5"] = first is not None and rec["premier"] == "adversaire" and \
            rec["contact"] <= CONTRE_LARGE_S + 1e-6
        rec["contre"] = first[1] if rec["contrée"] else None
        rec["premier joueur"] = None if first is None else first[1]  # premier contact, toute la passe (ticket 47)
        event = passes.get((rec["joueur"], round(t0, 3)))
        kept = None if event is None else long_ball_settler(trace.events, event)[0]
        rec["gardée"] = kept
        rec["but encaissé"] = kept is False and any(team != rec["équipe"] and 0.0 < tg - t0 <= GOAL_WINDOW_S
                                                    for tg, team in goals)
        rec["hypothèse"] = hypothesis(rec)


def fingerprint(trace) -> str:
    """Empreinte d'un match : score, tirs, fautes, remises en jeu et hors-jeu (moteur inchangé)."""
    key = repr((trace.home_goals, trace.away_goals, trace.shots, trace.fouls, trace.restarts, trace.offsides))
    return hashlib.sha256(key.encode()).hexdigest()


def play(i: int, duration_minutes: float = 90.0, probe: bool = True) -> dict:
    """Un match du banc (graine `AUDIT_SEED + i`), relevé ou non."""
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    collector = PassProbe()
    restore = collector.install() if probe else (lambda: None)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes)
    finally:
        restore()
    if probe:
        outcomes(trace, collector.kicks)
    ground = sum(1 for e in trace.events if e.kind == PASSE and e.detail is None)
    return {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
            "empreinte": fingerprint(trace), "passes": collector.kicks, "passes au sol du journal": ground,
            "buts": trace.home_goals + trace.away_goals}


def _share(n: int, total: int) -> str:
    return f"{n} / {total} ({n / max(1, total):.1%})"


def _by(pool: list[dict], key) -> dict:
    """Part des passes contrées par valeur de `key` (fonction ou clé)."""
    get = key if callable(key) else (lambda r: r[key])
    total, hit = Counter(get(r) for r in pool), Counter(get(r) for r in pool if r["contrée"])
    return {str(k): _share(hit[k], v) for k, v in sorted(total.items(), key=lambda kv: -kv[1])}


def _threat(rec: dict, at: str):
    """Adversaire devant le passeur (30° ou moins) le plus proche, à la décision ou à la frappe."""
    front = [o for o in rec["adversaires"].values() if o.get(f"angle {at}", 180.0) <= FRONT_DEG]
    return min(front, key=lambda o: o[f"distance {at}"], default=None)


def aggregate(results: list[dict]) -> dict:
    n = len(results)
    pool = [r for res in results for r in res["passes"]]
    blocked = [r for r in pool if r["contrée"]]
    out: dict = {"matchs": n, "buts par match": sum(res["buts"] for res in results) / max(1, n),
                 "passes au sol relevées par match": len(pool) / max(1, n),
                 "passes au sol du journal par match (coups de pied arrêtés compris)":
                     sum(res["passes au sol du journal"] for res in results) / max(1, n),
                 "contrées au départ (0,3 s)": _share(len(blocked), len(pool)),
                 "contrées au départ (0,5 s)": _share(sum(r["contrée 0,5"] for r in pool), len(pool)),
                 "contrées au départ par match": len(blocked) / max(1, n)}
    lost = [r for r in pool if r["gardée"] is False]
    out["passes au sol perdues"] = _share(len(lost), len(pool))
    out["dont contrées au départ"] = _share(sum(r["contrée"] for r in lost), len(lost))
    out["contrées : gardées quand même"] = _share(sum(r["gardée"] is True for r in blocked), len(blocked))
    out["contrées : but encaissé dans les 15 s, par match"] = sum(r["but encaissé"] for r in blocked) / max(1, n)
    out["perdues sans contre : but encaissé dans les 15 s, par match"] = \
        sum(r["but encaissé"] and not r["contrée"] for r in pool) / max(1, n)
    out["contrées, par zone"] = _by(pool, "zone")
    out["contrées, par famille du passeur"] = _by(pool, "famille")
    out["contrées, par pression"] = _by(pool, "pression")
    out["contrées, de première ou non"] = _by(pool, lambda r: "de première" if r["de première"] else "après contrôle")
    out["contrées, avec ou sans rotation"] = _by(pool, lambda r: "rotation" if r["rotation"] > 0 else "sans rotation")
    out["contrées, option la meilleure ou non"] = _by(pool, lambda r: "meilleure" if r["meilleure"] else "pas la meilleure")
    out["contrées, passe sûre disponible"] = _by(pool, lambda r: "oui" if r["sûres"] else "non")
    out["contrées, adversaire le plus proche devant à la frappe"] = _by(
        pool, lambda r: (lambda o: "aucun à 8 m" if o is None else band(o["distance frappe"], DIST_BANDS))(
            _threat(r, "frappe")))
    out["contrées, adversaire le plus proche devant à la décision"] = _by(
        pool, lambda r: (lambda o: "aucun à 8 m" if o is None else band(o["distance décision"], DIST_BANDS))(
            _threat(r, "décision")))
    # l'adversaire qui contre : où était-il, que coûtait-il
    hitters = [r["adversaires"][r["contre"]] for r in blocked if r["contre"] in r["adversaires"]]
    out["qui contre : distance au passeur à la frappe"] = dict(Counter(band(o["distance frappe"], DIST_BANDS)
                                                                       for o in hitters).most_common())
    out["qui contre : devant (30°) à la frappe"] = _share(sum(o["angle frappe"] <= FRONT_DEG for o in hitters),
                                                          len(hitters))
    out["qui contre : écart à la trajectoire à la décision"] = dict(Counter(
        band(o["écart décision"], GAP_BANDS) or "3 m et plus" for o in hitters).most_common())
    out["qui contre : écart à la trajectoire à la frappe"] = dict(Counter(
        band(o["écart frappe"], GAP_BANDS) or "3 m et plus" for o in hitters).most_common())
    out["qui contre : non vu à la décision"] = _share(sum(o["non vu"] for o in hitters), len(hitters))
    out["qui contre : coût réel moyen à la décision"] = round(sum(o["coût réel"] for o in hitters) / max(1, len(hitters)), 3)
    out["qui contre : coût réel moyen à la frappe"] = round(sum(o["coût frappe"] for o in hitters) / max(1, len(hitters)), 3)
    out["qui contre : coût perçu moyen à la décision (non perçu = 0)"] = round(
        sum(o["coût perçu"] or 0.0 for o in hitters) / max(1, len(hitters)), 3)
    out["contrées : délai décision-frappe moyen (s)"] = round(sum(r["délai"] for r in blocked) / max(1, len(blocked)), 2)
    out["toutes : délai décision-frappe moyen (s)"] = round(sum(r["délai"] for r in pool) / max(1, len(pool)), 2)
    out["contrées : chance réelle moyenne à la décision"] = round(
        sum(r["chance réelle"] for r in blocked) / max(1, len(blocked)), 3)
    out["contrées : chance perçue moyenne à la décision"] = round(
        sum(r["chance perçue"] for r in blocked) / max(1, len(blocked)), 3)
    out["contrées : chance réelle moyenne à la frappe"] = round(
        sum(r["chance frappe"] for r in blocked) / max(1, len(blocked)), 3)
    # hypothèses : par priorité, puis sans priorité (cumulables)
    ranked = Counter(r["hypothèse"] or "sans détail" for r in blocked)
    out["hypothèse retenue (par priorité)"] = {h: _share(ranked[h], len(blocked))
                                               for h in HYPOTHESES + ("sans détail",)}
    goals_by = Counter(r["hypothèse"] or "sans détail" for r in blocked if r["but encaissé"])
    out["buts encaissés après une passe contrée, par hypothèse (par match)"] = {
        h: round(goals_by[h] / max(1, n), 3) for h in HYPOTHESES + ("sans détail",)}
    flagged = Counter(f for r in blocked for f in flags(r))
    out["hypothèses vraies (cumulables)"] = {h: _share(flagged[h], len(blocked)) for h in HYPOTHESES[:-1]}
    # calibration : chance réelle annoncée à la décision contre l'issue
    bins: dict[str, list[int]] = {}
    for r in pool:
        cell = bins.setdefault(calibration_bin(r["chance réelle"]), [0, 0, 0])
        cell[0] += 1
        cell[1] += r["contrée"]
        cell[2] += r["gardée"] is True
    out["calibration (chance réelle à la décision : contrées, gardées, n)"] = {
        b: f"contrées {c / t:.0%}, gardées {k / t:.0%} (n = {t})" for b, (t, c, k) in sorted(bins.items())
        if t >= CALIBRATION_MIN}
    # contact près du passeur : coût annoncé à la frappe contre part qui contre, par écart à la trajectoire
    near: dict[str, list[float]] = {}
    for r in pool:
        for name, o in r["adversaires"].items():
            if not 0.0 < o["avancée frappe"] <= NEAR_PASSER_M:
                continue
            label = band(o["écart frappe"], GAP_BANDS)
            if label is None:
                continue
            cell = near.setdefault(label, [0, 0, 0.0])
            cell[0] += 1
            cell[1] += r["contre"] == name
            cell[2] += o["coût frappe"]
    out["près du passeur (avancée 3 m au plus), par écart : contre réel / coût annoncé (n)"] = {
        label: f"{c / t:.0%} / {s / t:.0%} (n = {t})" for label, (t, c, s) in
        sorted(near.items(), key=lambda kv: [g for _, g in GAP_BANDS].index(kv[0])) if t >= CALIBRATION_MIN}
    out.update(near_passer_fit(pool))
    out.update(noise_profile(pool))
    return out


def noise_profile(pool: list[dict]) -> dict:
    """Bruit de décision (ticket v2-realisme/50) : part des passes qui ne sont pas le meilleur choix, par Decisions,
    Composure, pression et nombre d'options ; profil des passes contrées par bruit ; écart-type relatif de l'erreur."""
    def by(key, bands=None) -> dict:
        get = (lambda r: band(r[key], bands)) if bands else (lambda r: r[key])
        total, miss = Counter(get(r) for r in pool), Counter(get(r) for r in pool if not r["meilleure"])
        order = [b for _, b in bands] if bands else sorted(total)
        return {str(k): _share(miss[k], total[k]) for k in order if total[k]}
    noisy = [r for r in pool if r["contre"] is not None and r["hypothèse"] == NOT_BEST]
    out: dict = {"pas le meilleur choix, par Decisions": by("decisions", DECISIONS_BANDS),
                 "pas le meilleur choix, par Composure": by("composure", COMPOSURE_BANDS),
                 "pas le meilleur choix, par pression": by("pression"),
                 "pas le meilleur choix, par nombre d'options": by("options", OPTION_BANDS)}
    for label, key, bands in (("Decisions", "decisions", DECISIONS_BANDS), ("Composure", "composure", COMPOSURE_BANDS),
                              ("nombre d'options", "options", OPTION_BANDS)):
        out[f"contrées par bruit, par {label}"] = _shares_of(Counter(band(r[key], bands) for r in noisy), len(noisy),
                                                             [b for _, b in bands])
    out["contrées par bruit, par pression"] = _shares_of(Counter(r["pression"] for r in noisy), len(noisy),
                                                         ["0", "1", "2 ou plus"])
    out["contrées par bruit, meilleur choix réel"] = _shares_of(Counter(str(r["meilleur type"]) for r in noisy),
                                                               len(noisy), None)
    for label, group in (("toutes les passes", pool), ("pas le meilleur choix", [r for r in pool if not r["meilleure"]]),
                         ("meilleur choix", [r for r in pool if r["meilleure"]]), ("contrées par bruit", noisy)):
        n = max(1, len(group))
        out[f"{label} : erreur relative moyenne / chance réelle moyenne / gêne moyenne (n)"] = (
            f"{sum(r['erreur'] for r in group) / n:.3f} / {sum(r['chance réelle'] for r in group) / n:.3f} / "
            f"{sum(r['gêne'] for r in group) / n:.3f} (n = {len(group)})")
    return out


def _shares_of(counter: Counter, total: int, order) -> dict:
    keys = order if order is not None else [k for k, _ in counter.most_common()]
    return {str(k): _share(counter[k], total) for k in keys if counter[k]}


def near_passer_fit(pool: list[dict]) -> dict:
    """Ajustement de la table de coupe près du passeur (ticket v2-realisme/47, méthode du 18j) : pour chaque adversaire
    à une avancée de 3 m au plus le long de la passe, à la frappe, part des cas où il est le premier à toucher le
    ballon (toute la passe, et dans les 0,3 s), par tranche d'écart à la trajectoire. À comparer à `_CUT_NEAR_PASSER`."""
    cells: dict[str, list[int]] = {}
    for r in pool:
        for name, o in r["adversaires"].items():
            if not 0.0 < o["avancée frappe"] <= NEAR_PASSER_M:
                continue
            label = band(o["écart frappe"], FIT_BANDS)
            if label is None:
                continue
            cell = cells.setdefault(label, [0, 0, 0])
            cell[0] += 1
            cell[1] += r.get("premier joueur") == name
            cell[2] += r["contre"] == name
    order = [g for _, g in FIT_BANDS]
    return {"près du passeur (avancée 3 m au plus), par écart fin : premier au contact, toute la passe / dans les 0,3 s (n)": {
        label: f"{f / t:.3f} / {c / t:.3f} (n = {t})" for label, (t, f, c) in
        sorted(cells.items(), key=lambda kv: order.index(kv[0]))}}


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=10)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    args = parser.parse_args(argv)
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
    for r in results:
        print(f"  {r['match']:3d} {r['affiche']}  passes au sol {len(r['passes'])}, contrées "
              f"{sum(p['contrée'] for p in r['passes'])}", flush=True)
    out = aggregate(results)
    out["durée (min)"] = round((time.perf_counter() - started) / 60.0, 1)
    for k, v in out.items():
        if isinstance(v, dict):
            print(f"{k} :")
            for kk, vv in v.items():
                print(f"    {kk} : {vv}")
        else:
            print(f"{k} : {v:.3f}" if isinstance(v, float) else f"{k} : {v}")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"série": out, "matchs": [{k: v for k, v in r.items() if k != "passes"} for r in results],
                       "contrées": [p for r in results for p in r["passes"] if p["contrée"]]},
                      f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
