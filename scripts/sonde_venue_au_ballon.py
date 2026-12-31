r"""Le receveur laisse venir le ballon s'il est libre, il l'attaque s'il peut être gêné (V2, ticket v2-realisme/L27b, DEC-349) : la règle à coder, contre de
vrais matchs (étape 1), puis à blanc dans les nôtres (étape 2). Moteur inchangé, lecture seule.

Chaque vraie passe au sol est rejouée : le receveur seul court, avec la loi du moteur (`movement.step`), vers le premier contact (moteur) ou vers le point de la
règle ; le ballon suit son vrai trajet jusqu'à la vraie réception, puis freine comme au moteur ; les adversaires sont à leurs vraies places, puis gardent leur
vitesse. Écart lu : place du receveur au contact, contre sa vraie place à la réception. Contrat et seuils : fiche du ticket.

Usage :
  uv run python -m scripts.sonde_venue_au_ballon reel --json reel.json          # Metrica 1 et 2 (votent), 20 matchs SkillCorner (sans vote)
  uv run python -m scripts.sonde_venue_au_ballon puissance --json reel.json     # effectifs et demi-intervalles, sans aucun écart
  uv run python -m scripts.sonde_venue_au_ballon lire --json reel.json
  uv run python -m scripts.sonde_venue_au_ballon jouer 36 --debut 12524 --json blanc.json
  uv run python -m scripts.sonde_venue_au_ballon juger --json lot-1.json lot-2.json"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import csv
import math
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from typing import NamedTuple

import numpy as np

from scripts import sonde_choix_passeur as cp
from scripts import sonde_controle as sc
from scripts import sonde_course_controle as cc
from scripts import sonde_espace_receveur as se
from scripts import sonde_offre_choix as oc
from scripts import sonde_receveur_a_blanc as rb
from scripts import sonde_course_receveur as run
from scripts import suivi_reel as sr
from scripts.graines_validation import check_series
from v2engine import defense as defense_module
from v2engine import freinage, match
from v2engine.anticipation import BallTrack, ball_track, first_touch, receiving_point
from v2engine.ball_state import BallState
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2, clamp_to_pitch
from v2engine.movement import PlayerState, _gap_m, accel_tau_s, can_be_at, reachable_speed_mps, step, time_to_cover_s
from v2engine.condition import effective_rating
from v2engine.portee import CONTROL_RADIUS_M, LEG_REACH_M, reach_radius_m
from v2engine.possession import PRESSURE_RADIUS_M

DT = rb.DT
SAME = 1e-9  # à égalité, critère suivant
HORIZON_S = 10.0  # `anticipation.TRACK_HORIZON_S`
SPEED_S = 0.2  # vitesse du ballon à la fin de son vrai trajet, avant que le receveur ne le touche
LAST_S = 0.1
RESTARTS = ("THROW IN", "CORNER KICK")
BETTER, WORSE = "la règle place mieux le vrai receveur que le premier contact", "pas de code : la règle ne place pas mieux le vrai receveur"


# --- la règle ---------------------------------------------------------------------------------------------------------------------

class Meeting(NamedTuple):
    place: Vec2
    when_s: float  # depuis maintenant
    first: bool  # le premier contact, celui d'aujourd'hui


def hindrance(rivals: list[PlayerState], place: Vec2, t_s: float) -> float:
    """Gêne prévue au contact : l'adversaire qui peut être le plus près de `place` à `t_s`, s'il y court ; 1 : sur lui, 0 : à 5 m ou plus."""
    return max((max(0.0, 1.0 - max(0.0, _gap_m(r, place, t_s)) / PRESSURE_RADIUS_M) for r in rivals), default=0.0)


def earliest_rival_s(ball: BallState, track: BallTrack, rivals: list[PlayerState], now_s: float, until_s: float = math.inf) -> float:
    for rival in rivals:
        hit = first_touch(rival, ball, track, until_s, now_s)
        until_s = min(until_s, hit[0]) if hit is not None else until_s
    return until_s


def meeting(course: rb.Course, elapsed_s: float, man: PlayerState, ball: BallState, track: BallTrack, rivals: list[PlayerState], now_s: float) -> Meeting | None:
    """Parmi les points touchés avant tout adversaire, premier contact compris : le moins gêné, puis le plus proche de sa course, puis le plus tôt."""
    limit, first, radius = earliest_rival_s(ball, track, rivals, now_s), first_touch(man, ball, track, now_s=now_s), reach_radius_m(man, ball)
    points = [] if first is None else [Meeting(first[1], first[0], True)]
    points += [Meeting(place, t, False) for t, place, _ in track.points if t < limit and can_be_at(man, place, t, radius)]
    best, score = None, None
    for one in points:
        if one.when_s >= limit:
            continue
        mine = (hindrance(rivals, one.place, one.when_s), course.at(elapsed_s + one.when_s).distance_to(one.place), one.when_s)
        if best is None or ahead(mine, score):
            best, score = one, mine
    return best


def ahead(a: tuple, b: tuple) -> bool:
    for x, y in zip(a, b):
        if abs(x - y) > SAME:
            return x < y
    return False


def still_good(kept: Meeting, man: PlayerState, ball: BallState, track: BallTrack, rivals: list[PlayerState], now_s: float) -> bool:
    return kept.when_s > 0.0 and can_be_at(man, kept.place, kept.when_s, reach_radius_m(man, ball)) and earliest_rival_s(ball, track, rivals, now_s, kept.when_s) >= kept.when_s


def pace(man: PlayerState, point: Meeting) -> float:
    """Plus petite part de sa vitesse qui l'amène à l'heure, montée en vitesse comprise ; premier contact : pleine vitesse, comme aujourd'hui."""
    way = point.place - man.position
    distance = way.length()
    if point.first:
        return 1.0
    if distance < SAME:
        return 0.0
    v0 = max(0.0, (man.velocity.x * way.x + man.velocity.y * way.y) / distance)
    top, tau = reachable_speed_mps(man), accel_tau_s(man.acceleration)

    def late(share: float) -> bool:
        return time_to_cover_s(v0, share * top, tau, distance) > point.when_s
    if late(1.0):
        return 1.0
    low, high = 0.0, 1.0
    for _ in range(20):
        middle = (low + high) / 2.0
        low, high = (middle, high) if late(middle) else (low, middle)
    return high


# --- rejeu d'une vraie passe ------------------------------------------------------------------------------------------------------

class Scene(NamedTuple):
    """Une vraie passe, une image tous les 0,1 s, du départ à la réception."""
    receiver: PlayerState
    balls: list[Vec2]
    rivals: list[list[PlayerState]]


def flight_of(balls: list[Vec2]) -> list[Vec2]:
    """Vrai trajet, puis ballon laissé libre, à sa vitesse d'avant la réception."""
    out, back = list(balls), round(SPEED_S / DT)
    end = max(1, len(balls) - 1 - round(LAST_S / DT))
    start = max(0, end - back)
    velocity = (balls[end] - balls[start]) * (1.0 / ((end - start) * DT))
    while len(out) * DT <= HORIZON_S + len(balls) * DT and velocity.length() > 0.0:
        velocity = freinage.step_velocity(velocity, DT)
        place = out[-1] + velocity * DT
        if not (0.0 <= place.x <= PITCH_LENGTH_M and 0.0 <= place.y <= PITCH_WIDTH_M):
            break
        out.append(place)
    return out


def replay(scene: Scene, rule: bool) -> tuple[Vec2, float, bool, float] | None:
    """(place au contact, instant, un point autre que le premier contact a été choisi, vitesse) ; None : jamais touché."""
    man, path, kept, waited = scene.receiver, flight_of(scene.balls), None, False
    course = rb.Course(man.position, man.velocity)
    for k in range(len(path) - 1):
        track = BallTrack([(j * DT, p, 0.0) for j, p in enumerate(path[k:])], False)
        ball = BallState(position=path[k], velocity=(path[k + 1] - path[k]) * (1.0 / DT), receiver=man.name, landed=True)
        if rule:
            last = scene.rivals[min(k, len(scene.rivals) - 1)]
            rivals = rb.moved(last, (k - len(scene.rivals) + 1) * DT)
            kept = kept._replace(when_s=kept.when_s - DT) if kept is not None else None
            if kept is None or not still_good(kept, man, ball, track, rivals, k * DT):
                kept = meeting(course, k * DT, man, ball, track, rivals, k * DT)
            waited = waited or (kept is not None and not kept.first)
        if kept is not None:
            target, share = clamp_to_pitch(kept.place), pace(man, kept)
        else:
            hit = first_touch(man, ball, track)
            target, share = clamp_to_pitch(path[-1] if hit is None else hit[1]), 1.0
        man = step(man, DT, target, 0.0, share, look_at=path[k])
        if rb.crossed(path[k], path[k + 1], man.position, LEG_REACH_M):
            return man.position, (k + 1) * DT, waited, man.velocity.length()
    return None


def judged(scene: Scene, truth: Vec2, passer: Vec2, more: dict) -> dict | None:
    """Une passe : écarts (m) à la vraie place de réception, premier contact puis règle ; `attend` : la règle choisit autre chose que le premier contact."""
    now, rule = replay(scene, False), replay(scene, True)
    if now is None or rule is None:
        return None
    start, seconds = scene.receiver, (len(scene.balls) - 1) * DT
    drift, way = truth - (start.position + start.velocity * seconds), (passer - start.position).normalized()
    near = min((r.position.distance_to(start.position) for r in scene.rivals[0]), default=math.inf)
    return more | {"moteur": now[0].distance_to(truth), "règle": rule[0].distance_to(truth), "attend": rule[2], "venue": drift.x * way.x + drift.y * way.y,
                   "adversaire": near, "côté": abs(start.position.y - PITCH_WIDTH_M / 2.0), "côté vrai": abs(truth.y - PITCH_WIDTH_M / 2.0),
                   "côté moteur": abs(now[0].y - PITCH_WIDTH_M / 2.0), "côté règle": abs(rule[0].y - PITCH_WIDTH_M / 2.0), "durée": seconds, "durée moteur": now[1], "durée règle": rule[1]}


def scene_of(who: str, passer: str, men: list[dict[str, se.Man]], past: list[dict[str, se.Man]], balls: list[tuple[float, float] | None]) -> Scene | None:
    """`men[k]` : joueurs `k` pas après le départ ; `past[k]` : les mêmes `cp.SPEED_FRAMES` pas plus tôt. None : une image ou le ballon manque."""
    if len(men) < 3 or any(b is None for b in balls) or any(who not in m for m in men) or who not in past[0] or passer not in men[0]:
        return None
    team = men[0][who].team
    rivals = [[sc.state(n, m, p) for n in m if m[n].team != team and n in p] for m, p in zip(men, past)]
    return Scene(sc.state(who, men[0], past[0], men[0][passer]), [Vec2(*b) for b in balls], rivals)


# --- Metrica ------------------------------------------------------------------------------------------------------------------------

def metrica_passes(rows: list[dict]) -> list[tuple[int, int, int, str, str]]:
    """(période, image du départ, image de la réception, passeur, receveur) des passes au sol reçues, d'après l'étiquette ; ni touche ni corner."""
    out = []
    for before, a in zip([None, *rows], rows):
        thrown = before is not None and before["Type"] == "SET PIECE" and any(w in before["Subtype"] for w in RESTARTS)
        if a["Type"] == "PASS" and not thrown and a["To"] and not any(w in a["Subtype"] for w in cc.SKIPPED):
            side = a["Team"].lower()
            out.append((int(a["Period"]), int(a["Start Frame"]), int(a["End Frame"]), *(f"{side}-{a[k].replace(' ', '')}" for k in ("From", "To"))))
    return out


def metrica_match(game: int) -> list[dict]:
    with (sr.DATA_DIR / "metrica" / f"Sample_Game_{game}" / f"Sample_Game_{game}_RawEventsData.csv").open(encoding="utf-8-sig", newline="") as stream:
        passes = metrica_passes(list(csv.DictReader(stream)))
    per, back = cc.METRICA_STEP, cp.SPEED_FRAMES
    steps = {one: int((one[2] - one[1]) / per) for one in passes}
    wanted = {one[1] + f(k * per) for one, n in steps.items() for k in range(-back, n + 1) for f in (math.floor, math.ceil)} | {one[2] for one in passes}
    photos, places = {}, {}
    for number, f in enumerate(sr.read_metrica(game), start=1):
        if number % 250 == 0:
            for p in f.players:
                places.setdefault(p.id, []).append(p.x)
        if number in wanted:
            photos[number] = (f.period, {p.id: se.Man(p.team, p.x, p.y) for p in f.players}, f.ball)
    goal, out = cc.keepers(places), []

    def image(one, k: int):
        spot = one[1] + k * per
        a, b = photos.get(math.floor(spot)), photos.get(math.ceil(spot))
        if a is None or b is None or a[0] != one[0] or b[0] != one[0]:
            return None
        part = spot - math.floor(spot)
        ball = None if a[2] is None or b[2] is None else tuple(u + part * (v - u) for u, v in zip(a[2], b[2]))
        return {n: m._replace(keeper=n in goal) for n, m in cc.between(a[1], b[1], part).items()}, ball
    for one, n in steps.items():
        *_, passer, who = one
        shots = {k: image(one, k) for k in range(-back, n + 1)}
        if who in goal or who == passer or any(v is None for v in shots.values()) or one[2] not in photos or who not in photos[one[2]][1]:
            continue
        scene = scene_of(who, passer, [shots[k][0] for k in range(n + 1)], [shots[k - back][0] for k in range(n + 1)], [shots[k][1] for k in range(n + 1)])
        end = photos[one[2]][1][who]
        row = scene and judged(scene, Vec2(end.x, end.y), Vec2(shots[0][0][passer].x, shots[0][0][passer].y), {"match": game, "receveur": f"{game}|{who}"})
        if row:
            out.append(row)
    return out


# --- SkillCorner, sans vote -----------------------------------------------------------------------------------------------------------

def skillcorner_match(match_id: str) -> list[dict]:
    cases, back = se.real_match(match_id, keep_cases=True)["cas"], cp.SPEED_FRAMES
    wanted, photos, balls, out = {k for start, stop, *_ in cases for k in range(start - back, stop + 1)}, {}, {}, []
    for f in sr.read_skillcorner(match_id):
        if f.number in wanted:
            photos[f.number] = {p.id: se.Man(p.team, p.x, p.y, p.role == "GK", p.detected) for p in f.players}
            balls[f.number] = f.ball
    for start, stop, passer, who, _ in cases:
        frames = range(start, stop + 1)
        if any(k not in photos or k - back not in photos for k in frames):
            continue
        scene = scene_of(who, passer, [photos[k] for k in frames], [photos[k - back] for k in frames], [balls[k] for k in frames])
        end = photos[stop][who]
        row = scene and judged(scene, Vec2(end.x, end.y), Vec2(photos[start][passer].x, photos[start][passer].y), {"match": match_id, "receveur": f"{match_id}|{who}"})
        if row:
            out.append(row)
    return out


# --- lecture --------------------------------------------------------------------------------------------------------------------------

def gap(r: dict) -> float:
    return r["règle"] - r["moteur"]


def groups(data: dict) -> list[tuple[str, list[dict]]]:
    """Passes où la règle choisit autre chose que le premier contact : chaque match Metrica, réunis, puis SkillCorner."""
    kept = {k: [r for r in rows if r["attend"]] for k, rows in data.items()}
    first, second = (kept[f"metrica {g}"] for g in sr.METRICA_GAMES)
    return [("Metrica 1", first), ("Metrica 2", second), ("Metrica réunis", first + second), ("SkillCorner", [r for k, rows in kept.items() if not k.startswith("metrica") for r in rows])]


def power(data: dict) -> str:
    out = []
    for name, rows in groups(data):
        low, high = cc.by_receiver(rows, gap)[1:]
        out.append(f"  {name} : {len(rows)} passes où le point change, {len({r['receveur'] for r in rows})} receveurs, demi-intervalle {(high - low) / 2.0:.3f} m")
    return "\n".join([f"{sum(len(v) for v in data.values())} passes rejouées", *out])


def verdict(each: list[float], both: tuple[float, float, float]) -> str:
    return BETTER if all(v < 0.0 for v in each) and both[2] < 0.0 else WORSE


def report(data: dict) -> str:
    named, out = groups(data), ["Écart (m) à la vraie place de réception, passes où la règle change le point"]
    for name, rows in named:
        out.append(f"  {name} ({len(rows)} passes) : premier contact {np.mean([r['moteur'] for r in rows]):.3f} ; règle {np.mean([r['règle'] for r in rows]):.3f} ; "
                   f"règle − premier contact {cp.shown(cc.by_receiver(rows, gap), 3)}")
    out.append(f"\n=> VERDICT A1 : {verdict([float(np.mean([gap(r) for r in rows])) for _, rows in named[:2]], cc.by_receiver(named[2][1], gap))}\n\nSans vote")
    for name, keys in (("Metrica", [k for k in data if k.startswith("metrica")]), ("SkillCorner", [k for k in data if not k.startswith("metrica")])):
        rows = [r for k in keys for r in data[k]]
        for label, some in (("la règle attend", [r for r in rows if r["attend"]]), ("la règle attaque", [r for r in rows if not r["attend"]])):
            if some:
                out.append(f"  {name}, {label} ({len(some)}) : le vrai vient vers le passeur de {np.mean([r['venue'] for r in some]):+.2f} m au-delà de son élan ; adversaire à "
                           f"{np.mean([r['adversaire'] for r in some]):.1f} m ; vol {np.mean([r['durée'] for r in some]):.2f} s, moteur {np.mean([r['durée moteur'] for r in some]):.2f}, règle {np.mean([r['durée règle'] for r in some]):.2f}")
        wide = [r for r in rows if r["côté"] > oc.WIDE_M]
        if wide:
            out.append(f"  {name}, servis sur une aile ({len(wide)}), encore sur l'aile : vrai {np.mean([r['côté vrai'] > oc.WIDE_M for r in wide]):.3f} ; "
                       f"premier contact {np.mean([r['côté moteur'] > oc.WIDE_M for r in wide]):.3f} ; règle {np.mean([r['côté règle'] > oc.WIDE_M for r in wide]):.3f}")
    return "\n".join(out)


# --- étape 2 : nos matchs, à blanc -----------------------------------------------------------------------------------------------------

TODAY, RULE, OLD = MODES = ("témoin", "règle", "L190c")
AFTER = ("vers le but", "dans sa course")  # contrôle de 1,5 s après la règle, sans vote
CONTROL_STEPS = 15  # durée médiane de nos contrôles
FIELDS = ("côté au départ", "attend", "Vision", "Anticipation", "match, côté", "match, adversaire", *(f"{m}, {f}" for m in MODES for f in ("côté", "adversaire", "coupée", "durée", "venue")),
          *(f"après contrôle, {a}" for a in AFTER))
N = {n: k for k, n in enumerate(FIELDS)}
WING_KNOWN, WING_TOL, SAME_SHARE, OLD_RISE, WING_MIN, TIGHT_M = 0.675, 0.02, 0.05, 0.04, 0.823, 3.0
SEEDS = range(12524, 12560)


class Contact(NamedTuple):
    man: PlayerState
    seconds: float
    near_m: float
    cut: bool
    waited: bool


class Note(NamedTuple):
    """Un pas du match, vu pour une passe : le receveur tourne la tête ; presseur affecté, sa cible, son allure, et le point de réception d'où elle vient."""
    scan: bool = False
    presser: str | None = None
    target: Vec2 | None = None
    intensity: float = 0.0
    point: Vec2 | None = None


class Pressers:
    """Les presseurs affectés au receveur : leur course relevée, corrigée de ce que change le point de ce rejeu (deux doubles, l'un vers la cible du
    match, l'autre vers la même cible déplacée comme le point)."""

    def __init__(self) -> None:
        self.doubles: dict[str, tuple[PlayerState, PlayerState]] = {}
        self.current: str | None = None

    def follow(self, note: Note, men: list[PlayerState], point: Vec2, look_at: Vec2) -> None:
        self.current = note.presser
        if note.presser is None:
            return
        start = self.doubles.get(note.presser) or next(((p, p) for p in men if p.name == note.presser), None)
        if start is not None:
            targets = note.target, clamp_to_pitch(note.target + point - note.point)
            self.doubles[note.presser] = tuple(step(d, DT, t, 0.0, note.intensity, look_at=look_at) for d, t in zip(start, targets))

    def moved(self, men: list[PlayerState]) -> list[PlayerState]:
        out = []
        for p in men:
            pair = self.doubles.get(p.name)
            if pair is not None:
                push = pair[1].velocity - pair[0].velocity if p.name == self.current else Vec2(0.0, 0.0)  # relayé : son écart de place reste, sa course est la sienne
                p = replace(p, position=clamp_to_pitch(p.position + pair[1].position - pair[0].position), velocity=p.velocity + push)
            out.append(p)
        return out


def replay_ours(flight: rb.Flight, notes: dict[int, Note], mode: str) -> Contact | None:
    """Une passe du match rejouée : le receveur selon `mode`, et le presseur affecté, qui vise le point de CE rejeu ; les autres gardent leur course
    relevée. Après la fin du relevé, la dernière note vaut encore."""
    man, place, velocity, kept, pressers = flight.receiver, flight.position, flight.velocity, None, Pressers()
    last = notes.get(max(notes), Note()) if notes else Note()
    course, cut, waited = rb.Course(man.position, man.velocity), False, False
    for k in range(rb.LONGEST):
        frame, now_s = rb.frame_at(flight, k), flight.start_s + k * DT
        note = notes.get(k + 1, Note()) if k + 1 < len(flight.frames) else last  # le rôle lu au pas suivant a servi à la course vers lui
        scan = k < len(flight.frames) and notes.get(k, Note()).scan
        ball, seen = rb.loose_ball(flight, place, velocity, frame), pressers.moved(frame.seen)
        target, share = None, 1.0
        if mode == RULE:
            track = ball_track(ball)
            kept = kept._replace(when_s=kept.when_s - DT) if kept is not None else None
            if kept is None or scan or not still_good(kept, man, ball, track, seen, now_s):
                kept = meeting(course, k * DT, man, ball, track, seen, now_s)
            waited = waited or (kept is not None and not kept.first)
            if kept is not None:
                target, share = clamp_to_pitch(kept.place), pace(man, kept)
        elif mode == OLD:
            stay = rb.staying_point(course, k * DT, man, ball, seen, now_s)
            if stay is not None:
                target, share = stay[0], rb.pace(man, *stay)
        target = receiving_point(man, ball) if target is None else target
        pressers.follow(note, frame.true, target, place)
        man = step(man, DT, target, 0.0, share, look_at=place)
        after, following = place + velocity * DT, pressers.moved(rb.frame_at(flight, k + 1).true)
        if rb.crossed(place, after, man.position, LEG_REACH_M):
            near = min((p.position.distance_to(man.position) for p in following if p.poste != "GK"), default=math.inf)
            return Contact(man, (k + 1) * DT, near, cut, waited)
        cut = cut or any(rb.crossed(place, after, p.position, LEG_REACH_M if p.name in frame.readers else CONTROL_RADIUS_M) for p in following)
        place, velocity = after, freinage.step_velocity(velocity, DT)
        if not (0.0 <= place.x <= PITCH_LENGTH_M and 0.0 <= place.y <= PITCH_WIDTH_M):
            return None
    return None


def after_control(man: PlayerState) -> list[float]:
    """Côté (m) après 1,5 s de contrôle : vers le but (moteur), puis dans sa course (L27a)."""
    shadows = (sc.Shadow(man, sc.GOAL), cc.RunShadow(man))
    for _ in range(CONTROL_STEPS):
        for s in shadows:
            s.move(DT)
    return [aside(s.player.position) for s in shadows]


def aside(place: Vec2) -> float:
    return abs(place.y - PITCH_WIDTH_M / 2.0)


class VenueProbe(rb.BlankProbe):
    """Les passes au sol reçues par le joueur visé, rejouées trois fois : premier contact, règle, règle du L190c."""

    def __init__(self, seed: int, keep_cases: bool = False) -> None:
        super().__init__(seed, keep_cases)
        self.scanning, self.roles, self.points, self.notes_at = set(), {}, {}, {}
        self.table: list[list[float]] = []
        self.left = {"autre joueur": 0, "en profondeur ou mésentente": 0, "en l'air": 0} | {f"jamais touchée ({m})": 0 for m in MODES}

    def install(self):
        restore, real_scan, real_roles, probe = super().install(), match.ScanTracker.update, defense_module.DefensiveRoles.update, self

        def scan(tracker, *args, **kwargs):
            probe.scanning = real_scan(tracker, *args, **kwargs)
            return probe.scanning

        def roles(self, *args, **kwargs):
            out = real_roles(self, *args, **kwargs)
            probe.roles, holder = self.assignments, self.pressed_holder
            probe.points = {} if holder is None else {holder.name: holder.position}  # receveur à son point de réception pendant une passe
            return out
        match.ScanTracker.update, defense_module.DefensiveRoles.update = scan, roles

        def undo() -> None:
            match.ScanTracker.update, defense_module.DefensiveRoles.update = real_scan, real_roles
            restore()
        return undo

    def look(self, receiver: str, players, ball, now_s: float) -> rb.Frame:
        name, role = next(((n, a) for n, a in self.roles.items() if a.role == defense_module.PRESSEUR and a.mate == receiver), (None, None))
        scan, point = receiver in self.scanning, self.points.get(receiver)
        self.notes_at[round(now_s, 1)] = Note(scan) if name is None or point is None else Note(scan, name, role.target, role.intensity, point)
        return super().look(receiver, players, ball, now_s)

    def settle(self, holder, men, now_s) -> None:
        passer, target, before, start_s = self.open
        known = len(self.runs)
        run.RunProbe.settle(self, holder, men, now_s)
        notes, self.notes_at = {round((t - start_s) / DT): v for t, v in self.notes_at.items()}, {}
        if len(self.runs) == known:
            return
        reason, got = self.reason if holder == target else "autre joueur", {}
        if reason is None:
            got = {m: replay_ours(self.flight, notes, m) for m in MODES}
            reason = next((f"jamais touchée ({m})" for m in MODES if got[m] is None), None)
        if reason is not None:
            self.left[reason] += 1
            return
        me, server, there = self.flight.receiver, before[passer], men[holder]
        way = (Vec2(server.x, server.y) - me.position).normalized()
        row = [aside(me.position), got[RULE].waited, effective_rating(me, "Vision"), effective_rating(me, "Anticipation"), aside(Vec2(there.x, there.y)),
               min(se.gap(there, m) for m in se.rivals(men, there.team).values())]
        for m in MODES:
            c = got[m]
            moved = c.man.position - me.position - me.velocity * c.seconds
            row += [aside(c.man.position), c.near_m, c.cut, c.seconds, moved.x * way.x + moved.y * way.y]
        self.table.append([round(float(x), 3) for x in (*row, *after_control(got[RULE].man))])


def play(i: int, duration_minutes: float = 28.8) -> dict:
    probe = VenueProbe(i)
    out = se.play(i, duration_minutes, collector=probe)
    return {k: out[k] for k in ("graine", "score", "empreinte")} | {"passes": probe.table, "à part": probe.left}


def part(rows: list[dict], test, base=None) -> np.ndarray:
    """Part des passes de `base` qui passent `test` (moyenne si `test` rend un nombre) : point, puis tirages par matchs, communs à toutes les lectures."""
    tops = []
    for r in rows:
        t = np.array(r["passes"], float).reshape(-1, len(FIELDS))
        t = t if base is None else t[base(t)]
        tops.append((float(np.sum(test(t))), len(t)))
    return sc.lp.ratio(tops, 191)


def col(t: np.ndarray, name: str) -> np.ndarray:
    return t[:, N[name]]


def on_wing(name: str):
    return lambda t: col(t, name) > oc.WIDE_M


served_wide = on_wing("côté au départ")


def tight(name: str):
    return lambda t: col(t, name) <= TIGHT_M


def readings(rows: list[dict]) -> dict[str, np.ndarray]:
    out = {"aile, match": part(rows, on_wing("match, côté"), served_wide), "serrées, match": part(rows, tight("match, adversaire"))}
    for m in MODES:
        out |= {f"aile, {m}": part(rows, on_wing(f"{m}, côté"), served_wide), f"serrées, {m}": part(rows, tight(f"{m}, adversaire")),
                f"coupées, {m}": part(rows, lambda t, m=m: col(t, f"{m}, coupée"))}
    return out


def unreadable(v: dict[str, np.ndarray], seeds: list[int]) -> list[str]:
    out = []
    if seeds != list(SEEDS):
        out.append(f"graines attendues : {SEEDS[0]} à {SEEDS[-1]}")
    if abs(v["aile, match"][0] - WING_KNOWN) > WING_TOL:
        out.append(f"encore sur l'aile dans nos matchs : {v['aile, match'][0]:.4f} (connu {WING_KNOWN})")
    if abs(v["serrées, témoin"][0] / v["serrées, match"][0] - 1.0) > SAME_SHARE:
        out.append(f"témoin loin du match : réceptions serrées {v['serrées, témoin'][0]:.4f} contre {v['serrées, match'][0]:.4f}")
    if v["serrées, L190c"][0] - v["serrées, témoin"][0] < OLD_RISE:
        out.append(f"l'échec du L190c n'est pas retrouvé : {100 * (v['serrées, L190c'][0] - v['serrées, témoin'][0]):+.1f} points de réceptions serrées, au moins + 4 attendus")
    return out


def refused(v: dict[str, np.ndarray]) -> list[str]:
    out = [] if v["aile, règle"][0] >= WING_MIN else [f"B1 : {v['aile, règle'][0]:.4f} encore sur l'aile, {WING_MIN} demandés"]
    for name, label in (("serrées", "B2 : hausse établie des réceptions serrées"), ("coupées", "B3 : hausse établie des ballons à portée d'un adversaire avant lui")):
        if not se.interval(v[f"{name}, règle"] - v[f"{name}, témoin"])[1] <= 0.0:
            out.append(label)
    return out


def judgement(rows: list[dict]) -> str:
    v, count = readings(rows), sum(len(r["passes"]) for r in rows)
    out = [f"{len(rows)} matchs, {count} passes rejouées ; à part : " + ", ".join(f"{k} {sum(r['à part'][k] for r in rows)}" for k in rows[0]["à part"])]
    for name, label in (("aile", "servis sur une aile, encore sur l'aile à la réception"), ("serrées", "adversaire à 3 m ou moins à la réception"), ("coupées", "un adversaire à portée du ballon avant lui")):
        shown = [f"{m} {cp.shown(se.interval(v[f'{name}, {m}']), 4)}" for m in ("match", *MODES) if f"{name}, {m}" in v]
        out.append(f"  {label} : " + " ; ".join(shown) + f" ; règle − témoin {cp.shown(se.interval(v[f'{name}, règle'] - v[f'{name}, témoin']), 4)}")
    wrong, missing = unreadable(v, [r["graine"] for r in rows]), refused(v)
    out += [f"  ILLISIBLE, {w}" for w in wrong] + [f"  REFUS, {m}" for m in missing]
    out.append(f"\n=> VERDICT : {'AUCUNE CONCLUSION' if wrong else 'PAS DE CODE' if missing else 'calcul à blanc tenu'}\n\nSans vote")
    out.append(f"  passes où la règle change le point : {cp.shown(se.interval(part(rows, lambda t: col(t, 'attend'))), 3)}")
    for f in ("durée", "venue"):
        out.append(f"  {f} : " + " ; ".join(f"{m} {cp.shown(se.interval(part(rows, lambda t, m=m: col(t, f'{m}, {f}'))), 2)}" for m in MODES))
    out.append("  après 1,5 s de contrôle, encore sur l'aile (servis sur une aile, règle) : " + " ; ".join(f"{a} {cp.shown(se.interval(part(rows, on_wing(f'après contrôle, {a}'), served_wide)), 3)}" for a in AFTER))
    for note in ("Vision", "Anticipation"):
        for label, low, high in (("sous 60", 0, 60), ("60 à 74", 60, 75), ("75 et plus", 75, 101)):
            def among(t, note=note, low=low, high=high):
                return (col(t, note) >= low) & (col(t, note) < high)
            out.append(f"  {note} {label} : serrées " + " -> ".join(cp.shown(se.interval(part(rows, tight(f"{m}, adversaire"), among)), 3) for m in (TODAY, RULE)))
    return "\n".join(out)


def _match(job: str) -> list[dict]:
    return metrica_match(int(job.split()[1])) if job.startswith("metrica") else skillcorner_match(job)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="commande", required=True)
    for name in ("reel", "puissance", "lire"):
        p = sub.add_parser(name)
        p.add_argument("--json", required=True)
        p.add_argument("--processus", type=int, default=4)
    playing, judging = sub.add_parser("jouer"), sub.add_parser("juger")
    playing.add_argument("matchs", type=int)
    playing.add_argument("--debut", type=int, required=True)
    playing.add_argument("--minutes", type=float, default=28.8)
    playing.add_argument("--json", required=True)
    playing.add_argument("--processus", type=int, default=4)
    judging.add_argument("--json", nargs="+", required=True)
    args = parser.parse_args(argv)
    if args.commande == "juger":
        print(judgement(sorted(se.load(args.json), key=lambda r: r["graine"])))
        return
    if args.commande == "jouer":
        check_series(args.debut, args.matchs)
        with ProcessPoolExecutor(max_workers=args.processus) as pool:
            se.write(list(pool.map(play, range(args.debut, args.debut + args.matchs), [args.minutes] * args.matchs)), args.json)
        return
    if args.commande == "reel":
        start, jobs = time.time(), [*(f"metrica {g}" for g in sr.METRICA_GAMES), *sr.skillcorner_ids()]
        with ProcessPoolExecutor(max_workers=args.processus) as pool:
            se.write([{"match": j, "passes": rows} for j, rows in zip(jobs, pool.map(_match, jobs))], args.json)
        print(f"{(time.time() - start) / 60.0:.1f} min")
        return
    data = {r["match"]: r["passes"] for r in se.load([args.json])}
    print(power(data) if args.commande == "puissance" else report(data))


if __name__ == "__main__":
    main()
