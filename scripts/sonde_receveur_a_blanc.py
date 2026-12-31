r"""Calcul à blanc : si le receveur restait sur sa course au lieu d'aller au ballon le plus tôt possible (V2, ticket
v2-realisme/L190c, étape 1), de combien se rapprocherait-il encore de l'adversaire ? Moteur inchangé, lecture seule.

Mêmes passes que `scripts.sonde_course_receveur` (`L190b`). Chaque passe reçue par le joueur visé est rejouée seule, pas à pas, avec la
loi de course du moteur (`movement.step`) : une fois au point du moteur (`receiving_point`, témoin), une fois à celui de la règle
proposée. Les adversaires suivent la course enregistrée dans le match, puis gardent leur vitesse. Contrat et seuils : fiche du ticket.

Usage :
  uv run python -m scripts.sonde_receveur_a_blanc jouer 36 --debut N --processus 4 --json moteur.json
  uv run python -m scripts.sonde_receveur_a_blanc reel --processus 4 --json reel.json
  uv run python -m scripts.sonde_receveur_a_blanc reunir a.json b.json --json moteur.json
  uv run python -m scripts.sonde_receveur_a_blanc lire --moteur moteur.json --reel reel.json"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import math
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from typing import NamedTuple

import numpy as np

from scripts import sonde_course_receveur as sc
from scripts import sonde_espace_receveur as se
from scripts import suivi_reel as sr
from scripts.graines_validation import check_series
from v2engine import freinage, match
from v2engine.anticipation import ball_track, first_touch, receiving_point
from v2engine.ball_state import BallState
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2, clamp_to_pitch
from v2engine.movement import can_be_at, reachable_speed_mps, step
from v2engine.portee import CONTROL_RADIUS_M, LEG_REACH_M, reach_radius_m

DT = 1.0 / se.FRAMES_PER_S
LONGEST = 80  # pas : au-delà, la passe rejouée est dite « jamais touchée »
CLOSE_M = 3.0
HALF = 0.50
STOP, GO, TIGHT, UNREAD = "pas de code", "code possible", "code possible, serré", "aucun verdict"
SIDES = ("témoin", "règle")
# menace lue par la règle : adversaires relevés dans le match (ils couraient vers l'ancien point) ; les mêmes à la vitesse du départ ; aucun
THREATS = {"règle": "relevée", "élan des adversaires": "tenue", "sans menace": "aucune"}
BOUNDS = tuple(THREATS)[1:]  # sans vote
VARIANTS = ("match", *SIDES, *BOUNDS)
WITNESS = 0.05  # part de l'écart du match dont le témoin peut s'écarter
# par passe rejouée ; les cinq dernières : témoin puis règle
NOTES = ("point avancé par la menace au départ", "aucun point valable au départ", "contact plus tard qu'avec le témoin (s)",
         "règle : adversaires au-delà du relevé", "coupée", "adversaire le plus proche (m)", "vitesse au contact (m/s)")
# contexte d'une passe, lu à son départ (sans vote) : quand le vrai receveur vient-il au ballon ?
SETTING = ("adversaire", "ballon", "sens", "course")
DISTANCES_M = (2.0, 4.0, 6.0, 9.0)  # adversaire le plus proche du receveur
CROSSING_M = 4.0  # au croisement avec la vitesse de la passe
FIRST_S = 0.5  # vitesse de la passe sur ce début de vol : le receveur ne la change pas
FORWARD_DEG, BACK_DEG, STANDING_MPS, MOVE_M = 45.0, 135.0, 1.0, 1.0
MOVES = (lambda v: v > MOVE_M, lambda v: np.abs(v) <= MOVE_M, lambda v: v < -MOVE_M)  # vient, reste, s'éloigne
FEWEST = 100  # passes réelles d'une classe


class Course(NamedTuple):
    """Course du receveur au départ de la passe : sa place et sa vitesse, tenues."""
    place: Vec2
    velocity: Vec2

    def at(self, t_s: float) -> Vec2:
        return self.place + self.velocity * t_s


def staying_point(course: Course, elapsed_s: float, player, ball, rivals, now_s: float = math.inf) -> tuple[Vec2, float] | None:
    """La règle proposée, ballon au sol : parmi les places du ballon que `player` peut toucher, de sa place du moment, avant tout adversaire perçu
    (gardien compris), la plus proche de sa course au même instant ; à écart égal, la plus tôt. Rend la place et l'instant ;
    None : aucune."""
    track, limit = ball_track(ball), math.inf
    for rival in rivals:
        hit = first_touch(rival, ball, track, limit, now_s)
        limit = min(limit, hit[0]) if hit is not None else limit
    best, radius = None, reach_radius_m(player, ball)
    for t, place, _ in track.points:
        if t >= limit:
            break
        if can_be_at(player, place, t, radius):
            cost = course.at(elapsed_s + t).distance_to(place)
            if best is None or cost < best[0] - 1e-9:
                best = (cost, place, t)
    return None if best is None else (clamp_to_pitch(best[1]), best[2])


# --- rejeu d'une passe ------------------------------------------------------------------------------------------------------

def setting(near_m: float, ball: tuple[Vec2, Vec2], seconds: float, passer: se.Man, receiver: se.Man, past: se.Man) -> list[float]:
    """Une passe (`SETTING`) : adversaire le plus proche (m), vitesse du ballon entre ses deux places (m/s), angle de la passe avec
    l'attaque (degrés, du passeur au receveur au départ), course du receveur vers le but adverse (m/s, NaN : presque arrêté)."""
    way = 1.0 if receiver.team == "home" else -1.0
    vx, vy = ((a - b) * se.FRAMES_PER_S / sc.WINDOWS[0] for a, b in ((receiver.x, past.x), (receiver.y, past.y)))
    angle = math.degrees(math.atan2(abs(receiver.y - passer.y), way * (receiver.x - passer.x)))
    return [near_m, round(ball[0].distance_to(ball[1]) / seconds, 2) if seconds > 0.0 else math.nan, round(angle, 1),
            round(way * vx, 2) if math.hypot(vx, vy) >= STANDING_MPS else math.nan]


class Frame(NamedTuple):
    """Un pas du match, vu pour une passe."""
    true: list  # adversaires, gardien compris, à leur vraie place
    seen: list  # les mêmes, là où le receveur les croit
    held: dict[str, dict]  # joueurs à terre, déséquilibrés ou qui viennent de rater leur contrôle (`HELD`)
    readers: frozenset = frozenset()  # adversaires qui ont lu la passe : jambe tendue, pour la coupe seulement


class Flight(NamedTuple):
    """Une passe : le ballon et le receveur juste après son départ, et chaque pas du match qui suit."""
    receiver: object
    position: Vec2
    velocity: Vec2
    start_s: float
    frames: list[Frame]


class Contact(NamedTuple):
    steps: int
    place: Vec2
    speed_mps: float
    cut: bool  # un adversaire a eu le ballon à portée avant lui


HELD = ("offside_out_until", "control_ban_until_s", "unsettled_until_s", "down_until_s")


def moved(men: list, seconds: float) -> list:
    return men if seconds <= 0.0 else [replace(p, position=clamp_to_pitch(p.position + p.velocity * seconds)) for p in men]


def frame_at(flight: Flight, k: int) -> Frame:
    """Le pas `k` de la passe ; au-delà du relevé, chaque adversaire garde sa vitesse."""
    last = flight.frames[min(k, len(flight.frames) - 1)]
    late = (k - len(flight.frames) + 1) * DT
    return last._replace(true=moved(last.true, late), seen=moved(last.seen, late))


def crossed(start: Vec2, end: Vec2, man: Vec2, radius: float) -> bool:
    way, apart = end - start, man - start
    share = min(1.0, max(0.0, (apart.x * way.x + apart.y * way.y) / max(1e-12, way.x ** 2 + way.y ** 2)))
    return (start + way * share).distance_to(man) <= radius


def pace(man, place: Vec2, t_s: float) -> float:
    """Part de sa vitesse qu'il lui faut pour être à `place` quand le ballon y est."""
    return min(1.0, man.position.distance_to(place) / max(t_s, DT) / reachable_speed_mps(man))


def loose_ball(flight: Flight, place: Vec2, velocity: Vec2, frame: Frame) -> BallState:
    return BallState(position=place, velocity=velocity, receiver=flight.receiver.name, landed=True, **frame.held)


def threat_at(flight: Flight, k: int, threat: str) -> list:
    """Adversaires que la règle lit au pas `k` (`THREATS`)."""
    if threat == "aucune":
        return []
    return moved(flight.frames[0].seen, k * DT) if threat == "tenue" else frame_at(flight, k).seen


def replay(flight: Flight, threat: str | None) -> Contact | None:
    """Le receveur seul, pas à pas, jusqu'à toucher le ballon à portée de jambe ; `threat` None : règle actuelle du moteur (témoin).
    Rend None s'il ne le touche jamais."""
    man, place, velocity = flight.receiver, flight.position, flight.velocity
    course, cut = Course(man.position, man.velocity), False
    for k in range(LONGEST):
        frame = frame_at(flight, k)
        ball = loose_ball(flight, place, velocity, frame)
        stay = staying_point(course, k * DT, man, ball, threat_at(flight, k, threat), flight.start_s + k * DT) if threat else None
        target, share = (receiving_point(man, ball), 1.0) if stay is None else (stay[0], pace(man, *stay))
        man = step(man, DT, target, 0.0, share, look_at=place)
        after, following = place + velocity * DT, frame_at(flight, k + 1)
        if crossed(place, after, man.position, LEG_REACH_M):
            return Contact(k + 1, man.position, man.velocity.length(), cut)
        cut = cut or any(crossed(place, after, p.position, LEG_REACH_M if p.name in frame.readers else CONTROL_RADIUS_M) for p in following.true)
        place, velocity = after, freinage.step_velocity(velocity, DT)
        if not (0.0 <= place.x <= PITCH_LENGTH_M and 0.0 <= place.y <= PITCH_WIDTH_M):
            return None
    return None


# --- sonde du moteur --------------------------------------------------------------------------------------------------------

def opponents(flight: Flight, k: int) -> dict[str, se.Man]:
    return {p.name: se.Man(p.team, p.position.x, p.position.y, p.poste == "GK") for p in frame_at(flight, k).true}


class BlankProbe(sc.RunProbe):
    """Les passes du `L190b`, et leur rejeu avec chaque façon d'aller au ballon."""

    def __init__(self, seed: int, keep_cases: bool = False) -> None:
        super().__init__(seed, keep_cases)
        self.flight: Flight | None = None
        self.memory = None
        self.reason: str | None = None  # pourquoi la passe en cours n'est pas rejouée
        self.kept: dict[str, list] = {name: [] for name in VARIANTS}
        self.notes: list[list[float]] = []
        self.untouched = dict.fromkeys(BOUNDS, 0)
        self.settings: list[list[float]] = []  # `SETTING`, une ligne par passe lue
        self.apart = {"autre joueur": 0, "en profondeur ou mésentente": 0, "en l'air": 0} | {f"jamais touchée ({n})": 0 for n in SIDES}

    def install(self):
        restore, inner = super().install(), match._execute

        def execute(ball, holder, action, players, rivals_, goal, keeper, now_s, set_piece, fouls, shots, lost, memory=None, header=None):
            before = self.open
            out = inner(ball, holder, action, players, rivals_, goal, keeper, now_s, set_piece, fouls, shots, lost, memory, header)
            if self.open is not None and self.open is not before:
                self.memory, who = memory, next(p for p in players if p.name == action.target.name)
                self.flight = Flight(who, ball.position, ball.velocity, now_s, [self.look(who.name, players, ball, now_s)])
                aside = ball.through_pass or ball.misread is not None
                self.reason = "en profondeur ou mésentente" if aside else "en l'air" if ball.z > 0.0 or ball.vz != 0.0 else None
            return out
        match._execute = execute

        def undo() -> None:
            match._execute = inner
            restore()
        return undo

    def look(self, receiver: str, players, ball, now_s: float) -> Frame:
        me = next(p for p in players if p.name == receiver)
        foes = [replace(p) for p in players if p.team != me.team]
        seen = foes if self.memory is None else [replace(p) for p in self.memory.perceived_opponents(me, foes, now_s)]
        return Frame(foes, seen, {name: dict(getattr(ball, name)) for name in HELD}, frozenset(ball.readers))

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        if self.open is not None and now_s > self.open[3] + 1e-9:
            self.flight.frames.append(self.look(self.flight.receiver.name, players, ball, now_s))
        super().__call__(now_s, players, ball, scoring_team)

    def settle(self, holder, men, now_s) -> None:
        passer, target, before, start_s = self.open
        known = len(self.runs)
        super().settle(holder, men, now_s)
        if len(self.runs) == known:
            return
        photos = {round((start_s - t) * se.FRAMES_PER_S): m for t, m in self.past}
        rows, reason, contacts = dict.fromkeys(VARIANTS, self.runs[-1]), self.reason if holder == target else "autre joueur", {}
        if reason is None:
            contacts = {name: replay(self.flight, THREATS.get(name)) for name in SIDES}
            reason = next((f"jamais touchée ({n})" for n in SIDES if contacts[n] is None), None)
        if reason is None:
            past, foes = {w: photos.get(w, {}) for w in sc.WINDOWS}, {n: opponents(self.flight, c.steps) for n, c in contacts.items()}
            for name, c in contacts.items():
                after = foes[name] | {holder: before[holder]._replace(x=c.place.x, y=c.place.y)}
                rows[name] = sc.run(passer, holder, past, before, after, c.steps * DT)
            self.notes.append(self.note(contacts, foes))
            for name in BOUNDS:
                c = replay(self.flight, THREATS[name])
                after = opponents(self.flight, c.steps) | {holder: before[holder]._replace(x=c.place.x, y=c.place.y)} if c else None
                self.untouched[name] += c is None  # rangée alors comme avec la règle
                rows[name] = sc.run(passer, holder, past, before, after, c.steps * DT) if c else rows["règle"]
        else:
            self.apart[reason] += 1
        first_s = min(FIRST_S, round(now_s - start_s, 1))
        self.settings.append(setting(self.rows[-1][se.C["d0"]], (self.flight.position, self.ball_after(first_s)), first_s,
                                     before[passer], before[holder], photos[sc.WINDOWS[0]][holder]))
        for name in VARIANTS:
            self.kept[name].append(rows[name])

    def ball_after(self, seconds: float) -> Vec2:
        """Place du ballon laissé libre, `seconds` après le départ."""
        place, velocity = self.flight.position, self.flight.velocity
        for _ in range(round(seconds / DT)):
            place, velocity = place + velocity * DT, freinage.step_velocity(velocity, DT)
        return place

    def note(self, contacts: dict[str, Contact], foes: dict[str, dict[str, se.Man]]) -> list[float]:
        f, frame = self.flight, self.flight.frames[0]
        course, ball = Course(f.receiver.position, f.receiver.velocity), loose_ball(f, f.position, f.velocity, frame)
        free, aware = (staying_point(course, 0.0, f.receiver, ball, men, f.start_s) for men in ([], frame.seen))
        witness, rule = (contacts[n] for n in SIDES)
        near = [min(math.hypot(m.x - contacts[n].place.x, m.y - contacts[n].place.y) for m in foes[n].values() if not m.keeper) for n in SIDES]
        return [round(float(v), 3) for v in (aware is not None and free is not None and aware[1] < free[1] - 1e-9, aware is None, (rule.steps - witness.steps) * DT,
                                             rule.steps > len(f.frames) - 1, witness.cut, rule.cut, *near, witness.speed_mps, rule.speed_mps)]


def play(i: int, duration_minutes: float = 26.4, watch=None) -> dict:
    probe = BlankProbe(i)
    out = se.play(i, duration_minutes, watch=watch, collector=probe)
    return {k: v for k, v in out.items() if k in ("graine", "affiche", "score", "empreinte", "comptes")} | {
        "passes": probe.kept, "notes": probe.notes, "contexte": probe.settings, "à part": probe.apart, "bornes jamais touchées": probe.untouched, "sans course": probe.unread}


# --- suivi réel ---------------------------------------------------------------------------------------------------------------

def real_match(match_id: str) -> dict:
    """Les passes réelles du `L190b`, avec leur contexte ; ballon invisible au départ ou après : vitesse inconnue."""
    cases = se.real_match(match_id, keep_cases=True)["cas"]
    wanted = {k for start, stop, *_ in cases for k in (start, stop, start + round(FIRST_S / DT), *(start - w for w in sc.WINDOWS))}
    frames = {f.number: f for f in sr.read_skillcorner(match_id) if f.number in wanted}
    photos = {k: {p.id: se.Man(p.team, p.x, p.y, p.role == "GK", p.detected) for p in f.players} for k, f in frames.items()}
    rows, settings = [], []
    for start, stop, passer, who, facts in cases:
        row = sc.run(passer, who, {w: photos.get(start - w, {}) for w in sc.WINDOWS}, photos.get(start, {}), photos.get(stop, {}), (stop - start) / se.FRAMES_PER_S)
        if row is None:
            continue
        then = min(stop, start + round(FIRST_S / DT))
        balls = [frames[k].ball if k in frames else None for k in (start, then)]
        seen = all(b is not None for b in balls)
        spots = tuple(Vec2(*b) for b in balls) if seen else (Vec2(0.0, 0.0),) * 2
        rows.append(row)
        settings.append(setting(facts[se.C["d0"]], spots, (then - start) * DT if seen else 0.0, photos[start][passer], photos[start][who], photos[start - sc.WINDOWS[0]][who]))
    return {"match": match_id, "passes": {"base": rows}, "contexte": settings}


# --- lecture ------------------------------------------------------------------------------------------------------------------

def closing_gap(ours: list[np.ndarray], real: list[np.ndarray]) -> tuple[np.ndarray, float]:
    """Écart réel − moteur du rapprochement dû au receveur, à passe égale (celui du `L190b`) : point puis tirages, couverture."""
    def closer(t):
        return t[:, [sc.C["rapprochement"]]]
    g, covered = se.balanced(se.sums(ours, sc.by_pass, closer), se.sums(real, sc.by_pass, closer))
    return g[:, 0], covered


def verdict(cut: tuple[float, float, float], covered: float, drift: float = 0.0) -> str:
    """`cut` : baisse prévue de l'écart, du témoin à la règle ; `drift` : ce dont le témoin s'écarte du match, en part de l'écart."""
    if covered < sc.COVERED or not all(map(math.isfinite, (*cut, drift))) or abs(drift) > WITNESS:
        return UNREAD
    return STOP if cut[2] < HALF else GO if cut[1] >= HALF else TIGHT


def robust(first: str, others: list[str]) -> str:
    """Le vote tient-il avec les lectures sans vote ? Le seuil ne bouge pas : c'est dit au propriétaire."""
    if first == UNREAD:
        return ""
    return "" if all((v == STOP) == (first == STOP) for v in others) else " ; non robuste au rejeu"


def same_flight(rule: list[np.ndarray], witness: list[np.ndarray]) -> list[np.ndarray]:
    """Les passes de la règle, rangées avec la durée de vol du témoin."""
    out = [t.copy() for t in rule]
    for t, w in zip(out, witness):
        t[:, sc.C["durée"]] = w[:, sc.C["durée"]]
    return out


def correction(t: np.ndarray) -> np.ndarray:
    return t[:, sc.C["vers le passeur"]] - t[:, sc.C["élan vers le passeur"]]


def classes(settings: np.ndarray, thirds: np.ndarray, slow: tuple[float, float]) -> dict[str, dict[str, np.ndarray]]:
    """Lecture -> classe -> passes qui en sont ; `slow` : bornes des trois tiers de vitesse des passes réelles."""
    near, ball, angle, course = settings.T
    bounds = (0.0, *DISTANCES_M, math.inf)
    pace_of = {"lente": ball < slow[0], "moyenne": (ball >= slow[0]) & (ball < slow[1]), "rapide": ball >= slow[1]}
    beside = {f"adversaire à moins de {CROSSING_M:.0f} m": near < CROSSING_M, f"à {CROSSING_M:.0f} m ou plus": near >= CROSSING_M}
    return {
        "Adversaire le plus proche": {f"{a:.0f} à {b:.0f} m" if b < math.inf else f"{a:.0f} m et plus": (near >= a) & (near < b) for a, b in zip(bounds, bounds[1:])},
        f"Vitesse de la passe (bornes {slow[0]:.1f} et {slow[1]:.1f} m/s)": pace_of,
        "Sens de la passe": {"vers l'avant": angle < FORWARD_DEG, "de côté": (angle >= FORWARD_DEG) & (angle <= BACK_DEG), "en retrait": angle > BACK_DEG},
        "Course au départ": {"vers le but adverse": course >= 0.0, "vers son but": course < 0.0, "presque arrêté": np.isnan(course)},
        "Tiers du terrain": {f"tiers {k + 1}": thirds == k for k in range(se.THIRDS)},
        "Adversaire et vitesse": {f"{d}, passe {v}": w & x for d, w in beside.items() for v, x in pace_of.items()}}


def standard(tables: list[np.ndarray], values: list[np.ndarray], picks: list[np.ndarray], weights: np.ndarray) -> tuple[float, float, float]:
    """Moyenne d'une classe à distance passeur-receveur égale (`weights` : part de chaque longueur), intervalle par matchs."""
    size = len(weights)
    s = np.array([[np.bincount(k[p], x, size) for x in (np.ones(p.sum()), v[p])] for t, v, p in zip(tables, values, picks)
                  for k in [np.searchsorted(se.LENGTHS_M, t[:, sc.C["écart"]], side="right")]])
    rng = np.random.default_rng(190)

    def average(total: np.ndarray) -> float:
        there = (total[0] > 0) & (weights > 0)
        return float((total[1][there] / total[0][there] * weights[there]).sum() / weights[there].sum()) if there.any() else math.nan
    return se.interval(np.array([average(s.sum(0)), *(average(s[rng.integers(0, len(s), len(s))].sum(0)) for _ in range(se.DRAWS))]))


def context(ours: list[dict], real: list[dict]) -> list[str]:
    """Correction vers le passeur (m) et parts « vient / reste / s'éloigne » (à `MOVE_M` près), par classe, à distance
    passeur-receveur égale."""
    sides = {"réel": (real, "base"), "match": (ours, "match"), "règle": (ours, "règle")}
    tables = {n: sc.variant(m, k) for n, (m, k) in sides.items()}
    settings = {n: [np.array(x["contexte"], float).reshape(-1, len(SETTING)) for x in m] for n, (m, _) in sides.items()}
    slow = tuple(float(q) for q in np.nanpercentile(np.concatenate(settings["réel"])[:, 1], (100 / 3, 200 / 3)))
    everyone = np.concatenate(tables["réel"])[:, sc.C["écart"]]
    weights = np.bincount(np.searchsorted(se.LENGTHS_M, everyone, side="right"), minlength=len(se.LENGTHS_M) + 1) / len(everyone)
    found = {n: [classes(x, t[:, sc.C["tiers"]], slow) for x, t in zip(settings[n], tables[n])] for n in sides}
    out = [f"\nQuand le receveur vient-il au ballon ? Correction vers le passeur (m), à distance passeur-receveur égale ; puis part qui vient de plus de {MOVE_M:.0f} m, reste, s'éloigne"]
    for reading, groups in found["réel"][0].items():
        out.append(f"  {reading}")
        for group in groups:
            parts = []
            for n in sides:
                picks = [c[reading][group] for c in found[n]]
                moves = [correction(t) for t in tables[n]]
                count = sum(int(p.sum()) for p in picks)
                if count < FEWEST:
                    parts.append(f"{n} trop peu ({count})")
                    continue
                shares = [100.0 * standard(tables[n], [np.asarray(test(v), float) for v in moves], picks, weights)[0] for test in MOVES]
                parts.append(f"{n} {sc.shown(standard(tables[n], moves, picks, weights))}, " + " / ".join(f"{x:.0f}" for x in shares) + f" % ({count})")
            out.append(f"    {group:42} " + " ; ".join(parts))
    return out


def report(ours: list[dict], real: list[dict]) -> str:
    tables, r = {name: sc.variant(ours, name) for name in VARIANTS}, sc.variant(real, "base")
    gaps = {name: closing_gap(t, r) for name, t in tables.items()}
    cut = se.interval(1.0 - gaps["règle"][0] / gaps["témoin"][0])
    covered = min(c for _, c in gaps.values())
    apart = {k: sum(m["à part"][k] for m in ours) for k in ours[0]["à part"]}
    n = sum(map(len, tables["match"]))
    out = [f"{len(ours)} matchs du moteur, {len(real)} réels ; {n} et {sum(map(len, r))} passes, dont {n - sum(apart.values())} rejouées ; gardées telles quelles : "
           + ", ".join(f"{k} {v}" for k, v in apart.items()),
           "Écart = réel − moteur du rapprochement dû au receveur, en mètres, à passe égale"]
    out += [f"  {name:8} {sc.shown(se.interval(g))} ; couverture {c:.2f}" for name, (g, c) in gaps.items()]
    drift, base = float(gaps["témoin"][0][0] / gaps["match"][0][0] - 1.0), gaps["témoin"][0]
    fixed, _ = closing_gap(same_flight(tables["règle"], tables["témoin"]), r)
    others = {"passes rangées avec la durée de vol du témoin": se.interval(1.0 - fixed / base),
              "menace : adversaires à la vitesse du départ": se.interval(1.0 - gaps["élan des adversaires"][0] / base)}
    found = verdict(cut, covered, drift)
    out += [f"  témoin contre match : {drift:+.1%} de l'écart (limite {WITNESS:.0%})", f"  baisse prévue de l'écart, du témoin à la règle : {sc.shown(cut, False)}",
            f"  => VERDICT : {found}{robust(found, [verdict(c, covered, drift) for c in others.values()])}", "\nSans vote"]
    others["aucune menace lue (plafond de la règle)"] = se.interval(1.0 - gaps["sans menace"][0] / base)
    out += [f"  baisse, {label} : {sc.shown(c, False)}" for label, c in others.items()]
    out.append("  jamais touchées, rangées comme avec la règle : " + ", ".join(f"{k} {sum(m['bornes jamais touchées'][k] for m in ours)}" for k in BOUNDS))
    for label, value in (("rapprochement (m)", lambda t: t[:, sc.C["rapprochement"]]), ("vers le passeur (m)", lambda t: t[:, sc.C["vers le passeur"]]),
                         ("dont correction (m)", correction), ("durée du vol (s)", lambda t: t[:, sc.C["durée"]])):
        out.append(f"  {label:42} " + " ; ".join(f"{name} {sc.shown(se.mean(t, value))}" for name, t in (tables | {"réel": r}).items()))
    notes = [np.array(m["notes"], float).reshape(-1, len(NOTES) + 3) for m in ours]
    for k, label in enumerate(NOTES[:4]):
        out.append(f"  {label:42} {sc.shown(se.mean(notes, lambda t, k=k: t[:, k]))}")
    pairs = [(label, 4 + 2 * k, None) for k, label in enumerate(NOTES[4:])] + [(f"adversaire à {CLOSE_M:.0f} m ou moins", 6, CLOSE_M)]
    for label, k, limit in pairs:
        out.append(f"  {label:42} " + " ; ".join(f"{name} " + sc.shown(se.mean(notes, lambda t, j=k + j, q=limit: t[:, j] if q is None else t[:, j] <= q))
                                                for j, name in enumerate(SIDES)))
    out += context(ours, real)
    out.append("\nDispersion du déplacement vers le passeur (m)")
    for name, t in (tables | {"réel": r}).items():
        out.append(f"  {name:8} " + " ; ".join(f"{q} % {v:+.2f}" for q, v in zip((10, 25, 50, 75, 90), np.percentile(np.concatenate(t)[:, sc.C["vers le passeur"]], (10, 25, 50, 75, 90)))))
    return "\n".join(out)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="commande", required=True)
    run = commands.add_parser("jouer")
    run.add_argument("matchs", type=int)
    run.add_argument("--debut", type=int, required=True)
    run.add_argument("--processus", type=int, default=4)
    run.add_argument("--json", required=True)
    run.add_argument("--minutes", type=float, default=26.4)
    truth = commands.add_parser("reel")
    truth.add_argument("--processus", type=int, default=4)
    truth.add_argument("--json", required=True)
    join = commands.add_parser("reunir")
    join.add_argument("fichiers", nargs="+")
    join.add_argument("--json", required=True)
    read = commands.add_parser("lire")
    read.add_argument("--moteur", nargs="+", required=True)
    read.add_argument("--reel", nargs="+", required=True)
    args = parser.parse_args(argv)
    if args.commande == "jouer":
        check_series(args.debut, args.matchs)
        start = time.time()
        with ProcessPoolExecutor(max_workers=args.processus) as pool:
            se.write(list(pool.map(play, range(args.debut, args.debut + args.matchs), [args.minutes] * args.matchs)), args.json)
        print(f"{args.matchs} matchs, {(time.time() - start) / 60.0:.1f} min")
    elif args.commande == "reel":
        with ProcessPoolExecutor(max_workers=args.processus) as pool:
            se.write(list(pool.map(real_match, sr.skillcorner_ids())), args.json)
        print("suivi réel lu")
    elif args.commande == "reunir":
        matches = sorted(se.load(args.fichiers), key=lambda m: m["graine"])
        se.write(matches, args.json)
        print(f"{len(matches)} matchs réunis")
    else:
        print(report(se.load(args.moteur), se.load(args.reel)))


if __name__ == "__main__":
    main()
