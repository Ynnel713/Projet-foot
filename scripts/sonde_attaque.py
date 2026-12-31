r"""Fidélité aux attributs entre 60 et 85, attaque et contact par rejeu (V2, ticket methode/ATT-02c1, DEC-328), moteur inchangé.

À chaque geste réel (tir du pied, centre, contrôle, dégagement de la tête, duel aérien, tacle subi, contact perdu), les fonctions
du moteur sont rappelées avec la note du joueur à 60 puis à 85 : même situation, mêmes tirages, remis en place ensuite ; le match
ne change pas. Le tir est rejoué par le moteur lui-même, de la frappe à la ligne, sans défenseur pour le contrer. Le rejeu ne
voit pas les choix : un contrôle en match, sans vote, oppose dix joueurs à 85 à dix joueurs à 60 sur un seul attribut. Taille :
lue à 5 cm de moins puis de plus, sans vote. Contrat, définitions et seuils : fiche du ticket ; aucun n'est une constante du moteur.

Usage :
  python -m scripts.sonde_attaque loi
  python -m scripts.sonde_attaque rejeu 108 --debut N --processus 4 --json r.json          (pilote ou série)
  python -m scripts.sonde_attaque plan pilote.json --json plan.json                        (n'affiche aucun effet)
  python -m scripts.sonde_attaque seul 36 --attribut Strength --debut N --processus 4 --json s.json
  python -m scripts.sonde_attaque lire --plan plan.json --rejeu r.json --seul s.json ... [--extension e.json]"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import copy
import glob
import json
import math
import os
import random
import statistics
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts import sonde_fidelite as sf
from scripts import sonde_gardien as sg
from scripts import sonde_profils as sp
from scripts.graines_validation import check_series
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from scripts.v2_indicators import HARD_BALL_MPS
from v2engine import duel, duel_aerien, flux, freinage, hauteur, match, portee, possession, shooting
from v2engine.flux import DUEL
from v2engine.geometry import Vec2, in_penalty_area
from v2engine.movement import PlayerState

HIGH, LOW = sf.HIGH, sf.LOW
FINISHING, LONG, CROSSING, TOUCH, TECHNIQUE = "Finishing", "Long Shots", "Crossing", "First Touch", "Technique"
HEADING, JUMP, STRENGTH, BALANCE, SIZE = "Heading", "Jumping Reach", "Strength", "Balance", "Taille"
MATCHES, EXTENSION, CONTROL_SEEDS = 108, 108, 36
SIZE_STEP_M = 0.05
AFTER_CONTACT_S = 1.0
BODY_M = 2.0 * portee.PLAYER_RADIUS_M  # largeur d'un joueur : il se retrouve un corps derrière (DEC-328, amendement)
BALANCE_FLOOR = 20.0  # cas de moins par match à 85 qu'à 60, un par joueur de champ : en dessous, « peu visible »
FLIGHT_TICKS = 100  # garde du rejeu d'un tir : 10 s, jamais atteintes
NARROW = "amplitude étroite"

# attribut -> (sens, mesure rejouée qui vote, indicateur direct sans lequel elle ne donne pas « visible »)
MEASURES = {
    FINISHING: (1, "tirs du pied dans la surface, sans les contres : part qui finit au but", "cadrés, dans la surface"),
    LONG: (1, "tirs du pied hors de la surface : part cadrée", None),
    CROSSING: (-1, "centres : écart entre la chute et le point voulu (m)", "centres à portée"),
    TOUCH: (-1, "contrôles ratés, part des contrôles tentés", None),
    TECHNIQUE: (1, "ballons reçus à 12 m/s ou plus : part des contrôles orientés", None),
    HEADING: (1, "dégagements de la tête : portée (m)", None),
    JUMP: (1, "duels aériens gagnés, part", None),
    STRENGTH: (-1, "tacles subis où il perd le ballon, part", None),
    BALANCE: (-1, "contacts perdus qui lui coûtent 0,6 m ou plus vers là où il court, une seconde après, part", None),
}
# lus sur les mêmes gestes, sans vote : (sens attendu, libellé) ; les indicateurs directs y sont
ASIDE = {
    "cadrés, dans la surface": (1, "tirs du pied dans la surface : part cadrée"),
    "centres à portée": (1, "centres qui retombent à 1 m ou moins du receveur visé, part"),
    "buts de loin": (1, "tirs du pied hors de la surface, sans les contres : part qui finit au but"),
    "contrôles orientés": (1, "First Touch : part des contrôles orientés, tous ballons"),
    "duels d'épaule": (1, "Strength : duels d'épaule gagnés, part"),
    "perte moyenne": (-1, "Balance : terrain perdu vers là où il court, une seconde après un contact perdu (m)"),
    "avance moyenne": (1, "Balance : avance vers là où il court dans cette seconde (m)"),
    "écart de position": (-1, "Balance : contacts où il finit à 0,6 m ou plus de sa course libre, part"),
    "contacts qui l'avancent": (0, "Balance : contacts qui l'avancent de 0,6 m ou plus, part"),
    "touches lâchées": (-1, "Balance : contacts du porteur où sa touche suivante lui échappe, part"),
    SIZE: (1, "Taille : duels aériens gagnés à taille réelle + 5 cm (« 85 ») et - 5 cm (« 60 »), part"),
}
SHOTS = {True: (FINISHING, FINISHING, "cadrés, dans la surface"), False: (LONG, "buts de loin", LONG)}  # note, but, cadré
CONTROLS = {
    FINISHING: (1, "tirs du pied dans la surface, sans les contres : part qui finit au but"),
    STRENGTH: (-1, "tacles subis où il perd le ballon, part"),
    BALANCE: (-1, "contacts perdus où il est 0,6 m ou plus en retard sur sa course libre, une seconde après, part"),
}
WITNESS = STRENGTH  # son effet connu sur le tacle doit se voir : sinon le forçage est suspect
SAME = (("tirs", "la même issue"), ("centres", "le même ballon"), ("contrôles", "le même résultat"), ("orientations", "le même résultat"),
        ("dégagements de la tête", "le même ballon"), ("duels aériens", "le même gagnant"), ("tacles", "la même issue"),
        ("duels d'épaule", "le même gagnant"), ("contacts perdus", "la même vitesse"),
        ("touches lâchées", "la même issue"))


# --- loi des formules -------------------------------------------------------------------------------------------------

def _man(**notes) -> PlayerState:
    return PlayerState(name="x", team="home", poste="BU", position=Vec2(93.0, 34.0), velocity=Vec2(0.0, 0.0), pace=60, acceleration=60,
                       stamina=60, home_target=Vec2(93.0, 34.0), height_m=1.83, attributes={k.replace("_", " "): v for k, v in notes.items()})


def laws() -> dict[str, tuple[str, object]]:
    """Grandeur que la formule du moteur règle avec chaque attribut, en fonction de la note."""
    goal, mate = Vec2(105.0, 34.0), _man()
    hard = Vec2(-15.0, 0.0)

    def far(note):
        man = _man(Long_Shots=note)
        man.position = Vec2(83.0, 34.0)
        return math.degrees(shooting.shot_error_sigma(man, goal, []))

    def clearance(note):
        speed, reach = possession.header_clearance_reach(_man(Heading=note), Vec2(1.0, 0.0), hard, 1.8)
        return reach
    return {
        FINISHING: ("écart d'angle du tir (degrés), à 12 m", lambda n: math.degrees(shooting.shot_error_sigma(_man(Finishing=n), goal, []))),
        LONG: ("écart d'angle du tir (degrés), à 22 m", far),
        CROSSING: ("écart-type en direction (degrés)", lambda n: math.degrees(
            possession.pass_error_sigmas(_man(Crossing=n), mate, [], cross=True)[0])),
        TOUCH: ("contrôle raté, ballon à 15 m/s", lambda n: 1.0 - possession.control_probability(_man(First_Touch=n), hard)),
        TECHNIQUE: ("contrôle orienté, ballon à 15 m/s, First Touch 60", lambda n: possession.oriented_control_probability(
            _man(Technique=n, First_Touch=60), hard)),
        HEADING: ("portée du dégagement (m), ballon à 15 m/s", clearance),
        JUMP: ("duel aérien gagné, même taille, adversaire à 60", lambda n: duel_aerien.win_probability(
            _man(Jumping_Reach=n), _man(Jumping_Reach=60))),
        STRENGTH: ("tacle perdu face à Tackling 65, avant l'angle", lambda n: duel.tackle_success_probability(
            _man(Tackling=65), _man(Strength=n))),
        BALANCE: ("part de sa vitesse perdue au contact", lambda n: duel.after_contact_speed_loss(_man(Balance=n))),
    }


# --- sonde ------------------------------------------------------------------------------------------------------------

class kept_draws:
    """Rejeu sans trace : tous les tirages du moteur, et `random`, reviennent où ils étaient."""

    def __enter__(self):
        self.states = [(rng, rng.getstate()) for rng in flux.STREAMS.values()]
        self.common = random.getstate()
        return self

    def rewind(self) -> None:
        for rng, state in self.states:
            rng.setstate(state)
        random.setstate(self.common)

    def __exit__(self, *exc) -> None:
        self.rewind()


def bare(ball):
    """Copie du ballon sans son journal, pour un rejeu."""
    log, ball.log = ball.log, None
    try:
        return copy.deepcopy(ball)
    finally:
        ball.log = log


def noted(player, attribute: str, note: int):
    return sp.with_ratings(player, {attribute: note})


def clearance_reach_m(launch: tuple[Vec2, float], z0: float) -> float:
    velocity, vz = launch
    return freinage.distance_after(velocity.length(), hauteur.time_to_ground(z0, vz), airborne=True)


class AttackProbe:
    """Rejeu des gestes des joueurs de champ, et les mêmes gestes tels que joués."""

    def __init__(self) -> None:
        self.now_s = 0.0
        self.replay: dict[str, Counter] = defaultdict(Counter)  # mesure -> bas, haut, gestes, changés
        self.played: dict[tuple[str, str], Counter] = defaultdict(Counter)  # (équipe, attribut) -> oui, gestes
        self.checks: Counter = Counter()
        self.wrong: list[tuple] = []  # gestes rejoués à la vraie note qui ne redonnent pas le match
        self.cases: list[tuple] = []
        self.shot: dict | None = None  # tir en vol suivi : prévu sans contre, et ce que le match en fait
        self.lost: dict[str, dict] = {}  # joueur -> contact perdu, avant son pas suivant
        self.touched_s: dict[str, float] = {}  # joueur -> son dernier contact perdu : un accrochage qui dure n'en fait qu'un
        self.runs: list[dict] = []  # contacts perdus suivis une seconde

    def judge(self, name: str, low: float, high: float, what=None) -> None:
        cell = self.replay[name]
        cell["bas"] += low
        cell["haut"] += high
        cell["gestes"] += 1
        cell["changés"] += low != high
        self.cases.append((round(self.now_s, 1), name, round(float(low), 3), round(float(high), 3), what))

    def play(self, team: str, attribute: str, value: float) -> None:
        self.played[(team, attribute)]["oui"] += value
        self.played[(team, attribute)]["gestes"] += 1

    def check(self, what: str, same: bool) -> None:
        self.checks[what] += 1
        self.checks[what + ", identiques"] += bool(same)
        if not same:
            self.wrong.append((round(self.now_s, 1), what))

    # --- enveloppes --------------------------------------------------------------------------------------------------
    def install(self):
        names = ("_execute", "pass_launch", "attempt_control", "orients_control", "header_clearance_launch", "resolve_aerial_duel",
                 "resolve_tackle", "resolve_shoulder_duel", "_unsettle", "step")
        real = self.real = {k: getattr(match, k) for k in names}

        def twice(function, player, attribute, *args, **kwargs):
            """La fonction à la vraie note, à 60 et à 85, sur les mêmes tirages ; puis les tirages reviennent."""
            with kept_draws() as draws:
                out = []
                for man in (player, noted(player, attribute, LOW), noted(player, attribute, HIGH)):
                    draws.rewind()
                    out.append(function(man, *args, **kwargs))
            return out

        def execute(ball, holder, action, players, rivals, goal, keeper, now_s, set_piece, fouls, shots, lost, memory=None, header=None):
            foot = action.kind == "shot" and not lost and not holder.with_head and holder.poste != "GK"
            planned = self._shot(ball, holder, action, players, rivals, goal, keeper, now_s, set_piece) if foot else None
            result = real["_execute"](ball, holder, action, players, rivals, goal, keeper, now_s, set_piece, fouls, shots, lost, memory, header)
            if planned is not None:
                flight = ball.shot_flight
                planned["cadré joué"] = flight is not None and flight.on_target
                planned["vol"], planned["rang"] = flight, None if flight is None else flight.rank
                self.shot = planned
                self._follow_shot(ball, None)
            return result

        def pass_launch(passer, target, opponents=(), backheel=False, one_touch=False, lofted=False, cross=False, **kwargs):
            args = (target, opponents, backheel, one_touch, lofted, cross)
            replayed = twice(real["pass_launch"], passer, CROSSING, *args, **kwargs) if cross and passer.poste != "GK" else None
            result = real["pass_launch"](passer, *args, **kwargs)
            if replayed is not None:
                self.check("centres", replayed[0] == result)
                self._cross(passer, target, replayed[1:])
            return result

        def attempt_control(player, velocity=Vec2(0.0, 0.0), opponents=()):
            replayed = twice(real["attempt_control"], player, TOUCH, velocity, opponents) if player.poste != "GK" else None
            result = real["attempt_control"](player, velocity, opponents)
            if replayed is not None:
                self.check("contrôles", replayed[0] == result)
                self.judge(TOUCH, *(not held for held in replayed[1:]), player.name)
            return result

        def orients_control(player, velocity=Vec2(0.0, 0.0)):
            field = player.poste != "GK"
            touch = twice(real["orients_control"], player, TOUCH, velocity) if field else None
            hard = twice(real["orients_control"], player, TECHNIQUE, velocity) if field and velocity.length() >= HARD_BALL_MPS else None
            result = real["orients_control"](player, velocity)
            if field:
                self.check("orientations", touch[0] == result)
                self.judge("contrôles orientés", *touch[1:], player.name)
            if hard is not None:
                self.judge(TECHNIQUE, *hard[1:], player.name)
            return result

        def header_clearance_launch(player, direction, incoming, z0, opponents):
            replayed = twice(real["header_clearance_launch"], player, HEADING, direction, incoming, z0, opponents)
            result = real["header_clearance_launch"](player, direction, incoming, z0, opponents)
            self.check("dégagements de la tête", replayed[0] == result)
            if player.poste != "GK":
                self.judge(HEADING, *(clearance_reach_m(launch, z0) for launch in replayed[1:]), player.name)
            return result

        def resolve_aerial_duel(a, b, timing_a=0.0, timing_b=0.0):
            before = DUEL.getstate()
            result = real["resolve_aerial_duel"](a, b, timing_a, timing_b)
            after = DUEL.getstate()

            def wins(first, second, team) -> bool:
                DUEL.setstate(before)
                return real["resolve_aerial_duel"](first, second, timing_a, timing_b).winner.team == team
            self.check("duels aériens", wins(a, b, a.team) == (result.winner.team == a.team))
            for man in (a, b):
                if man.poste == "GK":
                    continue
                here = portee.player_height_m(man)
                for name, pair in ((JUMP, [noted(man, JUMP, n) for n in (LOW, HIGH)]),
                                   (SIZE, [replace(man, height_m=here + d) for d in (-SIZE_STEP_M, SIZE_STEP_M)])):
                    self.judge(name, *(wins(m, b, man.team) if man is a else wins(a, m, man.team) for m in pair), man.name)
            DUEL.setstate(after)
            return result

        def resolve_tackle(tackler, holder, **kwargs):
            replayed = twice(lambda man: real["resolve_tackle"](tackler, man, **kwargs), holder, STRENGTH)
            result = real["resolve_tackle"](tackler, holder, **kwargs)
            self.check("tacles", replayed[0] == result)
            if holder.poste != "GK":
                self.judge(STRENGTH, *(r.won for r in replayed[1:]), holder.name)
                self.play(holder.team, STRENGTH, result.won)
            return result

        def resolve_shoulder_duel(a, b):
            for man in (a, b):
                if man.poste != "GK":
                    pair = twice(lambda m, man=man: real["resolve_shoulder_duel"](*((m, b) if man is a else (a, m))).winner.team == man.team,
                                 man, STRENGTH)
                    self.judge("duels d'épaule", *pair[1:], man.name)
            same = twice(lambda m: real["resolve_shoulder_duel"](m, b).winner.team, a, STRENGTH)[0]
            result = real["resolve_shoulder_duel"](a, b)
            self.check("duels d'épaule", same == result.winner.team)
            return result

        def unsettle(player, ball, now_s):
            before, draws, until = player.velocity, DUEL.getstate(), now_s + match.OFF_BALANCE_S
            escaped = ball.loose_touch.get(player.name) == until  # déjà lâchée à un autre choc du même pas
            real["_unsettle"](player, ball, now_s)
            if player.poste == "GK":
                return
            if ball.holder == player.name:
                after = DUEL.getstate()
                DUEL.setstate(draws)
                draw = DUEL.random()
                DUEL.setstate(after)
                self.check("touches lâchées", (escaped or draw < duel.loose_touch_probability(player)) == (ball.loose_touch.get(player.name) == until))
                self.judge("touches lâchées", *(draw < duel.loose_touch_probability(noted(player, BALANCE, n)) for n in (LOW, HIGH)), player.name)
            self.check("contacts perdus", before * (1.0 - duel.after_contact_speed_loss(player)) == player.velocity)
            fresh = now_s - self.touched_s.get(player.name, -math.inf) > AFTER_CONTACT_S
            self.touched_s[player.name] = now_s
            if fresh or player.name in self.lost:  # le premier contact de l'accrochage, tous ses chocs du même pas compris
                pending = self.lost.setdefault(player.name, {"avant": before, "fois": 0, "équipe": player.team})
                pending["fois"] += 1
                pending["après"] = player.velocity

        def step(state, dt, *args, **kwargs):
            pending = self.lost.pop(state.name, None)
            if pending is not None:
                if state.velocity == pending["après"]:  # rien ne l'a relancé ni arrêté entre le contact et son pas
                    self._contact(state, dt, args, kwargs, pending)
                else:
                    self.checks["contacts perdus sans suite"] += 1
            return real["step"](state, dt, *args, **kwargs)
        for name, wrapped in zip(names, (execute, pass_launch, attempt_control, orients_control, header_clearance_launch, resolve_aerial_duel,
                                         resolve_tackle, resolve_shoulder_duel, unsettle, step), strict=True):
            setattr(match, name, wrapped)

        def restore() -> None:
            for name, original in real.items():
                setattr(match, name, original)
        return restore

    # --- tir -----------------------------------------------------------------------------------------------------------
    def _shot(self, ball, holder, action, players, rivals, goal, keeper, now_s, set_piece) -> dict:
        """Même tir à la vraie note, à 60 et à 85, joué par le moteur de la frappe à la ligne, personne pour le contrer."""
        box = in_penalty_area(holder.team, holder.position)
        attribute, scored, framed = SHOTS[box]
        found = []
        with kept_draws() as draws:
            for man in (holder, noted(holder, attribute, LOW), noted(holder, attribute, HIGH)):
                draws.rewind()
                copies = {p.name: replace(man if p.name == holder.name else p) for p in players}
                men, own = list(copies.values()), copies[holder.name]
                one, shots = bare(ball), []
                self.real["_execute"](one, own, action, men, [copies[p.name] for p in rivals], goal,
                                      None if keeper is None else copies[keeper.name], now_s, set_piece, None, shots, False)
                on_target = one.shot_flight is not None and one.shot_flight.on_target
                goal_by = None
                if one.shot_flight is not None:
                    one.shot_flight.tried = {p.name for p in men if p.poste != "GK"}
                    for tick in range(1, FLIGHT_TICKS + 1):
                        goal_by = match._step_ball(one, match.TICK_SECONDS, men, now_s + tick * match.TICK_SECONDS, shots=shots)
                        if one.shot_flight is None:
                            break
                    else:
                        raise RuntimeError("tir rejoué sans fin")
                found.append((goal_by == holder.team, on_target))
        self.judge(scored, found[1][0], found[2][0], holder.name)
        self.judge(framed, found[1][1], found[2][1], holder.name)
        self.play(holder.team, attribute, found[0][0] if box else found[0][1])
        return {"but": found[0][0], "cadré": found[0][1], "équipe": holder.team}

    def _follow_shot(self, ball, scoring_team) -> None:
        """Le rejeu à la vraie note donne-t-il ce que le match a joué ? Un tir contré n'a que son cadre à comparer."""
        shot = self.shot
        if shot is None:
            return
        if shot["vol"] is not None and ball.shot_flight is shot["vol"] and scoring_team is None:
            return
        self.shot = None
        event = self.trace.shots[shot["rang"]] if shot["vol"] is not None else None
        blocked = event is not None and event.block_x is not None  # `match._blocked` ; contré puis entré : issue « but » (L205)
        self.checks["tirs contrés"] += blocked
        self.check("tirs", shot["cadré"] == shot["cadré joué"] and (blocked or shot["but"] == (scoring_team == shot["équipe"])))

    # --- centre --------------------------------------------------------------------------------------------------------
    def _cross(self, passer, target, launches) -> None:
        gaps, near = [], []
        distance = passer.position.distance_to(target.position)
        for note, (velocity, aim) in zip((LOW, HIGH), launches, strict=True):
            end, travel = sg.arrives(passer.position, aim, velocity, True)
            wanted = target.position + target.velocity * (possession.pass_travel_s(distance) * possession.dosage_quality(
                noted(passer, CROSSING, note), True))
            gaps.append(end.distance_to(wanted))
            near.append(end.distance_to(target.position + target.velocity * travel) <= match.RECEIVER_REACH_M)
        self.judge(CROSSING, *gaps, target.name)
        self.judge("centres à portée", *near, target.name)

    # --- contact perdu -------------------------------------------------------------------------------------------------
    def _contact(self, state, dt, args, kwargs, pending) -> None:
        """Sa course de la seconde suivante, même but et même allure, sans le contact puis avec, à 60 et à 85."""
        target, start = args[0], state.position
        ticks = round(AFTER_CONTACT_S / dt)

        def run(share: float) -> Vec2:
            man = replace(state, velocity=pending["avant"] * share)
            for _ in range(ticks):
                man = self.real["step"](man, dt, *args, **kwargs)
            return man.position

        def ahead(end: Vec2) -> float:
            return start.distance_to(target) - end.distance_to(target)
        free = run(1.0)
        ends = [run((1.0 - duel.after_contact_speed_loss(noted(state, BALANCE, n))) ** pending["fois"]) for n in (LOW, HIGH)]
        lost = [ahead(free) - ahead(end) for end in ends]
        self.judge(BALANCE, *(m >= BODY_M for m in lost), (state.name, *(round(m, 2) for m in lost), round(pending["avant"].length(), 1), pending["fois"]))
        self.judge("perte moyenne", *lost, state.name)
        self.judge("avance moyenne", *(ahead(end) for end in ends), state.name)
        self.judge("écart de position", *(end.distance_to(free) >= BODY_M for end in ends), state.name)
        self.judge("contacts qui l'avancent", *(m <= -BODY_M for m in lost), state.name)
        self.runs.append({"nom": state.name, "équipe": pending["équipe"], "libre": free.distance_to(target), "vers": target,
                          "fin": self.now_s + AFTER_CONTACT_S})

    # --- observateur ---------------------------------------------------------------------------------------------------
    trace = None
    ball = None

    def __call__(self, now_s: float, players, ball, scoring_team) -> None:
        self.now_s = now_s
        if self.ball is not None and ball is not self.ball:  # mi-temps : ballon neuf, joueurs replacés, l'action en cours s'arrête
            self.checks["tirs coupés par la pause"] += self.shot is not None
            self.shot, self.runs = None, []
            self.lost.clear()
        self.ball = ball
        self._follow_shot(ball, scoring_team)
        due = [r for r in self.runs if now_s >= r["fin"] - 1e-9]
        if due:
            at = {p.name: p.position for p in players}
            for run in due:
                self.play(run["équipe"], BALANCE, at[run["nom"]].distance_to(run["vers"]) - run["libre"] >= BODY_M)
            self.runs = [r for r in self.runs if r not in due]


# --- match ------------------------------------------------------------------------------------------------------------

def play(i: int, mode: str = "rejeu", high: str | None = None, duration_minutes: float = 28.8, probe: bool = True, keep_cases: bool = False) -> dict:
    """`rejeu` : vraies notes ; un nom de `CONTROLS` : les dix joueurs de champ de `high` à 85 sur ce seul attribut, les dix autres à 60."""
    clubs, collector = load_clubs(CLUBS_PATH, "Ligue 1"), AttackProbe()
    assert mode == "rejeu" and high is None or mode in CONTROLS and high in ("home", "away")
    restore = collector.install() if probe else (lambda: None)
    real_build = match._build_players
    match._build_players = sf.force_wrap(real_build, None if mode == "rejeu" else mode, high)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = (clubs[k] for k in sf.fixture(i))
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=collector if probe else None,
                                     on_start=lambda t: setattr(collector, "trace", t))
    finally:
        match._build_players = real_build
        restore()
    out = {"graine": i, "mode": mode, "haute": high, "affiche": f"{home.name} - {away.name}",
           "score": [trace.home_goals, trace.away_goals], "empreinte": fingerprint(trace)}
    if probe:
        out["rejeu"] = {a: dict(c) for a, c in collector.replay.items()}
        out["joué"] = {t: {a: dict(collector.played[(t, a)]) for a in CONTROLS} for t in ("home", "away")}
        out["contrôles"], out["écarts"] = dict(collector.checks), collector.wrong
        if keep_cases:
            out["cas"] = collector.cases
    return out


def _play(job, duration_minutes: float) -> dict:
    return play(*job, duration_minutes=duration_minutes)


# --- lecture ----------------------------------------------------------------------------------------------------------

def plan(rows: list[dict]) -> dict[str, dict]:
    """Droit de conclure à une absence, arrêté avant la série ; n'affiche aucun effet."""
    checked(rows)
    out = {}
    for a, (_, _, direct) in MEASURES.items():
        seen = sg.detectable(rows, a, MATCHES)
        side = None if direct is None else sg.detectable(rows, direct, MATCHES)
        out[a] = {"absence": bool(seen <= sf.ABSENCE), "détectable": seen, "gestes": float(sg.replay_table(rows, a)[:, 1].sum()) / len(rows),
                  "absence directe": side is not None and bool(side <= sf.ABSENCE), "détectable direct": side}
    return out


def cause(result: str, law, changed: float, direct: str | None = None) -> str:
    """Première ligne vraie de la table de la fiche ; une adresse pour le lot correcteur, pas un diagnostic."""
    if sf.INVERSE in (result, direct):  # avant toute autre cause
        return "inconnue : propriétaire"
    if result == sf.VISIBLE_:
        return "—"
    if result in (sf.OPEN, sf.DIRECT_OPEN):
        return "trop peu de gestes"
    if abs(sf.relative(law(HIGH), law(LOW))) < sf.VISIBLE:
        return "saturation" if sf.plateau(law) <= HIGH else NARROW
    return "effet dilué" if changed else "mauvais branchement"


def checked(rows: list[dict]) -> Counter:
    """Le rejeu à la vraie note redonne-t-il le match, geste par geste ? Sinon, arrêt."""
    checks: Counter = Counter()
    for r in rows:
        checks.update(r["contrôles"])
    for what, _ in SAME:
        assert checks[what] == checks[what + ", identiques"], f"le rejeu à la vraie note ne redonne pas le match ({what}) : arrêt"
    return checks


def fewer(rows: list[dict]) -> float:
    """Contacts perdus par match qui lui coûtent une largeur de corps à 60 et plus à 85."""
    return sum(_spared(rows)) / len(rows)


def _spared(rows: list[dict]) -> list[float]:
    return [r["rejeu"][BALANCE]["bas"] - r["rejeu"][BALANCE]["haut"] for r in rows]


def fewer_line(rows: list[dict]) -> str:
    """`fewer` et son intervalle à 95 %, match par match : le verdict de Balance tient à son plancher."""
    half = 1.96 * statistics.stdev(_spared(rows)) / math.sqrt(len(rows))
    return f"{fewer(rows):.1f} [{fewer(rows) - half:.1f} ; {fewer(rows) + half:.1f}]"


def report(rows: list[dict], control: list[dict], chosen: dict[str, dict], more: list[dict] = ()) -> str:
    seeds = [{r["graine"] for r in part} for part in (rows, control, more)]
    assert not (seeds[0] & seeds[1] or seeds[0] & seeds[2] or seeds[1] & seeds[2]), "graines communes entre rejeu, contrôle et extension"
    assert len(rows) == MATCHES and len(more) in (0, EXTENSION), "série incomplète"
    assert Counter(r["mode"] for r in control) == {a: 2 * CONTROL_SEEDS for a in CONTROLS}, "contrôle incomplet"
    checks = checked([*rows, *control, *more])
    out = [f"{len(rows)} matchs rejoués, {len(control)} de contrôle, extension {len(more)}", "rejeu à la vraie note, même résultat que le match partout : "
           + ", ".join(f"{checks[what]} {what}" for what, _ in SAME) + f" ; dont {checks['tirs contrés']} tirs contrés, jugés sur leur seul cadre",
           f"contacts perdus sans course à rejouer (relancé ou arrêté avant son pas) : {checks['contacts perdus sans suite']}"]
    found = {a: sg.gap(sg.replay_table(rows, a)) for a in MEASURES}
    kept, curves, asked = dict(zip(MEASURES, sp.holm([found[a]["p"] for a in MEASURES]))), laws(), []
    for a, (sense, label, direct) in MEASURES.items():
        def judged(part, a=a, sense=sense, direct=direct):
            main = sf.verdict(sg.gap(sg.replay_table(part, a)), sense, chosen[a]["absence"])
            if a == BALANCE and main == sf.VISIBLE_ and fewer(part) < BALANCE_FLOOR:
                main = sf.SMALL
            side = None if direct is None else sf.verdict(sg.gap(sg.replay_table(part, direct)), ASIDE[direct][0], chosen[a]["absence directe"])
            return sf.capped(main, side)
        first = judged(rows)
        fragile = not kept[a] and first not in (sf.TO_CONFIRM, sf.OPEN)
        second = judged(more) if more else None
        result = sf.final(first, fragile, second)
        waiting = sf.needs_extension(first, fragile) and second is None
        asked += [a] * waiting
        low, high = curves[a][1](LOW), curves[a][1](HIGH)
        changed = sum(r["rejeu"].get(a, {}).get("changés", 0) for r in rows)
        out += [f"\n{a.upper()} (absence démontrable : {'oui' if chosen[a]['absence'] else 'non'})",
                sg._line(label, found[a]) + f" -> {first}" + (" (fragile)" if fragile else "")]
        if more:
            out.append(sg._line("extension, seule, " + label, sg.gap(sg.replay_table(more, a))) + f" -> {second}")
        aside = []
        if direct:
            for prefix, part in (("indicateur direct, ", rows), ("indicateur direct, extension, ", more)):
                if part:
                    side = sg.gap(sg.replay_table(part, direct))
                    aside.append(sf.verdict(side, ASIDE[direct][0], chosen[a]["absence directe"]))
                    out.append(sg._line(prefix + ASIDE[direct][1], side) + f" -> {aside[-1]}")
        out.append(f"  gestes changés par la note : {changed:.0f} sur {found[a]['gestes']:.0f}")
        out.append(f"  formule, {curves[a][0]} : {low:.3f} à 60, {high:.3f} à 85 ({sf.relative(high, low):+.0%}) ; plate à partir de {sf.plateau(curves[a][1])}")
        if a == BALANCE:
            everyone = [*rows, *more]
            back, gone = (sum(r["rejeu"][k]["bas"] for r in everyone) / len(everyone) for k in (BALANCE, "contacts qui l'avancent"))
            out.append(f"  {found[a]['gestes'] / len(rows):.0f} contacts perdus par match ; cas de moins par match à 85 : {fewer_line(rows)}"
                       + (f", extension {fewer_line(more)}" if more else "") + f" (plancher {BALANCE_FLOOR:.0f}, sinon peu visible)")
            if gone >= back:
                out.append(f"  ARRÊT : à 60, le contact l'avance ({gone:.1f} fois par match) au moins aussi souvent qu'il le retarde ({back:.1f}) ; propriétaire")
        against = False
        if a in CONTROLS:
            side = sg.gap(sg.control_table([r for r in control if r["mode"] == a], a, a))
            back = sf.verdict(side, CONTROLS[a][0], False)  # jamais « absence » : il n'est pas dimensionné pour cela
            against = back == sf.INVERSE
            out.append(sg._line("contrôle en match, seul, " + CONTROLS[a][1], side) + f" -> {back} (sans vote)")
        out.append("  => " + ("SUSPENDU : le contrôle en match va en sens inverse, établi ; propriétaire" if against else
                              f"{result} ; cause : {'à lire après extension' if waiting else cause(result, curves[a][1], changed, sf.INVERSE if sf.INVERSE in aside else None)}"))
        if a == WITNESS and result != sf.VISIBLE_:
            out.append("  TÉMOIN NON VISIBLE : forçage suspect, arrêt, aucun verdict")
    out.append("\nSANS VOTE")
    out += [sg._line(ASIDE[k][1], sg.gap(sg.replay_table([*rows, *more], k))) for k in ASIDE if k not in {d for _, _, d in MEASURES.values()}]
    out.append("\nTÉMOINS (jamais une cible) : buts par match de l'équipe à 85 puis à 60")
    for a in CONTROLS:
        goals = [r["score"] if r["haute"] == "home" else r["score"][::-1] for r in control if r["mode"] == a]
        out.append(f"  {a} : {sum(g[0] for g in goals) / len(goals):.2f} et {sum(g[1] for g in goals) / len(goals):.2f}")
    if asked:
        out.append(f"\nEXTENSION DEMANDÉE ({', '.join(asked)}) : {EXTENSION} matchs, une seule série pour tous")
    return "\n".join(out)


def _run(work: list[tuple], workers: int, path: str, minutes: float) -> None:
    started = time.perf_counter()
    with ProcessPoolExecutor(max(1, min(workers, len(work)))) as pool:
        rows = list(pool.map(_play, work, [minutes] * len(work)))
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"matchs": rows}, f, ensure_ascii=False)
    wrong = [(r["graine"], *w) for r in rows for w in r["écarts"]]  # écrits et rendus : `plan` et `lire` refusent la série
    if wrong:
        print(f"ARRÊT : {len(wrong)} gestes rejoués à la vraie note diffèrent du match (graine, instant, geste) : {wrong[:5]}")
    print(f"{len(work)} matchs, {(time.perf_counter() - started) / 60.0:.1f} min", flush=True)


def _load(paths) -> list[dict]:
    """Les matchs de plusieurs relevés ; un dossier vaut tous ses fichiers."""
    rows = []
    for path in [f for p in paths or () for f in (sorted(glob.glob(os.path.join(p, "*.json"))) if os.path.isdir(p) else [p])]:
        with open(path, encoding="utf-8") as f:
            rows += json.load(f)["matchs"]
    return rows


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="action", required=True)
    _, replay, alone, sizing, reading, joining = (sub.add_parser(n) for n in ("loi", "rejeu", "seul", "plan", "lire", "reunir"))
    alone.add_argument("--attribut", choices=CONTROLS, required=True)
    for p in (replay, alone):
        p.add_argument("graines", type=int)
        p.add_argument("--debut", type=int, required=True)
        p.add_argument("--processus", type=int, default=1)
        p.add_argument("--minutes", type=float, default=28.8)
        p.add_argument("--json", required=True)
    for p in (sizing, joining):
        p.add_argument("fichiers", nargs="+")
        p.add_argument("--json", required=True)
    reading.add_argument("--plan", required=True)
    reading.add_argument("--rejeu", nargs="+", required=True)
    reading.add_argument("--seul", nargs="+", required=True)
    reading.add_argument("--extension", nargs="+")
    args = parser.parse_args(argv)
    if args.action == "loi":
        for a, (label, law) in laws().items():
            print(f"{a:14} {label} : {law(LOW):.3f} à 60, {law(HIGH):.3f} à 85 ({sf.relative(law(HIGH), law(LOW)):+.0%}) ; plate à partir de {sf.plateau(law)}")
    elif args.action in ("rejeu", "seul"):
        check_series(args.debut, args.graines)
        seeds = range(args.debut, args.debut + args.graines)
        _run([(i, "rejeu", None) for i in seeds] if args.action == "rejeu" else [(i, args.attribut, t) for i in seeds for t in ("home", "away")],
             args.processus, args.json, args.minutes)
    elif args.action == "reunir":
        rows = sorted(_load(args.fichiers), key=lambda r: (r["mode"], r["graine"], r["haute"] or ""))
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"matchs": rows}, f, ensure_ascii=False)
        print(f"{len(rows)} matchs réunis")
    elif args.action == "plan":
        chosen = plan(_load(args.fichiers))
        for a, c in chosen.items():
            side = "" if c["détectable direct"] is None else f" ; indicateur direct {c['détectable direct']:.1%}, absence démontrable : {'oui' if c['absence directe'] else 'non'}"
            print(f"{a:14} {c['gestes']:7.1f} gestes par match, écart détectable {c['détectable']:.1%} à {MATCHES} matchs, "
                  f"absence démontrable : {'oui' if c['absence'] else 'non'}{side}")
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(chosen, f, ensure_ascii=False, indent=1)
    else:
        with open(args.plan, encoding="utf-8") as f:
            chosen = json.load(f)
        print(report(_load(args.rejeu), _load(args.seul), chosen, _load(args.extension)))


if __name__ == "__main__":
    main()
