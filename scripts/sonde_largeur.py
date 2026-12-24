r"""Largeur de la forme sans ballon : courbe réelle, puis essais à blanc (V2, ticket v2-realisme/L197).

Lecture seule, sans tirage. Mêmes instants et mêmes lecteurs que `scripts.sonde_coulissement`. Règles : fiche du ticket.
1. Courbe : distance à l'axe du joueur de champ le plus excentré de chaque côté (côté du ballon, côté opposé), selon la
   distance du ballon à l'axe, ballon à 25-40 m ou 40-70 m, en défense placée ; au moteur, les joueurs et leurs places.
2. Paires de voisins de la dernière ligne (quatre défenseurs dont deux centraux) : central-central, central-latéral.
3. Garde de l'axe (D-16) : part des places posées à 1 m de l'axe par `bloc._SLIDE_AXIS_M`.
Essais à blanc : une valeur du moteur est changée pendant le match, dans le processus de mesure seulement.

Usage (PC) :
  réel : .venv\Scripts\python.exe -m scripts.sonde_largeur reel --processus 18 --json reel.json
  moteur : .venv\Scripts\python.exe -m scripts.sonde_largeur jouer 36 --debut 200 --processus 18 [--centraux M] [--rentree K] --json essai.json
  courbe : .venv\Scripts\python.exe -m scripts.sonde_largeur courbe reel.json [moteur.json]
  essai : .venv\Scripts\python.exe -m scripts.sonde_largeur comparer base.json essai.json reel.json coulissement.json
(`coulissement.json` : relevé réel de `scripts.sonde_coulissement reel`, `mesures/L54b2b-reel.json`)"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from functools import partial

import numpy as np

from scripts import rapport_defensif as rd
from scripts import sonde_coulissement as sc
from scripts import sonde_derniere_ligne as dl
from scripts import suivi_reel as sr
from scripts.graines_validation import check_series
from scripts.sonde_ligne_reelle import interval
from v2engine import bloc as bloc_module

STEP_M = 5.0  # pas de la courbe selon la distance du ballon à l'axe (réglage d'instrument)
STRONG, WEAK = "côté du ballon", "côté opposé"
SIDES = (STRONG, WEAK)
MEN, PLACES = "joueurs", "places"
FIELDS = ("n", "b", "bb", STRONG, "b" + STRONG, WEAK, "b" + WEAK)  # sommes d'une droite des moindres carrés, par côté
CEILINGS_M = (1.5, 2.8)  # rapprochements dont le plafond est calculé à positions inchangées (m sur le terrain, DEC-275)
CENTRAL, OUTER = "central-central", "central-latéral"
FIT, CHECK = "ajustement", "vérification"


def reach(sides: list[float], ball_side: float) -> tuple[float, float]:
    """Distance à l'axe du joueur le plus excentré, côté du ballon puis côté opposé (négative : personne de ce côté)."""
    sign = math.copysign(1.0, ball_side)
    out = [s * sign for s in sides]
    return max(out), -min(out)


def widest_if_closer(backs: list, centrals: set[str], metres: float) -> float:
    """Plus grand écart entre voisins si les deux centraux extérieurs se rapprochaient de `metres` chacun, sans rien d'autre :
    ce que donnerait l'essai si les joueurs suivaient entièrement leur place. Deux centraux à moins de deux fois `metres` se
    croiseraient : l'écart est lu après tri, comme dans tout le relevé."""
    sides = {b.key: b.side for b in backs}
    inner = sorted((k for k in sides if k in centrals), key=sides.get)
    if len(inner) >= 2:
        sides[inner[0]] += metres
        sides[inner[-1]] -= metres
    order = sorted(sides.values())
    return max(b - a for a, b in zip(order, order[1:]))


class CurveReader(sc.WidthReader):
    """Relevé des largeurs, plus la courbe par côté, les paires de voisins et la garde de l'axe."""

    def __init__(self, split=None) -> None:
        super().__init__(split)
        self.centrals: set[str] = set()

    def _instant(self, ball, defenders, others) -> None:
        super()._instant(ball, defenders, others)
        zone = rd.band(ball[0])
        if zone not in dl.ZONES:
            return
        if len(defenders) == 10:
            self._curve(MEN, zone, ball[1], [d.side for d in defenders], all(d.seen for d in defenders))
            if self.split is not None:
                shape = [p[1][0] for p in self.split(rd._other(self.team), {d.key for d in defenders}).values()]
                self._curve(PLACES, zone, ball[1], shape, True)
                self.cells["garde de l'axe|n"] += len(shape)
                self.cells["garde de l'axe|posées"] += sum(abs(abs(s) - bloc_module._SLIDE_AXIS_M) < 1e-6 for s in shape)
        backs = sorted((d for d in defenders if d.back), key=lambda d: d.side)
        if len(backs) < 4 or not all(b.seen for b in backs):
            return
        where = "axe" if abs(ball[1]) <= sc.LANES[0][0] else "hors de l'axe"
        inside = sum(b.key in self.centrals for b in backs)
        cell = f"écart|{zone}|{where}|{min(inside, 3)} centraux"
        self.cells[f"{cell}|n"] += 1.0
        self.cells[f"{cell}|m"] += rd.widest_gap(backs)
        for moved in CEILINGS_M:
            self.cells[f"{cell}|m, centraux rapprochés de {moved:g}"] += widest_if_closer(backs, self.centrals, moved)
        if len(backs) == 4 and inside == 2:
            parts = self.split(rd._other(self.team), {b.key for b in backs}) if self.split else None
            for a, b in zip(backs, backs[1:]):
                inner = (a.key in self.centrals) + (b.key in self.centrals)
                if inner:
                    base = f"paire|{zone}|{where}|{CENTRAL if inner == 2 else OUTER}"
                    self.cells[f"{base}|n"] += 1.0
                    self.cells[f"{base}|m"] += b.side - a.side
                    if parts is not None:  # les places des deux mêmes joueurs, dans le même ordre
                        self.cells[f"{base}|places"] += parts[b.key][1][0] - parts[a.key][1][0]

    def _curve(self, who: str, zone: str, ball_side: float, sides: list[float], seen: bool) -> None:
        strong, weak = reach(sides, ball_side)
        b = abs(ball_side)
        values = (1.0, b, b * b, strong, b * strong, weak, b * weak)
        for situation in (sc.ALL, sc.PLACED)[:1 + self.settled]:
            for variant in ("toutes", "détectés")[:1 + seen]:
                base = f"courbe|{who}|{zone}|{situation}|{variant}|{int(b // STEP_M)}"
                for field, value in zip(FIELDS, values):
                    self.cells[f"{base}|{field}"] += value


# --- Moteur -----------------------------------------------------------------------------------------------------------


class CurveProbe(sc.SlideProbe):
    def __init__(self) -> None:
        super().__init__()
        self.reader = CurveReader(self.split)

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        self.reader.centrals = {p.name for p in players if p.poste == "DC"}
        super().__call__(now_s, players, ball, scoring_team)
        self.reader.cells["tirs"] = float(len(self.trace.shots))


@contextmanager
def tried(centrals_m: float | None = None, tuck: float | None = None):
    """Essai à blanc : `centrals_m`, rapprochement de chaque central vers l'axe dans la forme sans ballon (m) ; `tuck`, rentrée
    du côté opposé (`bloc.SLIDE_FAR_TUCK`)."""
    table, kept = bloc_module.ROLE_PLACE_WITHOUT_BALL, bloc_module.SLIDE_FAR_TUCK
    before = table["défenseur central"]
    try:
        if centrals_m is not None:
            table["défenseur central"] = (0.0, -centrals_m)
        if tuck is not None:
            bloc_module.SLIDE_FAR_TUCK = tuck
        yield
    finally:
        table["défenseur central"], bloc_module.SLIDE_FAR_TUCK = before, kept


def play(i: int, duration_minutes: float = 90.0, centrals_m: float | None = None, tuck: float | None = None) -> dict:
    probe_class = sc.SlideProbe
    sc.SlideProbe = CurveProbe
    try:
        with tried(centrals_m, tuck):
            return sc.play(i, duration_minutes)
    finally:
        sc.SlideProbe = probe_class


# --- Réel -------------------------------------------------------------------------------------------------------------


def skillcorner(match_id: str) -> dict:
    """Comme `sonde_coulissement.skillcorner`, sans le coulissement ni les demi-tours."""
    pitch, reader, period = sr.skillcorner_match(match_id), CurveReader(), None
    half = pitch.width_m / 2.0
    for frame in sr.read_skillcorner(match_id):
        if frame.period != period:
            reader.reset()
            period = frame.period
        holder = next((p for p in frame.players if p.id == frame.holder), None) if frame.holder else None
        if holder is None:
            reader.step(frame.time_s, None, None, False, None, [], [], False)
            continue
        reader.settled = frame.phase in sc.SETTLED
        reader.centrals = {p.id for p in frame.players if "CB" in p.role}
        keepers = {p.id for p in frame.players if p.role == "GK"}
        side = rd._other(holder.team)
        defenders, attackers = rd.real_view(frame, side, pitch.length_m, pitch.width_m, keepers)
        ball = None if frame.ball is None else (frame.ball[0] if side == sr.HOME else pitch.length_m - frame.ball[0],
                                                frame.ball[1] - half)
        reader.step(frame.time_s, holder.id, holder.team, holder.id in keepers, ball, defenders, attackers,
                    frame.phase in (None, "set_play"))
    return {"match": match_id, "largeur du terrain": pitch.width_m, **reader.result(half)}


def metrica(game: int) -> dict:
    return {**rd.metrica(game, CurveReader()), "largeur du terrain": sr.METRICA_WIDTH_M}


# --- Lecture : courbe -------------------------------------------------------------------------------------------------


def curve(rows: list[dict], who: str, zone: str, situation: str, variant: str = "toutes") -> np.ndarray:
    """(matchs, pas de 5 m, champs)."""
    bins = int(math.ceil(40.0 / STEP_M))
    out = np.zeros((len(rows), bins, len(FIELDS)))
    prefix = f"courbe|{who}|{zone}|{situation}|{variant}|"
    for i, r in enumerate(rows):
        for key, value in r["partage"].items():
            if key.startswith(prefix):
                step, field = key[len(prefix):].split("|")
                out[i, int(step), FIELDS.index(field)] += value
    return out


def slope(cells: np.ndarray, w: np.ndarray, side: str) -> np.ndarray:
    """Pente (m par m d'écart du ballon à l'axe) de la distance à l'axe, droite des moindres carrés, par tirage de matchs."""
    n, b, bb, y, by = (w @ cells[:, :, FIELDS.index(f)].sum(axis=1) for f in ("n", "b", "bb", side, "b" + side))
    return (n * by - b * y) / (n * bb - b * b)


def pair_lines(rows: list[dict]) -> list[str]:
    """Écart moyen entre voisins (joueurs, puis leurs places au moteur), quatre défenseurs dont deux centraux."""
    lines, w = [], dl.weights_of(len(rows), 1)
    for zone in dl.ZONES:
        for where in ("axe", "hors de l'axe"):
            for pair in (CENTRAL, OUTER):
                n, m, p = (np.array([r["partage"].get(f"paire|{zone}|{where}|{pair}|{f}", 0.0) for r in rows]) for f in ("n", "m", "places"))
                if n.sum() >= sc.MIN_CELL:
                    lines.append(f"    ballon à {zone}, {where}, {pair} : {dl._text(interval((w @ m) / (w @ n)))}"
                                 + (f", places {dl._text(interval((w @ p) / (w @ n)))}" if p.any() else "") + f" ({n.sum():.0f})")
    return lines


def split_gap(rows: list[dict], zone: str, where: str, w: np.ndarray, field: str = "m", kinds=(0, 1, 2, 3)) -> np.ndarray:
    cells = lambda r, f: sum(r["partage"].get(f"écart|{zone}|{where}|{k} centraux|{f}", 0.0) for k in kinds)  # noqa: E731
    return ratio(rows, lambda r: cells(r, field), lambda r: cells(r, "n"), w)


def ceiling_lines(rows: list[dict]) -> list[str]:
    """Plus grand écart entre voisins et baisse à positions inchangées (pas une borne : fiche du ticket)."""
    w, lines = dl.weights_of(len(rows), 1), []
    for zone in dl.ZONES:
        for where in ("axe", "hors de l'axe"):
            now = split_gap(rows, zone, where, w)
            lines.append(f"    ballon à {zone}, {where} : {dl._text(interval(now))} ; baisse à positions inchangées " + " ; ".join(
                f"{m:g} m par central {dl._text(interval(now - split_gap(rows, zone, where, w, f'm, centraux rapprochés de {m:g}')))}" for m in CEILINGS_M))
        both = lambda r, f, zone=zone: sum(v for k, v in r["partage"].items() if k.startswith(f"écart|{zone}|") and k.endswith(f"|{f}"))  # noqa: E731
        lines.append(f"    ballon à {zone}, tout : " + " ; ".join(f"{m:g} m par central, baisse à positions inchangées " + dl._text(interval(
            ratio(rows, lambda r: both(r, "m") - both(r, f"m, centraux rapprochés de {m:g}"), lambda r: both(r, "n"), w))) for m in CEILINGS_M))
    return lines


def side_lines(engine: list[dict], real: list[dict]) -> list[str]:
    """Du ballon dans l'axe (10 m ou moins) au couloir (20 m et plus, au pas de la courbe) : ce que fait chaque côté."""
    lines = ["Variation de l'axe au couloir (m), par côté, défense placée : réel, moteur (joueurs, places)"]
    first, last = int(sc.LANES[0][0] / STEP_M), int(20.0 / STEP_M)
    for zone in dl.ZONES:
        for side in SIDES:
            f = FIELDS.index(side)
            out = []
            for rows, who, seed in ((real, MEN, 2), (engine, MEN, 1), (engine, PLACES, 1)):
                cells = np.tensordot(dl.weights_of(len(rows), seed), curve(rows, who, zone, sc.PLACED), axes=1)
                axis, wide = cells[:, :first].sum(axis=1), cells[:, last:].sum(axis=1)
                out.append((axis[:, f] / axis[:, 0], wide[:, f] / wide[:, 0]))
            lines.append(f"  ballon à {zone}, {side} : " + " ; ".join(
                f"{name} {a[0]:.1f} -> {b[0]:.1f}, {dl._text(interval(b - a))}" for name, (a, b) in zip(("réel", "joueurs", "places"), out)))
            lines.append(f"    écart au réel en couloir : joueurs {dl._text(interval(out[1][1] - out[0][1]))}, places "
                         f"{dl._text(interval(out[2][1] - out[0][1]))} ; variation manquante : joueurs "
                         f"{dl._text(interval((out[0][1] - out[0][0]) - (out[1][1] - out[1][0])))}, places "
                         f"{dl._text(interval((out[0][1] - out[0][0]) - (out[2][1] - out[2][0])))}")
    return lines


def curve_lines(rows: list[dict], who: str, zone: str, situation: str, variant: str = "toutes") -> list[str]:
    cells = curve(rows, who, zone, situation, variant)
    total, w = cells.sum(axis=0), dl.weights_of(len(rows), 1)
    if total[:, 0].sum() < sc.MIN_CELL:
        return [f"    {who} : {rd.NO_READING}"]
    lines = [f"    {who}, {side} : " + " ; ".join(
        f"{k * STEP_M:.0f}-{(k + 1) * STEP_M:.0f} m {t[FIELDS.index(side)] / t[0]:.1f}" for k, t in enumerate(total) if t[0] >= sc.MIN_CELL)
        + f" | pente {dl._text(interval(slope(cells, w, side)), '')}" for side in SIDES]
    return [*lines, "    instants : " + " ; ".join(f"{t[0]:.0f}" for t in total if t[0] >= sc.MIN_CELL)]


def report(real: dict[str, list[dict]], engine: list[dict] | None = None) -> str:
    skill = real["skillcorner"]
    groups = [(f"SkillCorner, {len(skill)} matchs", skill), (f"SkillCorner, {FIT} (rang pair)", skill[0::2]),
              (f"SkillCorner, {CHECK} (rang impair)", skill[1::2]), ("Metrica", real["metrica"])]
    if engine:
        groups.append((f"moteur, {len(engine)} matchs", engine))
    lines = ["Distance à l'axe (m) du joueur le plus excentré, selon la distance du ballon à l'axe"]
    for zone in dl.ZONES:
        for name, rows in groups:
            for situation in (sc.PLACED, sc.ALL):
                if name == "Metrica" and situation == sc.PLACED:
                    continue
                lines.append(f"  ballon à {zone}, {situation}, {name}")
                for who in (MEN, PLACES)[:1 + (rows is engine)]:
                    lines += curve_lines(rows, who, zone, situation)
    lines += ["Voisins de la dernière ligne, quatre défenseurs dont deux centraux", "  réel", *pair_lines(skill)]
    if engine:
        n, posed = (sum(r["partage"].get(f"garde de l'axe|{f}", 0.0) for r in engine) for f in ("n", "posées"))
        lines += ["  moteur", *pair_lines(engine), "  moteur, plus grand écart entre voisins", *ceiling_lines(engine), "", *side_lines(engine, skill), "",
                  f"Garde de l'axe (D-16) : {posed / n:.1%} des places posées à 1 m de l'axe ({n:.0f} places relevées)"]
    return "\n".join(lines)


# --- Lecture : essai contre base --------------------------------------------------------------------------------------

WITNESSES = (  # (nom, clé des sommes, en part ?)
    ("trou de plus de 18 m, ballon à 25-40 m", "trou de plus de 18 m entre deux voisins, ballon à 25-40 m | détectés", True),
    ("trou de plus de 18 m, ballon à 40-70 m", "trou de plus de 18 m entre deux voisins, ballon à 40-70 m | détectés", True),
    ("attaquant seul en couloir (5 m), ballon à 25-40 m",
     "attaquant sans ballon à 25-40 m, couloir extérieur, libre à 5 m, ballon à 25-40 m | toutes", True),
    ("attaquant seul dans l'axe (5 m), ballon à 25-40 m",
     "attaquant sans ballon à 25-40 m, axe, libre à 5 m, ballon à 25-40 m | toutes", True),
    ("axe devant la surface vide, ballon à 25-40 m", "axe devant la surface vide, ballon à 25-40 m | toutes", True),
    ("défenseur qui traîne, ballon à 25-40 m", f"{rd.PRIMARY[1][1]} | détectés", True),
    ("hors-jeu par match", "hors-jeu sifflés par match", False),
    ("buts hors contre son camp par match", "buts hors contre son camp par match", False))


def ratio(rows: list[dict], top, bottom, w: np.ndarray) -> np.ndarray:
    """Moyenne pondérée par les instants, par tirage de matchs."""
    return (w @ np.array([top(r) for r in rows], dtype=float)) / (w @ np.array([bottom(r) for r in rows], dtype=float))


def widest(rows: list[dict], zone: str, w: np.ndarray) -> np.ndarray:
    """Plus grand écart moyen entre deux défenseurs voisins (m), lignes à quatre et à cinq."""
    cells = lambda r, f: sum(r["partage"].get(f"{dl.GAP}|{zone}|{kind}|{f}", 0.0) for kind in sc.KINDS)  # noqa: E731
    return ratio(rows, lambda r: cells(r, "total"), lambda r: cells(r, "n"), w)


def change(before: np.ndarray, after: np.ndarray, unit: str = " m") -> str:
    return f"{dl._text(interval(before), unit)} -> {dl._text(interval(after), unit)} ; différence {dl._text(interval(after - before), unit)}"


def compare(before: list[dict], after: list[dict], real: dict[str, list[dict]]) -> str:
    """Mêmes matchs, base puis essai. Les règles de décision sont à la fiche du ticket ; ici, seulement les mesures."""
    if [r["match"] for r in before] != [r["match"] for r in after]:
        raise ValueError("séries non appariées : pas les mêmes matchs")
    skill, both = real["skillcorner"], (before, after)
    w, v = dl.weights_of(len(before), 1), dl.weights_of(len(skill), 2)
    lines = [f"{len(before)} matchs appariés", "Plus grand écart entre deux défenseurs voisins"]
    for zone in dl.ZONES:
        x, y = (widest(rows, zone, w) for rows in both)
        lines.append(f"  ballon à {zone} : {change(x, y)} ; baisse {dl._text(interval(x - y))} ; réel {dl._text(interval(widest(skill, zone, v)))}")
    for zone in dl.ZONES:
        for where in ("axe", "hors de l'axe"):
            for label, kinds in (("toutes lignes", (0, 1, 2, 3)), ("trois centraux", (3,))):
                x, y, z = (split_gap(rows, zone, where, k, kinds=kinds) for rows, k in ((before, w), (after, w), (skill, v)))
                lines.append(f"  ballon à {zone}, {where}, {label} : {change(x, y)} ; réel {dl._text(interval(z))}")
    lines.append("Voisins, quatre défenseurs dont deux centraux")
    for zone in dl.ZONES:
        for where in ("axe", "hors de l'axe"):
            for pair in (CENTRAL, OUTER):
                field = lambda r, f, base=f"paire|{zone}|{where}|{pair}|": r["partage"].get(base + f, 0.0)  # noqa: E731
                x, y, z = (ratio(rows, lambda r: field(r, "m"), lambda r: field(r, "n"), k) for rows, k in ((before, w), (after, w), (skill, v)))
                lines.append(f"  ballon à {zone}, {where}, {pair} : {change(x, y)} ; réel {dl._text(interval(z))}")
    lines.append("Largeur de l'équipe, défense placée")
    for zone in dl.ZONES:
        for name in (sc.AXIS, sc.HALF, sc.WIDE):
            x, y, z = (sc.width(rows, sc.TEAM, sc.where(zone, name, sc.PLACED), ("toutes",), k)[1] for rows, k in ((before, 1), (after, 1), (skill, 2)))
            lines.append(f"  ballon à {zone}, {name} : {change(x, y)} ; réel {dl._text(interval(z))} ; écart au réel {dl._text(interval(x - z))} -> {dl._text(interval(y - z))}")
        x, y, z = (sc.stretch(rows, sc.TEAM, zone, sc.PLACED, ("toutes",), k)[0] for rows, k in ((before, 1), (after, 1), (skill, 2)))
        lines.append(f"  ballon à {zone}, couloir moins axe : {change(x, y)} ; réel {dl._text(interval(z))}")
    lines.append("Part du déplacement du ballon suivie en 5 s, contre le réel")
    for side in sc.sl.SIDES:
        for name, source in (("à l'image", "coulissement"), ("positions estimées comprises", "coulissement, tous")):
            out = [sc.against_real(rows, real["coulissement"], (side,), source) for rows in both]
            lines.append(f"  côté {side}, {name} : {out[0]['moteur'][0]:.3f} -> {out[1]['moteur'][0]:.3f} ; écart au réel " + " -> ".join(
                f"{dl._text(sc.verdict(o['moteur'], o['réel'])[1], '%')}" for o in out))
    lines.append("Témoins")
    for name, key, share in WITNESSES:
        top, bottom = (lambda r: r["sommes"][key][0]), (lambda r: r["sommes"][key][1] if share else 1.0)
        x, y = (ratio(rows, top, bottom, w) for rows in both)
        lines.append(f"  {name} : {change(x, y, '%' if share else '')}")
    x, y = (ratio(rows, lambda r: r["partage"]["tirs"], lambda r: 1.0, w) for rows in both)
    lines.append(f"  tirs par match : {change(x, y, '')}")
    for name, rows in (("base", before), ("essai", after)):
        turns = sc.turn_rates(rows, real["coulissement"], sc.sl.SMOOTH)[0]
        n, posed = (sum(r["partage"].get(f"garde de l'axe|{f}", 0.0) for r in rows) for f in ("n", "posées"))
        lines.append(f"  {name} : demi-tours {turns[0]:.0f} par joueur et par 90 min ; garde de l'axe {posed / n:.2%} des places")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="action", required=True)
    one, two, three = sub.add_parser("jouer"), sub.add_parser("reel"), sub.add_parser("courbe")
    four = sub.add_parser("comparer")
    one.add_argument("matchs", type=int)
    one.add_argument("--debut", type=int, default=0)
    one.add_argument("--minutes", type=float, default=90.0)
    one.add_argument("--centraux", type=float, help="essai : rapprochement de chaque central vers l'axe (m, forme sans ballon)")
    one.add_argument("--rentree", type=float, help="essai : rentrée du côté opposé, à la place de bloc.SLIDE_FAR_TUCK")
    for p in (one, two):
        p.add_argument("--processus", type=int, default=1)
        p.add_argument("--json", required=True)
    three.add_argument("reel")
    three.add_argument("moteur", nargs="?")
    for name in ("base", "essai", "reel", "coulissement"):
        four.add_argument(name)
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if args.action == "courbe":
        print(report(rd._load(args.reel), rd._load(args.moteur)["matchs"] if args.moteur else None))
        return
    if args.action == "comparer":
        base, trial, real = rd._load(args.base), rd._load(args.essai), rd._load(args.reel)
        print(f"base {base['essai']} ; essai {trial['essai']}")
        print(compare(base["matchs"], trial["matchs"], {**real, "coulissement": rd._load(args.coulissement)["skillcorner"]}))
        return
    started = time.perf_counter()
    if args.action == "reel":
        with ProcessPoolExecutor(args.processus) as pool:
            out = {"skillcorner": list(pool.map(skillcorner, sr.skillcorner_ids())), "metrica": list(pool.map(metrica, sr.METRICA_GAMES))}
    else:
        check_series(args.debut, args.matchs)
        run = partial(play, duration_minutes=args.minutes, centrals_m=args.centraux, tuck=args.rentree)
        with ProcessPoolExecutor(max(1, min(args.processus, args.matchs))) as pool:
            out = {"matchs": list(pool.map(run, range(args.debut, args.debut + args.matchs))),
                   "essai": {"centraux": args.centraux, "rentrée": args.rentree}}
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)
    print(f"durée {(time.perf_counter() - started) / 60.0:.1f} min", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
