r"""Démarquage : du choix de l'espace à la réception, et solutions courtes du porteur pressé (V2, ticket v2-realisme/L45a), moteur inchangé.

Lecture seule, sans tirage : les fonctions du moteur sont enveloppées, jamais rappelées quand elles tirent au sort. Contrat, définitions et
seuils : fiche du ticket ; aucun n'est une constante du moteur.
- A : chaque course sans ballon (« appel »), de l'espace promis au choix à l'espace restant à la fin, puis au départ et à l'arrivée de la passe
  qui le sert ; équipe à 85 en Off the Ball contre équipe à 60 (outils de `scripts.sonde_fidelite`).
- B : meilleur espace de la grille du moteur, des points lus dans le jeu (ticket 25a) et de tous les points du même rayon.
- C : solutions courtes d'un porteur pressé, même lecteur au moteur et sur les 20 matchs réels SkillCorner (positions seules, notes neutres).
- D : vitesse et distance des coéquipiers du porteur, même lecteur.

Usage :
  uv run python -m scripts.sonde_demarquage jouer 36 --debut N --processus 4 --json vraies.json
  uv run python -m scripts.sonde_demarquage jouer 36 --debut N --regle --processus 4 --json regle.json    (Off the Ball à 85 et à 60, deux sens)
  uv run python -m scripts.sonde_demarquage reel --processus 4 --json reel.json
  uv run python -m scripts.sonde_demarquage reunir a.json b.json --json tout.json
  uv run python -m scripts.sonde_demarquage lire --vraies v.json --regle r.json --reel reel.json"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import json
import math
import random
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

import numpy as np

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts import sonde_fidelite as sf
from scripts import sonde_gardien as sg
from scripts import sonde_profils as sp
from scripts import suivi_reel as sr
from scripts.graines_validation import check_series
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from scripts.v2_indicators import lines
from v2engine import cerveau, match, off_ball
from v2engine.cerveau import APPEL, RECEVEUR
from v2engine.condition import effective_rating
from v2engine.couloirs import lane
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2, clamp_to_pitch
from v2engine.movement import PlayerState, time_to_reach_s
from v2engine.off_ball import OPEN_LANE_PROBABILITY, SPACING_MIN_M
from v2engine.possession import pass_success_probability

ATTRIBUTE = "Off the Ball"
SPACE, DEEP = "espace", "dos"
CLOSE_M = sp.CLOSE_M  # 3 m : pressé, ou seul s'il n'y a personne
SAMPLE_S = 0.5
SHORT_M = (5.0, 20.0)  # solution courte : distance au porteur
SUPPORT_M = (8.0, 11.5, 15.0)  # points où un soutien pourrait se placer
SUPPORT_S = 2.0
SUPPORT_ANGLES = 16
CORRIDOR_M = 1.5  # sensibilité : ligne ouverte par la seule géométrie
LOST_S = 5.0
STILL_MPS, FAST_MPS = 1.0, 14.4 / 3.6
NEUTRAL = 60
LATTICE_M = 2.0  # plafond : un point tous les 2 m
LINE_ANGLES, LINE_STEP_M, LINE_REACH_M = 24, 3.0, 30.0  # lignes de passe depuis le porteur
DRAWS = 4000
GAIN_POINTS, GAIN_SHARE, KEPT, SHORTAGE, PRECISION = 0.10, 0.15, 1.0 / 3.0, 0.05, 0.03
USEFUL, USELESS, OPEN = "utile", "inutile", "ambigu"
MIN_EFFECT, HANDED_ON = 0.05, 0.5  # A : effet minimal, et part de l'écart du choix (en mètres) qu'un maillon doit garder
KEPT_ON, GONE, UNSETTLED = "gardé", "perdu", "non tranché"


def nearest(point: Vec2, men) -> float:
    return min((point.distance_to(m.position) for m in men), default=99.0)


# --- B : espaces candidats ------------------------------------------------------------------------------------------------

def grid(player, forward: float, origin: Vec2, radius: float) -> list[Vec2]:
    """Les 12 points de `off_ball.choose_space`."""
    return [clamp_to_pitch(origin + Vec2(forward * fx * radius, ly * radius)) for fx in off_ball._FORWARD_STEPS for ly in off_ball._LATERAL_STEPS]


def _inside(points, origin: Vec2, radius: float) -> list[Vec2]:
    return [p for p in points if 0.0 <= p.x <= PITCH_LENGTH_M and 0.0 <= p.y <= PITCH_WIDTH_M and p.distance_to(origin) <= radius]


def read_points(player, opponents, forward: float, origin: Vec2, radius: float, holder) -> list[Vec2]:
    """Points que le 25a tirerait du jeu, dans le rayon du joueur : sur les lignes qui partent du porteur, entre les lignes adverses, dans le
    dos de son marqueur (l'adversaire de champ le plus proche)."""
    field = [o for o in opponents if o.poste != "GK"]
    out = []
    for a in range(LINE_ANGLES):
        way = Vec2(math.cos(2.0 * math.pi * a / LINE_ANGLES), math.sin(2.0 * math.pi * a / LINE_ANGLES))
        out += [holder.position + way * (LINE_STEP_M * k) for k in range(2, int(LINE_REACH_M / LINE_STEP_M) + 1)]
    if field:
        rival = field[0].team
        rows = [row for row in lines(rival, [o.position for o in field]) if row]
        if len(rows) == 3:
            between = (max(rows[0]) + min(rows[1])) / 2.0  # derrière les milieux, devant les défenseurs, depuis leur but
            x = between if rival == "home" else PITCH_LENGTH_M - between
            out += [Vec2(x, origin.y + k * radius) for k in (-1.0, -0.5, 0.0, 0.5, 1.0)]
        marker = min(field, key=lambda o: o.position.distance_to(player.position))
        behind = marker.position - holder.position
        if behind.length() > 1e-9:
            out += [marker.position + behind.normalized() * d for d in (3.0, 5.0, 8.0)]
    return _inside(out, origin, radius)


def lattice(origin: Vec2, radius: float) -> list[Vec2]:
    n = int(radius / LATTICE_M)
    return _inside([origin + Vec2(i * LATTICE_M, j * LATTICE_M) for i in range(-n, n + 1) for j in range(-n, n + 1)], origin, radius)


def best(player: PlayerState, points: list[Vec2], opponents, forward: float, holder, mates, hold_lane, crowded) -> tuple[bool, float, Vec2]:
    """Meilleur point au sens de `off_ball.choose_space` : mêmes écarts, même ordre ; (trouvable, distance à l'adversaire, point)."""
    points = [p for p in points if all(p.distance_to(m) >= SPACING_MIN_M for m in mates)] or points
    if hold_lane is not None:
        points = [p for p in points if lane(player.team, p.y) == hold_lane] or points
    if crowded:
        points = [p for p in points if lane(player.team, p.y) not in crowded] or points
    ranked = sorted(((nearest(p, opponents) + 0.01 * forward * p.x, k) for k, p in enumerate(points)), key=lambda t: (-t[0], t[1]))
    for _, k in ranked:  # le plus libre d'abord : le premier trouvable est le meilleur
        if reachable(holder, player, points[k], opponents):
            return True, nearest(points[k], opponents), points[k]
    top = points[ranked[0][1]]
    return False, nearest(top, opponents), top


def reachable(holder, player, point: Vec2, opponents) -> bool:
    return pass_success_probability(holder, replace(player, position=point), opponents) >= OPEN_LANE_PROBABILITY


# --- C et D : lecteur commun au moteur et au réel ---------------------------------------------------------------------------

_NOTES = {k: NEUTRAL for k in ("Passing", "Technique", "Composure", "Vision", "Crossing", "First Touch", "Anticipation", "Decisions", "Agility")}


def neutral(name: str, team: str, x: float, y: float) -> PlayerState:
    """Joueur aux notes neutres, arrêté : la chance de passe ne lit plus que les positions."""
    return PlayerState(name=name, team=team, poste="MC", position=Vec2(x, y), velocity=Vec2(0.0, 0.0), pace=NEUTRAL, acceleration=NEUTRAL,
                       stamina=NEUTRAL, home_target=Vec2(x, y), attributes=_NOTES)


def corridor_free(a: Vec2, b: Vec2, rivals) -> bool:
    way = b - a
    size = way.length()
    if size < 1e-9:
        return True
    for r in rivals:
        to = r.position - a
        along = (to.x * way.x + to.y * way.y) / size
        if 0.5 < along < size and abs(to.x * way.y - to.y * way.x) / size < CORRIDOR_M:
            return False
    return True


def short_options(holder: PlayerState, mates, rivals) -> tuple[int, int]:
    """Solutions courtes : au sens de la passe du moteur, puis de la seule géométrie."""
    near = [m for m in mates if SHORT_M[0] <= m.position.distance_to(holder.position) <= SHORT_M[1]]
    return (sum(pass_success_probability(holder, m, rivals) >= OPEN_LANE_PROBABILITY for m in near),
            sum(corridor_free(holder.position, m.position, rivals) for m in near))


class Reader:
    """Une image toutes les `SAMPLE_S` secondes : (instant, porteur, joueurs de champ), notes neutres. `seen` : joueurs vraiment vus (réel)."""

    def __init__(self) -> None:
        self.counts: Counter = Counter()
        self.episodes: list[dict] = []
        self.spell: str | None = None  # porteur de la conduite en cours
        self.pressed = False  # déjà compté pendant cette conduite
        self.before: tuple[float, dict[str, Vec2]] | None = None
        self.holders: list[tuple[float, str]] = []  # (instant, équipe) de chaque image tenue

    def cut(self) -> None:
        self.spell, self.pressed, self.before = None, False, None

    def feed(self, now_s: float, holder: PlayerState, players: list[PlayerState], seen: set[str] | None = None) -> dict | None:
        """L'épisode qui commence à cette image, s'il y en a un."""
        mates = [p for p in players if p.team == holder.team and p.name != holder.name]
        rivals = [p for p in players if p.team != holder.team]
        self.holders.append((now_s, holder.team))
        if holder.name != self.spell:
            self.spell, self.pressed = holder.name, False
        self._around(now_s, holder, mates, seen)
        if nearest(holder.position, rivals) > CLOSE_M:
            return None
        found, free = short_options(holder, mates, rivals)
        third = f"tiers {min(2, int(3.0 * (holder.position.x if holder.team == 'home' else PITCH_LENGTH_M - holder.position.x) / PITCH_LENGTH_M))}"
        if not self.pressed:
            self.counts[f"épisodes {third}"] += 1
            self.counts[f"épisodes sans {third}"] += found == 0
        for prefix in ("instants", "épisodes") if not self.pressed else ("instants",):
            self.counts[prefix] += 1
            for label, n in (("", found), (" géo", free)):
                self.counts[f"{prefix} sans{label}"] += n == 0
                self.counts[f"{prefix} deux{label}"] += n >= 2
        if self.pressed:
            return None
        self.pressed = True
        self.episodes.append({"t": now_s, "équipe": holder.team, "joueur": holder.name, "solutions": found, "géo": free})
        return self.episodes[-1]

    def _around(self, now_s: float, holder, mates, seen) -> None:
        places = {m.name: m.position for m in mates if seen is None or m.name in seen}
        if self.before is not None and 0.0 < now_s - self.before[0] <= SAMPLE_S + 0.11:
            for name, place in places.items():
                if name in self.before[1]:
                    speed = place.distance_to(self.before[1][name]) / (now_s - self.before[0])
                    self.counts["coéquipiers"] += 1
                    self.counts["immobiles"] += speed < STILL_MPS
                    self.counts["rapides"] += speed > FAST_MPS
        self.before = (now_s, {**places, **({holder.name: holder.position} if seen is None or holder.name in seen else {})})
        far = sorted(m.position.distance_to(holder.position) for m in mates)
        if len(far) >= 3:
            self.counts["images"] += 1
            self.counts["à moins de 10 m"] += sum(d < 10.0 for d in far)
            for k in range(3):
                self.counts[f"distance {k + 1}"] += far[k]

    def finish(self) -> dict:
        """Perte dans les 5 s : premier porteur adverse après l'épisode."""
        for e in self.episodes:
            e["perdue"] = next((team != e["équipe"] for t, team in self.holders if e["t"] < t <= e["t"] + LOST_S and team != e["équipe"]), False)
            kind = "sans" if e["solutions"] == 0 else "une" if e["solutions"] == 1 else "deux"
            self.counts[f"perdus {kind}"] += e["perdue"]
            self.counts[f"suivis {kind}"] += 1
        return dict(self.counts)


def support_possible(holder: PlayerState, men: list[PlayerState], calling: set[str]) -> bool:
    """Un coéquipier de champ qui n'appelle pas pourrait-il être en `SUPPORT_S` sur un point à 8-15 m, ligne ouverte, à 8 m des autres ?"""
    team = [p for p in men if p.team == holder.team and p.poste != "GK" and p.name != holder.name]
    rivals = [neutral(p.name, p.team, p.position.x, p.position.y) for p in men if p.team != holder.team and p.poste != "GK"]
    source = neutral(holder.name, holder.team, holder.position.x, holder.position.y)
    points = [holder.position + Vec2(math.cos(2.0 * math.pi * a / SUPPORT_ANGLES), math.sin(2.0 * math.pi * a / SUPPORT_ANGLES)) * d
              for d in SUPPORT_M for a in range(SUPPORT_ANGLES)]
    points = [p for p in points if 0.0 <= p.x <= PITCH_LENGTH_M and 0.0 <= p.y <= PITCH_WIDTH_M
              and pass_success_probability(source, neutral("s", holder.team, p.x, p.y), rivals) >= OPEN_LANE_PROBABILITY]
    return any(all(p.distance_to(o.position) >= SPACING_MIN_M for o in team if o is not m) and time_to_reach_s(m, p) <= SUPPORT_S
               for m in team if m.name not in calling for p in points)


# --- sonde du moteur --------------------------------------------------------------------------------------------------------

class RunProbe:
    """Courses sans ballon et réceptions par équipe (`cells`), recherches d'espace (`spaces`), lecteur commun (`reader`)."""

    def __init__(self, spaces: bool = True) -> None:
        self.cells = {"home": Counter(), "away": Counter()}
        self.spaces: Counter = Counter()
        self.compare_spaces = spaces
        self.reader = Reader()
        self.cases: list[tuple] = []
        self.pending: dict[str, str] = {}  # joueur -> type de la course qu'il vient de décider
        self.live: dict[str, dict] = {}  # joueur -> course en cours
        self.role: dict[str, str] = {}
        self.paused: dict[str, dict] = {}  # course finie par un changement de rôle : reprise si le joueur rappelle vers le même point
        self.apart: dict[str, float] = {}  # appelant -> adversaire le plus proche, au dernier pas où un joueur tenait le ballon
        self.held: dict[str, str] = {}  # rôles, et type de course des appelants, au dernier pas où un joueur tenait le ballon
        self.last: tuple[str, str] | None = None
        self.sampled_s = -math.inf
        self.now_s = 0.0

    def install(self):
        saved = {"choose_space": cerveau.choose_space, "depth_run": cerveau.depth_run, "think": match.think}

        def choose_space(player, opponents, forward, anchor=None, holder=None, mates=(), hold_lane=None, crowded_lanes=frozenset()):
            point = saved["choose_space"](player, opponents, forward, anchor, holder, mates, hold_lane, crowded_lanes)
            self.pending[player.name] = SPACE
            if holder is not None and self.compare_spaces:
                self._spaces(point, player, opponents, forward, anchor, holder, mates, hold_lane, crowded_lanes)
            return point

        def depth_run(player, anchor, ball, line, holder, forward, mate_targets, held_for=None):
            point = saved["depth_run"](player, anchor, ball, line, holder, forward, mate_targets, held_for)
            if point is not None and not (held_for is not None and (holder is None or holder.name == held_for)):
                self.pending[player.name] = DEEP  # nouvel appel ; tenu : la même course continue
            return point

        def think(player, ball, players, minute, runs, *args, **kwargs):
            self.pending.pop(player.name, None)
            intention = saved["think"](player, ball, players, minute, runs, *args, **kwargs)
            self.role[player.name] = intention.role
            kind = self.pending.pop(player.name, None)
            if player.poste != "GK" and (kind is not None or player.name in self.live or player.name in self.paused):
                self._run(player, ball, players, minute * 60.0, intention.role, kind, runs)
            return intention
        cerveau.choose_space, cerveau.depth_run, match.think = choose_space, depth_run, think

        def restore() -> None:
            cerveau.choose_space, cerveau.depth_run, match.think = saved["choose_space"], saved["depth_run"], saved["think"]
        return restore

    def _run(self, player, ball, players, now_s: float, role: str, kind: str | None, runs) -> None:
        """La course en cours finit quand il en décide une autre ou quitte le rôle d'appel ; comptée si son équipe a encore le ballon, une seule
        fois si elle reprend."""
        if kind is None and role == APPEL:
            old = self.paused.pop(player.name, None)
            if old is not None and player.name not in self.live and player.name in runs and runs[player.name][0] == old["cible"]:
                self.live[player.name] = old | {"reprise": True}
            return
        if kind is None and player.name not in self.live:
            return
        rivals = [p for p in players if p.team != player.team and p.poste != "GK"]
        here, cell, run = nearest(player.position, rivals), self.cells[player.team], self.live.pop(player.name, None)
        if kind is not None:
            self.paused.pop(player.name, None)
        elif run is not None:
            self.paused[player.name] = run
        if run is not None and not run.get("reprise"):
            holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
            ours = holder.team == player.team if holder is not None else ball.receiver is not None and ball.last_pass_team == player.team
            if ours:
                reached = player.position.distance_to(run["cible"]) <= off_ball.SPACE_REACHED_M
                late = now_s - run["t"] >= off_ball.SPACE_HOLD_MAX_S - 1e-6  # avant le délai : contre-attaque ou plan de passe
                end = "atteinte" if reached else "servie" if role == RECEVEUR else "quittée" if kind is None else "relancée" if late else "interrompue"
                cell[f"{end} {run['type']}"] += 1
                still = min((player.position.distance_to(p) for p in run["adversaires"]), default=99.0)
                for key in ("", f" {run['type']}", *([f" {run['type']} terme"] if end in ("atteinte", "relancée") else [])):
                    cell[f"courses{key}"] += 1
                    cell[f"gain{key}"] += here - run["départ"]
                    cell[f"figée{key}"] += still  # contrôle : si les adversaires n'avaient pas bougé depuis le choix
                    cell[f"départ{key}"] += run["départ"]
                    cell[f"promis{key}"] += run["promis"]
                    cell[f"fin{key}"] += here
                    cell[f"cible fin{key}"] += nearest(run["cible"], rivals)  # l'espace promis existe-t-il encore ?
                    cell[f"atteintes{key}"] += reached
                    cell[f"durée{key}"] += now_s - run["t"]
                self.cases.append((round(now_s, 1), "course", player.name, run["type"], round(now_s - run["t"], 1), round(run["départ"], 1),
                                   round(run["promis"], 1), round(nearest(run["cible"], rivals), 1), round(here, 1), round(player.position.distance_to(run["cible"]), 1), end))
            else:
                cell["courses perdues"] += 1
        if kind is not None and role == APPEL:
            target = runs[player.name][0]
            promised = nearest(target, rivals)
            self.live[player.name] = {"t": now_s, "type": kind, "départ": here, "promis": promised, "cible": target, "adversaires": [p.position for p in rivals]}
            for key in ("", f" {kind}"):
                cell[f"choix{key}"] += 1
                cell[f"espace choisi{key}"] += promised

    def _spaces(self, point, player, opponents, forward, anchor, holder, mates, hold_lane, crowded) -> None:
        origin, radius = player.home_target if anchor is None else anchor, off_ball.search_radius_m(effective_rating(player, ATTRIBUTE))
        rest = (opponents, forward, holder, mates, hold_lane, crowded)
        first = grid(player, forward, origin, radius)
        read = first + read_points(player, opponents, forward, origin, radius, holder)
        found = {"grille": best(player, first, *rest), "jeu": best(player, read, *rest), "plafond": best(player, read + lattice(origin, radius), *rest)}
        self.spaces["recherches"] += 1
        self.spaces["hors grille"] += all(point.distance_to(p) > 1e-6 for p in first)  # contrôle : la grille est bien celle du moteur
        self.spaces["meilleur joué"] += point.distance_to(found["grille"][2]) <= 1e-6
        for name, (ok, free, _) in found.items():
            self.spaces[f"trouvable {name}"] += ok
            self.spaces[f"distance {name}"] += free
        self.cases.append((round(self.now_s, 1), "espace", player.name, round(radius, 1), *((n, ok, round(free, 1), round(p.x, 1), round(p.y, 1)) for n, (ok, free, p) in found.items())))

    def __call__(self, now_s: float, players, ball, scoring_team) -> None:
        self.now_s = now_s
        if ball.restart is not None or ball.set_piece is not None or scoring_team is not None:
            self.last = None
            self.reader.cut()
            return
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        if holder is None:
            return
        if self.last is not None and self.last[1] == holder.team and self.last[0] != holder.name and holder.poste != "GK":
            self._reception(holder, players)
        self.last = (holder.name, holder.team)
        self.held = {n: self.live[n]["type"] if r == APPEL and n in self.live else r for n, r in self.role.items()}
        rivals = [p for p in players if p.team != holder.team]  # gardien compris, comme à la réception
        self.apart = {p.name: nearest(p.position, rivals) for p in players if p.team == holder.team and self.held.get(p.name) in (SPACE, DEEP)}
        if now_s - self.sampled_s < SAMPLE_S - 1e-9:
            return
        self.sampled_s = now_s
        if holder.poste == "GK":
            self.reader.cut()
            return
        men = {p.name: neutral(p.name, p.team, p.position.x, p.position.y) for p in players if p.poste != "GK"}
        episode = self.reader.feed(now_s, men[holder.name], list(men.values()))
        if episode is not None:
            if episode["solutions"] == 0:
                episode["soutien"] = support_possible(holder, players, {n for n, r in self.role.items() if r == APPEL})
                self.reader.counts["soutien possible"] += episode["soutien"]
            self.cases.append((round(now_s, 1), "pressé", holder.name, episode["solutions"], episode["géo"], episode.get("soutien")))

    def _reception(self, holder, players) -> None:
        goal = Vec2(PITCH_LENGTH_M if holder.team == "home" else 0.0, PITCH_WIDTH_M / 2.0)
        own = Vec2(PITCH_LENGTH_M - goal.x, goal.y)
        if holder.position.distance_to(goal) >= holder.position.distance_to(own):
            return  # son propre camp, comme à l'ATT-02c2
        near = min(p.position.distance_to(holder.position) for p in players if p.team != holder.team)
        kind, cell = self.held.get(holder.name), self.cells[holder.team]
        keys = ["", " appelant", f" appelant {kind}"] if kind in (SPACE, DEEP) else ["", " autre"]
        for key in keys:
            cell[f"réceptions{key}"] += 1
            cell[f"seul{key}"] += near >= CLOSE_M
            cell[f"distance{key}"] += near
            if kind in (SPACE, DEEP) and key:
                cell[f"service{key}"] += self.apart[holder.name]
                cell[f"servi seul{key}"] += self.apart[holder.name] >= CLOSE_M
        self.cases.append((round(self.now_s, 1), "réception", holder.name, kind, round(near, 1), round(self.apart.get(holder.name, -1.0), 1)))


# --- match et suivi réel ------------------------------------------------------------------------------------------------------

def play(i: int, high: str | None = None, duration_minutes: float = 90.0, probe: bool = True, keep_cases: bool = False) -> dict:
    """`high` : équipe à 85 en Off the Ball, l'autre à 60 ; None : vraies notes."""
    clubs, collector = load_clubs(CLUBS_PATH, "Ligue 1"), RunProbe(spaces=high is None)
    restore = collector.install() if probe else (lambda: None)
    real_build = match._build_players
    match._build_players = sf.force_wrap(real_build, None if high is None else ATTRIBUTE, high)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = (clubs[k] for k in sf.fixture(i))
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=collector if probe else None)
    finally:
        match._build_players = real_build
        restore()
    out = {"graine": i, "haute": high, "affiche": f"{home.name} - {away.name}", "score": [trace.home_goals, trace.away_goals], "empreinte": fingerprint(trace)}
    if probe:
        out |= {"équipes": {t: dict(c) for t, c in collector.cells.items()}, "espaces": dict(collector.spaces), "lecture": collector.reader.finish()}
        if keep_cases:
            out["cas"] = collector.cases
    return out


def real_match(match_id: str) -> dict:
    """Un match SkillCorner, mêmes images de 0,5 s ; hors coups de pied arrêtés, porteur de champ vu par la caméra."""
    reader, period, step, shift = Reader(), None, 0, 0.0
    for frame in sr.read_skillcorner(match_id):
        if frame.period != period:
            period, step, shift = frame.period, 0, shift + 10_000.0
            reader.cut()
        step += 1
        if step % int(10 * SAMPLE_S):
            continue
        holder = next((p for p in frame.players if p.id == frame.holder), None) if frame.holder else None
        if frame.phase == "set_play" or (holder is not None and holder.role == "GK"):
            reader.cut()
            continue
        if holder is None or not holder.detected:
            continue
        field = [p for p in frame.players if p.role != "GK"]
        men = {p.id: neutral(p.id, p.team, p.x, p.y) for p in field}
        reader.feed(shift + frame.time_s, men[holder.id], list(men.values()), {p.id for p in field if p.detected})
    return {"match": match_id, "lecture": reader.finish()}


# --- lecture ------------------------------------------------------------------------------------------------------------------

LINKS = {  # maillon -> (numérateur, dénominateur, libellé)
    "A1": ("espace choisi", "choix", "adversaire le plus proche du point choisi (m)"),
    "A2": ("fin", "courses", "adversaire en fin de course (m)"),
    "A3": ("service appelant", "réceptions appelant", "adversaire de l'appelant servi, au départ de la passe (m)"),
    "A4": ("distance appelant", "réceptions appelant", "adversaire de l'appelant servi, à la réception (m)"),
    "A5": ("seul", "réceptions", "réceptions seul, tous receveurs, part"),
}
ASIDE = {
    "servi seul": ("servi seul appelant", "réceptions appelant", "l'appelant est seul au départ de la passe, part"),
    "reçoit seul": ("seul appelant", "réceptions appelant", "l'appelant reçoit seul, part"),
    "part servie": ("réceptions appelant", "réceptions", "réceptions qui vont à un appelant, part"),
    "autres": ("seul autre", "réceptions autre", "les autres reçoivent seuls, part"),
    "départ": ("départ", "courses", "adversaire au départ de la course (m)"),
    "gain": ("gain", "courses", "espace gagné pendant la course (m)"),
    "atteintes": ("atteintes espace", "courses espace", "espace atteint à 2 m près, appels vers un espace, part"),
    "durée": ("durée espace", "courses espace", "durée d'une course vers un espace (s)"),
    "part dos": ("choix dos", "choix", "part des appels lancés dans le dos"),
}
CHAIN = ("A1", "A2", "A3", "A4")  # maillons en mètres, comparables entre eux


def seed_table(rows: list[dict], num: str, den: str) -> np.ndarray:
    """Une ligne par graine, ses deux matchs réunis : (haut, nombre, bas, nombre)."""
    played = Counter((r["graine"], r["haute"]) for r in rows)
    assert played and max(played.values()) == 1 and all((s, sp._other(t)) in played for s, t in played), "un match lu deux fois, ou une affiche sans ses deux sens"
    seeds = sorted({r["graine"] for r in rows})
    table = np.zeros((len(seeds), 4))
    for r in rows:
        for c, team in ((0, r["haute"]), (2, sp._other(r["haute"]))):
            table[seeds.index(r["graine"]), c:c + 2] += r["équipes"][team].get(num, 0.0), r["équipes"][team].get(den, 0.0)
    return table


def compare(rows: list[dict], key: str) -> dict:
    """Écart relatif 85 contre 60 (`sonde_gardien.gap`)."""
    return sg.gap(seed_table(rows, *(LINKS | ASIDE)[key][:2]))


def chain(rows: list[dict], kind: str = "") -> dict[str, dict]:
    """Maillons en mètres, pour tous les appels ou un seul type : écart relatif, et `gardée`, part de l'écart d'A1 encore là."""
    names = {k: [f"{part}{f' {kind}' if kind else ''}" for part in LINKS[k][:2]] for k in CHAIN}
    tables = {k: seed_table(rows, *names[k]) for k in CHAIN}
    n = len(tables["A1"])
    picks = np.concatenate([np.arange(n)[None], np.random.default_rng(54).integers(0, n, (DRAWS, n))])
    metres = {}
    for k, table in tables.items():
        total = table[picks].sum(axis=1)
        metres[k] = total[:, 0] / total[:, 1] - total[:, 2] / total[:, 3]
    out = {}
    for k, table in tables.items():
        g = sg.gap(table)
        out[k] = g | {"mètres": interval(metres[k]), "gardée": interval(metres[k] / metres["A1"]) if k != "A1" else None}
        out[k]["état"] = state((g["écart"], *g["ic"]), out[k]["gardée"])
    return out


def sense(ic) -> int:
    return (ic[0] > 0.0) - (ic[1] < 0.0)


def state(effect: tuple, handed: tuple | None = None) -> str:
    """`effect` : écart relatif ; `handed` : part de l'écart d'A1 encore présente. Chacun (valeur, bas, haut)."""
    if effect[2] < MIN_EFFECT or (handed is not None and handed[2] < HANDED_ON):
        return GONE
    kept = effect[1] > 0.0 and effect[0] >= MIN_EFFECT and (handed is None or handed[0] >= HANDED_ON)
    return KEPT_ON if kept else UNSETTLED


CAUSES = {"A1": "le choix de l'espace", "A2": "l'espace se perd pendant la course", "A3": "le service : on sert l'appelant marqué",
          "A4": "la passe : l'adversaire revient pendant qu'elle voyage"}


def cause(found: dict[str, str], space: dict[str, str], alone: int = 0) -> str:
    """États des maillons (tous les appels, puis appels vers un espace) ; `alone` : sens de « l'appelant reçoit seul »."""
    if found["A5"] == KEPT_ON:
        return "sonde suspecte : l'ATT-02c2 n'est pas retrouvé, arrêt"
    first = next(k for k in LINKS if found[k] != KEPT_ON)
    if found[first] == UNSETTLED:
        return f"non tranché à {first} : extension"
    if first == "A5":
        return "la dilution : trop peu de ballons vont aux appelants" if alone > 0 else "l'appelant reçoit plus loin de l'adversaire, sans être plus souvent seul"
    if space[first] == UNSETTLED:
        return f"non tranché à {first} (mélange possible) : extension"
    if space[first] == KEPT_ON:
        return f"mélange à {first} (plus d'appels dans le dos, donc plus près des défenseurs) ; appels vers un espace seuls : " \
            + cause(space | {"A5": found["A5"]}, space, alone)
    return CAUSES[first]


def bootstrap(rows: list[dict], where: str, keys: tuple[str, ...], seed: int = 45) -> dict[str, np.ndarray]:
    """Sommes par clé : l'échantillon en premier, puis `DRAWS` rééchantillonnages par match."""
    table = np.array([[float(r[where].get(k, 0.0)) for k in keys] for r in rows])
    picks = np.random.default_rng(seed).integers(0, len(rows), (DRAWS, len(rows)))
    total = np.concatenate([table.sum(axis=0)[None], table[picks].sum(axis=1)])
    return dict(zip(keys, total.T))


def interval(draws: np.ndarray) -> tuple[float, float, float]:
    return float(draws[0]), float(np.nanquantile(draws[1:], 0.025)), float(np.nanquantile(draws[1:], 0.975))


def verdict_b(read: tuple, ceiling: tuple, kept: tuple) -> str:
    """`read`, `ceiling` : (gain en part trouvable, gain relatif en distance), chacun (valeur, bas, haut)."""
    if all(gain[2] < limit for gain, limit in zip(ceiling, (GAIN_POINTS, GAIN_SHARE))):
        return USELESS if kept[2] < KEPT else f"{OPEN} : plafond sous les seuils, mais condition commune non fermée ; au propriétaire"
    if kept[2] < KEPT:
        return f"{USELESS} : l'espace gagné est perdu pendant la course"
    return USEFUL if kept[1] >= KEPT and any(gain[1] >= limit for gain, limit in zip(read, (GAIN_POINTS, GAIN_SHARE))) else OPEN


def verdict_c(gap: tuple, engine_share: float, possible: float, balanced: float) -> str:
    """`gap` : sans solution, moteur moins réel ; `possible` : part de ces épisodes où un soutien pouvait arriver ;
    `balanced` : le même écart à répartition égale par tiers du terrain."""
    if (gap[2] < SHORTAGE) != (balanced < SHORTAGE):
        return f"{OPEN} : l'écart tient à l'endroit du terrain"
    if gap[2] < SHORTAGE:
        return USELESS
    return USEFUL if gap[0] >= SHORTAGE and gap[1] > 0.0 and possible * engine_share >= gap[0] / 2.0 else OPEN


def loss(share: tuple) -> str:
    """`share` : part de l'espace perdu au point visé lui-même."""
    return "le point visé s'est refermé" if share[1] > 0.5 else "le joueur n'y est pas" if share[2] < 0.5 else "les deux"


def _said(label: str, found: tuple, percent: bool = True, signed: bool = False) -> str:
    f, u = (100.0, " %") if percent else (1.0, "")
    return f"  {label} : " + ("{:+.1f}{} [{:+.1f} ; {:+.1f}]" if signed else "{:.1f}{} [{:.1f} ; {:.1f}]").format(f * found[0], u, f * found[1], f * found[2])


def report_a(rows: list[dict]) -> str:
    out, links, space = [f"A. OFF THE BALL 85 CONTRE 60 ({len(rows)} matchs)"], chain(rows), chain(rows, SPACE)
    found = {k: g["état"] for k, g in links.items()}

    def line(key, label, g, more=""):
        out.append(f"  {key:12}{label} : {g['haut']:.3f} à 85, {g['bas']:.3f} à 60, écart {g['écart']:+.1%} [{g['ic'][0]:+.1%} ; {g['ic'][1]:+.1%}]{more}")
    for note, group in (("", links), (", appels vers un espace", space)):
        for k, g in group.items():
            share = "" if g["gardée"] is None else f" ; part de l'écart d'A1 {g['gardée'][0]:.0%} [{g['gardée'][1]:.0%} ; {g['gardée'][2]:.0%}]"
            line(k, LINKS[k][2] + note, g, share + f" ; {g['état']}")
    last = compare(rows, "A5")
    found["A5"] = state((last["écart"], *last["ic"]))
    line("A5", LINKS["A5"][2], last, f" ; {found['A5']}")
    for key, (_, _, label) in ASIDE.items():
        line(key, label, compare(rows, key))
    return "\n".join([*out, f"  => cause : {cause(found, {k: g['état'] for k, g in space.items()}, sense(compare(rows, 'reçoit seul')['ic']))}"])


def report_b(rows: list[dict]) -> str:
    names, ends = ("grille", "jeu", "plafond"), ("atteinte", "relancée", "interrompue", "servie", "quittée")
    steps = ("départ", "promis", "cible fin", "fin", "figée", "courses")
    groups = {"menées à terme": " espace terme", "toutes": " espace"}  # la condition se juge sur les premières
    every = [f"{k}{g}" for k in steps for g in groups.values()] + [f"{e} espace" for e in ends]
    s = bootstrap(rows, "espaces", ("recherches", "hors grille", "meilleur joué", *(f"{w} {n}" for w in ("trouvable", "distance") for n in names)))
    assert s["hors grille"][0] == 0, "la grille recalculée n'est pas celle du moteur"
    team = [{"courses": {k: sum(r["équipes"][t].get(k, 0.0) for t in ("home", "away")) for k in every}} for r in rows]
    c = bootstrap(team, "courses", tuple(every))

    def lasting(of: str, g: str):
        return interval((c[f"{of}{g}"] - c[f"départ{g}"]) / (c[f"promis{g}"] - c[f"départ{g}"]))
    out = [f"\nB. ESPACES CANDIDATS ({len(rows)} matchs, {s['recherches'][0] / len(rows):.0f} recherches par match)"]
    for n in names:
        out += [_said(f"{n} : au moins un espace trouvable", interval(s[f"trouvable {n}"] / s["recherches"])),
                _said(f"{n} : distance du meilleur à l'adversaire (m)", interval(s[f"distance {n}"] / s["recherches"]), percent=False)]
    gains = {n: (interval((s[f"trouvable {n}"] - s["trouvable grille"]) / s["recherches"]), interval(s[f"distance {n}"] / s["distance grille"] - 1.0)) for n in names[1:]}
    for n, (share, free) in gains.items():
        out += [_said(f"gain {n}, trouvable (points)", share, signed=True), _said(f"gain {n}, distance", free, signed=True)]
    out += [_said("meilleur point de la grille joué", interval(s["meilleur joué"] / s["recherches"])),
            *(_said(f"course vers un espace, {label}", interval(c[f"{e} espace"] / c["courses espace"])) for e, label in zip(
                ends, ("point atteint", "nouvelle recherche au bout du délai", "nouvelle recherche avant le délai", "servi en route", "abandonnée pour un autre rôle")))]
    for name, g in groups.items():
        closed = interval((c[f"promis{g}"] - c[f"cible fin{g}"]) / (c[f"promis{g}"] - c[f"fin{g}"]))
        out += [_said(f"courses {name}, {label} (m)", interval(c[f"{k}{g}"] / c[f"courses{g}"]), percent=False) for label, k in (
            ("adversaire au départ", "départ"), ("promis au choix", "promis"), ("au même point, à la fin", "cible fin"), ("là où il est, à la fin", "fin"))]
        out += [_said(f"courses {name}, part de l'espace gagné gardée à la fin", lasting("fin", g)),
                _said(f"courses {name}, la même si la défense n'avait pas bougé (contrôle)", lasting("figée", g)),
                _said(f"courses {name}, part de la perte au point visé", closed), f"  => perte, courses {name} : {loss(closed)}"]
    kept = lasting("fin", groups["menées à terme"])
    out.append(f"  => 25a : {verdict_b(gains['jeu'], gains['plafond'], kept)}" + _wide(gains["jeu"][0]))
    return "\n".join(out)


def _wide(found: tuple) -> str:
    half = (found[2] - found[1]) / 2.0
    return f" ; demi-largeur {100.0 * half:.1f} points" + (" : trop large, extension" if half > PRECISION else "")


COMMON = ("instants", "épisodes", *(f"{p} {n}{g}" for p in ("instants", "épisodes") for n in ("sans", "deux") for g in ("", " géo")),
          *(f"{w} {n}" for w in ("perdus", "suivis") for n in ("sans", "une", "deux")), "soutien possible",
          *(f"épisodes{n} tiers {k}" for n in ("", " sans") for k in range(3)), "coéquipiers", "immobiles", "rapides", "images", "à moins de 10 m", "distance 1", "distance 2", "distance 3")


def report_c(rows: list[dict], real: list[dict]) -> str:
    e, r = bootstrap(rows, "lecture", COMMON), bootstrap(real, "lecture", COMMON, seed=46)
    out = [f"\nC. PORTEUR PRESSÉ ({len(rows)} matchs du moteur, {len(real)} réels ; {e['épisodes'][0] / len(rows):.0f} et {r['épisodes'][0] / len(real):.0f} épisodes par match)"]

    def line(label, num, den, percent=True):
        a, b = e[num] / e[den], r[num] / r[den]
        out.extend([_said(f"{label}, moteur", interval(a), percent), _said(f"{label}, réel", interval(b), percent), _said("    écart", interval(a - b), percent, True)])
        return interval(a - b)
    gap = line("sans solution courte", "épisodes sans", "épisodes")
    line("deux solutions courtes ou plus", "épisodes deux", "épisodes")
    weights = [r[f"épisodes tiers {k}"][0] / r["épisodes"][0] for k in range(3)]  # répartition du réel
    balanced = interval(sum(w * (e[f"épisodes sans tiers {k}"] / e[f"épisodes tiers {k}"] - r[f"épisodes sans tiers {k}"] / r[f"épisodes tiers {k}"]) for k, w in enumerate(weights)))
    out.append(_said("    écart sans solution, à répartition égale par tiers du terrain", balanced, signed=True))
    line("sans solution, tous les instants", "instants sans", "instants")
    line("deux ou plus, tous les instants", "instants deux", "instants")
    line("sans solution, géométrie seule", "épisodes sans géo", "épisodes")
    line("deux ou plus, géométrie seule", "épisodes deux géo", "épisodes")
    for n, label in (("sans", "ballon perdu dans les 5 s, sans solution"), ("une", "ballon perdu dans les 5 s, une solution"), ("deux", "ballon perdu dans les 5 s, deux ou plus")):
        line(label, f"perdus {n}", f"suivis {n}")
    possible = interval(e["soutien possible"] / e["épisodes sans"])
    out += [_said("sans solution : un soutien pouvait arriver en 2 s, moteur", possible),
            f"  => 25c : {verdict_c(gap, e['épisodes sans'][0] / e['épisodes'][0], possible[0], balanced[0])}" + _wide(gap), "\nD. COÉQUIPIERS DU PORTEUR (sans vote)"]
    line("porteur pressé, part des images (D-77)", "instants", "images")
    line("sous 1 m/s", "immobiles", "coéquipiers")
    line("au-dessus de 14,4 km/h", "rapides", "coéquipiers")
    line("coéquipiers à moins de 10 m", "à moins de 10 m", "images", False)
    for k in (1, 2, 3):
        line(f"distance du coéquipier n° {k} (m)", f"distance {k}", "images", False)
    return "\n".join(out)


def _play(job, minutes: float) -> dict:
    return play(*job, duration_minutes=minutes)


def load(paths) -> list[dict]:
    rows = []
    for path in paths or ():
        with open(path, encoding="utf-8") as f:
            rows += json.load(f)["matchs"]
    return rows


def _write(rows: list[dict], path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"matchs": rows}, f, ensure_ascii=False)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="action", required=True)
    playing, real, joining, reading = (sub.add_parser(n) for n in ("jouer", "reel", "reunir", "lire"))
    playing.add_argument("graines", type=int)
    playing.add_argument("--debut", type=int, required=True)
    playing.add_argument("--regle", action="store_true")
    playing.add_argument("--minutes", type=float, default=90.0)
    for p in (playing, real):
        p.add_argument("--processus", type=int, default=1)
    joining.add_argument("fichiers", nargs="+")
    for p in (playing, real, joining):
        p.add_argument("--json", required=True)
    for name in ("--vraies", "--regle", "--reel"):
        reading.add_argument(name, nargs="+")
    args = parser.parse_args(argv)
    started = time.perf_counter()
    if args.action == "jouer":
        check_series(args.debut, args.graines)
        seeds = range(args.debut, args.debut + args.graines)
        work = [(i, t) for i in seeds for t in (("home", "away") if args.regle else (None,))]
        with ProcessPoolExecutor(max(1, min(args.processus, len(work)))) as pool:
            _write(list(pool.map(_play, work, [args.minutes] * len(work))), args.json)
        print(f"{len(work)} matchs, {(time.perf_counter() - started) / 60.0:.1f} min", flush=True)
    elif args.action == "reel":
        with ProcessPoolExecutor(args.processus) as pool:
            _write(list(pool.map(real_match, sr.skillcorner_ids())), args.json)
        print(f"suivi réel lu, {(time.perf_counter() - started) / 60.0:.1f} min")
    elif args.action == "reunir":
        rows = sorted(load(args.fichiers), key=lambda r: (r["graine"], r["haute"] or ""))
        _write(rows, args.json)
        print(f"{len(rows)} matchs réunis")
    else:
        if args.regle:
            print(report_a(load(args.regle)))
        if args.vraies:
            print(report_b(load(args.vraies)))
            if args.reel:
                print(report_c(load(args.vraies), load(args.reel)))


if __name__ == "__main__":
    main()
