r"""Dernière ligne : défenseur en retard, trous entre voisins, retard sur sa place (V2, ticket v2-realisme/L54b2a), moteur inchangé.

Lecture seule, sans tirage. Mêmes instants et mêmes lecteurs que `scripts.rapport_defensif` (toutes les 0,5 s, ballon tenu
par un joueur de champ adverse, coups de pied arrêtés exclus). Règles de lecture : fiche du ticket, DEC-271.

1. Partage exact (D-87, D-88). Position d'un défenseur de métier = somme de termes, chacun lu là où le moteur le pose :
   place dans la forme (ligne du moment), couverture de la profondeur, retard de Teamwork sur la ligne, situation mal
   perçue, erreur de Positioning (là où elle est appliquée), tête tournée (il garde sa cible d'avant, 08e), ligne de passe
   fermée, cible du rôle, évitement d'un coéquipier (ou joueur battu, au sol), puis « en route » (lui moins sa cible). Les cibles sont celles du pas où il a décidé (ballon et instant de
   ce pas). Retard = médiane des défenseurs moins le plus reculé ; trou = plus grand écart en largeur entre voisins : deux
   combinaisons de positions, donc de termes. L'excès au réel vaut (forme − valeur réelle) + les autres termes.
2. Écart à la place (D-86 (a)), en moyenne par défenseur, croisé entre rôle et mouvement de la place sur 1 s.
3. Rythme du recul, joueurs contre joueurs : le ballon avance franchement vers le but ; part du recul à 3 s déjà faite à
   1 s et à 2 s, à avance du ballon et hauteur de départ égales.
4. Cumuls (descriptif) : couverture et retard de Teamwork du même côté ; couverture et ligne abaissée par sa vitesse.

Ablation à blanc (`--sans`) : un terme est coupé pendant le match, dans le processus de mesure seulement ; `teamwork` coupe
aussi le retard sur la ligne de l'équipe qui a le ballon.
Limites : pour les rôles autres que « se replacer », la cible gardée tête tournée reste dans la cible du rôle ; la ligne
abaissée par sa vitesse ne se cumule presque jamais avec la couverture (elle exige une ligne pas plus haute que l'attaquant).
Tous les seuils ci-dessous sont des réglages d'instrument.

Usage (PC) :
  moteur : .venv\Scripts\python.exe -m scripts.sonde_derniere_ligne jouer 100 --processus 18 --json moteur.json
  réel : .venv\Scripts\python.exe -m scripts.sonde_derniere_ligne reel --processus 18 --json reel.json
  lecture : .venv\Scripts\python.exe -m scripts.sonde_derniere_ligne lire moteur.json reel.json
  ablation : ... jouer 36 --debut 100 --sans couverture --json essai.json, puis ... comparer avant.json essai.json reel.json"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import bisect
import csv
import json
import statistics
import sys
import time
import zipfile
from collections import defaultdict, deque
from concurrent.futures import ProcessPoolExecutor
from functools import partial

import numpy as np

from scripts import rapport_defensif as rd
from scripts import suivi_reel as sr
from scripts.graines_validation import check_series
from scripts.sonde_alignement_ligne import BACKS
from scripts.sonde_hauteur_ligne import BALL_CAP, components
from scripts.sonde_ligne_reelle import interval
from v2engine import bloc as bloc_module
from v2engine import match
from v2engine.cerveau import LECTURE, REPLACEMENT, REPLI
from v2engine.defense import COMPENSATION, COUVERTURE, MARQUAGE, PRESSEUR, ZONE_SURFACE, own_goal
from v2engine.movement import reachable_speed_mps
from v2engine.situation import DEFENSE_PLACEE

ZONES = ("25-40 m", "40-70 m")
MAIN = ZONES[0]
LAG, GAP = "retard", "trou"
SHAPE, COVER, TEAMWORK, SEEN, ERROR, HEAD, LANE, ROLE, AVOID, WAY = TERMS = (
    "place dans la forme", "couverture de la profondeur", "retard de Teamwork", "situation mal perçue", "erreur de Positioning",
    "tête tournée", "ligne de passe fermée", "cible du rôle", "évitement, battu ou au sol", "en route")
LABELS = {REPLACEMENT: "se replacer", REPLI: "se replier", PRESSEUR: "presser", MARQUAGE: "marquer", COUVERTURE: "couvrir",
          ZONE_SURFACE: "zone de surface", COMPENSATION: "compenser", LECTURE: "lire une passe"}
OWN_PLACE = (REPLACEMENT, REPLI)
UNNAMED = "rôle « autre »"
ERROR_IN_TARGET = (*OWN_PLACE, COUVERTURE, ZONE_SURFACE, COMPENSATION)  # l'erreur est déjà dans la cible de ces rôles
RUNNING = tuple(LABELS[r] for r in OWN_PLACE)  # rôles qui rejoignent leur place (D-86 (a))
STABLE_MPS = 0.5  # place « stable » sous cette vitesse en profondeur, sur la seconde passée
MOVES = ("descend", "stable", "monte", "inconnu")  # inconnu : pas d'historique d'une seconde (perte, arrêt)
START_M, ADVANCE_M, ARRIVAL_M = 2.0, 8.0, (20.0, 45.0)  # départ franc (en 0,5 s), avance en 2 s, ballon à 2 s
ADVANCES, HEIGHTS = (8.0, 12.0, 20.0), (0.0, 20.0, 30.0, 40.0)  # strates : avance du ballon, hauteur de départ (bornes basses)
MARKS_S = (0.0, 0.5, 1.0, 2.0, 3.0)
TOGETHER_M = 0.5  # retard de Teamwork compté dans un cumul
MIN_CELL, DRAWS = 10, 2000
TRAILING = rd.PRIMARY[1][1]
THIRD, WAY_M = 1.0 / 3.0, 0.8  # règles de lecture (DEC-271, propriétaire)
ABLATIONS = {"couverture": "DEPTH_DROP_M", "teamwork": "LINE_LAG_MAX_S", "positioning": "_POSITIONING_ERROR_M"}


def movement(before: float | None, now: float) -> str:
    """Mouvement de la place en une seconde, en distance à son but : elle descend quand cette distance diminue."""
    if before is None:
        return MOVES[3]
    return MOVES[1] if abs(now - before) < STABLE_MPS else MOVES[0] if now < before else MOVES[2]


# --- Partage exact ----------------------------------------------------------------------------------------------------


def lag_weights(depths: dict[str, float]) -> dict[str, float]:
    """Poids de chaque défenseur dans « médiane moins le plus reculé »."""
    order = sorted(depths, key=depths.get)
    n = len(order)
    weights: dict[str, float] = defaultdict(float)
    for i in ((n // 2,) if n % 2 else (n // 2 - 1, n // 2)):
        weights[order[i]] += 1.0 if n % 2 else 0.5
    weights[order[0]] -= 1.0
    return weights


def gap_weights(sides: dict[str, float]) -> dict[str, float]:
    """Poids de chaque défenseur dans le plus grand écart en largeur entre deux voisins."""
    order = sorted(sides, key=sides.get)
    left, right = max(zip(order, order[1:]), key=lambda pair: sides[pair[1]] - sides[pair[0]])
    return {left: -1.0, right: 1.0}


class LineReader(rd.Reader):
    """Relevé du rapport défensif, plus le retard, le trou et leur partage. `split(équipe, défenseurs)` rend, au moteur,
    {défenseur: (termes en profondeur, termes en largeur, rôle, mouvement de sa place)} ; None au réel."""

    def __init__(self, split=None) -> None:
        super().__init__()
        self.split = split
        self.team: str | None = None
        self.cells: dict[str, float] = defaultdict(float)

    def step(self, t, holder, team, keeper, ball, defenders, attackers, quiet) -> None:
        if team is not None:
            self.team = team
        super().step(t, holder, team, keeper, ball, defenders, attackers, quiet)

    def _instant(self, ball, defenders, others) -> None:
        super()._instant(ball, defenders, others)
        zone = rd.band(ball[0])
        backs = {d.key: d for d in defenders if d.back}
        if zone not in ZONES or len(backs) < 4 or not all(b.seen for b in backs.values()):
            return
        depths, sides = {k: b.depth for k, b in backs.items()}, {k: b.side for k, b in backs.items()}
        parts = self.split(rd._other(self.team), backs) if self.split else None
        kind = "quatre" if len(backs) == 4 else "cinq ou plus"
        for axis, (name, values, weights) in enumerate(((LAG, depths, lag_weights(depths)), (GAP, sides, gap_weights(sides)))):
            value, base = sum(w * values[k] for k, w in weights.items()), f"{name}|{zone}|{kind}"
            self.cells[f"{base}|n"] += 1.0
            self.cells[f"{base}|total"] += value
            if parts is None:
                continue
            for k, w in weights.items():
                for term, metres in zip(TERMS, parts[k][axis]):
                    label = f"{term} : {parts[k][2]}" if term in (ROLE, WAY) else term
                    self.cells[f"{base}|{label}"] += w * metres
            if name == GAP:
                wide = "trou de plus de 18 m" if value > rd.GAP_M else "18 m ou moins"
                self.cells[f"voisins|{zone}|{wide}|n"] += 1.0
                self.cells[f"voisins|{zone}|{wide}|un des deux hors de sa place"] += any(
                    parts[k][2] not in RUNNING for k in weights)
        if parts is not None:
            self._places(zone, parts)

    def _places(self, zone: str, parts: dict) -> None:
        for depth_terms, _, role, move in parts.values():
            base = f"place|{zone}|{role}|{move}"
            self.cells[f"{base}|n"] += 1.0
            self.cells[f"{base}|écart"] += sum(depth_terms[4:])  # lui moins sa place, dans la situation qu'il perçoit
            self.cells[f"{base}|en route"] += depth_terms[-1]
            if depth_terms[1] < 0.0:
                self.cells[f"cumul|{zone}|couvreur|n"] += 1.0
                if depth_terms[2] < -TOGETHER_M:
                    self.cells[f"cumul|{zone}|couvreur et Teamwork|n"] += 1.0
                    self.cells[f"cumul|{zone}|couvreur et Teamwork|m"] -= depth_terms[1] + depth_terms[2]

    def result(self, half_width: float) -> dict:
        return {**super().result(half_width), "partage": {k: round(v, 4) for k, v in self.cells.items()}}


# --- Rythme du recul --------------------------------------------------------------------------------------------------


class Rhythm:
    """Suit le ballon et les joueurs de champ qui défendent. Un cas : le ballon avance d'au moins `START_M` en 0,5 s et
    d'au moins `ADVANCE_M` en 2 s vers le but, et finit à `ARRIVAL_M` ; même équipe au ballon, sans arrêt, pendant 3 s."""

    def __init__(self) -> None:
        self.frames: deque = deque()
        self.team: str | None = None
        self.last = -1e9
        self.cases: list[dict] = []

    def reset(self) -> None:
        self.frames.clear()
        self.team, self.last = None, -1e9

    def feed(self, t: float, team: str, ball: float, men: dict[str, rd.Man], places: dict[str, float] | None = None) -> None:
        """`team` : équipe au ballon ; `ball` : distance du ballon au but défendu ; `places` : profondeur de la place de
        chaque défenseur de métier (moteur seulement, descriptif)."""
        if team != self.team:
            self.reset()
            self.team = team
        self.frames.append((t, ball, men, places))
        while self.frames and t - self.frames[0][0] > MARKS_S[-1] + 0.05:
            self.frames.popleft()
        start = self.frames[0][0]
        if t - start < MARKS_S[-1] - 0.05 or start - self.last < MARKS_S[-1]:
            return
        times = [f[0] for f in self.frames]
        picked = []
        for mark in MARKS_S:
            i = bisect.bisect_left(times, start + mark - 0.05)
            if i >= len(times) or abs(times[i] - start - mark) > 0.1:
                return
            picked.append(self.frames[i])
        b = [f[1] for f in picked]
        if b[0] - b[1] < START_M or b[0] - b[3] < ADVANCE_M or not ARRIVAL_M[0] <= b[3] <= ARRIVAL_M[1]:
            return
        self.last = start
        first = picked[0][2]
        backs = [k for k, m in first.items() if m.back]
        last = sorted(first, key=lambda k: first[k].depth)[:4]
        case = {"ballon": [round(x, 2) for x in b]}
        for name, keys, least in (("métier", backs, 3), ("quatre derniers", last, 4)):
            kept = [k for k in keys if all(k in f[2] and f[2][k].seen for f in picked)]
            if len(kept) >= least:
                case[name] = [round(statistics.fmean(f[2][k].depth for k in kept), 3) for f in picked]
                if name == "métier" and len(kept) == len(backs):
                    case["métier, tous vus"] = case[name]
                if name == "métier" and all(f[3] and all(k in f[3] for k in kept) for f in picked):
                    case["place"] = [round(statistics.fmean(f[3][k] for k in kept), 3) for f in picked]
        self.cases.append(case)


# --- Moteur -----------------------------------------------------------------------------------------------------------


class LineProbe(rd.EngineProbe):
    """Observateur du moteur : cibles et ballon lus au moment où chaque joueur décide, termes au relevé."""

    def __init__(self) -> None:
        super().__init__()
        self.reader = LineReader(self.split)
        self.rhythm = Rhythm()
        self.decided: dict[str, tuple] = {}  # joueur -> (ballon, instant) de sa décision
        self.turned: set[str] = set()  # joueurs qui gardent leur intention d'avant
        self.final: dict = {}  # joueur -> cible après évitement
        self.places: deque = deque()  # (instant, {défenseur: profondeur de sa place}), une entrée par pas
        self.lowered: dict[str, float] = {}  # équipe -> ligne abaissée par sa vitesse (m)
        self.gaps = [0, 0.0]  # contrôle : cibles recalculées, plus grand écart avec celles du moteur
        self.possession: str | None = None

    def think(self, real):
        inner = super().think(real)

        def wrapped(player, ball, players, minute, *args, **kwargs):
            self.decided[player.name] = (ball.position, minute * 60.0)
            intention = inner(player, ball, players, minute, *args, **kwargs)
            previous = kwargs.get("previous", args[5] if len(args) > 5 else None)
            if intention is previous:  # il garde son intention d'avant (tour de tête, perte pas encore perçue)
                self.turned.add(player.name)
            else:
                self.turned.discard(player.name)
            return intention
        return wrapped

    def avoid(self, real):
        def wrapped(player, *args, **kwargs):
            out = real(player, *args, **kwargs)
            self.final[player.name] = out.target
            return out
        return wrapped

    def bloc_update(self, real):
        inner = super().bloc_update(real)

        def wrapped(bloc, players, ball, now_s=0.0, memory=None):
            out = inner(bloc, players, ball, now_s, memory)
            if now_s + 1e-9 >= self.reader.next_s:
                self.lowered = {team: self._lowered(bloc, team, players, ball, now_s, memory) for team in bloc.depth_cover}
            return out
        return wrapped

    @staticmethod
    def _lowered(bloc, team, players, ball, now_s, memory) -> float:
        """Mètres dont la vitesse de l'attaquant le plus avancé abaisse la ligne (Pace, DEC-255)."""
        parts = components(bloc, team, players, ball, now_s, memory)
        if parts is None or not parts[3] or parts[4] == BALL_CAP:
            return 0.0
        base, press, cap, _, name, _ = parts
        own = [p for p in players if p.team == team and p.poste != "GK"]
        back = min(bloc_module._progress(team, p.home_target.x) for p in own)
        slowest = min(reachable_speed_mps(p) for p in own if bloc_module._progress(team, p.home_target.x) <= back + 1.0)
        rival = next(p for p in players if p.name == name)
        gain = max(0.0, 1.0 - slowest / reachable_speed_mps(rival)) * bloc_module.CUSHION_RUN_M
        return min(base + press, cap + gain, bloc_module._progress(team, ball.position.x)) - cap

    def _stages(self, p) -> list:
        """Places et cibles successives de `p` ; chaque terme est la différence de deux étapes voisines."""
        bloc = self.bloc
        ball, now = self.decided[p.name]
        role, _, _, situation = self.intent[p.name]
        target = self.target[p.name]
        histories, covers = bloc.line_history, bloc.depth_cover
        try:  # lecture seule : la ligne du moment (sans retard), puis la couverture, sont remises aussitôt
            bloc.line_history, bloc.depth_cover = {}, {}
            shape = bloc.reference(p, ball, DEFENSE_PLACEE, now)
            bloc.depth_cover = covers
            cover = bloc.reference(p, ball, DEFENSE_PLACEE, now)
        finally:
            bloc.line_history, bloc.depth_cover = histories, covers
        late = bloc.reference(p, ball, DEFENSE_PLACEE, now)
        seen = bloc.reference(p, ball, situation or DEFENSE_PLACEE, now)
        placed = seen
        error = bloc.error_at(p, now)
        if role in ERROR_IN_TARGET and error is not None and (situation in bloc_module._WITHOUT_BALL or role not in OWN_PLACE):
            placed = bloc_module.clamp_to_pitch(seen + error)
        head = lane = placed
        if role in OWN_PLACE:
            lane = target
            if p.name in self.turned:
                head = target
            elif p.name not in bloc.lanes:  # contrôle : la place recalculée est la cible du moteur
                self.gaps[0] += 1
                self.gaps[1] = max(self.gaps[1], placed.distance_to(target))
        return [shape, cover, late, seen, placed, head, lane, target, self.final.get(p.name, target), p.position]

    def split(self, team: str, names) -> dict:
        goal = own_goal(team)
        past = next((s[1] for s in self.places if abs(self.now_s - s[0] - 1.0) <= 0.05), {})
        out = {}
        for p in self.players:
            if p.name not in names:
                continue
            stages = self._stages(p)
            depths, sides = [abs(s.x - goal.x) for s in stages], [s.y - goal.y for s in stages]
            out[p.name] = ([depths[0], *np.diff(depths).tolist()], [sides[0], *np.diff(sides).tolist()],
                           LABELS.get(self.intent[p.name][0], "autre"), movement(past.get(p.name), depths[2]))
        cover = self.bloc.depth_cover.get(team)
        if cover in out and out[cover][0][1] < 0.0:
            zone = rd.band(abs(self.ball_position.x - goal.x))
            self.reader.cells[f"cumul|{zone}|couvreur, ligne abaissée|m"] += self.lowered.get(team, 0.0)
            self.reader.cells[f"cumul|{zone}|couvreur, ligne abaissée|n"] += self.lowered.get(team, 0.0) > TOGETHER_M
        return out

    def __call__(self, now_s, players, ball, scoring_team) -> None:
        self.ball_position = ball.position
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        dead = ball.restart is not None or ball.set_piece is not None or scoring_team is not None
        if dead:
            self.possession = None
            self.rhythm.reset()
            self.places.clear()
        elif holder is not None:
            if holder.team != self.possession:
                self.places.clear()
            self.possession = holder.team
        self.players, self.now_s = players, now_s
        if self.bloc is not None and self.possession is not None and self.decided:
            team = rd._other(self.possession)
            goal = own_goal(team)
            self.places.append((now_s, {p.name: abs(self.bloc.reference(p, self.decided[p.name][0], DEFENSE_PLACEE,
                                                                        self.decided[p.name][1]).x - goal.x)
                                        for p in players if p.team == team and p.poste in BACKS}))
            while now_s - self.places[0][0] > 1.2:
                self.places.popleft()
        super().__call__(now_s, players, ball, scoring_team)
        if self.possession is not None and now_s - self.set_piece_s > rd.SET_PIECE_S:
            team = rd._other(self.possession)
            men = {m.key: m for m in self.view(team, players)[0]}
            self.rhythm.feed(now_s, self.possession, abs(ball.position.x - own_goal(team).x), men,
                             self.places[-1][1] if self.places else None)
        else:
            self.rhythm.reset()


def play(i: int, duration_minutes: float = 90.0, without: str | None = None) -> dict:
    """`without` : terme coupé pendant le match (ablation à blanc, clé de `ABLATIONS`)."""
    probe = LineProbe()
    name = ABLATIONS.get(without)
    kept, avoid = getattr(bloc_module, name) if name else None, match.avoid_teammates
    match.avoid_teammates = probe.avoid(avoid)
    try:
        if name:
            setattr(bloc_module, name, (0.0, 0.0, 0.0, 0.0) if isinstance(kept, tuple) else 0.0)
        out = rd.play(i, duration_minutes, probe=probe)
    finally:
        match.avoid_teammates = avoid
        if name:
            setattr(bloc_module, name, kept)
    return {**out, "rythme": probe.rhythm.cases, "contrôle": [probe.gaps[0], round(probe.gaps[1], 6)]}


# --- Réel -------------------------------------------------------------------------------------------------------------


def skillcorner(match_id: str) -> dict:
    pitch, rhythm, team, period = sr.skillcorner_match(match_id), Rhythm(), None, None
    for frame in sr.read_skillcorner(match_id):
        if frame.period != period or frame.phase in (None, "set_play") or frame.ball is None:
            period, team = frame.period, None
            rhythm.reset()
            continue
        holder = next((p for p in frame.players if p.id == frame.holder), None) if frame.holder else None
        team = holder.team if holder is not None else team
        if team is None:
            continue
        side = rd._other(team)
        keepers = {p.id for p in frame.players if p.role == "GK"}
        men = {m.key: m for m in rd.real_view(frame, side, pitch.length_m, pitch.width_m, keepers)[0]}
        rhythm.feed(frame.time_s, team, frame.ball[0] if side == sr.HOME else pitch.length_m - frame.ball[0], men)
    return {**rd.skillcorner(match_id, LineReader()), "rythme": rhythm.cases}


def metrica(game: int) -> dict:
    """Rythme seulement : la source ne donne pas les postes. Équipe au ballon lue dans les événements."""
    folder, name = sr.DATA_DIR / "metrica", f"Sample_Game_{game}/Sample_Game_{game}_RawEventsData.csv"
    if (folder / name).exists():
        text = (folder / name).read_text(encoding="utf-8-sig")
    else:
        text = zipfile.ZipFile(folder / "sample-data-master.zip").read(f"sample-data-master/data/{name}").decode("utf-8-sig")
    events = [(int(e["Start Frame"]), e["Type"], e["Team"].lower()) for e in csv.DictReader(text.splitlines())]
    starts, set_pieces = [e[0] for e in events], [e[0] for e in events if e[1] == "SET PIECE"]
    rhythm, keepers, period = Rhythm(), set(), None
    for n, frame in enumerate(sr.read_metrica(game), start=1):
        if frame.period != period:
            rhythm.reset()
            period, keepers = frame.period, set()
            for team, side in ((sr.HOME, min), (sr.AWAY, max)):
                keepers |= {side((p for p in frame.players if p.team == team), key=lambda p: p.x).id}
        if n % 2:
            continue
        k, s = bisect.bisect_right(starts, n) - 1, bisect.bisect_right(set_pieces, n) - 1
        if frame.ball is None or k < 0 or events[k][1] not in ("PASS", "RECOVERY", "SHOT", "CARRY") \
                or (s >= 0 and n - set_pieces[s] <= rd.SET_PIECE_S * sr.METRICA_FPS):
            rhythm.reset()
            continue
        side = rd._other(events[k][2])
        men = {m.key: m for m in rd.real_view(frame, side, sr.METRICA_LENGTH_M, sr.METRICA_WIDTH_M, keepers)[0]}
        rhythm.feed(frame.time_s, events[k][2], frame.ball[0] if side == sr.HOME else sr.METRICA_LENGTH_M - frame.ball[0], men)
    return {"match": f"metrica {game}", "rythme": rhythm.cases}


# --- Lecture ----------------------------------------------------------------------------------------------------------


def weights_of(n: int, seed: int, draws: int = DRAWS) -> np.ndarray:
    """Première ligne : l'échantillon ; puis `draws` tirages de matchs avec remise."""
    return np.vstack([np.ones(n), np.random.default_rng(seed).multinomial(n, [1.0 / n] * n, size=draws)])


def shares(rows: list[dict], measure: str, zone: str, kinds=("quatre", "cinq ou plus")) -> tuple[np.ndarray, list[str], np.ndarray]:
    """(instants, noms, sommes) par match : « total » d'abord, puis les termes."""
    found = {k.split("|", 3)[3] for r in rows for k in r["partage"] if k.startswith(f"{measure}|{zone}|")} - {"n", "total"}
    names = ["total", *sorted(found)]
    cells = np.array([[sum(r["partage"].get(f"{measure}|{zone}|{kind}|{name}", 0.0) for kind in kinds)
                       for name in ("n", *names)] for r in rows])
    return cells[:, 0], names, cells[:, 1:]


def excess_parts(engine: list[dict], real: list[dict], measure: str, zone: str, kinds=("quatre", "cinq ou plus"),
                 draws: int = DRAWS) -> tuple[np.ndarray, list[str], np.ndarray]:
    """Excès au réel (m) et ses parts, par tirage : (forme − valeur réelle) puis les autres termes ; leur somme est l'excès."""
    n, names, sums = shares(engine, measure, zone, kinds)
    rn, _, rs = shares(real, measure, zone, kinds)
    w, v = weights_of(len(engine), 1, draws), weights_of(len(real), 2, draws)
    means, actual = (w @ sums) / (w @ n)[:, None], (v @ rs[:, 0]) / (v @ rn)
    parts = means[:, 1:].copy()
    parts[:, names.index(SHAPE) - 1] -= actual
    return means[:, 0] - actual, [f"{SHAPE}, moins le réel" if x == SHAPE else x for x in names[1:]], parts


def mechanisms(names: list[str], parts: np.ndarray) -> tuple[list[str], np.ndarray]:
    """Cible et course d'un même rôle : un seul mécanisme, sommé."""
    keys = [f"rôle « {n.split(' : ')[1]} »" if " : " in n else n for n in names]
    grouped = list(dict.fromkeys(keys))
    return grouped, np.stack([parts[:, [i for i, k in enumerate(keys) if k == g]].sum(axis=1) for g in grouped], axis=1)


def named(excess: np.ndarray, names: list[str], parts: np.ndarray) -> str:
    """Règle de DEC-271 : le mécanisme le plus fort, borne basse au tiers de l'excès, et au-dessus du suivant. Un rôle
    sans nom (« autre ») n'est pas une cause."""
    if interval(excess)[1] <= 0.0:
        return "pas d'excès établi : aucune cause à nommer"
    names, parts = mechanisms(names, parts)
    first, second = np.argsort(-parts[0])[:2]
    share, ahead = interval(parts[:, first] / excess), interval(parts[:, first] - parts[:, second])
    ok = share[1] >= THIRD and ahead[1] > 0.0 and names[first] != UNNAMED
    return (f"{'CAUSE NOMMÉE' if ok else 'AUCUNE CAUSE NOMMÉE'} : {names[first]}, {_text(share, '%')} de l'excès (un tiers exigé) ; "
            f"avance sur « {names[second]} » {_text(ahead)}")


def _text(value: tuple[float, float, float], unit: str = " m") -> str:
    if unit == "%":
        return f"{value[0]:.1%} [{value[1]:.1%} ; {value[2]:.1%}]"
    return f"{value[0]:.2f}{unit} [{value[1]:.2f} ; {value[2]:.2f}]"


def place_table(rows: list[dict], zone: str, field: str) -> tuple[list[tuple[str, str]], np.ndarray]:
    """Contributions (m) de chaque case rôle x mouvement à la moyenne par défenseur, par tirage."""
    keys = sorted({tuple(k.split("|")[2:4]) for r in rows for k in r["partage"] if k.startswith(f"place|{zone}|")})
    cells = np.array([[[r["partage"].get(f"place|{zone}|{a}|{b}|{f}", 0.0) for f in ("n", field)] for a, b in keys] for r in rows])
    w = weights_of(len(rows), 1)
    return keys, (w @ cells[:, :, 1]) / (w @ cells[:, :, 0].sum(axis=1))[:, None]


def joining(keys: list[tuple[str, str]], table: np.ndarray) -> np.ndarray:
    """Contribution de « il rejoint sa place, elle descend » (D-86 (a)), par tirage."""
    return table[:, [i for i, (role, move) in enumerate(keys) if role in RUNNING and move == MOVES[0]]].sum(axis=1)


def held(value: tuple[float, float, float]) -> str:
    """Première condition de la règle 3 : `WAY_M` au moins en borne basse, ou moins en borne haute."""
    return "tenue" if value[1] >= WAY_M else "non tenue" if value[2] < WAY_M else "entre les deux"


def readable(out: dict) -> bool:
    return min(out["cas"]) >= rd.MIN_CASES and out["couverture"] >= 0.5


def _strata(rows: list[dict], reading: str) -> np.ndarray:
    """(matchs, strates, [cas, ballon à 1, 2, 3 s, défenseurs à 1, 2, 3 s]) : reculs cumulés depuis le départ."""
    out = np.zeros((len(rows), len(ADVANCES) * len(HEIGHTS), 7))
    for i, r in enumerate(rows):
        for case in r["rythme"]:
            y, b = case.get(reading), case["ballon"]
            if y is None:
                continue
            k = (bisect.bisect_right(ADVANCES, b[0] - b[3] + 1e-9) - 1) * len(HEIGHTS) + bisect.bisect_right(HEIGHTS, y[0]) - 1
            out[i, k] += (1.0, b[0] - b[2], b[0] - b[3], b[0] - b[4], y[0] - y[2], y[0] - y[3], y[0] - y[4])
    return out


def rhythm(engine: list[dict], real: list[dict], reading: str) -> dict:
    """Part du recul à 3 s déjà faite à 1 s et à 2 s, poids des strates du réel, strates d'au moins `MIN_CELL` cas des
    deux côtés. « défenseurs » et « ballon » : (moteur, réel) par tirage, moyenne des deux parts."""
    cells = [_strata(rows, reading) for rows in (engine, real)]
    counts = [c[:, :, 0].sum(axis=0) for c in cells]
    kept = (counts[0] >= MIN_CELL) & (counts[1] >= MIN_CELL)
    out = {"cas": [int(c.sum()) for c in counts], "couverture": counts[1][kept].sum() / max(counts[1].sum(), 1.0)}
    if not kept.any():
        return out
    weight = counts[1][kept] / counts[1][kept].sum()
    for name, first in (("ballon", 1), ("défenseurs", 4)):
        sides, detail = [], []
        for seed, c in enumerate(cells, start=1):
            total = np.tensordot(weights_of(len(c), seed), c[:, kept], axes=1)
            with np.errstate(invalid="ignore", divide="ignore"):
                back = np.nansum(total[:, :, first:first + 3] / total[:, :, :1] * weight[None, :, None], axis=1)
                part = back[:, :2] / back[:, 2:]
            sides.append(part.mean(axis=1))
            detail.append((part[0], back[0]))
        out[name], out[f"{name}, détail"] = sides, detail
    return out


def trailing(rows: list[dict], variant: str) -> float:
    """Indicateur à 3 m du `L54b1` ; une clé absente est une erreur, jamais un zéro."""
    cells = [r["sommes"][f"{TRAILING} | {variant}"] for r in rows if f"{TRAILING} | {variant}" in r["sommes"]]
    return sum(c[0] for c in cells) / sum(c[1] for c in cells)


def report(engine: list[dict], real: dict[str, list[dict]]) -> str:
    sc, mt = real["skillcorner"], real["metrica"]
    checks = [r["contrôle"] for r in engine]
    lines = [f"moteur : {len(engine)} matchs ; réel : SkillCorner {len(sc)}, Metrica {len(mt)} (rythme seulement)",
             f"contrôle : {sum(c[0] for c in checks)} cibles recalculées, plus grand écart {max(c[1] for c in checks):.6f} m"]
    for measure, title in ((LAG, "1. RETARD DU PLUS RECULÉ SUR LA MÉDIANE (D-87)"), (GAP, "2. PLUS GRAND ÉCART ENTRE VOISINS (D-88)")):
        for zone in ZONES:
            lines += ["", f"{title}, ballon à {zone}{' (lecture principale)' if zone == MAIN else ''}"]
            excess, names, parts = excess_parts(engine, sc, measure, zone)
            n, _, sums = shares(engine, measure, zone)
            rn, _, rs = shares(sc, measure, zone)
            lines.append(f"  moteur {sums[:, 0].sum() / n.sum():.2f} m ({n.sum():.0f} instants), réel {rs[:, 0].sum() / rn.sum():.2f} m "
                         f"({rn.sum():.0f}) ; excès {_text(interval(excess))}")
            groups, whole = mechanisms(names, parts)
            for i in np.argsort(-whole[0]):
                if abs(whole[0, i]) >= 0.005:
                    split = [f"{n.split(' : ')[0]} {parts[0, j]:+.2f}" for j, n in enumerate(names) if groups[i] == f"rôle « {n.split(' : ')[-1]} »"]
                    lines.append(f"    {groups[i]} : {_text(interval(whole[:, i]))}, part {_text(interval(whole[:, i] / excess), '%')}"
                                 + (f" ({', '.join(split)})" if split else ""))
            lines.append(f"  {named(excess, names, parts)}")
            for kind in ("quatre", "cinq ou plus"):
                if shares(sc, measure, zone, (kind,))[0].sum() >= rd.MIN_CASES and shares(engine, measure, zone, (kind,))[0].sum():
                    e, m, p = excess_parts(engine, sc, measure, zone, (kind,), 200)
                    m, p = mechanisms(m, p)
                    top = np.argsort(-p[0])[:3]
                    lines.append(f"    ligne à {kind} : excès {e[0]:.2f} m ; " + ", ".join(f"{m[i]} {p[0, i]:.2f}" for i in top))
    lines += ["", f"indicateur du L54b1, {TRAILING} : moteur {trailing(engine, 'toutes'):.1%}, réel {trailing(sc, 'détectés'):.1%}"]
    lines += ["", "3. ÉCART À SA PLACE, en moyenne par défenseur (D-86 (a))"]
    for zone in ZONES:
        for field in ("écart", "en route"):
            keys, table = place_table(engine, zone, field)
            down = interval(joining(keys, table))
            lines.append(f"  ballon à {zone}, {field} : {_text(interval(table.sum(axis=1)))} ; rejoint une place qui descend : "
                         f"{_text(down)}" + (f" ; {WAY_M} m exigés : {held(down)}" if (zone, field) == (MAIN, "écart") else ""))
            lines.append("    " + " ; ".join(f"{a}, {b} {table[0, i]:+.2f}" for i, (a, b) in sorted(
                enumerate(keys), key=lambda x: -abs(table[0, x[0]]))[:8]))
    lines += ["", "4. RYTHME DU RECUL : part du recul à 3 s déjà faite (moyenne des parts à 1 s et 2 s)"]
    for source, rows, reading in (("SkillCorner", sc, "métier"), ("SkillCorner", sc, "métier, tous vus"), ("SkillCorner", sc, "quatre derniers"), ("Metrica", mt, "quatre derniers")):
        out = rhythm(engine, rows, reading)
        lines.append(f"  {source}, {reading} : {out['cas'][0]} cas moteur, {out['cas'][1]} réels ; part du réel couverte {out['couverture']:.0%}")
        if not readable(out):
            lines.append(f"    pas de lecture (moins de {rd.MIN_CASES} cas, ou moins de la moitié du réel couverte)")
            continue
        for name in ("défenseurs", "ballon"):
            if name in out:
                a, b = out[name]
                (pa, ba), (pb, bb) = out[f"{name}, détail"]
                lines.append(f"    {name} : moteur {_text(interval(a), '%')}, réel {_text(interval(b), '%')}, écart {_text(interval(a - b), '%')} ; "
                             f"à 1 et 2 s {pa[0]:.0%} et {pa[1]:.0%} contre {pb[0]:.0%} et {pb[1]:.0%} ; à 3 s {ba[2]:.1f} m contre {bb[2]:.1f} m")
    lines += ["", "5. DESCRIPTIF"]
    cases = np.array([[c["ballon"], c["métier"], c["place"]] for r in engine for c in r["rythme"] if "place" in c and "métier" in c])
    if len(cases):
        moved = (cases[:, :, :1] - cases).mean(axis=0)[:, 2:]
        ahead = (cases[:, 1] - cases[:, 2]).mean(axis=0)
        lines.append(f"  après une avance du ballon ({len(cases)} cas du moteur), à 1, 2 et 3 s : ballon " + ", ".join(f"{x:.1f}" for x in moved[0])
                     + " m ; place " + ", ".join(f"{x:.1f}" for x in moved[2]) + " m ; joueurs " + ", ".join(f"{x:.1f}" for x in moved[1])
                     + f" m ; joueur au-dessus de sa place de {ahead[0]:.1f} m au départ, {ahead[4]:.1f} m à 3 s")
    total: dict[str, float] = defaultdict(float)
    for r in engine:
        for k, v in r["partage"].items():
            total[k] += v
    for zone in ZONES:
        for wide in ("trou de plus de 18 m", "18 m ou moins"):
            n = total[f"voisins|{zone}|{wide}|n"]
            if n:
                lines.append(f"  ballon à {zone}, {wide} ({n:.0f}) : un des deux voisins hors de sa place (presse, marque, couvre…) "
                             f"{total[f'voisins|{zone}|{wide}|un des deux hors de sa place'] / n:.1%}")
        n, both = total[f"cumul|{zone}|couvreur|n"], total[f"cumul|{zone}|couvreur et Teamwork|n"]
        if n:
            lines.append(f"  ballon à {zone}, couvreur ({n:.0f} instants) : retard de Teamwork du même côté {both / n:.1%}, recul cumulé "
                         f"{total[f'cumul|{zone}|couvreur et Teamwork|m'] / max(both, 1.0):.1f} m ; ligne abaissée par sa vitesse "
                         f"{total[f'cumul|{zone}|couvreur, ligne abaissée|n'] / n:.1%}, {total[f'cumul|{zone}|couvreur, ligne abaissée|m'] / n:.1f} m en moyenne")
    return "\n".join(lines)


def compare(before: list[dict], after: list[dict], real: dict[str, list[dict]]) -> str:
    """Ablation, mêmes matchs : baisse du retard moyen contre un tiers de l'excès au réel (différence appariée)."""
    if [r["match"] for r in before] != [r["match"] for r in after]:
        raise ValueError("séries non appariées : pas les mêmes matchs")
    lines = [f"{len(before)} matchs appariés"]
    for measure in (LAG, GAP):
        for zone in ZONES:
            first, names, a = excess_parts(before, real["skillcorner"], measure, zone)
            second, others, b = excess_parts(after, real["skillcorner"], measure, zone)
            drop = interval((first - second) / first)
            verdict = "pas d'excès établi avant, pas de lecture" if interval(first)[1] <= 0.0 else "confirmé" if drop[1] >= THIRD else "non confirmé" if drop[2] < THIRD else "entre les deux"
            lines += ["", f"{measure}, ballon à {zone} : excès {_text(interval(first))} -> {_text(interval(second))} ; baisse "
                          f"{_text(interval(first - second))}, soit {_text(drop, '%')} de l'excès : {verdict}"]
            table = {n: (a[0, i], 0.0) for i, n in enumerate(names)}
            for i, n in enumerate(others):
                table[n] = (table.get(n, (0.0, 0.0))[0], b[0, i])
            lines += [f"    {n} : {x:.2f} -> {y:.2f} m" for n, (x, y) in sorted(table.items(), key=lambda t: -abs(t[1][1] - t[1][0]))[:6]]
    for key in ("hors-jeu sifflés par match", "tirs par match", "buts par match"):
        x, y = (np.array([r["sommes"][key][0] for r in rows], dtype=float) for rows in (before, after))
        w = weights_of(len(x), 1)
        lines.append(f"{key} : {x.mean():.2f} -> {y.mean():.2f} ; différence {_text(interval(w @ (y - x) / len(x)), '')}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="action", required=True)
    one, two = sub.add_parser("jouer"), sub.add_parser("reel")
    one.add_argument("matchs", type=int)
    one.add_argument("--debut", type=int, default=0)
    one.add_argument("--sans", choices=sorted(ABLATIONS), help="ablation à blanc : terme coupé pendant le match")
    for p in (one, two):
        p.add_argument("--processus", type=int, default=1)
        p.add_argument("--json", required=True)
    three, four = sub.add_parser("lire"), sub.add_parser("comparer")
    for name in ("moteur", "reel"):
        three.add_argument(name)
    for name in ("avant", "apres", "reel"):
        four.add_argument(name)
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if args.action == "lire":
        print(report(rd._load(args.moteur)["matchs"], rd._load(args.reel)))
        return
    if args.action == "comparer":
        before, after = rd._load(args.avant), rd._load(args.apres)
        if before.get("sans"):
            raise SystemExit("la série « avant » porte elle-même une ablation")
        print(f"terme coupé : {before.get('sans')} -> {after.get('sans')} (None : le moteur tel quel)")
        print(compare(before["matchs"], after["matchs"], rd._load(args.reel)))
        return
    started = time.perf_counter()
    if args.action == "reel":
        with ProcessPoolExecutor(args.processus) as pool:
            out = {"skillcorner": list(pool.map(skillcorner, sr.skillcorner_ids())), "metrica": list(pool.map(metrica, sr.METRICA_GAMES))}
    else:
        check_series(args.debut, args.matchs)
        with ProcessPoolExecutor(max(1, min(args.processus, args.matchs))) as pool:
            out = {"matchs": list(pool.map(partial(play, without=args.sans), range(args.debut, args.debut + args.matchs))), "sans": args.sans}
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)
    print(f"durée {(time.perf_counter() - started) / 60.0:.1f} min", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
