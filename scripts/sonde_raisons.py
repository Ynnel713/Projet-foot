r"""Défenseur reculé : a-t-il une raison de football de l'être ? (V2, ticket v2-realisme/L202)

Lecture seule, sans tirage, moteur inchangé. Mêmes instants que `scripts.sonde_marqueur` (0,5 s, ballon tenu par un joueur
de champ adverse, coups de pied arrêtés exclus, quatre défenseurs de métier au moins, tous vus). Les raisons se lisent sur
les positions et les vitesses seules, au moteur comme au réel. Une seule définition décide : l'étroite, plus l'attaquant qui
est derrière la ligne ; les versions étroite et large sont rapportées. Le rôle du moteur explique, il ne décide pas. Règles :
fiche du ticket. Tous les seuils sont des réglages d'instrument.

Usage :
  moteur : uv run python -m scripts.sonde_raisons jouer 36 --debut 72 --processus 4 --json moteur.json
  réel : uv run python -m scripts.sonde_raisons reel --processus 4 --json reel.json
  réel, contrôle du lecteur seul : uv run python -m scripts.sonde_raisons valider reel.json
  lecture : uv run python -m scripts.sonde_raisons lire moteur.json [autre.json ...] --reel reel.json
  à blanc : uv run python -m scripts.sonde_raisons lire moteur.json --a-blanc
  étape 1, avant toute série : uv run python -m scripts.sonde_raisons atteindre pilote.json"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import csv
import json
import math
import statistics
import sys
import time
from collections import Counter, deque
from concurrent.futures import ProcessPoolExecutor
from functools import partial

import numpy as np

from scripts import rapport_defensif as rd
from scripts import sonde_derniere_ligne as dl
from scripts import sonde_marqueur as sm
from scripts import suivi_reel as sr
from scripts.graines_validation import check_series
from scripts.sonde_alignement_ligne import kept_onside
from scripts.sonde_ligne_reelle import interval
from v2engine.defense import DANGER_M, own_goal

BALL, RUN, HOLDER, COVERS, UNFORMED, STANDING = REASONS = (
    "ballon à hauteur de la ligne", "course à suivre", "il tient le porteur", "il couvre un partenaire sorti",
    "ligne pas reformée", "attaquant derrière la ligne")
BIT = {name: 1 << i for i, name in enumerate(REASONS)}
UNKNOWN = 1 << len(REASONS)  # aucun historique d'une seconde pour une course possible
DECIDES, NARROW, WIDE = VERSIONS = "qui décide", "étroite", "large"
RUN_MPS = {DECIDES: 4.2, NARROW: 4.2, WIDE: 2.0}
HOLDER_M = {DECIDES: 3.0, NARROW: 3.0, WIDE: 5.0}
AFTER_LOSS_S = {DECIDES: 5.0, NARROW: 5.0, WIDE: rd.AFTER_LOSS_S}
COVER_SIDE_M, PAIR_M, AROUND_M = 5.0, sm.WIDTH_M, sm.AROUND_M
LOOKBACK_S, SPEED_S, SAME_S = (0.0, 0.5, 1.0), 1.0, 0.06  # raison vraie à l'instant lu ou dans la seconde qui précède
QUANTILES = np.linspace(0.0, 1.0, 21)
GAIN_M, GAIN_LOW_M, PASSES = 0.80, 0.64, 0.031  # règles (DEC-330)
REAL_LAG_M = 1.67  # retard réel moyen du plus reculé, ballon à 25-40 m (`L54b1`), déjà connu
MIN_CASES, MIN_MATCHES, DRAWS = 30, 5, 1000
RANKS, MAX_BACKS = 4, 7
GOAL_SIDE, FOLLOWER = "marquer, côté but", "marquer, pressing"
GROUPS = ("se replacer", "couvrir, compenser, zone de surface", FOLLOWER, GOAL_SIDE, "autre")
_GROUP = {**{r: 0 for r in dl.RUNNING}, "couvrir": 1, "compenser": 1, "zone de surface": 1, FOLLOWER: 2, GOAL_SIDE: 3}


# --- Raisons ------------------------------------------------------------------------------------------------------------


def reasons(men: list, attackers: list, ball: tuple[float, float] | None, past: dict[str, float] | None, since_loss: float | None,
            version: str, holder: str | None = None) -> tuple[dict[str, int], list[str]]:
    """({défenseur de métier: raisons vraies à cet instant, en bits}, attaquants dont la course compte). `past` : profondeur
    de chaque attaquant vu une seconde plus tôt ; None : pas d'historique ; `holder` : porteur, écarté des couples (attaquant sans ballon). Aucune raison ne lit un rôle."""
    backs = [m for m in men if m.back]
    if len(backs) < 4:
        return {}, []
    middle = statistics.median(b.depth for b in backs)
    near = [a for a in attackers if a.seen and a.key != holder and abs(a.depth - middle) <= AROUND_M]
    width = sorted(backs, key=lambda b: b.side)
    out, runners = {}, []
    for i, m in enumerate(width):
        line, bits = statistics.median(b.depth for b in backs if b is not m), 0
        if ball is not None:
            away = math.hypot(m.depth - ball[0], m.side - ball[1])
            bits |= BIT[BALL] * (ball[0] <= line) | BIT[HOLDER] * (away <= HOLDER_M[version])
            mates = width[max(0, i - 1):i] + width[i + 1:i + 2] if version != WIDE else \
                [o for o in men if o is not m and abs(o.side - m.side) <= COVER_SIDE_M]
            bits |= BIT[COVERS] * any(o.depth > m.depth and math.hypot(o.depth - ball[0], o.side - ball[1]) <= HOLDER_M[version]
                                      for o in mates)
        bits |= BIT[UNFORMED] * (since_loss is not None and since_loss <= AFTER_LOSS_S[version])
        a = min(near, key=lambda a: abs(a.side - m.side), default=None)
        if a is not None and abs(a.side - m.side) <= PAIR_M and min(backs, key=lambda b: abs(b.side - a.side)) is m:
            speed = None if past is None or a.key not in past else (past[a.key] - a.depth) / SPEED_S
            if speed is not None and speed >= RUN_MPS[version] and a.depth - speed * 1.0 <= line:
                bits |= BIT[RUN]
                runners.append(a.key)
            if version != NARROW and a.depth < line:
                bits |= BIT[STANDING]
            elif speed is None:
                bits |= UNKNOWN
        out[m.key] = bits
    return out, runners


def state(bits: int) -> int:
    """1 : une raison ; 0 : aucune ; -1 : inconnu (aucune raison vue, mais une course possible sans historique)."""
    return 1 if bits & (UNKNOWN - 1) else -1 if bits & UNKNOWN else 0


class Memory:
    """Positions de toutes les images des deux dernières secondes, ballon en vol compris, et dernier instant où chaque
    équipe a tenu le ballon."""

    def __init__(self) -> None:
        self.frames: deque = deque()
        self.held: dict[str, float] = {}

    def reset(self) -> None:
        self.frames.clear()
        self.held.clear()

    def feed(self, t: float, holder_team: str | None, view) -> None:
        """`view(équipe)` : (défenseurs, attaquants, ballon, porteur) vus du but que cette équipe défend."""
        if self.frames and not 0.0 < t - self.frames[-1][0] <= 0.5:
            self.frames.clear()
        if holder_team is not None:
            self.held[holder_team] = t
        self.frames.append((t, view))
        while t - self.frames[0][0] > LOOKBACK_S[-1] + SPEED_S + SAME_S:
            self.frames.popleft()

    def _at(self, t: float):
        return next((f for f in reversed(self.frames) if abs(f[0] - t) <= SAME_S), None)

    def read(self, team: str) -> tuple[dict[str, dict[str, int]], dict[str, list[str]]]:
        """({version: {défenseur: bits}}, {version: attaquants en course à cet instant}) pour `team`, qui défend."""
        now = self.frames[-1][0]
        bits, running = {v: Counter() for v in VERSIONS}, {}
        lost = self.held.get(team)
        for back in LOOKBACK_S:
            frame, before = self._at(now - back), self._at(now - back - SPEED_S)
            if frame is None:
                for found in bits.values():
                    for k in found:
                        found[k] |= UNKNOWN
                continue
            men, attackers, ball, holder = frame[1](team)
            past = None if before is None else {a.key: a.depth for a in before[1](team)[1] if a.seen}
            for version, found in bits.items():
                here, runners = reasons(men, attackers, ball, past, None if lost is None else frame[0] - lost, version, holder)
                for k, b in here.items():
                    found[k] |= b
                if back == 0.0:
                    running[version] = runners
        return {v: dict(b) for v, b in bits.items()}, running


# --- Relevé -------------------------------------------------------------------------------------------------------------


class ReasonReader(sm.MarkerReader):
    """Un instant : [t, séquence, ballon (profondeur, côté), défenseurs de métier [id, profondeur, côté, rôle, raisons
    qui décident, étroites, larges], autres défenseurs (profondeur), attaquants (profondeur), en course étroite, en course large]."""

    def __init__(self, split=None, marks=None, role=None) -> None:
        super().__init__(split, marks)
        self.role = role  # au moteur : rôle d'un défenseur à l'instant d'une passe
        self.memory = Memory()
        self.instants: list[list] = []
        self.passes: list[list] = []

    def _record(self, team: str, ball, defenders, others, roles: dict[int, str]) -> list | None:
        backs = [d for d in defenders if d.back]
        if len(backs) < 4 or not all(b.seen for b in backs) or not self.memory.frames:
            return None
        bits, running = self.memory.read(team)
        return [round(self.memory.frames[-1][0], 2), self.sequence, round(ball[0], 2), round(ball[1], 2),
                [[self._id(b.key), round(b.depth, 2), round(b.side, 2), roles.get(self._id(b.key), ""),
                  *(bits[v].get(b.key, UNKNOWN) for v in VERSIONS)] for b in backs],
                [round(d.depth, 2) for d in defenders if not d.back], [round(a.depth, 2) for a in others],
                [self._id(k) for k in running[NARROW]], [self._id(k) for k in running[WIDE]]]

    def _instant(self, ball, defenders, others) -> None:
        before = len(self.frames)
        super()._instant(ball, defenders, others)
        if len(self.frames) == before or ball[0] <= rd.BANDS[0][0]:
            return
        where = {a[0]: math.hypot(a[1], a[2]) for a in self.frames[-1][6]}
        roles = {m[0]: (GOAL_SIDE if sm.near_goal(m, where) else FOLLOWER) if m[5] == sm.MARK else m[5] for m in self.frames[-1][5]}
        row = self._record(rd._other(self.team), ball, defenders, others, roles)
        if row is not None:
            self.instants.append(row)

    def on_pass(self, passer_depth, defenders, others) -> None:
        super().on_pass(passer_depth, defenders, others)
        if len(defenders) < 8 or not all(m.seen for m in (*defenders, *others)) or not self.memory.frames:
            return
        team = self.defending
        ball = self.memory.frames[-1][1](team)[2]
        roles, where = {}, {a.key: math.hypot(a.depth, a.side) for a in others}
        if self.role:
            marks = self.marks()
            roles = {self._id(d.key): (GOAL_SIDE if where.get(marks.get(d.key), math.inf) <= DANGER_M else FOLLOWER) if self.role(d.key) == sm.MARK
                     else self.role(d.key) for d in defenders if d.back}
        self.passes.append(self._record(team, (passer_depth, ball[1] if ball else 0.0), defenders, others, roles) or
                           [0.0, -1, round(passer_depth, 2), 0.0, [], [round(d.depth, 2) for d in defenders], [round(a.depth, 2) for a in others], [], []])

    defending: str | None = None  # équipe qui défend au moment de la passe

    def result(self, half_width: float) -> dict:
        out = super().result(half_width)
        out.pop("images")
        return {**out, "instants": self.instants, "passes": self.passes, "joueurs": dict(self.ids)}


class ReasonProbe(sm.MarkerProbe):
    def __init__(self) -> None:
        super().__init__()
        marks = self.reader.marks
        self.reader = ReasonReader(self.split, marks, lambda name: dl.LABELS.get(self.intent[name][0], "autre"))

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        if ball.restart is not None or ball.set_piece is not None or scoring_team is not None:
            self.reader.memory.frames.clear()
        else:
            holder = next((p.team for p in players if p.name == ball.holder), None) if ball.holder else None
            placed = [(p.name, p.team, p.position.x, p.position.y, p.poste in rd.BACKS) for p in players if p.poste != "GK"]
            self.reader.memory.feed(now_s, holder, partial(_engine_view, placed, (ball.position.x, ball.position.y), ball.holder))
        super().__call__(now_s, players, ball, scoring_team)

    def launch(self, real):
        inner = super().launch(real)

        def wrapped(passer, *args, **kwargs):
            self.reader.defending = rd._other(passer.team)
            return inner(passer, *args, **kwargs)
        return wrapped


def _engine_view(placed: list, ball: tuple[float, float], holder: str | None, team: str) -> tuple[list, list, tuple[float, float], str | None]:
    goal = own_goal(team)
    men = {True: [], False: []}
    for name, side, x, y, back in placed:
        men[side == team].append(rd.Man(name, abs(x - goal.x), y - goal.y, back))
    return men[True], men[False], (abs(ball[0] - goal.x), ball[1] - goal.y), holder


def play(i: int, duration_minutes: float = 90.0) -> dict:
    kept, sm.MarkerProbe = sm.MarkerProbe, ReasonProbe
    try:
        return sm.play(i, duration_minutes)
    finally:
        sm.MarkerProbe = kept


def _real_view(frame, length: float, width: float, team: str) -> tuple[list, list, tuple[float, float] | None, str | None]:
    keepers = {p.id for p in frame.players if p.role == "GK"}
    ball = None if frame.ball is None else (frame.ball[0] if team == sr.HOME else length - frame.ball[0], frame.ball[1] - width / 2.0)
    return *rd.real_view(frame, team, length, width, keepers), ball, frame.holder or None


def _behind_runs(match_id: str, numbers: list[int], times: dict[int, float]) -> list[list]:
    """Courses dans le dos annotées par SkillCorner : [joueur, période, début, fin]."""
    path = sr.DATA_DIR / "skillcorner" / match_id / f"{match_id}_dynamic_events.csv"
    with path.open(encoding="utf-8", newline="") as stream:
        return [[r["player_id"], int(r["period"]), times[int(r["frame_start"])], times[int(r["frame_end"])], r["speed_avg_band"]]
                for r in csv.DictReader(stream) if r["event_type"] == "off_ball_run" and r["event_subtype"] == "behind"
                and int(r["frame_start"]) in times and int(r["frame_end"]) in times]


def skillcorner(match_id: str) -> dict:
    """Les images passent dans la mémoire des positions avant le relevé ; temps rendu continu entre les périodes."""
    reader, pitch, read = ReasonReader(), sr.skillcorner_match(match_id), sr.read_skillcorner
    numbers, passes = rd._skillcorner_passes(match_id)
    stamps: dict[int, float] = {}
    spans: list[tuple[int, int]] = []  # (période, nombre d'instants relevés avant elle)

    def watched(name, *args):
        period = None
        for number, frame in zip(numbers, read(name, *args), strict=True):
            if frame.period != period:
                period = frame.period
                reader.memory.reset()
                spans.append((period, len(reader.instants)))
            stamps[number] = frame.time_s
            holder = next((p.team for p in frame.players if p.id == frame.holder), None) if frame.holder else None
            reader.memory.feed(frame.time_s, holder, partial(_real_view, frame, pitch.length_m, pitch.width_m))
            passer = next((p.team for p in frame.players if p.id == passes.get(number)), None)
            reader.defending = rd._other(passer) if passer else None
            yield frame
    sr.read_skillcorner = watched
    try:
        out = rd.skillcorner(match_id, reader)
    finally:
        sr.read_skillcorner = read
    runs = [[out["joueurs"].get(p, -1), n, a, b, speed] for p, n, a, b, speed in _behind_runs(match_id, numbers, stamps)]
    return {**out, "courses": runs, "périodes": spans}


# --- Lecture ------------------------------------------------------------------------------------------------------------


class Table:
    """Instants (ou passes) d'un groupe de matchs, en tableaux : une ligne par instant, une colonne par défenseur de métier."""

    def __init__(self, rows: list[dict], field: str, version: str) -> None:
        flat = [(i, f) for i, r in enumerate(rows) for f in r[field]]
        n = len(flat)
        self.match = np.array([i for i, _ in flat], dtype=int)
        self.sequence = np.array([f[1] for _, f in flat])
        self.time = np.array([f[0] for _, f in flat])
        self.ball = np.array([f[2] for _, f in flat], dtype=float)
        self.zone = np.where(self.ball <= rd.BANDS[0][0], -1, np.where(self.ball <= rd.BANDS[1][0], 0, np.where(self.ball <= rd.BANDS[2][0], 1, -1)))
        self.depth = np.full((n, MAX_BACKS), np.nan)
        self.ids, self.group, self.bits = (np.full((n, MAX_BACKS), v) for v in (-1, len(GROUPS) - 1, 0))
        for j, (_, f) in enumerate(flat):
            for k, m in enumerate(sorted(f[4], key=lambda m: m[1])[:MAX_BACKS]):
                self.depth[j, k], self.ids[j, k] = m[1], m[0]
                self.group[j, k], self.bits[j, k] = _GROUP.get(m[3], len(GROUPS) - 1), m[4 + VERSIONS.index(version)]
        self.flat = [f for _, f in flat]
        self.count = np.isfinite(self.depth).sum(axis=1)
        lane = np.array([abs(f[3]) > rd.WIDE_EDGE_M for _, f in flat], dtype=int)
        self.line = np.full_like(self.depth, np.nan)  # médiane des autres
        for k in range(MAX_BACKS):
            others = np.delete(self.depth, k, axis=1)
            has = np.isfinite(self.depth[:, k])
            self.line[has, k] = np.nanmedian(others[has], axis=1)
        self.late = self.line - self.depth  # positif : derrière la ligne des autres
        reason = (self.bits & (UNKNOWN - 1)) > 0
        self.state = np.where(reason, 1, np.where(self.bits & UNKNOWN, -1, 0))
        rank = np.broadcast_to(np.arange(MAX_BACKS), self.depth.shape)
        idle = (self.state == 0) & (self.late > 0.0) & (self.zone >= 0)[:, None] & (rank < RANKS)
        cell = (self.zone * 4 + lane * 2 + (self.count > 4))[:, None] * RANKS + rank
        self.cell = np.where(idle, cell, -1)

    def lag(self, depth: np.ndarray) -> np.ndarray:
        """Médiane moins le plus reculé."""
        s = np.sort(depth, axis=1)  # les absents (nan) finissent à droite
        n, i = self.count, np.arange(len(s))
        return (s[i, (n - 1) // 2] + s[i, n // 2]) / 2.0 - s[:, 0]


N_CELLS = 2 * 4 * RANKS


def _targets(real: Table, v: np.ndarray) -> np.ndarray:
    """Quantiles du retard des vrais défenseurs sans raison, par case, matchs pondérés par `v` ; nan : pas assez de
    cas. Les cases lues sont celles de l'échantillon entier, les mêmes à chaque tirage de matchs."""
    out = np.full((N_CELLS, len(QUANTILES)), np.nan)
    for c in range(N_CELLS):
        at = np.nonzero(real.cell == c)
        w = v[real.match[at[0]]]
        if len(w) < MIN_CASES or len(np.unique(real.match[at[0]])) < MIN_MATCHES or not w.any():
            continue
        x = np.sort(np.repeat(real.late[at], w.astype(int)))
        out[c] = np.quantile(x, QUANTILES)
    return out


def _positions(engine: Table) -> np.ndarray:
    """Rang, de 0 à 1, du retard de chaque défenseur sans raison parmi les nôtres de la même case."""
    out = np.full(engine.late.shape, np.nan)
    for c in range(N_CELLS):
        at = np.nonzero(engine.cell == c)
        if len(at[0]):
            out[at] = (np.argsort(np.argsort(engine.late[at], kind="stable"), kind="stable") + 0.5) / len(at[0])
    return out


def moved(engine: Table, place: np.ndarray, targets: np.ndarray, groups=None) -> np.ndarray:
    """Profondeurs après avoir donné à chaque défenseur sans raison le retard du vrai défenseur de même rang (G2)."""
    out = engine.depth.copy()
    for c in np.nonzero(np.isfinite(targets[:, 0]))[0]:
        at = np.nonzero((engine.cell == c) & (True if groups is None else np.isin(engine.group, groups)))
        out[at] = engine.line[at] - np.interp(place[at], QUANTILES, targets[c])
    return out


def highest_gain(engine: Table) -> np.ndarray:
    """G1, majorant, par instant : de combien remonte le dernier homme si chaque défenseur sans raison, derrière la ligne,
    était à son niveau. La médiane est tenue fixe : remonter les autres la relève, et le retard d'un dernier homme qui a une
    raison de rester augmenterait."""
    return np.nanmin(np.where(engine.cell >= 0, engine.line, engine.depth), axis=1) - engine.depth[:, 0]


def lag_ceiling(engine: Table, down: bool = False) -> np.ndarray:
    """Plus grande baisse possible du retard, par instant, médiane recalculée : chaque défenseur sans raison va où l'on veut
    entre sa place et la ligne. Par défaut, seuls remontent ceux qui sont derrière elle ; `down` : les trop avancés redescendent
    aussi, ce qui abaisse la médiane sans faire remonter le dernier homme (rapporté, ne décide pas). Pour un dernier homme amené
    à `level`, chacun va au plus près de `level` que sa course permet ; le retard est linéaire par morceaux entre les
    profondeurs et les lignes : il suffit d'essayer celles-ci."""
    now = engine.lag(engine.depth)
    free = (engine.state == 0) & (down | (engine.late > 0.0))
    low, high, best = np.fmin(engine.depth, engine.line), np.fmax(engine.depth, engine.line), now.copy()
    for level in (*engine.depth.T, *engine.line.T):
        there = np.where(free, np.maximum(low, np.minimum(np.nan_to_num(level, nan=-1e9)[:, None], high)), engine.depth)
        best = np.minimum(best, engine.lag(there))
    return now - best


def _per_match(t: Table, value: np.ndarray, kept: np.ndarray, n: int) -> tuple[np.ndarray, np.ndarray]:
    return np.bincount(t.match[kept], value[kept], n), np.bincount(t.match[kept], minlength=n).astype(float)


def mean_of(t: Table, value: np.ndarray, kept: np.ndarray, w: np.ndarray) -> np.ndarray:
    total, n = _per_match(t, value, kept, w.shape[1])
    with np.errstate(invalid="ignore", divide="ignore"):
        return (w @ total) / (w @ n)


def onside_share(passes: Table, depth: np.ndarray) -> np.ndarray:
    """Par passe : 1 si un attaquant est gardé en jeu par le défenseur le plus reculé seul, ces profondeurs tenues."""
    return np.array([float(kept_onside([*d[np.isfinite(d)], *f[5]], f[6], f[2]) > 0) for f, d in zip(passes.flat, depth)])


BACK, OTHER, NONE = SITUATIONS = "attaquant dans le dos", "autre raison", "aucune raison"


def split_excess(engine: Table, real: Table, zone: int, w: np.ndarray, v: np.ndarray) -> dict[str, np.ndarray]:
    """Partage exact de l'excès de retard du plus reculé : situations plus ou moins fréquentes, puis plus bas dans chacune."""
    share, lag = {}, {}
    for name, t, x in (("moteur", engine, w), ("réel", real, v)):
        value, kept, back = t.lag(t.depth), (t.zone == zone) & (t.state[:, 0] >= 0), (t.bits[:, 0] & BIT[STANDING]) > 0
        for situation, at in ((BACK, back), (OTHER, (t.state[:, 0] == 1) & ~back), (NONE, t.state[:, 0] == 0)):
            share[name, situation] = mean_of(t, at.astype(float), kept, x)
            lag[name, situation] = mean_of(t, value, kept & at, x)

    def worth(part: np.ndarray, metres: np.ndarray) -> np.ndarray:  # situation absente d'un côté : non mesurable (nan), jamais 0 m
        return np.where(part == 0.0, 0.0, part * metres)
    out = {f"part, {s}, {name}": share[name, s] for s in SITUATIONS for name in ("moteur", "réel")}
    out |= {f"retard, {s}, {name}": np.nan_to_num(lag[name, s]) for s in SITUATIONS for name in ("moteur", "réel")}
    out["excès : situations plus fréquentes"] = sum(worth(share["moteur", s] - share["réel", s], lag["réel", s]) for s in SITUATIONS)
    return out | {f"excès : plus bas, {s}": worth(share["moteur", s], lag["moteur", s] - lag["réel", s]) for s in SITUATIONS}


def episodes(t: Table, zone: int, matches: int, whatever: bool = False) -> tuple[float, float, float]:
    """(épisodes par match, durée médiane, durée moyenne en s) d'un même défenseur à plus de 3 m de la ligne, sans raison ;
    `whatever` : raison ou non (sinon un épisode s'arrête aussi quand une raison apparaît)."""
    lengths, open_ = [], {}
    before = None
    for j in range(len(t.match)):
        here = (t.match[j], t.sequence[j], t.time[j])
        if before is None or here[:2] != before[:2] or not 0.0 < here[2] - before[2] <= 0.75:
            lengths += open_.values()
            open_ = {}
        before = here
        now = {t.ids[j, k] for k in range(t.count[j]) if t.zone[j] == zone and (whatever or t.state[j, k] == 0) and t.late[j, k] > rd.LAG_M}
        lengths += [n for k, n in open_.items() if k not in now]
        open_ = {k: open_.get(k, 0) + 1 for k in now}
    lengths += open_.values()
    s = np.array(lengths, dtype=float) * rd.STEP_S
    return (len(s) / matches, float(np.median(s)), float(s.mean())) if len(s) else (0.0, 0.0, 0.0)


def recall(rows: list[dict], version: str) -> tuple[int, int]:
    """(courses annotées retrouvées, courses annotées lues au moins une fois), ballon à 25-40 m."""
    found = read = 0
    for r in rows:
        starts = [n for _, n in r["périodes"]] + [len(r["instants"])]
        spans = {p: r["instants"][a:b] for (p, a), b in zip(r["périodes"], starts[1:])}
        for player, period, begin, end, _ in r["courses"]:
            inside = [f for f in spans.get(period, []) if begin <= f[0] <= end and rd.band(f[2]) == dl.MAIN]
            read += bool(inside)
            found += any(player in f[7 if version == NARROW else 8] for f in inside)
    return found, read


def gains(engine: Table, passes: Table, real: Table, w: np.ndarray, v: np.ndarray, zone: int, groups=None, with_passes: bool = True) -> tuple[np.ndarray, np.ndarray]:
    """(G2 en m, G3 en part de passes), par tirage : les matchs du réel et du moteur sont tirés ensemble."""
    kept, base = engine.zone == zone, engine.lag(engine.depth)
    everywhere = np.ones(len(passes.match), dtype=bool)
    before = onside_share(passes, passes.depth) if with_passes else None
    place, at_pass, m2, m3 = _positions(engine), _positions(passes), [], []
    for a, b in zip(w, v):
        targets = _targets(real, b)
        m2.append(mean_of(engine, base - engine.lag(moved(engine, place, targets, groups)), kept, a[None, :])[0])
        if with_passes:
            m3.append(mean_of(passes, before - onside_share(passes, moved(passes, at_pass, targets, groups)), everywhere, a[None, :])[0])
    return np.array(m2), np.array(m3)


def verdict(g2: np.ndarray, g3: np.ndarray, others2: np.ndarray, others3: np.ndarray) -> str:
    """Issue du diagnostic (DEC-330) : la même mesure ouvre et ferme. `others…` : sans les marqueurs côté but."""
    def enough(metres, passes):
        return interval(metres)[0] >= GAIN_M and interval(metres)[1] >= GAIN_LOW_M and interval(passes)[0] >= PASSES and interval(passes)[1] > 0.0
    if enough(g2, g3):
        return "POSITIF" if enough(others2, others3) else "POSITIF seulement avec les marqueurs côté but : propriétaire"
    return "NÉGATIF" if interval(g2)[2] < GAIN_M or interval(g3)[2] < PASSES else "AMBIGU"


def passes_ceiling(passes: Table, w: np.ndarray) -> np.ndarray:
    """G3 au plus, passes de toutes distances : celles dont l'attaquant est gardé en jeu par un dernier homme sans raison.
    Amené au niveau de l'avant-dernier, il n'est plus seul à garder personne ; s'il a une raison (ou n'est pas défenseur de
    métier), remonter les autres n'évite rien. Jamais négatif."""
    deepest = np.array([min(f[5], default=np.inf) for f in passes.flat]) > passes.depth[:, 0]
    free = deepest & (passes.state[:, 0] == 0) & (passes.late[:, 0] > 0.0)
    return mean_of(passes, onside_share(passes, passes.depth) * free, np.ones(len(passes.match), dtype=bool), w)


def decision(e: Table, p: Table, r: Table, w: np.ndarray, v: np.ndarray) -> tuple[str, tuple]:
    g2, g3 = gains(e, p, r, w, v, 0)
    o2, o3 = gains(e, p, r, w, v, 0, (0, 1, 2, 4))
    return verdict(g2, g3, o2, o3), (g2, g3, o2, o3)


def _said(found: tuple) -> str:
    g2, g3, o2, o3 = found
    share = partial(dl._text, unit="%")
    return (f"G2 {dl._text(interval(g2))}, G3 {share(interval(g3))} ; sans les marqueurs côté but, G2 {dl._text(interval(o2))}, G3 {share(interval(o3))}")


def reachable(rows: list[dict], draws: int = DRAWS) -> str:
    """Étape 1, sur un pilote du moteur, sans aucun match réel : plafonds (M1), puis la règle peut-elle rendre chaque issue (M2)."""
    w = dl.weights_of(len(rows), 1, draws)
    e, p = Table(rows, "instants", DECIDES), Table(rows, "passes", DECIDES)
    here, ceiling = e.zone == 0, lag_ceiling(e)
    alone, late = mean_of(e, (e.state[:, 0] == 0).astype(float), here, w), np.nan_to_num(mean_of(e, e.lag(e.depth), here & (e.state[:, 0] == 0), w))
    g1, best, g3 = mean_of(e, highest_gain(e), here, w), mean_of(e, ceiling, here, w), passes_ceiling(p, w)
    closed = interval(g1)[2] < GAIN_M or interval(g3)[2] < PASSES
    given = interval(alone * (late - REAL_LAG_M))
    lines = [f"{len(rows)} matchs du moteur, graines {rows[0]['match']} à {rows[-1]['match']}, ballon à {dl.MAIN}, définition qui décide",
             f"M1 écrite : aucune raison {dl._text(interval(alone), '%')} ; retard sans raison {dl._text(interval(late))} ; remontée du dernier homme au plus "
             f"{dl._text(interval(g1))} ; passes au plus {dl._text(interval(g3), '%')} : {'ferme' if closed else 'ne ferme pas'}",
             f"Confirmation : baisse du retard au plus, par remontée {dl._text(interval(best))}, borne haute sous {GAIN_M:.2f} m : "
             f"{'tenue' if interval(best)[2] < GAIN_M else 'NON TENUE'}",
             f"  sans décider : en laissant aussi redescendre les défenseurs trop avancés, {dl._text(interval(mean_of(e, lag_ceiling(e, True), here, w)))}",
             f"  sans décider : baisse au plus, par remontée, ballon à {dl.ZONES[1]} : {dl._text(interval(mean_of(e, ceiling, e.zone == 1, w)))}",
             f"  part × (retard sans raison - {REAL_LAG_M:g} m) {dl._text(given)}" + (" : critère en mètres presque acquis d'avance, G3 porte la décision" if given[0] >= GAIN_M else "")]
    v = dl.weights_of(len(rows), 2, draws)
    close, rarer = Table(rows, "instants", DECIDES), Table(rows, "instants", DECIDES)
    close.late = close.late * 0.3
    standing = np.nonzero((rarer.bits[:, 0] & BIT[STANDING]) > 0)[0]
    rarer.cell[standing[::2]] = -1  # la moitié des instants avec un attaquant dans le dos est retirée
    for name, fake, expected in (("F1, retard sans raison × 0,3", close, "POSITIF"), ("F2, attaquant dans le dos moitié moins souvent", rarer, "NÉGATIF")):
        issue, found = decision(e, p, fake, w, v)
        lines.append(f"M2 : {name} : {issue} ({'attendu' if issue.startswith(expected) else 'ATTENDU : ' + expected}) ; {_said(found)}")
    return "\n".join(lines)


def back_reading(excess: np.ndarray) -> str:
    """Lecture unique du réel, explicative : nos derniers hommes sont-ils plus bas que les vrais, un attaquant dans le dos ?"""
    _, low, high = interval(excess)
    return "piste renforcée" if low >= GAIN_LOW_M else "piste écartée" if high < GAIN_LOW_M else "aucune cause nommée"


def validity(real: list[dict], draws: int = DRAWS) -> str:
    """Contrôle du lecteur du réel, sans le moteur : grandeurs déjà connues ou annotées par SkillCorner."""
    v, r = dl.weights_of(len(real), 2, draws), Table(real, "instants", DECIDES)
    lines = [f"{len(real)} matchs réels, {len(r.match)} instants",
             f"retard du plus reculé, ballon à {dl.MAIN} : {dl._text(interval(mean_of(r, r.lag(r.depth), r.zone == 0, v)))} ; déjà connu : {REAL_LAG_M:g} m"]
    lines += [f"courses dans le dos annotées, retrouvées en version {version} : {a} sur {b}" for version in (NARROW, WIDE) for a, b in [recall(real, version)]]
    unknown = interval(mean_of(r, (r.state[:, 0] == -1).astype(float), r.zone == 0, v))
    return "\n".join([*lines, f"plus reculé, raison inconnue faute d'historique : {dl._text(unknown, '%')}"])


def report(engine: list[dict], real: list[dict], blank: bool = False, draws: int = DRAWS) -> str:
    w, v = dl.weights_of(len(engine), 1, draws), dl.weights_of(len(real), 2, draws)
    lines = [f"{len(engine)} matchs du moteur, {len(real)} {'autres matchs du moteur (À BLANC)' if blank else 'matchs réels'}"]
    text, share = dl._text, partial(dl._text, unit="%")
    for version in VERSIONS:
        e, p, r, q = Table(engine, "instants", version), Table(engine, "passes", version), Table(real, "instants", version), Table(real, "passes", version)
        lines.append(f"VERSION {version.upper()}")
        for zone, name in enumerate(dl.ZONES):
            lines.append(f"  ballon à {name} : retard moteur {text(interval(mean_of(e, e.lag(e.depth), e.zone == zone, w)))}, réel "
                         f"{text(interval(mean_of(r, r.lag(r.depth), r.zone == zone, v)))}")
            for label, t, x in (("moteur", e, w), ("réel", r, v)):
                here = t.zone == zone
                lines.append(f"    le plus reculé, {label} : " + " ; ".join(
                    f"{reason} {interval(mean_of(t, ((t.bits[:, 0] & BIT[reason]) > 0).astype(float), here, x))[0]:.0%}" for reason in REASONS)
                    + f" ; aucune {interval(mean_of(t, (t.state[:, 0] == 0).astype(float), here, x))[0]:.0%} ; inconnu "
                    f"{interval(mean_of(t, (t.state[:, 0] == -1).astype(float), here, x))[0]:.0%}")
            lines += [f"    {key} : {(share if key.startswith('part') else text)(interval(value))}" for key, value in split_excess(e, r, zone, w, v).items()]
            for label, t, n in (("moteur", e, len(engine)), ("réel", r, len(real))):
                for kind, whatever in (("sans raison", False), ("raison ou non", True)):
                    a, b, c = episodes(t, zone, n, whatever)
                    lines.append(f"    à plus de 3 m, {kind}, {label} : {a:.0f} épisodes par match, durée médiane {b:.1f} s, moyenne {c:.1f} s")
            lines.append(f"    G1, plafond, remontée du dernier homme, médiane fixe : {text(interval(mean_of(e, highest_gain(e), e.zone == zone, w)))}")
            if blank and (version != DECIDES or zone):
                lines.append(f"    G2 : {text(interval(gains(e, p, r, w, v, zone, with_passes=False)[0]))}")
        if version != DECIDES:
            continue
        base = [mean_of(t, onside_share(t, t.depth), np.ones(len(t.match), dtype=bool), x) for t, x in ((p, w), (q, v))]
        lines.append(f"  passes avec un attaquant gardé en jeu par le plus reculé seul : moteur {share(interval(base[0]))}, réel {share(interval(base[1]))}")
        if not blank:  # la règle ne peut pas rendre positif (F1) : aucune série contre le réel ne décide
            excess = split_excess(e, r, 0, w, v)[f"excès : plus bas, {BACK}"]
            lines.append(f"  LECTURE UNIQUE, ballon à {dl.MAIN}, plus bas avec un attaquant dans le dos : {text(interval(excess))}, repère {GAIN_LOW_M:.2f} m : {back_reading(excess)}")
            continue
        few = min(draws, 200) + 1
        for i in range(1, len(GROUPS)):
            lines.append(f"  G2 cumulé, {' + '.join(GROUPS[:i])} : {text(interval(gains(e, p, r, w[:few], v[:few], 0, tuple(range(i)), False)[0]))}")
        still_w, still_v = np.ones_like(w[:few]), np.ones_like(v[:few])
        for label, a, b in (("nos matchs seuls", w[:few], still_v), ("matchs réels seuls", still_w, v[:few])):
            low, high = interval(gains(e, p, r, a, b, 0, with_passes=False)[0])[1:]
            lines.append(f"  demi-largeur de G2 en tirant {label} : {(high - low) / 2:.2f} m")
        issue, found = decision(e, p, r, w, v)
        lines.append(f"  RÈGLE, ballon à {dl.MAIN} : {issue} ; {_said(found)}")
        low = interval(found[0])
        lines.append(f"  À BLANC : G2 {'contient 0, comme attendu' if low[1] <= 0.0 <= low[2] else 'NE CONTIENT PAS 0'}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="action", required=True)
    one, two, three, four, five, six = (sub.add_parser(n) for n in ("jouer", "reel", "lire", "reunir", "atteindre", "valider"))
    one.add_argument("matchs", type=int)
    one.add_argument("--debut", type=int, default=72)
    one.add_argument("--minutes", type=float, default=90.0)
    for p in (one, two):
        p.add_argument("--processus", type=int, default=1)
    for p in (one, two, four):
        p.add_argument("--json", required=True)
    for p in (three, four, five):
        p.add_argument("moteur", nargs="+")
    three.add_argument("--reel")
    three.add_argument("--a-blanc", action="store_true", help="la seconde moitié des matchs du moteur tient lieu de réel")
    six.add_argument("reel")
    for p in (three, five, six):
        p.add_argument("--tirages", type=int, default=DRAWS)
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if args.action == "valider":
        print(validity(rd._load(args.reel)["skillcorner"], args.tirages))
        return
    if args.action in ("lire", "reunir", "atteindre"):
        rows = sorted((m for path in args.moteur for m in rd._load(path)["matchs"]), key=lambda m: m["match"])
        if len({m["match"] for m in rows}) != len(rows):
            raise SystemExit("une graine est présente deux fois")
        if args.action == "reunir":
            out = {"matchs": rows}
        elif args.action == "atteindre":
            print(reachable(rows, args.tirages))
            return
        else:
            if args.a_blanc == bool(args.reel):
                raise SystemExit("donner --reel ou --a-blanc")
            print(report(rows[::2], rows[1::2], True, args.tirages) if args.a_blanc else report(rows, rd._load(args.reel)["skillcorner"], draws=args.tirages))
            return
    else:
        started = time.perf_counter()
        if args.action == "reel":
            with ProcessPoolExecutor(args.processus) as pool:
                out = {"skillcorner": list(pool.map(skillcorner, sr.skillcorner_ids()))}
        else:
            check_series(args.debut, args.matchs)
            with ProcessPoolExecutor(max(1, min(args.processus, args.matchs))) as pool:
                out = {"matchs": list(pool.map(partial(play, duration_minutes=args.minutes), range(args.debut, args.debut + args.matchs)))}
        print(f"durée {(time.perf_counter() - started) / 60.0:.1f} min", flush=True)
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)


if __name__ == "__main__":
    main(sys.argv[1:])
