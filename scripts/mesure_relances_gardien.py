r"""Relevé des relances longues du gardien (V2, ticket v2-collectif/15e2a) : sans changer le moteur, pour chaque long
ballon (relance longue du gardien en jeu, sortie de but jouée long, relance longue d'un central), relève le départ
(contexte de la décision), la retombée (point, premier joueur au contact, duel aérien) et la suite (gardé ou non, tir
et but adverses dans les 15 s, position du gardien et du bloc à la perte).

Le branchement enveloppe `match.choose_action` et `match._record_decision`, et n'appelle que des fonctions sans tirage
(`pass_success_probability`) : mêmes matchs qu'à `measure_v2` (graines `AUDIT_SEED + i`), mêmes empreintes (test
`tests/test_mesure_relances_gardien.py`). Le reste se lit dans la trace : journal des événements, piste du ballon,
réceptions, têtes, duels aériens, joueurs envoyés au ballon.

Seuils de mesure validés par le propriétaire le 03/12/2026 (ticket `.scratch/v2-collectif/issues/15e2a-*.md`).

Usage (PC) : .venv\Scripts\python.exe -m scripts.mesure_relances_gardien 100 --processus 19 [--debut 0] [--json f.json]"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import statistics
import sys
import time
from bisect import bisect_left
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.graines_validation import check_series
from scripts.v2_indicators import long_ball_settler
from v2engine import match
from v2engine.geometry import PITCH_LENGTH_M, Vec2
from v2engine.match import RELANCE_LONGUE
from v2engine.possession import LONG_PASS_M, PRESSURE_RADIUS_M, pass_success_probability
from v2engine.restart import GOAL_KICK
from v2engine.trace import ARRET, BUT, CONTROLE_RATE, DUEL_EPAULE, FAUTE, HORS_JEU, PASSE, PERTE, REMISE

AUDIT_SEED = 20260923  # graines du banc (`scripts.measure_v2`)
SAFE_STRICT = 0.85  # passe courte sûre (comme le 44)
SHORT_MAX_M = LONG_PASS_M  # passe courte : 25 m au plus
MARKED_M = 5.0  # cible marquée : adversaire à 5 m ou moins au départ
PRECISE_M = 5.0  # retombée précise : à 5 m ou moins du point visé
WINDOW_S = 15.0  # tir ou but adverse après la perte
SECONDS_PER_MATCH = 110.0  # un match relevé, un processus (repère du 44)
PARALLEL_EFFICIENCY = 0.65

GARDIEN, SORTIE, CENTRAL = "gardien en jeu", "sortie de but", "central en jeu"
ORIGINS = (GARDIEN, SORTIE, CENTRAL)
CIBLE, COEQUIPIER, ADVERSAIRE, PERSONNE = "la cible", "un autre coéquipier", "un adversaire", "personne"


def from_own_goal(team: str, x: float) -> float:
    """Distance à sa ligne de but (le domicile défend x = 0, sans changement de côté dans le moteur)."""
    return x if team == "home" else PITCH_LENGTH_M - x


def landing_zone(team: str, x: float) -> str:
    d = from_own_goal(team, x)
    return "sa moitié" if d < PITCH_LENGTH_M / 2 else "moitié adverse, avant 35 m du but" \
        if d < PITCH_LENGTH_M - 35.0 else "à 35 m du but adverse ou moins"


class LaunchProbe:
    """Contexte des relances longues décidées en jeu par un gardien ou un central (branchements sans tirage)."""

    def __init__(self) -> None:
        self.pending: tuple[object, dict] | None = None
        self.snapshots: dict[tuple[str, float], dict] = {}

    @staticmethod
    def snapshot(holder, players, action) -> dict | None:
        if action.kind != "pass" or not getattr(action, "lofted", False) or getattr(action, "cross", False) \
                or holder.poste not in ("GK", "DC"):
            return None
        rivals = [p for p in players if p.team != holder.team]
        mates = [p for p in players if p.team == holder.team and p.name != holder.name]
        target = action.target
        safe = sum(1 for m in mates if holder.position.distance_to(m.position) <= SHORT_MAX_M
                   and pass_success_probability(holder, m, rivals) >= SAFE_STRICT)
        return {"poste": holder.poste, "en main": bool(holder.in_hands),
                "distance au but": from_own_goal(holder.team, holder.position.x),
                "pression": sum(holder.position.distance_to(r.position) <= PRESSURE_RADIUS_M for r in rivals),
                "cible": target.name, "cible poste": target.poste, "cible xy": (target.position.x, target.position.y),
                "cible distance": holder.position.distance_to(target.position),
                "cible marquée": any(r.position.distance_to(target.position) <= MARKED_M for r in rivals),
                "chance en l'air": pass_success_probability(holder, target, rivals, lofted=True), "sûres": safe}

    def install(self):
        real = {"choose_action": match.choose_action, "_record_decision": match._record_decision}

        def choose_action(holder, players, *args, **kwargs):
            action = real["choose_action"](holder, players, *args, **kwargs)
            if not kwargs.get("header"):
                snap = self.snapshot(holder, players, action)
                self.pending = None if snap is None else (action, snap)
            return action

        def record_decision(decisions, memory, holder, rivals, action, now_s, set_piece):
            real["_record_decision"](decisions, memory, holder, rivals, action, now_s, set_piece)
            if self.pending is not None and self.pending[0] is action:
                self.snapshots[(holder.name, round(now_s, 3))] = dict(self.pending[1], coup_de_pied_arrete=set_piece)
            self.pending = None

        match.choose_action = choose_action
        match._record_decision = record_decision

        def restore() -> None:
            match.choose_action = real["choose_action"]
            match._record_decision = real["_record_decision"]
        return restore


class Timeline:
    """Accès par instant (s) aux images enregistrées et à la piste du ballon d'une trace."""

    def __init__(self, trace) -> None:
        self.ticks = trace.ticks
        self.tick_s = [t.minute * 60.0 for t in trace.ticks]
        self.track = trace.ball_track
        self.track_s = [p.minute * 60.0 for p in trace.ball_track]

    def tick(self, t: float):
        if not self.ticks:
            return None
        i = bisect_left(self.tick_s, t)
        near = [j for j in (i - 1, i) if 0 <= j < len(self.ticks)]
        return self.ticks[min(near, key=lambda j: abs(self.tick_s[j] - t))]

    def position(self, name: str, t: float) -> Vec2 | None:
        tick = self.tick(t)
        p = None if tick is None else next((q for q in tick.players if q.name == name), None)
        return None if p is None else p.position

    def ball(self, t: float) -> Vec2 | None:
        if not self.track:
            return None
        i = min(bisect_left(self.track_s, t), len(self.track) - 1)
        return self.track[i].position

    def landing(self, t0: float, t_end: float) -> Vec2 | None:
        """Premier point de la piste revenu « au sol » (touché ou rebond) après le vol qui part de `t0`."""
        flying = False
        for i in range(bisect_left(self.track_s, t0), len(self.track)):
            point = self.track[i]
            if self.track_s[i] > t_end + 1.0:
                return None
            if point.mode != "sol":
                flying = True
            elif flying:
                return point.position
        return None


LINK_S = 3.0  # la passe part après la rotation du porteur (ticket v2-realisme/07e) : décision 3 s au plus avant


def linked(table: dict, player: str, t: float, target: str | None = None):
    """Dernière entrée de `table` ((joueur, instant) -> valeur) pour `player`, à `LINK_S` au plus avant `t`, et vers
    `target` si la valeur porte une cible."""
    best = None
    for (name, when), value in table.items():
        if name != player or not t - LINK_S - 1e-6 <= when <= t + 1e-6:
            continue
        aimed = value.get("cible") if isinstance(value, dict) else getattr(value, "target", None)
        if target is not None and aimed is not None and aimed != target:
            continue
        if best is None or when > best[0]:
            best = (when, value)
    return None if best is None else best[1]


def launches(trace, snapshots: dict) -> list[tuple[str, object, dict | None]]:
    """Longs ballons du match dans l'ordre : (origine, événement de départ, contexte de la décision ou None). Un coup
    franc joué long n'est pas une relance en jeu (réserve A3 du 15e1) : écarté."""
    postes = {p.name: p.poste for p in trace.ticks[0].players} if trace.ticks else {}
    long_flags = iter([r.long for r in trace.restarts if r.kind == GOAL_KICK])
    out = []
    for e in trace.events:
        if e.kind == REMISE and e.detail == GOAL_KICK:
            if next(long_flags, False):
                out.append((SORTIE, e, None))
        elif e.kind == PASSE and e.detail == RELANCE_LONGUE and postes.get(e.player) in ("GK", "DC"):
            snap = linked(snapshots, e.player, e.minute * 60.0, e.other)
            if snap is not None and snap["coup_de_pied_arrete"]:
                continue
            out.append((GARDIEN if postes[e.player] == "GK" else CENTRAL, e, snap))
    return out


def keeper_ball_origin(events, start) -> str:
    """D'où vient le ballon que le gardien relance : l'événement du ballon qui précède sa passe (un duel d'épaule, une
    faute laissée jouer ou un hors-jeu non sifflé ne disent pas d'où vient le ballon : on remonte)."""
    cause = events[start.cause] if start.cause is not None else None
    while cause is not None and cause.kind in (DUEL_EPAULE, FAUTE, HORS_JEU):
        cause = events[cause.cause] if cause.cause is not None else None
    if cause is None:
        return "inconnu"
    if cause.kind == ARRET:
        return f"arrêt ({cause.detail})"
    if cause.kind == PASSE and cause.team == start.team:
        return "passe d'un coéquipier"
    if cause.kind == PERTE and cause.team != start.team:
        return "récupération"
    if cause.kind == CONTROLE_RATE:
        return "ballon libre"
    return str(cause.kind)


def first_contact(trace, start, t_end: float) -> tuple[str | None, str | None]:
    """Premier joueur à toucher le ballon après le départ, et son équipe : réception, tête, duel aérien, perte
    (récupérateur) ou contrôle raté, le plus tôt entre le départ et l'événement qui tranche."""
    t0 = start.minute * 60.0
    names = {p.name: p.team for p in trace.ticks[0].players} if trace.ticks else {}
    found: list[tuple[float, str, str]] = []
    for r in trace.receptions:
        found.append((r.minute * 60.0, r.player, r.team))
    for h in trace.headers:
        found.append((h.minute * 60.0, h.player, h.team))
    for d in trace.aerial_duels:
        found.append((d.minute * 60.0, d.winner, d.team))
    for e in trace.events:
        if e.kind == PERTE and e.other is not None:
            found.append((e.minute * 60.0, e.other, names.get(e.other, "")))
        elif e.kind == CONTROLE_RATE:
            found.append((e.minute * 60.0, e.player, e.team))
    inside = [f for f in found if t0 < f[0] <= t_end + 1e-6]
    if not inside:
        return None, None
    _, player, team = min(inside, key=lambda f: f[0])
    return player, team


def records(trace, snapshots: dict) -> list[dict]:
    """Un enregistrement par long ballon : départ, retombée, suite."""
    timeline = Timeline(trace)
    events = trace.events
    decisions = {(d.player, round(d.minute * 60.0, 3)): d for d in trace.decisions}
    goals = [(e.minute * 60.0, e.team) for e in events if e.kind == BUT]
    shots = [(s.minute * 60.0, s.team) for s in trace.shots]
    keepers = {p.team: p.name for p in trace.ticks[0].players if p.poste == "GK"} if trace.ticks else {}
    out = []
    for origin, e, snap in launches(trace, snapshots):
        kept, settler = long_ball_settler(events, e)
        if kept is None:
            continue
        t0, team = e.minute * 60.0, e.team
        t_end = settler.minute * 60.0
        target = e.other
        aim = Vec2(*snap["cible xy"]) if snap is not None else (timeline.position(target, t0) if target else None)
        if snap is not None:
            marked = snap["cible marquée"]
        else:
            tick = timeline.tick(t0)
            marked = aim is not None and tick is not None and any(
                p.team != team and p.position.distance_to(aim) <= MARKED_M for p in tick.players)
        land = timeline.landing(t0, t_end)
        player, p_team = first_contact(trace, e, t_end)
        first = PERSONNE if player is None else CIBLE if player == target else \
            COEQUIPIER if p_team == team else ADVERSAIRE
        duels = [d for d in trace.aerial_duels if t0 < d.minute * 60.0 <= t_end + 1e-6]
        sent = [a for a in trace.aerial if abs(a.minute * 60.0 - t0) < 0.051]
        rec = {"origine": origin, "instant": t0, "équipe": team, "joueur": e.player, "cible": target,
               "gardé": kept, "premier au contact": first,
               "duel aérien": bool(duels), "duel gagné": bool(duels) and duels[0].team == team,
               "envoyés (passeur)": sum(len(a.players) for a in sent if a.passing),
               "envoyés (adversaire)": sum(len(a.players) for a in sent if not a.passing),
               "cible marquée": marked,
               "retombée": None if land is None else landing_zone(team, land.x),
               "écart au point visé": None if land is None or aim is None else land.distance_to(aim),
               "longueur": None}
        start_ball = timeline.ball(t0)
        if land is not None and start_ball is not None:
            rec["longueur"] = start_ball.distance_to(land)
        if snap is not None:
            dec = linked(decisions, e.player, t0, target)
            rec["départ"] = {k: v for k, v in snap.items() if k not in ("cible xy", "coup_de_pied_arrete")}
            rec["départ"]["origine du ballon"] = keeper_ball_origin(events, e) if origin == GARDIEN else None
            if dec is not None and dec.best_short_value is not None and dec.best_long_value is not None:
                rec["départ"]["long mieux valorisé"] = dec.best_long_value > dec.best_short_value
        if not kept:
            rec["tir adverse en 15 s"] = any(tt != team and 0.0 < ts - t_end <= WINDOW_S for ts, tt in shots)
            rec["but encaissé en 15 s"] = any(tt != team and 0.0 < tg - t_end <= WINDOW_S for tg, tt in goals)
            tick = timeline.tick(t_end)
            ball = timeline.ball(t_end)
            if tick is not None and ball is not None:
                own = [p for p in tick.players if p.team == team and p.poste != "GK"]
                keeper = next((p for p in tick.players if p.name == keepers.get(team)), None)
                depths = [from_own_goal(team, p.position.x) for p in own]
                rec["à la perte"] = {
                    "gardien à sa ligne (m)": None if keeper is None else from_own_goal(team, keeper.position.x),
                    "coéquipiers entre le ballon et son but": sum(d < from_own_goal(team, ball.x) for d in depths),
                    "longueur du bloc (m)": max(depths) - min(depths) if depths else None,
                    "ballon à son but (m)": from_own_goal(team, ball.x)}
        out.append(rec)
    return out


def fingerprint(trace) -> str:
    """Empreinte d'un match : score, tirs, fautes, remises en jeu et hors-jeu (moteur inchangé)."""
    key = repr((trace.home_goals, trace.away_goals, trace.shots, trace.fouls, trace.restarts, trace.offsides))
    return hashlib.sha256(key.encode()).hexdigest()


def play(i: int, duration_minutes: float = 90.0, probe: bool = True) -> dict:
    """Un match du banc (graine `AUDIT_SEED + i`), relevé ou non."""
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    collector = LaunchProbe()
    restore = collector.install() if probe else (lambda: None)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes)
    finally:
        restore()
    goals = sum(1 for e in trace.events if e.kind == BUT)
    return {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
            "empreinte": fingerprint(trace), "buts": goals,
            "longs ballons": records(trace, collector.snapshots) if probe else []}


def _share(n: int, total: int) -> str:
    return f"{n} / {total} ({n / max(1, total):.0%})"


def _shares(counter: Counter, total: int) -> dict:
    return {k: _share(v, total) for k, v in counter.most_common()}


def _mean(values: list[float]) -> str:
    values = [v for v in values if v is not None]
    if not values:
        return "—"
    return f"{statistics.fmean(values):.1f} (médiane {statistics.median(values):.1f}, n = {len(values)})"


def aggregate(results: list[dict]) -> dict:
    n = max(1, len(results))
    out: dict = {"matchs": len(results), "buts par match": sum(r["buts"] for r in results) / n}
    balls = [b for r in results for b in r["longs ballons"]]
    for origin in ORIGINS:
        pool = [b for b in balls if b["origine"] == origin]
        lost = [b for b in pool if not b["gardé"]]
        o = {"par match": round(len(pool) / n, 2), "gardés": _share(sum(b["gardé"] for b in pool), len(pool)),
             "premier au contact": _shares(Counter(b["premier au contact"] for b in pool), len(pool)),
             "gardés selon le premier au contact": {
                 k: _share(sum(b["gardé"] for b in pool if b["premier au contact"] == k), v)
                 for k, v in Counter(b["premier au contact"] for b in pool).most_common()},
             "duel aérien": _share(sum(b["duel aérien"] for b in pool), len(pool)),
             "duels aériens gagnés": _share(sum(b["duel gagné"] for b in pool), sum(b["duel aérien"] for b in pool)),
             "envoyés au ballon (passeur ; adversaire)":
                 f"{statistics.fmean([b['envoyés (passeur)'] for b in pool] or [0]):.2f} ; "
                 f"{statistics.fmean([b['envoyés (adversaire)'] for b in pool] or [0]):.2f}",
             "cible marquée au départ": _share(sum(bool(b["cible marquée"]) for b in pool), len(pool)),
             "gardés, cible marquée / libre":
                 f"{_share(sum(b['gardé'] for b in pool if b['cible marquée']), sum(bool(b['cible marquée']) for b in pool))}"
                 f" ; {_share(sum(b['gardé'] for b in pool if not b['cible marquée']), sum(not b['cible marquée'] for b in pool))}",
             "retombée": _shares(Counter(b["retombée"] for b in pool), len(pool)),
             "gardés selon la retombée": {k: _share(sum(b["gardé"] for b in pool if b["retombée"] == k), v)
                                         for k, v in Counter(b["retombée"] for b in pool).most_common()},
             "longueur (m)": _mean([b.get("longueur") for b in pool]),
             "écart au point visé (m)": _mean([b["écart au point visé"] for b in pool]),
             "retombée précise (5 m)": _share(sum(b["écart au point visé"] is not None
                                                  and b["écart au point visé"] <= PRECISE_M for b in pool),
                                              sum(b["écart au point visé"] is not None for b in pool)),
             "gardés, précise / imprécise":
                 f"{_share(sum(b['gardé'] for b in pool if _precise(b)), sum(_precise(b) is True for b in pool))} ; "
                 f"{_share(sum(b['gardé'] for b in pool if _precise(b) is False), sum(_precise(b) is False for b in pool))}",
             "perdus par match": round(len(lost) / n, 2),
             "perdus suivis d'un tir adverse en 15 s": _share(sum(b["tir adverse en 15 s"] for b in lost), len(lost)),
             "perdus suivis d'un but en 15 s": _share(sum(b["but encaissé en 15 s"] for b in lost), len(lost)),
             "buts encaissés en 15 s après une perte, par match":
                 round(sum(b["but encaissé en 15 s"] for b in lost) / n, 3),
             "causes des pertes": _shares(Counter(loss_cause(b) for b in lost), len(lost)),
             "buts selon la cause": _shares(Counter(loss_cause(b) for b in lost if b["but encaissé en 15 s"]),
                                            sum(b["but encaissé en 15 s"] for b in lost))}
        at_loss = [b["à la perte"] for b in lost if "à la perte" in b]
        for key in ("gardien à sa ligne (m)", "coéquipiers entre le ballon et son but", "longueur du bloc (m)",
                    "ballon à son but (m)"):
            o[f"à la perte : {key}"] = _mean([a[key] for a in at_loss])
            o[f"à la perte suivie d'un but : {key}"] = _mean(
                [b["à la perte"][key] for b in lost if "à la perte" in b and b["but encaissé en 15 s"]])
        starts = [b["départ"] for b in pool if "départ" in b]
        if starts:
            o["départ : relevés"] = len(starts)
            if origin == GARDIEN:
                o["départ : origine du ballon"] = _shares(Counter(s["origine du ballon"] for s in starts), len(starts))
                o["départ : ballon en main"] = _share(sum(s["en main"] for s in starts), len(starts))
            o["départ : pression (adversaires à 5 m)"] = _shares(Counter(min(s["pression"], 2) for s in starts),
                                                                  len(starts))
            o["départ : distance à son but (m)"] = _mean([s["distance au but"] for s in starts])
            o["départ : poste de la cible"] = _shares(Counter(s["cible poste"] for s in starts), len(starts))
            o["départ : distance de la cible (m)"] = _mean([s["cible distance"] for s in starts])
            o["départ : chance réelle en l'air"] = _mean([s["chance en l'air"] for s in starts])
            o["départ : au moins une passe courte sûre"] = _share(sum(s["sûres"] > 0 for s in starts), len(starts))
            o["départ : relance longue mieux valorisée que la meilleure courte"] = _share(
                sum(bool(s.get("long mieux valorisé")) for s in starts), sum("long mieux valorisé" in s for s in starts))
            o["gardés selon l'origine du ballon"] = {
                k: _share(sum(b["gardé"] for b in pool if b.get("départ", {}).get("origine du ballon") == k), v)
                for k, v in Counter(s["origine du ballon"] for s in starts).most_common()} if origin == GARDIEN else {}
        out[origin] = o
    return out


def _precise(b: dict) -> bool | None:
    gap = b["écart au point visé"]
    return None if gap is None else gap <= PRECISE_M


def loss_cause(b: dict) -> str:
    """Cause d'une perte, pour le partage des pertes et des buts (conclusion du ticket)."""
    if b["premier au contact"] == PERSONNE:
        return "personne au contact (sortie, coup de sifflet)"
    if b["retombée"] is None and b["premier au contact"] == ADVERSAIRE:
        return "contré au départ (touché par un adversaire avant de retomber)"
    if b["duel aérien"] and not b["duel gagné"]:
        return "duel aérien perdu"
    if b["premier au contact"] == ADVERSAIRE:
        return "adversaire seul au contact, retombée " + ("précise" if _precise(b) else "imprécise")
    return "son équipe au contact, puis perdu"


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=10)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    parser.add_argument("--relire", help="refait le résumé depuis le JSON d'un relevé, sans rejouer les matchs")
    args = parser.parse_args(argv)
    if args.relire:
        with open(args.relire, encoding="utf-8") as f:
            _print(aggregate(json.load(f)["matchs"]))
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
    out = aggregate(results)
    out["durée (min)"] = round((time.perf_counter() - started) / 60.0, 1)
    _print(out)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"série": out, "matchs": results}, f, ensure_ascii=False, indent=1)


def _print(out: dict) -> None:
    for k, v in out.items():
        if isinstance(v, dict):
            print(f"{k} :")
            for kk, vv in v.items():
                if isinstance(vv, dict):
                    print(f"    {kk} :")
                    for k3, v3 in vv.items():
                        print(f"        {k3} : {v3}")
                else:
                    print(f"    {kk} : {vv}")
        else:
            print(f"{k} : {v:.3f}" if isinstance(v, float) else f"{k} : {v}")


if __name__ == "__main__":
    main(sys.argv[1:])
