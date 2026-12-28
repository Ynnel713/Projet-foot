r"""Niveaux et profils de défenseurs (V2, ticket v2-realisme/L54c, DEC-277), moteur inchangé.

Règle les notes de tous les centraux (ou latéraux) d'une équipe à un niveau ou à un profil tiré des vrais titulaires de
Ligue 1, les autres défenseurs des deux équipes restant à la médiane de leur poste, puis compare les bras à graine égale.
Les notes sont posées après la composition (`match._build_players`) : même joueur, même place, même rôle.
Contrat, définitions et seuils : fiche du ticket ; aucun n'est une constante du moteur. Lecture seule, sans tirage.

Usage (PC) :
  pilote : .venv\Scripts\python.exe -m scripts.sonde_profils jouer 36 --debut 2259 --bras neutre --processus 18 --json p.json
  série : .venv\Scripts\python.exe -m scripts.sonde_profils jouer 54 --debut 2205 --processus 18 --json s.json
  puissance : .venv\Scripts\python.exe -m scripts.sonde_profils puissance p.json
  rapport : .venv\Scripts\python.exe -m scripts.sonde_profils lire s1.json s2.json ... [--non-jugeables gagnés fautes]
  rôles des latéraux, sans match : .venv\Scripts\python.exe -m scripts.sonde_profils roles"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import json
import math
import random
import statistics
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts.diagnostic_entonnoir import FunnelProbe, outcomes
from scripts.graines_validation import check_series
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from scripts.rapport_defensif import taken_from_restart
from scripts.sonde_bloc import Probe as BlocProbe
from v2engine import bloc as bloc_module
from v2engine import match
from v2engine.couloirs import WIDE_EDGE_M
from v2engine.defense import own_goal
from v2engine.geometry import PITCH_WIDTH_M
from v2engine.situation import DEFENSE_PLACEE
from v2engine.trace import PASSE, PERTE, REMISE

DC, LAT = "centraux", "latéraux"
GROUP = {"DC": DC, "LB": LAT, "RB": LAT, "LWB": LAT, "RWB": LAT}
# titulaires de Ligue 1 (41 centraux, 34 latéraux) : (dixième centile, médiane, neuvième décile) ; None : jamais réglé
RATINGS = {
    DC: {"Positioning": (61, 72, 80), "Anticipation": (57, 75, 87), "Marking": (63, 70, 80), "Tackling": (62, 73, 80),
         "Decisions": (56, 67, 77), "Composure": (55, 65, 74), "Passing": (50, 60, 70), "First Touch": (50, 60, 65),
         "Vision": (41, 55, 65), "Strength": (66, 78, 85), "Aggression": (57, 76, 90), "Pace": (55, 65, 75)},
    LAT: {"Positioning": (41, 69, 80), "Anticipation": (None, 70, None), "Marking": (47, 63, 79), "Tackling": (48, 72, 84),
          "Decisions": (None, 70, None), "Composure": (None, 60, None), "Passing": (55, 65, 70),
          "First Touch": (None, 65, None), "Vision": (None, 60, None), "Strength": (None, 60, None),
          "Aggression": (None, 60, None), "Pace": (None, 70, None), "Crossing": (54, 73, 86), "Dribbling": (53, 61, 73)},
}
LEVEL = ("Positioning", "Anticipation", "Marking", "Tackling", "Decisions", "Composure")
NEUTRAL, HIGH, LOW, PLAYMAKER, STOPPER, COVER, FULLBACK, WINGBACK = (
    "neutre", "niveau haut", "niveau bas", "relanceur", "stoppeur", "couverture", "latéral défensif", "latéral offensif")
ARMS = {  # bras -> (groupe réglé, notes hautes, notes basses)
    NEUTRAL: (None, (), ()),
    HIGH: (DC, LEVEL, ()),
    LOW: (DC, (), LEVEL),
    PLAYMAKER: (DC, ("Passing", "First Touch", "Composure", "Vision"), ("Tackling", "Strength", "Aggression", "Marking")),
    STOPPER: (DC, ("Aggression", "Strength", "Tackling"), ("Positioning", "Anticipation", "Passing")),
    COVER: (DC, ("Positioning", "Anticipation", "Pace"), ("Aggression", "Strength", "Passing")),
    FULLBACK: (LAT, ("Marking", "Tackling", "Positioning"), ("Crossing", "Dribbling", "Passing")),
    WINGBACK: (LAT, ("Crossing", "Dribbling", "Passing"), ("Marking", "Tackling", "Positioning")),
}
PLACE_ACTIONS = ("tenir sa place", "se replacer")
SAMPLE_S = 0.5
CLOSE_M, DANGER_M, FORWARD_M = 3.0, 35.0, 10.0
CARRY_GAP_S = 3.0  # deux décisions du même joueur plus éloignées : deux conduites
MID = (40.0, 70.0)  # relecture des signatures défensives, ballon à 40-70 m du but défendu
VISIBLE, SURHUMAN = 0.15, 0.20
DETECTABLE, ABSENCE = 0.25, 0.13  # écart détectable exigé ; en dessous du second, une absence d'effet se démontre
DRAWS = 4000
FIXTURES = 9  # 18 clubs, indice 2i % 18 : neuf affiches distinctes
SECONDS_PER_MATCH, PARALLEL_EFFICIENCY = 95.0, 0.65

# mesure -> (numérateur, dénominateur, facteur, libellé)
METRICS = {
    "tacles": ("tacles", "ballon adverse", 1800.0, "tacles tentés, par 30 min de ballon adverse"),
    "gagnés": ("duels gagnés", "ballon adverse", 1800.0, "duels gagnés (ballon contré compris), par 30 min de ballon adverse"),
    "fautes": ("fautes", "tacles", 1.0, "fautes par tacle tenté"),
    "duel": ("duels gagnés", "duels", 1.0, "part des duels disputés gagnés"),
    "coupées": ("coupées", "passes adverses", 100.0, "passes adverses coupées (premier toucher), pour 100"),
    "lignes": ("lignes", "passes", 100.0, "passes qui cassent une ligne et reçues, pour 100"),
    "avant": ("avant", "passes", 100.0, "passes vers l'avant de 10 m ou plus réussies, pour 100"),
    "pertes": ("pressé perdu", "pressé", 1.0, "ballon perdu par l'équipe en 5 s, conduites pressées à 3 m"),
    "place": ("écart à la place", "instants à la place", 1.0, "distance à la place demandée (m), défense placée"),
    "couloir": ("couloir tenu", "couloir", 1.0, "réceptions adverses dans son couloir à 35 m ou moins, lui à 3 m"),
    "axe": ("axe libre", "axe", 1.0, "réceptions adverses dans l'axe à 35 m ou moins, sans central ni latéral à 3 m"),
    "tacles 40-70": ("tacles 40-70", "ballon adverse 40-70", 1800.0, "tacles tentés, ballon à 40-70 m"),
    "coupées 40-70": ("coupées 40-70", "passes adverses 40-70", 100.0, "passes coupées, ballon à 40-70 m"),
}
# profil -> (signature, sens, contre), (contrepartie, sens, contre), relecture à 40-70 m
PROFILES = {
    PLAYMAKER: (("lignes", 1, (STOPPER, COVER)), ("gagnés", -1, STOPPER), None),
    STOPPER: (("tacles", 1, (PLAYMAKER, COVER)), ("fautes", 1, COVER), "tacles 40-70"),
    COVER: (("coupées", 1, (STOPPER, PLAYMAKER)), ("gagnés", -1, STOPPER), "coupées 40-70"),
    FULLBACK: (("couloir", 1, (WINGBACK,)), ("avant", -1, WINGBACK), None),
}
DIMENSIONS = (("place", -1), ("coupées", 1), ("duel", 1), ("pertes", -1))
GROUP_OF_METRIC = {"couloir": LAT, "avant": LAT}  # au bras neutre ; ailleurs, le groupe réglé


# --- notes --------------------------------------------------------------------------------------------------------------

def ratings(arm: str, group: str, tested: bool) -> dict[str, int]:
    """Notes posées sur un défenseur de `group` ; `tested` : son équipe est celle du bras."""
    target, high, low = ARMS[arm]
    out = {}
    for name, (bottom, median, top) in RATINGS[group].items():
        on = tested and target == group
        out[name] = top if on and name in high else bottom if on and name in low else median
    return out


def with_ratings(player, notes: dict[str, int]):
    """Copie de l'état du joueur : ni la fiche du club ni son dictionnaire de notes ne changent. Pace, Acceleration et Stamina
    sont aussi des champs à part, que lit la course (`movement`)."""
    return replace(player, attributes={**(player.attributes or {}), **notes}, pace=notes.get("Pace", player.pace),
                   acceleration=notes.get("Acceleration", player.acceleration), stamina=notes.get("Stamina", player.stamina))


def build_wrap(real, arm: str | None, tested: str | None):
    """`arm` None : aucune note posée."""
    def build_players(lineup, team, positions):
        players = real(lineup, team, positions)
        if arm is None:
            return players
        return [with_ratings(p, ratings(arm, GROUP[p.poste], team == tested)) if p.poste in GROUP else p for p in players]
    return build_players


# --- sonde --------------------------------------------------------------------------------------------------------------

def _other(team: str) -> str:
    return "away" if team == "home" else "home"


class ProfileProbe(BlocProbe):
    """Compte, par équipe et par groupe de défenseurs, ce que nomment `METRICS`."""

    def __init__(self) -> None:
        super().__init__()
        self.now_s, self.previous_s = 0.0, 0.0
        self.trace, self.n_events = None, 0
        self.group: dict[str, tuple[str, str]] = {}  # joueur -> (équipe, groupe)
        self.cells: dict[tuple[str, str], Counter] = defaultdict(Counter)
        self.last: tuple[str, str] | None = None  # dernier porteur (nom, équipe)
        self.next_place_s = 0.0
        self.cases: list[tuple] = []
        self.pass_mid: dict[int, bool] = {}  # passe adverse (rang au journal) -> partie à 40-70 m du but défendu
        self.funnel = FunnelProbe()

    def add(self, name: str, what: str, value: float = 1.0) -> None:
        if name in self.group:
            self.cells[self.group[name]][what] += value

    # --- enveloppes --------------------------------------------------------------------------------------------------
    def install(self):
        saved = {k: getattr(match, k) for k in ("think", "resolve_tackle", "take_on_succeeds", "hook_succeeds")}
        bloc_update = bloc_module.Bloc.update
        restore_funnel = self.funnel.install()
        funnel_record = match._record_decision

        def resolve_tackle(tackler, holder, **kwargs):
            result = saved["resolve_tackle"](tackler, holder, **kwargs)
            foul = bool(getattr(result, "foul", False))
            won = bool(result.won) and not foul
            self.add(tackler.name, "tacles")
            self.add(tackler.name, "fautes", foul)
            self._duel(tackler, holder, won, "faute" if foul else "tacle gagné" if won else "tacle raté")
            if MID[0] < abs(holder.position.x - own_goal(tackler.team).x) <= MID[1]:
                self.add(tackler.name, "tacles 40-70")
            return result

        def gesture(name):
            def succeeds(holder, defender, side):
                passed, clean = saved[name](holder, defender, side)
                self._duel(defender, holder, not passed, "éliminé" if passed else "geste arrêté")
                return passed, clean
            return succeeds

        def record_decision(decisions, memory, holder, rivals, action, now_s, set_piece):
            before = len(self.funnel.records)
            funnel_record(decisions, memory, holder, rivals, action, now_s, set_piece)
            if len(self.funnel.records) == before:
                return
            rec = self.funnel.records[-1]
            rec["pressé"] = any(o.poste != "GK" and o.position.distance_to(holder.position) <= CLOSE_M for o in rivals)
            if "renversement" in rec:
                spot = getattr(action, "spot", None) or action.target.position
                rec["vers"] = action.target.name
                rec["gain"] = (spot.x - holder.position.x) * (1.0 if holder.team == "home" else -1.0)

        match.think = self.think(saved["think"])
        match.resolve_tackle = resolve_tackle
        match.take_on_succeeds, match.hook_succeeds = gesture("take_on_succeeds"), gesture("hook_succeeds")
        match._record_decision = record_decision
        bloc_module.Bloc.update = self.bloc_update(bloc_update)

        def restore() -> None:
            for k, v in saved.items():
                setattr(match, k, v)
            bloc_module.Bloc.update = bloc_update
            restore_funnel()
        return restore

    def _duel(self, defender, holder, won: bool, outcome: str) -> None:
        self.add(defender.name, "duels")
        self.add(defender.name, "duels gagnés", won)
        if defender.name in self.group:
            self.cases.append((round(self.now_s, 1), outcome, defender.name, holder.name))

    # --- observateur ---------------------------------------------------------------------------------------------------
    def __call__(self, now_s: float, players, ball, scoring_team) -> None:
        self.previous_s, self.now_s = self.now_s, now_s
        if not self.group:
            names = [p.name for p in players]
            assert len(set(names)) == len(names), "un même nom dans les deux équipes"
            self.group = {p.name: (p.team, GROUP[p.poste]) for p in players if p.poste in GROUP}
            for key in set(self.group.values()):
                self.cells[key]["joueurs"] = sum(v == key for v in self.group.values())
        self._events(players, ball)
        if ball.restart is not None or ball.set_piece is not None or scoring_team is not None:
            self.last = None
            return
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        if holder is None:
            return
        team = _other(holder.team)
        goal = own_goal(team)
        depth = abs(ball.position.x - goal.x)
        if holder.poste != "GK":
            for group in (DC, LAT):
                cell = self.cells[(team, group)]
                cell["ballon adverse"] += now_s - self.previous_s
                if MID[0] < depth <= MID[1]:
                    cell["ballon adverse 40-70"] += now_s - self.previous_s
            if self.last is not None and self.last[1] == holder.team and self.last[0] != holder.name:
                self._reception(holder, team, goal, players)
            if self.bloc is not None and now_s + 1e-9 >= self.next_place_s:
                self.next_place_s = now_s + SAMPLE_S
                for p in players:
                    if p.team == team and p.name in self.group:
                        _, action, _, situation = self.intent.get(p.name, (None,) * 4)
                        if situation == DEFENSE_PLACEE and action in PLACE_ACTIONS:
                            place = self.bloc.reference(p, ball.position, DEFENSE_PLACEE, now_s)
                            self.add(p.name, "écart à la place", p.position.distance_to(place))
                            self.add(p.name, "instants à la place")
        self.last = (holder.name, holder.team)

    def _reception(self, holder, team: str, goal, players) -> None:
        if abs(holder.position.x - goal.x) > DANGER_M:
            return
        side = holder.position.y - PITCH_WIDTH_M / 2.0
        near = [p for p in players if p.team == team and p.name in self.group]
        if abs(side) <= WIDE_EDGE_M:
            free = all(p.position.distance_to(holder.position) > CLOSE_M for p in near)
            for group in (DC, LAT):
                self.cells[(team, group)]["axe"] += 1
                self.cells[(team, group)]["axe libre"] += free
            return
        back = next((p for p in near if self.group[p.name][1] == LAT
                     and (p.home_target.y - PITCH_WIDTH_M / 2.0) * side > 0), None)
        if back is not None:
            gap = back.position.distance_to(holder.position)
            self.add(back.name, "couloir")
            self.add(back.name, "couloir tenu", gap <= CLOSE_M)
            self.cases.append((round(self.now_s, 1), "couloir", back.name, holder.name, round(gap, 1)))

    def _events(self, players, ball) -> None:
        if self.trace is None:
            return
        events = self.trace.events
        for rank, e in enumerate(events[self.n_events:], self.n_events):
            if e.kind == PASSE and not taken_from_restart(e, events):
                team = _other(e.team)
                mid = MID[0] < abs(ball.position.x - own_goal(team).x) <= MID[1]
                self.pass_mid[rank] = mid
                for group in (DC, LAT):
                    self.cells[(team, group)]["passes adverses"] += 1
                    self.cells[(team, group)]["passes adverses 40-70"] += mid
            elif e.kind == PERTE and e.detail == "passe interceptée" and not self._from_restart(e, events):
                self.add(e.other, "coupées")
                if e.other in self.group:
                    self.cases.append((round(self.now_s, 1), "coupée", e.other, e.player))
                    self.add(e.other, "coupées 40-70", self.pass_mid.get(e.cause, False))  # au départ, comme les passes
        self.n_events = len(events)

    @staticmethod
    def _from_restart(loss, events) -> bool:
        """La passe coupée est la remise elle-même (touche, coup franc, corner, sortie de but)."""
        cause = None if loss.cause is None else events[loss.cause]
        return cause is not None and (cause.kind == REMISE or cause.kind == PASSE and taken_from_restart(cause, events))

    def finish(self) -> None:
        outcomes(self.trace, self.funnel.records)
        for rec in first_pressed(self.funnel.records):
            self.add(rec["joueur"], "pressé")
            self.add(rec["joueur"], "pressé perdu", rec["perdue 5 s"])
            self._case(rec, "pressé perdu" if rec["perdue 5 s"] else "pressé gardé")
        for rec in self.funnel.records:
            name = rec["joueur"]
            if "renversement" in rec:
                self.add(name, "passes")
                self.add(name, "lignes", rec["casse une ligne"] and rec["reçue"])
                self.add(name, "avant", rec["gain"] >= FORWARD_M and rec["reçue"])
                if rec["reçue"] and (rec["casse une ligne"] or rec["gain"] >= FORWARD_M):
                    self._case(rec, "ligne" if rec["casse une ligne"] else "avant")

    def _case(self, rec: dict, what: str) -> None:
        if rec["joueur"] in self.group:
            self.cases.append((round(rec["instant"], 1), what, rec["joueur"], rec.get("vers"), round(rec.get("gain", 0.0), 1)))


def first_pressed(records: list[dict]) -> list[dict]:
    """Première décision pressée de chaque conduite : le porteur redécide toutes les 0,5 s, la même perte ne compte qu'une
    fois. Une conduite finit par une passe, un tir, un autre joueur ou `CARRY_GAP_S` sans décision."""
    out, before, counted = [], None, False
    for rec in records:
        if before is None or before["joueur"] != rec["joueur"] or before["type"] in ("pass", "shot") \
                or rec["instant"] - before["instant"] > CARRY_GAP_S:
            counted = False
        if rec["pressé"] and not counted:
            out.append(rec)
            counted = True
        before = rec
    return out


def play(i: int, arm: str | None, tested: str | None = None, duration_minutes: float = 90.0, probe: bool = True,
         keep_cases: bool = False) -> dict:
    """Un match. `arm` None : vraies notes partout ; `tested` : équipe réglée au bras."""
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    collector = ProfileProbe()
    restore = collector.install() if probe else (lambda: None)
    real_build = match._build_players
    match._build_players = build_wrap(real_build, arm, tested)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=collector if probe else None,
                                     on_start=lambda t: setattr(collector, "trace", t))
    finally:
        match._build_players = real_build
        restore()
    out = {"graine": i, "bras": arm, "équipe": tested, "affiche": f"{home.name} - {away.name}",
           "score": [trace.home_goals, trace.away_goals], "tirs": Counter(s.team for s in trace.shots),
           "empreinte": fingerprint(trace)}
    if probe:
        collector.finish()
        out["cellules"] = {f"{team}|{group}": dict(c) for (team, group), c in sorted(collector.cells.items())}
        if keep_cases:
            out["cas"] = collector.cases
    return out


def jobs(seeds, arms) -> list[tuple[int, str, str | None]]:
    return [(i, arm, side) for i in seeds for arm in arms for side in ((None,) if arm == NEUTRAL else ("home", "away"))]


def _play(job, duration_minutes: float) -> dict:
    return play(*job, duration_minutes=duration_minutes)


# --- lecture --------------------------------------------------------------------------------------------------------------

def by_seed(rows: list[dict], arm: str, group: str) -> dict[int, Counter]:
    """Compteurs du groupe réglé, sommés sur les deux sens de l'affiche (au bras neutre : sur les deux équipes)."""
    out: dict[int, Counter] = defaultdict(Counter)
    for row in rows:
        if row["bras"] == arm:
            for side in ((row["équipe"],) if row["équipe"] else ("home", "away")):
                out[row["graine"]].update(row["cellules"].get(f"{side}|{group}", {}))
    return dict(out)


def value(cells, key: str) -> float:
    num, den, factor, _ = METRICS[key]
    total = sum(c.get(den, 0.0) for c in cells)
    return factor * sum(c.get(num, 0.0) for c in cells) / total if total else math.nan


def compare(first: dict[int, Counter], second: dict[int, Counter], key: str, draws: int = DRAWS) -> dict:
    """Écart relatif (premier - second) / moyenne des deux, graines rééchantillonnées ensemble."""
    seeds = sorted(set(first) & set(second))
    a, b = [first[s] for s in seeds], [second[s] for s in seeds]

    def gap(ks) -> float:
        x, y = value([a[k] for k in ks], key), value([b[k] for k in ks], key)
        return (x - y) / ((x + y) / 2.0) if x + y else math.nan
    rng = random.Random(54)
    n = len(seeds)
    sample = sorted(v for v in (gap([rng.randrange(n) for _ in range(n)]) for _ in range(draws)) if not math.isnan(v))
    if not sample:
        return {"a": math.nan, "b": math.nan, "écart": math.nan, "bas": math.nan, "haut": math.nan, "p": 1.0, "affiches": None}
    m = len(sample)
    tail = min(sum(v <= 0 for v in sample), sum(v >= 0 for v in sample))
    fixtures = [gap([k for k in range(n) if seeds[k] % FIXTURES == f]) for f in sorted({s % FIXTURES for s in seeds})]
    fixtures = [v for v in fixtures if not math.isnan(v)]
    spread = None
    if len(fixtures) == FIXTURES:  # Student, 8 degrés de liberté
        half = 2.306 * statistics.stdev(fixtures) / math.sqrt(FIXTURES)
        spread = (statistics.fmean(fixtures) - half, statistics.fmean(fixtures) + half)
    return {"a": value(a, key), "b": value(b, key), "écart": gap(range(n)), "bas": sample[int(0.025 * m)],
            "haut": sample[int(0.975 * m) - 1], "p": min(1.0, 2.0 * max(tail, 1) / m), "affiches": spread}


def state(gap: dict, sense: int) -> str:
    """« visible », « établi », « absent », « inverse » ou « ambigu » (seuils de la fiche)."""
    if any(math.isnan(gap[k]) for k in ("écart", "bas", "haut")):
        return "ambigu"
    low, high = sorted((sense * gap["bas"], sense * gap["haut"]))
    if low > 0:
        return "visible" if sense * gap["écart"] >= VISIBLE else "établi"
    if high < 0:
        return "inverse"
    return "absent" if low > -VISIBLE and high < VISIBLE else "ambigu"


def signature_verdict(states: list[str]) -> str:
    """Contre chacun des autres profils : le moins bon état l'emporte."""
    for name, verdict in (("non jugeable", "non jugeable en match"), ("inverse", "négatif"), ("absent", "négatif"),
                          ("ambigu", "ambigu"), ("établi", "établi, peu visible")):
        if name in states:
            return verdict
    return "reconnu"


def holm(ps: list[float], alpha: float = 0.05) -> list[bool]:
    kept, order = [False] * len(ps), sorted(range(len(ps)), key=lambda k: ps[k])
    for rank, k in enumerate(order):
        if ps[k] > alpha / (len(ps) - rank):
            break
        kept[k] = True
    return kept


def weakness_verdict(state_: str) -> str:
    """Un manque de données ne fait jamais un « profil sans faiblesse »."""
    return {"visible": "présente", "établi": "présente", "absent": "absente (profil sans faiblesse)",
            "inverse": "absente (profil sans faiblesse)"}.get(state_, "non tranchée")


def level_verdict(states: list[str], kept: list[bool]) -> str:
    """Trois dimensions établies dont deux visibles ; un état non tenu par Holm, ambigu ou non jugeable reste ouvert."""
    if "inverse" in states:
        return "ne se distingue pas"
    good = [s for s, k in zip(states, kept) if k and s in ("visible", "établi")]
    if len(good) >= 3 and good.count("visible") >= 2:
        return "se distingue"
    unsure = sum(s != "absent" for s in states) - len(good)
    return "non tranché" if len(good) + unsure >= 3 and good.count("visible") + unsure >= 2 else "ne se distingue pas"


def _line(key: str, first: str, second: str, gap: dict, sense: int | None) -> str:
    text = (f"  {METRICS[key][3]} : {first} {gap['a']:.3f}, {second} {gap['b']:.3f}, écart {gap['écart']:+.1%} "
            f"[{gap['bas']:+.1%} ; {gap['haut']:+.1%}]")
    if gap["affiches"]:
        text += f" ; par affiche [{gap['affiches'][0]:+.1%} ; {gap['affiches'][1]:+.1%}]"
    return text + (f" -> {state(gap, sense)}" if sense else "")


def report(rows: list[dict], unfit: tuple[str, ...] = ()) -> str:
    """`unfit` : mesures déclarées non jugeables en match au pilote."""
    def judged(gap: dict, sense: int, key: str) -> str:
        return "non jugeable" if key in unfit else state(gap, sense)
    played = Counter((r["graine"], r["bras"], r["équipe"]) for r in rows)
    assert max(played.values()) == 1, "un même match lu deux fois"
    assert all((s, a, _other(t)) in played for s, a, t in played if t), "une affiche sans ses deux sens"
    arms = {r["bras"] for r in rows}
    group = {arm: ARMS[arm][0] for arm in ARMS}
    cells = {arm: by_seed(rows, arm, group[arm]) for arm in arms if arm != NEUTRAL}
    neutral = {g: by_seed(rows, NEUTRAL, g) for g in (DC, LAT)}
    out = [f"{len(rows)} matchs, {len({r['graine'] for r in rows})} graines"]
    if {HIGH, LOW} <= arms:
        gaps = [compare(cells[HIGH], cells[LOW], k) for k, _ in DIMENSIONS]
        states = [judged(g, s, k) for g, (k, s) in zip(gaps, DIMENSIONS)]
        kept = holm([1.0 if k in unfit else g["p"] for g, (k, _) in zip(gaps, DIMENSIONS)])
        out.append("\nNIVEAU, haut contre bas")
        out += [_line(k, HIGH, LOW, g, s) + (" (Holm : tenu)" if h else " (Holm : non tenu)")
                for (k, s), g, h in zip(DIMENSIONS, gaps, kept)]
        out.append(f"  => {level_verdict(states, kept)}")
        out.append(_line("axe", HIGH, LOW, compare(cells[HIGH], cells[LOW], "axe"), None) + " (indicateur direct, sans vote)")
        lost = compare_level(cells[HIGH])
        out.append(f"  pas de surhomme : le porteur gagne {lost[0]:.1%} [{lost[1]:.1%} ; {lost[2]:.1%}] des duels disputés "
                   f"-> {'tenu' if lost[1] >= SURHUMAN else 'NON TENU'}")
        if neutral[DC]:
            out.append("NIVEAU, haut contre médiane")
            out += [_line(k, HIGH, NEUTRAL, compare(cells[HIGH], neutral[DC], k), s) for k, s in DIMENSIONS]
    for profile, ((key, sense, rivals), (weak, weak_sense, weak_rival), again) in PROFILES.items():
        if not {profile, *rivals} <= arms:
            continue
        out.append(f"\n{profile.upper()}")
        gaps = {r: compare(cells[profile], cells[r], key) for r in rivals}
        out += [_line(key, profile, r, g, sense) for r, g in gaps.items()]
        verdict = signature_verdict([judged(g, sense, key) for g in gaps.values()])
        out.append(f"  => signature : {verdict}")
        gap = compare(cells[profile], cells[weak_rival], weak)
        out.append(_line(weak, profile, weak_rival, gap, weak_sense))
        out.append(f"  => contrepartie : {weakness_verdict(judged(gap, weak_sense, weak))}")
        if again and verdict != "reconnu":
            out += [_line(again, profile, r, compare(cells[profile], cells[r], again), sense) + " (relecture, sans vote)"
                    for r in rivals]
        if neutral[group[profile]]:
            out.append(_line(key, profile, NEUTRAL, compare(cells[profile], neutral[group[profile]], key), None)
                       + " (information)")
    out.append("\nTÉMOINS, par match de l'équipe réglée (buts pour, contre ; tirs pour, contre)")
    for arm in ARMS:
        mine = [r for r in rows if r["bras"] == arm and r["équipe"]]
        if mine:
            sides = [(0, 1) if r["équipe"] == "home" else (1, 0) for r in mine]
            goals = [statistics.fmean(r["score"][s[k]] for r, s in zip(mine, sides)) for k in (0, 1)]
            shots = [statistics.fmean(r["tirs"].get(t, 0) for r, t in zip(mine, teams)) for teams in (
                [r["équipe"] for r in mine], [_other(r["équipe"]) for r in mine])]
            out.append(f"  {arm} : {goals[0]:.2f}, {goals[1]:.2f} ; {shots[0]:.1f}, {shots[1]:.1f}")
    return "\n".join(out)


def compare_level(cells: dict[int, Counter]) -> tuple[float, float, float]:
    """Part des duels disputés que le porteur gagne, et son intervalle."""
    rows = list(cells.values())
    rng = random.Random(54)
    sample = sorted(1.0 - value([rows[rng.randrange(len(rows))] for _ in rows], "duel") for _ in range(DRAWS))
    return 1.0 - value(rows, "duel"), sample[int(0.025 * DRAWS)], sample[int(0.975 * DRAWS) - 1]


def detectable(teams: list[list[Counter]], key: str, seeds: int) -> float:
    """Écart relatif détecté 8 fois sur 10 avec `seeds` graines, deux bras supposés sans lien. Dispersion du rapport agrégé
    (résidu num - R x dén), par match puis par équipe : au bras neutre, les deux équipes d'un match s'opposent, alors que
    dans un bras elles jouent deux matchs différents. La plus grande des deux est gardée. `teams` : par match, ses équipes."""
    num, den, _, _ = METRICS[key]
    total = sum(c.get(den, 0.0) for t in teams for c in t)
    ratio = sum(c.get(num, 0.0) for t in teams for c in t) / total if total else 0.0
    if not ratio or len(teams) < 2:
        return math.nan
    single = [c.get(num, 0.0) - ratio * c.get(den, 0.0) for t in teams for c in t]
    paired = [sum(c.get(num, 0.0) - ratio * c.get(den, 0.0) for c in t) for t in teams]
    mean = total / len(teams)  # dénominateur d'une graine d'un bras : deux équipes-matchs
    error = max(statistics.stdev(paired), math.sqrt(2.0) * statistics.stdev(single)) / (ratio * mean * math.sqrt(seeds))
    return 2.8 * math.sqrt(2.0) * error


def power(rows: list[dict]) -> str:
    """Bras neutre seul : aucune différence entre profils n'est lisible ici."""
    assert {r["bras"] for r in rows} == {NEUTRAL}, "la puissance se lit sur le seul bras neutre"
    out = [f"{len(rows)} matchs, bras neutre"]
    for key in METRICS:
        group = GROUP_OF_METRIC.get(key, DC)
        teams = [[r["cellules"].get(f"{side}|{group}", {}) for side in ("home", "away")] for r in rows]
        small, large = detectable(teams, key, 54), detectable(teams, key, 108)
        verdict = "54 graines" if small <= DETECTABLE else "108 graines" if large <= DETECTABLE else "non jugeable en match"
        used = small if small <= DETECTABLE else large
        cells = [c for t in teams for c in t]
        cases = sum(c.get(METRICS[key][0], 0) for c in cells) / len(cells)
        out.append(f"  {key} | {METRICS[key][3]} : {value(cells, key):.3f} ; {cases:.1f} par équipe et par match ; écart "
                   f"détectable {small:.1%} (54), {large:.1%} (108) -> {verdict} ; absence d'effet démontrable : "
                   f"{'oui' if used <= ABSENCE else 'non'}")
    return "\n".join(out)


def roles() -> str:
    """Rôle que le moteur donnerait aux latéraux titulaires avec chaque jeu de notes (sans match)."""
    out = []
    for arm in (NEUTRAL, FULLBACK, WINGBACK):
        count: Counter = Counter()
        for club in load_clubs(CLUBS_PATH, "Ligue 1"):
            lineup = match.pick_best_formation(club)
            styles = {p.name: match.player_style(replace(p, attributes={**p.attributes, **ratings(arm, LAT, True)})
                                                 if GROUP.get(p.poste) == LAT else p, p.poste) for p in lineup.players}
            given = match.team_roles_from_styles(lineup.formation,
                                                 [(p.name, p.poste, styles[p.name].style) for p in lineup.players])
            count.update(given[p.name] for p in lineup.players if GROUP.get(p.poste) == LAT)
        out.append(f"{arm} : {dict(count.most_common())}")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="action", required=True)
    one, two, three, _ = (sub.add_parser(n) for n in ("jouer", "puissance", "lire", "roles"))
    one.add_argument("graines", type=int)
    one.add_argument("--debut", type=int, required=True)
    one.add_argument("--bras", nargs="+", choices=list(ARMS), default=list(ARMS))
    one.add_argument("--processus", type=int, default=1)
    one.add_argument("--minutes", type=float, default=90.0)
    one.add_argument("--json", required=True)
    two.add_argument("fichier")
    three.add_argument("fichiers", nargs="+")
    three.add_argument("--non-jugeables", nargs="*", choices=list(METRICS), default=[])
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if args.action == "roles":
        print(roles())
        return
    if args.action in ("puissance", "lire"):
        rows = []
        for path in ([args.fichier] if args.action == "puissance" else args.fichiers):
            with open(path, encoding="utf-8") as f:
                rows += json.load(f)["matchs"]
        print(power(rows) if args.action == "puissance" else report(rows, tuple(args.non_jugeables)))
        return
    check_series(args.debut, args.graines)
    work = jobs(range(args.debut, args.debut + args.graines), args.bras)
    workers = max(1, min(args.processus, len(work)))
    expected = len(work) * SECONDS_PER_MATCH / (1 if workers == 1 else workers * PARALLEL_EFFICIENCY) / 60.0
    print(f"{len(work)} matchs, {workers} processus : environ {expected:.0f} min", flush=True)
    started = time.perf_counter()
    with ProcessPoolExecutor(workers) as pool:
        rows = list(pool.map(_play, work, [args.minutes] * len(work)))
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump({"matchs": rows}, f, ensure_ascii=False)
    print(f"durée {(time.perf_counter() - started) / 60.0:.1f} min", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
