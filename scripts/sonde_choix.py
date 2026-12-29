r"""Fidélité aux attributs entre 60 et 85, attaque et physique en match (V2, ticket methode/ATT-02c2, DEC-328), moteur inchangé.

Un attribut à la fois : les dix joueurs de champ d'une équipe à 85, les dix de l'autre à 60, même match ; l'affiche est rejouée
rôles inversés, même graine (outils de `scripts.sonde_fidelite`). Onze attributs de choix, de course et d'endurance, que le rejeu
d'un geste (`scripts.sonde_attaque`) ne voit pas. Contrat, définitions et seuils : fiche du ticket ; aucun n'est une constante du
moteur. Lecture seule, sans tirage.

Usage :
  python -m scripts.sonde_choix loi
  python -m scripts.sonde_choix pilote 36 --debut N --processus 4 --json p.json
  python -m scripts.sonde_choix plan p.json --json plan.json                              (n'affiche aucun effet)
  python -m scripts.sonde_choix jouer 54 --attribut Pace --debut N --processus 4 --json s.json
  python -m scripts.sonde_choix lire --plan plan.json s1.json ... [--extension e.json ...]"""

from __future__ import annotations

import scripts.processus  # noqa: F401  (en premier : un seul fil de calcul numérique, ticket v2-realisme/L159)

import argparse
import glob
import json
import math
import os
import random
import statistics
import time
from collections import Counter, deque
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from ligue1sim.clubs import load_clubs
from ligue1sim.season import CLUBS_PATH
from scripts import sonde_fidelite as sf
from scripts import sonde_gardien as sg
from scripts import sonde_profils as sp
from scripts.diagnostic_entonnoir import FunnelProbe, outcomes
from scripts.graines_validation import check_series
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint
from scripts.sonde_attaque import NARROW
from scripts.v2_indicators import SPRINT_MPS
from v2engine import decision, duel, match, movement, off_ball, possession
from v2engine.cerveau import APPEL, BALLON_LIBRE
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2

HIGH, LOW = sf.HIGH, sf.LOW
SIZES = (36, 54, 108)
SERIES_MAX, EXTENSION_MAX = 1476, 600  # matchs, hors pilote
CLOSE_M = sp.CLOSE_M  # 3 m : pressé, ou seul s'il n'y a personne
KEY_GAIN_M = 15.0  # passe qui gagne du terrain vers le but (`decision._KEY_PASS_GAIN_M`, vérifié par un test)
EVEN_M = 2.0  # course disputée : les deux chasseurs partent à moins de 2 m d'écart du point où le ballon est pris
AT_BALL_M = 1.0  # arrivé au ballon
SHORT_M, LONG_M = 3.0, 10.0  # course courte : 3 à 10 m ; longue : 10 m ou plus
TURN_DEG, TURN_OVER_S, TURN_MPS, AFTER_TURN_S = 60.0, 0.5, 2.0, 1.0  # changement de direction du porteur, et l'instant de lecture
QUARTER_MIN = 15  # premier et dernier quarts d'heure joués, temps additionnel compris

# mesure -> (numérateur, dénominateur, facteur, libellé)
METRICS = {
    "passes perdues": ("passes perdues", "passes", 1.0, "passes qui n'arrivent pas à un coéquipier, part"),
    "gestes": ("gestes réussis", "gestes", 1.0, "contournements et crochets réussis face à un joueur de champ, part"),
    "risque": ("décisions risquées", "décisions", 1.0, "décisions du porteur jouées risquées, part"),
    "écart": ("écart", "choix", 1.0, "écart au meilleur choix, en part de sa valeur"),
    "perdu": ("perdues 5 s", "décisions", 1.0, "ballon perdu par l'équipe dans les 5 s après sa décision, part"),
    "passe longue": ("passes qui avancent", "passes", 1.0, "passes reçues qui gagnent 15 m ou plus vers le but, part"),
    "seul": ("reçoit seul", "réceptions hautes", 1.0, "réceptions en camp adverse sans adversaire à moins de 3 m, part"),
    "pressé": ("pressé perdu", "pressé", 1.0, "ballon perdu dans les 5 s, conduites pressées à 3 m, part"),
    "course longue": ("longues gagnées", "longues", 1.0, "courses au ballon disputées de 10 m ou plus gagnées, part"),
    "course courte": ("courtes gagnées", "courtes", 1.0, "courses au ballon disputées de 3 à 10 m gagnées, part"),
    "décroché": ("écart au porteur", "changements", 1.0, "distance au porteur, 1 s après son changement de direction (m)"),
    "sprint gardé": ("sprint fin", "sprint début", 1.0, "mètres à plus de 25 km/h, dernier quart d'heure rapporté au premier"),
    # compteurs, sans vote : l'attribut agit-il bien là où la formule le met ?
    "direction": ("erreur de direction", "passes lancées", 1.0, "écart-type de direction des passes jouées (degrés)"),
    "direction pressée": ("erreur pressée", "passes pressées", 1.0, "écart-type de direction des passes jouées, pressé (degrés)"),
    "chance du geste": ("chance du geste", "gestes", 1.0, "chance de réussir le geste, lue au moment où il le tente"),
    "talonnades": ("talonnades", "passes lancées", 100.0, "talonnades, pour 100 passes"),
    "vus": ("coéquipiers vus", "regards", 1.0, "coéquipiers envisagés par décision"),
    "appels": ("en appel", "ballon à l'équipe", 1.0, "joueurs en appel, en moyenne quand l'équipe a le ballon"),
    "réserve": ("réserve", "joueurs à la fin", 1.0, "réserve d'énergie en fin de match, part"),
    # contrôle négatif : lu à la décision même ; la suite de l'action, elle, peut redevenir pressée
    "sans pression": ("écart sans pression", "choix sans pression", 1.0, "écart au meilleur choix, aucun adversaire à 5 m"),
    "ballon pris": ("virages pris", "virages", 1.0, "changements de direction où sa défense prend le ballon dans la seconde, part"),
    "gestes tentés": ("gestes", "décisions", 100.0, "gestes du duel tentés, pour 100 décisions"),
    "premier, longue": ("longues premier", "longues", 1.0, "mêmes courses de 10 m ou plus : arrivé le premier à 1 m du ballon, part"),
    "premier, courte": ("courtes premier", "courtes", 1.0, "mêmes courses de 3 à 10 m : arrivé le premier à 1 m du ballon, part"),
    "battu, longue": ("longues battu", "longues premier", 1.0, "arrivé le premier au ballon dans une course de 10 m ou plus, l'autre le prend, part"),
    "battu, courte": ("courtes battu", "courtes premier", 1.0, "arrivé le premier au ballon dans une course de 3 à 10 m, l'autre le prend, part"),
}
# attribut -> (mesure qui vote, sens ; 0 : tendance), indicateur direct, compteur
MEASURES = {
    "Passing": ("passes perdues", -1, None, "direction"), "Dribbling": ("gestes", 1, None, "chance du geste"),
    "Flair": ("risque", 0, None, "talonnades"), "Decisions": ("écart", -1, "perdu", None),
    "Vision": ("passe longue", 1, None, "vus"), "Off the Ball": ("seul", 1, None, "appels"),
    "Composure": ("pressé", -1, None, "direction pressée"), "Pace": ("course longue", 1, None, None),
    "Acceleration": ("course courte", 1, None, None), "Agility": ("décroché", -1, None, None),
    "Stamina": ("sprint gardé", 1, None, "réserve"),
}
# sens attendu des compteurs : à l'envers, la cause est inconnue
COUNTER_SENSE = {"direction": -1, "direction pressée": -1, "chance du geste": 1, "talonnades": 1, "vus": 1, "appels": 1, "réserve": 1}
WITNESS = "Decisions"  # déjà visible à l'`ATT-01b` : non visible, le forçage est suspect
# au plafond, du premier au dernier : ramenés à 36 graines, jamais supprimés
SACRIFICE = ("Decisions", "Vision", "Flair", "Composure", "Stamina", "Agility", "Acceleration", "Off the Ball", "Dribbling", "Pace", "Passing")
ASIDE = {"Flair": ("perdu", "gestes tentés"), "Dribbling": ("gestes tentés",), "Composure": ("sans pression",),
         "Agility": ("ballon pris",), "Pace": ("premier, longue", "battu, longue"),
         "Acceleration": ("premier, courte", "battu, courte")}  # lus avec lui, sans vote


# --- loi des formules -------------------------------------------------------------------------------------------------

def _man(name: str, team: str = "home", x: float = 52.5, **notes) -> movement.PlayerState:
    dedicated = {k.lower(): notes.get(k, 60) for k in ("Pace", "Acceleration", "Stamina")}
    return movement.PlayerState(name=name, team=team, poste="MC", position=Vec2(x, 34.0), velocity=Vec2(0.0, 0.0), home_target=Vec2(x, 34.0),
                                height_m=1.83, attributes={k.replace("_", " "): v for k, v in notes.items()}, **dedicated)


def laws() -> dict[str, tuple[str, object]]:
    """Grandeur que la formule du moteur règle avec chaque attribut, en fonction de la note."""
    mate, rival = _man("m", x=70.0), _man("r", "away", 53.5, Tackling=65)

    def noted(attribute):
        return lambda function: lambda n: function(sp.with_ratings(_man("x"), {attribute: n}))
    return {
        "Passing": ("écart-type en direction (degrés)", noted("Passing")(lambda p: math.degrees(possession.pass_error_sigmas(p, mate, [])[0]))),
        "Dribbling": ("contournement réussi face à Tackling 65", noted("Dribbling")(lambda p: duel.take_on_probability(p, rival, 1))),
        "Flair": ("idée de talonnade", noted("Flair")(decision.backheel_idea_probability)),
        "Decisions": ("erreur de jugement, part du meilleur choix", noted("Decisions")(lambda p: decision.perception_error(p, 0.0))),
        "Vision": ("portée des passes envisagées (m)", decision.vision_range_m),
        "Off the Ball": ("délai avant l'appel (s)", off_ball.call_delay_s),
        "Composure": ("erreur de jugement, adversaire au contact", noted("Composure")(lambda p: decision.perception_error(p, 1.0))),
        "Pace": ("vitesse maximale (m/s)", movement.max_speed_mps),
        "Acceleration": ("temps de montée en vitesse (s)", movement.accel_tau_s),
        "Agility": ("rotation du corps (rad/s)", movement.turn_rate_rad_s),
        "Stamina": ("énergie dépensée en 10 s à 25 km/h", lambda n: 1.0 - movement.spend_energy(1.0, n, SPRINT_MPS, 10.0)),
    }


# --- sonde ------------------------------------------------------------------------------------------------------------

def goal_of(team: str) -> Vec2:
    """But que `team` attaque (domicile attaque x = 105)."""
    return Vec2(PITCH_LENGTH_M if team == "home" else 0.0, PITCH_WIDTH_M / 2.0)


def angle_deg(a: Vec2, b: Vec2) -> float:
    size = a.length() * b.length()
    return 0.0 if size < 1e-9 else math.degrees(math.acos(max(-1.0, min(1.0, (a.x * b.x + a.y * b.y) / size))))


class ChoiceProbe:
    """Compte, par équipe et joueurs de champ seulement, ce que nomment `METRICS`."""

    def __init__(self) -> None:
        self.trace, self.now_s, self.previous_s = None, 0.0, 0.0
        self.cells = {"home": Counter(), "away": Counter()}
        self.funnel = FunnelProbe()
        self.cases: list[tuple] = []
        self.role: dict[str, str] = {}  # joueur -> rôle du moment
        self.last: tuple[str, str] | None = None  # dernier porteur, ballon en jeu
        self.race: dict | None = None  # ballon libre en cours : départ des deux chasseurs
        self.first: str | None = None  # équipe du premier des deux arrivé au ballon
        self.left: set[str] = set()  # équipes dont le chasseur a été à plus de 1 m du ballon : celui qui l'avait au pied n'arrive pas
        self.path: deque = deque()  # (instant, porteur, vitesse) de la dernière demi-seconde
        self.turned_s = -math.inf
        self.turns: list[tuple] = []  # (échéance, défenseur, porteur)
        self.players: list = []
        self.sprints: list[tuple] = []  # (instant, équipe, mètres au-dessus de 25 km/h)

    def add(self, team: str, what: str, value: float = 1.0) -> None:
        self.cells[team][what] += value

    def case(self, what: str, *details) -> None:
        self.cases.append((round(self.now_s, 1), what, *details))

    # --- enveloppes --------------------------------------------------------------------------------------------------
    def install(self):
        restore_funnel = self.funnel.install()
        saved = {k: getattr(match, k) for k in ("_record_decision", "think", "take_on_succeeds", "hook_succeeds", "pass_launch")}
        visible = decision.visible_teammates

        def record_decision(decisions, memory, holder, rivals, action, now_s, set_piece):
            before = len(self.funnel.records)
            saved["_record_decision"](decisions, memory, holder, rivals, action, now_s, set_piece)
            if len(self.funnel.records) == before:
                return
            rec, goal = self.funnel.records[-1], goal_of(holder.team)
            rec["pressé"] = any(o.poste != "GK" and o.position.distance_to(holder.position) <= CLOSE_M for o in rivals)
            rec["sans gêne"] = possession.pressure(holder, rivals) == 0.0  # gardien compris, comme le moteur
            rec["risquée"] = decision.is_risky_option(holder, action, goal)
            rec["écart"] = action.gap if action.considered >= 2 else None
            if "renversement" in rec:  # une passe, hors centre
                spot = action.spot if action.spot is not None else action.target.position
                rec["vers"], rec["gain"] = action.target.name, holder.position.distance_to(goal) - spot.distance_to(goal)

        def think(player, *args, **kwargs):
            intention = saved["think"](player, *args, **kwargs)
            self.role[player.name] = intention.role
            return intention

        def gesture(name):
            law = {"take_on_succeeds": duel.take_on_probability, "hook_succeeds": duel.hook_probability}[name]

            def succeeds(holder, defender, side):
                chance = law(holder, defender, side)
                passed, clean = saved[name](holder, defender, side)
                if defender.poste != "GK" and holder.poste != "GK":  # le plongeon du gardien n'est pas un duel à la course (D-120)
                    self.add(holder.team, "gestes")
                    self.add(holder.team, "gestes réussis", passed)
                    self.add(holder.team, "chance du geste", chance)
                    self.case("geste réussi" if passed else "geste arrêté", holder.name, defender.name)
                return passed, clean
            return succeeds

        def pass_launch(passer, target, opponents=(), backheel=False, one_touch=False, lofted=False, cross=False, **kwargs):
            velocity, aim = saved["pass_launch"](passer, target, opponents, backheel, one_touch, lofted, cross, **kwargs)
            if passer.poste != "GK" and not cross:
                # écart-type que tire le moteur, contexte compris (pression, geste) : pas l'écart tiré, dont le point voulu est perdu
                error = math.degrees(possession.pass_error_sigmas(passer, target, opponents, backheel, one_touch, lofted,
                                                                  through=kwargs.get("through", False))[0])
                pressed = any(o.team != passer.team and o.poste != "GK" and o.position.distance_to(passer.position) <= CLOSE_M for o in opponents)
                self.add(passer.team, "passes lancées")
                self.add(passer.team, "erreur de direction", error)
                self.add(passer.team, "talonnades", bool(backheel))
                if pressed:
                    self.add(passer.team, "passes pressées")
                    self.add(passer.team, "erreur pressée", error)
            return velocity, aim

        def visible_teammates(holder, *args, **kwargs):
            seen = visible(holder, *args, **kwargs)
            if holder.poste != "GK":
                self.add(holder.team, "regards")
                self.add(holder.team, "coéquipiers vus", len(seen))
            return seen
        match._record_decision, match.think, match.pass_launch = record_decision, think, pass_launch
        match.take_on_succeeds, match.hook_succeeds = gesture("take_on_succeeds"), gesture("hook_succeeds")
        decision.visible_teammates = visible_teammates

        def restore() -> None:
            for k, v in saved.items():
                setattr(match, k, v)
            decision.visible_teammates = visible
            restore_funnel()
        return restore

    # --- observateur ---------------------------------------------------------------------------------------------------
    def __call__(self, now_s: float, players, ball, scoring_team) -> None:
        self.previous_s, self.now_s, self.players = self.now_s, now_s, players
        self._sprints(players)
        if ball.restart is not None or ball.set_piece is not None or scoring_team is not None:
            self.last, self.race, self.turns = None, None, []
            self.path.clear()
            return
        men = {p.name: p for p in players}
        holder = men.get(ball.holder) if ball.holder else None
        self._races(men, holder, ball)
        self._turns(men, holder)
        if holder is None:
            return
        self.add(holder.team, "ballon à l'équipe")
        self.add(holder.team, "en appel", sum(p.team == holder.team and p.poste != "GK" and self.role.get(p.name) == APPEL for p in players))
        if self.last is not None and self.last[1] == holder.team and self.last[0] != holder.name and holder.poste != "GK":
            self._reception(holder, players)
        self.last = (holder.name, holder.team)

    def _sprints(self, players) -> None:
        for p in players:
            if p.poste != "GK" and p.velocity.length() > SPRINT_MPS:
                self.sprints.append((self.now_s, p.team, p.velocity.length() * (self.now_s - self.previous_s)))

    def _reception(self, holder, players) -> None:
        if holder.position.distance_to(goal_of(holder.team)) >= holder.position.distance_to(goal_of(sp._other(holder.team))):
            return  # son propre camp
        near = min(p.position.distance_to(holder.position) for p in players if p.team != holder.team)
        self.add(holder.team, "réceptions hautes")
        self.add(holder.team, "reçoit seul", near >= CLOSE_M)
        self.case("réception haute", holder.name, round(near, 1))

    def _races(self, men: dict, holder, ball) -> None:
        """Course au ballon que plus personne n'attend (ni passe en vol, ni receveur visé) : les deux chasseurs que désigne le
        moteur, dès qu'ils y courent tous les deux ; gagnée par celui qui le prend."""
        if holder is None:
            if ball.receiver is not None:
                self.race = None
            elif self.race is None and {"home", "away"} <= set(ball.chasers) \
                    and all(self.role.get(n) == BALLON_LIBRE for n in ball.chasers.values()):
                self.race = {t: (ball.chasers[t], men[ball.chasers[t]].position) for t in ("home", "away")}
                self.first, self.left = None, set()
            if self.race is not None and self.first is None:
                far = {t: men[n].position.distance_to(ball.position) for t, (n, _) in self.race.items()}
                self.first = min((t for t in self.left if far[t] <= AT_BALL_M), key=far.get, default=None)
                self.left |= {t for t in far if far[t] > AT_BALL_M}
            return
        race, self.race = self.race, None
        if race is None or race[holder.team][0] != holder.name:
            return
        far = {t: start.distance_to(holder.position) for t, (_, start) in race.items()}
        length = (far["home"] + far["away"]) / 2.0
        if abs(far["home"] - far["away"]) > EVEN_M or length < SHORT_M:
            return
        kind = "longues" if length >= LONG_M else "courtes"
        for t in race:
            self.add(t, kind)
            self.add(t, f"{kind} gagnées", t == holder.team)
            self.add(t, f"{kind} premier", t == (self.first or holder.team))
            self.add(t, f"{kind} battu", t == self.first != holder.team)
        self.case(f"course {kind}", holder.name, race[sp._other(holder.team)][0], round(length, 1), self.first)

    def _turns(self, men: dict, holder) -> None:
        waiting = []
        for due, defender, name in self.turns:
            team = men[defender].team
            if holder is not None and holder.name != name:  # passé, ou perdu
                self.add(team, "virages pris", holder.team == team)
            elif self.now_s < due - 1e-9:
                waiting.append((due, defender, name))
            elif holder is not None:  # il a encore le ballon
                gap = men[defender].position.distance_to(holder.position)
                self.add(team, "changements")
                self.add(team, "écart au porteur", gap)
                self.case("changement de direction", name, defender, round(gap, 2))
        self.turns = waiting
        if holder is None or holder.poste == "GK" or (self.path and self.path[-1][1] != holder.name):
            self.path.clear()
            if holder is None or holder.poste == "GK":
                return
        self.path.append((self.now_s, holder.name, holder.velocity))
        while self.now_s - self.path[0][0] > TURN_OVER_S + 1e-9:
            self.path.popleft()
        before = self.path[0]
        if self.now_s - before[0] < TURN_OVER_S - 1e-9 or self.now_s - self.turned_s < AFTER_TURN_S - 1e-9:
            return
        if min(before[2].length(), holder.velocity.length()) < TURN_MPS or angle_deg(before[2], holder.velocity) < TURN_DEG:
            return
        self.turned_s = self.now_s
        rivals = [p for p in men.values() if p.team != holder.team and p.poste != "GK"]
        nearest = min(rivals, key=lambda p: p.position.distance_to(holder.position))
        if nearest.position.distance_to(holder.position) <= CLOSE_M:
            self.add(nearest.team, "virages")
            self.turns.append((self.now_s + AFTER_TURN_S, nearest.name, holder.name))

    def finish(self) -> None:
        outcomes(self.trace, self.funnel.records)
        for at, team, run in self.sprints:
            if at <= 60.0 * QUARTER_MIN:
                self.add(team, "sprint début", run)
            if at > self.now_s - 60.0 * QUARTER_MIN:
                self.add(team, "sprint fin", run)
        for rec in self.funnel.records:
            team = rec["équipe"]
            self.add(team, "décisions")
            self.add(team, "décisions risquées", rec["risquée"])
            self.add(team, "perdues 5 s", rec["perdue 5 s"])
            if rec["écart"] is not None:
                self.add(team, "choix")
                self.add(team, "écart", rec["écart"])
                if rec["sans gêne"]:
                    self.add(team, "choix sans pression")
                    self.add(team, "écart sans pression", rec["écart"])
            if "renversement" in rec:
                self.add(team, "passes")
                self.add(team, "passes perdues", not rec["reçue"])
                self.add(team, "passes qui avancent", rec["reçue"] and rec["gain"] >= KEY_GAIN_M)
                self.cases.append((round(rec["instant"], 1), "passe reçue" if rec["reçue"] else "passe perdue", rec["joueur"], rec["vers"], round(rec["gain"], 1)))
        for rec in sp.first_pressed(self.funnel.records):
            self.add(rec["équipe"], "pressé")
            self.add(rec["équipe"], "pressé perdu", rec["perdue 5 s"])
        for p in self.players:
            if p.poste != "GK":
                self.add(p.team, "joueurs à la fin")
                self.add(p.team, "réserve", p.condition.energy)


# --- match ------------------------------------------------------------------------------------------------------------

def play(i: int, attribute: str | None = None, high: str | None = None, duration_minutes: float = 90.0, probe: bool = True, keep_cases: bool = False) -> dict:
    clubs, collector = load_clubs(CLUBS_PATH, "Ligue 1"), ChoiceProbe()
    restore = collector.install() if probe else (lambda: None)
    real_build = match._build_players
    match._build_players = sf.force_wrap(real_build, attribute, high)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = (clubs[k] for k in sf.fixture(i))
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes, observer=collector if probe else None,
                                     on_start=lambda t: setattr(collector, "trace", t))
    finally:
        match._build_players = real_build
        restore()
    out = {"graine": i, "attribut": attribute, "haute": high, "affiche": f"{home.name} - {away.name}",
           "score": [trace.home_goals, trace.away_goals], "empreinte": fingerprint(trace)}
    if probe:
        collector.finish()
        out["équipes"] = {t: dict(c) for t, c in collector.cells.items()}
        if keep_cases:
            out["cas"] = collector.cases
    return out


def _play(job, duration_minutes: float) -> dict:
    return play(*job, duration_minutes=duration_minutes)


# --- lecture ----------------------------------------------------------------------------------------------------------

def compare(rows: list[dict], key: str) -> dict:
    """Écart relatif 85 contre 60 (`sonde_gardien.gap`) ; une unité : une graine, ses deux matchs ensemble."""
    played = Counter((r["graine"], r["haute"]) for r in rows)
    assert played and max(played.values()) == 1 and all((s, sp._other(t)) in played for s, t in played), "un match lu deux fois, ou une affiche sans ses deux sens"
    num, den, _, _ = METRICS[key]
    seeds = sorted({r["graine"] for r in rows})
    table = np.zeros((len(seeds), 4))
    for r in rows:
        for c, team in ((0, r["haute"]), (2, sp._other(r["haute"]))):
            table[seeds.index(r["graine"]), c:c + 2] += r["équipes"][team].get(num, 0.0), r["équipes"][team].get(den, 0.0)
    return sg.gap(table)


def detectable(rows: list[dict], key: str, seeds: int) -> float:
    """Écart relatif détecté 8 fois sur 10 avec `seeds` graines, deux matchs chacune (même calcul que `sonde_fidelite`) ;
    dispersion de la différence entre les deux équipes d'un match, vraies notes."""
    num, den, _, _ = METRICS[key]
    pairs = [[(r["équipes"][t].get(num, 0.0), r["équipes"][t].get(den, 0.0)) for t in ("home", "away")] for r in rows]
    total, made = (sum(c[k] for pair in pairs for c in pair) for k in (1, 0))
    if not made or not total or len(rows) < 2:
        return math.nan
    ratio = made / total
    residues = [(a[0] - ratio * a[1]) - (b[0] - ratio * b[1]) for a, b in pairs]
    return 2.8 * statistics.stdev(residues) / (math.sqrt(2.0 * seeds) * made / (2.0 * len(rows)))


def plan(rows: list[dict]) -> dict[str, dict]:
    """Taille de chaque attribut et droit de conclure à une absence, arrêtés avant la série ; n'affiche aucun effet."""
    assert {r["attribut"] for r in rows} == {None}, "le plan se lit sur les vraies notes, sans attribut réglé"
    seen = {a: {n: max(detectable(rows, k, n) for k in (key, direct) if k) for n in SIZES} for a, (key, _, direct, _) in MEASURES.items()}
    size = {a: next((n for n in SIZES if seen[a][n] <= sf.ABSENCE), SIZES[-1]) for a in MEASURES}
    for a in SACRIFICE:
        if 2 * sum(size.values()) > SERIES_MAX:
            size[a] = SIZES[0]
    assert 2 * sum(size.values()) <= SERIES_MAX
    out = {}
    for a, (key, _, direct, _) in MEASURES.items():
        main = detectable(rows, key, size[a])
        side = None if direct is None else detectable(rows, direct, size[a])
        out[a] = {"graines": size[a], "absence": bool(main <= sf.ABSENCE), "détectable": main,
                  "absence directe": side is not None and bool(side <= sf.ABSENCE), "détectable direct": side}
    return out


def cause(result: str, law, counter: str | None, direct: str | None = None) -> str:
    """Première ligne vraie de la table de la fiche ; une adresse pour le lot correcteur, pas un diagnostic."""
    if sf.INVERSE in (result, direct, counter):  # avant toute autre cause
        return "inconnue : propriétaire"
    if result == sf.VISIBLE_:
        return "—"
    if result in (sf.OPEN, sf.DIRECT_OPEN):  # après l'extension
        return "trop peu de matchs"
    if abs(sf.relative(law(HIGH), law(LOW))) < sf.VISIBLE:
        return "saturation" if sf.plateau(law) <= HIGH else NARROW
    if result == sf.SMALL:  # établi : il agit, trop peu
        return "effet dilué"
    return {sf.VISIBLE_: "effet dilué", sf.SMALL: "effet dilué", sf.OPEN: "trop peu de matchs"}.get(counter, "mauvais branchement")


def acts(rows: list[dict], key: str) -> int:
    """Sens d'un effet établi ; 0 : aucun."""
    low, high = compare(rows, key)["ic"]
    return (low > 0.0) - (high < 0.0)


def extension(asked: list[tuple[int, int, str]]) -> tuple[list[str], list[str]]:
    """(rang, matchs, attribut) demandés -> joués, puis laissés faute de place : le rang d'abord, la plus petite taille ensuite."""
    played, left, room = [], [], EXTENSION_MAX
    for _, n, a in sorted(asked, key=lambda x: x[:2]):
        (played if n <= room else left).append(a)
        room -= n if n <= room else 0
    return played, left


def _line(key: str, g: dict) -> str:
    f = METRICS[key][2]
    return (f"  {METRICS[key][3]} : {f * g['haut']:.3f} à 85, {f * g['bas']:.3f} à 60, écart {g['écart']:+.1%} "
            f"[{g['ic'][0]:+.1%} ; {g['ic'][1]:+.1%}], {g['unités']} graines")


def report(rows: list[dict], chosen: dict[str, dict], more: list[dict] = ()) -> str:
    """`more` : extension, graines neuves, jugée seule."""
    mine = {a: [r for r in rows if r["attribut"] == a] for a in MEASURES}
    extra = {a: [r for r in more if r["attribut"] == a] for a in MEASURES}
    assert not {r["graine"] for r in rows} & {r["graine"] for r in more}, "l'extension reprend des graines de la série"
    assert all(len(mine[a]) == 2 * chosen[a]["graines"] and len(extra[a]) in (0, 2 * chosen[a]["graines"]) for a in MEASURES), "série incomplète"
    out, found = [f"{len(rows)} matchs ; extension {len(more)}"], {a: compare(mine[a], MEASURES[a][0]) for a in MEASURES}
    kept, curves, asked = dict(zip(MEASURES, sp.holm([found[a]["p"] for a in MEASURES]))), laws(), []
    for a, (key, sense, direct, counter) in MEASURES.items():
        law = curves[a][1]
        aside = []

        def judged(part, prefix="", a=a, key=key, sense=sense, direct=direct, aside=aside):
            main = sf.verdict(compare(part, key), sense, chosen[a]["absence"])
            if direct is None:
                return main, []
            side = compare(part, direct)
            aside.append(sf.verdict(side, sense, chosen[a]["absence directe"]))
            return sf.capped(main, aside[-1]), [_line(direct, side) + f" -> {aside[-1]} (indicateur direct{prefix})"]
        first, lines = judged(mine[a])
        fragile = not kept[a] and first not in (sf.TO_CONFIRM, sf.OPEN)
        out += [f"\n{a.upper()} (absence démontrable : {'oui' if chosen[a]['absence'] else 'non'})",
                _line(key, found[a]) + f" -> {first}" + (" (fragile)" if fragile else ""), *lines]
        second = None
        if extra[a]:
            second, lines = judged(extra[a], ", extension")
            out += [_line(key, compare(extra[a], key)) + f" -> {second} (extension, seule)", *lines]
        touched = None
        if counter is not None:
            touched = sf.verdict(compare(mine[a], counter), COUNTER_SENSE[counter], True)
            out.append(_line(counter, compare(mine[a], counter)) + f" -> {touched} (compteur, sans vote)")
        if a in ("Pace", "Acceleration"):  # un gagnant, un perdant : + 15 % n'est que 54 % contre 46 %
            g = found[a]
            out.append(f"  soit {(g['haut'] - g['bas']) * g['gestes'] / len(mine[a]):+.2f} course gagnée de plus que l'autre équipe, par match ; {g['gestes'] / len(mine[a]):.1f} courses par match")
        for k in ASIDE.get(a, ()):
            out.append(_line(k, compare(mine[a], k)) + " (sans vote)")
        out.append(f"  formule, {curves[a][0]} : {law(LOW):.3f} à 60, {law(HIGH):.3f} à 85 ({sf.relative(law(HIGH), law(LOW)):+.0%}) ; plate à partir de {sf.plateau(law)}")
        result = sf.final(first, fragile, second)
        alert = a == "Composure" and acts(mine[a], "sans pression")  # contrôle négatif : une alerte sur 20 est du hasard
        confirmed = alert and bool(extra[a]) and acts(extra[a], "sans pression") == alert
        if alert:
            out.append("  ARRÊT : Composure agit sans pression, deux séries ; propriétaire" if confirmed else
                       "  alerte sans pression, non confirmée par l'extension" if extra[a] else "  ALERTE : Composure agit sans pression ; extension")
        unsettled = (sf.needs_extension(first, fragile) or alert) and second is None
        waiting = unsettled and not more
        if unsettled and more:  # laissé hors de l'extension faute de place
            result = sf.OPEN
        if waiting:
            rank = -1 if a == WITNESS else 0 if alert else 1 if first == sf.TO_CONFIRM else 2 if fragile else 3 if first in (sf.DIRECT_OPEN, sf.DIRECT_NULL) else 4
            asked.append((rank, 2 * chosen[a]["graines"], a))
        why = "à lire après extension" if waiting else cause(result, law, touched, sf.INVERSE if sf.INVERSE in aside else None)
        out.append(f"  => {result} ; cause : {why}")
        if a == WITNESS and sf.verdict(compare(extra[a] or mine[a], key), sense, chosen[a]["absence"]) != sf.VISIBLE_:  # sa seule mesure
            out.append("  TÉMOIN PAS ENCORE VISIBLE : aucun verdict avant l'extension" if waiting else
                       "  TÉMOIN NON VISIBLE : forçage suspect, arrêt, aucun verdict")
    out.append("\nTÉMOINS (jamais une cible) : buts par match, équipe à 85 puis à 60")
    for a in MEASURES:
        goals = [r["score"] if r["haute"] == "home" else r["score"][::-1] for r in mine[a]]
        out.append(f"  {a} : {statistics.fmean(g[0] for g in goals):.2f} et {statistics.fmean(g[1] for g in goals):.2f}")
    if asked:
        played, left = extension(asked)
        out.append(f"\nEXTENSION DEMANDÉE ({', '.join(played)}) : {sum(n for _, n, a in asked if a in played)} matchs, {EXTENSION_MAX} au plus"
                   + (f" ; faute de place, non tranchés : {', '.join(left)}" if left else ""))
    return "\n".join(out)


def _run(work: list[tuple], workers: int, path: str, minutes: float) -> None:
    started = time.perf_counter()
    with ProcessPoolExecutor(max(1, min(workers, len(work)))) as pool:
        rows = list(pool.map(_play, work, [minutes] * len(work)))
    _write(rows, path)
    print(f"{len(work)} matchs, {(time.perf_counter() - started) / 60.0:.1f} min", flush=True)


def _write(rows: list[dict], path: str) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"matchs": rows}, f, ensure_ascii=False)


def load(paths) -> list[dict]:
    """Les matchs de plusieurs relevés ; un dossier vaut tous ses fichiers."""
    rows = []
    for path in [f for p in paths or () for f in (sorted(glob.glob(os.path.join(p, "*.json"))) if os.path.isdir(p) else [p])]:
        with open(path, encoding="utf-8") as f:
            rows += json.load(f)["matchs"]
    return rows


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="action", required=True)
    _, pilot, series, sizing, joining, reading = (sub.add_parser(n) for n in ("loi", "pilote", "jouer", "plan", "reunir", "lire"))
    series.add_argument("--attribut", choices=MEASURES, required=True)
    for p in (pilot, series):
        p.add_argument("graines", type=int)
        p.add_argument("--debut", type=int, required=True)
        p.add_argument("--processus", type=int, default=1)
        p.add_argument("--minutes", type=float, default=90.0)
    for p in (sizing, joining, reading):
        p.add_argument("fichiers", nargs="+")
    for p in (pilot, series, sizing, joining):
        p.add_argument("--json", required=True)
    reading.add_argument("--plan", required=True)
    reading.add_argument("--extension", nargs="+")
    args = parser.parse_args(argv)
    if args.action == "loi":
        for a, (label, law) in laws().items():
            print(f"{a:12} {label} : {law(LOW):.3f} à 60, {law(HIGH):.3f} à 85 ({sf.relative(law(HIGH), law(LOW)):+.0%}) ; plate à partir de {sf.plateau(law)}")
    elif args.action in ("pilote", "jouer"):
        check_series(args.debut, args.graines)
        seeds = range(args.debut, args.debut + args.graines)
        _run([(i, None, None) for i in seeds] if args.action == "pilote" else [(i, args.attribut, t) for i in seeds for t in ("home", "away")],
             args.processus, args.json, args.minutes)
    elif args.action == "reunir":
        rows = sorted(load(args.fichiers), key=lambda r: (r["attribut"] or "", r["graine"], r["haute"] or ""))
        _write(rows, args.json)
        print(f"{len(rows)} matchs réunis")
    elif args.action == "plan":
        rows = load(args.fichiers)
        chosen = plan(rows)
        for a, (key, _, direct, _) in MEASURES.items():
            for k in (key, *([direct] if direct else [])):
                num, den, factor, label = METRICS[k]
                made, total = (sum(r["équipes"][t].get(x, 0.0) for r in rows for t in ("home", "away")) for x in (num, den))
                print(f"{a:12} {label} : {factor * made / total if total else math.nan:.3f} ; {total / (2 * len(rows)):.1f} par équipe et par match ; écart détectable "
                      + ", ".join(f"{detectable(rows, k, n):.1%} ({n})" for n in SIZES)
                      + (f" -> {chosen[a]['graines']} graines, absence démontrable : {'oui' if chosen[a]['absence'] else 'non'}" if k == key
                         else f" (direct), absence démontrable : {'oui' if chosen[a]['absence directe'] else 'non'}"))
        print(f"contrôle de Composure sans pression : écart détectable {detectable(rows, 'sans pression', chosen['Composure']['graines']):.1%}")
        print(f"total {sum(2 * c['graines'] for c in chosen.values())} matchs")
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(chosen, f, ensure_ascii=False, indent=1)
    else:
        with open(args.plan, encoding="utf-8") as f:
            chosen = json.load(f)
        print(report(load(args.fichiers), chosen, load(args.extension)))


if __name__ == "__main__":
    main()
