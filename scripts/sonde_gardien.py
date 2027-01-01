r"""Fidélité aux attributs entre 60 et 85, gardien (V2, tickets methode/ATT-02b et ATT-02, DEC-278), moteur inchangé.

Un gardien fait trop peu de gestes par match pour un verdict en match. Rejeu : à chaque geste réel (tir cadré qui lui
arrive, arrêt, long ballon, relance à la main, ballon libre, départ avant la frappe), les fonctions du moteur sont rappelées
avec sa note à 60 puis à 85, même situation et mêmes tirages ; les tirages sont remis en place, le match ne change pas.
Rushing Out est posé à 60 chez tous les gardiens : sa première sortie changerait la suite. Le rejeu ne voit pas ce que
l'adversaire ferait d'un autre gardien : un contrôle en match, sans vote, oppose un gardien tout à 85 à un gardien tout à 60.
Contrat, définitions et seuils : fiche du ticket ; aucun n'est une constante du moteur.

Usage (PC) :
  loi des formules, sans match : .venv\Scripts\python.exe -m scripts.sonde_gardien loi
  pilote ou série : .venv\Scripts\python.exe -m scripts.sonde_gardien rejeu 108 --debut 2900 --processus 18 --json r.json
  plan, depuis le pilote : .venv\Scripts\python.exe -m scripts.sonde_gardien plan pilote.json --json plan.json
  contrôle : .venv\Scripts\python.exe -m scripts.sonde_gardien controle 54 --debut 3010 --processus 18 --json c.json
  lecture : .venv\Scripts\python.exe -m scripts.sonde_gardien lire --plan plan.json --rejeu r.json --controle c.json [--extension e.json]
  Throwing seul (ATT-02e, DEC-279) : .venv\Scripts\python.exe -m scripts.sonde_gardien lancer 108 --debut 3220 --processus 18 --json l.json
  sa lecture : .venv\Scripts\python.exe -m scripts.sonde_gardien lire-lancer l.json
  porte 3 (L106, contrat, partie E) : un attribut seul en match, puis lecture par la règle E
    python -m scripts.sonde_gardien seul 54 --attribut Reflexes --debut N --processus 4 --json s.json
    python -m scripts.sonde_gardien lire-porte --plan plan.json --rejeu r.json --seul s.json ... [--extension e.json]"""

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

import numpy as np

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts import sonde_fidelite as sf
from scripts import sonde_profils as sp
from scripts.graines_validation import check_series
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from v2engine import freinage, gardien, hauteur, match, portee, possession, shooting
from v2engine.flux import LECTURE, PASSE
from v2engine.geometry import Vec2

HIGH, LOW = sf.HIGH, sf.LOW
RUSH, ECC = "Rushing Out (Tendency)", "Eccentricity"
REFLEXES, FACE, HANDLING, KICKING, THROWING = "Reflexes", "One on Ones", "Handling", "Kicking", "Throwing"
KEPT_S = 5.0
EPISODE_GAP_S = 0.25  # course du gardien non recalculée pendant plus de deux pas : un autre ballon libre
MATCHES, EXTENSION, CONTROL_SEEDS = 108, 108, 54
# enregistrés sans vote : erreur d'exécution seule ; part due à la course du receveur, donc au dosage (Passing)
STRIKE = {KICKING: "frappe du long ballon", THROWING: "geste du lancer"}
RUN = {KICKING: "long ballon, course du receveur", THROWING: "lancer, course du receveur"}
DRAWS = 4000
# porte 3 (`L106`, DEC-323) : visibles à l'`ATT-02b` ; attributs opposés seuls en match, sans verdict ; matchs rejoués et extension
SEEN = (FACE, HANDLING, RUSH, ECC)
ALONE = (REFLEXES, FACE)
GATE_MATCHES = 216

# attribut -> (sens ; 0 : tendance, mesure rejouée, facteur)
MEASURES = {
    REFLEXES: (1, "tirs cadrés arrêtés, part", 1.0),
    FACE: (1, "tirs cadrés arrêtés en face-à-face, part", 1.0),
    HANDLING: (1, "arrêts captés sans être relâchés, part attendue", 1.0),
    KICKING: (-1, "long ballon : détour imposé au receveur (m)", 1.0),
    THROWING: (-1, "relance à la main : détour imposé au partenaire (m)", 1.0),
    RUSH: (0, "ballons libres ou passes adverses à sa portée où il gagne la course, part", 1.0),
    ECC: (0, "tirs non masqués où il part avant le ballon, part", 1.0),
}
# contrôle en match : la même chose, jouée ; pour Kicking et Throwing, l'indicateur direct dont « visible » dépend
CONTROLS = {
    REFLEXES: (1, "tirs cadrés arrêtés, part"), FACE: (1, "tirs cadrés arrêtés en face-à-face, part"),
    HANDLING: (1, "arrêts captés sans être relâchés, part"), KICKING: (1, "longs ballons gardés par l'équipe, part"),
    THROWING: (1, "relances à la main encore à l'équipe 5 s après, part"),
    RUSH: (0, "ballons libres ou passes adverses à sa portée où il gagne la course, part"), ECC: (0, "tirs non masqués où il part avant le ballon, part"),
}
DIRECT = (KICKING, THROWING)
# Throwing seul en match (ATT-02e) : borne basse au-dessus de laquelle la suspension est levée, écart vu au contrôle d'ATT-02b
THROW_SEEDS, THROW_FLOOR = 108, -0.044
THROW_INVERSE, THROW_LIFTED, THROW_OPEN = "INVERSE CONFIRMÉ : propriétaire", "SUSPENSION LEVÉE : le verdict du rejeu revient", \
    "RESTE SUSPENDU : question à la porte 3, pas de troisième série"


# --- loi des formules -------------------------------------------------------------------------------------------------

def laws() -> dict[str, tuple[str, object]]:
    def keeper(name, note):
        return match.PlayerState(name="g", team="home", poste="GK", position=Vec2(5.0, 34.0), velocity=Vec2(0.0, 0.0), pace=60,
                                 acceleration=60, stamina=60, home_target=Vec2(5.0, 34.0), attributes={name: note})
    mate = keeper(REFLEXES, 60)
    mate.position = Vec2(25.0, 34.0)

    def held(note):
        return shooting.save_shares(0.3, Vec2(16.5, 34.0), Vec2(0.0, 34.0), note)[0] * (1.0 - shooting.fumble_share(note))

    def thrown(note):
        hand = keeper(THROWING, note)
        hand.in_hands = True
        return math.degrees(possession.pass_error_sigmas(hand, mate, [])[0])
    return {
        REFLEXES: ("temps de réaction (s)", lambda n: shooting.keeper_profile(keeper(REFLEXES, n), False)[0]),
        FACE: ("portée debout en face-à-face (m)", lambda n: shooting.keeper_profile(keeper(FACE, n), True)[1]),
        HANDLING: ("arrêt capté, tir axial à 30 % de chance de but", held),
        KICKING: ("écart-type en direction (degrés)", lambda n: math.degrees(
            possession.pass_error_sigmas(keeper(KICKING, n), mate, [], lofted=True)[0])),
        THROWING: ("écart-type en direction (degrés), à 20 m", thrown),
        RUSH: ("avance demandée pour sortir (s)", gardien.rush_margin_s),
        ECC: ("part avant le ballon, tir vu et rapide", lambda n: shooting.keeper_lean_go(keeper(ECC, n))),
    }


# --- sonde ------------------------------------------------------------------------------------------------------------

def with_note(keeper, attribute: str, note: int):
    return sp.with_ratings(keeper, {attribute: note})


def force_wrap(real, notes: dict[str, dict[str, int]]):
    """`notes` : équipe -> notes posées sur son gardien. Les joueurs de champ ne bougent pas."""
    def build_players(lineup, team, positions):
        return [sp.with_ratings(p, notes.get(team, {})) if p.poste == "GK" and notes.get(team) else p
                for p in real(lineup, team, positions)]
    return build_players


def arrives(start: Vec2, aim: Vec2, velocity: Vec2, lofted: bool) -> tuple[Vec2, float]:
    """Où et quand le ballon joué arrive : au sol, au point tiré ; en l'air, à sa chute (`match._launch_aerial`), plus courte que
    le point tiré quand la frappe est bornée."""
    distance, speed = start.distance_to(aim), velocity.length()
    travel = freinage.travel_time_s(distance, speed, match.TICK_SECONDS, airborne=lofted)
    if not lofted:
        return aim, possession.pass_travel_s(distance, speed) if travel is None else travel
    fall = 2.0 * hauteur.launch_vz(travel, speed) / hauteur.GRAVITY_M_S2
    if travel is not None and fall >= travel - 1e-9:
        return aim, travel
    return start + velocity.normalized() * freinage.distance_after(speed, fall, match.TICK_SECONDS, airborne=True), fall


class KeeperProbe:
    """Rejeu des gestes du gardien, et les mêmes gestes tels que joués."""

    def __init__(self) -> None:
        self.now_s = 0.0
        self.replay: dict[str, Counter] = defaultdict(Counter)  # attribut -> bas, haut, gestes, changés
        self.played: dict[tuple[str, str], Counter] = defaultdict(Counter)  # (équipe, attribut) -> oui, gestes
        self.checks: Counter = Counter()
        self.shot: dict | None = None
        self.reach: tuple | None = None
        self.gap = 0.0
        self.height, self.ceiling = 0.0, math.inf  # bas du ballon à son passage au gardien, plafond de ses mains
        self.face = False
        self.saves: list = []
        self.races: dict[str, dict] = {}  # gardien -> ballon libre en cours
        self.balls: list[dict] = []  # relances suivies : longs ballons et ballons lancés
        self.throws: list[dict] = []  # ballons lancés, suivis ou non jusqu'au bout
        self.cases: list[tuple] = []

    def judge(self, attribute: str, low: float, high: float, what=None) -> None:
        cell = self.replay[attribute]
        cell["bas"] += low
        cell["haut"] += high
        cell["gestes"] += 1
        cell["changés"] += low != high
        self.cases.append((round(self.now_s, 1), attribute, round(float(low), 3), round(float(high), 3), what))

    def play(self, team: str, attribute: str, yes: bool) -> None:
        self.played[(team, attribute)]["oui"] += bool(yes)
        self.played[(team, attribute)]["gestes"] += 1

    # --- enveloppes --------------------------------------------------------------------------------------------------
    def install(self):
        names = ("keeper_profile", "keeper_lean_odds", "keeper_reaction", "keeper_reach_m", "lateral_reach_m", "_keeper_reaches", "save_outcome", "pass_launch")
        saved, race = {k: getattr(match, k) for k in names}, gardien.race

        def keeper_profile(keeper, face_to_face):
            result = saved["keeper_profile"](keeper, face_to_face)
            if keeper is not None:
                self.shot = {"réel": result, "face": face_to_face, "équipe": keeper.team, **{
                    (a, n): saved["keeper_profile"](with_note(keeper, a, n), face_to_face) for a in (REFLEXES, FACE) for n in (LOW, HIGH)}}
            return result

        def keeper_lean_odds(keeper, origin, screens, *args):
            result = saved["keeper_lean_odds"](keeper, origin, screens, *args)
            if not screens:
                state = LECTURE.getstate()
                draw = LECTURE.random()  # le tirage que le moteur va faire, s'il en fait un
                LECTURE.setstate(state)
                low, high = (draw < saved["keeper_lean_odds"](with_note(keeper, ECC, n), origin, screens, *args)[0] for n in (LOW, HIGH))
                self.judge(ECC, low, high)
                self.play(keeper.team, ECC, draw < result[0])
            return result

        def keeper_reaction(elapsed, gap, *args):
            self.gap = gap
            return saved["keeper_reaction"](elapsed, gap, *args)

        def lateral_reach_m(reach, height):
            self.height = height
            return saved["lateral_reach_m"](reach, height)

        def keeper_reach_m(*args):
            self.reach = args
            return saved["keeper_reach_m"](*args)

        def save_outcome(chance, origin, goal, handling):
            self.saves.append((chance, origin, goal, handling))
            return saved["save_outcome"](chance, origin, goal, handling)

        def keeper_reaches(ball, flight, start, end, dt, players, now_s, shots):
            waiting, self.reach, self.saves = flight.keeper_at_m is not None, None, []
            team = sp._other(flight.team)
            keeper = next((p for p in players if p.team == team and p.poste == "GK"), None)
            inside = keeper is not None and match.in_penalty_area(flight.team, keeper.position)
            self.ceiling = math.inf if keeper is None else portee.player_ceiling_m(keeper)
            result = saved["_keeper_reaches"](ball, flight, start, end, dt, players, now_s, shots)
            if waiting and flight.keeper_at_m is None and keeper is not None:
                self._shot(result, inside, None if shots is None else shots[flight.rank])
            return result

        def pass_launch(passer, target, opponents=(), backheel=False, one_touch=False, lofted=False, **kwargs):
            kind = None if passer.poste != "GK" else KICKING if lofted else THROWING if passer.in_hands else None
            state = PASSE.getstate()
            if kind is not None:
                again = saved["pass_launch"](sp.with_ratings(passer, {}), target, opponents, backheel, one_touch, lofted, **kwargs)
                PASSE.setstate(state)
                self._pass(kind, saved["pass_launch"], state, passer, target, (opponents, backheel, one_touch, lofted), kwargs)
            result = saved["pass_launch"](passer, target, opponents, backheel, one_touch, lofted, **kwargs)
            if kind is not None:
                self.checks["relances du match"] += 1
                self.checks["relances du match, même ballon"] += again == result
            return result

        def raced(player, ball, players, engaged=False, **more):  # `more` : l'instant du match (v2-realisme/L101)
            result = race(player, ball, players, engaged, **more)
            loose = self.races.get(player.name)
            if loose is None or self.now_s - loose["vu"] > EPISODE_GAP_S:
                self._close(player.name)
                loose = self.races[player.name] = {"équipe": player.team, "réel": False, LOW: False, HIGH: False, "début": self.now_s}
            loose["vu"] = self.now_s
            loose["réel"] |= result.rush
            for note in (LOW, HIGH):  # une fois la course gagnée, la suite dépend de sa sortie : seule la première compte
                loose[note] = loose[note] or race(with_note(player, RUSH, note), ball, players, **more).rush
            return result

        for name, wrapped in zip(names, (keeper_profile, keeper_lean_odds, keeper_reaction, keeper_reach_m, lateral_reach_m, keeper_reaches, save_outcome, pass_launch)):
            setattr(match, name, wrapped)
        gardien.race = raced

        def restore() -> None:
            for name, original in saved.items():
                setattr(match, name, original)
            gardien.race = race
        return restore

    def _shot(self, stopped: bool, inside: bool, event) -> None:
        """Tir cadré qui passe à hauteur du gardien : l'aurait-il arrêté à 60, à 85 ?"""
        shot = self.shot

        def saves(profile) -> bool:
            if self.reach is None or self.height > self.ceiling:  # au-dessus de ses mains
                return False
            elapsed, toward, reaction = self.reach[:3]
            reach = shooting.keeper_reach_m(elapsed, toward, reaction - shot["réel"][0] + profile[0], *profile[1:])
            return self.gap <= shooting.lateral_reach_m(reach, self.height)  # portée à la hauteur du ballon (D-172)
        self.checks["tirs"] += 1
        self.checks["tirs, même issue"] += saves(shot["réel"]) == bool(stopped)
        self.judge(REFLEXES, saves(shot[(REFLEXES, LOW)]), saves(shot[(REFLEXES, HIGH)]), "arrêté" if stopped else "battu")
        self.play(shot["équipe"], REFLEXES, stopped)
        if shot["face"]:
            self.judge(FACE, saves(shot[(FACE, LOW)]), saves(shot[(FACE, HIGH)]), "arrêté" if stopped else "battu")
            self.play(shot["équipe"], FACE, stopped)
        for chance, origin, goal, handling in self.saves:
            low, high, real = (inside * shooting.save_shares(chance, origin, goal, n)[0] * (1.0 - shooting.fumble_share(n))
                               for n in (LOW, HIGH, handling))
            self.judge(HANDLING, low, high, None if event is None else event.outcome)
            self.checks["captés attendus"] += real
            if event is not None:
                self.checks["captés"] += event.outcome == shooting.HELD
                self.play(shot["équipe"], HANDLING, event.outcome == shooting.HELD)

    def _pass(self, kind: str, launch, state, passer, target, args, kwargs) -> None:
        """Même relance, mêmes tirages, à 60 puis à 85 ; écart entre le ballon et l'endroit où sera le receveur."""
        lofted = args[3]
        if kind == THROWING and passer.position.distance_to(target.position) > possession.throw_range_m(HIGH):
            return  # trop loin pour son bras aux deux notes : relance au pied, Passing
        gaps, strikes, runs = [], [], []
        distance, arrival = passer.position.distance_to(target.position), kwargs.get("arrival_mps", possession.IDEAL_ARRIVAL_MPS)
        for note in (LOW, HIGH):
            keeper = with_note(passer, kind, note)
            velocity, aim = launch(keeper, target, *args, **kwargs)
            PASSE.setstate(state)
            planned = possession.pass_travel_s(distance, possession.kick_speed_cap_mps(note) if lofted else possession.MAX_PASS_MPS, arrival)
            wanted = target.position + target.velocity * (planned * possession.dosage_quality(keeper, False))
            end, travel = arrives(passer.position, aim, velocity, lofted)
            there = target.position + target.velocity * travel
            gaps.append(end.distance_to(there))
            strikes.append(aim.distance_to(wanted))
            runs.append(wanted.distance_to(there))
        self.checks["relances"] += 1
        self.checks["lancers hors de portée à 60"] += kind == THROWING and distance > possession.throw_range_m(LOW)
        self.judge(kind, *gaps, target.name)
        self.judge(STRIKE[kind], *strikes, target.name)
        self.judge(RUN[kind], *runs, target.name)
        self.balls.append({"genre": kind, "équipe": passer.team, "gardien": passer.name, "à": self.now_s})
        if kind == THROWING:  # sans vote : le partenaire choisi est-il plus loin, ou plus serré ?
            self.throws.append(self.balls[-1])
            self.balls[-1].update(distance=distance, main=possession.keeper_throw(passer, target, lofted),
                                  adversaire=min((o.position.distance_to(target.position) for o in args[0]), default=None))

    def _close(self, name: str) -> None:
        loose = self.races.pop(name, None)
        if loose is None:
            return
        self.checks["ballons libres"] += 1
        self.checks["ballons libres, même issue à 60"] += loose["réel"] == loose[LOW]
        self.judge(RUSH, loose[LOW], loose[HIGH])
        self.play(loose["équipe"], RUSH, loose["réel"])

    # --- observateur ---------------------------------------------------------------------------------------------------
    def __call__(self, now_s: float, players, ball, scoring_team) -> None:
        self.now_s = now_s
        for name in [n for n, loose in self.races.items() if now_s - loose["vu"] > EPISODE_GAP_S]:
            self._close(name)
        teams = {p.name: p.team for p in players}
        owner = teams.get(ball.holder) if ball.holder else ball.restart.team if ball.restart is not None else None
        still = []
        for follow in self.balls:
            follow["parti"] = follow.get("parti", False) or ball.holder != follow["gardien"]
            if now_s <= follow["à"] or not follow["parti"]:
                still.append(follow)
            elif owner is not None and owner != follow["équipe"]:
                follow["gardé"] = False
                self.play(follow["équipe"], follow["genre"], False)
            elif follow["genre"] == KICKING and owner is not None or now_s - follow["à"] >= KEPT_S and follow["genre"] == THROWING:
                follow["gardé"] = True
                self.play(follow["équipe"], follow["genre"], True)
            else:
                still.append(follow)
        self.balls = still

    def finish(self) -> None:
        for name in list(self.races):
            self._close(name)


def play(i: int, mode: str = "rejeu", high: str | None = None, duration_minutes: float = 28.8, probe: bool = True, keep_cases: bool = False) -> dict:
    """`rejeu` : vraies notes, Rushing Out à 60 ; `controle` : gardien de `high` tout à 85, l'autre tout à 60 ;
    `lancer` : seul Throwing est posé, 85 chez le gardien de `high`, 60 chez l'autre ; tout nom d'attribut fait de même pour lui."""
    clubs, collector = load_clubs(CLUBS_PATH, "Ligue 1"), KeeperProbe()
    notes = {t: {RUSH: LOW} for t in ("home", "away")} if mode == "rejeu" else {
        t: dict.fromkeys((THROWING,) if mode == "lancer" else (mode,) if mode in MEASURES else MEASURES, HIGH if t == high else LOW)
        for t in ("home", "away")}
    restore = collector.install() if probe else (lambda: None)
    real_build = match._build_players
    match._build_players = force_wrap(real_build, notes)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = (clubs[k] for k in sf.fixture(i))
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=collector if probe else None)
    finally:
        match._build_players = real_build
        restore()
    out = {"graine": i, "mode": mode, "haute": high, "affiche": f"{home.name} - {away.name}",
           "score": [trace.home_goals, trace.away_goals], "empreinte": fingerprint(trace)}
    if probe:
        collector.finish()
        out["rejeu"] = {a: dict(c) for a, c in collector.replay.items()}
        out["joué"] = {t: {a: dict(collector.played[(t, a)]) for a in MEASURES} for t in ("home", "away")}
        out["contrôles"] = dict(collector.checks)
        if mode == "lancer":
            out["lancers"] = [{k: f.get(k) for k in ("équipe", "à", "distance", "main", "adversaire", "gardé")} for f in collector.throws]
        if keep_cases:
            out["cas"] = collector.cases
    return out


def _play(job, duration_minutes: float) -> dict:
    return play(*job, duration_minutes=duration_minutes)


# --- lecture ----------------------------------------------------------------------------------------------------------

def gap(table: np.ndarray, draws: int = DRAWS) -> dict:
    """Écart relatif 85 contre 60 et intervalle à 95 % ; lignes : (haut, gestes, bas, gestes) d'une unité rééchantillonnée."""
    n = len(table)

    def ratios(total):
        with np.errstate(divide="ignore", invalid="ignore"):
            high, low = total[..., 0] / total[..., 1], total[..., 2] / total[..., 3]
            return high, low, (high - low) / ((high + low) / 2.0)
    high, low, value = (float(v) for v in ratios(table.sum(axis=0)))
    sample = ratios(table[np.random.default_rng(54).integers(0, n, (draws, n))].sum(axis=1))[2]
    sample = np.sort(sample[~np.isnan(sample)])
    out = {"haut": high, "bas": low, "écart": value, "ic": (math.nan, math.nan), "p": 1.0, "unités": n, "gestes": float(table[:, 1].sum())}
    if len(sample) and not math.isnan(value):
        m, tail = len(sample), min(int((sample <= 0).sum()), int((sample >= 0).sum()))
        out |= {"ic": (float(sample[int(0.025 * m)]), float(sample[int(0.975 * m) - 1])), "p": min(1.0, 2.0 * max(tail, 1) / m)}
    return out


def replay_table(rows: list[dict], attribute: str) -> np.ndarray:
    assert {r["mode"] for r in rows} == {"rejeu"} and len({r["graine"] for r in rows}) == len(rows), "un même match lu deux fois, ou pas un rejeu"
    cells = [r["rejeu"].get(attribute, {}) for r in rows]
    return np.array([[c.get("haut", 0.0), c.get("gestes", 0), c.get("bas", 0.0), c.get("gestes", 0)] for c in cells], dtype=float)


def control_table(rows: list[dict], attribute: str, mode: str = "controle") -> np.ndarray:
    played = Counter((r["graine"], r["haute"]) for r in rows)
    assert {r["mode"] for r in rows} == {mode} and max(played.values()) == 1, "un même match lu deux fois, ou pas un contrôle"
    assert all((s, sp._other(t)) in played for s, t in played), "une affiche sans ses deux sens"
    seeds = sorted({r["graine"] for r in rows})
    out = np.zeros((len(seeds), 4))
    for r in rows:
        for c, team in ((0, r["haute"]), (2, sp._other(r["haute"]))):
            cell = r["joué"][team][attribute]
            out[seeds.index(r["graine"]), c:c + 2] += cell.get("oui", 0), cell.get("gestes", 0)
    return out


def detectable(rows: list[dict], attribute: str, matches: int = MATCHES) -> float:
    """Écart relatif détecté 8 fois sur 10 avec `matches` matchs rejoués, d'après la seule dispersion de l'écart apparié."""
    table = replay_table(rows, attribute)
    gestures = table[:, 1].sum()
    level = (table[:, 0].sum() + table[:, 2].sum()) / (2.0 * gestures) if gestures else 0.0
    if not level or len(rows) < 2:
        return math.nan
    diff = table[:, 0] - table[:, 2]
    residues = diff - diff.sum() / gestures * table[:, 1]
    return 2.8 * statistics.stdev(residues) / (math.sqrt(matches) * level * gestures / len(rows))


def control_detectable(rows: list[dict], attribute: str) -> float:
    """Même chose pour le contrôle en match : deux gardiens différents, `CONTROL_SEEDS` graines jouées dans les deux sens."""
    cells = [(c.get("oui", 0), c.get("gestes", 0)) for r in rows for c in (r["joué"][t][attribute] for t in ("home", "away"))]
    yes, gestures = (sum(c[k] for c in cells) for k in (0, 1))
    if not yes or len(cells) < 2:
        return math.nan
    residues = [c[0] - yes / gestures * c[1] for c in cells]
    return 2.8 * math.sqrt(2.0) * statistics.stdev(residues) / (math.sqrt(2.0 * CONTROL_SEEDS) * yes / len(cells))


def plan(rows: list[dict]) -> dict[str, dict]:
    """Droit de conclure à une absence, arrêté avant la série ; n'affiche aucun effet."""
    out = {}
    for a in MEASURES:
        seen = detectable(rows, a)
        out[a] = {"absence": bool(seen <= sf.ABSENCE), "détectable": seen, "gestes": float(replay_table(rows, a)[:, 1].sum()) / len(rows),
                  "détectable au contrôle": control_detectable(rows, a)}
    return out


def gate_report(rows: list[dict], alone: list[dict], chosen: dict[str, dict], more: list[dict] = ()) -> str:
    """Porte 3 : la règle E sur le rejeu ; Reflexes et One on Ones opposés seuls en match, rapportés sans verdict."""
    seeds = [{r["graine"] for r in part} for part in (rows, alone, more)]
    assert not (seeds[0] & seeds[1] or seeds[0] & seeds[2] or seeds[1] & seeds[2]), "graines communes entre rejeu, contrôle et extension"
    assert len(rows) == GATE_MATCHES and len(more) in (0, GATE_MATCHES), "série incomplète"
    checks, both = Counter(), [*rows, *more]
    for r in both:
        checks.update(r["contrôles"])
    assert checks["tirs"] == checks["tirs, même issue"] and checks["ballons libres"] == checks["ballons libres, même issue à 60"] \
        and checks["relances du match"] == checks["relances du match, même ballon"], "le rejeu à la vraie note ne redonne pas le match : arrêt"
    out = [f"{len(rows)} matchs rejoués, extension {len(more)}, {len(alone)} matchs un attribut à la fois ; même issue que le match partout"]
    for a, (sense, label, _) in MEASURES.items():
        found = gap(replay_table(rows, a))
        held = sf.gate(found, sense, a in SEEN, chosen[a]["absence"])
        out += [f"\n{a.upper()}", _line(label, found), f"  porte 3, règle E (une série) : {held}"]
        if more and held == sf.EXTEND:  # un attribut déjà tranché n'est pas rejugé sur l'extension
            found = gap(replay_table(both, a))
            out += [_line("deux séries, " + label, found), "  porte 3, règle E (deux séries réunies) : " + sf.gate(found, sense, a in SEEN, chosen[a]["absence"], None, True)]
        if a in ALONE:
            mine = [r for r in alone if r["mode"] == a]
            assert len(mine) == 2 * CONTROL_SEEDS, f"{a} : contrôle incomplet"
            out.append(_line("seul en match, sans verdict, " + CONTROLS[a][1], gap(control_table(mine, a, a))))
            faced = [[r["joué"][t][REFLEXES].get("gestes", 0) for r in mine for t in ("home", "away") if (t == r["haute"]) == top] for top in (True, False)]
            conceded = [[r["score"][t == "home"] for r in mine for t in ("home", "away") if (t == r["haute"]) == top] for top in (True, False)]
            out.append(f"  seul en match, témoins (jamais une cible) : tirs cadrés subis par match, {statistics.fmean(faced[0]):.2f} à 85, "
                       f"{statistics.fmean(faced[1]):.2f} à 60 ; buts encaissés {statistics.fmean(conceded[0]):.2f} et {statistics.fmean(conceded[1]):.2f}")
    return "\n".join(out)


def cause(result: str, law_gap: float, changed: int) -> str:
    """Table de la fiche. Le rejeu appelle la fonction du moteur : si aucun geste ne change, la note n'y est pas lue."""
    if result == sf.VISIBLE_:
        return "—"
    if result in (sf.OPEN, sf.DIRECT_OPEN):
        return "trop peu de gestes"
    if result == sf.INVERSE:
        return "inconnue : propriétaire"
    if abs(law_gap) < sf.VISIBLE:
        return "saturation"
    return "effet dilué" if changed else "mauvais branchement"


def _line(label: str, g: dict) -> str:
    return (f"  {label} : {g['haut']:.3f} à 85, {g['bas']:.3f} à 60, écart {g['écart']:+.1%} [{g['ic'][0]:+.1%} ; {g['ic'][1]:+.1%}], "
            f"{g['gestes']:.0f} gestes, {g['unités']} unités")


def report(rows: list[dict], control: list[dict], chosen: dict[str, dict], more: list[dict] = ()) -> str:
    seeds = [{r["graine"] for r in part} for part in (rows, control, more)]
    assert not (seeds[0] & seeds[1] or seeds[0] & seeds[2] or seeds[1] & seeds[2]), "graines communes entre rejeu, contrôle et extension"
    assert (len(rows), len(control)) == (MATCHES, 2 * CONTROL_SEEDS) and len(more) in (0, EXTENSION), "série incomplète"
    checks = Counter()
    for r in [*rows, *more]:
        checks.update(r["contrôles"])
    assert checks["tirs"] == checks["tirs, même issue"], "le rejeu à la vraie note ne redonne pas le match (tirs) : arrêt"
    assert checks["ballons libres"] == checks["ballons libres, même issue à 60"], "le rejeu à 60 ne redonne pas le match (sorties) : arrêt"
    assert checks["relances du match"] == checks["relances du match, même ballon"], "le rejeu à la vraie note ne redonne pas le match (relances) : arrêt"
    out = [f"{len(rows)} matchs rejoués, {len(control)} de contrôle, extension {len(more)}",
           f"rejeu à la vraie note : {checks['tirs']:.0f} tirs, {checks['relances du match']:.0f} relances et {checks['ballons libres']:.0f} ballons libres, même issue que le match partout ; "
           f"arrêts captés {checks['captés']:.0f}, attendus {checks['captés attendus']:.1f}"]
    found = {a: gap(replay_table(rows, a)) for a in MEASURES}
    kept, curves, asked = dict(zip(MEASURES, sp.holm([found[a]["p"] for a in MEASURES]))), laws(), False
    for a, (sense, label, _) in MEASURES.items():
        absence, side = chosen[a]["absence"], gap(control_table(control, a))
        # contrôle : jamais « absence », il n'est pas dimensionné pour cela
        back = sf.verdict(side, CONTROLS[a][0], False)
        direct = back if a in DIRECT else None
        first = sf.capped(sf.verdict(found[a], sense, absence), direct)
        fragile = not kept[a] and first not in (sf.TO_CONFIRM, sf.OPEN)
        second, extra = None, None
        if more:
            extra = gap(replay_table(more, a))
            second = sf.capped(sf.verdict(extra, sense, absence), direct)
        # l'indicateur direct vient du contrôle en match : une extension du rejeu ne le précise pas
        pending = first in (sf.TO_CONFIRM, sf.OPEN) or fragile
        result = first if not pending else sf.final(first, fragile, second)
        waiting = pending and second is None
        asked |= waiting
        low, high = curves[a][1](LOW), curves[a][1](HIGH)
        law_gap = sf.relative(high, low)
        changed = sum(r["rejeu"].get(a, {}).get("changés", 0) for r in rows)
        out += [f"\n{a.upper()} (absence démontrable : {'oui' if absence else 'non'})",
                _line(label, found[a]) + f" -> {first}" + (" (fragile)" if fragile else "")]
        if extra is not None:
            out.append(_line(label, extra) + f" -> {second} (extension, seule)")
        out.append(_line("contrôle en match, " + CONTROLS[a][1], side) + f" -> {back} ({'indicateur direct' if direct else 'sans vote'})")
        if a in STRIKE:
            out.append(_line("sans vote, erreur d'exécution seule (m)", gap(replay_table(rows, STRIKE[a]))))
            out.append(_line("sans vote, part due à la course du receveur (m)", gap(replay_table(rows, RUN[a]))))
            if a == THROWING:
                out.append(f"  lancers à portée de bras à 85 mais pas à 60 (au pied, Passing), série et extension : {checks['lancers hors de portée à 60']:.0f}")
        out.append(f"  issue changée par la note : {changed:.0f} gestes sur {found[a]['gestes']:.0f} ({changed / max(1.0, found[a]['gestes']):.1%})")
        out.append(f"  formule, {curves[a][0]} : {low:.3f} à 60, {high:.3f} à 85 ({law_gap:+.0%}) ; plate à partir de {sf.plateau(curves[a][1])}")
        # une tendance n'a pas de mauvais sens : son contrôle doit seulement aller du même côté que le rejeu
        against = back == sf.INVERSE or sense == 0 and back in (sf.VISIBLE_, sf.SMALL) and side["écart"] * found[a]["écart"] < 0.0
        out.append("  => " + ("SUSPENDU : le contrôle en match va en sens inverse, établi ; propriétaire" if against else
                              f"{result} ; cause : {'à lire après extension' if waiting else cause(result, law_gap, changed)}"))
    if asked:
        out.append(f"\nEXTENSION DEMANDÉE : {EXTENSION} matchs, une seule série pour tous les attributs")
    goals = [(r["score"][0], r["score"][1]) if r["haute"] == "home" else (r["score"][1], r["score"][0]) for r in control]
    out.append(f"\nTÉMOINS (jamais une cible) : buts marqués par l'équipe du gardien à 85, {statistics.fmean(g[0] for g in goals):.2f} ; "
               f"du gardien à 60, {statistics.fmean(g[1] for g in goals):.2f}")
    return "\n".join(out)


def throw_verdict(low: float, high: float) -> str:
    """Règle de DEC-279, écrite avant la série : intervalle de l'écart relatif des relances à la main gardées 5 s."""
    if high < 0.0:
        return THROW_INVERSE
    return THROW_LIFTED if low > THROW_FLOOR else THROW_OPEN  # une borne non calculable (nan) laisse la suspension


def throw_report(rows: list[dict]) -> str:
    table = control_table(rows, THROWING, "lancer")
    assert len(table) == THROW_SEEDS, "série incomplète"
    checks = Counter()
    for r in rows:
        checks.update(r["contrôles"])
    assert checks["relances du match"] == checks["relances du match, même ballon"], "la sonde ne redonne pas les relances du match : arrêt"
    kept = gap(table)

    def mean(values: list[float]) -> float:
        return statistics.fmean(values) if values else math.nan
    out = [f"{len(rows)} matchs, {len(table)} graines ({min(r['graine'] for r in rows)} à {max(r['graine'] for r in rows)}), seul Throwing change ; {checks['relances du match']:.0f} relances, même ballon que le match partout",
           _line(CONTROLS[THROWING][1], kept), f"  => {throw_verdict(*kept['ic'])}", "\nSans vote :"]
    for note in (HIGH, LOW):
        side = [f for r in rows for f in r["lancers"] if (f["équipe"] == r["haute"]) == (note == HIGH)]
        judged, near = [f for f in side if f["gardé"] is not None], [f["adversaire"] for f in side if f["adversaire"] is not None]
        goals = statistics.fmean(r["score"][(r["haute"] == "home") != (note == HIGH)] for r in rows)
        out.append(f"  à {note} : {len(side)} relances, {len(judged)} jugées, {sum(not f['gardé'] for f in judged)} perdues, "
                   f"{sum(not f['main'] for f in side)} jouées au pied ; partenaire à {mean([f['distance'] for f in side]):.1f} m, "
                   f"adversaire le plus proche de lui à {mean(near):.1f} m ; buts de l'équipe {goals:.2f}")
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


def _load(path: str | None) -> list[dict]:
    if path is None:
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f)["matchs"]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="action", required=True)
    _, replay, sizing, control, reading, throwing, throw_reading, single, gating = (
        sub.add_parser(n) for n in ("loi", "rejeu", "plan", "controle", "lire", "lancer", "lire-lancer", "seul", "lire-porte"))
    single.add_argument("--attribut", choices=ALONE, required=True)
    gating.add_argument("--plan", required=True)
    gating.add_argument("--rejeu", required=True)
    gating.add_argument("--seul", nargs="+", required=True)
    gating.add_argument("--extension")
    throw_reading.add_argument("fichier")
    sizing.add_argument("fichier")
    for p in (replay, control, throwing, single):
        p.add_argument("graines", type=int)
        p.add_argument("--debut", type=int, required=True)
        p.add_argument("--processus", type=int, default=1)
        p.add_argument("--minutes", type=float, default=28.8)
    for p in (replay, sizing, control, throwing, single):
        p.add_argument("--json", required=True)
    for name in ("--plan", "--rejeu", "--controle"):
        reading.add_argument(name, required=True)
    reading.add_argument("--extension")
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if args.action == "loi":
        for a, (label, law) in laws().items():
            print(f"{a} | {label} : {law(LOW):.3f} à 60, {law(HIGH):.3f} à 85 ({sf.relative(law(HIGH), law(LOW)):+.0%}) ; plate à partir de {sf.plateau(law)}")
    elif args.action == "plan":
        chosen = plan(_load(args.fichier))
        for a, c in chosen.items():
            print(f"{a} : {c['gestes']:.1f} gestes par match ; écart détectable à {MATCHES} matchs {c['détectable']:.1%} ; "
                  f"absence démontrable : {'oui' if c['absence'] else 'non'} ; contrôle en match, écart détectable {c['détectable au contrôle']:.1%}")
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(chosen, f, ensure_ascii=False, indent=1)
    elif args.action == "lire":
        with open(args.plan, encoding="utf-8") as f:
            print(report(_load(args.rejeu), _load(args.controle), json.load(f), _load(args.extension)))
    elif args.action == "lire-porte":
        with open(args.plan, encoding="utf-8") as f:
            print(gate_report(_load(args.rejeu), [r for path in args.seul for r in _load(path)], json.load(f), _load(args.extension)))
    elif args.action == "lire-lancer":
        print(throw_report(_load(args.fichier)))
    else:
        check_series(args.debut, args.graines)
        seeds = range(args.debut, args.debut + args.graines)
        _run([(i, "rejeu") for i in seeds] if args.action == "rejeu" else [(i, args.attribut if args.action == "seul" else args.action, side) for i in seeds for side in ("home", "away")],
             args.processus, args.json, args.minutes)


if __name__ == "__main__":
    main(sys.argv[1:])
