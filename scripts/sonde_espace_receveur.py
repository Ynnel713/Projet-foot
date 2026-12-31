r"""Espace du receveur : se perd-il avant ou pendant la passe ? (V2, ticket v2-realisme/L190a), moteur inchangé.

Lecture seule, sans tirage dans le match : `match._execute` et `match._play_restart` sont enveloppées, jamais rappelées. Contrat,
définitions et seuils : fiche du ticket ; aucun n'est une constante du moteur. Une passe = une ligne (`COLUMNS`), calculée par la même
fonction `facts` au moteur et sur les 20 matchs réels SkillCorner.

Usage :
  uv run python -m scripts.sonde_espace_receveur jouer 36 --debut N --processus 4 --json moteur.json
  uv run python -m scripts.sonde_espace_receveur reel --processus 4 --json reel.json
  uv run python -m scripts.sonde_espace_receveur reunir a.json b.json --json moteur.json
  uv run python -m scripts.sonde_espace_receveur lire --moteur moteur.json --reel reel.json"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import csv
import json
import math
import random
import time
from concurrent.futures import ProcessPoolExecutor
from typing import NamedTuple

import numpy as np

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts import sonde_fidelite as sf
from scripts import suivi_reel as sr
from scripts.graines_validation import check_series
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from v2engine import match
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M

CAP_M = 15.0
LENGTHS_M, FLIGHTS_S, STARTS_M = (10.0, 15.0, 20.0, 30.0), (0.7, 1.1, 1.6), (2.0, 4.0, 6.0, 9.0)
THIRDS = 3
MIN_CELL, COVERED = 20, 0.80
DRAWS, NOISE_M = 2000, 1.0
GAP_M, IN_FLIGHT, IN_FLIGHT_LOW, WIDE = 1.0, 0.50, 0.30, 0.10
FRAMES_PER_S = 10
GROUND_M = 1.0  # ballon sous cette hauteur pendant la première seconde : passe au sol (filtre du L193)
POCKET_M = (16.5, 30.0)  # zone de D-59, depuis la ligne de but
SHIFTS = (-5, -2, 2, 5)
FLAWLESS, DURING, BEFORE, UNCLEAR, UNREAD = "pas de défaut", "pendant la passe", "déjà là au départ", "ambigu", "aucun verdict"
COLUMNS = ("durée", "longueur", "tiers", "d0", "d1", "adversaire", "receveur", "coéquipiers", "poche", "vus")
MISSED = ("longueur", "tiers", "d0")
C = {name: k for k, name in enumerate(COLUMNS)}


class Man(NamedTuple):
    team: str
    x: float
    y: float
    keeper: bool = False
    seen: bool = True


def gap(a: Man, b: Man) -> float:
    return math.hypot(a.x - b.x, a.y - b.y)


def rivals(men: dict[str, Man], team: str) -> dict[str, Man]:
    return {n: m for n, m in men.items() if m.team != team and not m.keeper}


def nearest(who: Man, men: dict[str, Man]) -> str:
    return min(men, key=lambda n: gap(who, men[n]))


def advance(m: Man) -> float:
    """Distance à sa propre ligne de but."""
    return m.x if m.team == "home" else PITCH_LENGTH_M - m.x


def third(m: Man) -> int:
    return min(THIRDS - 1, max(0, int(THIRDS * advance(m) / PITCH_LENGTH_M)))


def in_pocket(m: Man) -> bool:
    return POCKET_M[0] <= PITCH_LENGTH_M - advance(m) <= POCKET_M[1] and abs(m.y - PITCH_WIDTH_M / 2.0) <= PITCH_WIDTH_M / 6.0


def facts(passer: str, receiver: str, before: dict[str, Man], after: dict[str, Man], flight_s: float) -> list[float] | None:
    """Une passe reçue (`COLUMNS`), de l'image du départ à celle de la réception ; None s'il manque quelqu'un."""
    if passer not in before or receiver not in before or receiver not in after:
        return None
    start, end = before[receiver], after[receiver]
    foes0, foes1 = rivals(before, start.team), rivals(after, start.team)
    if not foes0 or not foes1:
        return None
    first, last = nearest(start, foes0), nearest(end, foes1)
    d0, d1 = gap(start, foes0[first]), gap(end, foes1[last])
    by_foe = by_receiver = math.nan
    if last in foes0:  # l'adversaire le plus proche à la réception, suivi depuis le départ : moyenne des deux ordres de déplacement
        a, b = foes0[last], foes1[last]
        by_foe = ((gap(start, a) - gap(start, b)) + (gap(end, a) - gap(end, b))) / 2.0
        by_receiver = gap(start, a) - gap(end, b) - by_foe
    mates = [min(CAP_M, gap(m, foes0[nearest(m, foes0)])) for n, m in before.items() if m.team == start.team and not m.keeper and n != passer]
    return [round(v, 2) for v in (flight_s, gap(before[passer], end), third(start), min(d0, CAP_M), min(d1, CAP_M), by_foe, by_receiver,
                                  sum(mates) / len(mates), in_pocket(end), foes0[first].seen and foes1[last].seen)]


def missed(passer: str, target: str, before: dict[str, Man]) -> list[float] | None:
    """Une passe manquée (`MISSED`), à son départ, vers le receveur visé."""
    if passer not in before or target not in before or before[target].keeper:
        return None
    aimed, foes = before[target], rivals(before, before[target].team)
    if not foes:
        return None
    return [round(v, 2) for v in (gap(before[passer], aimed), third(aimed), min(CAP_M, gap(aimed, foes[nearest(aimed, foes)])))]


def blurred(men: dict[str, Man], rng: random.Random) -> dict[str, Man]:
    return {n: m._replace(x=m.x + rng.gauss(0.0, NOISE_M), y=m.y + rng.gauss(0.0, NOISE_M)) for n, m in men.items()}


# --- sonde du moteur --------------------------------------------------------------------------------------------------------

def photo(players) -> dict[str, Man]:
    return {p.name: Man(p.team, p.position.x, p.position.y, p.poste == "GK") for p in players}


class PassProbe:
    """Passes au pied au sol du jeu courant : photo juste avant l'exécution, puis au premier pas où un joueur tient le ballon."""

    def __init__(self, seed: int, keep_cases: bool = False) -> None:
        self.rows: list[list[float]] = []
        self.blurred: list[list[float]] = []
        self.missed: list[list[float]] = []
        self.cases: list[tuple] | None = [] if keep_cases else None
        self.rng = random.Random(f"L190a-{seed}")  # bruit de lecture : tirage à part, hors du match
        self.open: tuple | None = None  # (passeur, visé, photo du départ, instant)
        self.restart = False
        self.counts = {"passes": 0, "reçues par le gardien": 0, "reprises par le passeur": 0}

    def install(self):
        real_execute, real_restart = match._execute, match._play_restart

        def execute(ball, holder, action, players, rivals_, goal, keeper, now_s, set_piece, fouls, shots, lost, memory=None, header=None):
            if self.open is not None and holder.name != self.open[0]:  # reçue et rejouée dans le même pas
                self.settle(holder.name, photo(players), now_s)
            plain = action.kind == "pass" and not lost and header is None and not action.lofted and not action.cross and not holder.in_hands
            dead = set_piece or self.restart or ball.box_restart_taker == holder.name
            before = photo(players) if plain and not dead else None
            if action.kind in ("pass", "shot", "clearance") or lost:
                self.open = None
            out = real_execute(ball, holder, action, players, rivals_, goal, keeper, now_s, set_piece, fouls, shots, lost, memory, header)
            if before is not None:
                self.open = (holder.name, action.target.name, before, now_s)
                self.counts["passes"] += 1
            return out

        def play_restart(*args, **kwargs):
            self.restart = True
            try:
                return real_restart(*args, **kwargs)
            finally:
                self.restart = False
        match._execute, match._play_restart = execute, play_restart

        def restore() -> None:
            match._execute, match._play_restart = real_execute, real_restart
        return restore

    def settle(self, holder: str | None, men: dict[str, Man], now_s: float) -> None:
        """`holder` : premier joueur qui tient le ballon après la passe ; None : ballon mort."""
        passer, target, before, start_s = self.open
        self.open = None
        if holder == passer:
            self.counts["reprises par le passeur"] += 1
        elif holder is None or men[holder].team != before[passer].team:
            row = missed(passer, target, before)
            if row is not None:
                self.missed.append(row)
        elif men[holder].keeper:
            self.counts["reçues par le gardien"] += 1
        else:
            row = facts(passer, holder, before, men, now_s - start_s)
            if row is not None:
                self.rows.append(row)
                noisy = facts(passer, holder, blurred(before, self.rng), blurred(men, self.rng), now_s - start_s)
                self.blurred.append(noisy)
                if self.cases is not None:
                    self.cases.append((round(start_s, 1), round(now_s, 1), passer, holder, row))

    def __call__(self, now_s: float, players, ball, scoring_team) -> None:
        if self.open is None:
            return
        if ball.restart is not None or scoring_team is not None:
            self.settle(None, {}, now_s)
        elif ball.holder is not None and (ball.holder != self.open[0] or now_s > self.open[3] + 1e-9):
            self.settle(ball.holder, photo(players), now_s)


def play(i: int, duration_minutes: float = 26.4, probe: bool = True, keep_cases: bool = False, watch=None, collector: PassProbe | None = None) -> dict:
    """Vraies notes. `watch` : second observateur, pour la relecture indépendante ; `collector` : une sonde dérivée de `PassProbe`."""
    clubs, collector = load_clubs(CLUBS_PATH, "Ligue 1"), collector or PassProbe(i, keep_cases)
    restore = collector.install() if probe else (lambda: None)

    def observe(*args) -> None:
        if probe:
            collector(*args)
        if watch is not None:
            watch(*args)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = (clubs[k] for k in sf.fixture(i))
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=observe)
    finally:
        restore()
    out = {"graine": i, "affiche": f"{home.name} - {away.name}", "score": [trace.home_goals, trace.away_goals], "empreinte": fingerprint(trace)}
    if probe:
        out |= {"comptes": collector.counts, "passes": {"base": collector.rows, "bruit": collector.blurred}, "manquées": collector.missed}
        if keep_cases:
            out["cas"] = collector.cases
    return out


# --- suivi réel ---------------------------------------------------------------------------------------------------------------

def possessions(match_id: str) -> list[dict]:
    path = sr.DATA_DIR / "skillcorner" / match_id / f"{match_id}_dynamic_events.csv"
    with path.open(encoding="utf-8", newline="") as stream:
        rows = [r for r in csv.DictReader(stream) if r["event_type"] == "player_possession"]
    return sorted(rows, key=lambda r: int(r["frame_start"]))


def ordinary_pass(a: dict) -> bool:
    return a["end_type"] == "pass" and a["start_type"] != "unknown" and a["is_header"] != "True" and a["hand_pass"] != "True"


def received(a: dict, b: dict) -> bool:
    return b["period"] == a["period"] and b["team_id"] == a["team_id"] and b["player_id"] != a["player_id"] and b["start_type"] == "pass_reception"


def after_stoppage(a: dict) -> bool:
    return bool(a["game_interruption_before"]) or a["team_in_possession_phase_type"] == "set_play"


def on_ground(heights: dict[int, float | None], start: int, stop: int) -> bool:
    """Ballon vu, et resté sous `GROUND_M`, pendant la première seconde ou jusqu'à la possession suivante."""
    seen = [heights[k] for k in range(start, min(start + FRAMES_PER_S, stop) + 1) if heights.get(k) is not None]
    return bool(seen) and max(seen) < GROUND_M


def ball_heights(match_id: str) -> dict[int, float | None]:
    path = sr.DATA_DIR / "skillcorner" / match_id / f"{match_id}_tracking_extrapolated.jsonl"
    with path.open(encoding="utf-8") as stream:
        return {int(raw["frame"]): (raw.get("ball_data") or {}).get("z") for raw in map(json.loads, stream)}


def real_match(match_id: str, keep_cases: bool = False) -> dict:
    """Un match SkillCorner : les mêmes lignes, et une version par décalage d'images."""
    events = possessions(match_id)
    pairs = [(a, b) for a, b in zip(events, events[1:]) if ordinary_pass(a)]
    wanted = {int(v) + s for a, b in pairs for v in (a["frame_end"], b["frame_start"]) for s in (0, *SHIFTS)}
    photos = {f.number: {p.id: Man(p.team, p.x, p.y, p.role == "GK", p.detected) for p in f.players}
              for f in sr.read_skillcorner(match_id) if f.number in wanted}
    heights, rows, lost, cases = ball_heights(match_id), {}, [], []
    for a, b in pairs:
        start, stop, passer = int(a["frame_end"]), int(b["frame_start"]), a["player_id"]
        same = b["period"] == a["period"]
        if not on_ground(heights, start, stop if same else start + FRAMES_PER_S):
            continue
        before = photos.get(start, {})
        if not received(a, b):
            if a["pass_outcome"] == "unsuccessful" and a["player_targeted_id"]:
                target = str(int(float(a["player_targeted_id"])))
                row = missed(passer, target, before) if target in before and before[target].seen else None
                if row is not None:
                    lost.append(row)
            continue
        who = b["player_id"]
        if who not in before or before[who].keeper or not before[who].seen or not photos.get(stop, {}).get(who, before[who]._replace(seen=False)).seen:
            continue
        plain = facts(passer, who, before, photos[stop], (stop - start) / FRAMES_PER_S)
        if plain is None:
            continue
        rows.setdefault("base", []).append(plain)
        if not after_stoppage(a):
            rows.setdefault("sans arrêt", []).append(plain)
        for s in SHIFTS:
            for name, x, y in ((f"départ {s:+d}", start + s, stop), (f"réception {s:+d}", start, stop + s)):
                row = facts(passer, who, photos.get(x, {}), photos.get(y, {}), max(0, y - x) / FRAMES_PER_S)
                if row is not None:
                    rows.setdefault(name, []).append(row)
        cases.append((start, stop, passer, who, plain))
    return {"match": match_id, "passes": rows, "manquées": lost} | ({"cas": cases} if keep_cases else {})


# --- lecture ------------------------------------------------------------------------------------------------------------------

def table(rows: list[list[float]]) -> np.ndarray:
    return np.array(rows, float).reshape(-1, len(COLUMNS))


def by_pass(t: np.ndarray) -> np.ndarray:
    """Case de chaque passe : longueur, durée du vol, tiers du terrain."""
    return ((np.searchsorted(LENGTHS_M, t[:, C["longueur"]], side="right") * (len(FLIGHTS_S) + 1)
             + np.searchsorted(FLIGHTS_S, t[:, C["durée"]] + 1e-9, side="right")) * THIRDS + t[:, C["tiers"]].astype(int))


def by_length(t: np.ndarray) -> np.ndarray:
    """Longueur et tiers, sans la durée : l'espace perdu parce que le ballon voyage plus lentement y compte."""
    return np.searchsorted(LENGTHS_M, t[:, C["longueur"]], side="right") * THIRDS + t[:, C["tiers"]].astype(int)


def by_start(t: np.ndarray) -> np.ndarray:
    return by_pass(t) * (len(STARTS_M) + 1) + np.searchsorted(STARTS_M, t[:, C["d0"]], side="right")


def together(t: np.ndarray) -> np.ndarray:
    return np.zeros(len(t), int)


def sums(matches: list[np.ndarray], cells, values) -> np.ndarray:
    """[match, case, (nombre, somme de chaque valeur)] ; `values` : table -> tableau [passe, valeur]."""
    size = (len(LENGTHS_M) + 1) * (len(FLIGHTS_S) + 1) * THIRDS * (len(STARTS_M) + 1)
    out = []
    for t in matches:
        v, k = np.column_stack([np.ones(len(t)), values(t)]), cells(t)
        out.append(np.column_stack([np.bincount(k, v[:, j], size) for j in range(v.shape[1])]))
    return np.array(out)


def balanced(ours: np.ndarray, real: np.ndarray, real_weights: bool = False, seed: int = 190) -> tuple[np.ndarray, float]:
    """Écart réel − moteur de chaque valeur, à case égale ; (point puis tirages, part de nos passes dans les cases retenues)."""
    kept = (ours.sum(0)[:, 0] >= MIN_CELL) & (real.sum(0)[:, 0] >= MIN_CELL)
    if not kept.any():
        return np.full((DRAWS + 1, ours.shape[2] - 1), np.nan), 0.0

    def gaps(a: np.ndarray, b: np.ndarray) -> np.ndarray:
        weight = (b if real_weights else a)[kept, 0]
        with np.errstate(invalid="ignore", divide="ignore"):
            d = b[kept, 1:] / b[kept, :1] - a[kept, 1:] / a[kept, :1]
        there = np.isfinite(d).all(1)  # case vide dans un tirage : hors de ce tirage
        return (d[there] * weight[there, None]).sum(0) / weight[there].sum()
    rng = np.random.default_rng(seed)
    out = [gaps(ours.sum(0), real.sum(0))]
    for _ in range(DRAWS):
        out.append(gaps(ours[rng.integers(0, len(ours), len(ours))].sum(0), real[rng.integers(0, len(real), len(real))].sum(0)))
    return np.array(out), float(ours.sum(0)[kept, 0].sum() / ours[..., 0].sum())


def interval(v: np.ndarray) -> tuple[float, float, float]:
    """Point, borne basse, borne haute à 95 %."""
    return float(v[0]), *(float(q) for q in np.nanpercentile(v[1:], (2.5, 97.5)))


def distances(t: np.ndarray) -> np.ndarray:
    return t[:, (C["d0"], C["d1"])]


def split(ours: list[np.ndarray], real: list[np.ndarray], cells=by_pass, real_weights: bool = False) -> dict:
    """E0, E et V de la fiche, avec la part de nos passes couverte."""
    g, covered = balanced(sums(ours, cells, distances), sums(real, cells, distances), real_weights)
    return {"E0": interval(g[:, 0]), "E": interval(g[:, 1]), "V": interval((g[:, 1] - g[:, 0]) / g[:, 1]), "couverture": covered}


def moment(c: dict) -> str:
    """Lecture d'un seul cas."""
    if c["couverture"] < COVERED:
        return UNREAD
    if c["E"][2] < GAP_M:
        return FLAWLESS
    if c["E"][1] <= GAP_M:
        return UNCLEAR
    if c["V"][0] >= IN_FLIGHT and c["V"][1] > IN_FLIGHT_LOW:
        return DURING
    return BEFORE if c["V"][2] < IN_FLIGHT_LOW else UNCLEAR


def verdict(cases: dict[str, dict]) -> str:
    """« base » ferme la question à elle seule ou rend la mesure illisible ; un moment n'est écrit que si tous les cas le disent."""
    first = moment(cases["base"])
    if first in (UNREAD, FLAWLESS, UNCLEAR):
        return first
    return first if all(moment(c) == first for c in cases.values()) else UNCLEAR


def extend(cases: dict[str, dict]) -> bool:
    """Une extension ne sert que si c'est le nombre de matchs qui manque."""
    v, e = cases["base"]["V"], cases["base"]["E"]
    return verdict(cases) == UNCLEAR and ((v[2] - v[1]) / 2.0 > WIDE or e[1] <= GAP_M <= e[2])


def variant(rows: list[dict], name: str, keep=None) -> list[np.ndarray]:
    out = [table(r["passes"].get(name, [])) for r in rows]
    return out if keep is None else [t[keep(t)] for t in out]


def voting(ours: list[dict], real: list[dict]) -> dict[str, dict]:
    e, r = variant(ours, "base"), variant(real, "base")
    out = {"base": split(e, r)}
    for s in (-2, 2):
        for when in ("départ", "réception"):
            out[f"réel décalé de {s:+d} images, {when}"] = split(e, variant(real, f"{when} {s:+d}"))
    out["réel, adversaire le plus proche vu par la caméra"] = split(e, variant(real, "base", lambda t: t[:, C["vus"]] == 1.0))
    out["réel, sans les suites d'arrêt"] = split(e, variant(real, "sans arrêt"))
    out["bruit de 1 m sur le moteur"] = split(variant(ours, "bruit"), r)
    out["pondéré par les passes réelles"] = split(e, r, real_weights=True)
    out["longueur et tiers égaux, sans la durée"] = split(e, r, cells=by_length)
    out["toutes passes confondues"] = split(e, r, cells=together)
    return out


def _m(v, signed: bool = True) -> str:
    return (f"{v[0]:+.2f} [{v[1]:+.2f} ; {v[2]:+.2f}]" if signed else f"{v[0]:.2f} [{v[1]:.2f} ; {v[2]:.2f}]")


def mean(matches: list[np.ndarray], value, seed: int = 7) -> tuple[float, float, float]:
    """Moyenne par passe, intervalle par matchs."""
    s = np.array([(value(t).sum(), len(t)) for t in matches])
    rng = np.random.default_rng(seed)
    return interval(np.array([s[:, 0].sum() / s[:, 1].sum(), *((q := s[rng.integers(0, len(s), len(s))].sum(0))[0] / q[1] for _ in range(DRAWS))]))


def report(ours: list[dict], real: list[dict]) -> str:
    e, r = variant(ours, "base"), variant(real, "base")
    cases = voting(ours, real)
    out = [f"{len(ours)} matchs du moteur, {len(real)} réels ; {sum(map(len, e)) / len(e):.0f} et {sum(map(len, r)) / len(r):.0f} passes reçues par match",
           "Écart = réel − moteur, en mètres ; V : part de l'écart née pendant le vol", "\nCas qui votent"]
    out += [f"  {n:52} départ {_m(c['E0'])} ; réception {_m(c['E'])} ; V {_m(c['V'], False)} ; couverture {c['couverture']:.2f} ; {moment(c)}" for n, c in cases.items()]
    out.append(f"  => VERDICT : {verdict(cases)}" + (" ; extension" if extend(cases) else ""))
    out.append("\nSans vote")
    for s in (-5, 5):
        for when in ("départ", "réception"):
            c = split(e, variant(real, f"{when} {s:+d}"))
            out.append(f"  réel décalé de {s:+d} images, {when} : départ {_m(c['E0'])} ; réception {_m(c['E'])} ; V {_m(c['V'], False)}")
    lines = (("adversaire au départ (m)", lambda t: t[:, C["d0"]]), ("adversaire à la réception (m)", lambda t: t[:, C["d1"]]),
             ("à 3 m ou moins au départ", lambda t: t[:, C["d0"]] <= 3.0), ("à 3 m ou moins à la réception", lambda t: t[:, C["d1"]] <= 3.0),
             ("à 5 m ou moins au départ", lambda t: t[:, C["d0"]] <= 5.0), ("à 5 m ou moins à la réception", lambda t: t[:, C["d1"]] <= 5.0),
             ("durée du vol (s)", lambda t: t[:, C["durée"]]), ("longueur (m)", lambda t: t[:, C["longueur"]]),
             ("vitesse du ballon, longueur / durée (m/s)", lambda t: t[:, C["longueur"]] / np.maximum(t[:, C["durée"]], 0.1)),
             ("coéquipiers du passeur, distance moyenne de l'adversaire au départ (m)", lambda t: t[:, C["coéquipiers"]]),
             ("receveur choisi, plus libre que cette moyenne de (m)", lambda t: t[:, C["d0"]] - t[:, C["coéquipiers"]]),
             ("espace perdu pendant le vol (m)", lambda t: t[:, C["d0"]] - t[:, C["d1"]]))
    out += [f"  {label:72} moteur {_m(mean(e, f), False)} ; réel {_m(mean(r, f), False)}" for label, f in lines]
    for label, k in (("départ", "d0"), ("réception", "d1")):
        out.append(f"  médiane, {label} : moteur {np.median(np.concatenate(e)[:, C[k]]):.2f} m ; réel {np.median(np.concatenate(r)[:, C[k]]):.2f} m")

    def at_start(t):
        return t[:, (C["coéquipiers"],)], (t[:, C["d0"]] - t[:, C["coéquipiers"]])[:, None]
    g, _ = balanced(sums(e, by_pass, lambda t: np.hstack(at_start(t))), sums(r, by_pass, lambda t: np.hstack(at_start(t))))
    out += [f"  à passe égale, au départ : coéquipiers tous plus libres au réel de {_m(interval(g[:, 0]))} m ; receveur mieux choisi de {_m(interval(g[:, 1]))} m"]
    g, covered = balanced(sums(e, by_start, lambda t: (t[:, C["d0"]] - t[:, C["d1"]])[:, None]), sums(r, by_start, lambda t: (t[:, C["d0"]] - t[:, C["d1"]])[:, None]))
    out.append(f"  à passe et espace de départ égaux, perte du vol, réel − moteur : {_m(interval(g[:, 0]))} m (couverture {covered:.2f})")
    who = [[t[np.isfinite(t[:, C["adversaire"]])] for t in side] for side in (e, r)]
    out += [f"  rapprochement pendant le vol dû {label} (m) : moteur {_m(mean(who[0], lambda t, k=k: t[:, C[k]]))} ; réel {_m(mean(who[1], lambda t, k=k: t[:, C[k]]))}"
            for label, k in (("à l'adversaire", "adversaire"), ("au receveur", "receveur"))]
    g, _ = balanced(sums(who[0], by_pass, lambda t: t[:, (C["adversaire"], C["receveur"])]), sums(who[1], by_pass, lambda t: t[:, (C["adversaire"], C["receveur"])]))
    out.append(f"  à passe égale, réel − moteur : adversaire {_m(interval(g[:, 0]))} m ; receveur {_m(interval(g[:, 1]))} m")
    pocket = [[t[t[:, C["poche"]] == 1.0] for t in side] for side in (e, r)]
    for label, k in (("départ", "d0"), ("réception", "d1")):
        out.append(f"  devant la surface (D-59), libre à 5 m, {label} : " + " ; ".join(
            f"{n} {_m(mean(side, lambda t, k=k: t[:, C[k]] > 5.0), False)} ({sum(map(len, side))} passes)" for n, side in zip(("moteur", "réel"), pocket)))
    fails = [[np.array(m["manquées"], float).reshape(-1, len(MISSED)) for m in side] for side in (ours, real)]
    out.append("  passes manquées, adversaire du receveur visé au départ (m) : " + " ; ".join(
        f"{n} {_m(mean(side, lambda t: t[:, 2]), False)} ({sum(map(len, side)) / len(side):.0f} par match)" for n, side in zip(("moteur", "réel"), fails)))
    return "\n".join(out)


def load(paths: list[str]) -> list[dict]:
    rows = []
    for path in paths:
        with open(path, encoding="utf-8") as f:
            rows += json.load(f)["matchs"]
    keys = [r.get("graine", r.get("match")) for r in rows]
    assert len(set(keys)) == len(keys), "un match lu deux fois"
    return rows


def write(rows: list[dict], path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"matchs": rows}, f, ensure_ascii=False)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="action", required=True)
    playing, real, joining, reading = (sub.add_parser(n) for n in ("jouer", "reel", "reunir", "lire"))
    playing.add_argument("graines", type=int)
    playing.add_argument("--debut", type=int, required=True)
    playing.add_argument("--minutes", type=float, default=26.4)
    joining.add_argument("fichiers", nargs="+")
    for p in (playing, real):
        p.add_argument("--processus", type=int, default=1)
    for p in (playing, real, joining):
        p.add_argument("--json", required=True)
    for name in ("--moteur", "--reel"):
        reading.add_argument(name, nargs="+", required=True)
    args = parser.parse_args(argv)
    started = time.perf_counter()
    if args.action == "jouer":
        check_series(args.debut, args.graines)
        seeds = range(args.debut, args.debut + args.graines)
        with ProcessPoolExecutor(max(1, min(args.processus, len(seeds)))) as pool:
            write(list(pool.map(play, seeds, [args.minutes] * len(seeds))), args.json)
        print(f"{len(seeds)} matchs, {(time.perf_counter() - started) / 60.0:.1f} min", flush=True)
    elif args.action == "reel":
        with ProcessPoolExecutor(args.processus) as pool:
            write(list(pool.map(real_match, sr.skillcorner_ids())), args.json)
        print(f"suivi réel lu, {(time.perf_counter() - started) / 60.0:.1f} min")
    elif args.action == "reunir":
        rows = sorted(load(args.fichiers), key=lambda r: r["graine"])
        write(rows, args.json)
        print(f"{len(rows)} matchs réunis")
    else:
        print(report(load(args.moteur), load(args.reel)))


if __name__ == "__main__":
    main()
