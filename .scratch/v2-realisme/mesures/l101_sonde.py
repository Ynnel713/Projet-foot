r"""`L101`, étape 1 (aucun code moteur) : sur une passe adverse que le gardien toucherait le premier, que fait-il ?
Épisode : une passe adverse, du départ à la première prise de balle. À chaque pas, premier instant où chaque joueur peut toucher le
ballon sur son vrai vol (freinage, hauteur, rebonds : `freinage.step_velocity`, `hauteur.step_height`), à portée de jambe et à une
hauteur qu'il atteint. Épisode « gagnable » : au départ de la passe, le gardien touche le ballon avant tout adversaire (passeur exclu) et tout
partenaire, à `MAX_FROM_GOAL_M` ou moins de son but. Relevé à chaque pas : état du gardien, cause quand il ne sort pas, recul.
Aucun tirage, aucun changement (empreintes comparées au moteur sans sonde). À lancer depuis le dossier du moteur mesuré :
  ... l101_sonde.py cas F.json (vol prévu contre vol réel, épisodes à relire à la main) ; jouer 100 --sortie F.json [--empreintes E.json] ; lire F.json"""
from __future__ import annotations

import os
import sys

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "src")]
import scripts.processus  # noqa: E402,F401  un processus léger par match
import argparse  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import random  # noqa: E402
import statistics  # noqa: E402
import time  # noqa: E402
from collections import Counter, defaultdict  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from dataclasses import replace  # noqa: E402

from ligue1sim.clubs import load_clubs  # noqa: E402
from ligue1sim.season import CLUBS_PATH  # noqa: E402
from scripts.mesure_valeur_conduites import AUDIT_SEED, fingerprint  # noqa: E402
from v2engine import anticipation, cerveau, freinage, gardien, hauteur, match, portee  # noqa: E402
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2, in_penalty_area  # noqa: E402
from v2engine.movement import _crossing, _gap_m, reachable_speed_mps  # noqa: E402  modèle du `L164d`, le même dans les deux moteurs

STEP_S, HORIZON_S = 0.1, 9.0
SHARE = 15.0  # une cause compte si la borne basse de sa part dans B dépasse 15 %
MAX_FROM_GOAL_M = 45.0  # la plus grande distance de sortie du moteur (Rushing Out 90)
GATE = "ballon jugé hors de portée (plus de 15 m, un partenaire plus près)"
GRANTED = "la course lui est accordée"
PASSER, CUT, TARGET = "refus dû au seul passeur", "un adversaire coupe (au contact)", "jugée au point visé (avance ou distance)"
DATED = "now_s" in gardien.race.__code__.co_varnames  # moteur qui connaît les moments où un joueur ne peut pas toucher le ballon
AT_FEET_M = 5.0  # au plus : ballon qui vient à lui, sans course


def own_area(team: str, place: Vec2) -> bool:
    return in_penalty_area("away" if team == "home" else "home", place)  # la surface que l'adversaire attaque


class Track(list):
    stops = False  # il s'arrête sur le terrain, au dernier point (`anticipation.BallTrack.stops`)


def path(ball) -> Track:
    """Vrai vol du ballon : (instant, place, hauteur du bas) jusqu'à la sortie du terrain, l'arrêt (`stops`) ou l'horizon."""
    out, place, speed, z, vz, t = Track([(0.0, ball.position, ball.z)]), ball.position, ball.velocity, ball.z, ball.vz, 0.0
    while t < HORIZON_S and (speed.length() > 0.2 or z > 0.0):
        flying = z > 0.0 or vz > 0.0
        place = place + speed * STEP_S
        speed = freinage.step_velocity(speed, STEP_S, flying)
        height = hauteur.step_height(z, vz, STEP_S)
        z, vz, speed, t = height.z, height.vz, speed * height.horizontal_keep, t + STEP_S
        if not (0.0 <= place.x <= PITCH_LENGTH_M and 0.0 <= place.y <= PITCH_WIDTH_M):
            return out
        out.append((t, place, z))
    out.stops = speed.length() <= 0.2 and z <= 0.0
    return out


def ceiling_m(player, place: Vec2) -> float:
    """Plafond du moteur (`match._contact_ceiling`) : mains du gardien si le POINT est dans sa surface, sinon tête en saut."""
    size, jump = portee.player_height_m(player), portee.player_jump_m(player)
    if player.poste == "GK" and own_area(player.team, place):
        return portee.keeper_hands_ceiling(size, jump)
    return portee.field_ceiling_m(size, jump)


def within(player, start: Vec2, end: Vec2, t0: float, t1: float, reach: float) -> float | None:
    """Premier instant de `t0` à `t1` où `player`, lancé ou non, a à `reach` de lui le ballon qui va de `start` à `end` (calcul du
    moteur d'après le L101, `movement.first_within_s`, recopié pour servir aux deux moteurs)."""
    def gap(t: float) -> float:
        return _gap_m(player, start + (end - start) * ((t - t0) / (t1 - t0)), t) - reach
    before, after, low, high = gap(t0), gap(t1), t0, t1
    if before <= 1e-9:
        return t0
    if after > 1e-9:
        closing = start.distance_to(end) + 2.0 * max(player.velocity.length(), reachable_speed_mps(player)) * (t1 - t0)
        found = _crossing(gap, t0, t1) if min(before, after) < closing else None
        if found is None:
            return None
        low, high = found
    for _ in range(12):
        middle = 0.5 * (low + high)
        low, high = (low, middle) if gap(middle) <= 1e-9 else (middle, high)
    return high


def held_s(player, ball, now_s: float) -> tuple[float, float]:
    """Temps (s) avant que `player` puisse toucher le ballon (écarté, contrôle raté, déséquilibré, à terre), et temps à terre."""
    down = max(0.0, ball.down_until_s.get(player.name, 0.0) - now_s)
    return max(down, *(getattr(ball, k).get(player.name, 0.0) - now_s for k in ("offside_out_until", "control_ban_until_s", "unsettled_until_s"))), down


def first_touch(player, track, reach: float, leaving: bool = False, held: tuple[float, float] = (0.0, 0.0)) -> tuple[float, Vec2] | None:
    """Premier instant et lieu où `player` a le ballon à `reach`, à une hauteur qu'il atteint ; ballon arrêté : dès qu'il l'atteint.
    `leaving` : le passeur, compté une fois sa passe sortie de sa portée, comme `match._contacts`. `held` : `held_s`."""
    wait, down = held
    if down > 0.0:
        player = replace(player, velocity=Vec2(0.0, 0.0))
    before, top = None, max(player.velocity.length(), reachable_speed_mps(player))
    for t, place, z in track:
        if leaving:
            leaving = player.position.distance_to(place) < match.CONTROL_RADIUS_M
        elif before is None:
            if wait <= 0.0 and player.position.distance_to(place) <= reach and z <= ceiling_m(player, place):
                return t, place
        elif t > wait:
            t0, start, z0 = before
            if t0 < wait:
                share = (wait - t0) / (t - t0)
                t0, start, z0 = wait, start + (place - start) * share, z0 + share * (z - z0)
            hit = within(player, start, place, t0 - down, t - down, reach) if player.position.distance_to(place) <= t * top + reach + start.distance_to(place) else None
            hit = None if hit is None else hit + down
            for when in () if hit is None else (hit, t):
                share = (when - t0) / (t - t0)
                where = start + (place - start) * share
                if z0 + share * (z - z0) <= ceiling_m(player, where) and (when == hit or _gap_m(player, where, when - down) <= reach + 1e-9):
                    return when, where
        before = (t, place, z)
    t, place, z = track[-1]
    if not track.stops:
        return None  # sorti du terrain, ou encore en vol à l'horizon
    t = max(t, wait, down + (player.position.distance_to(place) - reach) / top)
    while True:
        hit = within(player, place, place, t - down, t - down + STEP_S, reach)
        if hit is not None:
            return hit + down, place
        t += STEP_S


def reach_m(player, ball) -> float:
    """Portée du moteur (`match._ball_contacts`) : 1 m pour le receveur visé et ceux qui peuvent avoir lu la passe (équipe qui
    défend, gardien exclu : compté au plus juste, B n'en est que plus petite), `CONTROL_RADIUS_M` pour les autres."""
    if player.name == ball.receiver or (player.team != ball.last_pass_team and player.poste != "GK"):
        return portee.LEG_REACH_M
    return match.CONTROL_RADIUS_M


def arrivals(players, ball, track, now_s: float) -> dict[str, tuple[float, Vec2]]:
    """Premier contact possible de chacun, passeur compris une fois sa passe sortie de sa portée (règle du moteur)."""
    out = {p.name: first_touch(p, track, reach_m(p, ball), p.name == ball.released_by, held_s(p, ball, now_s)) for p in players}
    return {name: hit for name, hit in out.items() if hit is not None}


def lead(player, players, hits) -> tuple[float, float]:
    """Avance du gardien `player` sur le premier adversaire et sur le premier partenaire (s, 9 au plus)."""
    mine = hits[player.name][0]
    rivals = [hits[p.name][0] for p in players if p.name in hits and p.team != player.team]
    mates = [hits[p.name][0] for p in players if p.name in hits and p.team == player.team and p is not player]
    return min(9.0, min(rivals, default=99.0) - mine), min(9.0, min(mates, default=99.0) - mine)


def should_go(player, players, hits) -> bool:
    """Population B : il doit courir, premier au ballon avec sa marge, point à sa portée."""
    if player.name not in hits:
        return False
    rival, mate = lead(player, players, hits)
    place, note = hits[player.name][1], gardien.rushing_out(player)
    return rival >= gardien.rush_margin_s(note) and mate > 0.0 and place.distance_to(gardien.own_goal(player.team)) <= gardien.rush_max_from_goal_m(note)


def cause(player, ball, seen, players, engaged: bool, now_s: float) -> str:
    """Pourquoi le gardien ne sort pas, dans l'ordre des conditions du moteur."""
    if ball.shot_in_flight:
        return "tir en vol"
    if not (seen.ball_distance < cerveau.CHASE_RADIUS_M or cerveau.nearest_of_team(player, ball, players)):
        return GATE
    return refusal(player, ball, players, engaged, now_s)


def refusal(player, ball, players, engaged: bool, now_s: float) -> str:
    """Ce que dit la course du moteur, sans la condition des 15 m."""
    course = gardien.race(player, ball, players, engaged, **({"now_s": now_s} if DATED else {}))
    if course.rush:
        return GRANTED
    if course.point.distance_to(gardien.own_goal(player.team)) > gardien.rush_max_from_goal_m(gardien.rushing_out(player)):
        return "point visé trop loin de son but"
    if getattr(course, "cut", None) is not None:  # moteur d'avant le L101
        return "un adversaire coupe avant lui (avec sa marge)"
    return "avance au point visé sous sa marge"


def verdict(player, ball, players, engaged: bool, now_s: float) -> str:
    """La course du moteur au départ, sans la condition des 15 m, avec puis sans le passeur parmi les adversaires."""
    full = refusal(player, ball, players, engaged, now_s)
    if full == GRANTED:
        return GRANTED
    alone = refusal(player, ball, [p for p in players if p.name != ball.released_by], engaged, now_s)
    return PASSER if alone == GRANTED else CUT if alone.startswith("un adversaire") else TARGET


class Probe:
    def __init__(self):
        self.episodes, self.now, self.flying, self.passes, self.early = [], None, None, 0, Counter()
        self.course = {}  # dernière course calculée par le moteur
        self.states, self.open, self.exits, self.reads, self.pending, self.now_s = {}, {}, [], 0, [], 0.0
        self.bans, self.loose, self.dropped, self.early_rush = {}, {}, [], 0  # ballons touchés sans être tenus par un gardien, sorti ou non  # sorties sur tout ballon libre, départs par lecture de passe

    def race(self, real):
        def _race(player, *args, **more):
            self.course[player.name] = real(player, *args, **more)
            return self.course[player.name]
        return _race

    def keeper(self, real):
        def _keeper(player, ball, seen, players, minute, *args):
            engaged = player.name in ball.keeper_rushes
            out = real(player, ball, seen, players, minute, *args)
            before, self.states[player.name] = self.states.get(player.name), out.reason.split(" :")[0]
            self.reads += self.states[player.name] == gardien.INTERVENTION and before != gardien.INTERVENTION and not seen.is_receiver
            held = held_s(player, ball, minute * 60.0)[0]
            if self.states[player.name] == gardien.SORTIE and held > 1e-6:  # sort-il sur un contact prévu avant qu'il puisse toucher ?
                self.early_rush += self.course[player.name].keeper_s < held - 1e-6
            waiting = any(e["gardien"] == player.name for e, _ in self.pending)  # il vient de le toucher : même sortie
            if self.states[player.name] == gardien.SORTIE and player.name not in self.open and not waiting:
                self.open[player.name] = {"gardien": player.name, "équipe": player.team, "t": minute * 60.0, "dernier": ball.last_toucher, "passeur": ball.released_by, "demi-tour": False, "demi-tour après touche": False,
                                          "parcouru": 0.0, "place": (player.position.x, player.position.y)}
            elif player.name in self.open and self.states[player.name] == gardien.PLACEMENT:  # G3 : pas après son propre contact
                self.open[player.name]["demi-tour" if ball.last_toucher != player.name else "demi-tour après touche"] = True
            if ball.holder is not None or ball.last_pass_team in (None, player.team):
                return out
            key = (ball.released_by, ball.last_pass_team)
            if ball.released_by is None:  # ballon dévié ou mal contrôlé : ce n'est pas une passe
                self.close(None)
                return out
            if self.flying != key:  # une passe adverse vient de partir
                self.close(None)
                self.flying, self.hits, self.count = key, {}, 0
                if ball.shot_in_flight:
                    return out
                self.passes += 1
                self.track = path(ball)
                if first_touch(player, self.track, reach_m(player, ball), False, held_s(player, ball, minute * 60.0)) is not None:
                    self.hits = arrivals(players, ball, self.track, minute * 60.0)
                if player.name in self.hits:
                    (t, place), (rival, mate), goal, note = self.hits[player.name], lead(player, players, self.hits), gardien.own_goal(player.team), gardien.rushing_out(player)
                    if rival > 0.0 and mate > 0.0 and place.distance_to(goal) <= MAX_FROM_GOAL_M:
                        self.now = {"gardien": player.name, "équipe": player.team, "minute": minute, "t": t, "avance": rival, "avance partenaire": mate,
                                    "lieu": place.distance_to(goal), "dans la surface": own_area(player.team, place), "départ": player.position.distance_to(goal),
                                    "course": player.position.distance_to(place), "haut": max(z for _, _, z in self.track) > hauteur.AERIAL_THRESHOLD_M,
                                    "longueur": ball.position.distance_to(place), "receveur": ball.receiver is not None, "signalés": len(ball.offside_watch),
                                    "B": player.position.distance_to(place) > AT_FEET_M and should_go(player, players, self.hits),
                                    "sans condition": verdict(player, ball, players, engaged, minute * 60.0), "Rushing Out": note, "pas": [], "question": None, "délai": anticipation.reaction_delay_s(player), "après délai": None}
            k, self.count = self.count, self.count + 1  # un seul gardien défend : un appel par pas
            if self.now is not None:
                if k < len(self.track):  # vol prévu au départ contre vol réel, au même pas
                    self.now["écart de vol"] = max(self.now.get("écart de vol", 0.0), round(ball.position.distance_to(self.track[k][1]), 2))
                state, goal = out.reason.split(" :")[0], gardien.own_goal(player.team)
                why = "" if state in (gardien.SORTIE, gardien.INTERVENTION) else cause(player, ball, seen, players, engaged, minute * 60.0)
                if self.now["question"] is None and why != GATE:  # il se pose enfin la question : gagnerait-il encore ?
                    self.now["question"] = [round(k * STEP_S, 1), should_go(player, players, arrivals(players, ball, path(ball), minute * 60.0))]
                if self.now["après délai"] is None and k * STEP_S >= self.now["délai"] - 1e-9:  # passe lue : encore premier avec sa marge ?
                    self.now["après délai"] = should_go(player, players, arrivals(players, ball, path(ball), minute * 60.0))
                self.now["pas"].append((state, why, round(player.position.distance_to(goal), 2)))
            return out
        return _keeper

    def first(self, e: dict, players, ball, who) -> None:
        """Premier toucheur `who` d'une sortie ou d'un ballon B. Touché par le gardien sans être tenu : l'issue reste ouverte jusqu'au
        toucheur suivant (`gardé` faux s'il est adverse ; vrai s'il le tient, si un partenaire l'a, si le ballon sort ou s'arrête)."""
        e["issue"] = "personne" if who is None else "gardien" if who.name == e["gardien"] else "partenaire" if who.team == e["équipe"] else "adversaire"
        e["toucheur"], e["fin"], e["gardé"] = None if who is None else who.name, self.now_s, e["issue"] == "gardien"
        if e["gardé"] and ball.holder is None and ball.restart is None:
            self.pending.append((e, e["gardien"]))

    def settle(self, players, ball, scoring_team) -> None:
        """Issue finale des ballons que le gardien a touchés sans les tenir."""
        for item in list(self.pending):
            e, name = item
            who = next((p for p in players if p.name == (ball.holder or ball.last_toucher)), None)
            if ball.holder is None and ball.restart is None and not scoring_team and (who is None or who.name == name):
                continue
            conceded = scoring_team and scoring_team != e["équipe"]
            e["gardé"] = not conceded and (who is None or who.team == e["équipe"])
            self.pending.remove(item)

    def exits_end(self, now_s, players, ball, scoring_team) -> None:
        """Fin d'une sortie : premier joueur qui touche le ballon libre pour lequel le gardien est sorti (une par ballon)."""
        for name, e in list(self.open.items()):
            runner = next((p for p in players if p.name == name), None)
            if runner is not None:  # distance réellement courue depuis le début de la sortie
                e["parcouru"] += math.dist(e["place"], (runner.position.x, runner.position.y))
                e["place"] = (runner.position.x, runner.position.y)
            over = ball.holder is not None or ball.restart is not None or scoring_team
            again = ball.released_by not in (None, e["passeur"]) or ball.released_by is None and e["passeur"] is not None  # rejoué par le même
            if ball.last_toucher == e["dernier"] and not over and not again:
                continue
            who = next((p for p in players if p.name == (ball.holder or ball.last_toucher)), None)
            stopped = ball.restart is not None or scoring_team  # le moteur efface alors le passeur : ce n'est pas un nouveau contact
            if ball.holder is None and ball.last_toucher == e["dernier"] and (stopped or not again):
                who = None  # sorti, arrêt de jeu : personne ne l'a touché
            keeper = next((p for p in players if p.name == name), None)
            self.first(e, players, ball, who)
            e["écart"] = None if keeper is None else round(keeper.position.distance_to(ball.position), 2)
            e["dans la surface"] = own_area(e["équipe"], ball.position)  # place du ballon à la fin de la sortie
            e["partenaire proche"] = keeper is not None and any(p.team == keeper.team and p is not keeper and p.position.distance_to(keeper.position) < 2.0 for p in players)
            e["parcouru"] = round(e["parcouru"], 2)
            self.exits.append(e)
            del self.open[name]

    def drops(self, now_s, players, ball, scoring_team) -> None:
        """Ballon qu'un gardien touche sans le tenir : qui le touche ensuite, recule-t-il, sort-il (demande de Fred, 26/12/2026)."""
        for p in players:
            if p.poste != "GK":
                continue
            goal, ban = p.position.distance_to(gardien.own_goal(p.team)), ball.control_ban_until_s.get(p.name, 0.0)
            e = self.loose.get(p.name)
            if e is not None:
                e["distances"].append(round(goal, 2))
                e["sorti"] = e["sorti"] or self.states.get(p.name) == gardien.SORTIE
                over = ball.holder is not None or ball.restart is not None or bool(scoring_team)
                if over or ball.last_toucher != p.name:
                    who = next((q for q in players if q.name == (ball.holder or ball.last_toucher)), None)
                    if ball.holder is None and ball.last_toucher == p.name:
                        who = None
                    e["issue"] = "personne" if who is None else "gardien" if who is p else "partenaire" if who.team == p.team else "adversaire"
                    e["fin"], places = now_s, e.pop("distances")
                    e["recul"] = places[0] - min(places) >= 1.0
                    self.dropped.append(e)
                    del self.loose[p.name]
            if ban != self.bans.get(p.name, 0.0):
                self.bans[p.name] = ban
                if p.name not in self.loose and ban > now_s and ball.last_toucher == p.name and ball.holder is None and ball.restart is None and not scoring_team:
                    self.loose[p.name] = {"gardien": p.name, "équipe": p.team, "t": now_s, "sorti": False, "distances": [round(goal, 2)]}

    def watch(self, now_s, players, ball, scoring_team) -> None:
        self.now_s = now_s
        self.drops(now_s, players, ball, scoring_team)
        self.settle(players, ball, scoring_team)
        self.exits_end(now_s, players, ball, scoring_team)
        if self.flying is None:
            return
        over = ball.holder is not None or ball.restart is not None or scoring_team
        if ball.last_toucher != self.flying[0] or over:
            who = next((p for p in players if p.name == (ball.holder or ball.last_toucher) and (p.name != self.flying[0] or ball.holder == p.name)), None)
            if who is not None and who.name in self.hits:  # contrôle : personne ne touche avant son premier instant possible
                late = self.count * STEP_S - self.hits[who.name][0]
                self.early["touché"] += 1
                self.early["plus de 0,2 s avant l'instant prévu"] += late < -0.2 - 1e-9
            if self.now is not None and self.now["pas"]:
                self.first(self.now, players, ball, who)
            self.close(who)

    def close(self, who) -> None:
        if self.now is not None and self.now["pas"]:
            e = self.now
            if "issue" not in e:  # autre passe ou ballon dévié avant tout toucheur connu
                e["issue"], e["toucheur"], e["fin"], e["gardé"] = "personne", None, self.now_s, False
            self.episodes.append(e)
        self.now, self.flying, self.hits = None, None, {}


def play(i: int, bare: bool = False) -> dict:
    clubs, probe, real = load_clubs(CLUBS_PATH, "Ligue 1"), Probe(), cerveau._keeper
    cerveau._keeper = real if bare else probe.keeper(real)  # `bare` : sans sonde, pour la neutralité
    race = gardien.race
    if not bare:
        gardien.race = probe.race(race)
    started = time.process_time()
    try:
        random.seed(AUDIT_SEED + i)
        trace = match.simulate_match(clubs[(2 * i) % len(clubs)], clubs[(2 * i + 1) % len(clubs)], duration_minutes=90.0, observer=None if bare else probe.watch)
    finally:
        cerveau._keeper, gardien.race = real, race
    spent = time.process_time() - started
    for e in probe.exits + probe.episodes + probe.dropped:  # suites : tir adverse dans les 5 s, but adverse dans les 15 s
        e["tir"] = any(x.team != e["équipe"] and 0.0 <= x.minute * 60.0 - e["fin"] <= 5.0 for x in trace.shots)
        e["but"] = any(x.team != e["équipe"] and 0.0 <= x.minute * 60.0 - e["fin"] <= 15.0 for x in trace.goals)
    return {"match": i, "moteur": os.getcwd(), "processeur": spent, "daté": DATED, "nu": bare, "empreinte": fingerprint(trace), "passes": probe.passes, "contrôle": dict(probe.early), "épisodes": probe.episodes,
            "tirs": len(trace.shots), "buts": len(trace.goals), "sorties": probe.exits, "relâchés": probe.dropped, "sorties trop tôt": probe.early_rush, "départs par lecture": probe.reads}


def went(e) -> bool:
    return any(p[0] in (gardien.SORTIE, gardien.INTERVENTION) for p in e["pas"])


def compare(before: str, after: str) -> None:
    """Avant contre après, mêmes graines : parts sur la population B et sorties par match, intervalle à 95 % par tirage des matchs.
    « Gardé » : touché le premier par le gardien et non repris par un adversaire au toucher suivant."""
    sides = []
    for path_ in (before, after):
        with open(path_, encoding="utf-8") as f:
            sides.append({g["match"]: g for g in json.load(f)})
    engines = [sorted({g["moteur"] for g in s.values()}) for s in sides]
    print(f"avant : {engines[0]} ; après : {engines[1]} ; matchs d'un seul côté, écartés : {len(set(sides[0]) ^ set(sides[1]))}")
    ids = sorted(set(sides[0]) & set(sides[1]))
    n, rng = len(ids), random.Random(101)
    picks = [rng.choices(range(n), k=n) for _ in range(4000)]
    for g in (g for s in sides for g in s.values()):  # filtre du ticket : ballon sorti avant que le gardien puisse le toucher
        for e in g["épisodes"]:
            e["B"] = e["B"] and not (e["issue"] == "personne" and len(e["pas"]) * STEP_S < e["t"])

    def everyone(e) -> bool:
        return True

    def real(e) -> bool:  # le gardien est vraiment parti (même seuil que K2) ; une sortie d'un instant ne se voit pas
        return e["parcouru"] >= 1.0

    def back(e, after_delay: bool = False) -> bool:
        spots = [p[2] for p in e["pas"]][math.ceil(e["délai"] / STEP_S - 1e-9) if after_delay else 0:]
        return bool(spots) and spots[0] - min(spots) >= 1.0
    ratios = {"K1, B gardé par le gardien": (everyone, lambda e: e["gardé"]), "  B touché le premier par le gardien": (everyone, lambda e: e["issue"] == "gardien"),
              "K2, B, il recule d'au moins 1 m": (everyone, back), "  B gagnable après le délai : il recule ensuite": (lambda e: bool(e["après délai"]), lambda e: back(e, True)),
              "K3, B, parti, il garde le ballon": (went, lambda e: e["gardé"]),
              "contrôle, B encore gagnable après le délai : il part": (lambda e: bool(e["après délai"]), went),
              "B, l'adversaire prend le ballon": (everyone, lambda e: e["issue"] == "adversaire"),
              "B, tir adverse dans les 5 s": (everyone, lambda e: e["tir"]), "B, but adverse dans les 15 s": (everyone, lambda e: e["but"])}

    def line(name: str, num: list, den: list | None, unit: float, guard: bool = False) -> None:
        def value(side: int, pick) -> float:
            total = sum(den[side][i] for i in pick) if den is not None else len(pick)
            return unit * sum(num[side][i] for i in pick) / total if total else 0.0
        draws = [(value(0, pick), value(1, pick)) for pick in picks]
        gaps, last = sorted(b - a for a, b in draws), sorted(b for _, b in draws)
        lo, hi = int(0.025 * len(gaps)), int(0.975 * len(gaps))
        a, b, note = value(0, range(n)), value(1, range(n)), ""
        if guard:  # bande DEC-155 : max(5 %, 1,96 erreur type de la différence appariée)
            band = max(0.05 * a, 1.96 * statistics.stdev(y - x for x, y in zip(num[0], num[1])) / math.sqrt(n))
            note = f" ; bande {band:.2f} : {'ALERTE' if b - a > band else 'tenue'}"
        print(f"  {name:56s} {a:6.2f} -> {b:6.2f} [{last[lo]:.2f} ; {last[hi]:.2f}] ; écart {b - a:+.2f} [{gaps[lo]:+.2f} ; {gaps[hi]:+.2f}]{note}")
    print(f"{n} matchs appariés ; ballons B : {[sum(e['B'] for i in ids for e in s[i]['épisodes']) for s in sides]}")
    for name, (among, test) in ratios.items():
        rows = [[[e for e in s[i]["épisodes"] if e["B"] and among(e)] for i in ids] for s in sides]
        line(name + " (%)", [[sum(map(test, x)) for x in side] for side in rows], [[len(x) for x in side] for side in rows], 100.0)
    counts = {"sorties": everyone, "sorties, ballon touché le premier": lambda e: e["issue"] == "gardien", "sorties, ballon gardé": lambda e: e["gardé"],
              "sorties, touché puis perdu": lambda e: e["issue"] == "gardien" and not e["gardé"],
              "sorties d'au moins 1 m": real, "G1, perdues, sorties d'au moins 1 m": lambda e: real(e) and e["issue"] == "adversaire",
              "G1, suivies d'un tir adverse (5 s), au moins 1 m": lambda e: real(e) and e["tir"],
              "G1, suivies d'un but adverse (15 s), au moins 1 m": lambda e: real(e) and e["but"],
              "compte brut, sorties perdues (adversaire premier)": lambda e: e["issue"] == "adversaire",
              "  dont battu à moins de 2 m du ballon": lambda e: e["issue"] == "adversaire" and e["écart"] is not None and e["écart"] < 2.0,
              "compte brut, suivies d'un tir adverse (5 s)": lambda e: e["tir"], "compte brut, suivies d'un but adverse (15 s)": lambda e: e["but"],
              "sorties laissées au partenaire": lambda e: e["issue"] == "partenaire", "partenaire à moins de 2 m à la fin": lambda e: e["partenaire proche"],
              "G3, demi-tours": lambda e: e["demi-tour"], "demi-tours après sa propre touche": lambda e: e["demi-tour après touche"], "sorties finies hors de la surface": lambda e: not e["dans la surface"]}
    for name, test in counts.items():
        line(name + " (par match)", [[sum(map(test, s[i]["sorties"])) for i in ids] for s in sides], None, 1.0, name.startswith(("G", "compte brut")))
    others = [[[e for e in s[i]["épisodes"] if not e["B"]] for i in ids] for s in sides]
    line("ballons gagnables hors B, gardés (%)", [[sum(e["gardé"] for e in x) for x in side] for side in others], [[len(x) for x in side] for side in others], 100.0)
    line("départs par lecture de passe (par match)", [[s[i]["départs par lecture"] for i in ids] for s in sides], None, 1.0)
    drops = {"ballons touchés sans être tenus": everyone, "  repris par l'adversaire": lambda e: e["issue"] == "adversaire", "  il recule d'au moins 1 m": lambda e: e["recul"],
             "  il sort dessus": lambda e: e["sorti"], "  tir adverse dans les 5 s": lambda e: e["tir"], "  but adverse dans les 15 s": lambda e: e["but"]}
    for name, test in drops.items():
        line(name + " (par match)", [[sum(map(test, s[i]["relâchés"])) for i in ids] for s in sides], None, 1.0, name != "ballons touchés sans être tenus")
    for name in ("tirs", "buts"):
        line(f"{name} des deux équipes (par match)", [[s[i][name] for i in ids] for s in sides], None, 1.0)
    if all(g["daté"] for i in ids for g in [sides[1][i]]):  # sans objet pour l'ancien moteur, dont la course n'est pas un contact
        print(f"  nouveau moteur, pas de sortie décidés sur un contact qu'il ne peut pas encore faire : {sum(sides[1][i]['sorties trop tôt'] for i in ids)}")
    for i in ids:  # chaque échec du contrôle se relit
        for e in sides[1][i]["épisodes"]:
            if e["B"] and e["après délai"] and not went(e):
                print(f"  resté malgré tout : match {i}, {e['minute']:.1f} min, {e['gardien']}, avance {e['avance']:.2f} s, {dict(Counter(a + ', ' + b for a, b, _ in e['pas']))}, issue {e['issue']}")


def cost(before: list[str], after: list[str]) -> None:
    """G4 : temps processeur par match, sans sonde, apparié par match ; écart relatif et son intervalle (1,96 erreur type)."""
    sides = []
    for paths in (before, after):
        sides.append({})
        for path_ in paths:
            with open(path_, encoding="utf-8") as f:
                sides[-1].update({g["match"]: g for g in json.load(f)})
        assert all(g["nu"] for g in sides[-1].values()), "matchs joués avec la sonde"
    assert set(sides[0]) == set(sides[1])
    ratios = [math.log(sides[1][i]["processeur"] / sides[0][i]["processeur"]) for i in sorted(sides[0])]
    middle, error = statistics.mean(ratios), 1.96 * statistics.stdev(ratios) / math.sqrt(len(ratios))
    a, b = [statistics.mean(g["processeur"] for g in s.values()) for s in sides]
    print(f"G4, {len(ratios)} matchs sans sonde : {a:.1f} s -> {b:.1f} s de processeur par match ; écart {100 * math.expm1(middle):+.1f} % "
          f"[{100 * math.expm1(middle - error):+.1f} ; {100 * math.expm1(middle + error):+.1f}]")


def exits(path_: str) -> None:
    """Sorties à relire à la main."""
    with open(path_, encoding="utf-8") as f:
        rows = [(g["match"], e) for g in json.load(f) for e in g["sorties"]]
    print(f"{len(rows)} sorties ; issues {dict(Counter(e['issue'] + ('' if e['issue'] != 'gardien' else ', gardé' if e['gardé'] else ', perdu ensuite') for _, e in rows))} ; "
          f"demi-tour {sum(e['demi-tour'] for _, e in rows)}, tir {sum(e['tir'] for _, e in rows)}, but {sum(e['but'] for _, e in rows)}")
    for m, e in rows[:8] + [x for x in rows if x[1]["issue"] == "gardien" and not x[1]["gardé"]][:3]:
        print(f"  match {m}, {e['t'] / 60:.2f} min, {e['gardien']}, dernier {e['dernier']} : {e['issue']} ({e['toucheur']}) après {e['fin'] - e['t']:.1f} s, {e['parcouru']} m courus, à {e['écart']} m du ballon, "
              f"gardé {e['gardé']}, demi-tour {e['demi-tour']}, tir {e['tir']}, but {e['but']}")


def read(path_: str) -> None:
    with open(path_, encoding="utf-8") as f:
        games = json.load(f)
    all_ = [e for g in games for e in g["épisodes"]]
    n = len(games)
    print(f"{n} matchs ; passes adverses suivies {sum(g['passes'] for g in games) / n:.0f} par match ; gagnables par le gardien au départ {len(all_) / n:.1f} par match")

    def share(rows, key):
        c = Counter(key(e) for e in rows)
        return " ; ".join(f"{k} {100 * v / len(rows):.0f} %" for k, v in c.most_common())
    far = [e for e in all_ if e["course"] > AT_FEET_M]
    clear = [e for e in far if e["B"]]
    groups = {"tous": all_, "A. il doit courir (point à plus de 5 m de lui)": far,
              "B. parmi A, avance d'au moins sa marge et point à sa portée : il devrait sortir": clear,
              "B, hors de la surface": [e for e in clear if not e["dans la surface"]], "A sans B : course trop serrée ou trop loin": [e for e in far if e not in clear]}
    for name, rows in groups.items():
        if not rows:
            continue
        went = [next((k for k, p in enumerate(e["pas"]) if p[0] in (gardien.SORTIE, gardien.INTERVENTION)), None) for e in rows]
        back = [max(p[2] for p in e["pas"][:1]) - min(p[2] for p in e["pas"]) for e in rows]
        print(f"\n{name} : {len(rows) / n:.2f} par match")
        print(f"  issue : {share(rows, lambda e: e['issue'])}")
        print(f"  il part au ballon : jamais {100 * sum(w is None for w in went) / len(rows):.0f} %, dès le départ {100 * sum(w == 0 for w in went) / len(rows):.0f} %, "
              f"après {statistics.median([w * STEP_S for w in went if w] or [0.0]):.1f} s (médiane des autres)")
        print(f"  recul d'au moins 1 m vers son but avant la fin : {100 * sum(b >= 1.0 for b in back) / len(rows):.0f} % ; médiane {statistics.median(back):.1f} m")
        print(f"  au départ de la passe, la course du moteur sans la condition des 15 m : {share(rows, lambda e: e['sans condition'])}")
        print(f"  au départ de la passe, cause du moteur : {share(rows, lambda e: e['pas'][0][1] or 'il part')}")
        waits = Counter()
        for e in rows:
            for state, why, _ in e["pas"]:
                if why:
                    waits[f"{state}, {why}"] += 1
        total = sum(waits.values()) or 1
        for why, v in waits.most_common(7):
            print(f"    pas sans partir : {100 * v / total:4.0f} %  {why}")
        print(f"  médianes : avance {statistics.median(e['avance'] for e in rows):.1f} s, course {statistics.median(e['course'] for e in rows):.1f} m, "
              f"point à {statistics.median(e['lieu'] for e in rows):.1f} m du but, temps {statistics.median(e['t'] for e in rows):.1f} s, ballon haut {100 * statistics.mean(e['haut'] for e in rows):.0f} %")
    decide(games)


def cases(path_: str) -> None:
    with open(path_, encoding="utf-8") as f:
        games = json.load(f)
    rows = [(g["match"], e) for g in games for e in g["épisodes"]]
    gaps = sorted(e.get("écart de vol", 0.0) for _, e in rows)
    print(f"{len(rows)} épisodes ; écart entre le vol prévu et le vol réel (m) : médiane {gaps[len(gaps) // 2]}, 90e centile {gaps[int(0.9 * len(gaps))]}, maximum {gaps[-1]}")
    late = [len(e["pas"]) * STEP_S - e["t"] for _, e in rows if e["issue"] == "gardien"]
    print(f"pris par le gardien : {len(late)} ; instant réel moins premier instant possible (s) : médiane {statistics.median(late):.2f}, minimum {min(late):.2f}")
    checks = Counter()
    for g in games:
        checks.update(g["contrôle"])
    print(f"contrôle du premier contact, toutes passes à portée du gardien : {dict(checks)}")
    for m, e in [x for x in rows if x[1]["B"]][:14]:
        states = Counter(f"{a} {b}".strip() for a, b, _ in e["pas"])
        print(f"  match {m}, {e['minute']:.1f} min, {e['gardien']} : ballon à toucher à {e['t']:.1f} s, à {e['lieu']:.0f} m du but, course {e['course']:.1f} m, "
              f"avance {e['avance']:.1f} s, B {e['B']}, {e['sans condition']}, question {e['question']} ; {dict(states)} ; issue {e['issue']}, {e['toucheur']}, après {len(e['pas']) * STEP_S:.1f} s")


def decide(games: list) -> None:
    """Hypothèses de l'étape 1 sur la population B, intervalle à 95 % par tirage des matchs."""
    keep = [[e for e in g["épisodes"] if e["B"]] for g in games]
    tests = {"H1, la question vient trop tard": lambda e: e["question"] is None or not e["question"][1],
             "H2a, " + TARGET: lambda e: e["sans condition"] == TARGET, "H2b, " + CUT: lambda e: e["sans condition"] == CUT,
             "H2c, " + PASSER: lambda e: e["sans condition"] == PASSER, "course accordée d'emblée": lambda e: e["sans condition"] == GRANTED,
             "encore gagnable après son temps de réaction": lambda e: bool(e["après délai"]),
             "ne part jamais au ballon": lambda e: all(p[0] not in (gardien.SORTIE, gardien.INTERVENTION) for p in e["pas"]),
             "recule d'au moins 1 m": lambda e: e["pas"][0][2] - min(p[2] for p in e["pas"]) >= 1.0,
             "l'adversaire prend le ballon": lambda e: e["issue"] == "adversaire"}
    rng, n = random.Random(101), len(keep)
    print(f"\nPopulation B : {sum(map(len, keep))} ballons en {n} matchs")
    for name, test in tests.items():
        a, b = [sum(map(test, rows)) for rows in keep], [len(rows) for rows in keep]
        draws = []
        for _ in range(2000):
            pick = rng.choices(range(n), k=n)
            draws.append(100 * sum(a[i] for i in pick) / max(1, sum(b[i] for i in pick)))
        draws.sort()
        verdict = "" if not name.startswith("H") else " : COMPTE" if draws[50] > SHARE else " : NÉGLIGEABLE" if draws[1949] < SHARE else " : AMBIGUË"
        print(f"  {name:52s} {100 * sum(a) / max(1, sum(b)):5.1f} % [{draws[50]:.1f} ; {draws[1949]:.1f}]{verdict}")


def main() -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action", required=True)
    p = sub.add_parser("jouer")
    p.add_argument("matchs", type=int)
    p.add_argument("--debut", type=int, default=0)
    p.add_argument("--processus", type=int, default=18)
    p.add_argument("--sortie", required=True)
    p.add_argument("--empreintes")
    p.add_argument("--nu", action="store_true", help="sans sonde : empreintes de référence")
    sub.add_parser("lire").add_argument("serie")
    sub.add_parser("cas").add_argument("serie")
    sub.add_parser("sorties").add_argument("serie")
    p = sub.add_parser("durée")
    p.add_argument("--avant", nargs="+", required=True)
    p.add_argument("--apres", nargs="+", required=True)
    p = sub.add_parser("comparer")
    p.add_argument("avant")
    p.add_argument("apres")
    args = parser.parse_args()
    if args.action in ("lire", "cas", "sorties"):
        {"lire": read, "cas": cases, "sorties": exits}[args.action](args.serie)
        return 0
    if args.action == "durée":
        cost(args.avant, args.apres)
        return 0
    if args.action == "comparer":
        compare(args.avant, args.apres)
        return 0
    t0 = time.time()
    with ProcessPoolExecutor(min(args.processus, args.matchs)) as pool:
        games = list(pool.map(play, range(args.debut, args.debut + args.matchs), [args.nu] * args.matchs))
    with open(args.sortie, "w", encoding="utf-8") as f:
        json.dump(games, f, ensure_ascii=False)
    print(f"{len(games)} matchs en {time.time() - t0:.0f} s, moteur {os.getcwd()}")
    if args.empreintes:
        with open(args.empreintes, encoding="utf-8") as f:
            known = {m["match"]: m["empreinte"] for m in json.load(f)}
        print(f"empreintes identiques {sum(known.get(g['match']) == g['empreinte'] for g in games)} sur {len(games)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
