r"""Diagnostic des buts en transition (V2, ticket v2-realisme/L110), moteur inchangé.

But en transition : définition du banc (`v2_indicators`, ticket 31e) : but marqué 15 s ou moins après que l'équipe
qui marque a récupéré le ballon, la récupération étant le dernier changement d'équipe du porteur (remises en jeu
comprises ; la possession se clôt au but, l'engagement n'est pas une récupération).

Lecture seule : l'`observer` de `match.simulate_match` (appelé à chaque pas) et une enveloppe de `match.think` qui note
le rôle, l'action et l'allure (`Intention.intensity`) décidés par chaque joueur, sans rien changer à l'intention rendue.
Le journal (`trace.events`) donne le mode de la perte, `trace.shots` le tir du but.

Relevé par récupération : genre (dans le jeu, gardien, remise en jeu), mode de la perte, distance au but adverse,
défenseurs de champ de l'équipe qui a perdu plus près de leur but que le ballon (« derrière le ballon ») à la
récupération, à + 5 s et à + 10 s, tir et but dans les 15 s. Relevé par but en transition : durée, passes, porteurs,
vitesse des porteurs, tir (lieu, origine, qualité), derrière le ballon au tir, nombres d'attaquants et de défenseurs
de champ à 25 m ou moins du but au tir, et, pour chaque défenseur de champ : poste, rôle, action et allure décidés au
tir, à sa place ou non (distance à `home_target`), vitesse moyenne pendant le contre, énergie à la récupération.

Usage (PC) :
  relevé : .venv\Scripts\python.exe -m scripts.sonde_transitions 100 --processus 19 --json f.json
  analyse : .venv\Scripts\python.exe -m scripts.sonde_transitions --analyse f.json
  comparaison : .venv\Scripts\python.exe -m scripts.sonde_transitions --comparer avant.json apres.json"""

from __future__ import annotations

import argparse
import bisect
import json
import math
import random
import statistics
import sys
import time
from collections import Counter, deque
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.graines_validation import check_series
from scripts.mesure_conduite_surface import _bootstrap, _print
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from v2engine import match
from v2engine.trace import PERTE

PITCH_LENGTH_M = 105.0
PITCH_WIDTH_M = 68.0
COUNTER_WINDOW_S = 15.0  # `v2_indicators.COUNTER_WINDOW_S`
BUFFER_TICKS = 170  # 17 s de pas de 0,1 s
LATER_S = (5.0, 10.0)
NEAR_GOAL_M = 25.0
OUT_OF_PLACE_M = 15.0  # défenseur « hors de sa place » au tir : plus de 15 m de sa place de formation
LOSS_MATCH_S = 3.0  # événement PERTE du journal au plus 3 s avant la récupération
SHOT_MATCH_S = 2.0  # tir du but : au plus 2 s avant le but
SECONDS_PER_MATCH = 90.0
PARALLEL_EFFICIENCY = 0.65
DEPTH_BANDS = ((0.0, 20.0, "moins de 20 m du but adverse"), (20.0, 40.0, "20-40 m"), (40.0, 60.0, "40-60 m"),
               (60.0, 80.0, "60-80 m"), (80.0, 999.0, "80 m et plus"))
# familles de buts en transition, selon le lieu de la récupération (distance au but adverse)
FAMILIES = ((0.0, 20.0, "second ballon (récupéré à moins de 20 m)"), (20.0, 40.0, "récupération haute (20-40 m)"),
            (40.0, 999.0, "contre (récupéré à 40 m ou plus)"))
LIVE, KEEPER, RESTART = "dans le jeu", "gardien", "remise en jeu"


def _other(team: str) -> str:
    return "away" if team == "home" else "home"


def _depth(team: str, x: float) -> float:
    """Distance (en x) à la ligne de but adverse de `team` (`home` attaque vers x = 105)."""
    return PITCH_LENGTH_M - x if team == "home" else x


def _goal_dist(team: str, x: float, y: float) -> float:
    """Distance au but adverse de `team`."""
    return math.hypot((PITCH_LENGTH_M if team == "home" else 0.0) - x, PITCH_WIDTH_M / 2.0 - y)


def _goal_side(team: str, x: float, ball_x: float) -> bool:
    """Joueur de `team` plus près de son propre but que le ballon (`home` défend x = 0)."""
    return x < ball_x if team == "home" else x > ball_x


class Probe:
    """Suit la possession comme le banc, garde les 17 dernières secondes de jeu et découpe les buts en transition."""

    def __init__(self) -> None:
        self.intent: dict[str, tuple[str, str, float]] = {}  # joueur -> (rôle, action, allure) décidés à ce pas
        self.buf: deque = deque(maxlen=BUFFER_TICKS)
        self.holder: str | None = None
        self.team: str | None = None
        self.restart_kind: str | None = None  # remise en jeu vue depuis le dernier porteur
        self.recoveries: list[dict] = []
        self.pending: list[dict] = []  # récupérations en attente de leurs relevés à + 5 s et + 10 s
        self.goals: list[dict] = []  # buts : instant, équipe, en transition, découpe brute
        self.passes = 0  # changements de porteur dans l'équipe depuis la dernière récupération
        self.carriers: list[str] = []

    def think(self, real):
        def wrapped(player, *args, **kwargs):
            intention = real(player, *args, **kwargs)
            self.intent[player.name] = (intention.role, intention.action, round(intention.intensity, 3))
            return intention
        return wrapped

    def __call__(self, now_s: float, players, ball, scoring_team) -> None:
        rows = tuple((p.name, p.team, p.poste, round(p.position.x, 2), round(p.position.y, 2),
                      round(p.velocity.length(), 2), round(p.position.distance_to(p.home_target), 1),
                      round(p.condition.energy, 3)) for p in players)
        bx, by = ball.position.x, ball.position.y
        self.buf.append((round(now_s, 1), ball.holder, round(bx, 2), round(by, 2), rows, dict(self.intent)))
        for rec in list(self.pending):
            for later in LATER_S:
                key = f"derrière + {later:g} s"
                if key not in rec and now_s - rec["t"] >= later - 1e-9:
                    rec[key] = sum(1 for r in rows if r[1] == rec["perd"] and r[2] != "GK" and _goal_side(r[1], r[3], bx))
            if all(f"derrière + {later:g} s" in rec for later in LATER_S):
                self.pending.remove(rec)
        restart = ball.restart if ball.restart is not None else ball.set_piece
        if restart is not None:
            self.restart_kind = restart.kind
        if scoring_team is not None:
            self._goal(now_s, scoring_team)
            self.holder = self.team = None
            self.restart_kind = None
            return
        holder = ball.holder
        if holder is None or holder == self.holder:
            return
        by_name = {p.name: p for p in players}
        p = by_name[holder]
        if self.team is not None and p.team != self.team:
            kind = RESTART if self.restart_kind is not None else KEEPER if p.poste == "GK" else LIVE
            lost = self.team
            rec = {"t": round(now_s, 1), "équipe": p.team, "perd": lost, "genre": kind,
                   "remise": self.restart_kind, "perdu par": self.holder,
                   "rôle du perdant": self.intent.get(self.holder, ("", "", 0.0))[0],
                   "poste du perdant": by_name[self.holder].poste if self.holder in by_name else "",
                   "profondeur": round(_depth(p.team, p.position.x), 1),
                   "derrière": sum(1 for q in players if q.team == lost and q.poste != "GK"
                                   and _goal_side(lost, q.position.x, bx))}
            self.recoveries.append(rec)
            self.pending.append(rec)
            self.passes, self.carriers = 0, [holder]
        elif self.team is not None and p.team == self.team:
            self.passes += 1
            self.carriers.append(holder)
        else:
            self.passes, self.carriers = 0, [holder]
        self.holder, self.team = holder, p.team
        self.restart_kind = None

    def _goal(self, now_s: float, team: str) -> None:
        for rec in self.pending:  # relevés à + 5 s ou + 10 s tombés après le but : sans objet
            for later in LATER_S:
                rec.setdefault(f"derrière + {later:g} s", None)
        self.pending = []
        last =self.recoveries[-1] if self.recoveries else None
        transition = last is not None and last["équipe"] == team and now_s - last["t"] <= COUNTER_WINDOW_S + 1e-9
        goal = {"t": round(now_s, 1), "équipe": team, "transition": transition}
        if transition:
            last["but"] = 1
            start = last["t"]
            goal["récupération"] = len(self.recoveries) - 1
            goal["passes"] = self.passes
            goal["porteurs"] = len(set(self.carriers))
            goal["_ticks"] = [s for s in self.buf if s[0] >= start - 1e-6]
        self.goals.append(goal)


def _loss_modes(trace, recoveries: list[dict]) -> None:
    """Mode de la perte (journal) pour les récupérations dans le jeu."""
    losses = [e for e in trace.events if e.kind == PERTE and e.team is not None]
    times = [e.minute * 60.0 for e in losses]
    for rec in recoveries:
        if rec["genre"] != LIVE:
            continue
        k = bisect.bisect_right(times, rec["t"] + 0.2) - 1
        while k >= 0 and rec["t"] - times[k] <= LOSS_MATCH_S:
            if losses[k].team == rec["perd"]:
                rec["mode"] = losses[k].detail
                break
            k -= 1


def _shots_within(trace, recoveries: list[dict]) -> None:
    """Tir de l'équipe qui récupère dans les 15 s, avant la récupération suivante."""
    shots = sorted((s.minute * 60.0, s.team) for s in trace.shots if s.origin != "penalty")
    times = [s[0] for s in shots]
    for k, rec in enumerate(recoveries):
        end = min(rec["t"] + COUNTER_WINDOW_S, recoveries[k + 1]["t"] if k + 1 < len(recoveries) else math.inf)
        j = bisect.bisect_right(times, rec["t"])
        rec["tir"] = int(any(shots[m][1] == rec["équipe"] for m in range(j, bisect.bisect_right(times, end))))
        rec.setdefault("but", 0)


def _detail(goal: dict, rec: dict, trace) -> dict:
    """Découpe d'un but en transition."""
    team, lost = goal["équipe"], rec["perd"]
    ticks = goal.pop("_ticks")
    shot = max((s for s in trace.shots if s.team == team and s.outcome == "but"
                and 0.0 <= goal["t"] - s.minute * 60.0 <= SHOT_MATCH_S), key=lambda s: s.minute, default=None)
    t_shot = shot.minute * 60.0 if shot is not None else goal["t"]
    at_shot = min(ticks, key=lambda s: abs(s[0] - t_shot))
    first = ticks[0]
    _, _, bx, by, rows, intents = at_shot
    out = {"délai (s)": round(t_shot - rec["t"], 1), "passes": goal["passes"], "porteurs": goal["porteurs"],
           "genre": rec["genre"], "mode": rec.get("mode") or rec.get("remise"), "profondeur": rec["profondeur"],
           "rôle du perdant": rec["rôle du perdant"], "poste du perdant": rec["poste du perdant"],
           "derrière": rec["derrière"],
           "derrière + 5 s": rec.get("derrière + 5 s")}
    if shot is not None:
        out.update({"tir : origine": shot.origin, "tir : distance": round(_goal_dist(team, shot.x, shot.y), 1),
                    "tir : qualité": round(shot.quality, 3)})
    out["derrière au tir"] = sum(1 for r in rows if r[1] == lost and r[2] != "GK" and _goal_side(lost, r[3], bx))
    out["attaquants près du but"] = sum(1 for r in rows if r[1] == team and r[2] != "GK"
                                        and _goal_dist(team, r[3], r[4]) <= NEAR_GOAL_M)
    out["défenseurs près du but"] = sum(1 for r in rows if r[1] == lost and r[2] != "GK"
                                        and _goal_dist(team, r[3], r[4]) <= NEAR_GOAL_M)
    # vitesse moyenne pendant le contre et vitesse des porteurs
    speeds: dict[str, list[float]] = {}
    carry: list[float] = []
    for s in ticks:
        if s[0] > t_shot + 1e-6:
            break
        for r in s[4]:
            speeds.setdefault(r[0], []).append(r[5])
            if r[0] == s[1]:
                carry.append(r[5])
    out["vitesse des porteurs (m/s)"] = round(statistics.fmean(carry), 2) if carry else None
    out["avancée du ballon (m/s)"] = round((rec["profondeur"] - _depth(team, bx)) / max(0.1, t_shot - rec["t"]), 2)
    energy0 = {r[0]: r[7] for r in first[4]}
    intents0 = {}
    for s in ticks:  # décision à + 1 s : la bascule
        if s[0] - rec["t"] >= 1.0 - 1e-6:
            intents0 = s[5]
            break
    defenders = []
    for r in rows:
        if r[1] != lost or r[2] == "GK":
            continue
        role, action, intensity = intents.get(r[0], ("", "", 0.0))
        role1, action1, intensity1 = intents0.get(r[0], ("", "", 0.0))
        defenders.append({"poste": r[2], "derrière": int(_goal_side(lost, r[3], bx)), "rôle": role, "action": action,
                          "allure": intensity, "rôle + 1 s": role1, "action + 1 s": action1, "allure + 1 s": intensity1,
                          "à sa place (m)": r[6], "au ballon (m)": round(math.hypot(r[3] - bx, r[4] - by), 1),
                          "vitesse moyenne": round(statistics.fmean(speeds.get(r[0], [0.0])), 2),
                          "énergie": energy0.get(r[0])})
    out["défenseurs"] = defenders
    return out


def play(i: int, duration_minutes: float = 90.0) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    real = match.think
    match.think = probe.think(real)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=probe)
    finally:
        match.think = real
    _loss_modes(trace, probe.recoveries)
    _shots_within(trace, probe.recoveries)
    goals = []
    for g in probe.goals:
        if g["transition"]:
            g.update(_detail(g, probe.recoveries[g["récupération"]], trace))
        goals.append(g)
    recs = [[r["genre"], r.get("mode") or r.get("remise") or "ballon libre", r["profondeur"], r["derrière"],
             r.get("derrière + 5 s"), r.get("derrière + 10 s"), r["tir"], r["but"], r["poste du perdant"]] for r in probe.recoveries]
    out = {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
           "empreinte": fingerprint(trace), "buts": goals, "récupérations": recs}
    del trace
    return out


# --- analyse ----------------------------------------------------------------------------------------------------------

GENRE, MODE, DEPTH, BEHIND, BEHIND5, BEHIND10, SHOT, GOAL, LOSER = range(9)


def _ratio(num: float, den: float) -> float:
    return num / den if den else math.nan


def _mean(values) -> float:
    values = [v for v in values if v is not None]
    return statistics.fmean(values) if values else math.nan


def _tgoals(results: list[dict]) -> list[dict]:
    return [g for m in results for g in m["buts"] if g["transition"]]


def _band(depth: float, bands=DEPTH_BANDS) -> str:
    return next(label for lo, hi, label in bands if lo <= depth < hi)


def headline(results: list[dict]) -> dict:
    """Chiffres de tête, avec intervalle à 95 % par rééchantillonnage des matchs."""
    n = lambda rs: max(1, len(rs))  # noqa: E731
    stats = {
        "buts par match": lambda rs: sum(len(m["buts"]) for m in rs) / n(rs),
        "buts en transition par match": lambda rs: len(_tgoals(rs)) / n(rs),
        "part des buts en transition": lambda rs: _ratio(len(_tgoals(rs)), sum(len(m["buts"]) for m in rs)),
        **{f"buts en transition par match : {label}": (lambda rs, lab=label: sum(
            1 for g in _tgoals(rs) if _band(g["profondeur"], FAMILIES) == lab) / n(rs)) for _, _, label in FAMILIES},
        "buts en transition par match : perte du gardien": lambda rs: sum(
            1 for g in _tgoals(rs) if g["poste du perdant"] == "GK") / n(rs),
        "récupérations par match": lambda rs: sum(len(m["récupérations"]) for m in rs) / n(rs),
        "part des récupérations suivies d'un tir en 15 s": lambda rs: _ratio(
            sum(r[SHOT] for m in rs for r in m["récupérations"]), sum(len(m["récupérations"]) for m in rs)),
        "part des récupérations suivies d'un but en 15 s": lambda rs: _ratio(
            sum(r[GOAL] for m in rs for r in m["récupérations"]), sum(len(m["récupérations"]) for m in rs)),
        "conversion des tirs en transition": lambda rs: _ratio(
            sum(r[GOAL] for m in rs for r in m["récupérations"]), sum(r[SHOT] for m in rs for r in m["récupérations"])),
        "derrière le ballon à la récupération (dans le jeu)": lambda rs: _mean(
            r[BEHIND] for m in rs for r in m["récupérations"] if r[GENRE] == LIVE),
        "derrière le ballon à + 5 s (dans le jeu)": lambda rs: _mean(
            r[BEHIND5] for m in rs for r in m["récupérations"] if r[GENRE] == LIVE),
        "derrière le ballon à + 10 s (dans le jeu)": lambda rs: _mean(
            r[BEHIND10] for m in rs for r in m["récupérations"] if r[GENRE] == LIVE),
    }
    return {k: _bootstrap(results, f) for k, f in stats.items()}


def by_group(results: list[dict], key) -> dict:
    """Par groupe : récupérations par match, part suivie d'un tir et d'un but, buts en transition par match."""
    n = max(1, len(results))
    groups: dict[str, list] = {}
    for m in results:
        for r in m["récupérations"]:
            groups.setdefault(key(r), []).append(r)
    out = {}
    for g, rows in sorted(groups.items(), key=lambda kv: -sum(r[GOAL] for r in kv[1])):
        out[g] = (f"{len(rows) / n:.1f} récup./match, tir {_ratio(sum(r[SHOT] for r in rows), len(rows)):.1%}, "
                  f"but {_ratio(sum(r[GOAL] for r in rows), len(rows)):.2%}, {sum(r[GOAL] for r in rows) / n:.2f} buts/match")
    return out


def goals_detail(results: list[dict], keep=lambda g: True) -> dict:
    goals = [g for g in _tgoals(results) if keep(g)]
    if not goals:
        return {}
    out: dict = {"buts en transition": len(goals)}
    for key in ("délai (s)", "passes", "porteurs", "derrière", "derrière + 5 s", "derrière au tir",
                "attaquants près du but", "défenseurs près du but", "vitesse des porteurs (m/s)",
                "avancée du ballon (m/s)", "tir : distance", "tir : qualité"):
        values = [g.get(key) for g in goals if g.get(key) is not None]
        if values:
            out[key] = f"moyenne {statistics.fmean(values):.2f}, médiane {statistics.median(values):.1f}"
    out["tir : origine"] = dict(Counter(g.get("tir : origine") for g in goals).most_common())
    out["passes (répartition)"] = dict(sorted(Counter(min(g["passes"], 5) for g in goals).items()))
    out["surnombre au tir (attaquants > défenseurs près du but)"] = f"{_ratio(sum(g['attaquants près du but'] > g['défenseurs près du but'] for g in goals), len(goals)):.0%}"
    out["rôle du perdant"] = dict(Counter(g["rôle du perdant"] for g in goals).most_common(6))
    out["poste du perdant"] = dict(Counter(g["poste du perdant"] for g in goals).most_common(6))
    out["mode de la perte"] = dict(Counter(f"{g['genre']} : {g['mode']}" for g in goals).most_common(8))
    return out


def defenders(results: list[dict], keep=lambda g: True) -> dict:
    """Défenseurs de champ de l'équipe qui encaisse, au tir d'un but en transition : qui manque, et pourquoi."""
    rows = [d for g in _tgoals(results) if keep(g) for d in g.get("défenseurs", [])]
    if not rows:
        return {}
    ahead = [d for d in rows if not d["derrière"]]
    out: dict = {"défenseurs relevés": len(rows), "devant le ballon au tir (part)": f"{_ratio(len(ahead), len(rows)):.0%}"}
    posts = Counter(d["poste"] for d in rows)
    out["devant le ballon au tir, par poste (part du poste)"] = {
        p: f"{_ratio(sum(1 for d in ahead if d['poste'] == p), c):.0%} ({c})" for p, c in posts.most_common()}
    out["devant le ballon : rôle au tir"] = dict(Counter(d["rôle"] for d in ahead).most_common(8))
    out["devant le ballon : action à + 1 s"] = dict(Counter(d["action + 1 s"] for d in ahead).most_common(8))
    out["devant le ballon : allure à + 1 s (moyenne)"] = round(_mean(d["allure + 1 s"] for d in ahead), 3)
    out["devant le ballon : allure au tir (moyenne)"] = round(_mean(d["allure"] for d in ahead), 3)
    out["devant le ballon : vitesse moyenne pendant le contre (m/s)"] = round(_mean(d["vitesse moyenne"] for d in ahead), 2)
    out["devant le ballon : distance au ballon au tir (m)"] = round(_mean(d["au ballon (m)"] for d in ahead), 1)
    out["devant le ballon : énergie à la récupération"] = round(_mean(d["énergie"] for d in ahead), 3)
    behind = [d for d in rows if d["derrière"]]
    out["derrière le ballon : hors de sa place (> 15 m, part)"] = (
        f"{_ratio(sum(d['à sa place (m)'] > OUT_OF_PLACE_M for d in behind), len(behind)):.0%}")
    out["derrière le ballon : rôle au tir"] = dict(Counter(d["rôle"] for d in behind).most_common(8))
    out["tous : rôle à + 1 s"] = dict(Counter(d["rôle + 1 s"] for d in rows).most_common(10))
    return out


def _fmt(v: tuple[float, float, float]) -> str:
    value, low, high = v
    return f"{value:.3f} [{low:.3f} ; {high:.3f}]"


def analyse(results: list[dict]) -> dict:
    return {"matchs": len(results),
            "tête": {k: _fmt(v) for k, v in headline(results).items()},
            "par genre de récupération": by_group(results, lambda r: r[GENRE]),
            "par mode (dans le jeu) ou remise": by_group(results, lambda r: f"{r[GENRE]} : {r[MODE]}"),
            "par lieu de la récupération": by_group(results, lambda r: _band(r[DEPTH])),
            "par poste du joueur qui perd le ballon": by_group(results, lambda r: r[LOSER] or "?"),
            "buts en transition, par famille": {
                label: goals_detail(results, lambda g, lab=label: _band(g["profondeur"], FAMILIES) == lab)
                for _, _, label in FAMILIES},
            "buts en transition": goals_detail(results),
            "défenseurs au tir": defenders(results),
            "défenseurs au tir, contres seulement": defenders(
                results, lambda g: _band(g["profondeur"], FAMILIES) == FAMILIES[-1][2])}


def compare(before: list[dict], after: list[dict]) -> dict:
    """Écart après - avant des chiffres de tête, intervalle par rééchantillonnage indépendant des deux séries."""
    a, b = headline(before), headline(after)
    out = {}
    for k in a:
        gap = b[k][0] - a[k][0]
        half = math.sqrt(((a[k][2] - a[k][1]) / 2.0) ** 2 + ((b[k][2] - b[k][1]) / 2.0) ** 2)
        out[k] = f"{a[k][0]:.3f} -> {b[k][0]:.3f} ({gap:+.3f} ± {half:.3f}{', significatif' if abs(gap) > half else ''})"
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
    parser.add_argument("--analyse", help="JSON d'un relevé de ce script")
    parser.add_argument("--comparer", nargs=2, metavar=("AVANT", "APRES"))
    args = parser.parse_args(argv)
    if args.analyse:
        _print(analyse(_load(args.analyse)))
        return
    if args.comparer:
        before, after = (_load(p) for p in args.comparer)
        _print({"comparaison (après - avant)": compare(before, after)})
        print()
        _print({"avant": analyse(before)})
        print()
        _print({"après": analyse(after)})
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
