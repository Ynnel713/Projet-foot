r"""Côté faible : l'ailier opposé au ballon (V2, ticket v2-realisme/L96, diagnostic), moteur inchangé.

Lecture seule. Enveloppes qui rendent le résultat du moteur tel quel : `Bloc.update` et `DefensiveRoles.update` (gardent
les instances du match) et `match.think` (rôle et situation perçue de chaque joueur). Aucun tirage.

Échantillon toutes les 0,5 s, ballon dans le jeu, tenu par un joueur de champ dans un couloir extérieur
(`couloirs.WIDE_EDGE_M`, 20,16 m de l'axe) :
- côté possession : l'attaquant de champ (porteur exclu) le plus large du côté opposé de l'axe ; est-il dans le couloir
  extérieur opposé, et à quel écart de l'axe ;
- côté défense, s'il existe : distance au défenseur de champ le plus proche (part à plus de `bloc.FREE_M`, « libre » au
  sens du moteur, et à plus de 15 m), temps de course de ce défenseur jusqu'à lui (`defense.arrival_time_s`), marqué ou
  non (rôle `marquage` sur lui), et le latéral du côté opposé (LB, RB, LWB, RWB parti de ce côté) : distance à l'ailier,
  écart à l'axe ;
- situation perçue de l'équipe qui défend (majorité de ses joueurs de champ), distance du ballon au but qui défend ;
- compacité côté ballon (critère C3 du `L96`, DEC-070) : surface de l'enveloppe convexe des cinq défenseurs de champ les
  plus proches du ballon (repère de Forcher et al., 2023) ; écart à l'axe moyen des joueurs de la dernière ligne (bande
  la plus basse de la forme de départ, comme `Bloc`) hors gardien du côté faible (le plus large de ce côté au départ,
  même règle que la correction retirée du `L96`, recopiée ici pour mesurer aussi le moteur d'avant), et écart à l'axe de
  ce gardien.

Décomposition en longueur (ticket v2-realisme/L162b, questions 1 et 2 du `L162`), pour l'ailier opposé présent :
- écart au défenseur le plus proche en longueur (le long du terrain) et en largeur ;
- profondeur de l'ailier par rapport à la dernière ligne qui défend (moyenne des joueurs de la bande la plus basse de
  la forme de départ, positif = ailier plus loin du but que cette ligne) et par rapport à la ligne des milieux (MDC, MC,
  MOC, AG, AD : moyenne de leur distance au but) ;
- qui est le défenseur le plus proche : latéral du côté faible, milieu du côté faible (MDC, MC, MOC, AG ou AD parti de ce
  côté, le plus large au départ), autre ; et son rôle défensif du tick (`DefensiveRoles.assignments`, sinon « bloc ») ;
- milieu du côté faible : distance à l'ailier, écart en longueur (positif = milieu plus près de son but que l'ailier)
  et écart à l'axe.
Changements de côté : vitesse de rapprochement du défenseur le plus proche vers le receveur au départ de la passe (ce
défenseur va-t-il déjà vers lui avant que le ballon parte ?) et distance gagnée pendant le vol.

Changements de côté réels (définition de `joueur_libre` : passeur et receveur visé de part et d'autre de l'axe, plus de
`SWITCH_WIDTH_M` d'écart en largeur au départ) : durée du vol jusqu'à la prise de balle, distance du receveur au défenseur
le plus proche au départ et à la réception, issue (reçue, interceptée, perdue).

Usage (PC) :
  relevé : .venv\Scripts\python.exe -m scripts.sonde_cote_faible 100 --processus 18 --json f.json
  analyse : .venv\Scripts\python.exe -m scripts.sonde_cote_faible --analyse f.json"""

from __future__ import annotations

import argparse
import json
import math
import random
import statistics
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
from v2engine import defense as defense_module
from v2engine import match
from v2engine.bloc import FREE_M
from v2engine.couloirs import WIDE_EDGE_M
from v2engine.defense import MARQUAGE, arrival_time_s
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M
from v2engine.joueur_libre import SWITCH_WIDTH_M

SAMPLE_S = 0.5
FAR_M = 15.0
TOUCHLINE_M = 27.0  # ballon « sur la touche » : à moins de 7 m d'elle
FULLBACKS = frozenset({"LB", "RB", "LWB", "RWB"})
MIDFIELD = frozenset({"MDC", "MC", "MOC", "AG", "AD"})
SECONDS_PER_MATCH = 125.0  # PC, L159
PARALLEL_EFFICIENCY = 0.9
_AXIS = PITCH_WIDTH_M / 2.0


def _hull_area(points) -> float:
    """Surface (m²) de l'enveloppe convexe de `points` (chaîne monotone d'Andrew)."""
    pts = sorted({(p.x, p.y) for p in points})
    if len(pts) < 3:
        return 0.0

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    hull = lower[:-1] + upper[:-1]
    return abs(sum(hull[i][0] * hull[i - 1][1] - hull[i - 1][0] * hull[i][1] for i in range(len(hull)))) / 2.0


def _last_line(team: str, own) -> list:
    back = min(_to_goal(team, p.home_target.x) for p in own)
    return [p for p in own if _to_goal(team, p.home_target.x) <= back + 1.0]


def _to_goal(team: str, x: float) -> float:
    """Distance au but que défend `team`, dans l'axe du terrain (domicile défend x = 0)."""
    return x if team == "home" else PITCH_LENGTH_M - x


class Probe:
    def __init__(self) -> None:
        self.bloc = None
        self.defense = None
        self.situation: dict[str, str] = {}
        self.next_sample = 0.0
        # (situation qui défend, ballon sur la touche, présent, couloir ext., écart, distance, temps, marqué,
        #  latéral : distance, écart à l'axe ; ballon : distance au but qui défend)
        self.samples: list[tuple] = []
        self.no_wide = Counter()  # situation de l'équipe qui attaque -> [échantillons, sans attaquant de l'autre côté]
        self.last_holder = None  # (nom, équipe, position)
        self.open_pass: dict | None = None
        self.switches: list[tuple] = []  # (vol, départ : distance du receveur, réception : distance, issue, depuis ext.)

    def bloc_update(self, real):
        probe = self

        def wrapped(self, *args, **kwargs):
            probe.bloc = self
            return real(self, *args, **kwargs)
        return wrapped

    def defense_update(self, real):
        probe = self

        def wrapped(self, *args, **kwargs):
            probe.defense = self
            return real(self, *args, **kwargs)
        return wrapped

    def think(self, real):
        def wrapped(player, *args, **kwargs):
            intention = real(player, *args, **kwargs)
            self.situation[player.name] = intention.situation
            return intention
        return wrapped

    def _team_situation(self, field, team) -> str | None:
        counts = Counter(self.situation.get(p.name) for p in field if p.team == team)
        counts.pop(None, None)
        return counts.most_common(1)[0][0] if counts else None

    def __call__(self, now_s: float, players, ball, scoring_team) -> None:
        field = [p for p in players if p.poste != "GK"]
        live = ball.restart is None and ball.set_piece is None and scoring_team is None
        holder = next((p for p in players if p.name == ball.holder), None)
        self._follow_pass(now_s, field, ball, holder, live)
        if holder is not None:
            self.last_holder = (holder.name, holder.team, holder.position)
        if not live or holder is None or holder.poste == "GK" or now_s + 1e-9 < self.next_sample:
            return
        self.next_sample = now_s + SAMPLE_S
        ball_lat = ball.position.y - _AXIS
        if abs(ball_lat) <= WIDE_EDGE_M:
            return
        attack = holder.team
        defend = "away" if attack == "home" else "home"
        att_situation = self._team_situation(field, attack)
        def_situation = self._team_situation(field, defend)
        cell = self.no_wide.setdefault(att_situation or "?", [0, 0])
        cell[0] += 1
        far = [p for p in field if p.team == attack and p.name != holder.name and (p.position.y - _AXIS) * ball_lat < 0]
        on_touchline = abs(ball_lat) > TOUCHLINE_M
        to_goal = round(_to_goal(defend, ball.position.x), 1)
        if not far:
            cell[1] += 1
            self.samples.append((def_situation, on_touchline, False, False, 0.0, None, None, False, None, None,
                                 to_goal))
            return
        wide = max(far, key=lambda p: abs(p.position.y - _AXIS))
        width = abs(wide.position.y - _AXIS)
        defenders = [p for p in field if p.team == defend]
        nearest = min(defenders, key=lambda p: p.position.distance_to(wide.position))
        distance = nearest.position.distance_to(wide.position)
        reach = arrival_time_s(nearest, wide.position)
        marked = self.defense is not None and any(
            a.role == MARQUAGE and a.mate == wide.name for a in self.defense.assignments.values())
        backs = [p for p in defenders if p.poste in FULLBACKS and (p.home_target.y - _AXIS) * ball_lat < 0]
        fb_distance = fb_width = None
        if backs:
            back = min(backs, key=lambda p: p.position.distance_to(wide.position))
            fb_distance, fb_width = round(back.position.distance_to(wide.position), 1), round(abs(back.position.y - _AXIS), 1)
        five = sorted(defenders, key=lambda p: p.position.distance_to(ball.position))[:5]
        last = _last_line(defend, defenders)
        weak = [p for p in last if (p.home_target.y - _AXIS) * ball_lat < 0]
        guard = min(weak, key=lambda p: (-abs(p.home_target.y - _AXIS), p.name)) if weak else None
        others = [abs(p.position.y - _AXIS) for p in last if guard is None or p.name != guard.name]
        # décomposition en longueur (L162b) : profondeurs mesurées en distance au but qui défend
        wide_depth = _to_goal(defend, wide.position.x)
        line_depth = statistics.fmean(_to_goal(defend, p.position.x) for p in last)
        mids = [p for p in defenders if p.poste in MIDFIELD]
        mid_depth = statistics.fmean(_to_goal(defend, p.position.x) for p in mids) if mids else None
        weak_mids = [p for p in mids if (p.home_target.y - _AXIS) * ball_lat < 0]
        weak_mid = min(weak_mids, key=lambda p: (-abs(p.home_target.y - _AXIS), p.name)) if weak_mids else None
        if backs and nearest.name in {b.name for b in backs}:
            who = "latéral du côté faible"
        elif weak_mid is not None and nearest.name == weak_mid.name:
            who = "milieu du côté faible"
        else:
            who = "autre"
        assignment = self.defense.assignments.get(nearest.name) if self.defense is not None else None
        role = assignment.role if assignment is not None else "bloc"
        mid_info = None
        if weak_mid is not None:
            mid_info = (round(weak_mid.position.distance_to(wide.position), 1),
                        round(wide_depth - _to_goal(defend, weak_mid.position.x), 1),
                        round(abs(weak_mid.position.y - _AXIS), 1))
        self.samples.append((def_situation, on_touchline, True, width > WIDE_EDGE_M, round(width, 1), round(distance, 1),
                             round(reach, 2), marked, fb_distance, fb_width, to_goal, round(_hull_area([p.position for p in five]), 1),
                             round(statistics.fmean(others), 2) if others else None,
                             None if guard is None else round(abs(guard.position.y - _AXIS), 1),
                             round(abs(nearest.position.x - wide.position.x), 1),
                             round(abs(nearest.position.y - wide.position.y), 1),
                             round(wide_depth - line_depth, 1),
                             None if mid_depth is None else round(wide_depth - mid_depth, 1),
                             who, role, mid_info))

    def _follow_pass(self, now_s, field, ball, holder, live) -> None:
        if self.open_pass is not None:
            p = self.open_pass
            if not live:
                self._close(p, "perdue", None, now_s)
            elif holder is not None:
                if holder.name == p["receveur"]:
                    defenders = [d for d in field if d.team != holder.team]
                    gap = min(d.position.distance_to(holder.position) for d in defenders) if defenders else None
                    self._close(p, "reçue", gap, now_s)
                elif holder.team == p["équipe"]:
                    self._close(p, "autre partenaire", None, now_s)
                else:
                    self._close(p, "interceptée", None, now_s)
            return
        if not live or holder is not None or not ball.receiver or ball.last_pass_team is None or self.last_holder is None:
            return
        name, team, start = self.last_holder
        if team != ball.last_pass_team:
            return
        receiver = next((q for q in field if q.name == ball.receiver), None)
        if receiver is None or receiver.team != team:
            return
        a, b = start.y - _AXIS, receiver.position.y - _AXIS
        if a * b >= 0 or abs(a - b) <= SWITCH_WIDTH_M:
            return
        defenders = [d for d in field if d.team != team]
        gap = min(d.position.distance_to(receiver.position) for d in defenders) if defenders else None
        closing = None
        if defenders:  # L162b : le défenseur le plus proche va-t-il déjà vers le receveur au départ de la passe ?
            near = min(defenders, key=lambda d: d.position.distance_to(receiver.position))
            towards = receiver.position - near.position
            if towards.length() > 0.0:
                u = towards.normalized()
                closing = round(near.velocity.x * u.x + near.velocity.y * u.y, 2)
        self.open_pass = {"t": now_s, "équipe": team, "receveur": receiver.name, "départ": gap,
                          "extérieur": abs(a) > WIDE_EDGE_M, "rapprochement": closing}

    def _close(self, p, outcome, gap, now_s) -> None:
        self.switches.append((round(now_s - p["t"], 2), None if p["départ"] is None else round(p["départ"], 1),
                              None if gap is None else round(gap, 1), outcome, p["extérieur"], p["rapprochement"]))
        self.open_pass = None

    def result(self) -> dict:
        return {"échantillons": self.samples, "sans ailier opposé": self.no_wide, "changements de côté": self.switches}


def play(i: int, duration_minutes: float = 90.0) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = Probe()
    real_think, real_bloc = match.think, bloc_module.Bloc.update
    real_defense = defense_module.DefensiveRoles.update
    match.think = probe.think(real_think)
    bloc_module.Bloc.update = probe.bloc_update(real_bloc)
    defense_module.DefensiveRoles.update = probe.defense_update(real_defense)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=probe)
    finally:
        match.think, bloc_module.Bloc.update = real_think, real_bloc
        defense_module.DefensiveRoles.update = real_defense
    out = {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
           "empreinte": fingerprint(trace), "buts": trace.home_goals + trace.away_goals, **probe.result()}
    del trace
    return out


def _ratio(a: float, b: float) -> float:
    return a / b if b else math.nan


def _q(values: list[float], unit: str) -> str:
    if len(values) < 4:
        return f"n = {len(values)}"
    q = statistics.quantiles(values, n=4)
    return f"médiane {statistics.median(values):.1f} {unit}, quartiles {q[0]:.1f} / {q[2]:.1f} (n = {len(values)})"


def _ci(k: int, n: int) -> str:
    """Part k/n et son intervalle à 95 % (Wilson)."""
    if not n:
        return "n = 0"
    p, z = k / n, 1.96
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return f"{p:.1%} [{centre - half:.1%} ; {centre + half:.1%}] (n = {n})"


def _block(rows: list[tuple], flight: float | None) -> dict:
    present = [r for r in rows if r[2]]
    out = {"échantillons": len(rows), "ailier opposé présent": _ci(len(present), len(rows)),
           "dans le couloir extérieur opposé": _ci(sum(r[3] for r in present), len(rows))}
    if not present:
        return out
    out["écart à l'axe de l'ailier opposé"] = _q([r[4] for r in present], "m")
    out["distance au défenseur le plus proche"] = _q([r[5] for r in present], "m")
    out[f"à plus de {FREE_M:g} m de tout défenseur (libre)"] = _ci(sum(r[5] > FREE_M for r in present), len(present))
    out[f"à plus de {FAR_M:g} m de tout défenseur"] = _ci(sum(r[5] > FAR_M for r in present), len(present))
    out["temps de course du défenseur le plus proche"] = _q([r[6] for r in present], "s")
    if flight is not None:
        out[f"rejoint après le vol médian d'un changement de côté ({flight:.1f} s)"] = _ci(
            sum(r[6] > flight for r in present), len(present))
    out["marqué (rôle marquage sur lui)"] = _ci(sum(r[7] for r in present), len(present))
    out["C3 : surface des cinq défenseurs les plus proches du ballon (moyenne)"] = (
        f"{statistics.fmean(r[11] for r in present):.1f} m², médiane {statistics.median(r[11] for r in present):.1f}")
    rest = [r[12] for r in present if r[12] is not None]
    if rest:
        out["C3 : écart à l'axe moyen de la dernière ligne, hors gardien du côté faible (moyenne)"] = (
            f"{statistics.fmean(rest):.2f} m (n = {len(rest)})")
    guards = [r[13] for r in present if r[13] is not None]
    if guards:
        out["gardien du côté faible : écart à l'axe"] = _q(guards, "m")
    if present and len(present[0]) > 14:  # décomposition en longueur (L162b)
        out["écart au défenseur le plus proche : en longueur"] = _q([r[14] for r in present], "m")
        out["écart au défenseur le plus proche : en largeur"] = _q([r[15] for r in present], "m")
        out["écart en longueur plus grand qu'en largeur"] = _ci(sum(r[14] > r[15] for r in present), len(present))
        far_rows = [r for r in present if r[5] > FAR_M]
        if far_rows:
            out[f"ailier à plus de {FAR_M:g} m : écart en longueur"] = _q([r[14] for r in far_rows], "m")
            out[f"ailier à plus de {FAR_M:g} m : écart en largeur"] = _q([r[15] for r in far_rows], "m")
            out[f"ailier à plus de {FAR_M:g} m : plus loin du but que la dernière ligne de plus de 5 m"] = _ci(
                sum(r[16] > 5.0 for r in far_rows), len(far_rows))
            out[f"ailier à plus de {FAR_M:g} m : défenseur le plus proche"] = {
                k: _ci(v, len(far_rows)) for k, v in Counter(r[18] for r in far_rows).most_common()}
            out[f"ailier à plus de {FAR_M:g} m : rôle du défenseur le plus proche"] = {
                k: _ci(v, len(far_rows)) for k, v in Counter(r[19] for r in far_rows).most_common()}
            mid_far = [r[20] for r in far_rows if r[20] is not None]
            if mid_far:
                out[f"ailier à plus de {FAR_M:g} m : milieu du côté faible, distance à l'ailier"] = _q([m[0] for m in mid_far], "m")
                out[f"ailier à plus de {FAR_M:g} m : milieu du côté faible, plus près de son but que l'ailier de"] = _q(
                    [m[1] for m in mid_far], "m")
                out[f"ailier à plus de {FAR_M:g} m : milieu du côté faible, écart à l'axe"] = _q([m[2] for m in mid_far], "m")
                out[f"ailier à plus de {FAR_M:g} m : milieu du côté faible à plus de {FAR_M:g} m de lui"] = _ci(
                    sum(m[0] > FAR_M for m in mid_far), len(mid_far))
        out["profondeur de l'ailier : devant la dernière ligne de"] = _q([r[16] for r in present], "m")
        mids = [r[17] for r in present if r[17] is not None]
        if mids:
            out["profondeur de l'ailier : devant la ligne des milieux de"] = _q(mids, "m")
        out["défenseur le plus proche"] = {k: _ci(v, len(present)) for k, v in Counter(r[18] for r in present).most_common()}
    with_back = [r for r in present if r[8] is not None]
    if with_back:
        out["latéral opposé : distance à l'ailier"] = _q([r[8] for r in with_back], "m")
        out["latéral opposé : écart à l'axe"] = _q([r[9] for r in with_back], "m")
    return out


def analyse(results: list[dict]) -> dict:
    out: dict = {"matchs": len(results)}
    switches = [s for m in results for s in m["changements de côté"]]
    received = [s for s in switches if s[3] == "reçue"]
    flight = statistics.median(s[0] for s in received) if received else None
    n = max(1, len(results))
    out["changements de côté par match"] = round(len(switches) / n, 1)
    out["changements de côté : issue"] = {k: _ci(v, len(switches)) for k, v in Counter(s[3] for s in switches).most_common()}
    out["changements de côté reçus : durée du vol"] = _q([s[0] for s in received], "s")
    out["changements de côté : receveur au départ, distance au défenseur le plus proche"] = _q(
        [s[1] for s in switches if s[1] is not None], "m")
    gaps = [s[2] for s in received if s[2] is not None]
    out["changements de côté reçus : distance au défenseur le plus proche à la réception"] = _q(gaps, "m")
    out[f"changements de côté reçus : receveur libre (plus de {FREE_M:g} m) à la réception"] = _ci(
        sum(g > FREE_M for g in gaps), len(gaps))
    out["changements de côté partis du couloir extérieur"] = _ci(sum(s[4] for s in switches), len(switches))
    closing = [s[5] for s in switches if len(s) > 5 and s[5] is not None]
    if closing:  # L162b : lecture du renversement avant le départ du ballon
        out["changements de côté : défenseur le plus proche, vitesse vers le receveur au départ"] = _q(closing, "m/s")
        out["changements de côté : défenseur le plus proche immobile ou s'éloignant au départ (moins de 0,5 m/s vers lui)"] = _ci(
            sum(c < 0.5 for c in closing), len(closing))
    won = [s[1] - s[2] for s in received if s[1] is not None and s[2] is not None]
    if won:
        out["changements de côté reçus : distance regagnée par la défense pendant le vol"] = _q(won, "m")
    rows = [r for m in results for r in m["échantillons"]]
    for label, keep in (("toutes", lambda r: True),
                        ("défense placée", lambda r: r[0] == "défense placée"),
                        ("transition défensive", lambda r: r[0] == "transition défensive"),
                        ("ballon sur la touche (moins de 7 m)", lambda r: r[1]),
                        ("ballon dans les 40 m du but qui défend", lambda r: r[10] <= 40.0),
                        ("ballon à plus de 40 m du but qui défend", lambda r: r[10] > 40.0)):
        out[f"ballon dans un couloir extérieur, {label}"] = _block([r for r in rows if keep(r)], flight)
    no_wide = Counter()
    for m in results:
        for k, v in m["sans ailier opposé"].items():
            no_wide[f"{k}|n"] += v[0]
            no_wide[f"{k}|sans"] += v[1]
    out["côté possession : aucun attaquant de l'autre côté de l'axe, par situation de l'équipe qui attaque"] = {
        k[:-2]: _ci(no_wide[f"{k[:-2]}|sans"], v) for k, v in no_wide.items() if k.endswith("|n")}
    out["buts par match"] = round(statistics.fmean(m["buts"] for m in results), 2) if results else None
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
