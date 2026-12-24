r"""Coulissement, largeur de la ligne, demi-tours (V2, ticket v2-realisme/L54b2b), moteur inchangé, comparé au suivi réel.

Lecture seule, sans tirage. Règles de lecture : fiche du ticket, DEC-273 (propriétaire, 24/12/2026). Tous les seuils sont des réglages d'instrument.
1. Coulissement (D-09) et demi-tours (D-84 (b)) : `scripts.suivi_lateral`, lisible aussi sur un ancien moteur.
2. Largeur (D-39) : écart entre les deux défenseurs de métier les plus écartés, et entre les deux joueurs de champ les plus
   écartés, selon la distance du ballon à son but et à l'axe, en défense placée (moteur : situation perçue par la majorité ;
   réel : phases de `SETTLED` de SkillCorner). Au moteur, partage exact de `scripts.sonde_derniere_ligne` : la largeur est
   une différence de deux positions, donc de termes. La règle porte sur la variation de l'axe au couloir, pas sur le niveau.

Usage (PC) :
  moteur : .venv\Scripts\python.exe -m scripts.sonde_coulissement jouer 100 --processus 18 --json moteur.json
  réel : .venv\Scripts\python.exe -m scripts.sonde_coulissement reel --processus 18 --json reel.json
  lecture : .venv\Scripts\python.exe -m scripts.sonde_coulissement lire moteur.json porte1.json reel.json
(`porte1.json` : `scripts/suivi_lateral.py` lancé à la racine de la copie du moteur de la porte 1)"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import bisect
import csv
import json
import math
import sys
import time
import zipfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import partial

import numpy as np

from scripts import rapport_defensif as rd
from scripts import sonde_derniere_ligne as dl
from scripts import suivi_lateral as sl
from scripts import suivi_reel as sr
from scripts.graines_validation import check_series
from scripts.sonde_ligne_reelle import interval
from v2engine.couloirs import WIDE_EDGE_M
from v2engine.situation import DEFENSE_PLACEE

SETTLED = frozenset({"build_up", "create", "finish"})  # phases du suivi réel comparées à la défense placée du moteur
LANES = ((10.0, "axe"), (WIDE_EDGE_M, "demi-couloir"), (1e9, "couloir"))  # écart du ballon à l'axe (m)
AXIS, HALF, WIDE = (label for _, label in LANES)
BACK, TEAM = "largeur des défenseurs", "largeur de l'équipe"
ALL, PLACED = "toutes situations", "défense placée"
KINDS = ("quatre", "cinq ou plus")
MIN_CELL = 30


def lane(side: float) -> str:
    return next(label for limit, label in LANES if abs(side) <= limit)


def where(zone: str, side_label: str, situation: str) -> str:
    return f"{zone}, {side_label}, {situation}"


class WidthReader(dl.LineReader):
    """Relevé de la dernière ligne, plus les deux largeurs. `settled` : défense placée à cet instant."""

    def __init__(self, split=None) -> None:
        super().__init__(split)
        self.settled = False

    def _instant(self, ball, defenders, others) -> None:
        super()._instant(ball, defenders, others)
        zone = rd.band(ball[0])
        if zone not in dl.ZONES:
            return
        backs = [d for d in defenders if d.back]
        if len(backs) >= 4 and all(b.seen for b in backs):
            self._width(BACK, KINDS[len(backs) > 4], zone, ball[1], backs)
        if len(defenders) == 10:
            self._width(TEAM, "toutes", zone, ball[1], defenders)
            if all(d.seen for d in defenders):
                self._width(TEAM, "détectés", zone, ball[1], defenders)

    def _width(self, measure: str, kind: str, zone: str, side: float, men: list) -> None:
        left, right = min(men, key=lambda m: m.side), max(men, key=lambda m: m.side)
        parts = self.split(rd._other(self.team), {left.key, right.key}) if self.split else None
        for situation in (ALL, PLACED)[:1 + self.settled]:
            base = f"{measure}|{where(zone, lane(side), situation)}|{kind}"
            self.cells[f"{base}|n"] += 1.0
            self.cells[f"{base}|total"] += right.side - left.side
            for key, sign in ((left.key, -1.0), (right.key, 1.0)) if parts is not None else ():
                for term, metres in zip(dl.TERMS, parts[key][1]):
                    label = f"{term} : {parts[key][2]}" if term in (dl.ROLE, dl.WAY) else term
                    self.cells[f"{base}|{label}"] += sign * metres


# --- Moteur -----------------------------------------------------------------------------------------------------------


class SlideProbe(dl.LineProbe):
    """Observateur du moteur : largeurs (termes de `LineProbe`), coulissement et demi-tours (`suivi_lateral`)."""

    def __init__(self) -> None:
        super().__init__()
        self.reader = WidthReader(self.split)
        self.lateral = sl.Observer(0.1)

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        if holder is not None:
            seen = Counter(self.intent[p.name][3] for p in players
                           if p.team != holder.team and p.poste != "GK" and p.name in self.intent)
            self.reader.settled = bool(seen) and seen.most_common(1)[0][0] == DEFENSE_PLACEE
        super().__call__(now_s, players, ball, scoring_team)
        self.lateral.bloc = self.bloc
        self.lateral.intent = {name: (i[0], i[3]) for name, i in self.intent.items()}
        self.lateral(now_s, players, ball, scoring_team)


def play(i: int, duration_minutes: float = 90.0) -> dict:
    probe = SlideProbe()
    avoid = dl.match.avoid_teammates
    dl.match.avoid_teammates = probe.avoid(avoid)
    try:
        out = rd.play(i, duration_minutes, probe=probe)
    finally:
        dl.match.avoid_teammates = avoid
    return {**out, "coulissement": probe.lateral.slides.result(), "ligne 6": probe.lateral.six.result(), "demi-tours": probe.lateral.turns(),
            "contrôle": [probe.gaps[0], round(probe.gaps[1], 6)]}


# --- Réel -------------------------------------------------------------------------------------------------------------


class RealLateral:
    """Coulissement et demi-tours du suivi réel. Un joueur hors de l'image (position estimée) est perdu de vue ; le coulissement
    est relevé aussi avec les positions estimées (`everyone`) : la caméra garde plutôt les joueurs qui suivent le ballon."""

    def __init__(self, step_s: float, sample_s: float = sl.SAMPLE_S) -> None:
        self.step_s, self.sample_s = step_s, sample_s
        self.slides, self.everyone = sl.Slides(), sl.Slides()
        self.trackers = {sl.RAW: sl.Tracker(step_s), sl.SMOOTH: sl.Tracker(step_s, True)}
        self.next_s = 0.0
        self.last: float | None = None
        self.known: set[str] = set()

    def reset(self) -> None:
        self.slides.reset()
        self.everyone.reset()
        self._lose(self.known)
        self.known.clear()
        self.next_s, self.last = 0.0, None

    def _lose(self, keys) -> None:
        for tracker in self.trackers.values():
            for key in keys:
                tracker.lose(key)

    def feed(self, t: float, team: str, ball, players: list, half_width: float) -> None:
        """`players` : joueurs de champ (`suivi_reel.Player`), dans le repère fixe du terrain."""
        if self.last is not None and not 0.5 * self.step_s < t - self.last < 1.5 * self.step_s:
            self.reset()
        self.last = t
        present = {p.id for p in players if p.detected}
        for p in players:
            if p.detected:
                label = f"{'attaque' if p.team == team else 'défend'}|{sl.near(math.dist((p.x, p.y), ball))}"
                for tracker in self.trackers.values():
                    tracker.feed(t, p.id, (p.x, p.y), label)
        self._lose(self.known - present)
        self.known = present
        if t + 1e-9 >= self.next_s:
            self.next_s = t + self.sample_s
            for slides, all_seen in ((self.slides, False), (self.everyone, True)):
                slides.feed(t, team, ball[1] - half_width,
                            {p.id: (p.y - half_width, all_seen or p.detected, None, None) for p in players if p.team != team})

    def result(self) -> dict:
        return {"coulissement": self.slides.result(), "coulissement, tous": self.everyone.result(), "demi-tours": {name: tracker.result() for name, tracker in self.trackers.items()}}


def skillcorner(match_id: str) -> dict:
    pitch, reader, lateral, team, period = sr.skillcorner_match(match_id), WidthReader(), RealLateral(0.1), None, None
    half = pitch.width_m / 2.0
    for frame in sr.read_skillcorner(match_id):
        if frame.period != period:
            reader.reset()
            lateral.reset()
            period, team = frame.period, None
        keepers = {p.id for p in frame.players if p.role == "GK"}
        holder = next((p for p in frame.players if p.id == frame.holder), None) if frame.holder else None
        quiet = frame.phase in (None, "set_play")
        reader.settled = frame.phase in SETTLED
        if holder is None:
            reader.step(frame.time_s, None, None, False, None, [], [], False)
        else:
            side = rd._other(holder.team)
            defenders, attackers = rd.real_view(frame, side, pitch.length_m, pitch.width_m, keepers)
            ball = None if frame.ball is None else (frame.ball[0] if side == sr.HOME else pitch.length_m - frame.ball[0],
                                                    frame.ball[1] - half)
            reader.step(frame.time_s, holder.id, holder.team, holder.id in keepers, ball, defenders, attackers, quiet)
        if quiet or frame.ball is None:
            lateral.reset()
            team = None
            continue
        team = holder.team if holder is not None else team
        if team is not None:
            lateral.feed(frame.time_s, team, frame.ball, [p for p in frame.players if p.id not in keepers], half)
    return {"match": match_id, **reader.result(half), **lateral.result()}


def metrica(game: int) -> dict:
    """Contrôle : tous les joueurs sont suivis, sans postes ni phases. Équipe au ballon lue dans les événements."""
    folder, name = sr.DATA_DIR / "metrica", f"Sample_Game_{game}/Sample_Game_{game}_RawEventsData.csv"
    if (folder / name).exists():
        text = (folder / name).read_text(encoding="utf-8-sig")
    else:
        text = zipfile.ZipFile(folder / "sample-data-master.zip").read(f"sample-data-master/data/{name}").decode("utf-8-sig")
    events = [(int(e["Start Frame"]), e["Type"], e["Team"].lower()) for e in csv.DictReader(text.splitlines())]
    starts, set_pieces = [e[0] for e in events], [e[0] for e in events if e[1] == "SET PIECE"]
    lateral, keepers, period, half = RealLateral(0.2, 1.0), set(), None, sr.METRICA_WIDTH_M / 2.0
    for n, frame in enumerate(sr.read_metrica(game), start=1):
        if frame.period != period:
            lateral.reset()
            period, keepers = frame.period, set()
            for team, side in ((sr.HOME, min), (sr.AWAY, max)):
                keepers |= {side((p for p in frame.players if p.team == team), key=lambda p: p.x).id}
        if n % 5:
            continue
        k, s = bisect.bisect_right(starts, n) - 1, bisect.bisect_right(set_pieces, n) - 1
        if frame.ball is None or k < 0 or events[k][1] not in ("PASS", "RECOVERY", "SHOT", "CARRY") \
                or (s >= 0 and n - set_pieces[s] <= rd.SET_PIECE_S * sr.METRICA_FPS):
            lateral.reset()
            continue
        lateral.feed(frame.time_s, events[k][2], frame.ball, [p for p in frame.players if p.id not in keepers], half)
    return {**rd.metrica(game, WidthReader()), **lateral.result()}


# --- Lecture : coulissement -------------------------------------------------------------------------------------------

BANDS = tuple(sl.stratum(m) for m in sl.STRATA_M)
N, BALL, MAN, PLACE, CAUGHT, MIDWAY, RATIO = range(len(sl.FIELDS))
MIN_COVER = 0.5  # part du réel couverte par les cases d'au moins `MIN_CELL` cas


def slide_table(rows: list[dict], keys: list[tuple], pick=lambda parts: True, source: str = "coulissement") -> np.ndarray:
    """(matchs, cases, champs). Une case : (déplacement, côté au départ, retard ou None pour tous) ; `pick` filtre la clé."""
    out = np.zeros((len(rows), len(keys), len(sl.FIELDS)))
    for i, r in enumerate(rows):
        for key, values in r[source].items():
            band, side, late = (parts := key.split("|"))[:3]
            if pick(parts):
                for k, wanted in enumerate(keys):
                    if wanted[:2] == (band, side) and wanted[2] in (None, late):
                        out[i, k] += values
    return out


def followed(cells: np.ndarray, weight: np.ndarray, w: np.ndarray) -> np.ndarray:
    """(tirages, champs) : mètres divisés par ceux du ballon dans chaque case, puis moyenne des cases au poids `weight`."""
    total = np.tensordot(w, cells, axes=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.nansum(total / total[:, :, BALL:BALL + 1] * (weight / weight.sum())[None, :, None], axis=1)


def against_real(engine: list[dict], real: list[dict], sides=sl.SIDES, source: str = "coulissement") -> dict | None:
    """Suivi (moteur, réel) par tirage, à déplacement du ballon et côté égaux, poids du réel ; None sans lecture possible."""
    keys = [(b, s, None) for b in BANDS for s in sides]
    e, r = slide_table(engine, keys), slide_table(real, keys, source=source)
    counts = e[:, :, N].sum(axis=0), r[:, :, N].sum(axis=0)
    kept = np.minimum(*counts) >= MIN_CELL
    cover = counts[1][kept].sum() / max(counts[1].sum(), 1.0)
    if cover < MIN_COVER:
        return None
    weight = r[:, kept, BALL].sum(axis=0)
    a, b = followed(e[:, kept], weight, dl.weights_of(len(engine), 1)), followed(r[:, kept], weight, dl.weights_of(len(real), 2))
    return {"cas": (int(counts[0].sum()), int(counts[1].sum())), "couverture": cover, "moteur": a[:, MAN], "réel": b[:, MAN],
            "mi-temps": (a[0, MIDWAY], b[0, MIDWAY])}


def between(before: list[dict], after: list[dict], sides=("faible",), pick=lambda parts: True) -> dict:
    """Après moins avant, matchs appariés : écart brut du suivi, puis à cases égales (poids communs aux deux séries), partagé
    entre la place et le rattrapage du retard."""
    if [r["match"] for r in before] != [r["match"] for r in after]:
        raise ValueError("séries non appariées")
    keys = [(b, s, late) for b in BANDS for s in sides for late in sl.LATES]
    cells = slide_table(before, keys, pick), slide_table(after, keys, pick)
    counts = [c[:, :, N].sum(axis=0) for c in cells]
    kept = np.minimum(*counts) >= MIN_CELL
    w, weight = dl.weights_of(len(before), 3), sum(c[:, kept, BALL].sum(axis=0) for c in cells)
    raw = [(lambda total: total / total[:, BALL:BALL + 1])(w @ c.sum(axis=1)) for c in cells]
    equal = [followed(c[:, kept], weight, w) for c in cells]
    return {"cas": tuple(int(c.sum()) for c in counts), "couverture": sum(c[kept].sum() for c in counts) / sum(c.sum() for c in counts),
            "avant": raw[0][0, MAN], "après": raw[1][0, MAN], "brut": raw[1] - raw[0], "égal": equal[1] - equal[0]}


def catching(out: dict) -> str:
    """Issue de DEC-267 sur le rattrapage à cases égales, côté faible ; elle ne décide que si le réel ne tranche pas."""
    if out["couverture"] < MIN_COVER:
        return rd.NO_READING
    value, raw = interval(out["égal"][:, CAUGHT]), out["brut"][0, MAN]
    if value[1] <= 0.0 <= value[2]:
        return "écart de composition" if abs(value[0]) < 0.5 * abs(raw) else "ambigu"
    return "retard vers la place" if value[2] < 0.0 and value[0] <= 0.5 * raw < 0.0 else "ambigu"


def line_six(rows: list[dict], sides=sl.SIDES) -> float:
    """Ligne 6 de la porte 2 : moyenne des suivis de chaque joueur."""
    cells = [r["ligne 6"][s] for r in rows for s in sides if s in r["ligne 6"]]
    return sum(c[1] for c in cells) / sum(c[0] for c in cells)


SPLIT = "non tranché : les lectures réelles se contredisent"


def decided(seen: tuple[str, tuple], everyone: tuple[str, tuple], control: float) -> str:
    """D-09 : `seen` (joueurs à l'image) et `everyone` (positions estimées comprises) donnent la même issue, et l'écart
    central de Metrica (`control`) a le même signe ; un accord dans ± 20 % ne demande pas de signe."""
    if seen[0] != everyone[0]:
        return SPLIT
    return SPLIT if seen[0].startswith("ÉCART") and seen[1][0] * control <= 0.0 else seen[0]


def verdict(engine: np.ndarray, real: np.ndarray) -> tuple[str, tuple[float, float, float]]:
    """Trois issues (DEC-267) : écart relatif au réel, ± 20 %, intervalle entier d'un côté."""
    gap = interval(engine / real - 1.0)
    if gap[1] > rd.TOLERANCE or gap[2] < -rd.TOLERANCE:
        return f"ÉCART SIGNALÉ, {'plus' if gap[0] > 0.0 else 'moins'} que le réel", gap
    return ("ordre de grandeur" if -rd.TOLERANCE <= gap[1] and gap[2] <= rd.TOLERANCE else "non tranché"), gap


# --- Lecture : largeur ------------------------------------------------------------------------------------------------


def width(rows: list[dict], measure: str, place: str, kinds, seed: int) -> tuple[int, np.ndarray]:
    n, _, sums = dl.shares(rows, measure, place, kinds)
    w = dl.weights_of(len(rows), seed)
    with np.errstate(invalid="ignore", divide="ignore"):
        return int(n.sum()), (w @ sums[:, 0]) / (w @ n)


def stretch(rows: list[dict], measure: str, zone: str, situation: str, kinds, seed: int) -> tuple[np.ndarray, np.ndarray] | None:
    """(largeur en couloir moins largeur dans l'axe, largeur en couloir), par tirage ; None à moins de `MIN_CELL` instants."""
    (n, axis), (m, wide) = (width(rows, measure, where(zone, name, situation), kinds, seed) for name in (AXIS, WIDE))
    return None if min(n, m) < MIN_CELL else (wide - axis, wide)


def stretching(engine, real) -> str:
    """Règle de DEC-273 : la vraie équipe s'étire de l'axe au couloir, la nôtre se tasse et y est plus étroite."""
    if engine is None or real is None:
        return rd.NO_READING
    ours, actual, gap = interval(engine[0]), interval(real[0]), interval(engine[1] - real[1])
    if actual[1] > 0.0 and ours[2] < 0.0 and gap[2] < 0.0:
        return "DÉFAUT RETENU"
    return "close : elle s'étire aussi" if min(ours[1], actual[1]) > 0.0 and gap[2] >= 0.0 else "ni défaut ni clôture : propriétaire"


def stretch_parts(engine: list[dict], real: list[dict], measure: str, zone: str, situation: str, kinds) -> tuple[np.ndarray, list[str], np.ndarray]:
    """Tassement en trop (m) : variation réelle moins la nôtre, et ses parts, terme par terme ; leur somme est l'excès."""
    axis, wide = (dl.excess_parts(engine, real, measure, where(zone, name, situation), kinds) for name in (AXIS, WIDE))
    names = sorted({*axis[1], *wide[1]})
    column = lambda side, name: side[2][:, side[1].index(name)] if name in side[1] else np.zeros(len(side[0]))  # noqa: E731
    return axis[0] - wide[0], names, np.stack([column(axis, n) - column(wide, n) for n in names], axis=1)


# --- Lecture : demi-tours ---------------------------------------------------------------------------------------------

CAMPS = ("défend", "attaque")
CLASSES = tuple((camp, label) for camp in CAMPS for _, label in sl.NEAR_M)
TIME, TURNS = 0, 1


def turn_table(rows: list[dict], reading: str) -> np.ndarray:
    """(matchs, camp x distance au ballon, rôle neuf ?, place retournée ?, [secondes, demi-tours])."""
    out = np.zeros((len(rows), len(CLASSES), 2, 2, 2))
    for i, r in enumerate(rows):
        for key, value in r["demi-tours"][reading].items():
            camp, label, role, place, what = key.split("|")
            out[i, CLASSES.index((camp, label)), int(role == "rôle neuf"), int(place == "place retournée"), int(what == "demi-tours")] += value
    return out


def turn_rates(engine: list[dict], real: list[dict], reading: str, camps=CAMPS) -> tuple[np.ndarray, np.ndarray]:
    """Demi-tours par joueur et par 90 min de ballon en jeu (moteur, réel), à camp et distance au ballon égaux, temps du réel."""
    picked = [i for i, c in enumerate(CLASSES) if c[0] in camps]
    e, r = (turn_table(rows, reading)[:, picked].sum(axis=(2, 3)) for rows in (engine, real))
    share = r[:, :, TIME].sum(axis=0) / r[:, :, TIME].sum()
    totals = np.tensordot(dl.weights_of(len(engine), 1), e, axes=1), np.tensordot(dl.weights_of(len(real), 2), r, axes=1)
    return tuple((t[:, :, TURNS] / t[:, :, TIME] * 5400.0) @ share for t in totals)


EVENTS = {"rôle changé": 2, "place retournée": 3}  # axes de `turn_table`


def chance(rows: list[dict], reading: str) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    """Par événement : (part des demi-tours qui le suivent, part du temps)."""
    total = np.tensordot(dl.weights_of(len(rows), 1), turn_table(rows, reading), axes=1)
    out = {}
    for name, axis in EVENTS.items():
        side = np.moveaxis(total, axis, 1).sum(axis=(2, 3))
        out[name] = side[:, 1, TURNS] / side[:, :, TURNS].sum(axis=1), side[:, 1, TIME] / side[:, :, TIME].sum(axis=1)
    return out


def beyond_chance(engine: list[dict], real: list[dict], reading: str, other_equal: bool = True) -> dict[str, np.ndarray]:
    """Par événement : demi-tours en plus de la cadence sans lui, par joueur et par 90 min, à camp et distance au ballon égaux,
    temps du réel (comme `turn_rates`). `other_equal` : l'autre événement tenu égal aussi (lecture qui décide)."""
    share = turn_table(real, reading).sum(axis=(0, 2, 3))[:, TIME]
    total = np.tensordot(dl.weights_of(len(engine), 1), turn_table(engine, reading), axes=1)  # (tirages, cases, rôle, place, 2)
    out = {}
    for name, axis in EVENTS.items():
        cells = np.moveaxis(total, axis, 2)  # (tirages, cases, événement ?, l'autre ?, 2)
        if not other_equal:
            cells = cells.sum(axis=3, keepdims=True)
        with np.errstate(invalid="ignore", divide="ignore"):
            extra = cells[:, :, 1, :, TURNS] - cells[:, :, 0, :, TURNS] / cells[:, :, 0, :, TIME] * cells[:, :, 1, :, TIME]
        out[name] = np.nansum(extra, axis=2) / total[..., TIME].sum(axis=(2, 3)) * 5400.0 @ (share / share.sum())
    return out


def turning_cause(excess: np.ndarray, extra: dict[str, np.ndarray]) -> tuple[str, tuple, tuple]:
    """Règle de DEC-273 : un tiers au moins de l'excès au réel en borne basse, et devant l'autre événement."""
    first, second = sorted(extra, key=lambda name: -extra[name][0])
    part, ahead = interval(extra[first] / excess), interval(extra[first] - extra[second])
    ok = interval(excess)[1] > 0.0 and part[1] >= dl.THIRD and ahead[1] > 0.0
    return f"{'CAUSE NOMMÉE' if ok else 'AUCUNE CAUSE NOMMÉE'} : {first}", part, ahead


# --- Rapport ----------------------------------------------------------------------------------------------------------


def _slides(engine, old, real) -> list[str]:
    text, sc = dl._text, real["skillcorner"]
    lines = ["1. Coulissement : part du déplacement du ballon suivie (5 s, 8 m ou plus)",
             f"  contrôle, ligne 6 de la porte 2 : {line_six(engine):.4f}, côté faible {line_six(engine, ('faible',)):.4f}"
             f" ; porte 1 : {line_six(old):.4f} et {line_six(old, ('faible',)):.4f}"]
    for label, sides in (("côté faible", ("faible",)), ("côté fort", ("fort",)), ("deux côtés", sl.SIDES)):
        found = []
        for name, rows, source in (("SkillCorner, à l'image", sc, "coulissement"), ("SkillCorner, positions estimées comprises", sc, "coulissement, tous"),
                                   ("Metrica (contrôle)", real["metrica"], "coulissement")):
            out = against_real(engine, rows, sides, source)
            if out is None:
                lines.append(f"  {label}, {name} : {rd.NO_READING}")
                continue
            found.append(verdict(out["moteur"], out["réel"]))
            lines.append(f"  {label}, {name} : moteur {text(interval(out['moteur']), '')}, réel {text(interval(out['réel']), '')}, écart "
                         f"{text(found[-1][1], '%')} : {found[-1][0]} (cas {out['cas'][0]} et {out['cas'][1]}, cases couvertes {out['couverture']:.0%} ; "
                         f"trajet du ballon fait à mi-temps : {out['mi-temps'][0]:.0%} et {out['mi-temps'][1]:.0%})")
        if len(found) == 3:
            lines.append(f"  {label} -> {decided(found[0], found[1], found[2][1][0])}")
    for name, source in (("SkillCorner", sc), ("Metrica", real["metrica"])):
        for band in BANDS:
            for side in sl.SIDES:
                a, b = (slide_table(rows, [(band, side, None)]).sum(axis=0)[0] for rows in (engine, source))
                if min(a[N], b[N]) >= MIN_CELL:
                    lines.append(f"    {name}, ballon {band}, côté {side} : {a[MAN] / a[BALL]:.3f} contre {b[MAN] / b[BALL]:.3f} (place "
                                 f"{a[PLACE] / a[BALL]:.3f}) ; {a[N]:.0f} et {b[N]:.0f} cas")
    lines.append("   Contre la porte 1 (matchs appariés) : suivi = place + rattrapage du retard")
    for label, sides in (("côté faible", ("faible",)), ("côté fort", ("fort",)), ("deux côtés", sl.SIDES)):
        out = between(old, engine, sides)
        lines.append(f"  {label} : {out['avant']:.4f} -> {out['après']:.4f} ; brut {_four(out['brut'][:, MAN])} ; à cases égales "
                     f"{_four(out['égal'][:, MAN])} = place {_four(out['égal'][:, PLACE])} + rattrapage {_four(out['égal'][:, CAUGHT])}"
                     f"{' : ' + catching(out) if sides == ('faible',) else ''}")
        for role in (sl.SAME, sl.CHANGED, sl.OTHER):
            out = between(old, engine, sides, lambda parts, role=role: parts[3] == role)
            lines.append(f"    {role} (cas {out['cas'][0]} et {out['cas'][1]}) : brut {_four(out['brut'][:, MAN])} ; à cases égales : place "
                         f"{_four(out['égal'][:, PLACE])}, rattrapage {_four(out['égal'][:, CAUGHT])}")
    return lines


def _widths(engine, real) -> list[str]:
    text, sc = dl._text, real["skillcorner"]
    lines = ["2. Largeur (m) selon la place du ballon : axe (10 m ou moins), demi-couloir, couloir extérieur"]
    for measure, kinds in ((TEAM, ("toutes",)), (TEAM, ("détectés",)), (BACK, KINDS), (BACK, KINDS[:1]), (BACK, KINDS[1:])):
        for zone in dl.ZONES:
            for situation in (PLACED, ALL):
                lines.append(f"  {measure} ({', '.join(kinds)}), ballon à {zone}, {situation}")
                for name in (AXIS, HALF, WIDE):
                    place = where(zone, name, situation)
                    (n, e), (m, r) = width(engine, measure, place, kinds, 1), width(sc, measure, place, kinds, 2)
                    lines.append(f"    {name} : {rd.NO_READING} ({n} et {m})" if min(n, m) < MIN_CELL else
                                 f"    {name} : {text(interval(e))} contre {text(interval(r))} ; écart {text(interval(e - r))} ; {n} et {m} instants")
                e, r = stretch(engine, measure, zone, situation, kinds, 1), stretch(sc, measure, zone, situation, kinds, 2)
                if e is None or r is None:
                    continue
                lines.append(f"    couloir moins axe : {text(interval(e[0]))} contre {text(interval(r[0]))} : {stretching(e, r)}")
                excess, names, parts = stretch_parts(engine, sc, measure, zone, situation, kinds)
                grouped, sums = dl.mechanisms(names, parts)
                lines.append(f"      tassement en trop {text(interval(excess))} : " + " ; ".join(
                    f"{grouped[k]} {sums[0, k]:+.2f}" for k in np.argsort(-np.abs(sums[0]))))
                lines.append("      " + dl.named(excess, names, parts))
    lines.append("  Metrica (contrôle), équipe entière, toutes situations")
    for zone in dl.ZONES:
        found = [width(real["metrica"], TEAM, where(zone, name, ALL), ("toutes",), 2) for name in (AXIS, WIDE)]
        lines.append(f"    ballon à {zone} : axe {found[0][1][0]:.2f}, couloir {found[1][1][0]:.2f} ({found[0][0]} et {found[1][0]} instants)")
    return lines


def _turns(engine, old, real) -> list[str]:
    text, sc = dl._text, real["skillcorner"]
    lines = ["3. Demi-tours par joueur de champ et par 90 min de ballon en jeu, à camp et distance au ballon égaux"]
    for reading in (sl.SMOOTH, sl.RAW):
        for label, camps in (("tous", CAMPS), ("défend", CAMPS[:1]), ("attaque", CAMPS[1:])):
            for name, source in (("SkillCorner", sc), ("Metrica", real["metrica"])):
                e, r = turn_rates(engine, source, reading, camps)
                issue, gap = verdict(e, r)
                lines.append(f"  {reading}, {label}, {name} : {text(interval(e), '')} contre {text(interval(r), '')} ; écart {text(gap, '%')} : {issue}")
        for k, (camp, label) in enumerate(CLASSES):
            cells = [turn_table(rows, reading)[:, k].sum(axis=(0, 1, 2)) for rows in (engine, sc, real["metrica"])]
            lines.append(f"    {reading}, {camp}, {label} : " + " ; ".join(
                f"{who} {c[TURNS] / c[TIME] * 5400.0:.0f} ({c[TIME] / 60.0:.0f} min)" for who, c in zip(("moteur", "SkillCorner", "Metrica"), cells)))
        lines.append(f"    {reading}, porte 1 : {text(interval(turn_rates(old, sc, reading)[0]), '')}")
        excess = np.subtract(*turn_rates(engine, sc, reading))
        for event, (turns, share) in chance(engine, reading).items():
            lines.append(f"    {reading}, « {event} » dans la seconde avant : {text(interval(turns), '%')} des demi-tours, {text(interval(share), '%')} du temps")
        for equal in (True, False):
            extra = beyond_chance(engine, sc, reading, equal)
            cause, part, ahead = turning_cause(excess, extra)
            lines.append(f"      en plus du hasard, l'autre événement {'tenu égal (décide)' if equal else 'laissé libre'} : " + " ; ".join(
                f"{event} {text(interval(x), '')}, {text(interval(x / excess), '%')} de l'excès" for event, x in extra.items()))
            lines.append(f"      {cause}, {text(part, '%')} (un tiers exigé), avance {text(ahead, '')}")
    return lines


def _four(draws: np.ndarray) -> str:
    return "{:+.4f} [{:+.4f} ; {:+.4f}]".format(*interval(draws))


def report(engine: list[dict], old: list[dict], real: dict[str, list[dict]]) -> str:
    head = [f"{len(engine)} matchs, porte 1 {len(old)}, réel {len(real['skillcorner'])} SkillCorner et {len(real['metrica'])} Metrica",
            f"contrôle des places : {sum(r['contrôle'][0] for r in engine)} cibles recalculées, plus grand écart "
            f"{max(r['contrôle'][1] for r in engine)} m"]
    return "\n".join([*head, "", *_slides(engine, old, real), "", *_widths(engine, real), "", *_turns(engine, old, real)])


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="action", required=True)
    one, two, three = sub.add_parser("jouer"), sub.add_parser("reel"), sub.add_parser("lire")
    one.add_argument("matchs", type=int)
    one.add_argument("--debut", type=int, default=0)
    one.add_argument("--minutes", type=float, default=90.0)
    for p in (one, two):
        p.add_argument("--processus", type=int, default=1)
        p.add_argument("--json", required=True)
    for name in ("moteur", "porte1", "reel"):
        three.add_argument(name)
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if args.action == "lire":
        print(report(rd._load(args.moteur)["matchs"], rd._load(args.porte1)["matchs"], rd._load(args.reel)))
        return
    started = time.perf_counter()
    if args.action == "reel":
        with ProcessPoolExecutor(args.processus) as pool:
            out = {"skillcorner": list(pool.map(skillcorner, sr.skillcorner_ids())), "metrica": list(pool.map(metrica, sr.METRICA_GAMES))}
    else:
        check_series(args.debut, args.matchs)
        with ProcessPoolExecutor(max(1, min(args.processus, args.matchs))) as pool:
            out = {"matchs": list(pool.map(partial(play, duration_minutes=args.minutes), range(args.debut, args.debut + args.matchs)))}
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)
    print(f"durée {(time.perf_counter() - started) / 60.0:.1f} min", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
