r"""Fidélité aux attributs entre 60 et 85, défense (V2, tickets methode/ATT-02a et ATT-02, DEC-278), moteur inchangé.

Un attribut à la fois : les dix joueurs de champ d'une équipe à 85, les dix de l'autre à 60, même match ; l'affiche est
rejouée rôles inversés, même graine. Notes posées après la composition (`scripts.sonde_profils`) : rôle et style gardés ;
le gardien garde ses vraies notes. Une seule mesure vote par attribut. Contrat, définitions et seuils : fiche du ticket ;
aucun n'est une constante du moteur. Lecture seule, sans tirage.

Usage (PC) :
  loi des formules, sans match : .venv\Scripts\python.exe -m scripts.sonde_fidelite loi
  pilote : .venv\Scripts\python.exe -m scripts.sonde_fidelite pilote 36 --debut 2600 --processus 18 --json p.json
  plan : .venv\Scripts\python.exe -m scripts.sonde_fidelite plan p.json --json plan.json
  série : .venv\Scripts\python.exe -m scripts.sonde_fidelite jouer --plan plan.json --debut 2640 --attributs Tackling Marking --processus 18 --json s1.json
  lecture : .venv\Scripts\python.exe -m scripts.sonde_fidelite lire --plan plan.json s1.json s2.json ... [--extension e.json]"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import json
import math
import random
import statistics
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from types import SimpleNamespace

import numpy as np

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts import sonde_profils as sp
from scripts.graines_validation import check_series
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from v2engine import anticipation, bloc, defense, duel, match
from v2engine.defense import DANGER_M, MARQUAGE, own_goal
from v2engine.geometry import PITCH_WIDTH_M
from v2engine.couloirs import WIDE_EDGE_M
from v2engine.movement import max_speed_mps
from v2engine.trace import PASSE

HIGH, LOW = 85, 60
OTHERS = "milieux et attaquants"
LEAVES = "quitte le bloc"  # début du motif de `cerveau` : départ sans rôle vers le ballon (Teamwork)
EPISODE_GAP_S = 1.0  # deux départs du même joueur séparés de moins : un seul épisode
LINE_BALL_M = 25.0  # retard de la ligne : ballon à plus de 25 m du but (ligne 18 de la porte 2)
VISIBLE = 0.15
ABSENCE = 0.13  # écart détectable (8 fois sur 10) au plus, sans quoi une absence ne se démontre pas
SIZES = (36, 54, 108)
SERIES_MAX, EXTENSION_MAX = 1200, 600  # matchs
DRAWS = 4000

# mesure -> (numérateur, dénominateur, facteur, libellé)
METRICS = {
    "duel": ("duels gagnés", "duels", 1.0, "part des duels disputés gagnés"),
    "marquage": ("écart au marqué", "instants de marquage", 1.0, "distance à l'attaquant marqué (m), à 25 m ou moins du but"),
    "place": ("écart à la place", "instants à la place", 1.0, "distance à la place demandée (m), défense placée"),
    "retard": ("retard", "instants de ligne", 1.0, "retard du défenseur le plus reculé (m), ballon à plus de 25 m"),
    "coupées": ("coupées", "passes adverses", 100.0, "passes adverses coupées, pour 100"),
    "presseur": ("vitesse du presseur", "instants de presseur", 1.0, "vitesse du presseur désigné à plus de 3 m du porteur (m/s)"),
    "départs": ("départs", "ballon adverse", 1800.0, "départs du bloc vers le ballon, par 30 min de ballon adverse"),
    "fautes": ("fautes sifflées ou avantage", "ballon adverse", 1800.0, "fautes, par 30 min de ballon adverse"),
    "lues": ("coupées lues", "passes adverses", 100.0, "passes coupées par un joueur qui les a lues, pour 100"),
    "non lues": ("coupées non lues", "passes adverses", 100.0, "passes au sol coupées sans les avoir lues, pour 100"),
    "en l'air": ("coupées en l'air", "passes adverses", 100.0, "passes en l'air coupées, pour 100"),
    "coupées 40-70": ("coupées 40-70", "passes adverses 40-70", 100.0, "passes coupées, ballon à 40-70 m, pour 100"),
    # compteurs : ce que la formule règle, relevé sur les mêmes gestes ; sans vote, ils séparent « dilué » de « mal branché »
    "tacle réussi": ("tacles gagnés", "tacles", 1.0, "tacles gagnés par tacle tenté"),
    "marquage demandé": ("distance demandée", "instants de marquage", 1.0, "distance à l'attaquant demandée au marqueur (m)"),
    "erreur": ("erreur de placement", "instants d'erreur", 1.0, "erreur de placement portée (m), défense placée"),
    "passes lues": ("passes lues", "passes adverses", 100.0, "passes adverses lues par un joueur de champ au moins, pour 100"),
    "allure": ("allure demandée", "instants de presseur", 1.0, "allure demandée au presseur (part de sa vitesse maximale)"),
    "faute par tacle": ("fautes", "tacles", 1.0, "fautes par tacle tenté"),
}
COUNTERS = {"Tackling": "tacle réussi", "Marking": "marquage demandé", "Positioning": "erreur", "Anticipation": "passes lues",
            "Work Rate": "allure", "Teamwork": "départs", "Aggression": "faute par tacle"}
# attribut -> (mesure qui vote, sens ; 0 : tendance, sens libre), indicateur sans lequel elle ne donne pas « visible » :
# proxy (Positioning), ou part défensive d'une mesure que l'attaque fait bouger aussi (Anticipation)
MEASURES = {
    "Tackling": ("duel", 1, None), "Marking": ("marquage", -1, None), "Positioning": ("place", -1, "retard"),
    "Anticipation": ("coupées", 1, "lues"), "Work Rate": ("presseur", 1, None), "Teamwork": ("départs", -1, None),
    "Aggression": ("fautes", 0, None),
}
WITNESSES = ("Tackling", "Aggression")
READING = ("Anticipation", "Positioning")  # lectures de D-90, sans vote


# --- loi des formules -------------------------------------------------------------------------------------------------

def _man(name: str, note: float):
    return SimpleNamespace(name="x", team="home", poste="DC", attributes={name: note}, pace=60.0)


def laws() -> dict[str, tuple[str, object]]:
    """Grandeur que la formule du moteur règle avec chaque attribut, en fonction de la note."""
    return {
        "Tackling": ("tacle gagné face à Strength 65, avant l'angle", lambda n: duel.tackle_success_probability(
            _man("Tackling", n), _man("Strength", 65))),
        "Marking": ("distance de marquage (m)", lambda n: defense.marking_distance_m(_man("Marking", n))),
        "Positioning": ("erreur de placement (m)", lambda n: bloc.positioning_error_m(_man("Positioning", n))),
        "Anticipation": ("lire une passe", anticipation.read_pass_probability),
        "Work Rate": ("part de la vitesse max au pressing", lambda n: defense.press_intensity(_man("Work Rate", n))),
        "Teamwork": ("quitter le bloc, par tirage de 5 s", lambda n: defense.leave_probability(_man("Teamwork", n))),
        "Aggression": ("tacle qui fait faute, avant l'issue", duel.foul_probability),
    }


def relative(high: float, low: float) -> float:
    return (high - low) / ((high + low) / 2.0) if high + low else math.nan


def plateau(law) -> int:
    """Première note à partir de laquelle la formule ne bouge plus de 1 % jusqu'à 99."""
    top = law(99)
    return next(n for n in range(1, 100) if all(abs(law(m) - top) <= 0.01 * max(abs(top), 1e-9) for m in range(n, 100)))


# --- sonde ------------------------------------------------------------------------------------------------------------

def force_wrap(real, attribute: str | None, high_team: str | None):
    """Joueurs de champ d'une équipe à `HIGH`, de l'autre à `LOW` ; `attribute` None : vraies notes."""
    def build_players(lineup, team, positions):
        players = real(lineup, team, positions)
        if attribute is None:
            return players
        note = {attribute: HIGH if team == high_team else LOW}
        return [p if p.poste == "GK" else sp.with_ratings(p, note) for p in players]
    return build_players


class FidelityProbe(sp.ProfileProbe):
    """Compteurs de `sonde_profils`, tous les joueurs de champ suivis, plus ceux de `METRICS`."""

    def __init__(self) -> None:
        super().__init__()
        self.mate: dict[str, tuple[str, str | None, str]] = {}  # joueur -> (action, joueur visé, motif)
        self.readers: dict[int, frozenset[str]] = {}  # passe au sol (rang au journal) -> adversaires qui l'ont lue
        self.seen: dict[tuple[str, str], object] = {}  # (marqueur, attaquant) -> où il le situe, à ce pas
        self.goal_side: dict[str, str] = {}  # marqueur côté but -> attaquant ; les suiveurs du pressing n'y sont pas
        self.spot: dict[str, object] = {}  # marqueur côté but -> sa cible
        self.marked: dict[str, str] = {}  # `goal_side` au dernier pas où un joueur tenait le ballon, donc au départ d'une passe
        self.pace_asked: dict[str, float] = {}  # joueur -> allure demandée
        self.left_s: dict[str, float] = {}  # joueur -> dernier instant où il quittait le bloc
        self.next_sample_s = 0.0

    def install(self):
        restore_base = super().install()
        think, pass_readers = match.think, match.pass_readers
        update, seen_at = defense.DefensiveRoles.update, defense.DefensiveRoles._seen_at

        def thinks(player, *args, **kwargs):
            intention = think(player, *args, **kwargs)
            self.mate[player.name] = (intention.action, intention.mate, intention.reason)
            self.pace_asked[player.name] = intention.intensity
            return intention

        def reads(*args, **kwargs):
            found = pass_readers(*args, **kwargs)
            last = self.trace.events[-1] if self.trace is not None and self.trace.events else None
            if last is not None and last.kind == PASSE:  # la passe est inscrite juste avant ; sinon c'est une remise
                self.readers[len(self.trace.events) - 1] = frozenset(found)
            return found

        def seen(marker, attacker, *args, **kwargs):
            where = seen_at(marker, attacker, *args, **kwargs)
            self.seen[(marker.name, attacker.name)] = where[0]
            return where

        def updates(roles, players, *args, **kwargs):
            self.seen.clear()
            out = update(roles, players, *args, **kwargs)
            self._sides(roles, players)
            return out
        match.think, match.pass_readers = thinks, reads
        defense.DefensiveRoles.update, defense.DefensiveRoles._seen_at = updates, staticmethod(seen)

        def restore() -> None:
            match.pass_readers = pass_readers
            defense.DefensiveRoles.update, defense.DefensiveRoles._seen_at = update, staticmethod(seen_at)
            restore_base()
        return restore

    def _sides(self, roles, players) -> None:
        """Marqueurs dont la cible est côté but (`defense._goal_side`) : un suiveur du pressing se place côté ballon."""
        men = {p.name: p for p in players}
        self.goal_side, self.spot = {}, {}
        for name, a in roles.assignments.items():
            where = self.seen.get((name, a.mate))
            if a.role == MARQUAGE and where is not None:
                goal = own_goal(men[name].team)
                if a.target.distance_to(defense._goal_side(where, goal, defense.marking_distance_m(men[name]))) < 1e-9:
                    self.goal_side[name], self.spot[name] = a.mate, a.target

    def __call__(self, now_s: float, players, ball, scoring_team) -> None:
        if not self.group:
            self.group = {p.name: (p.team, sp.GROUP.get(p.poste, OTHERS)) for p in players if p.poste != "GK"}
            assert len(self.group) == sum(p.poste != "GK" for p in players), "un même nom dans les deux équipes"
        super().__call__(now_s, players, ball, scoring_team)
        if ball.holder:  # après la réception, lue ci-dessus avec le marquage du départ de la passe
            self.marked = dict(self.goal_side)
        if ball.restart is not None or ball.set_piece is not None or scoring_team is not None or not ball.holder:
            return
        men = {p.name: p for p in players}
        holder = men[ball.holder]
        if holder.poste == "GK":
            return
        team = sp._other(holder.team)
        for p in players:  # à chaque pas : un départ peut être court
            if p.team == team and self.mate.get(p.name, ("", None, ""))[2].startswith(LEAVES):
                if now_s - self.left_s.get(p.name, -math.inf) > EPISODE_GAP_S + 1e-9:
                    self.add(p.name, "départs")
                    self.cases.append((round(now_s, 1), "départ", p.name, holder.name))
                self.left_s[p.name] = now_s
        if now_s + 1e-9 >= self.next_sample_s:
            self.next_sample_s = now_s + sp.SAMPLE_S
            self._sample(now_s, men, team, holder, ball)

    def _sample(self, now_s: float, men: dict, team: str, holder, ball) -> None:
        goal = own_goal(team)
        backs = []
        for p in men.values():
            if p.team != team or p.poste == "GK":
                continue
            if p.poste in sp.GROUP:
                backs.append(abs(p.position.x - goal.x))
            action, mate, _ = self.mate.get(p.name, ("", None, ""))
            if action == "marquer" and self.goal_side.get(p.name) == mate and men[mate].position.distance_to(goal) <= DANGER_M:
                gap = p.position.distance_to(men[mate].position)
                self.add(p.name, "écart au marqué", gap)
                self.add(p.name, "instants de marquage")
                self.add(p.name, "distance demandée", self.spot[p.name].distance_to(men[mate].position))
                self.cases.append((round(now_s, 1), "marquage", p.name, mate, round(gap, 2)))
            if action == "presser" and p.position.distance_to(holder.position) > sp.CLOSE_M:
                self.add(p.name, "vitesse du presseur", p.velocity.length())
                self.add(p.name, "instants de presseur")
                self.add(p.name, "allure demandée", self.pace_asked.get(p.name, 0.0))
                self.cases.append((round(now_s, 1), "presseur", p.name, holder.name, round(p.velocity.length(), 2)))
            error = self.bloc.error_at(p, now_s) if self.bloc is not None and action in sp.PLACE_ACTIONS \
                and self.intent[p.name][3] == sp.DEFENSE_PLACEE else None  # lue, jamais tirée
            if error is not None:
                self.add(p.name, "erreur de placement", error.length())
                self.add(p.name, "instants d'erreur")
        if len(backs) >= 3 and abs(ball.position.x - goal.x) > LINE_BALL_M:
            self.cells[(team, sp.DC)]["retard"] += statistics.median(backs) - min(backs)
            self.cells[(team, sp.DC)]["instants de ligne"] += 1

    def _reception(self, holder, team: str, goal, players) -> None:
        super()._reception(holder, team, goal, players)
        side = holder.position.y - PITCH_WIDTH_M / 2.0
        if abs(holder.position.x - goal.x) > sp.DANGER_M or abs(side) <= WIDE_EDGE_M:
            return
        back = next((p for p in players if p.team == team and sp.GROUP.get(p.poste) == sp.LAT
                     and (p.home_target.y - PITCH_WIDTH_M / 2.0) * side > 0), None)
        if back is not None:  # D-91 : le latéral marquait-il ce receveur au départ de la passe ? Pendant le vol, le moteur
            # tient le receveur pour le porteur et ne le fait plus marquer
            self.add(back.name, "couloir à 25 m", holder.position.distance_to(goal) <= DANGER_M)
            self.add(back.name, "couloir marqué", self.marked.get(back.name) == holder.name)

    def _duel(self, defender, holder, won: bool, outcome: str) -> None:
        super()._duel(defender, holder, won, outcome)
        self.add(defender.name, "tacles gagnés", outcome == "tacle gagné")

    def cut(self, loss) -> str:
        """« lues », « non lues » ou « en l'air » : ce qu'était la passe coupée pour celui qui la coupe."""
        readers = self.readers.get(loss.cause)
        return "en l'air" if readers is None else "lues" if loss.other in readers else "non lues"

    def finish(self) -> None:
        super().finish()
        for loss in self.trace.events:
            if loss.kind == sp.PERTE and loss.detail == "passe interceptée" and not self._from_restart(loss, self.trace.events):
                self.add(loss.other, f"coupées {self.cut(loss)}")
        for rank in self.pass_mid:  # passes adverses hors remises, comme leur dénominateur
            for team in {self.group[name][0] for name in self.readers.get(rank, ()) if name in self.group}:
                self.cells[(team, sp.DC)]["passes lues"] += 1
        for foul in self.trace.fouls:
            self.add(foul.player, "fautes sifflées ou avantage")

    def teams(self) -> dict[str, dict]:
        """Équipe entière, puis ses seuls centraux ; ballon et passes adverses ne se comptent qu'une fois."""
        shared = ("ballon adverse", "ballon adverse 40-70", "passes adverses", "passes adverses 40-70")
        out = {}
        for team in ("home", "away"):
            whole: Counter = Counter()
            for (side, _), cell in self.cells.items():
                if side == team:
                    whole.update({k: v for k, v in cell.items() if k not in shared})
            whole.update({k: self.cells[(team, sp.DC)][k] for k in shared})
            out[team] = {"équipe": dict(whole), sp.DC: dict(self.cells[(team, sp.DC)]), sp.LAT: dict(self.cells[(team, sp.LAT)])}
        return out


def fixture(i: int) -> tuple[int, int]:
    """Affiche de la graine : 54 graines de suite donnent 54 affiches distinctes (18 clubs, 306 affiches)."""
    return i % 18, (i + 1 + (i // 18) % 17) % 18


def play(i: int, attribute: str | None = None, high: str | None = None, duration_minutes: float = 26.4, probe: bool = True,
         keep_cases: bool = False, pair: tuple[int, int] | None = None) -> dict:
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    collector = FidelityProbe()
    restore = collector.install() if probe else (lambda: None)
    real_build = match._build_players
    match._build_players = force_wrap(real_build, attribute, high)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = (clubs[k] for k in (pair or fixture(i)))
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=collector if probe else None,
                                     on_start=lambda t: setattr(collector, "trace", t))
    finally:
        match._build_players = real_build
        restore()
    out = {"graine": i, "attribut": attribute, "haute": high, "affiche": f"{home.name} - {away.name}",
           "score": [trace.home_goals, trace.away_goals], "empreinte": fingerprint(trace)}
    if probe:
        collector.finish()
        out["équipes"] = collector.teams()
        if keep_cases:
            out["cas"] = collector.cases
    return out


def _play(job, duration_minutes: float) -> dict:
    return play(*job, duration_minutes=duration_minutes)


# --- lecture ----------------------------------------------------------------------------------------------------------

def arrays(rows: list[dict], key: str, group: str = "équipe") -> tuple[list[int], np.ndarray]:
    """Par graine, ses deux matchs ensemble : (numérateur haut, dénominateur haut, numérateur bas, dénominateur bas)."""
    num, den, _, _ = METRICS[key]
    seeds = sorted({r["graine"] for r in rows})
    out = np.zeros((len(seeds), 4))
    for r in rows:
        k = seeds.index(r["graine"])
        for c, team in ((0, r["haute"]), (2, sp._other(r["haute"]))):
            cell = r["équipes"][team][group]
            out[k, c] += cell.get(num, 0.0)
            out[k, c + 1] += cell.get(den, 0.0)
    return seeds, out


def compare(rows: list[dict], key: str, group: str = "équipe", draws: int = DRAWS) -> dict:
    """Écart relatif 85 contre 60, intervalle à 95 % par rééchantillonnage des graines."""
    played = Counter((r["graine"], r["haute"]) for r in rows)
    assert max(played.values()) == 1, "un même match lu deux fois"
    assert all((s, sp._other(t)) in played for s, t in played), "une affiche sans ses deux sens"
    _, table = arrays(rows, key, group)
    factor, n = METRICS[key][2], len(table)

    def ratios(total):
        with np.errstate(divide="ignore", invalid="ignore"):
            high, low = total[..., 0] / total[..., 1], total[..., 2] / total[..., 3]
            return high, low, (high - low) / ((high + low) / 2.0)
    high, low, gap = (float(v) for v in ratios(table.sum(axis=0)))
    picks = np.random.default_rng(54).integers(0, n, (draws, n))
    sample = ratios(table[picks].sum(axis=1))[2]
    sample = np.sort(sample[~np.isnan(sample)])
    if not len(sample) or math.isnan(gap):
        return {"haut": math.nan, "bas": math.nan, "écart": math.nan, "ic": (math.nan, math.nan), "p": 1.0, "graines": n}
    tail = min(int((sample <= 0).sum()), int((sample >= 0).sum()))
    m = len(sample)
    return {"haut": factor * high, "bas": factor * low, "écart": gap, "ic": (float(sample[int(0.025 * m)]), float(sample[int(0.975 * m) - 1])),
            "p": min(1.0, 2.0 * max(tail, 1) / m), "graines": n}


VISIBLE_, SMALL, INVERSE, TO_CONFIRM, OPEN = "visible", "établi, peu visible", "inverse", "absence à confirmer", "non tranché"
PROVEN = "absence démontrée"
DIRECT_OPEN = "établi, indicateur direct non tranché"
DIRECT_NULL = "établi, indicateur direct sans effet, à confirmer"


def verdict(gap: dict, sense: int, absence: bool) -> str:
    """Une série jugée seule. `absence` : le pilote prévoyait un écart détectable de 13 % au plus ; sans cette
    autorisation, un intervalle étroit autour de 0 reste « non tranché », quelle que soit la précision obtenue."""
    low, high = gap["ic"]
    if any(math.isnan(v) for v in (gap["écart"], low, high)):
        return OPEN
    if low <= 0.0 <= high:
        return TO_CONFIRM if absence and low > -VISIBLE and high < VISIBLE else OPEN
    if sense and (low > 0.0) != (sense > 0):
        return INVERSE
    return VISIBLE_ if abs(gap["écart"]) >= VISIBLE else SMALL


def capped(main: str, direct: str | None) -> str:
    """Une mesure qui a un indicateur direct ne donne « visible » que s'il est établi dans le même sens ; imprécis, il part à
    l'extension, au lieu de passer pour une absence d'effet."""
    if main != VISIBLE_ or direct is None or direct in (VISIBLE_, SMALL):
        return main
    return {OPEN: DIRECT_OPEN, TO_CONFIRM: DIRECT_NULL}.get(direct, SMALL)


def needs_extension(main: str, fragile: bool) -> bool:
    return main in (TO_CONFIRM, OPEN, DIRECT_OPEN, DIRECT_NULL) or fragile


def final(first: str, fragile: bool, second: str | None) -> str:
    """Après l'extension, jugée seule ; une absence se démontre deux fois, celle de l'indicateur direct aussi."""
    if not needs_extension(first, fragile):
        return first
    if second is None:
        return f"{first} (extension à jouer)"
    if second == TO_CONFIRM:
        return PROVEN if first == TO_CONFIRM else OPEN
    if second == DIRECT_NULL:
        return SMALL if first == DIRECT_NULL else DIRECT_OPEN
    return second


def cause(result: str, law_gap: float, counter: str | None, direct: str | None = None, reached: bool = True) -> str:
    """Première ligne vraie de la table de la fiche ; une adresse pour le lot correcteur, pas un diagnostic. `counter` :
    verdict du compteur (établi : l'attribut agit bien ; sans effet : il n'agit pas) ; None quand la mesure qui vote est déjà
    ce que règle la formule. `direct` : verdict de l'indicateur direct ; `reached` : la mesure a eu des gestes."""
    if result == VISIBLE_:
        return "—"
    if not reached:
        return "mesure absente"
    if result in (OPEN, DIRECT_OPEN):
        return "trop peu de matchs"
    if INVERSE in (result, counter, direct):  # avant toute autre cause, « saturation » comprise (contrat de la porte 3, E)
        return "inconnue : propriétaire"
    if abs(law_gap) < VISIBLE:
        return "saturation"
    return {VISIBLE_: "effet dilué", SMALL: "effet dilué", OPEN: "trop peu de matchs"}.get(counter, "mauvais branchement")


def detectable(rows: list[dict], key: str, seeds: int) -> float:
    """Écart relatif détecté 8 fois sur 10 avec `seeds` graines, deux matchs chacune ; dispersion de la différence entre
    les deux équipes d'un match, vraies notes. Prudent : l'écart de niveau des clubs, qui s'annule en série, y reste."""
    num, den, _, _ = METRICS[key]
    pairs = [[(r["équipes"][t]["équipe"].get(num, 0.0), r["équipes"][t]["équipe"].get(den, 0.0)) for t in ("home", "away")] for r in rows]
    total = sum(d for pair in pairs for _, d in pair)
    ratio = sum(n for pair in pairs for n, _ in pair) / total if total else 0.0
    if not ratio or len(rows) < 2:
        return math.nan
    residues = [(a[0] - ratio * a[1]) - (b[0] - ratio * b[1]) for a, b in pairs]
    return 2.8 * statistics.stdev(residues) / (math.sqrt(2.0 * seeds) * ratio * total / (2.0 * len(rows)))


def plan(rows: list[dict]) -> dict[str, dict]:
    """Taille de chaque attribut et droit de conclure à une absence, arrêtés avant la série."""
    assert {r["attribut"] for r in rows} == {None}, "le plan se lit sur les vraies notes, sans attribut réglé"
    # la taille sert la mesure qui vote et son indicateur direct ; le droit de conclure à une absence se lit pour chacun
    out, seen = {}, {a: {n: max(detectable(rows, k, n) for k in (key, direct) if k) for n in SIZES} for a, (key, _, direct) in MEASURES.items()}
    size = {a: next((n for n in SIZES if seen[a][n] <= ABSENCE), SIZES[-1]) for a in MEASURES}
    # au-delà du plafond, les attributs dont l'absence reste de toute façon la plus difficile à démontrer perdent des graines
    for n in reversed(SIZES[:-1]):
        for a in sorted(MEASURES, key=lambda a: -seen[a][SIZES[-1]]):
            if 2 * sum(size.values()) > SERIES_MAX and size[a] > n:
                size[a] = n
    for a, (key, _, direct) in MEASURES.items():
        main = detectable(rows, key, size[a])
        side = None if direct is None else detectable(rows, direct, size[a])
        out[a] = {"graines": size[a], "absence": bool(main <= ABSENCE), "détectable": main,
                  "absence directe": side is not None and bool(side <= ABSENCE), "détectable direct": side}
    assert 2 * sum(size.values()) <= SERIES_MAX
    return out


# Règle unique de la porte 3 (contrat du `L106`, partie E, DEC-323) : une seule extension par attribut, puis les deux séries réunies
SEEN = ("Tackling", "Marking", "Positioning", "Teamwork", "Aggression")  # visibles à l'`ATT-02a`
HELD, EDGE = "TENU", "TENU, au ras du seuil : effet établi"
EXTEND, OWNER = "EXTENSION À JOUER", "PROPRIÉTAIRE"
RED_INVERSE, RED_NONE, RED_LOST = "ROUGE : sens inverse établi", "ROUGE : effet non établi", "ROUGE : effet qui ne se voit plus"


def gate(gap: dict, sense: int, seen: bool, absence: bool, direct: str | None = None, pooled: bool = False) -> str:
    """`gap` : la série seule, ou les deux séries réunies (`pooled`) ; `seen` : attribut visible avant la phase ; `absence` : le pilote
    autorise à conclure qu'il n'y a pas d'effet ; `direct` : verdict de son indicateur direct, s'il en a un."""
    low, high = gap["ic"]
    if any(math.isnan(v) for v in (gap["écart"], low, high)):
        return f"{OWNER} : mesure absente, aucun geste"
    if low <= 0.0 <= high:
        if not pooled:
            return EXTEND
        return RED_NONE if absence and low > -VISIBLE and high < VISIBLE else f"{OWNER} : trop peu de matchs"
    if sense and (low > 0.0) != (sense > 0):
        return RED_INVERSE
    if direct == INVERSE:
        return f"{OWNER} : indicateur direct en sens inverse"
    if not seen:
        return HELD
    if direct not in (None, VISIBLE_, SMALL):
        return f"{OWNER} : indicateur direct non établi" if pooled else EXTEND
    if abs(gap["écart"]) >= VISIBLE:
        return HELD
    if not pooled:
        return EXTEND
    return RED_LOST if max(abs(low), abs(high)) < VISIBLE else EDGE


def _line(key: str, gap: dict, group: str = "") -> str:
    return (f"  {METRICS[key][3]}{group} : {gap['haut']:.3f} à 85, {gap['bas']:.3f} à 60, écart {gap['écart']:+.1%} "
            f"[{gap['ic'][0]:+.1%} ; {gap['ic'][1]:+.1%}], {gap['graines']} graines")


def report(rows: list[dict], sizes: dict[str, dict], more: list[dict] = ()) -> str:
    """`more` : extension, graines neuves, jugée seule."""
    names = [a for a in MEASURES if any(r["attribut"] == a for r in rows)]
    whole = len(names) == len(MEASURES)
    assert not {r["graine"] for r in rows} & {r["graine"] for r in more}, "l'extension reprend des graines de la série"
    out = [f"{len(rows)} matchs ; extension {len(more)}" + ("" if whole else " ; LECTURE PROVISOIRE : Holm demande les sept attributs")]
    results = {}
    for a in names:
        key, sense, direct = MEASURES[a]
        mine = [r for r in rows if r["attribut"] == a]
        gap = compare(mine, key)
        assert gap["graines"] == sizes[a]["graines"], f"{a} : {gap['graines']} graines au lieu de {sizes[a]['graines']}"
        results[a] = (mine, gap, None if direct is None else compare(mine, direct))
    kept = dict(zip(names, sp.holm([results[a][1]["p"] for a in names])))
    curves, asked, forced = laws(), 0, {}
    for a in names:
        key, sense, direct = MEASURES[a]
        mine, gap, side = results[a]
        absence, side_absence = sizes[a]["absence"], sizes[a]["absence directe"]
        back = None if side is None else verdict(side, sense, side_absence)
        first = capped(verdict(gap, sense, absence), back)
        fragile = whole and not kept[a] and first not in (TO_CONFIRM, OPEN)
        second, extra = None, [r for r in more if r["attribut"] == a]
        law_gap = relative(curves[a][1](HIGH), curves[a][1](LOW))
        out += [f"\n{a.upper()} (absence démontrable : {'oui' if absence else 'non'})", _line(key, gap) + f" -> {first}"
                + (" (fragile)" if fragile else "")]
        if side is not None:
            out.append(_line(direct, side) + f" -> {back} (indicateur direct)")
        if extra:
            again = compare(extra, key)
            assert again["graines"] == sizes[a]["graines"], f"{a} : extension de taille différente"
            back = None if direct is None else verdict(compare(extra, direct), sense, side_absence)
            second = capped(verdict(again, sense, absence), back)
            out.append(_line(key, again) + f" -> {second} (extension, seule)")
            if direct is not None:
                out.append(_line(direct, compare(extra, direct)) + f" -> {back} (indicateur direct, extension)")
        counter = None
        if COUNTERS[a] != key:
            # le compteur suit la formule, pas l'écran : son sens est celui de la formule
            touched = compare(mine, COUNTERS[a])
            counter = verdict(touched, 1 if law_gap > 0 else -1, True)
            out.append(_line(COUNTERS[a], touched) + f" -> {counter} (compteur, sans vote)")
        silent = math.isnan(gap["écart"])  # aucun geste : rien à étendre
        result = "aucun geste relevé" if silent else final(first, fragile, second)
        pending = needs_extension(first, fragile) and second is None and not math.isnan(gap["écart"])
        asked += 2 * sizes[a]["graines"] * pending
        out.append(f"  formule, {curves[a][0]} : {curves[a][1](LOW):.3f} à 60, {curves[a][1](HIGH):.3f} à 85 ({law_gap:+.0%}) ; plate à partir de {plateau(curves[a][1])}")
        forced[a] = result == VISIBLE_ and gap["écart"] > 0
        out.append(f"  => {result} ; cause : {'à lire après extension' if pending else 'provisoire' if not whole else cause(result, law_gap, counter, back, not math.isnan(gap['écart']))}")

        def held(rows: list[dict], extended: bool) -> str:
            return gate(compare(rows, key), sense, a in SEEN, absence, None if direct is None else verdict(compare(rows, direct), sense, side_absence), extended)
        ruling = held(mine, False)
        out.append(f"  porte 3, règle E (une série) : {ruling}")
        if extra and ruling == EXTEND:  # un attribut déjà tranché n'est pas rejugé sur l'extension
            out.append(f"  porte 3, règle E (deux séries réunies) : {held(mine + extra, True)}")
        if a in READING:
            out.append("  lectures de D-90, sans vote :")
            out += [_line(k, compare(mine, k, g), f" ({g})") for g in ("équipe", sp.DC) for k in ("coupées", "lues", "non lues", "en l'air", "coupées 40-70")]
        if a == "Marking":
            wide = Counter()
            for r in mine:
                for t in ("home", "away"):
                    wide.update({k: r["équipes"][t][sp.LAT].get(k, 0) for k in ("couloir", "couloir à 25 m", "couloir marqué")})
            out.append(f"  D-91, sans vote : {wide['couloir']:.0f} réceptions du couloir à 35 m ou moins ; receveur à 25 m ou moins du but "
                       f"{wide['couloir à 25 m'] / max(1, wide['couloir']):.1%} ; marqué par le latéral au départ de la passe {wide['couloir marqué'] / max(1, wide['couloir']):.1%}")
    if whole:
        bad = [a for a in WITNESSES if not forced[a]]
        out.append("\nTÉMOINS DU FORÇAGE (Tackling visible, Aggression visible avec plus de fautes) : "
                   + ("tenus" if not bad else f"NON TENUS ({', '.join(bad)}), aucun verdict ne vaut avant leur explication"))
    if asked:
        out.append(f"\nEXTENSION DEMANDÉE : {asked} matchs, {EXTENSION_MAX} au plus")
    out.append("\nTÉMOINS (jamais une cible) : buts par match, équipe à 85 puis à 60")
    for a in names:
        goals = [(r["score"][0], r["score"][1]) if r["haute"] == "home" else (r["score"][1], r["score"][0]) for r in rows if r["attribut"] == a]
        out.append(f"  {a} : {statistics.fmean(g[0] for g in goals):.2f}, {statistics.fmean(g[1] for g in goals):.2f}")
    return "\n".join(out)


def _run(work: list[tuple], workers: int, path: str, minutes: float) -> None:
    workers = max(1, min(workers, len(work)))
    print(f"{len(work)} matchs, {workers} processus : environ "
          f"{len(work) * sp.SECONDS_PER_MATCH / (1 if workers == 1 else workers * sp.PARALLEL_EFFICIENCY) / 60.0:.0f} min", flush=True)
    started = time.perf_counter()
    with ProcessPoolExecutor(workers) as pool:
        rows = list(pool.map(_play, work, [minutes] * len(work)))
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"matchs": rows}, f, ensure_ascii=False)
    print(f"durée {(time.perf_counter() - started) / 60.0:.1f} min", flush=True)


def _load(paths) -> list[dict]:
    rows = []
    for path in paths:
        with open(path, encoding="utf-8") as f:
            rows += json.load(f)["matchs"]
    return rows


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="action", required=True)
    _, pilot, sizing, series, reading = (sub.add_parser(n) for n in ("loi", "pilote", "plan", "jouer", "lire"))
    pilot.add_argument("graines", type=int)
    sizing.add_argument("fichier")
    series.add_argument("--attributs", nargs="+", choices=list(MEASURES), default=list(MEASURES))
    reading.add_argument("fichiers", nargs="+")
    reading.add_argument("--extension", nargs="*", default=[])
    for p in (series, reading):
        p.add_argument("--plan", required=True)
    for p in (pilot, series):
        p.add_argument("--debut", type=int, required=True)
        p.add_argument("--processus", type=int, default=1)
        p.add_argument("--minutes", type=float, default=26.4)
    for p in (pilot, sizing, series):
        p.add_argument("--json", required=True)
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if args.action == "loi":
        for a, (label, law) in laws().items():
            print(f"{a} | {label} : {law(LOW):.3f} à 60, {law(HIGH):.3f} à 85 ({relative(law(HIGH), law(LOW)):+.0%}) ; plate à partir de {plateau(law)}")
        print(f"vitesse maximale à Pace 65 : {max_speed_mps(65):.2f} m/s")
    elif args.action == "pilote":
        check_series(args.debut, args.graines)
        _run([(i, None, None) for i in range(args.debut, args.debut + args.graines)], args.processus, args.json, args.minutes)
    elif args.action == "plan":
        rows = _load([args.fichier])
        chosen = plan(rows)
        print("compteurs : " + " ; ".join(f"{METRICS[k][3]} {sum(r['équipes'][t]['équipe'].get(METRICS[k][0], 0) for r in rows for t in ('home', 'away')) * METRICS[k][2] / sum(r['équipes'][t]['équipe'].get(METRICS[k][1], 0) for r in rows for t in ('home', 'away')):.3f}" for k in dict.fromkeys(COUNTERS.values())))
        for a, (key, _, direct) in MEASURES.items():
            for k in (key, *([direct] if direct else [])):
                cells = [r["équipes"][t]["équipe"] for r in rows for t in ("home", "away")]
                num, den, factor, label = METRICS[k]
                level = factor * sum(c.get(num, 0.0) for c in cells) / sum(c.get(den, 0.0) for c in cells)
                print(f"{a} | {label} : {level:.3f} ; {sum(c.get(num if den == 'ballon adverse' or den == 'passes adverses' else den, 0) for c in cells) / len(cells):.1f} par équipe et par match ; "
                      f"écart détectable " + ", ".join(f"{detectable(rows, k, n):.1%} ({n})" for n in SIZES)
                      + (f" -> {chosen[a]['graines']} graines, absence démontrable : {'oui' if chosen[a]['absence'] else 'non'}" if k == key else f" (direct), absence démontrable : {'oui' if chosen[a]['absence directe'] else 'non'}"))
        print(f"total {sum(2 * c['graines'] for c in chosen.values())} matchs")
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(chosen, f, ensure_ascii=False, indent=1)
    else:
        with open(args.plan, encoding="utf-8") as f:
            sizes = json.load(f)
        if args.action == "lire":
            print(report(_load(args.fichiers), sizes, _load(args.extension)))
            return
        check_series(args.debut, max(sizes[a]["graines"] for a in args.attributs))
        _run([(i, a, side) for a in args.attributs for i in range(args.debut, args.debut + sizes[a]["graines"]) for side in ("home", "away")],
             args.processus, args.json, args.minutes)


if __name__ == "__main__":
    main(sys.argv[1:])
