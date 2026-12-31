"""Pression sur le joueur qui vient de recevoir une passe (V2, ticket v2-realisme/L206, DEC-353) : mêmes calculs dans 20 vrais matchs (SkillCorner) et
dans les nôtres. Lecture seule, moteur inchangé.

Une ligne par passe reçue d'un partenaire par un joueur de champ, hors premier ballon après un arrêt de jeu : distance de l'adversaire de champ le plus proche
à la prise du ballon, 1 s et 2 s après s'il l'a encore, et durée de la possession.

Usage :
  uv run python -m scripts.sonde_pression_porteur reel --json reel.json
  uv run python -m scripts.sonde_pression_porteur jouer 100 --debut 0 --processus 4 --json f.json
  uv run python -m scripts.sonde_pression_porteur lire --reel reel.json --base base.json --candidat cand.json"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import json
import math
import random
from concurrent.futures import ProcessPoolExecutor
from typing import NamedTuple

import numpy as np

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts import sonde_espace_receveur as se
from scripts import suivi_reel as sr
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from v2engine import match

STEPS = (0, 10, 20)  # images de 0,1 s après la prise du ballon
CLOSE_M = 2.0
BINS_M = ((0.0, 2.0), (2.0, 4.0), (4.0, 7.0), (7.0, 12.0), (12.0, math.inf))
DURATION_S = (1.42, 1.82)  # B1 : 1,62 s au réel, deux écarts-types entre vrais matchs de part et d'autre
KEEPS_CLOSE = 0.717  # A3 : borne basse de la part réelle (0,749) encore à 2 m ou moins après 1 s, départ à 0-2 m
DRAWS = 1000


class Row(NamedTuple):
    d0: float
    d1: float  # nan : il n'a plus le ballon
    d2: float
    duration_s: float


def closest(men: dict[str, se.Man], who: str) -> float:
    me = men[who]
    return min((se.gap(me, m) for m in men.values() if m.team != me.team and not m.keeper), default=math.nan)


# --- nos matchs ---------------------------------------------------------------------------------------------------------------

class Probe:
    """Observateur : appelé à chaque pas de 0,1 s."""

    def __init__(self) -> None:
        self.rows: list[Row] = []
        self.owner: str | None = None  # possession en cours
        self.camp: str | None = None  # équipe du dernier porteur ; None après un arrêt de jeu
        self.seen: dict[int, float] = {}
        self.steps, self.counted = 0, False

    def close(self) -> None:
        if self.owner is not None and self.counted:
            self.rows.append(Row(*(self.seen.get(k, math.nan) for k in STEPS), self.steps / 10.0))
        self.owner = None

    def __call__(self, now_s: float, players, ball, scoring_team) -> None:
        dead = ball.restart is not None or scoring_team is not None
        if dead or ball.holder != self.owner:
            self.close()
        if dead:
            self.camp = None
        if dead or ball.holder is None:
            return
        men = se.photo(players)
        me = men[ball.holder]
        if self.owner is None:
            self.owner, self.steps, self.seen = ball.holder, 0, {}
            self.counted = ball.receiving and self.camp == me.team and not me.keeper
            self.camp = me.team
        if self.steps in STEPS:
            self.seen[self.steps] = closest(men, ball.holder)
        self.steps += 1


def play(i: int, duration_minutes: float = 28.8) -> dict:
    clubs, probe = load_clubs(CLUBS_PATH, "Ligue 1"), Probe()
    random.seed(AUDIT_SEED + i)
    home, away = clubs[2 * i % len(clubs)], clubs[(2 * i + 1) % len(clubs)]  # affiche du banc : jouée en commun avec lui
    trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=probe)
    probe.close()
    return {"graine": i, "empreinte": fingerprint(trace), "score": [trace.home_goals, trace.away_goals], "réceptions": [list(r) for r in probe.rows]}


# --- suivi réel ---------------------------------------------------------------------------------------------------------------

def real(match_id: str) -> dict:
    frames = {f.number: {p.id: se.Man(p.team, p.x, p.y, p.role == "GK", p.detected) for p in f.players} for f in sr.read_skillcorner(match_id)}
    return {"match": match_id, "réceptions": [list(r) for r in real_rows(se.possessions(match_id), frames)]}


def real_rows(possessions: list[dict], frames: dict[int, dict[str, se.Man]]) -> list[Row]:
    rows = []
    for a in possessions:
        start, end, who = int(a["frame_start"]), int(a["frame_end"]), a["player_id"]
        if a["start_type"] != "pass_reception" or se.after_stoppage(a) or who not in frames.get(start, {}) or frames[start][who].keeper:
            continue
        seen = [closest(frames[start + k], who) if start + k <= end and who in frames.get(start + k, {}) else math.nan for k in STEPS]
        rows.append(Row(*seen, (end - start) / 10.0))
    return rows


# --- lecture ------------------------------------------------------------------------------------------------------------------

def table(games: list[dict]) -> list[np.ndarray]:
    return [np.array(g["réceptions"], float).reshape(-1, 4) for g in games]


def shares(rows: np.ndarray) -> np.ndarray:
    """Répartition des distances de départ, parmi les possessions encore en cours à 1 s."""
    d0 = rows[np.isfinite(rows[:, 1]), 0]
    return np.array([np.mean((d0 >= a) & (d0 < b)) for a, b in BINS_M])


def pressed(rows: np.ndarray, weights: np.ndarray | None = None) -> float:
    """Part avec un adversaire à 2 m ou moins à 1 s ; `weights` : à cette répartition des distances de départ."""
    live = rows[np.isfinite(rows[:, 1])]
    if weights is None:
        return float(np.mean(live[:, 1] <= CLOSE_M))
    return float(sum(w * np.mean(live[(live[:, 0] >= a) & (live[:, 0] < b), 1] <= CLOSE_M) for w, (a, b) in zip(weights, BINS_M) if w > 0.0))


def later(rows: np.ndarray, span: tuple[float, float], column: int) -> float:
    """Médiane à 1 s (colonne 1) ou 2 s (2), pour un départ dans `span`."""
    return float(np.nanmedian(rows[(rows[:, 0] >= span[0]) & (rows[:, 0] < span[1]), column]))


def reads(rows: np.ndarray, weights: np.ndarray) -> dict[str, float]:
    near = rows[(rows[:, 0] < BINS_M[0][1]) & np.isfinite(rows[:, 1])]
    return {"adversaire à 2 m ou moins à 1 s, brut": pressed(rows), "A1, à répartition réelle": pressed(rows, weights), "A2, 4-7 m à 1 s": later(rows, BINS_M[2], 1),
            "relevé, 4-7 m à 2 s": later(rows, BINS_M[2], 2), "A3, 0-2 m, reste à 2 m ou moins": float(np.mean(near[:, 1] <= CLOSE_M)),
            "A4, 2-4 m à 1 s": later(rows, BINS_M[1], 1), "distance à la réception": float(np.nanmedian(rows[:, 0])), "B1, possession (s)": float(np.mean(rows[:, 3]))}


def intervals(games: list[np.ndarray], weights: np.ndarray) -> dict[str, tuple[float, float]]:
    """Tirage des matchs entiers, intervalle à 95 %."""
    rng = np.random.default_rng(206)
    drawn = [reads(np.vstack([games[k] for k in rng.integers(0, len(games), len(games))]), weights) for _ in range(DRAWS)]
    return {k: tuple(np.percentile([d[k] for d in drawn], [2.5, 97.5])) for k in drawn[0]}


def verdicts(true: dict[str, float], base: dict[str, float], cand: dict[str, float], spread: dict[str, tuple[float, float]]) -> dict[str, tuple[bool, str]]:
    """Critères du contrat ; seuils recalculés sur la base par la formule écrite d'avance."""
    a1, a2, a4 = "A1, à répartition réelle", "A2, 4-7 m à 1 s", "A4, 2-4 m à 1 s"
    half, middle = (base[a1] + true[a1]) / 2.0, (base[a2] + true[a2]) / 2.0
    far = true[a4] + abs(true[a4] - base[a4])
    return {"B1": (DURATION_S[0] <= cand["B1, possession (s)"] <= DURATION_S[1], f"entre {DURATION_S[0]} et {DURATION_S[1]} s"),
            "A1": (spread[a1][1] <= half, f"borne haute au plus {half:.3f}"),
            "A2": (cand[a2] >= middle, f"au moins {middle:.2f} m"),
            "A3": (cand["A3, 0-2 m, reste à 2 m ou moins"] >= KEEPS_CLOSE, f"au moins {KEEPS_CLOSE}"),
            "A4": (cand[a4] <= far, f"au plus {far:.2f} m")}


def report(real_games: list[dict], base_games: list[dict], cand_games: list[dict]) -> str:
    groups = [table(g) for g in (real_games, base_games, cand_games)]
    weights = shares(np.vstack(groups[0]))
    true, base, cand = (reads(np.vstack(g), weights) for g in groups)
    spreads = [intervals(g, weights) for g in groups]
    lines = [f"{'':42}{'réel':>24}{'base':>24}{'candidat':>24}"]
    for k in true:
        lines.append(f"{k:42}" + "".join(f"{v[k]:8.3f} [{s[k][0]:.3f} ; {s[k][1]:.3f}]".rjust(26) for v, s in zip((true, base, cand), spreads)))
    lines += [f"{name} : {'TENU' if ok else 'MANQUÉ'} ({rule})" for name, (ok, rule) in verdicts(true, base, cand, spreads[2]).items()]
    lines.append("réceptions : " + ", ".join(f"{n} {sum(map(len, g))} en {len(g)} matchs" for n, g in zip(("réel", "base", "candidat"), groups)))
    return "\n".join(lines)


def load(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as stream:
        return json.load(stream)["matchs"]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="action", required=True)
    one = sub.add_parser("reel")
    two = sub.add_parser("jouer")
    two.add_argument("matchs", type=int)
    two.add_argument("--debut", type=int, default=0)
    for p in (one, two):
        p.add_argument("--processus", type=int, default=4)
        p.add_argument("--json", required=True)
    three = sub.add_parser("lire")
    for name in ("--reel", "--base", "--candidat"):
        three.add_argument(name, required=True)
    args = parser.parse_args(argv)
    if args.action == "lire":
        print(report(load(args.reel), load(args.base), load(args.candidat)))
        return
    with ProcessPoolExecutor(args.processus) as pool:
        games = list(pool.map(real, sr.skillcorner_ids()) if args.action == "reel" else pool.map(play, range(args.debut, args.debut + args.matchs)))
    with open(args.json, "w", encoding="utf-8") as stream:
        json.dump({"matchs": games}, stream)


if __name__ == "__main__":
    main()
