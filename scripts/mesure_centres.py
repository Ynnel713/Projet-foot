r"""Relevé des centres (V2, ticket v2-realisme/31a, réutilisé par le 31f) : sans changer le moteur, à chaque instant
où un porteur entre dans la zone de centre (`decision.in_cross_zone`) ou s'en approche (à `APPROACH_M` ou moins, en
conduite vers elle), relève qui est dans la surface adverse et à sa lisière, ce qu'ils font (rôle du cerveau), où sont
le meilleur attaquant et la ligne du hors-jeu, ce que fait le porteur et pourquoi il ne centre pas (aucune cible, ou
une cible moins bien valorisée qu'une autre option), puis les centres joués, réussis et suivis d'un tir dans les 5 s.

Les branchements enveloppent des fonctions du moteur sans tirage ni effet : mêmes matchs qu'à `measure_v2` (mêmes
graines `AUDIT_SEED + i`), mêmes empreintes (test `tests/test_mesure_centres.py`).

Usage (PC) : .venv\Scripts\python.exe -m scripts.mesure_centres 10 --processus 19 [--debut 0] [--json centres.json]"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import statistics
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

from ligue1sim.clubs import load_clubs
from ligue1sim.pitch_geometry import PENALTY_AREA_DEPTH_M, PENALTY_AREA_WIDTH_M
from ligue1sim.season import CLUBS_PATH
from scripts.graines_validation import check_series
from v2engine import decision, match
from v2engine.attaque_surface import CUT_BACK, FAR_POST, NEAR_POST, PENALTY_SPOT, ZONE_REACHED_M, zone_spot
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2, in_penalty_area
from v2engine.offside import offside_line, progress, second_last_defender_progress

AUDIT_SEED = 20260923  # graines du banc (`scripts.measure_v2`)
APPROACH_M = 15.0  # approche de la zone de centre relevée (ticket 31a)
EDGE_DEPTH_M = (PENALTY_AREA_DEPTH_M, 22.0)  # lisière : 16,5 à 22 m de la ligne de but, dans la largeur de la surface
SHOT_AFTER_CROSS_S = 5.0
# premier contact après un centre (ticket v2-realisme/43f) : fenêtre de mesure, au-delà le ballon est réputé sorti ou
# libre (un centre de 25 à 35 m vole environ 1,5 à 2,5 s) ; paramètre de mesure, sans effet sur le jeu
CROSS_CONTACT_WINDOW_S = 4.0
# Mesure par attaquant (ticket v2-realisme/31b, étape de mesure) : coéquipiers de champ à `FORWARD_DEPTH_M` ou moins de
# la ligne de but, écart de chacun à la ligne du hors-jeu ; « bloqué » : en appel, en jeu, à `BLOCKED_GAP_M` ou moins
# de la ligne ; ligne et surface relevées aussi `FOLLOW_UP_S` secondes après l'entrée (porteur toujours dans la zone).
FORWARD_DEPTH_M = 40.0
BLOCKED_GAP_M = 2.0
FOLLOW_UP_S = (1.0, 2.0, 3.0)
MOVING_MPS = 0.5  # en conduite : vitesse au moins égale
SECONDS_PER_MATCH = 75.0  # un match de 90 min sur un processus (`scripts.bench_series`)
PARALLEL_EFFICIENCY = 0.65


def _depth(team: str, x: float) -> float:
    """Distance à la ligne du but que `team` attaque."""
    return PITCH_LENGTH_M - progress(team, x)


def _axis_gap(y: float) -> float:
    return abs(y - PITCH_WIDTH_M / 2.0)


def zone_distance(team: str, position: Vec2) -> float:
    """Distance (m) à la zone de centre que `team` attaque (0 dedans)."""
    deep = max(0.0, _depth(team, position.x) - decision.CROSS_ZONE_DEPTH_M)
    wide = max(0.0, PENALTY_AREA_WIDTH_M / 2.0 - _axis_gap(position.y))
    return math.hypot(deep, wide)


def _zone_point(team: str, position: Vec2) -> Vec2:
    """Point de la zone de centre le plus proche (pour la direction de la conduite)."""
    depth = min(_depth(team, position.x), decision.CROSS_ZONE_DEPTH_M)
    x = PITCH_LENGTH_M - depth if team == "home" else depth
    half = PENALTY_AREA_WIDTH_M / 2.0
    side = 1.0 if position.y >= PITCH_WIDTH_M / 2.0 else -1.0
    y = position.y if _axis_gap(position.y) > half else PITCH_WIDTH_M / 2.0 + side * (half + 0.01)
    return Vec2(x, y)


def box_distance(team: str, position: Vec2) -> float:
    """Distance (m) à la surface adverse (0 dedans)."""
    deep = max(0.0, _depth(team, position.x) - PENALTY_AREA_DEPTH_M)
    wide = max(0.0, _axis_gap(position.y) - PENALTY_AREA_WIDTH_M / 2.0)
    return math.hypot(deep, wide)


def at_edge(team: str, position: Vec2) -> bool:
    """À la lisière de la surface adverse : 16,5 à 22 m de la ligne de but, dans la largeur de la surface."""
    return EDGE_DEPTH_M[0] < _depth(team, position.x) <= EDGE_DEPTH_M[1] \
        and _axis_gap(position.y) <= PENALTY_AREA_WIDTH_M / 2.0


def in_zone(player) -> bool:
    return decision.in_cross_zone(player.position, match.OPPONENT_GOAL[player.team])


def _bucket(n: int) -> str:
    return "3 et plus" if n >= 3 else str(n)


class CrossProbe:
    """Collecte d'un match : branchements (`install`), observateur de pas (`on_tick`), bilan (`finish`)."""

    def __init__(self) -> None:
        self.count: Counter[str] = Counter()
        self.values: dict[str, list[float]] = {}
        self.roles: dict[str, str] = {}
        self.cross_values: list[float] = []
        self.seen = None  # adversaires perçus de la décision en cours (valeurs perçues écartées du relevé)
        self.now = 0.0
        self.last_holder: str | None = None
        self.last_in_zone = False
        self.approach_holder: str | None = None
        self.episode: dict | None = None
        self.pending_cross: tuple[str, float] | None = None
        self.cross_side = 1.0  # côté du centreur au départ du dernier centre (zones à l'arrivée, ticket 31d)
        self.crosses: list[tuple[str, float]] = []
        self.cross_aim: tuple[str, Vec2, bool] | None = None  # receveur visé, point visé, coureur qui arrive (43g)
        self.cross_header_open = False  # centre en vol sans contact encore (diagnostic de la tête, 43h)
        self.header_watch: dict | None = None
        self.let_drop_by: str | None = None  # attaquant qui laisse descendre le ballon (43i)
        self.players: list = []

    def add(self, key: str, value: float) -> None:
        self.values.setdefault(key, []).append(value)

    # --- branchements ---------------------------------------------------------------------------------------------
    def install(self):
        real = {"think": match.think, "choose_action": match.choose_action, "pass_launch": match.pass_launch,
                "_pass_option": decision._pass_option, "_header_choice": match._header_choice,
                "header_options": decision.header_options}

        def header_options(holder, options, goal, mode, players, ball_velocity, *args, **kwargs):
            kept = real["header_options"](holder, options, goal, mode, players, ball_velocity, *args, **kwargs)
            if self.header_watch is not None:  # tête d'attaquant au premier contact d'un centre (ticket 43h)
                self.header_watch.update(holder=holder, options=options, kept=kept, goal=goal, players=players,
                                         ball_velocity=ball_velocity)
            return kept

        def header_choice(player, players, *args, **kwargs):
            watch = self.pending_cross is not None and self.cross_header_open
            if watch:
                self.cross_header_open = False  # premier contact de la tête : un seul relevé par centre
                self.header_watch = {"attacker": player.team == self.pending_cross[0]}
            action = real["_header_choice"](player, players, *args, **kwargs)
            if watch:
                if self.header_watch["attacker"] and "kept" in self.header_watch:
                    self._header_diagnosis(self.header_watch, action)
                self.header_watch = None
            return action

        def think(player, *args, **kwargs):
            intention = real["think"](player, *args, **kwargs)
            self.roles[player.name] = intention.role
            return intention

        def pass_option(*args, **kwargs):
            option = real["_pass_option"](*args, **kwargs)
            if kwargs.get("cross") and args[2] is not self.seen:  # valeur réelle seulement
                self.cross_values.append(option.value)
            return option

        def choose_action(holder, *args, **kwargs):
            self.cross_values = []
            self.seen = args[7] if len(args) > 7 else kwargs.get("seen_opponents")
            action = real["choose_action"](holder, *args, **kwargs)
            if not kwargs.get("header") and in_zone(holder):
                self.on_zone_decision(holder, action, kwargs.get("one_touch", False))
            return action

        def pass_launch(passer, target, *args, **kwargs):
            if kwargs.get("cross"):
                self.count["centres joués"] += 1
                self.count[f"centres joués : {passer.team}"] += 1
                self.pending_cross = (passer.team, self.now)
                self.cross_header_open = True
                self.cross_side = 1.0 if passer.position.y >= PITCH_WIDTH_M / 2.0 else -1.0
                self.crosses.append((passer.team, self.now))
                self._snapshot("au départ du centre", passer, self.players)
                if self.episode is not None and self.episode["holder"] == passer.name:
                    self.episode["outcome"] = "centre"
            elif self.episode is not None and self.episode["holder"] == passer.name and "outcome" not in self.episode:
                self.episode["outcome"] = "passe en l'air" if (len(args) > 3 and args[3]) or kwargs.get("lofted") \
                    else "passe au sol"
            launched = real["pass_launch"](passer, target, *args, **kwargs)
            if kwargs.get("cross"):  # point visé et receveur (ticket 43g) : coureur qui arrive si visé ailleurs qu'où il est
                real_target = next((p for p in self.players if p.name == target.name), target)
                self.cross_aim = (target.name, launched[1], real_target.position.distance_to(target.position) > 0.5)
            return launched

        match.think, match.choose_action, match.pass_launch = think, choose_action, pass_launch
        decision._pass_option = pass_option
        match._header_choice, decision.header_options = header_choice, header_options

        def restore() -> None:
            match.think, match.choose_action, match.pass_launch = real["think"], real["choose_action"], real["pass_launch"]
            decision._pass_option = real["_pass_option"]
            match._header_choice, decision.header_options = real["_header_choice"], real["header_options"]
        return restore

    # --- tête de l'attaquant au premier contact d'un centre (ticket v2-realisme/43h, diagnostic) -------------------
    def _header_diagnosis(self, w: dict, action) -> None:
        """Pourquoi l'attaquant amortit : options RÉELLES au contact (`decision.header_options`), geste pris (choix sur
        les valeurs perçues). Cause d'un amorti : tir impossible (plus de `HEADER_SHOT_RANGE_M`, ou pas d'option de tir),
        amorti meilleur en valeur réelle, ou geste de la tête meilleur mais amorti pris (erreur de perception)."""
        holder, kept, options = w["holder"], w["kept"], w["options"]
        distance = holder.position.distance_to(w["goal"])
        # `None` : amorti, joué depuis le ticket 43i en laissant descendre le ballon jusqu'à la poitrine
        gesture = "amorti" if action is None else {"shot": "tir", "pass": "remise", "clearance": "dégagement"}.get(
            action.kind, action.kind)
        if action is None:
            self.let_drop_by = holder.name  # issue relevée au porteur suivant (`on_tick`, 43i)
        shots = [o.value for o in kept if o.kind == "shot"]
        heads = [o.value for o in kept if o.kind == "pass" and o.one_touch]
        feet = [o for o in kept if not decision.header_gesture(o)]
        raw_feet = [o.value for o in options if not decision.header_gesture(o) and not o.backheel]
        opponents = [p for p in w["players"] if p.team != holder.team]
        control = decision.control_probability(holder, w["ball_velocity"], opponents)
        tag = "tête d'attaquant au premier contact"
        self.count[f"{tag} : geste {gesture}"] += 1
        self.add(f"{tag} : distance au but (m)", distance)
        self.add(f"{tag} : gêne", decision.pressure(holder, opponents))
        self.add(f"{tag} : chance de contrôle (amorti)", control)
        if gesture != "amorti":
            return
        best = kept[0] if kept else None
        if not shots:
            cause = "tir impossible, plus de 16 m" if distance > decision.HEADER_SHOT_RANGE_M else "tir impossible, autre"
        elif best is not None and not decision.header_gesture(best):
            cause = "amorti meilleur en valeur réelle"
        else:
            cause = "geste de la tête meilleur, amorti pris (perception)"
        self.count[f"{tag}, amorti : cause : {cause}"] += 1
        if shots:
            self.add(f"{tag}, amorti avec tir possible : valeur du tir de la tête", max(shots))
        if heads:
            self.add(f"{tag}, amorti : valeur de la meilleure remise de la tête", max(heads))
        if feet:
            self.add(f"{tag}, amorti : valeur du meilleur jeu au pied (après contrôle pondéré)", feet[0].value)
            self.count[f"{tag}, amorti : meilleur jeu au pied : {feet[0].kind}"] += 1
        if raw_feet:
            self.add(f"{tag}, amorti : valeur du meilleur jeu au pied (ballon supposé contrôlé)", max(raw_feet))

    # --- décisions dans la zone -----------------------------------------------------------------------------------
    def on_zone_decision(self, holder, action, one_touch: bool) -> None:
        kind = "centre" if getattr(action, "cross", False) else (
            ("passe en l'air" if getattr(action, "lofted", False) else "passe au sol") if action.kind == "pass"
            else "conduite" if action.kind == "dribble" else action.kind)
        self.count["décisions dans la zone"] += 1
        self.count[f"décision : {kind}"] += 1
        if one_touch:
            self.count["décisions dans la zone : de première (centre exclu)"] += 1
            return
        if not self.cross_values:
            reason = "pas de cible (aucun coéquipier dans la surface, hors-jeu évident exclu)"
        elif kind == "centre":
            reason = "centre choisi"
        else:
            reason = "cible présente, autre option préférée"
            self.add("écart de valeur : choisie - meilleur centre", action.value - max(self.cross_values))
        self.count[f"raison : {reason}"] += 1
        if self.episode is not None and self.episode["holder"] == holder.name:
            self.episode["had_target"] = self.episode.get("had_target", False) or bool(self.cross_values)
            if action.kind == "shot" and "outcome" not in self.episode:
                self.episode["outcome"] = "tir"

    # --- observateur ----------------------------------------------------------------------------------------------
    def on_tick(self, now_s: float, players, ball) -> None:
        dt, self.now, self.players = now_s - self.now, now_s, players
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder is not None else None
        if self.pending_cross is not None and holder is not None:  # premier contrôle après le centre
            team, _ = self.pending_cross
            self._arrival(team, players)
            self.count["centres réussis"] += holder.team == team
            self.pending_cross = None
            self.cross_header_open = False
            if self.let_drop_by is not None:  # laisser descendre (ticket 43i) : qui a le ballon ensuite ?
                outcome = "contrôlé par lui" if holder.name == self.let_drop_by else \
                    "pris par un coéquipier" if holder.team == team else "pris par l'adversaire"
                self.count[f"tête d'attaquant au premier contact, laisser descendre : issue : {outcome}"] += 1
                self.let_drop_by = None
        zone = holder is not None and holder.poste != "GK" and in_zone(holder)
        if self.episode is not None and (holder is None or holder.name != self.episode["holder"] or not zone):
            if holder is not None and holder.name == self.episode["holder"]:
                self._close("sortie de zone en conduite")
            elif holder is not None and holder.team != self.episode["team"] and "outcome" not in self.episode:
                self._close("perte")
            elif holder is not None or "outcome" in self.episode:
                self._close(self.episode.get("outcome", "autre (faute, sortie, duel)"))
            # ballon libre sans action du porteur : on attend le prochain porteur
        if zone:
            self.count[f"temps dans la zone (s) : {holder.team}"] += dt
            if self.episode is None:
                self._open(holder, players)
                self.count["entrées en conduite" if holder.name == self.last_holder else "réceptions dans la zone"] += 1
        elif holder is not None and holder.poste != "GK":
            self._approach(holder)
        if self.episode is not None and zone:  # suite de l'entrée (31b) : la défense recule-t-elle ?
            pending = self.episode["follow"]
            if pending and now_s - self.episode["t0"] >= pending[0]:
                moment = f"{pending.pop(0):.0f} s après l'entrée"
                self._snapshot(moment, holder, players, per_attacker=False)
                # mêmes passages qu'à l'entrée (réserve A1 du passage 2, 31b0) : recul apparié, sans effet de sélection
                second = second_last_defender_progress(holder.team, [p for p in players if p.team != holder.team])
                self.add(f"{moment} : avant-dernier défenseur à l'entrée, mêmes passages (m)", self.episode["second0"])
                self.add(f"{moment} : recul de l'avant-dernier défenseur depuis l'entrée (m)",
                         self.episode["second0"] - (PITCH_LENGTH_M - second))
                self.add(f"{moment} : avancée du porteur depuis l'entrée (m)",
                         self.episode["holder0"] - _depth(holder.team, holder.position.x))
        self.last_holder = holder.name if holder is not None else self.last_holder
        self.last_in_zone = zone

    def _approach(self, holder) -> None:
        distance = zone_distance(holder.team, holder.position)
        target = _zone_point(holder.team, holder.position) - holder.position
        speed = holder.velocity.length()
        moving_in = speed >= MOVING_MPS and target.length() > 0 \
            and (holder.velocity.x * target.x + holder.velocity.y * target.y) / (speed * target.length()) > 0.5
        if 0.0 < distance <= APPROACH_M and moving_in and self.approach_holder != holder.name:
            self.approach_holder = holder.name
            self.count["approches de la zone en conduite"] += 1
        if self.approach_holder is not None and self.approach_holder != holder.name:
            self.approach_holder = None

    def _open(self, holder, players) -> None:
        team = holder.team
        if self.approach_holder == holder.name:
            self.count["approches suivies d'une entrée"] += 1
        self.approach_holder = None
        self.count["entrées dans la zone"] += 1
        self.count[f"entrées dans la zone : {team}"] += 1
        mates = [p for p in players if p.team == team and p.name != holder.name and p.poste != "GK"]
        opponents = [p for p in players if p.team != team]
        box = [p for p in mates if in_penalty_area(team, p.position)]
        edge = [p for p in mates if at_edge(team, p.position)]
        self.count[f"coéquipiers dans la surface : {_bucket(len(box))}"] += 1
        self.count[f"coéquipiers à la lisière : {_bucket(len(edge))}"] += 1
        self.add("coéquipiers dans la surface", len(box))
        self.add("coéquipiers à la lisière", len(edge))
        for p in box:
            self.count[f"rôle dans la surface : {self.roles.get(p.name, '?')}"] += 1
            self.count[f"poste dans la surface : {p.poste}"] += 1
        for p in edge:
            self.count[f"rôle à la lisière : {self.roles.get(p.name, '?')}"] += 1
        best = min(mates, key=lambda p: box_distance(team, p.position))
        self.add("meilleur attaquant : distance à la surface (m)", box_distance(team, best.position))
        self.count[f"meilleur attaquant : poste {best.poste}"] += 1
        self.count[f"meilleur attaquant : rôle {self.roles.get(best.name, '?')}"] += 1
        line = offside_line(team, holder.position, opponents)
        second = second_last_defender_progress(team, opponents)
        if line is not None:
            self.add("ligne du hors-jeu : distance à la ligne de but (m)", PITCH_LENGTH_M - line)
            self.add("avant-dernier défenseur : distance à la ligne de but (m)", PITCH_LENGTH_M - second)
        self.add("porteur : distance à la ligne de but (m)", _depth(team, holder.position.x))
        self._snapshot("à l'entrée", holder, players)
        self.episode = {"holder": holder.name, "team": team, "t0": self.now, "follow": list(FOLLOW_UP_S),
                        "second0": PITCH_LENGTH_M - second, "holder0": _depth(team, holder.position.x)} \
            if second is not None else {"holder": holder.name, "team": team, "t0": self.now, "follow": []}

    def _snapshot(self, moment: str, holder, players, per_attacker: bool = True) -> None:
        """Ligne du hors-jeu, coéquipiers dans la surface et, par attaquant, écart à la ligne (ticket 31b, mesure)."""
        team = holder.team
        opponents = [p for p in players if p.team != team]
        line = offside_line(team, holder.position, opponents)
        if line is None:
            return
        line_depth = PITCH_LENGTH_M - line
        mates = [p for p in players if p.team == team and p.name != holder.name and p.poste != "GK"]
        self.add(f"{moment} : ligne du hors-jeu (m)", line_depth)
        # la ligne est le plus proche du but du ballon et de l'avant-dernier défenseur : relevés à part (réserve A1 du
        # 31b0), pour distinguer une défense qui recule d'un porteur qui avance
        second_depth = PITCH_LENGTH_M - second_last_defender_progress(team, opponents)
        self.add(f"{moment} : avant-dernier défenseur (m)", second_depth)
        self.add(f"{moment} : porteur (m)", _depth(team, holder.position.x))
        self.count[f"{moment} : ligne tenue par " + ("le ballon" if _depth(team, holder.position.x) < second_depth
                                                     else "la défense")] += 1
        self.add(f"{moment} : coéquipiers dans la surface", sum(in_penalty_area(team, p.position) for p in mates))
        if moment == "au départ du centre":  # zones de la surface occupées (ticket v2-realisme/31c)
            side = 1.0 if holder.position.y >= PITCH_WIDTH_M / 2.0 else -1.0
            occupied = 0
            for zone in (NEAR_POST, FAR_POST, PENALTY_SPOT, CUT_BACK):
                spot = zone_spot(team, zone, side)
                hit = any(p.position.distance_to(spot) <= ZONE_REACHED_M for p in mates)
                self.count[f"{moment} : zone occupée : {zone}"] += hit
                occupied += hit
            self.add(f"{moment} : zones occupées", occupied)
        if not per_attacker:
            return
        forwards = [p for p in mates if _depth(team, p.position.x) <= FORWARD_DEPTH_M]
        self.add(f"{moment} : attaquants à {FORWARD_DEPTH_M:.0f} m ou moins", len(forwards))
        for p in forwards:
            gap = _depth(team, p.position.x) - line_depth  # > 0 : en jeu, en retrait de la ligne ; < 0 : au-delà
            role = self.roles.get(p.name, "?")
            self.add(f"{moment} : écart à la ligne, par attaquant (m)", gap)
            calling = role in ("appel", "attaque de la surface")  # rôle du 31b1 : une course, comme un appel (31b2)
            if calling:
                self.add(f"{moment} : écart à la ligne, attaquant en appel (m)", gap)
            if role == "attaque de la surface":
                self.add(f"{moment} : écart à la ligne, attaquant de surface (m)", gap)
                # arrive-t-il lancé (ticket v2-realisme/31d) : sa vitesse à cet instant
                self.add(f"{moment} : vitesse, attaquant de surface (m/s)", p.velocity.length())
            state = "au-delà de la ligne" if gap < 0.0 else \
                "bloqué à la ligne (en appel, 2 m ou moins)" if calling and gap <= BLOCKED_GAP_M else \
                "en jeu, à 2 m ou moins" if gap <= BLOCKED_GAP_M else "en jeu, en retrait"
            self.count[f"{moment} : attaquant {state}"] += 1
            self.count[f"{moment} : attaquant, rôle {role}"] += 1

    def _arrival(self, team: str, players) -> None:
        """À l'arrivée du centre (premier contrôle, ticket v2-realisme/31d, réserve A1 de l'expert) : zones de la surface
        occupées par l'équipe du centreur et vitesse de ses attaquants de surface."""
        mates = [p for p in players if p.team == team and p.poste != "GK"]
        occupied = sum(any(p.position.distance_to(zone_spot(team, z, self.cross_side)) <= ZONE_REACHED_M for p in mates)
                       for z in (NEAR_POST, FAR_POST, PENALTY_SPOT, CUT_BACK))
        self.add("à l'arrivée du centre : zones occupées", occupied)
        if self.cross_aim is not None:  # réserve A1 du 43g : le receveur visé est-il à son point quand le ballon arrive ?
            name, aim, arriving = self.cross_aim
            target = next((p for p in players if p.name == name), None)
            if target is not None:
                kind = "coureur qui arrive" if arriving else "déjà dans la surface"
                self.add(f"à l'arrivée du centre : receveur visé ({kind}), distance au point visé (m)",
                         target.position.distance_to(aim))
            self.cross_aim = None
        for p in mates:
            if self.roles.get(p.name) == "attaque de la surface":
                self.add("à l'arrivée du centre : vitesse, attaquant de surface (m/s)", p.velocity.length())

    def _close(self, outcome: str) -> None:
        self.count[f"issue : {outcome}"] += 1
        if outcome != "centre":
            self.count["sans centre : " + ("une cible au moins" if self.episode.get("had_target") else "aucune cible")] += 1
        self.episode = None

    def finish(self, trace) -> None:
        if self.episode is not None:
            self._close(self.episode.get("outcome", "autre (faute, sortie, duel)"))
        shots = [(e.team, e.minute * 60.0, e.outcome) for e in trace.shots if e.origin != "penalty"]
        for team, t in self.crosses:
            after = [s for s in shots if s[0] == team and t < s[1] <= t + SHOT_AFTER_CROSS_S]
            self.count["centres suivis d'un tir (5 s)"] += bool(after)
            self.count["centres suivis d'un but (5 s)"] += any(s[2] == "but" for s in after)
        self._first_contacts(trace)
        # tirs et buts de la tête, toutes situations (ticket 43i) : tête « tir » et le tir du même joueur au même instant
        headed = {(h.player, round(h.minute * 60.0, 3)) for h in trace.headers if h.gesture == "tir"}
        self.count["tirs de la tête"] += len(headed)
        for h in trace.headers:  # par distance au but (réserve A2 de l'expert au 43i)
            if h.gesture == "tir":
                goal_x = PITCH_LENGTH_M if h.team == "home" else 0.0
                far = math.hypot(h.x - goal_x, h.y - PITCH_WIDTH_M / 2.0) >= decision.HEADER_SHOT_RANGE_M
                self.count["tirs de la tête à 16 m ou plus" if far else "tirs de la tête à moins de 16 m"] += 1
        self.count["buts de la tête"] += sum(e.outcome == "but" and (e.player, round(e.minute * 60.0, 3)) in headed
                                             for e in trace.shots)
        self.count["tirs, origine centre"] += sum(e.origin == "centre" for e in trace.shots)
        self.count["buts, origine centre"] += sum(e.origin == "centre" and e.outcome == "but" for e in trace.shots)
        self.count["buts"] += trace.home_goals + trace.away_goals


    def _first_contacts(self, trace) -> None:
        """Premier contact après chaque centre (ticket v2-realisme/43f), lu dans la trace : première tête (`headers`,
        geste du 15c1) ou premier contrôle (`receptions`) dans les `CROSS_CONTACT_WINDOW_S` qui suivent ; à égalité, la
        tête (un amorti de la tête est suivi de son contrôle). Gardien, coéquipier du centreur ou défenseur."""
        touches = sorted([(h.minute * 60.0, 0, h.team, "", "tête", h.gesture) for h in trace.headers]
                         + [(r.minute * 60.0, 1, r.team, r.poste, "pied", None) for r in trace.receptions])
        for team, t in self.crosses:
            first = next((x for x in touches if t < x[0] <= t + CROSS_CONTACT_WINDOW_S), None)
            if first is None:
                self.count["premier contact : aucun en 4 s (sortie, ballon libre)"] += 1
                continue
            _, _, who, poste, part, gesture = first
            if poste == "GK":
                kind = "gardien"
            else:
                side = "attaquant" if who == team else "défenseur"
                kind = f"{part}, {side}"  # pied : tout contrôle hors tête (pied, poitrine)
                if part == "tête":
                    self.count[f"tête au premier contact, {side} : geste {gesture}"] += 1
            self.count[f"premier contact : {kind}"] += 1


def fingerprint(trace) -> str:
    """Empreinte d'un match : score, tirs, fautes, remises en jeu et hors-jeu (moteur inchangé, critère du 31a)."""
    key = repr((trace.home_goals, trace.away_goals, trace.shots, trace.fouls, trace.restarts, trace.offsides))
    return hashlib.sha256(key.encode()).hexdigest()


def play(i: int, duration_minutes: float = 90.0, probe: bool = True) -> dict:
    """Un match du banc (graine `AUDIT_SEED + i`), relevé ou non."""
    clubs = load_clubs(CLUBS_PATH, "Ligue 1")
    collector = CrossProbe()
    restore = collector.install() if probe else (lambda: None)
    try:
        random.seed(AUDIT_SEED + i)
        home, away = clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)]
        trace = match.simulate_match(home, away, duration_minutes=duration_minutes,
                                     observer=lambda now, players, ball, _s: collector.on_tick(now, players, ball))
    finally:
        restore()
    collector.finish(trace)
    return {"match": i, "affiche": f"{home.name} {trace.home_goals}-{trace.away_goals} {away.name}",
            "empreinte": fingerprint(trace), "compteurs": dict(collector.count), "valeurs": collector.values}


def aggregate(results: list[dict]) -> dict:
    count: Counter[str] = Counter()
    values: dict[str, list[float]] = {}
    for r in results:
        count.update(r["compteurs"])
        for k, v in r["valeurs"].items():
            values.setdefault(k, []).extend(v)
    n = len(results)
    out: dict = {"matchs": n}
    per_team = 2 * n
    out["entrées dans la zone, par équipe et par match"] = count["entrées dans la zone"] / per_team
    out["temps dans la zone, par équipe et par match (s)"] = \
        (count["temps dans la zone (s) : home"] + count["temps dans la zone (s) : away"]) / per_team
    out["centres joués, par équipe et par match"] = count["centres joués"] / per_team
    out["centres réussis (part)"] = count["centres réussis"] / max(1, count["centres joués"])
    out["centres suivis d'un tir en 5 s (part)"] = count["centres suivis d'un tir (5 s)"] / max(1, count["centres joués"])
    out["buts sur centre (part des buts)"] = count["buts, origine centre"] / max(1, count["buts"])
    out["tirs de la tête par match"] = count["tirs de la tête"] / max(1, n)  # 43i
    out["tirs de la tête à 16 m ou plus, par match"] = count["tirs de la tête à 16 m ou plus"] / max(1, n)
    out["buts de la tête (part des buts)"] = count["buts de la tête"] / max(1, count["buts"])
    for k, v in sorted(values.items()):
        out[f"{k} : moyenne"] = sum(v) / len(v)
        if len(v) >= 4 and any(t in k for t in (" : ligne du hors-jeu", "écart à la ligne", " : avant-dernier défenseur",
                                                 " : porteur (m)", "recul de l'avant-dernier",
                                                 "mêmes passages", "avancée du porteur",
                                                 "distance au point visé")):  # distribution (31b0 ; 43g)
            q1, med, q3 = statistics.quantiles(v, n=4)
            out[f"{k} : quartiles"] = f"{q1:.1f} / {med:.1f} / {q3:.1f} (n = {len(v)})"
    for prefix in ("coéquipiers dans la surface : ", "coéquipiers à la lisière : ", "issue : "):
        total = sum(c for k, c in count.items() if k.startswith(prefix))
        for k, c in sorted(count.items()):
            if k.startswith(prefix):
                out[f"{k} (part)"] = c / max(1, total)
    moments = ("à l'entrée", "1 s après l'entrée", "2 s après l'entrée", "3 s après l'entrée", "au départ du centre")
    for prefix in [f"{m} : {what}" for m in moments for what in ("attaquant ", "attaquant, rôle ", "ligne tenue par ")]:
        total = sum(c for k, c in count.items() if k.startswith(prefix))
        for k, c in sorted(count.items()):
            if k.startswith(prefix):
                out[f"{k} (part)"] = c / max(1, total)
    for prefix in ("raison : ", "décision : ", "sans centre : ", "premier contact : ",  # premier contact : 43f
                   "tête au premier contact, attaquant : ", "tête au premier contact, défenseur : ",
                   "tête d'attaquant au premier contact : geste ",  # diagnostic de la tête : 43h
                   "tête d'attaquant au premier contact, amorti : cause : ",
                   "tête d'attaquant au premier contact, amorti : meilleur jeu au pied : ",
                   "tête d'attaquant au premier contact, laisser descendre : issue : "):  # 43i
        total = sum(c for k, c in count.items() if k.startswith(prefix))
        for k, c in sorted(count.items()):
            if k.startswith(prefix):
                out[f"{k} (part)"] = c / max(1, total)
    for k, c in sorted(count.items()):  # zones de la surface occupées au départ du centre (ticket v2-realisme/31c)
        if k.startswith("au départ du centre : zone occupée : "):
            out[f"{k} (part des centres)"] = c / max(1, count["centres joués"])
    out["compteurs"] = dict(sorted(count.items()))
    return out


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("matchs", type=int, nargs="?", default=10)
    parser.add_argument("--processus", type=int, default=1)
    parser.add_argument("--debut", type=int, default=0)
    parser.add_argument("--json")
    args = parser.parse_args(argv)
    check_series(args.debut, args.matchs)
    workers = max(1, min(args.processus, args.matchs))
    expected = args.matchs * SECONDS_PER_MATCH / (1 if workers == 1 else workers * PARALLEL_EFFICIENCY) / 60.0
    print(f"{args.matchs} matchs, {workers} processus : environ {expected:.0f} min", flush=True)
    started = time.perf_counter()
    indices = range(args.debut, args.debut + args.matchs)
    if workers == 1:
        results = [play(i) for i in indices]
    else:
        with ProcessPoolExecutor(workers) as pool:
            results = list(pool.map(play, indices))
    for r in results:
        print(f"  {r['match']:3d} {r['affiche']}  centres {r['compteurs'].get('centres joués', 0)}", flush=True)
    out = aggregate(results)
    out["durée (min)"] = (time.perf_counter() - started) / 60.0
    for k, v in out.items():
        if k != "compteurs":
            print(f"{k} : {v:.3f}" if isinstance(v, float) else f"{k} : {v}")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump({"série": out, "matchs": results}, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
