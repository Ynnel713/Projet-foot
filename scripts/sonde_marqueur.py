r"""Cible du marqueur : suit-il son attaquant derrière la ligne ou reste-t-il aligné ? (V2, ticket v2-realisme/L198, DEC-276)

Lecture seule, sans tirage, moteur inchangé. Mêmes instants que `scripts.sonde_derniere_ligne` (0,5 s, ballon tenu par un
joueur de champ adverse, coups de pied arrêtés exclus). Le relevé garde les positions de chaque instant ; les lectures se
font ensuite, avec les mêmes fonctions pour le moteur et le réel. Règles : fiche du ticket.
0. Plafond du gain (moteur seul) : retard du plus reculé si les marqueurs étaient au niveau de la ligne.
1. Couple : attaquant sans ballon et défenseur de métier le plus proche en largeur seulement, réciproque.
2. Part de suivi : profondeur moyenne du défenseur par rapport à la ligne (médiane des autres défenseurs), à situation
   égale, étalonnée sur nos marqueurs (il suit) et sur nos joueurs qui rejoignent leur place (il tient).
Tous les seuils sont des réglages d'instrument.

Usage (PC) :
  moteur : .venv\Scripts\python.exe -m scripts.sonde_marqueur jouer 36 --processus 18 --json moteur.json
  réel : .venv\Scripts\python.exe -m scripts.sonde_marqueur reel --processus 18 --json reel.json
  étapes 0 et 2 : .venv\Scripts\python.exe -m scripts.sonde_marqueur plafond moteur.json
  réel : .venv\Scripts\python.exe -m scripts.sonde_marqueur lire moteur.json reel.json
  puissance, avant d'ouvrir le réel : .venv\Scripts\python.exe -m scripts.sonde_marqueur lire moteur.json --a-blanc"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import json
import math
import statistics
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from typing import NamedTuple

import numpy as np

from scripts import rapport_defensif as rd
from scripts import sonde_derniere_ligne as dl
from scripts import suivi_reel as sr
from scripts.graines_validation import check_series
from scripts.sonde_ligne_reelle import interval
from v2engine.defense import DANGER_M, MARQUAGE

FURTHEST_M = 70.0  # ballon plus loin : rien n'est relevé
WIDTH_M, WIDTHS_M = 5.0, (3.0, 5.0, 7.0)  # écart en largeur d'un couple
AROUND_M = 10.0  # attaquant à cette distance au plus de la médiane des défenseurs, en profondeur
BEHIND_M, STEP_M = -8.0, 2.0  # zone qui décide : x de -8 à 0 m, par pas de 2 m
DISTANCES_M = (16.5, DANGER_M)  # attaquant : dans la bande de la surface, jusqu'à 25 m, au-delà
PRESSED_M, RUN_MPS = 3.0, 2.0
MIN_PAIRS, MIN_MATCHES, COVERAGE = 30, 5, 0.5
CEILING_M, FOLLOWS, HALF_WIDTH = 0.80, 0.7, 0.25  # règles (DEC-276)
MARK, HOLD = dl.LABELS[MARQUAGE], dl.RUNNING

# colonnes d'un couple
(PAIR_BALL, ATT, LINE, DEF, SIDE, PRESSED, SPEED, MARKS, HOLDS, GOAL) = range(10)


class MarkerReader(dl.LineReader):
    """Relevé de la dernière ligne, plus les positions de chaque instant. `marks` rend, au moteur, {défenseur: attaquant
    marqué}. Une séquence change à chaque changement d'équipe au ballon et à chaque coupure."""

    def __init__(self, split=None, marks=None) -> None:
        super().__init__(split)
        self.marks = marks
        self.sequence, self.holder, self.attacking = 0, None, None
        self.ids: dict[str, int] = {}
        self.frames: list[list] = []

    def reset(self) -> None:
        super().reset()
        self.sequence += 1

    def step(self, t, holder, team, keeper, ball, defenders, attackers, quiet) -> None:
        if team is not None and team != self.attacking:
            self.sequence += 1
            self.attacking = team
        if quiet:
            self.sequence += 1
        self.holder = holder
        super().step(t, holder, team, keeper, ball, defenders, attackers, quiet)

    def _id(self, key) -> int:
        return self.ids.setdefault(key, len(self.ids))

    def _instant(self, ball, defenders, others) -> None:
        super()._instant(ball, defenders, others)
        if ball[0] > FURTHEST_M:
            return
        backs = {d.key for d in defenders if d.back}
        parts = self.split(rd._other(self.team), backs) if self.split and backs else {}
        marks = self.marks() if self.marks else {}
        men = [[self._id(d.key), round(d.depth, 2), round(d.side, 2), int(d.back), int(d.seen),
                parts[d.key][2] if d.key in parts else "", self._id(marks[d.key]) if marks.get(d.key) else -1,
                round(parts[d.key][0][dl.TERMS.index(dl.ROLE)], 2) if d.key in parts else 0.0] for d in defenders]
        self.frames.append([round(self.now, 2), self.sequence, self._id(self.holder) if self.holder is not None else -1,
                            round(ball[0], 2), round(ball[1], 2), men,
                            [[self._id(a.key), round(a.depth, 2), round(a.side, 2), int(a.seen)] for a in others]])

    def result(self, half_width: float) -> dict:
        return {**super().result(half_width), "images": self.frames}


# --- Moteur et réel -----------------------------------------------------------------------------------------------------


class MarkerProbe(dl.LineProbe):
    def __init__(self) -> None:
        super().__init__()
        self.mate: dict[str, str | None] = {}
        self.memo: tuple = (None, None, {})
        self.reader = MarkerReader(self.split, lambda: {n: m for n, m in self.mate.items() if self.intent[n][0] == MARQUAGE})

    def think(self, real):
        inner = super().think(real)

        def wrapped(player, *args, **kwargs):
            intention = inner(player, *args, **kwargs)
            self.mate[player.name] = intention.mate
            return intention
        return wrapped

    def split(self, team: str, names) -> dict:
        """Deux lecteurs demandent le même partage au même instant : calculé une fois."""
        names = frozenset(names)
        if self.memo[:2] != (self.now_s, names):
            self.memo = (self.now_s, names, super().split(team, names))
        return self.memo[2]


def play(i: int, duration_minutes: float = 90.0) -> dict:
    kept, dl.LineProbe = dl.LineProbe, MarkerProbe
    try:
        return dl.play(i, duration_minutes)
    finally:
        dl.LineProbe = kept


def skillcorner(match_id: str) -> dict:
    return rd.skillcorner(match_id, MarkerReader())


# --- Lecture : couples --------------------------------------------------------------------------------------------------


def back_men(men: list) -> list | None:
    """Défenseurs de métier, quatre au moins, tous vus ; None sinon."""
    backs = [m for m in men if m[3]]
    return backs if len(backs) >= 4 and all(m[4] for m in backs) else None


def frame_pairs(frame: list, before: list | None, width: float = WIDTH_M) -> list[tuple]:
    """Couples d'un instant ; `before` : instant précédent de la même séquence, pour la vitesse de l'attaquant vers le but."""
    _, _, _, ball_depth, ball_side, men, attackers = frame
    backs = back_men(men)
    if backs is None:
        return []
    middle = statistics.median(m[1] for m in backs)
    near = [a for a in attackers if a[3] and abs(a[1] - middle) <= AROUND_M]
    pressed = min((m[1] - ball_depth) ** 2 + (m[2] - ball_side) ** 2 for m in men) <= PRESSED_M ** 2
    past = {a[0]: a[1] for a in before[6] if a[3]} if before else {}
    out = []
    for a in near:
        d = min(backs, key=lambda m: abs(m[2] - a[2]))
        if abs(d[2] - a[2]) > width or min(near, key=lambda b: abs(b[2] - d[2])) is not a:
            continue
        others = [m for m in backs if m is not d]
        speed = (past[a[0]] - a[1]) / (frame[0] - before[0]) if a[0] in past else np.nan
        out.append((ball_depth, a[1], statistics.median(m[1] for m in others), d[1], a[2] - d[2], float(pressed), speed,
                    float(d[5] == MARK and d[6] == a[0]), float(d[5] in HOLD), math.hypot(a[1], a[2])))
    return out


def pairs_of(row: dict, zone: str, width: float = WIDTH_M) -> np.ndarray:
    """(couples, colonnes) d'un match, ballon dans `zone`."""
    out, before = [], None
    for frame in row["images"]:
        same = before is not None and before[1] == frame[1] and 0.0 < frame[0] - before[0] <= 0.75
        if rd.band(frame[3]) == zone:
            out += frame_pairs(frame, before if same else None, width)
        before = frame
    return np.array(out, dtype=float).reshape(-1, 10)


def cell_of(pairs: np.ndarray) -> np.ndarray:
    """Case de chaque couple (x par 2 m, distance de l'attaquant au but, ballon gêné) ; -1 hors de la zone qui décide."""
    x = pairs[:, ATT] - pairs[:, LINE]
    step = np.floor((x - BEHIND_M) / STEP_M)
    inside = (x >= BEHIND_M) & (x < 0.0)
    cell = step * 6 + np.digitize(pairs[:, GOAL], DISTANCES_M, right=True) * 2 + pairs[:, PRESSED]
    return np.where(inside, cell, -1).astype(int)


N_CELLS = int(-BEHIND_M / STEP_M) * 6


def counts(tables: list[np.ndarray]) -> np.ndarray:
    """(matchs, cases)."""
    return np.array([np.bincount(c[c >= 0], minlength=N_CELLS) for c in map(cell_of, tables)], dtype=float).reshape(-1, N_CELLS)


def cell_weights(tables: list[np.ndarray], target: np.ndarray) -> np.ndarray:
    """Poids de chaque case pour rendre à `tables` la répartition `target` ; 0 si la case n'a pas assez de couples ou de matchs."""
    n = counts(tables)
    total, enough = n.sum(axis=0), (n.sum(axis=0) >= MIN_PAIRS) & ((n > 0).sum(axis=0) >= MIN_MATCHES)
    return np.where(enough, target / np.maximum(total, 1.0), 0.0)


def mean_height(tables: list[np.ndarray], weights: np.ndarray, w: np.ndarray) -> np.ndarray:
    """Profondeur moyenne du défenseur par rapport à la ligne (m), cases pondérées, par tirage de matchs."""
    sums = []
    for t in tables:
        cell = cell_of(t)
        kept = cell >= 0
        v = weights[cell[kept]]
        sums.append((v.sum(), v @ (t[kept, DEF] - t[kept, LINE])))
    n, y = (w @ np.array(sums)).T
    return np.divide(y, n, out=np.full(len(n), np.nan), where=n > 0.0)


def group(tables: list[np.ndarray], column: int) -> list[np.ndarray]:
    return [t[t[:, column] > 0.0] for t in tables]


# --- Lecture : plafond du gain ------------------------------------------------------------------------------------------


def lag(depths) -> float:
    return statistics.median(depths) - min(depths)


def level(m: list, backs: list) -> float:
    """Ligne vue de `m` : médiane des autres défenseurs."""
    return statistics.median(o[1] for o in backs if o is not m)


def behind(m: list, backs: list, attackers: dict[int, float]) -> bool:
    """`m` marque un attaquant qui est derrière la ligne des autres défenseurs."""
    return m[5] == MARK and m[6] in attackers and attackers[m[6]] < level(m, backs)


def _own_place(m: list, backs: list) -> float:
    return m[1] - m[7]


# (nom, qui est déplacé, où) ; le plus grand gain des trois premiers décide (DEC-276, amendée après le pilote)
CASES = (
    ("(a) marqueur aligné quand son attaquant est derrière la ligne", behind, level),
    ("(b) marqueur derrière la ligne, aligné", lambda m, backs, attackers: m[5] == MARK and m[1] < level(m, backs), level),
    ("(c) cible du marqueur plus basse que sa place : il vise sa place", lambda m, backs, attackers: m[5] == MARK and m[7] < 0.0, _own_place),
    ("tous les marqueurs alignés", lambda m, backs, attackers: m[5] == MARK, level),
    ("tous les marqueurs visant la profondeur de leur place", lambda m, backs, attackers: m[5] == MARK, _own_place))
DECIDING = 3


def near_goal(m: list, distances: dict[int, float]) -> bool:
    """Marquage côté but : l'attaquant est à `DANGER_M` ou moins du centre du but, comme dans `v2engine.defense`. Plus loin, le rôle vient du pressing d'équipe, qui
    place le suiveur du côté du ballon."""
    return distances.get(m[6], np.inf) <= DANGER_M


def put_offside(men: list, moved: dict[int, float], attackers: list, ball_depth: float) -> bool:
    """Un attaquant en jeu passerait hors-jeu si les défenseurs de `moved` étaient à cette profondeur (gardien dernier homme)."""
    before, after = min(m[1] for m in men), min(moved.get(m[0], m[1]) for m in men)
    return any(before <= a[1] < min(after, ball_depth) for a in attackers)


def ceiling(rows: list[dict], zone: str, w: np.ndarray, goal_side: bool = False) -> tuple[np.ndarray, list[np.ndarray], list[np.ndarray], dict[str, float]]:
    """(retard moyen du plus reculé en m, gain de chaque cas à positions inchangées, part des instants où un attaquant en jeu
    passerait hors-jeu dans chaque cas), par tirage de matchs ; puis part de chaque rôle chez le plus reculé. `goal_side` :
    seuls les marqueurs côté but sont déplacés, non les suiveurs du pressing."""
    k, last = len(CASES), Counter()
    sums = np.zeros((len(rows), 2 + 2 * k))
    for i, r in enumerate(rows):
        for frame in r["images"]:
            backs = back_men(frame[5]) if rd.band(frame[3]) == zone else None
            if backs is None:
                continue
            attackers, distances = {a[0]: a[1] for a in frame[6]}, {a[0]: math.hypot(a[1], a[2]) for a in frame[6]}
            now = lag([m[1] for m in backs])
            sums[i, :2] += 1.0, now
            for c, (_, who, where) in enumerate(CASES):
                moved = {m[0]: where(m, backs) for m in backs if who(m, backs, attackers) and (not goal_side or near_goal(m, distances))}
                sums[i, 2 + c] += now - lag([moved.get(m[0], m[1]) for m in backs])
                sums[i, 2 + k + c] += put_offside(frame[5], moved, frame[6], frame[3])
            last[min(backs, key=lambda m: m[1])[5]] += 1
    out = (w @ sums[:, 1:]) / (w @ sums[:, 0])[:, None]
    return (out[:, 0], [out[:, 1 + c] for c in range(k)], [out[:, 1 + k + c] for c in range(k)],
            {name: v / last.total() for name, v in last.most_common()})


OPEN, CLOSED, OWNER = "essai possible (points 2 à 6)", "AUCUN ESSAI (point 1 bis)", "PROPRIÉTAIRE"


def verdict(everyone: list[np.ndarray], goal_side: list[np.ndarray]) -> str:
    """Fermer se lit sur tous les marqueurs, suiveurs du pressing compris (majorant) ; ouvrir, sur les marqueurs côté but."""
    if max(interval(g)[0] for g in goal_side[:DECIDING]) >= CEILING_M:
        return OPEN
    return CLOSED if max(interval(g)[2] for g in everyone[:DECIDING]) < CEILING_M else OWNER


def dangerous(t: np.ndarray) -> np.ndarray:
    return t[:, GOAL] <= DANGER_M


def picked(rows: list[dict], width: float = WIDTH_M, kept=dangerous) -> list[np.ndarray]:
    return [t[kept(t)] for t in (pairs_of(r, dl.MAIN, width) for r in rows)]


def calibration(rows: list[dict], w: np.ndarray, width: float = WIDTH_M, kept=dangerous) -> tuple[np.ndarray, str]:
    """(écart de profondeur entre celui qui rejoint sa place et celui qui marque, texte), sur les mêmes cases."""
    tables = picked(rows, width, kept)
    target, sets = counts(tables).sum(axis=0), [group(tables, c) for c in (MARKS, HOLDS)]
    weights = [cell_weights(t, target) for t in sets]
    common = (weights[0] > 0.0) & (weights[1] > 0.0)
    if not common.any():
        return np.zeros(len(w)), f"{rd.NO_READING}, {counts(sets[0]).sum():.0f} et {counts(sets[1]).sum():.0f} couples"
    marks, holds = (mean_height(t, v * common, w) for t, v in zip(sets, weights))
    return holds - marks, (f"il marque {dl._text(interval(marks))} ({counts(sets[0]).sum():.0f} couples) ; il rejoint sa place "
                           f"{dl._text(interval(holds))} ({counts(sets[1]).sum():.0f}) ; écart {dl._text(interval(holds - marks))} ; "
                           f"cases communes {target[common].sum() / target.sum():.0%} des couples")


def ceiling_report(rows: list[dict]) -> tuple[str, bool]:
    """(texte, vrai si le réel peut être lu : aucun essai possible, et l'instrument sépare nos deux groupes)."""
    w, lines, ready = dl.weights_of(len(rows), 1), [f"{len(rows)} matchs, graines {rows[0]['match']} à {rows[-1]['match']}"], False
    lines.append("Étape 0 : retard du plus reculé, gain à positions inchangées ; instants où un attaquant en jeu passerait hors-jeu")
    for zone in dl.ZONES:
        found = {}
        for name, goal_side in (("tous les marqueurs", False), ("marqueurs côté but seuls", True)):
            now, found[goal_side], out, last = ceiling(rows, zone, w, goal_side)
            lines.append(f"  ballon à {zone}, {name} : retard {dl._text(interval(now))}")
            lines += [f"    {case} : gain {dl._text(interval(g))} ; hors-jeu {dl._text(interval(o), '%')}"
                      for (case, _, _), g, o in zip(CASES, found[goal_side], out)]
        lines.append("    le plus reculé : " + " ; ".join(f"{k} {v:.0%}" for k, v in last.items() if v >= 0.02))
        if zone == dl.MAIN:
            rule = verdict(found[False], found[True])
            ready = rule == CLOSED
            lines.append(f"    règle ({CEILING_M:.2f} m) : {rule}")
    lines.append(f"Étalonnage, ballon à {dl.MAIN}, x de {BEHIND_M:g} à 0 m, cases communes à poids égal")
    for name, kept in ((f"attaquant à {DANGER_M:g} m ou moins", dangerous), ("attaquant plus loin (pressing)", lambda t: ~dangerous(t))):
        for width in WIDTHS_M:
            gap, text = calibration(rows, w, width, kept)
            lines.append(f"  {name}, écart en largeur {width:g} m : {text}")
            if kept is dangerous and width == WIDTH_M:
                apart = interval(gap)[1] > 0.0
                ready = ready and apart
                lines.append(f"    règle : {'sépare' if apart else 'NE SÉPARE PAS'} (intervalle de l'écart au-dessus de 0 exigé)")
    return "\n".join(lines), ready


# --- Lecture : réel -----------------------------------------------------------------------------------------------------

STATES = (("attaquant à 16,5 m ou moins", lambda t: t[:, GOAL] <= DISTANCES_M[0]),
          ("attaquant à 16,5-25 m", lambda t: (t[:, GOAL] > DISTANCES_M[0]) & dangerous(t)),
          ("attaquant à plus de 25 m (repère : pressing)", lambda t: ~dangerous(t)),
          ("à 25 m ou moins, ballon gêné", lambda t: dangerous(t) & (t[:, PRESSED] > 0.0)),
          ("à 25 m ou moins, ballon libre", lambda t: dangerous(t) & (t[:, PRESSED] == 0.0)),
          ("à 25 m ou moins, attaquant lancé vers le but", lambda t: dangerous(t) & (t[:, SPEED] >= RUN_MPS)),
          ("à 25 m ou moins, attaquant non lancé", lambda t: dangerous(t) & (t[:, SPEED] < RUN_MPS)))


class Reading(NamedTuple):
    """Lectures par tirage de matchs. `p` = 0 : à situation égale, le vrai défenseur se tient comme nos joueurs à leur place ;
    1 : comme nos marqueurs. `aligned_p` contrôle une sélection : le marqueur étant le défenseur libre le plus proche, celui
    « à sa place » près d'un attaquant dans le dos est souvent resté haut ; ici, « il tient » vaut 0 m. `gap` : profondeur
    réelle moins celle du moteur (m), sur tous les couples, sans ce biais."""
    p: np.ndarray
    aligned_p: np.ndarray
    height: np.ndarray  # profondeur réelle par rapport à la ligne (m), cases communes aux trois lectures
    gap: np.ndarray
    n: float  # couples réels
    covered: float  # part des couples du poids, cases communes aux trois lectures
    gap_covered: float  # cases remplies au réel et au moteur


def followed(engine: list[dict], real: list[dict], width: float = WIDTH_M, kept=dangerous, real_weights: bool = False) -> Reading:
    """Cases au poids du moteur ou du réel ; chaque comparaison se fait sur les mêmes cases."""
    w, v = dl.weights_of(len(engine), 1), dl.weights_of(len(real), 2)
    ours, theirs = picked(engine, width, kept), picked(real, width, kept)
    target = counts(theirs if real_weights else ours).sum(axis=0)
    groups = [group(ours, c) for c in (MARKS, HOLDS)]
    actual, whole, *cells = [cell_weights(t, target) for t in (theirs, ours, *groups)]
    both = (actual > 0.0) & (whole > 0.0)
    common = both & (cells[0] > 0.0) & (cells[1] > 0.0)
    height = mean_height(theirs, actual * common, v)
    marks, holds = (mean_height(g, c * common, w) for g, c in zip(groups, cells))
    total = max(target.sum(), 1.0)
    return Reading((height - holds) / (marks - holds), height / marks, height,
                   mean_height(theirs, actual * both, v) - mean_height(ours, whole * both, w),
                   counts(theirs).sum(), target[common].sum() / total, target[both].sum() / total)


def profile(rows: list[dict], w: np.ndarray, column: int | None = None) -> list[tuple[float, tuple, int]]:
    """Profondeur moyenne du défenseur par rapport à la ligne, par pas de 2 m de celle de l'attaquant."""
    tables = [pairs_of(r, dl.MAIN) for r in rows]
    tables = tables if column is None else group(tables, column)
    out = []
    for low in np.arange(BEHIND_M, -BEHIND_M, STEP_M):
        inside = [t[(t[:, ATT] - t[:, LINE] >= low) & (t[:, ATT] - t[:, LINE] < low + STEP_M)] for t in tables]
        n = np.array([len(t) for t in inside], dtype=float)
        if n.sum() >= MIN_PAIRS and (n > 0).sum() >= MIN_MATCHES:
            total = np.array([(t[:, DEF] - t[:, LINE]).sum() for t in inside])
            with np.errstate(invalid="ignore", divide="ignore"):
                out.append((low, interval((w @ total) / (w @ n)), int(n.sum())))
    return out


def bearer(p: np.ndarray, aligned_p: np.ndarray) -> str:
    """Point 1 bis : ce que la lecture du réel dit du porteur de D-87 ; les deux p doivent conclure pareil. Aucune issue ne
    rouvre un essai."""
    first, second = _bearer(p), _bearer(aligned_p)
    return first if first == second else f"les deux lectures ne concluent pas pareil : {UNDECIDED}"


UNDECIDED = "indécis : porte 3, sans porteur nommé"


def _bearer(p: np.ndarray) -> str:
    _, low, high = interval(p)
    if (high - low) / 2 > HALF_WIDTH:
        return "p trop imprécis, non interprété : porte 3, sans porteur nommé"
    if low > FOLLOWS:
        return "le vrai défenseur suit aussi : D-87 rattachée à D-86 (b)"
    if high < FOLLOWS:
        return "le vrai défenseur tient davantage : porteur nommé à la porte 3, avec « se replacer » et « couvrir »"
    return UNDECIDED


def share_behind(rows: list[dict], w: np.ndarray) -> np.ndarray:
    """Part des couples dont l'attaquant est derrière la ligne, à 8 m au plus d'elle."""
    x = [t[:, ATT] - t[:, LINE] for t in (pairs_of(r, dl.MAIN) for r in rows)]
    return (w @ np.array([((v >= BEHIND_M) & (v < 0.0)).sum() for v in x])) / (w @ np.array([(np.abs(v) <= -BEHIND_M).sum() for v in x]))


def rule(r: Reading) -> str:
    return bearer(r.p, r.aligned_p) if r.covered >= COVERAGE else f"moins de la moitié des couples couverts : {UNDECIDED}"


def _said(r: Reading) -> str:
    text = [f"{r.n:.0f} couples réels", f"écart réel - moteur {dl._text(interval(r.gap))} ({r.gap_covered:.0%} couverts)" if r.gap_covered else rd.NO_READING]
    if r.covered:
        low = interval(r.p)
        text.append(f"p {dl._text(low, '')}, demi-largeur {(low[2] - low[1]) / 2:.2f}, avec « il tient » à 0 m {dl._text(interval(r.aligned_p), '')}, "
                    f"profondeur réelle {dl._text(interval(r.height))} ({r.covered:.0%} couverts)")
    return " ; ".join(text)


def real_report(engine: list[dict], real: dict[str, list[dict]]) -> str:
    skill, lines = real["skillcorner"], [f"Réel, pour lecture : part de suivi p (0, il tient ; 1, il suit), attaquant à {DANGER_M:g} m ou moins"]
    for width in WIDTHS_M:
        for heavy in (False, True):
            lines.append(f"  écart en largeur {width:g} m, poids du {'réel' if heavy else 'moteur'}, {_said(followed(engine, skill, width, real_weights=heavy))}")
            if width == WIDTH_M:
                lines.append(f"    règle : {rule(followed(engine, skill, width, real_weights=heavy))}")
    lines += [f"  {name}, {_said(followed(engine, skill, kept=kept))}" for name, kept in STATES]
    lines.append("Couples dont l'attaquant est derrière la ligne : " + " ; ".join(
        f"{name} {dl._text(interval(share_behind(rows, dl.weights_of(len(rows), seed))), '%')}" for name, rows, seed in (("moteur", engine, 1), ("réel", skill, 2))))
    lines.append(f"Profondeur du défenseur selon celle de l'attaquant, par rapport à la ligne (m), ballon à {dl.MAIN}")
    for name, rows, seed, column in (("réel", skill, 2, None), ("moteur, tous", engine, 1, None), ("moteur, il marque", engine, 1, MARKS),
                                     ("moteur, il rejoint sa place", engine, 1, HOLDS)):
        lines.append(f"  {name} : " + " ; ".join(f"{low:g} à {low + STEP_M:g} : {v[0]:.1f} [{v[1]:.1f} ; {v[2]:.1f}] ({n})"
                                                 for low, v, n in profile(rows, dl.weights_of(len(rows), seed), column)))
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="action", required=True)
    one, two, three, four = (sub.add_parser(n) for n in ("jouer", "reel", "plafond", "lire"))
    one.add_argument("matchs", type=int)
    one.add_argument("--debut", type=int, default=0)
    one.add_argument("--minutes", type=float, default=90.0)
    for p in (one, two):
        p.add_argument("--processus", type=int, default=1)
        p.add_argument("--json", required=True)
    three.add_argument("moteur")
    four.add_argument("moteur")
    four.add_argument("reel", nargs="?")
    four.add_argument("--a-blanc", action="store_true", help="la seconde moitié des matchs du moteur tient lieu de réel")
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if args.action == "plafond":
        print(ceiling_report(rd._load(args.moteur)["matchs"])[0])
        return
    if args.action == "lire":
        engine = rd._load(args.moteur)["matchs"]
        if args.a_blanc:
            half = len(engine) // 2
            print("À BLANC, moteur contre moteur\n" + real_report(engine[:half], {"skillcorner": engine[half:]}))
            return
        if not ceiling_report(engine)[1]:
            raise SystemExit("lecture du réel refusée : point 1 bis de la fiche L198 non atteint (voir `plafond`)")
        print(real_report(engine, rd._load(args.reel)))
        return
    started = time.perf_counter()
    if args.action == "reel":
        with ProcessPoolExecutor(args.processus) as pool:
            out = {"skillcorner": list(pool.map(skillcorner, sr.skillcorner_ids()))}
    else:
        check_series(args.debut, args.matchs)
        with ProcessPoolExecutor(max(1, min(args.processus, args.matchs))) as pool:
            out = {"matchs": list(pool.map(partial(play, duration_minutes=args.minutes), range(args.debut, args.debut + args.matchs)))}
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)
    print(f"durée {(time.perf_counter() - started) / 60.0:.1f} min", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
