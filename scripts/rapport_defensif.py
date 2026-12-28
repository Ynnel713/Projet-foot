r"""Rapport défensif de match, comparé au football réel (V2, ticket v2-realisme/L54b1, DEC-267), moteur inchangé.

Lecture seule, sans tirage. La même classe (`Reader`) lit les positions du moteur et celles du suivi réel (SkillCorner, 20
matchs ; Metrica, 2 matchs, contrôle) ; les événements réels viennent de StatsBomb (2015/16, quatre championnats).
Définitions, repères et règle à trois issues : fiche du ticket et `docs/INDICATEURS_V2.md`, section « Rapport défensif ».
Tous les seuils sont des réglages d'instrument, jamais des constantes du moteur.

Usage (PC) :
  moteur : .venv\Scripts\python.exe -m scripts.rapport_defensif jouer 100 --processus 18 --json moteur.json
  réel : .venv\Scripts\python.exe -m scripts.rapport_defensif reel --processus 18 --json reel.json
  rapport : .venv\Scripts\python.exe -m scripts.rapport_defensif lire moteur.json reel.json
  cas à relire : .venv\Scripts\python.exe -m scripts.rapport_defensif cas 0"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import bisect
import csv
import json
import math
import random
import statistics
import sys
import time
import zipfile
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts import suivi_reel as sr
from scripts.diagnostic_attaquants_libres import SET_PIECE_S, ReceptionTracker
from scripts.graines_validation import check_series
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from scripts.sonde_alignement_ligne import kept_onside, spread
from scripts.sonde_bloc import Probe as BlocProbe
from scripts.v2_chain import SET_PIECE_KINDS
from scripts.v2_indicators import COUNTER_WINDOW_S, ZONE14_DEPTH_M, ZONE14_HALF_WIDTH_M
from v2engine import bloc as bloc_module
from v2engine import match
from v2engine.couloirs import WIDE_EDGE_M
from v2engine.defense import HOLE_AWAY_M, HOLE_FILLED_M, PRESSEUR, line_exit, own_goal
from v2engine.gardien import face_to_face
from v2engine.offside import OFFSIDE_TOLERANCE_M
from v2engine.restart import CORNER, FREE_KICK, PENALTY, THROW_IN
from v2engine.situation import DEFENSE_PLACEE
from v2engine.trace import HORS_JEU, PASSE, REMISE, TIR

BACKS = frozenset({"DC", "LB", "RB", "LWB", "RWB"})
REAL_BACKS = frozenset({"CB", "LCB", "RCB", "LB", "RB", "LWB", "RWB"})
BANDS = ((25.0, "25 m ou moins"), (40.0, "25-40 m"), (70.0, "40-70 m"))  # distance du ballon au but défendu
STEP_S = 0.5
GAP_M, LAG_M = 18.0, 3.0
FREE_M = (3.0, 5.0)
BOX_DEPTH_M, BOX_HALF_M = 16.5, 20.16
AHEAD_M = (25.0, 40.0)  # D-74
BYLINE_M, BYLINE_SIDE_M = 6.0, (9.16, 20.16)  # D-57
CUTBACK_DEPTH_M, CUTBACK_HALF_M, EPISODE_GAP_S = (9.0, 20.0), 9.16, 0.5
OWN_THIRD_M, CHECK_M = 35.0, 40.0
AFTER_LOSS_S = 10.0
FOUL_BANDS = ((35.0, "35 m ou moins, hors surface"), (70.0, "35-70 m"), (1e9, "au-delà de 70 m"))
CHAIN_S, LURED_S = 3.0, 1.0  # la seconde sert aussi de durée minimale d'une sortie
SEVERITIES = ("imprudente", "inconsidérée", "excès d'engagement")
LIMIT_M = 0.5
TOLERANCE, MIN_CASES, DRAWS = 0.20, 30, 2000
NO_READING = f"pas de lecture (moins de {MIN_CASES} cas)"
SECONDS_PER_MATCH, PARALLEL_EFFICIENCY = 95.0, 0.65

# (n°, clé, source réelle) : une seule lecture principale par ligne, déclarée avant la série (fiche `L54b1`)
PRIMARY = (
    ("1", "trou de plus de 18 m entre deux voisins, ballon à 25-40 m", "skillcorner", "détectés"),
    ("2a", "défenseur à plus de 3 m derrière la médiane, ballon à 25-40 m", "skillcorner", "détectés"),
    ("2b", "passes avec un attaquant gardé en jeu par le plus reculé seul", "skillcorner", "toutes"),
    ("5", "attaquant en jeu dans la surface, libre à 3 m, ballon à 25 m ou moins", "skillcorner", "toutes"),
    ("6", "axe devant la surface vide, ballon à 25-40 m", "skillcorner", "détectés"),
    ("7", "largeur (m), ballon dans l'axe, à 40-70 m", "skillcorner", "toutes"),
    ("8", "fautes à 35 m ou moins de son but, surface comprise (part)", "statsbomb", ""),
    ("9", "hors-jeu sifflés par match", "statsbomb", ""),
    ("10a", "passes du jeu courant des défenseurs réussies (part)", "statsbomb", ""),
    ("10b", "ballons perdus, repris à 35 m ou moins de son but, par match", "statsbomb", ""),
    ("10c", "tir adverse en 10 s après ces pertes (part)", "statsbomb", ""),
    ("11a", "buts, origine : coup de pied arrêté (part)", "statsbomb", ""),
    ("11b", "buts, origine : contre (part)", "statsbomb", ""),
    ("D-57", "centre en retrait au lâcher : attaquant de la zone libre à 3 m", "skillcorner", "toutes"),
    ("D-59", "réception dans l'axe devant la surface sans défenseur à 5 m", "skillcorner", "toutes"),
    ("D-74", "attaquant sans ballon à 25-40 m, libre à 5 m, ballon à 25-40 m", "skillcorner", "toutes"),
)
ORIGINS = ("coup de pied arrêté", "touche", "contre", "jeu posé")


@dataclass(frozen=True)
class Man:
    """Un joueur vu de l'équipe qui défend : `depth` distance à la ligne de but défendue, `side` écart signé à l'axe."""
    key: str
    depth: float
    side: float
    back: bool = False  # défenseur de métier
    seen: bool = True  # faux : position estimée hors de l'image (SkillCorner)

    def gap(self, other: Man) -> float:
        return math.hypot(self.depth - other.depth, self.side - other.side)


def band(depth: float) -> str | None:
    return next((label for limit, label in BANDS if depth <= limit), None)


def widest_gap(backs: list[Man]) -> float | None:
    """Plus grand écart en largeur entre deux voisins ; None à moins de quatre défenseurs de métier."""
    sides = sorted(b.side for b in backs)
    return max(b - a for a, b in zip(sides, sides[1:])) if len(sides) >= 4 else None


def ahead_of_line(attacker: Man, defenders: list[Man], ball_depth: float) -> bool:
    """Hors-jeu de position, gardien supposé dernier homme : au-delà du dernier joueur de champ et du ballon."""
    return attacker.depth < min(min(d.depth for d in defenders), ball_depth) - OFFSIDE_TOLERANCE_M


class Reader:
    """Relevé d'un match, au rythme du suivi (10 images par seconde), sur les seules positions. `add(clé, num, den)`
    cumule une part ou une moyenne ; la clé porte la variante : « toutes » (positions estimées comprises) ou
    « détectés » (tous les défenseurs qui comptent à l'image). Au moteur, les deux sont égales."""

    def __init__(self) -> None:
        self.sums: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])
        self.histogram: Counter = Counter()  # (mesure, valeur arrondie à 0,5 m)
        self.tracker = ReceptionTracker()
        self.next_s = self.now = 0.0
        self.byline: tuple[float, list[Man], list[Man], bool] | None = None
        self.cases: list[tuple] = []

    def add(self, key: str, value: float, seen: bool, count: float = 1.0) -> None:
        for variant in ("toutes", "détectés")[:1 + seen]:
            cell = self.sums[f"{key} | {variant}"]
            cell[0] += value
            cell[1] += count

    def reset(self) -> None:
        """Changement de période ou ballon mort : aucune réception ne passe la coupure ; un centre en retrait est clos."""
        self.tracker.reset()
        if self.byline is not None:
            self._cutback()
        self.next_s = -1.0

    def step(self, t: float, holder: str | None, team: str | None, keeper: bool, ball: tuple[float, float] | None,
             defenders: list[Man], attackers: list[Man], quiet: bool) -> None:
        """Une image, ballon en jeu. `ball`, `defenders`, `attackers` (porteur compris) : joueurs de champ vus du but que
        défend l'équipe sans ballon ; `quiet` : coup de pied arrêté en cours ou récent, rien n'est relevé."""
        self.tracker.feed(holder, team, lambda: self._reception(holder, defenders, attackers, keeper or quiet))
        if self.byline is not None and (holder is None or t - self.byline[0] > EPISODE_GAP_S):
            if t - self.byline[0] > EPISODE_GAP_S:
                self._cutback()
        if holder is None or keeper or quiet or ball is None or len(defenders) < 8:
            return
        others = [a for a in attackers if a.key != holder]
        if ball[0] <= BYLINE_M and BYLINE_SIDE_M[0] < abs(ball[1]) <= BYLINE_SIDE_M[1]:
            self.byline = (t, defenders, others, all(d.seen for d in defenders))
        if t + 1e-9 >= self.next_s:
            self.next_s = t + STEP_S
            self.now = t
            self._instant(ball, defenders, others)

    def _cutback(self) -> None:
        _, defenders, others, seen = self.byline
        self.byline = None
        self.add("centre en retrait : épisodes par match", 1.0, seen, 0.0)  # dénominateur posé dans `result`
        zone = [a for a in others if CUTBACK_DEPTH_M[0] <= a.depth <= CUTBACK_DEPTH_M[1] and abs(a.side) <= CUTBACK_HALF_M]
        for a in zone:
            self.add("centre en retrait au lâcher : attaquant de la zone libre à 3 m",
                     min(a.gap(d) for d in defenders) > FREE_M[0], seen and a.seen)

    def _reception(self, holder: str, defenders: list[Man], attackers: list[Man], skip: bool) -> dict | None:
        man = next((a for a in attackers if a.key == holder), None)
        if skip or man is None or not man.seen or not defenders:
            return None
        return {"depth": man.depth, "side": man.side, "gap": min(man.gap(d) for d in defenders),
                "seen": all(d.seen for d in defenders)}

    def _instant(self, ball, defenders: list[Man], others: list[Man]) -> None:
        depth, side = ball
        zone = band(depth)
        if zone is None:
            return
        everyone = all(d.seen for d in defenders)
        backs = [d for d in defenders if d.back]
        gap = widest_gap(backs)
        if gap is not None:
            seen = all(b.seen for b in backs)
            holes = float(gap > GAP_M)
            self.add(f"trou de plus de 18 m entre deux voisins, ballon à {zone}", holes, seen)
            self.add(f"trou de plus de 18 m, ligne à {'quatre' if len(backs) == 4 else 'cinq ou plus'}, ballon à {zone}",
                     holes, seen)
            lag = spread([b.depth for b in backs])
            self.add(f"défenseur à plus de 3 m derrière la médiane, ballon à {zone}", lag > LAG_M, seen)
            if seen:
                line = statistics.median(b.depth for b in backs)
                self.histogram[f"distance de la ligne à son but (m), ballon à {zone}|{round(2 * line) / 2}"] += 1
                self.histogram[f"plus grand écart entre voisins (m), ballon à {zone}|{round(2 * gap) / 2}"] += 1
                self.histogram[f"retard sur la médiane (m), ballon à {zone}|{round(2 * lag) / 2}"] += 1
            if holes:
                self.cases.append(("trou", zone, round(self.now, 1), round(gap, 1), sorted(round(b.side, 1) for b in backs)))
        sides = [d.side for d in defenders]
        lane = "dans un couloir extérieur" if abs(side) > WIDE_EDGE_M else "dans l'axe"
        self.add(f"largeur (m), ballon {lane}, à {zone}", max(sides) - min(sides), everyone)
        if depth > BANDS[1][0]:
            return
        empty = not any(ZONE14_DEPTH_M[0] <= d.depth <= ZONE14_DEPTH_M[1] and abs(d.side) <= ZONE14_HALF_WIDTH_M
                        for d in defenders)
        self.add(f"axe devant la surface vide, ballon à {zone}", empty, everyone)
        if depth <= BOX_DEPTH_M and abs(side) <= BOX_HALF_M:
            self.add("axe devant la surface vide, ballon dans la surface", empty, everyone)
        for a in others:
            near = min(a.gap(d) for d in defenders)
            seen = a.seen and everyone
            onside = not ahead_of_line(a, defenders, depth)
            if a.depth <= BOX_DEPTH_M and abs(a.side) <= BOX_HALF_M:
                for m in FREE_M:
                    if onside:
                        self.add(f"attaquant en jeu dans la surface, libre à {m:g} m, ballon à {zone}", near > m, seen)
                    self.add(f"attaquant dans la surface, hors-jeu compris, libre à {m:g} m, ballon à {zone}", near > m, seen)
            if AHEAD_M[0] < math.hypot(a.depth, a.side) <= AHEAD_M[1]:
                place = "couloir extérieur" if abs(a.side) > WIDE_EDGE_M else "axe"
                self.add(f"attaquant sans ballon à 25-40 m, libre à 5 m, ballon à {zone}", near >= FREE_M[1], seen)
                self.add(f"attaquant sans ballon à 25-40 m, {place}, libre à 5 m, ballon à {zone}", near >= FREE_M[1], seen)

    def on_pass(self, passer_depth: float, defenders: list[Man], others: list[Man]) -> None:
        if len(defenders) < 8:
            return
        kept = kept_onside([d.depth for d in defenders], [a.depth for a in others], passer_depth)
        self.add("passes avec un attaquant gardé en jeu par le plus reculé seul", kept > 0,
                 all(m.seen for m in (*defenders, *others)))

    def result(self, half_width: float) -> dict:
        if self.byline is not None:
            self._cutback()
        self.tracker.reset()
        for r in self.tracker.done:
            if r["images"] >= 3 and ZONE14_DEPTH_M[0] <= r["depth"] <= ZONE14_DEPTH_M[1] \
                    and abs(r["side"]) <= half_width / 3.0:
                for m in FREE_M:
                    self.add(f"réception dans l'axe devant la surface sans défenseur à {m:g} m", r["gap"] >= m, r["seen"])
        for variant in ("toutes", "détectés"):
            self.sums[f"centre en retrait : épisodes par match | {variant}"][1] = 1.0
        return {"sommes": {k: [round(a, 3), b] for k, (a, b) in self.sums.items()}, "histogrammes": dict(self.histogram)}


# --- Moteur ---------------------------------------------------------------------------------------------------------


def _other(team: str) -> str:
    return "away" if team == "home" else "home"


class Exits:
    """Sorties des défenseurs de métier de leur ligne, lues toutes les 0,5 s sur les positions. Une sortie : défense
    placée perçue, joueur vu à sa place depuis le début de la phase, hors de sa ligne (`defense.line_exit`) par rapport à
    sa place actuelle et à celles de la dernière seconde (sinon c'est la place qui a bougé avec le ballon, pas le joueur),
    pendant 1 s ou plus. En chaîne : elle commence après celle d'un autre, en 3 s ou moins, sa place encore vide."""

    def __init__(self) -> None:
        self.count: Counter = Counter()
        self.cases: list[tuple] = []
        self.reset()

    def reset(self) -> None:
        self.home: set[str] = set()
        self.past: list[dict] = []  # places des derniers relevés
        self.out: dict[str, dict] = {}  # joueur -> sortie en cours
        self.alone: dict[str, list] = {}  # joueur attiré -> [début, presseur, déjà compté]

    def step(self, t: float, field: list, places: dict, rivals: list, roles: dict) -> None:
        """`field` : joueurs de champ qui défendent ; `places` : place de chaque défenseur de métier ; `rivals` :
        adversaires de champ ; `roles` : joueur -> (rôle, situation perçue)."""
        goal = own_goal(field[0].team)
        self.past = [*self.past, places][-1 - round(LURED_S / STEP_S):]
        for p in (q for q in field if q.poste in BACKS):
            place = places[p.name]
            if p.position.distance_to(place) <= HOLE_AWAY_M:
                self.home.add(p.name)
            role, situation = roles.get(p.name, ("", None))
            exited = p.name in self.home and situation == DEFENSE_PLACEE \
                and all(line_exit(p.position, past[p.name], goal) for past in self.past)
            if not exited:
                self.out.pop(p.name, None)
                self.alone.pop(p.name, None)
                continue
            self._exit(t, p, field, places)
            near = min((p.position.distance_to(r.position) for r in rivals), default=math.inf)
            if near <= HOLE_FILLED_M:
                self.alone.pop(p.name, None)
            else:
                self._alone(t, p, role == PRESSEUR, round(p.position.distance_to(place), 1), round(near, 1))

    def _exit(self, t: float, p, field: list, places: dict) -> None:
        if p.name not in self.out:
            before = [n for n, e in self.out.items() if 0.0 < t - e["start"] <= CHAIN_S + 1e-9 and not any(
                m.name != n and m.position.distance_to(places[n]) <= HOLE_FILLED_M for m in field)]
            self.out[p.name] = {"start": t, "poste": p.poste, "before": before, "counted": False}
        e = self.out[p.name]
        if e["counted"] or t - e["start"] < LURED_S - 1e-9:
            return
        e["counted"] = True
        self.count["sorties, centraux" if p.poste == "DC" else "sorties, latéral"] += 1
        first = [n for n in e["before"] if self.out.get(n, {}).get("counted")]
        if first:
            central = p.poste == "DC" and any(self.out[n]["poste"] == "DC" for n in first)
            pair = "deux centraux" if central else "avec un latéral"
            self.count[f"sorties en chaîne, {pair}"] += 1
            self.cases.append(("chaîne", pair, [(n, round(self.out[n]["start"], 1)) for n in first], p.name,
                               round(e["start"], 1)))

    def _alone(self, t: float, p, presser: bool, away: float, near: float) -> None:
        episode = self.alone.setdefault(p.name, [t, presser, False])
        if t - episode[0] < LURED_S - 1e-9:
            return
        kind = "presseur" if episode[1] else "sans presser"
        self.count[f"attiré hors de sa zone, {kind} : secondes"] += STEP_S if episode[2] else t - episode[0]
        if not episode[2]:
            episode[2] = True
            self.count[f"attiré hors de sa zone, {kind} : épisodes"] += 1
            self.cases.append(("attiré", kind, round(t, 1), p.name, p.poste, away, near))


class EngineProbe(BlocProbe):
    """Observateur du match : adapte les états du moteur à `Reader`, suit les sorties et la chaîne des porteurs."""

    def __init__(self) -> None:
        super().__init__()
        self.reader, self.exits = Reader(), Exits()
        self.trace = None
        self.players = ()
        self.now_s = 0.0
        self.set_piece_s, self.n_restarts, self.n_shots, self.n_events = -99.0, 0, 0, 0
        self.n_offsides, self.taker = 0, None
        self.touches: list[tuple[float, str | None, str | None, bool, float]] = []  # (t, équipe, joueur, gardien, x)
        self.faced: list[bool] = []  # par tir : face-à-face au départ
        self.limits: Counter = Counter()
        self.restart = False
        self.last_reset = True

    def view(self, team: str, players) -> tuple[list[Man], list[Man]]:
        """Joueurs de champ (défenseurs, attaquants) vus du but que défend `team`."""
        goal = own_goal(team)
        men = {True: [], False: []}
        for p in players:
            if p.poste != "GK":
                men[p.team == team].append(Man(p.name, abs(p.position.x - goal.x), p.position.y - goal.y, p.poste in BACKS))
        return men[True], men[False]

    def __call__(self, now_s: float, players, ball, scoring_team) -> None:
        super().__call__(now_s, players, ball, scoring_team)
        if self.trace is None:
            return
        self.players, self.now_s = players, now_s
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        self._shots(players)
        if len(self.trace.offsides) > self.n_offsides:  # coup franc de hors-jeu : le moteur donne le ballon sans remise tracée
            self.n_offsides, self.taker, self.set_piece_s = len(self.trace.offsides), ball.holder, now_s
            self._cut(now_s)
        self._first_time(now_s, players, ball)
        for r in self.trace.restarts[self.n_restarts:]:
            if r.kind in (CORNER, FREE_KICK):
                self.set_piece_s = now_s
            else:  # le lanceur est le porteur précédent, comme côté réel (`diagnostic_attaquants_libres`)
                self.reader.tracker.last = ("", r.team)
        self.n_restarts = len(self.trace.restarts)
        if ball.restart is not None or ball.set_piece is not None or scoring_team is not None:
            if not self.last_reset:
                self._cut(now_s)
            self.last_reset, self.taker = True, None
            return
        self.last_reset = False
        if holder is not None and holder.name != self.taker:
            self.taker = None
        if holder is not None and self.taker is None and (not self.touches or self.touches[-1][2] != holder.name):
            self.touches.append((now_s, holder.team, holder.name, holder.poste == "GK", ball.position.x))
        if holder is None:
            self.reader.step(now_s, None, None, False, None, [], [], False)
            return
        team = _other(holder.team)
        goal = own_goal(team)
        defenders, attackers = self.view(team, players)
        sampled = now_s + 1e-9 >= self.reader.next_s
        quiet = now_s - self.set_piece_s <= SET_PIECE_S
        self.reader.step(now_s, holder.name, holder.team, holder.poste == "GK",
                         (abs(ball.position.x - goal.x), ball.position.y - goal.y), defenders, attackers, quiet)
        if self.exits_team != team:
            self.exits.reset()
            self.exits_team = team
        if sampled and self.bloc is not None and holder.poste != "GK" and not quiet:
            field = [p for p in players if p.team == team and p.poste != "GK"]
            places = {p.name: self.bloc.reference(p, ball.position, DEFENSE_PLACEE, now_s) for p in field if p.poste in BACKS}
            self.exits.step(now_s, field, places, [p for p in players if p.team != team and p.poste != "GK"],
                            {n: (i[0], i[3]) for n, i in self.intent.items()})

    exits_team: str | None = None

    def _cut(self, now_s: float) -> None:
        """Ballon mort : ni réception, ni sortie, ni ballon perdu ne passe la coupure."""
        self.reader.reset()
        self.exits.reset()
        self.touches.append((now_s, None, None, False, 0.0))

    def _first_time(self, now_s: float, players, ball) -> None:
        """Passe ou tir en une touche : le joueur n'est jamais porteur, mais il a joué le ballon (StatsBomb le compte)."""
        for e in self.trace.events[self.n_events:]:
            if e.kind not in (PASSE, TIR):
                continue
            if taken_from_restart(e, self.trace.events):
                self.taker = None  # la remise est jouée : s'il retouche le ballon, c'est dans le jeu
            elif (not self.touches or self.touches[-1][2] != e.player):
                poste = next((p.poste for p in players if p.name == e.player), None)
                self.touches.append((now_s, e.team, e.player, poste == "GK", ball.position.x))
        self.n_events = len(self.trace.events)

    def _shots(self, players) -> None:
        for s in self.trace.shots[self.n_shots:]:
            shooter = next((p for p in players if p.name == s.player), None)
            rivals = [p for p in players if p.team != s.team]
            keeper = next((p for p in rivals if p.poste == "GK"), None)
            self.faced.append(bool(shooter and keeper and s.origin != "penalty" and face_to_face(keeper, shooter, rivals)))
        self.n_shots = len(self.trace.shots)

    def launch(self, real):
        def pass_launch(passer, *args, **kwargs):
            if self.players and not self.restart and self.now_s - self.set_piece_s > SET_PIECE_S \
                    and not any(r.kind in (CORNER, FREE_KICK) for r in self.trace.restarts[self.n_restarts:]):
                team = _other(passer.team)
                defenders, attackers = self.view(team, self.players)
                depth = abs(passer.position.x - own_goal(team).x)
                others = [a for a in attackers if a.key != passer.name]
                self.reader.on_pass(depth, defenders, others)
                self._limit(depth, defenders, others)
            return real(passer, *args, **kwargs)
        return pass_launch

    def _limit(self, ball_depth: float, defenders: list[Man], others: list[Man]) -> None:
        line = min(d.depth for d in defenders)
        self.limits["passes"] += 1
        if line >= ball_depth or not others:
            return
        gap = min(abs(a.depth - line) for a in others)
        if gap <= LIMIT_M:
            self.limits["0 à 0,3 m" if gap <= OFFSIDE_TOLERANCE_M else "0,3 à 0,5 m"] += 1

    def restart_wrap(self, real):
        def play_restart(*args, **kwargs):
            self.restart = True
            try:
                return real(*args, **kwargs)
            finally:
                self.restart = False
        return play_restart


def losses(touches: list[tuple], shots: list[tuple[float, str]], length: float = 105.0) -> list[tuple[float, float, str, bool]]:
    """Ballons perdus dans le jeu : (instant, distance de la reprise au but de l'équipe qui perd, équipe, tir adverse en
    10 s). Le porteur change d'équipe sans ballon mort ni tir entre les deux ; reprise par un gardien exclue."""
    out = []
    for before, after in zip(touches, touches[1:]):
        if before[1] is None or after[1] is None or before[1] == after[1] or after[3]:
            continue
        if any(before[0] - 1e-9 <= t <= after[0] + 1e-9 and team == before[1] for t, team in shots):
            continue
        depth = after[4] if before[1] == "home" else length - after[4]
        out.append((after[0], depth, before[1], any(after[0] <= t <= after[0] + AFTER_LOSS_S and team == after[1]
                                                    for t, team in shots)))
    return out


def pass_outcomes(trace, touches: list[tuple], postes: dict[str, str]) -> list[tuple[float, str, bool]]:
    """Passes du jeu des défenseurs de métier : (instant, passeur, réussie). Réussie : le premier joueur à toucher le
    ballon ensuite (porteur, passe en une touche ou tête) est un coéquipier ; ballon mort ou adversaire : ratée."""
    heads = [(h.minute * 60.0, h.team, h.player, False, h.x) for h in trace.headers]
    line = sorted([*touches, *heads], key=lambda r: r[0])
    times = [r[0] for r in line]
    out = []
    for e in trace.events:
        if e.kind != PASSE or postes.get(e.player) not in BACKS or taken_from_restart(e, trace.events):
            continue
        t = e.minute * 60.0
        k = bisect.bisect_right(times, t + 1e-6)
        while k < len(line) and line[k][2] == e.player:
            k += 1
        if k < len(line):
            out.append((t, e.player, line[k][1] == e.team))
    return out


def goal_family(line: list[tuple[float, object, str | None]], team, end: float) -> str:
    """Famille d'un but, même fonction au moteur et au réel. `line` : gestes balle au pied et remises (instant, équipe,
    remise ou None), dans l'ordre, jusqu'au tir (`end`). En remontant : première remise de l'équipe, ou reprise du ballon à
    l'adversaire. Un contrôle raté ou un dégagement adverse n'est pas un geste balle au pied : il ne coupe pas l'attaque."""
    start = end
    for t, who, restart in reversed(line):
        if who != team:
            return ORIGINS[2] if end - start <= COUNTER_WINDOW_S else ORIGINS[3]
        start = t
        if restart == "penalty":
            return ORIGINS[0]
        if restart is not None:
            return restart if end - t <= COUNTER_WINDOW_S else ORIGINS[3]
    return "inclassable"


def engine_line(events, touches: list[tuple]) -> list[tuple[float, str, str | None]]:
    """Gestes et remises d'un match du moteur, pour `goal_family`."""
    kinds = {PENALTY: "penalty", THROW_IN: ORIGINS[1], **{k: ORIGINS[0] for k in SET_PIECE_KINDS if k != PENALTY}}
    line = [(t, team, None) for t, team, *_ in touches if team is not None]
    line += [(e.minute * 60.0, e.team, kinds.get(e.detail, ORIGINS[3])) for e in events if e.kind == REMISE]
    line += [(e.minute * 60.0, _other(e.team), ORIGINS[0]) for e in events if e.kind == HORS_JEU]  # coup franc non tracé
    return sorted(line, key=lambda row: row[0])


def taken_from_restart(e, events) -> bool:
    """Vrai si la passe ou le tir `e` est la remise elle-même (coup franc, hors-jeu compris) : ni geste du jeu, ni ballon à
    perdre."""
    cause = None if e.cause is None else events[e.cause]
    return cause is not None and (cause.kind == REMISE and cause.player == e.player
                                  or cause.kind == HORS_JEU and cause.team != e.team)


def engine_goals(trace, touches: list[tuple]) -> list[tuple[object, int | None, str | None]]:
    """Buts du moteur : (but, rang du tir, famille) ; ni tir ni famille pour un but contre son camp ; ballon conduit dans le but
    par une équipe qui n'a pas encore tiré : pas de tir, famille lue à l'instant du but."""
    line, out = engine_line(trace.events, touches), []
    for g in trace.goals:
        if g.own_goal:
            out.append((g, None, None))
            continue
        k = max((i for i, s in enumerate(trace.shots) if s.team == g.team and s.minute <= g.minute + 1e-9), default=None)
        end = (g if k is None else trace.shots[k]).minute * 60.0
        out.append((g, k, goal_family([row for row in line if row[0] <= end + 1e-6], g.team, end)))
    return out


def match_events(trace, probe: EngineProbe) -> dict[str, list[float]]:
    """Événements d'un match du moteur, mêmes clés que `statsbomb_match`."""
    out: dict[str, list[float]] = {}
    fouls = Counter()
    for f in trace.fouls:
        goal = own_goal(f.team)
        depth, side = abs(f.x - goal.x), abs(f.y - goal.y)
        fouls["surface" if depth <= BOX_DEPTH_M and side <= BOX_HALF_M else
              next(label for limit, label in FOUL_BANDS if depth <= limit)] += 1
    for s in SEVERITIES:
        out[f"fautes, gravité : {s} (part)"] = [sum(f.severity == s for f in trace.fouls), len(trace.fouls)]
    lost = losses(probe.touches, [(s.minute * 60.0, s.team) for s in trace.shots])
    passes = pass_outcomes(trace, probe.touches, {p.name: p.poste for p in probe.players})
    families, extra, own = Counter(), Counter(), 0
    for g, k, family in engine_goals(trace, probe.touches):
        if g.own_goal:
            own += 1
            continue
        families[family] += 1
        extra["passe dans le dos"] += k is not None and trace.shots[k].origin == "passe en profondeur"
        extra["face-à-face"] += k is not None and probe.faced[k]
    out.update(assemble(fouls, len(trace.offsides), [ok for _, _, ok in passes], [(d, shot) for _, d, _, shot in lost], families))
    n = sum(families.values())
    out.update({f"buts, moteur seul : {k} (part)": [extra[k], n] for k in ("passe dans le dos", "face-à-face")})
    out["buts contre son camp par match"] = [own, 1]
    for k in ("0 à 0,3 m", "0,3 à 0,5 m"):
        out[f"passes avec un attaquant à la limite, {k} de la ligne (part)"] = [probe.limits[k], probe.limits["passes"]]
    for k in ("sorties, centraux", "sorties, latéral", "sorties en chaîne, deux centraux", "sorties en chaîne, avec un latéral",
              *(f"attiré hors de sa zone, {w} : {u}" for w in ("sans presser", "presseur") for u in ("épisodes", "secondes"))):
        out[f"{k} par match"] = [probe.exits.count[k], 1]
    return out


def assemble(fouls: Counter, offsides: int, passes: list[bool], lost: list[tuple[float, bool]], families: Counter) -> dict:
    """Compteurs d'un match, moteur ou StatsBomb : [numérateur, dénominateur] par clé."""
    total, scored = sum(fouls.values()), sum(families.values())
    near = [(d, shot) for d, shot in lost if d <= OWN_THIRD_M]
    out = {"fautes par match": [total, 1], "hors-jeu sifflés par match": [offsides, 1],
           "fautes à 35 m ou moins de son but, surface comprise (part)": [fouls["surface"] + fouls[FOUL_BANDS[0][1]], total],
           "passes du jeu courant des défenseurs réussies (part)": [sum(passes), len(passes)],
           "passes du jeu courant des défenseurs par match": [len(passes), 1],
           "ballons perdus, repris à 35 m ou moins de son but, par match": [len(near), 1],
           "ballons perdus, repris à 40 m ou moins de son but, par match": [sum(d <= CHECK_M for d, _ in lost), 1],
           "tir adverse en 10 s après ces pertes (part)": [sum(shot for _, shot in near), len(near)],
           "buts hors contre son camp par match": [scored, 1]}
    for zone in ("surface", *(label for _, label in FOUL_BANDS)):
        out[f"fautes, zone : {zone} (part)"] = [fouls[zone], total]
    for family in (*ORIGINS, "inclassable"):
        out[f"buts, origine : {family} (part)"] = [families[family], scored]
        out[f"buts, origine : {family}, par match"] = [families[family], 1]
    return out


def play(i: int, duration_minutes: float = 90.0, keep_cases: bool = False, probe: EngineProbe | None = None) -> dict:
    """Un match du moteur ; `probe` : relevé élargi (`scripts.sonde_ligne_reelle`, ticket v2-realisme/L196)."""
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    probe = probe or EngineProbe()
    real = match.think, bloc_module.Bloc.update, match.pass_launch, match._play_restart
    match.think, bloc_module.Bloc.update = probe.think(real[0]), probe.bloc_update(real[1])
    match.pass_launch, match._play_restart = probe.launch(real[2]), probe.restart_wrap(real[3])
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=probe,
                                     on_start=lambda t: setattr(probe, "trace", t))
    finally:
        match.think, bloc_module.Bloc.update, match.pass_launch, match._play_restart = real
    out = {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
           "empreinte": fingerprint(trace), **probe.reader.result(34.0)}
    out["sommes"].update(match_events(trace, probe))
    if keep_cases:
        lost = losses(probe.touches, [(s.minute * 60.0, s.team) for s in trace.shots])
        out["cas"] = {"trou": probe.reader.cases, "sorties": probe.exits.cases,
                      "pertes": [row for row in lost if row[1] <= OWN_THIRD_M]}
    return out


# --- Réel : positions -----------------------------------------------------------------------------------------------


def real_view(frame, team: str, length: float, width: float, keepers: set[str]) -> tuple[list[Man], list[Man]]:
    men = {True: [], False: []}
    for p in frame.players:
        if p.id not in keepers:
            depth = p.x if team == sr.HOME else length - p.x
            men[p.team == team].append(Man(p.id, depth, p.y - width / 2.0, p.role in REAL_BACKS, p.detected))
    return men[True], men[False]


def _skillcorner_passes(match_id: str) -> tuple[list[int], dict[int, str]]:
    """Numéros des images lues par `read_skillcorner`, dans son ordre, et passes du jeu {image du départ : passeur}."""
    folder = sr.DATA_DIR / "skillcorner" / match_id
    numbers = []
    with (folder / f"{match_id}_tracking_extrapolated.jsonl").open(encoding="utf-8") as stream:
        for line in stream:
            raw = json.loads(line)
            if raw["period"] is not None and raw["timestamp"] is not None:
                numbers.append(int(raw["frame"]))
    with (folder / f"{match_id}_dynamic_events.csv").open(encoding="utf-8", newline="") as stream:
        passes = {int(r["frame_end"]): r["player_id"] for r in csv.DictReader(stream)
                  if r["event_type"] == "player_possession" and r["end_type"] == "pass"}
    return numbers, passes


def skillcorner(match_id: str, reader: Reader | None = None) -> dict:
    pitch = sr.skillcorner_match(match_id)
    reader = reader or Reader()
    numbers, passes = _skillcorner_passes(match_id)
    period = None
    for number, frame in zip(numbers, sr.read_skillcorner(match_id), strict=True):
        if frame.period != period:
            reader.reset()
            period = frame.period
        keepers = {p.id for p in frame.players if p.role == "GK"}
        holder = next((p for p in frame.players if p.id == frame.holder), None) if frame.holder else None
        quiet = frame.phase in (None, "set_play")
        if holder is None:
            reader.step(frame.time_s, None, None, False, None, [], [], False)
        else:
            team = _other(holder.team)
            defenders, attackers = real_view(frame, team, pitch.length_m, pitch.width_m, keepers)
            ball = None if frame.ball is None else (frame.ball[0] if team == sr.HOME else pitch.length_m - frame.ball[0],
                                                    frame.ball[1] - pitch.width_m / 2.0)
            reader.step(frame.time_s, holder.id, holder.team, holder.id in keepers, ball, defenders, attackers, quiet)
        passer = next((p for p in frame.players if p.id == passes.get(number)), None)
        if passer is not None and not quiet:
            team = _other(passer.team)
            defenders, attackers = real_view(frame, team, pitch.length_m, pitch.width_m, keepers)
            depth = passer.x if team == sr.HOME else pitch.length_m - passer.x
            reader.on_pass(depth, defenders, [a for a in attackers if a.key != passer.id])
    return {"match": match_id, **reader.result(pitch.width_m / 2.0)}


def metrica(game: int, reader: Reader | None = None) -> dict:
    """Contrôle des positions estimées : tous les joueurs sont suivis. Ni postes ni porteur dans la source : équipe au
    ballon lue dans les événements, porteur = son joueur le plus proche du ballon ; les lignes 1 et 2a sont absentes."""
    path = sr.DATA_DIR / "metrica" / f"Sample_Game_{game}" / f"Sample_Game_{game}_RawEventsData.csv"
    if path.exists():
        text = path.read_text(encoding="utf-8-sig")
    else:
        name = f"sample-data-master/data/Sample_Game_{game}/Sample_Game_{game}_RawEventsData.csv"
        text = zipfile.ZipFile(sr.DATA_DIR / "metrica" / "sample-data-master.zip").read(name).decode("utf-8-sig")
    events = [(int(e["Start Frame"]), e["Type"], e["Team"].lower()) for e in csv.DictReader(text.splitlines())]
    starts = [e[0] for e in events]
    set_pieces = [e[0] for e in events if e[1] == "SET PIECE"]
    reader, keepers, period = reader or Reader(), set(), None
    for n, frame in enumerate(sr.read_metrica(game), start=1):
        if frame.period != period:
            reader.reset()
            period, keepers = frame.period, set()
            for team, side in ((sr.HOME, min), (sr.AWAY, max)):
                keepers |= {side((p for p in frame.players if p.team == team), key=lambda p: p.x).id}
        if n % 12 or frame.ball is None:
            continue
        k, s = bisect.bisect_right(starts, n) - 1, bisect.bisect_right(set_pieces, n) - 1
        if k < 0 or events[k][1] not in ("PASS", "RECOVERY", "SHOT", "CARRY"):
            continue
        attacking = events[k][2]
        team = _other(attacking)
        defenders, attackers = real_view(frame, team, sr.METRICA_LENGTH_M, sr.METRICA_WIDTH_M, keepers)
        if len(defenders) != 10 or len(attackers) < 9 or (s >= 0 and n - set_pieces[s] <= SET_PIECE_S * sr.METRICA_FPS):
            continue
        ball = Man("ballon", frame.ball[0] if team == sr.HOME else sr.METRICA_LENGTH_M - frame.ball[0],
                   frame.ball[1] - sr.METRICA_WIDTH_M / 2.0)
        holder = min(attackers, key=ball.gap)
        reader._instant((ball.depth, ball.side), defenders, [a for a in attackers if a is not holder])
    return {"match": f"metrica {game}", **reader.result(sr.METRICA_WIDTH_M / 2.0)}


# --- Réel : événements (StatsBomb) ----------------------------------------------------------------------------------

ARCHIVE, ROOT = sr.DATA_DIR / "statsbomb" / "open-data-master.zip", "open-data-master/data/"
LEAGUES = ("Ligue 1", "Premier League", "La Liga", "Serie A")
FOOT = frozenset({"Pass", "Carry", "Dribble", "Shot"})
RESTARTS = {"Corner": 0, "Free Kick": 0, "Throw-in": 1, "Goal Kick": 3, "Kick Off": 3}  # rang de la famille
SB_BACKS = frozenset({"Right Back", "Left Back", "Right Center Back", "Left Center Back", "Center Back", "Right Wing Back",
                      "Left Wing Back"})


def _seconds(e: dict) -> float:
    h, m, s = e["timestamp"].split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def _restart(e: dict) -> str | None:
    """Type de remise en jeu d'un événement balle au pied, None dans le jeu."""
    kind = (e.get("pass") or e.get("shot") or {}).get("type", {}).get("name")
    return kind if kind in RESTARTS or kind == "Penalty" else None


def real_line(foot: list[dict]) -> list[tuple[float, int, str | None]]:
    """Gestes et remises de StatsBomb, pour `goal_family` ; une période commence toujours par une remise."""
    line = []
    for e in foot:
        kind = _restart(e)
        line.append((_seconds(e), e["team"]["id"], "penalty" if kind == "Penalty" else kind and ORIGINS[RESTARTS[kind]]))
    return line


def statsbomb_match(events: list[dict]) -> dict[str, list[float]]:
    fouls, families, passes, offsides = Counter(), Counter(), [], 0
    for e in events:
        kind = e["type"]["name"]
        offsides += kind == "Offside"
        if "location" not in e:
            continue
        depth, side = e["location"][0] * 105.0 / 120.0, abs(e["location"][1] - 40.0) * 68.0 / 80.0
        if kind == "Foul Committed":
            fouls["surface" if depth <= BOX_DEPTH_M and side <= BOX_HALF_M else
                  next(label for limit, label in FOUL_BANDS if depth <= limit)] += 1
        elif kind == "Pass":
            outcome = (e["pass"].get("outcome") or {}).get("name")
            offsides += outcome == "Pass Offside"
            if e.get("position", {}).get("name") in SB_BACKS and _restart(e) is None \
                    and outcome not in ("Unknown", "Injury Clearance"):
                passes.append(outcome is None)
    foot = [e for e in events if e["type"]["name"] in FOOT and "location" in e and e["period"] <= 4]
    line, lost = real_line(foot), []
    for k, e in enumerate(foot):
        if e["type"]["name"] == "Shot" and e["shot"]["outcome"]["name"] == "Goal":
            families[goal_family(line[:k + 1], e["team"]["id"], line[k][0])] += 1
        before = foot[k - 1] if k else None
        if before is None or before["team"]["id"] == e["team"]["id"] or before["period"] != e["period"] \
                or before["type"]["name"] == "Shot" or _restart(e) is not None or _restart(before) is not None \
                or (e.get("position") or {}).get("name") == "Goalkeeper":
            continue
        t = _seconds(e)
        shot = False
        for f in foot[k:]:
            if f["period"] != e["period"] or _seconds(f) - t > AFTER_LOSS_S:
                break
            shot |= f["type"]["name"] == "Shot" and f["team"]["id"] == e["team"]["id"]
        lost.append(((120.0 - e["location"][0]) * 105.0 / 120.0, shot))
    return assemble(fouls, offsides, passes, lost, families)


def _statsbomb(ids: list[int]) -> list[dict]:
    with zipfile.ZipFile(ARCHIVE) as archive:
        return [{"match": i, "sommes": statsbomb_match(json.loads(archive.read(f"{ROOT}events/{i}.json")))} for i in ids]


def statsbomb_ids() -> list[int]:
    with zipfile.ZipFile(ARCHIVE) as archive:
        seasons = [c for c in json.loads(archive.read(f"{ROOT}competitions.json"))
                   if c["season_name"] == "2015/2016" and c["competition_name"] in LEAGUES]
        return [m["match_id"] for c in seasons
                for m in json.loads(archive.read(f"{ROOT}matches/{c['competition_id']}/{c['season_id']}.json"))]


# --- Rapport --------------------------------------------------------------------------------------------------------


def pairs(rows: list[dict], key: str) -> list[tuple[float, float]]:
    return [tuple(r["sommes"].get(key, (0.0, 0.0))) for r in rows]


def ratio(cells: list[tuple[float, float]]) -> float:
    total = sum(b for _, b in cells)
    return sum(a for a, _ in cells) / total if total else math.nan


def bootstrap(stat, *samples: list, draws: int = DRAWS) -> tuple[float, float, float]:
    """Valeur et intervalle à 95 %, matchs rééchantillonnés dans chaque échantillon ; tirages sans aucune occasion écartés."""
    rng = random.Random(54)
    values = [stat(*[[s[rng.randrange(len(s))] for _ in s] for s in samples]) for _ in range(draws)]
    values = sorted(v for v in values if not math.isnan(v)) or [math.nan]
    return stat(*samples), values[int(0.025 * len(values))], values[int(0.975 * len(values)) - 1]


def relative_gap(engine: list[tuple[float, float]], real: list[tuple[float, float]]) -> float:
    """Écart relatif ; infini quand un tirage ne retient aucun fait réel (faits tenus par peu de matchs)."""
    e, r = ratio(engine), ratio(real)
    return e / r - 1.0 if r else math.inf if e else 0.0


def reading(engine: list[tuple[float, float]], real: list[tuple[float, float]]) -> tuple[str, tuple[float, float, float]]:
    """Issue et écart relatif moteur / réel avec son intervalle. Cas : occasions au moteur (une part tombée à presque rien
    reste lisible), faits relevés au réel (diviseur de l'écart)."""
    if sum(b for _, b in engine) < MIN_CASES or sum(a for a, _ in real) < MIN_CASES:
        return NO_READING, (math.nan,) * 3
    gap = bootstrap(relative_gap, engine, real)
    if gap[1] > TOLERANCE or gap[2] < -TOLERANCE:
        return "ÉCART SIGNALÉ", gap
    return ("ordre de grandeur" if -TOLERANCE <= gap[1] and gap[2] <= TOLERANCE else "non tranché"), gap


def quantile(rows: list[dict], name: str, q: float) -> float | None:
    values = Counter()
    for r in rows:
        for key, n in r.get("histogrammes", {}).items():
            label, value = key.rsplit("|", 1)
            if label == name:
                values[float(value)] += n
    left = q * sum(values.values())
    for value in sorted(values):
        left -= values[value]
        if left <= 0:
            return value
    return None


def _show(value: float, key: str) -> str:
    return "—" if math.isnan(value) else f"{value:.2f}" if "par match" in key or "(m)" in key else f"{value:.1%}"


def report(engine: list[dict], real: dict[str, list[dict]]) -> str:
    lines = [f"moteur : {len(engine)} matchs ; réel : " + ", ".join(f"{k} {len(v)}" for k, v in real.items()), "",
             "LECTURES PRINCIPALES (écart relatif, intervalle à 95 %)"]
    done = set()
    for number, name, source, variant in PRIMARY:
        engine_key = f"{name} | toutes" if variant else name
        done |= {engine_key}
        e, r = pairs(engine, engine_key), pairs(real[source], f"{name} | {variant}" if variant else name)
        issue, gap = reading(e, r)
        extra = ""
        if variant:  # l'autre lecture des positions estimées, et le contrôle de Metrica quand il existe
            other, label = ("détectés", "tous à l'image") if variant == "toutes" else ("toutes", "positions estimées comprises")
            r2 = pairs(real[source], f"{name} | {other}")
            second = reading(e, r2)[0]
            extra = f" ({label} {_show(ratio(r2), name)}"
            if any(b for _, b in pairs(real["metrica"], engine_key)):
                extra += f", Metrica {_show(ratio(pairs(real['metrica'], engine_key)), name)}"
            extra += ")"
            if second == NO_READING and issue != NO_READING:
                issue += ", autre variante : trop peu de cas"
            elif second != issue:
                issue += f", FRAGILE ({label} : {second})"
        spread_text = "" if math.isnan(gap[0]) else f"{gap[0]:+.0%} [{gap[1]:+.0%} ; {gap[2]:+.0%}] ; "
        lines.append(f"{number:5s}{name} : moteur {_show(ratio(e), name)}, réel {_show(ratio(r), name)}{extra} ; "
                     f"{spread_text}{issue}")
    lines += ["", "INFORMATION"]
    keys = sorted({k for r in engine for k in r["sommes"] if not k.endswith("| détectés")} - done)
    for key in keys:
        text = f"{key.removesuffix(' | toutes')} : moteur {_show(ratio(pairs(engine, key)), key)}"
        if key.endswith("| toutes"):
            name = key.removesuffix(" | toutes")
            text += f" ; réel {_show(ratio(pairs(real['skillcorner'], key)), key)}"
            text += f", tous à l'image {_show(ratio(pairs(real['skillcorner'], name + ' | détectés')), key)}"
            text += f", Metrica {_show(ratio(pairs(real['metrica'], key)), key)}"
        elif any(key in r["sommes"] for r in real["statsbomb"]):
            text += f" ; réel {_show(ratio(pairs(real['statsbomb'], key)), key)}"
        lines.append(text)
    names = sorted({k.rsplit("|", 1)[0] for r in engine for k in r.get("histogrammes", {})})
    for name in names:
        lines.append(f"{name}, médiane et 90e centile : moteur {quantile(engine, name, 0.5)} et {quantile(engine, name, 0.9)}"
                     f" ; réel {quantile(real['skillcorner'], name, 0.5)} et {quantile(real['skillcorner'], name, 0.9)}")
    return "\n".join(lines)


def _load(path: str):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="action", required=True)
    one = sub.add_parser("jouer")
    one.add_argument("matchs", type=int)
    one.add_argument("--debut", type=int, default=0)
    two = sub.add_parser("reel")
    for p in (one, two):
        p.add_argument("--processus", type=int, default=1)
        p.add_argument("--json", required=True)
    three = sub.add_parser("lire")
    three.add_argument("moteur")
    three.add_argument("reel")
    four = sub.add_parser("cas")
    four.add_argument("match", type=int)
    args = parser.parse_args(argv)
    if args.action == "lire":
        print(report(_load(args.moteur)["matchs"], _load(args.reel)))
        return
    if args.action == "cas":
        print(json.dumps(play(args.match, keep_cases=True)["cas"], ensure_ascii=False, indent=1))
        return
    started = time.perf_counter()
    if args.action == "reel":
        ids = statsbomb_ids()
        with ProcessPoolExecutor(args.processus) as pool:
            out = {"skillcorner": list(pool.map(skillcorner, sr.skillcorner_ids())),
                   "metrica": list(pool.map(metrica, sr.METRICA_GAMES)),
                   "statsbomb": [r for part in pool.map(_statsbomb, [ids[k::72] for k in range(72)]) for r in part]}
        out["statsbomb"].sort(key=lambda r: r["match"])
    else:
        check_series(args.debut, args.matchs)
        workers = max(1, min(args.processus, args.matchs))
        expected = args.matchs * SECONDS_PER_MATCH / (1 if workers == 1 else workers * PARALLEL_EFFICIENCY) / 60.0
        print(f"{args.matchs} matchs, {workers} processus : environ {expected:.0f} min", flush=True)
        with ProcessPoolExecutor(workers) as pool:
            out = {"matchs": list(pool.map(play, range(args.debut, args.debut + args.matchs)))}
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False)
    print(f"durée {(time.perf_counter() - started) / 60.0:.1f} min", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
