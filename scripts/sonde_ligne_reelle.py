r"""Hauteur de la dernière ligne sans ballon, moteur contre football réel (V2, ticket v2-realisme/L196), moteur inchangé.

Lecture seule, sans tirage. Mêmes instants et mêmes lecteurs que `scripts.rapport_defensif` (toutes les 0,5 s, ballon tenu
par un joueur de champ adverse, coups de pied arrêtés exclus) ; le rapport défensif complet est relevé en même temps.
Définitions, hypothèses et règles de lecture : fiche du ticket. Tous les seuils sont des réglages d'instrument.

Hauteur de la ligne, deux définitions : « métier » (médiane des défenseurs de métier, au moins quatre, tous à l'image) et
« quatre derniers » (médiane des quatre joueurs de champ les plus proches de leur but, sans postes : la seule possible sur
Metrica). Variantes d'information : positions estimées comprises ; possession adverse d'au moins `SETTLED_S`.

Au moteur, l'écart au réel se partage en sept termes qui s'additionnent (`TERMS`), par tranche de 5 m du ballon. La variable
de pression est celle du moteur (`pressure_share` : 1 porteur pressé, − 1 libre), sa pente est mesurée à distance de ballon
égale (`pressure_slope`). Le terme « porteur plus souvent pressé » est la part due aux situations (D-77), pas à la règle.
Les places du moteur sont comparées à des joueurs réels, dont les places sont inconnues : la part de la règle est donc
donnée entre deux bornes (joueurs réels exactement à leur place ; aussi loin d'elle que les nôtres).

Essai à blanc (`--part`) : la part du ballon suivie par la ligne est remplacée pendant le match, dans le processus de mesure
seulement ; aucun fichier du moteur ne change.

Usage (PC) :
  moteur : .venv\Scripts\python.exe -m scripts.sonde_ligne_reelle jouer 100 --debut 100 --processus 18 --json moteur.json
  réel : .venv\Scripts\python.exe -m scripts.sonde_ligne_reelle reel --processus 18 --json reel.json
  rapport : .venv\Scripts\python.exe -m scripts.sonde_ligne_reelle lire moteur.json reel.json
  deux moteurs : .venv\Scripts\python.exe -m scripts.sonde_ligne_reelle comparer avant.json apres.json reel.json"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import json
import statistics
import sys
import time
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import partial

import numpy as np

from scripts import rapport_defensif as rd
from scripts import suivi_reel as sr
from scripts.graines_validation import check_series
from scripts.sonde_hauteur_ligne import ball_term
from v2engine import bloc as bloc_module
from v2engine.defense import own_goal
from v2engine.situation import DEFENSE_PLACEE

BAND_M = 5.0
BANDS = tuple(range(10, 95, 5))  # tranches de distance du ballon au but défendu, de 10 à 95 m
FIT = BANDS[:12]  # 10 à 70 m : droite de la règle ; au-delà, lue à part (M2)
NEAR = (25, 30, 35)  # lecture principale : ballon à 25-40 m (D-86)
GROUPS = {"10-25 m": (10, 15, 20), "25-40 m": NEAR, "40-70 m": (40, 45, 50, 55, 60, 65), "70-95 m": (70, 75, 80, 85, 90)}
PRESSED_M, FREE_M = 3.0, 9.0  # copie des seuils du moteur au L196 : la mesure ne bouge pas si le moteur change
SETTLED_S = 5.0
TRIED = 0.63  # part du ballon essayée (DEC-269), pour la ligne recalculée sans réaction des joueurs
LINE_BIN_M = 2.0
FIELDS = ("n", "b", "y", "x", "bb", "by", "bx", "xy", "xx", "base", "press", "line", "place", "seen_place",
          "capped", "at_ball", "still")
F = {name: i for i, name in enumerate(FIELDS)}
CRAFT, LAST4 = "métier", "quatre derniers"
CRAFT_ALL, CRAFT_SETTLED = "métier, positions estimées comprises", "métier, possession de 5 s ou plus"
TERMS = ("règle du ballon, contre joueurs réels à pression neutre", "force de la règle de pression", "plafonds (attaquant, ballon) et plancher",
         "porteur plus souvent pressé qu'au réel (situations)", "place des défenseurs par rapport à la ligne", "situation mal perçue", "joueurs par rapport à leur place")
RULE, SITUATIONS = slice(0, 3), 3  # règle et plafonds ; situations
DRAWS = 2000


def pressure_share(gap_m: float) -> float:
    """Variable de pression du moteur : 1 si le défenseur le plus proche est à 3 m ou moins du porteur, − 1 à 9 m ou plus."""
    return 1.0 - 2.0 * min(max((gap_m - PRESSED_M) / (FREE_M - PRESSED_M), 0.0), 1.0)


class LineReader(rd.Reader):
    """Relevé du rapport défensif, plus la hauteur de la ligne. `terms(équipe, défenseurs)` : termes du moteur (terme du
    ballon, pression, ligne, médiane des places, médiane des places dans la situation perçue), None au réel."""

    def __init__(self, terms=None) -> None:
        super().__init__()
        self.terms = terms
        self.cells: dict[str, list[float]] = defaultdict(lambda: [0.0] * len(FIELDS))
        self.empties: dict[str, list[int]] = defaultdict(lambda: [0, 0])
        self.carrier: rd.Man | None = None
        self.team: str | None = None  # équipe au ballon
        self.since: float | None = None  # début de sa possession

    def reset(self) -> None:
        super().reset()
        self.team = self.since = None

    def step(self, t, holder, team, keeper, ball, defenders, attackers, quiet) -> None:
        if quiet:  # coup de pied arrêté : la possession repart après lui, au moteur comme au réel
            self.team = self.since = None
        elif holder is not None:
            if team != self.team:
                self.team, self.since = team, t
            self.carrier = next((a for a in attackers if a.key == holder), None)
        super().step(t, holder, team, keeper, ball, defenders, attackers, quiet)

    def _instant(self, ball, defenders, others) -> None:
        super()._instant(ball, defenders, others)
        depth = ball[0]
        band = int(depth // BAND_M) * int(BAND_M)
        if band not in BANDS or len(defenders) < 8:
            return
        carrier = self.carrier or rd.Man("ballon", *ball)  # Metrica : porteur inconnu, lu au ballon
        near = min(defenders, key=carrier.gap)
        x, sure = pressure_share(carrier.gap(near)), carrier.seen and near.seen
        backs = [d for d in defenders if d.back]
        last = sorted(defenders, key=lambda d: d.depth)[:4]
        if len(backs) >= 4:
            y = statistics.median(b.depth for b in backs)
            terms = self.terms(rd._other(self.team), {b.key for b in backs}) if self.terms else None
            self._add(CRAFT_ALL, band, depth, y, x, terms)
            if sure and all(b.seen for b in backs):
                self._add(CRAFT, band, depth, y, x, terms)
                if self.since is not None and self.now - self.since >= SETTLED_S:
                    self._add(CRAFT_SETTLED, band, depth, y, x, terms)
            if all(d.seen for d in defenders):
                empty = not any(rd.ZONE14_DEPTH_M[0] <= d.depth <= rd.ZONE14_DEPTH_M[1]
                                and abs(d.side) <= rd.ZONE14_HALF_WIDTH_M for d in defenders)
                cell = self.empties[f"{band}|{int(y // LINE_BIN_M) * int(LINE_BIN_M)}"]
                cell[0] += 1
                cell[1] += empty
        if sure and all(d.seen for d in last):
            self._add(LAST4, band, depth, statistics.median(d.depth for d in last), x, None)

    def _add(self, name: str, band: int, b: float, y: float, x: float, terms) -> None:
        cell = self.cells[f"{name}|{band}"]
        for i, v in enumerate((1.0, b, y, x, b * b, b * y, b * x, x * y, x * x, *(terms or ()))):
            cell[i] += v

    def result(self, half_width: float) -> dict:
        return {**super().result(half_width), "lignes": {k: [round(v, 4) for v in c] for k, c in self.cells.items()},
                "axe": dict(self.empties)}


class LineProbe(rd.EngineProbe):
    """Observateur du moteur : ballon lu par `Bloc.update` au moment où il cale la ligne, puis termes à chaque relevé."""

    def __init__(self) -> None:
        super().__init__()
        self.reader = LineReader(self.line_terms)
        self.ball_x, self.ball_y = 0.0, 0.0

    def bloc_update(self, real):
        inner = super().bloc_update(real)
        probe = self

        def wrapped(bloc, players, ball, *args, **kwargs):
            probe.ball_x, probe.ball_y = ball.position.x, ball.position.y
            return inner(bloc, players, ball, *args, **kwargs)
        return wrapped

    def line_terms(self, team: str, names: set[str]) -> tuple[float, ...]:
        goal, bloc = own_goal(team).x, self.bloc
        mine = [p for p in self.players if p.name in names]
        ball = self.ball_position
        places = [abs(bloc.reference(p, ball, DEFENSE_PLACEE, self.now_s).x - goal) for p in mine]
        seen = [abs(bloc.reference(p, ball, self.intent.get(p.name, (None,) * 4)[3] or DEFENSE_PLACEE, self.now_s).x - goal)
                for p in mine]
        base, press, line = ball_term(team, self.ball_x, self.ball_y), bloc.release_pressure.get(team, 0.0), bloc.lines[team]
        ball_depth = bloc_module._progress(team, self.ball_x)
        tried = ball_term(team, self.ball_x, self.ball_y) + (TRIED - bloc_module.BLOCK_SHIFT[0]) * (ball_depth - bloc_module._CENTER.x) + press
        return (base, press, line, statistics.median(places), statistics.median(seen), float(line < base + press - 1e-6),
                float(line >= ball_depth - 1e-6), min(tried, line) if tried < base + press else line)

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        self.ball_position = ball.position
        super().__call__(now_s, players, ball, scoring_team)


def play(i: int, duration_minutes: float = 28.8, follow: float | None = None) -> dict:
    """`follow` : part du ballon suivie par la ligne sans ballon, essai à blanc (sans elle : le moteur tel quel)."""
    real = bloc_module.BLOCK_SHIFT
    try:
        if follow is not None:
            bloc_module.BLOCK_SHIFT = (follow, real[1])
        probe = LineProbe()
        out = rd.play(i, duration_minutes, probe=probe)
        out["sommes"].update({"tirs par match": [len(probe.trace.shots), 1], "buts par match": [len(probe.trace.goals), 1]})
        return out
    finally:
        bloc_module.BLOCK_SHIFT = real


def skillcorner(match_id: str) -> dict:
    return rd.skillcorner(match_id, LineReader())


def metrica(game: int) -> dict:
    return rd.metrica(game, LineReader())


# --- Lecture --------------------------------------------------------------------------------------------------------


def table(rows: list[dict], name: str) -> np.ndarray:
    """Sommes par match : (matchs, tranches, champs)."""
    empty = [0.0] * len(FIELDS)
    return np.array([[r["lignes"].get(f"{name}|{b}", empty) for b in BANDS] for r in rows])


def resample(cells: np.ndarray, seed: int, draws: int = DRAWS) -> np.ndarray:
    """Sommes totales (première ligne : l'échantillon), puis `draws` tirages de matchs avec remise."""
    n = len(cells)
    weights = np.vstack([np.ones(n), np.random.default_rng(seed).multinomial(n, [1.0 / n] * n, size=draws)])
    return np.tensordot(weights, cells, axes=1)


def means(total: np.ndarray, field: str) -> np.ndarray:
    with np.errstate(invalid="ignore", divide="ignore"):
        return total[..., F[field]] / total[..., F["n"]]


def _index(bands) -> list[int]:
    return [BANDS.index(b) for b in bands]


def pressure_slope(total: np.ndarray, bands) -> np.ndarray:
    """Pente de la ligne sur la variable de pression (m), à distance de ballon égale : une seule pente pour les tranches
    demandées, distance du ballon retirée linéairement dans chaque tranche."""
    c = total[:, _index(bands)]
    n = np.where(c[..., F["n"]] > 0, c[..., F["n"]], np.nan)

    def cov(product: str, a: str, b: str) -> np.ndarray:
        return c[..., F[product]] - c[..., F[a]] * c[..., F[b]] / n
    with np.errstate(invalid="ignore", divide="ignore"):
        bb, bx = cov("bb", "b", "b"), cov("bx", "b", "x")
        xy = cov("xy", "x", "y") - bx * cov("by", "b", "y") / bb
        xx = cov("xx", "x", "x") - bx * bx / bb
        return np.nansum(xy, axis=1) / np.nansum(xx, axis=1)


def decompose(engine: np.ndarray, real: np.ndarray, bands=NEAR) -> tuple[np.ndarray, np.ndarray]:
    """Écart moyen moteur − réel (m), tranches de 5 m à poids égal, et ses sept termes : (tirages,), (tirages, 7)."""
    k = _index(bands)
    e = {f: means(engine, f)[:, k] for f in ("y", "x", "base", "press", "line", "place", "seen_place")}
    y, x = means(real, "y")[:, k], means(real, "x")[:, k]
    slope = pressure_slope(real, bands)[:, None]
    parts = (e["base"] - (y - slope * x), e["press"] - slope * e["x"], e["line"] - e["base"] - e["press"], slope * (e["x"] - x), e["place"] - e["line"],
             e["seen_place"] - e["place"], e["y"] - e["seen_place"])
    return (e["y"] - y).mean(axis=1), np.stack([p.mean(axis=1) for p in parts], axis=1)


def interval(draws: np.ndarray) -> tuple[float, float, float]:
    """Valeur de l'échantillon (premier tirage) et intervalle à 95 %."""
    return float(draws[0]), float(np.nanquantile(draws[1:], 0.025)), float(np.nanquantile(draws[1:], 0.975))


def axis_table(rows: list[dict]) -> np.ndarray:
    """(matchs, tranches principales, hauteur de ligne par 2 m, [instants, axe vide])."""
    out = np.zeros((len(rows), len(NEAR), 40, 2))
    for i, r in enumerate(rows):
        for key, cell in r["axe"].items():
            band, line = map(int, key.split("|"))
            if band in NEAR:
                out[i, NEAR.index(band), min(line // int(LINE_BIN_M), 39)] = cell
    return out


def axis_if_line_were_real(engine: np.ndarray, real: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Part de l'axe vide au moteur : telle quelle, puis avec la répartition réelle des hauteurs de ligne dans chaque
    tranche de ballon (tranches à poids égal), et part du réel couverte par des instants du moteur."""
    n, r = engine[..., 0], real[..., 0]
    share = np.divide(engine[..., 1], n, out=np.zeros_like(n), where=n > 0)
    now = (share * n).sum(axis=2) / n.sum(axis=2)
    shared = r * (n > 0)
    then = (share * shared).sum(axis=2) / shared.sum(axis=2)
    return now.mean(axis=1), then.mean(axis=1), (shared.sum(axis=2) / r.sum(axis=2)).mean(axis=1)


def fit_line(total: np.ndarray, slope: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Droite des joueurs, pression retirée, tranches de 10 à 70 m à poids égal : (hauteur ballon au centre, part du ballon
    suivie, plus grand écart d'une tranche à la droite)."""
    b, y = (v[:, _index(FIT)] for v in (means(total, "b") - bloc_module._CENTER.x, means(total, "y") - slope * means(total, "x")))
    db, dy = b - b.mean(axis=1, keepdims=True), y - y.mean(axis=1, keepdims=True)
    follow = (db * dy).sum(axis=1) / (db * db).sum(axis=1)
    height = y.mean(axis=1) - follow * b.mean(axis=1)
    return height, follow, np.abs(y - height[:, None] - follow[:, None] * b).max(axis=1)


def slopes(total: np.ndarray) -> np.ndarray:
    """Pente de la pression de chaque tranche, estimée par groupe de distances (`GROUPS`)."""
    return np.concatenate([np.repeat(pressure_slope(total, bands)[:, None], len(bands), axis=1) for bands in GROUPS.values()], axis=1)


def _text(value: tuple[float, float, float], unit: str = " m") -> str:
    if unit == "%":
        return f"{value[0]:.1%} [{value[1]:.1%} ; {value[2]:.1%}]"
    return f"{value[0]:.2f}{unit} [{value[1]:.2f} ; {value[2]:.2f}]"


def report(engine: list[dict], real: dict[str, list[dict]]) -> str:
    sc, mt = real["skillcorner"], real["metrica"]
    lines = [f"moteur : {len(engine)} matchs ; réel : SkillCorner {len(sc)}, Metrica {len(mt)}", "",
             "1. HAUTEUR DE LA LIGNE, ballon à 25-40 m : moteur moins réel (moyennes, trois tranches de 5 m à poids égal)"]
    totals = {}
    for name in (CRAFT, LAST4, CRAFT_ALL, CRAFT_SETTLED):
        e, r = resample(table(engine, name), 1), resample(table(sc, name), 2)
        totals[name] = e, r
        excess = interval((means(e, "y") - means(r, "y"))[:, _index(NEAR)].mean(axis=1))
        lines.append(f"  {name} : {_text(excess)}")
    m = resample(table(mt, LAST4), 3)
    e4 = totals[LAST4][0]
    gap = (means(e4, "y")[0] - means(m, "y")[0])[_index(NEAR)].mean()
    lines.append(f"  {LAST4}, contre Metrica : {gap:.2f} m ; par match : " + ", ".join(
        f"{(means(e4, 'y')[0] - means(t[None], 'y')[0])[_index(NEAR)].mean():.2f} m" for t in table(mt, LAST4)))
    e, r = totals[CRAFT]
    excess, parts = decompose(e, r)
    lines += ["", f"2. PARTAGE DE L'ÉCART ({CRAFT}, SkillCorner)"]
    for i, term in enumerate(TERMS):
        lines.append(f"  {term} : {_text(interval(parts[:, i]))}, part {_text(interval(parts[:, i] / excess), '%')}")
    rule, level = parts[:, RULE].sum(axis=1), excess - parts[:, SITUATIONS]
    lines += [f"  écart à pression égale (sans les situations) : {_text(interval(level))}",
              f"  règle et plafonds, borne basse (joueurs réels exactement à leur place) : {_text(interval(rule))}, part de l'écart "
              f"à pression égale {_text(interval(rule / level), '%')}, de l'écart total {_text(interval(rule / excess), '%')}",
              f"  règle et plafonds, borne haute (joueurs réels aussi loin de leur place que les nôtres) : {_text(interval(level))}"]
    lines += ["", "3. EFFET DE LA PRESSION SUR LA LIGNE, à distance de ballon égale (m entre neutre et pressé)"]
    for group, bands in GROUPS.items():
        lines.append(f"  ballon à {group} : réel {_text(interval(pressure_slope(r, bands)))} ({CRAFT}), "
                     f"{_text(interval(pressure_slope(totals[LAST4][1], bands)))} ({LAST4}), Metrica "
                     f"{pressure_slope(m, bands)[0]:.2f} m ; joueurs du moteur {_text(interval(pressure_slope(e, bands)))}, moins réel "
                     f"{_text(interval(pressure_slope(e, bands) - pressure_slope(r, bands)))} ; "
                     f"pression moyenne (− 1 libre, 1 pressé) réel {means(r, 'x')[0, _index(bands)].mean():.2f}, "
                     f"moteur {means(e, 'x')[0, _index(bands)].mean():.2f}")
    slope = slopes(r)
    height, follow, worst = fit_line(r, slope)
    engine_height, engine_follow, _ = fit_line(e, slopes(e))
    lines += ["", "4. RÈGLE RÉELLE, porteur ni pressé ni libre : hauteur = H + part x (ballon - 52,5)",
              f"  H {_text(interval(height))} ; part {_text(interval(follow), '')} ; plus grand écart d'une tranche {worst[0]:.2f} m",
              f"  M1, joueurs du moteur lus pareil : H {_text(interval(engine_height))} ; part {_text(interval(engine_follow), '')} ; part, "
              f"moteur moins réel {_text(interval(engine_follow - follow), '')} ; H, moteur moins réel {_text(interval(engine_height - height))}",
              "", "5. PAR TRANCHE DE BALLON (moyennes, m)"]
    neutral = means(r, "y") - slope * means(r, "x")
    for k, b in enumerate(BANDS):
        rule = height[0] + follow[0] * (means(r, "b")[0, k] - bloc_module._CENTER.x)
        lines.append(f"  {b}-{b + 5} m : réel {means(r, 'y')[0, k]:5.1f} (neutre {neutral[0, k]:5.1f}, droite {rule:5.1f}, "
                     f"{int(r[0, k, 0])} instants), quatre derniers {means(totals[LAST4][1], 'y')[0, k]:5.1f}, Metrica "
                     f"{means(m, 'y')[0, k]:5.1f} ({int(m[0, k, 0])}) ; moteur {means(e, 'y')[0, k]:5.1f} (quatre derniers "
                     f"{means(e4, 'y')[0, k]:5.1f}), terme du ballon {means(e, 'base')[0, k]:5.1f}, pression "
                     f"{means(e, 'press')[0, k]:+.1f}, ligne {means(e, 'line')[0, k]:5.1f}, places {means(e, 'place')[0, k]:5.1f}")
    lines += ["", f"  ligne plafonnée, ballon à 25-40 m : {means(e, 'capped')[0, _index(NEAR)].mean():.0%} des instants, dont par le ballon "
              f"{means(e, 'at_ball')[0, _index(NEAR)].mean():.0%} ; ligne recalculée à {TRIED}, positions inchangées : "
              f"{(means(e, 'line') - means(e, 'still'))[0, _index(NEAR)].mean():.2f} m plus bas"]
    now, then, cover = axis_if_line_were_real(resample(axis_table(engine), 4), resample(axis_table(sc), 5))
    actual = resample(axis_table(sc), 5).sum(axis=2)
    lines += ["", "6. AXE DEVANT LA SURFACE VIDE, ballon à 25-40 m (tranches à poids égal)",
              f"  moteur {_text(interval(now), '%')} ; avec les hauteurs de ligne réelles {_text(interval(then), '%')} ; rapport "
              f"{_text(interval(then / now), '')} ; réel {_text(interval((actual[..., 1] / actual[..., 0]).mean(axis=1)), '%')} ; "
              f"part du réel couverte {cover[0]:.1%}"]
    return "\n".join(lines)


COMPARED = ("hors-jeu sifflés par match", "tirs par match", "buts par match", "tir adverse en 10 s après ces pertes (part)",
            "ballons perdus, repris à 35 m ou moins de son but, par match")


def compare(before: list[dict], after: list[dict], real: dict[str, list[dict]]) -> str:
    """Après moins avant, mêmes matchs : les deux séries sont rééchantillonnées ensemble (différence appariée)."""
    if [r["match"] for r in before] != [r["match"] for r in after]:
        raise ValueError("séries non appariées : pas les mêmes matchs")
    r = resample(table(real["skillcorner"], CRAFT), 2)
    a, b = (resample(table(rows, CRAFT), 1) for rows in (before, after))
    near, low, wide = _index(NEAR), _index(GROUPS["10-25 m"]), _index(FIT)
    drop = means(a, "y")[:, near].mean(axis=1) - means(b, "y")[:, near].mean(axis=1)
    fake = axis_table(real["skillcorner"])
    empty = [axis_if_line_were_real(resample(axis_table(rows), 1), resample(fake, 2))[0] for rows in (before, after)]
    parts = [decompose(x, r)[1] for x in (a, b)]
    rule = [p[:, RULE].sum(axis=1) for p in parts]
    goal = [(means(x, "y") - means(r, "y"))[:, low].mean(axis=1) for x in (a, b)]
    miss = [np.abs(means(x, "y") - means(r, "y"))[:, wide].mean(axis=1) for x in (a, b)]
    excess = [(means(x, "y") - means(r, "y"))[:, near].mean(axis=1) for x in (a, b)]
    lines = [f"{len(before)} matchs appariés", "",
             f"DESCENTE des défenseurs, ballon à 25-40 m : {_text(interval(drop))}",
             f"AXE VIDE, ballon à 25-40 m : {_text(interval(empty[0]), '%')} -> {_text(interval(empty[1]), '%')} ; après / avant "
             f"{_text(interval(empty[1] / empty[0]), '')}", ""]
    for label, (x, y) in (("règle et plafonds, moins le réel (places), 25-40 m", rule), ("moteur moins réel, 25-40 m", excess),
                          ("moteur moins réel, 10-25 m", goal), ("écart absolu moyen au réel, 10-70 m", miss)):
        lines.append(f"{label} : {_text(interval(x))} -> {_text(interval(y))} ; différence {_text(interval(y - x))}")
    lines += ["", f"PARTAGE de l'écart, ballon à 25-40 m ; ligne plafonnée {means(a, 'capped')[0, near].mean():.0%} -> "
              f"{means(b, 'capped')[0, near].mean():.0%} des instants"]
    lines += [f"  {term} : {_text(interval(parts[0][:, i]))} -> {_text(interval(parts[1][:, i]))} ; différence "
              f"{_text(interval(parts[1][:, i] - parts[0][:, i]))}" for i, term in enumerate(TERMS)]
    lines += ["", "ligne par tranche de ballon, avant -> après (réel) : " + " ; ".join(
        f"{n}-{n + 5} m {means(a, 'y')[0, k]:.1f} -> {means(b, 'y')[0, k]:.1f} ({means(r, 'y')[0, k]:.1f})" for k, n in enumerate(BANDS)), ""]
    for key in COMPARED:
        cells = np.array([[row["sommes"][key] for row in rows] for rows in (before, after)], dtype=float)
        total = [resample(c, 1) for c in cells]
        x, y = (t[:, 0] / t[:, 1] for t in total)
        lines.append(f"{key} : {x[0]:.3f} -> {y[0]:.3f} ; différence {_text(interval(y - x), '')}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="action", required=True)
    one = sub.add_parser("jouer")
    one.add_argument("matchs", type=int)
    one.add_argument("--debut", type=int, default=0)
    one.add_argument("--part", type=float, help="essai à blanc : part du ballon suivie par la ligne sans ballon")
    two = sub.add_parser("reel")
    for p in (one, two):
        p.add_argument("--processus", type=int, default=1)
        p.add_argument("--json", required=True)
    three = sub.add_parser("lire")
    three.add_argument("moteur")
    three.add_argument("reel")
    four = sub.add_parser("comparer")
    for name in ("avant", "apres", "reel"):
        four.add_argument(name)
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):  # sortie redirigée sous Windows : « − » absent de cp1252
        sys.stdout.reconfigure(encoding="utf-8")
    if args.action == "lire":
        print(report(rd._load(args.moteur)["matchs"], rd._load(args.reel)))
        return
    if args.action == "comparer":
        before, after = rd._load(args.avant), rd._load(args.apres)
        print(f"part du ballon essayée : {before.get('part')} -> {after.get('part')} (None : le moteur tel quel)")
        print(compare(before["matchs"], after["matchs"], rd._load(args.reel)))
        return
    started = time.perf_counter()
    if args.action == "reel":
        with ProcessPoolExecutor(args.processus) as pool:
            out = {"skillcorner": list(pool.map(skillcorner, sr.skillcorner_ids())),
                   "metrica": list(pool.map(metrica, sr.METRICA_GAMES))}
    else:
        check_series(args.debut, args.matchs)
        with ProcessPoolExecutor(max(1, min(args.processus, args.matchs))) as pool:
            out = {"matchs": list(pool.map(partial(play, follow=args.part), range(args.debut, args.debut + args.matchs))),
                   "part": args.part}
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)
    print(f"durée {(time.perf_counter() - started) / 60.0:.1f} min", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
