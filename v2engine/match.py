"""Orchestration d'un match V2, Phase 1 (déplacement, docs/PLAN_V2.md) : place les 22 titulaires
réels d'un match sur un terrain 2D et les fait bouger -- vers leur position de formation, ou vers
le ballon s'ils en sont proches (IA placeholder volontairement simpliste, D-V08 ; la vraie prise
de décision vient en Phase 5+). Calcule une trace complète du match une fois (voir `trace.py`,
D-V04) ; un rendu, pas encore construit, la rejouera ensuite. Une seule fonction pour le mode
"regardé" et le mode "tout simuler sans regarder" (D-V05) : seul le rendu, en aval, est optionnel
-- rien ici ne dépend de si le match sera affiché."""

from __future__ import annotations

import math
import random
from collections.abc import Callable
from dataclasses import dataclass, replace

from ligue1sim.clubs import Club
from ligue1sim.lineup import Lineup, pick_best_formation
from ligue1sim.pitch_geometry import GOAL_HEIGHT_M, GOAL_WIDTH_M

from v2engine.condition import effective_rating, intrinsic_rating
from v2engine.trace import (ARRET, BUT, CONTRE, CONTROLE_RATE, DUEL_EPAULE, FAUTE, HORS_JEU, PASSE, PERTE, REMISE,
                            TOUCHE_LONGUE, EventLog)
from v2engine.trace import TIR as TIR_EVENT  # `TIR` est le flux aléatoire des tirs (v2engine.flux)
from v2engine.anticipation import (ARRIVAL_EPSILON_S, aerial_selection, pass_readers, reaction_delay_s,
                                   second_ball_player, second_ball_point)
from v2engine.ball_state import BallState, ShotFlight
from v2engine.bloc import Bloc, build_up_pressed, builds_up
from v2engine.danger import danger
from v2engine.evitement import avoid_teammates
from v2engine.duel import (AERIAL_DUEL_WINDOW_S, CONTACT_MIN_CLOSING_MPS, aerial_duel_probability, deflected_in_duel,
                           aerial_momentum_mps, resolve_aerial_duel, SHOULDER_COOLDOWN_S, SHOULDER_PUSH_M, SHOULDER_PUSH_STEPS,
                           after_contact_delay_s,
                           after_contact_speed_loss, contact_share, foul_severity, resolve_shoulder_duel, resolve_tackle,
                           shoulder_contact, should_attempt_tackle, defensive_urgency, tackle_attempt_factor,
                           best_placed_tackler)
from v2engine.flux import ARBITRAGE, DUEL as DUEL_FLUX, PASSE as PASSE_FLUX, PERCEPTION, TIR, seed_streams
from v2engine.formation import initial_positions
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2, clamp_to_pitch, in_penalty_area
from v2engine.movement import FACING_RUN_SPEED_MPS, PlayerState, step
from v2engine.cerveau import (BALLON_LIBRE, GOAL_CENTER_Y, OPPONENT_GOAL, RECEVEUR, Intention, nearest_field_player,
                              think)
from v2engine.perception_memory import MemoryReading, PerceptionMemory
from v2engine.scan import ScanTracker
from v2engine.vision import unseen
from v2engine.decision import (DECISION_INTERVAL_S, choose_action, dribble_lost, lane_closed_during_turn,
                               lost_carry_outcome, thinks_one_touch)
from v2engine.defense import (COUVERTURE, HOLE_DANGER_M, HOLE_FILLED_M, MARQUAGE, PRESSEUR, DefensiveRoles, line_exit,
                              own_goal)
from v2engine.occasion import ChanceTracker
from v2engine.offside import HESITATION_S, OFFSIDE_OUT_S, offside_at_pass, sees_the_flag_probability
from v2engine.possession import (BALL_STOPPED_MPS, DEFLECTION_RESTITUTION, MAX_PASS_MPS, MISS_RETRY_S, attempt_control, deflect,
                                 missed_control_velocity, pass_success_probability, pass_velocity, PRESSURE_RADIUS_M,
                                 orients_control, reception_delay_s, IDEAL_ARRIVAL_MPS)
from v2engine.added_time import GRACE_S, HARD_STOP_S, added_minutes, played_minute
from v2engine.roles import role_of
from v2engine import freinage, hauteur, portee
from v2engine.restart import (AERIEN, CORNER, FREE_KICK, KICKOFF, LONG_RESTART_M, PENALTY, PENALTY_CONVERSION, SOL,
                              award, exit_point, foul_restart, is_aerial, kickoff, restart_target)
from v2engine.shooting import (BLOCK_CHANCE, BLOCK_WIDTH_M, FLYING, HEADER_XG_FACTOR, HELD, OVER, PARRIED, SHANKED, SHOT_AIM_HEIGHT_M, WIDE,
                               block_reach_m, draw_shot_error, ground_strike_m, keeper_reach_m, line_height_m, neutral_xg,
                               occasion_quality, parry_velocity, post_shot_xg, save_outcome, shank_velocity, shot_error_sigma,
                               shot_probability)
from v2engine.situation import SituationTracker
from v2engine.transition import TransitionPlay
from v2engine.trace import (BallSnapshot, DecisionRecord, FoulEvent, MatchTrace, OffsideEvent, PlayerSnapshot, ShotEvent,
                            DepthCoverRecord, LineExitRecord, PressRecord, ReceptionEvent, RestartEvent, SituationRecord,
                            AerialSelectionEvent, AerialDuelEvent, HeaderEvent)
from v2engine.tete import (DEVIEE, TETE_AU_BUT, choose_header, clearance_direction, clearance_distance_m,
                           header_direction_sigma_rad, header_speed_mps, turned)
from v2engine.reception import DOS_AU_JEU, blind_reception, facing_to_goal_deg, open_facing, reception_type

# But adverse d'une équipe, par convention de ce moteur (voir `formation.initial_positions`,
# D-V03 : domicile attaque vers x=PITCH_LENGTH_M, extérieur vers x=0).
_OPPONENT_GOAL = OPPONENT_GOAL
# Vitesse d'un tir : celle de la passe la plus appuyée (pas de constante nouvelle), soit 30 m/s, 1 s pour 30 m.
SHOT_SPEED_MPS = MAX_PASS_MPS
# Tir en vol (ticket v2-realisme/05a, validé par délégation le 08/11/2026) : le ballon part vers son point d'arrivée
# (axe du but + écart d'exécution du 35b) et l'issue se lit sur son trajet : arrêt si le gardien l'atteint (05b), but
# entre les poteaux et sous la barre, sortie de but sinon. Seul chemin du tir en jeu depuis le 05h (plus de tirage du but
# au départ) ; le penalty garde sa conversion provisoire (`_play_penalty`).
# Origine d'un tir (ticket v2-collectif/28b, trace seulement, sans effet sur le jeu ; ordres de grandeur validés par
# délégation) : le tireur a « dribblé » s'il a porté le ballon plus de `DRIBBLE_ORIGIN_M` depuis son contrôle ; une
# passe reçue est « en profondeur » si elle a fait gagner au moins `DEEP_ORIGIN_M` vers le but, « en retrait » si elle
# en a fait perdre, « centre » si elle est arrivée en l'air.
DRIBBLE_ORIGIN_M = 5.0
DEEP_ORIGIN_M = 10.0

BALL_RADIUS_M = 0.11
PLAYER_RADIUS_M = 0.3
# Distance de contact ballon-joueur (Phase 2) : somme des deux rayons -- en dessous, un joueur
# peut tenter de contrôler le ballon (voir `possession.attempt_control`).
CONTROL_RADIUS_M = BALL_RADIUS_M + PLAYER_RADIUS_M
# Distance de contact direct (Phase 3) : en dessous, un adversaire du porteur peut tenter un
# tacle (voir `duel.should_attempt_tackle`) -- plus large que CONTROL_RADIUS_M (contact entre
# deux joueurs, pas entre un joueur et le ballon seul).
TACKLE_RADIUS_M = 1.5
# Portée du receveur visé d'une passe (ticket v2-realisme/18i, validé par le propriétaire le 12/11/2026) : il attend le
# ballon et tend la jambe, comme le défenseur qui contre un tir (`shooting.BLOCK_WIDTH_M`, jambe tendue plus ballon,
# même valeur reprise). Avec `CONTROL_RADIUS_M`, le ballon lui passait à côté (0,5 à 0,85 m) dans 8,6 % des passes
# courtes précises. Donnée réelle de la portée : non trouvée.
RECEIVER_REACH_M = BLOCK_WIDTH_M
# Portée du défenseur qui a lu la passe (`ball.readers`, ticket v2-realisme/18j, valeur recommandée et validée par
# délégation du propriétaire le 12/11/2026) : il court la couper et tend la jambe comme le receveur, même portée. Sans
# délai de réaction : la lecture (`anticipation.pass_readers`) exige déjà qu'il soit sur la trajectoire avant le ballon.
# Essai sur 12 matchs : passes chez l'adversaire 11,7 % (0,41 m) ; 13,3 % (0,7 m) ; 14,9 % (1,0 m), repère 15 à 20 %.
# Donnée réelle de la portée : non trouvée.
READER_REACH_M = RECEIVER_REACH_M
# Un duel par confrontation (v2-socle/03, validé le 25/10/2026) : un défenseur tente au plus un tacle
# tant qu'il reste à moins de CONFRONTATION_END_M du même porteur ; un tacle raté l'élimine
# FAILED_TACKLE_RECOVERY_S (temps pour se relever et se replacer). Durée réelle non trouvée : ordre de grandeur.
CONFRONTATION_END_M = 3.0
FAILED_TACKLE_RECOVERY_S = 1.5
# Pas de calcul du produit (validé le 29/10/2026, ticket v2-collectif/25) : le même pour l'écran (`api/routers/v2.py`)
# et pour le banc (`scripts/measure_v2.py`), pour que les chiffres mesurés décrivent le match regardé.
TICK_SECONDS = 0.1
TALONNADE = "talonnade"  # précision d'une passe en talonnade dans le journal (ticket v2-realisme/07e)
RELANCE_LONGUE = "relance longue"  # précision d'une relance longue en l'air (ticket v2-collectif/15a)
# Avantage (ticket v2-collectif/30, validé le 04/11/2026) : l'arbitre laisse jouer si l'équipe fautée garde le ballon
# là où il vaut au moins ADVANTAGE_DANGER_MIN sur la carte du danger (`danger.danger`, environ 60 m de son propre but
# et au-delà) ; il revient à la faute si elle le perd dans les ADVANTAGE_S secondes (« quelques secondes », loi 12 ;
# part réelle des avantages non trouvée).
ADVANTAGE_DANGER_MIN = 0.02
ADVANTAGE_S = 3.0


def _build_players(lineup: Lineup, team: str, positions: dict[str, Vec2]) -> list[PlayerState]:
    center = Vec2(PITCH_LENGTH_M / 2.0, PITCH_WIDTH_M / 2.0)
    states = []
    for player in lineup.players:
        pos = positions.get(player.name, center)
        states.append(
            PlayerState(
                name=player.name,
                team=team,
                poste=player.poste,
                position=pos,
                velocity=Vec2(0.0, 0.0),
                pace=intrinsic_rating(player, "Pace"),
                acceleration=intrinsic_rating(player, "Acceleration"),
                stamina=intrinsic_rating(player, "Stamina"),
                home_target=pos,
                radius_m=PLAYER_RADIUS_M,
                attributes=player.attributes,
                role=role_of(player.poste, player.categorie),
                facing=_facing_at_kickoff(pos, team),
                height_m=player.taille_fm / 100.0 if player.taille_fm is not None else None,  # 03a
            )
        )
    return states


def _facing_at_kickoff(position: Vec2, team: str) -> Vec2:
    """Cap de départ (ticket v2-realisme/07a) : vers le ballon au rond central ; au point central, vers le but adverse."""
    to_ball = Vec2(PITCH_LENGTH_M / 2.0, PITCH_WIDTH_M / 2.0) - position
    if to_ball.length() >= 1e-9:
        return to_ball.normalized()
    return Vec2(1.0, 0.0) if team == "home" else Vec2(-1.0, 0.0)


# Collision (ticket v2-realisme/11a, valeur recommandée et validée par délégation du propriétaire, 14/11/2026) : choc
# mou, coefficient de restitution nul : deux joueurs qui se heurtent perdent la vitesse qui les rapproche (ils ne
# rebondissent pas, ils ne se traversent pas) ; masses pondérées par Strength (`duel.contact_share`, ticket 11b). Chiffre réel : non
# trouvé (un contact d'épaule n'est ni un rebond ni un placage : choc mou, ordre de grandeur).
COLLISION_RESTITUTION = 0.0


def _resolve_player_collisions(players: list[PlayerState]) -> list[PlayerState]:
    """Écarte deux joueurs qui se chevauchent et retire à leur vitesse la composante qui les rapproche (ticket
    v2-realisme/11a : choc mou), le plus faible au contact (Strength, `duel.contact_share`, ticket 11b) étant le plus
    déplacé et le plus freiné : position et vitesse partagées selon la même part, quantité de mouvement conservée à
    masses pondérées. Rend les joueurs qui ont perdu un contact franc (ticket 12c : plus petite part, à égalité les
    deux, à plus de `CONTACT_MIN_CLOSING_MPS`), que `_unsettle` déséquilibre. ponytail : boucle O(n²) (22 joueurs
    -> 231 paires/tick) ; à optimiser (grille spatiale) si la performance du mode batch (NFR-V01) le justifie plus tard."""
    losers: list[PlayerState] = []
    for i in range(len(players)):
        for j in range(i + 1, len(players)):
            a, b = players[i], players[j]
            min_dist = a.radius_m + b.radius_m
            pa, pb = a.position, b.position
            # rejet rapide sans allouer : si un écart d'axe atteint déjà `min_dist`, la distance aussi (la quasi-totalité des paires)
            if abs(pb.x - pa.x) >= min_dist or abs(pb.y - pa.y) >= min_dist:
                continue
            delta = pb - pa
            dist = delta.length()
            if 0.0 < dist < min_dist:
                normal = delta.normalized()
                share_a = contact_share(a, b)  # part gagnée par A : il subit 1 - share_a, B subit share_a (11b)
                overlap = min_dist - dist
                a.position = clamp_to_pitch(a.position - normal * (overlap * (1.0 - share_a)))
                b.position = clamp_to_pitch(b.position + normal * (overlap * share_a))
                # vitesse de rapprochement le long de la normale (11a), répartie selon la même part (11b)
                relative = a.velocity - b.velocity
                closing = relative.x * normal.x + relative.y * normal.y
                if closing > 0.0:
                    impulse = normal * (closing * (1.0 + COLLISION_RESTITUTION))
                    a.velocity = a.velocity - impulse * (1.0 - share_a)
                    b.velocity = b.velocity + impulse * share_a
                    if closing > CONTACT_MIN_CLOSING_MPS:  # contact franc (12c) : le plus faible le perd
                        losers.extend(p for p, share in ((a, share_a), (b, 1.0 - share_a)) if share <= 0.5)
    return losers


def _unsettle(player: PlayerState, ball: BallState, now_s: float) -> None:
    """Contact perdu (ticket v2-realisme/12c) : `player` perd une part de sa vitesse et ne peut agir qu'après un délai,
    les deux réduits par Balance (`duel.after_contact_*`). Porteur : sa prochaine décision est repoussée ; sans
    ballon : il ne peut ni tacler ni contrôler pendant le délai. Délais non cumulés (le plus long l'emporte)."""
    player.velocity = player.velocity * (1.0 - after_contact_speed_loss(player))
    until = now_s + after_contact_delay_s(player)
    if ball.holder == player.name:
        ball.next_decision_s = max(ball.next_decision_s, until)
    else:  # champ propre, pas `control_ban_until_s` que la défense lit comme un contrôle raté (expert, passage 1)
        ball.unsettled_until_s[player.name] = max(ball.unsettled_until_s.get(player.name, 0.0), until)


def _shoulder_duels(players: list[PlayerState], ball: BallState, now_s: float, fouls: list[FoulEvent] | None) -> None:
    """Duels d'épaule à la course (ticket v2-realisme/11c) : sur un ballon libre en jeu, deux adversaires au contact,
    côte à côte, courant vers lui (`duel.shoulder_contact`) se disputent la position. Le perdant est décalé de
    `SHOULDER_PUSH_M` à l'opposé du gagnant puis perd le contact (12c, Balance) ; une charge fautive est sifflée tout de
    suite (ballon libre : pas d'avantage), coup franc pour l'équipe du perdant au lieu du contact. Le décalage est
    réparti sur `SHOULDER_PUSH_STEPS` pas (réserve A2 de l'expert) : il continue même si le ballon est repris."""
    if ball.shoulder_push:
        by_name = {p.name: p for p in players}
        for name, (step, left) in list(ball.shoulder_push.items()):
            if name in by_name:
                by_name[name].position = clamp_to_pitch(by_name[name].position + step)
            if left <= 1 or name not in by_name:
                del ball.shoulder_push[name]
            else:
                ball.shoulder_push[name] = (step, left - 1)
    if ball.holder is not None or ball.restart is not None or ball.shot_flight is not None:
        return
    for i in range(len(players)):
        for j in range(i + 1, len(players)):
            a, b = players[i], players[j]
            if a.team == b.team or abs(a.position.x - b.position.x) > 2.0 or abs(a.position.y - b.position.y) > 2.0:
                continue
            pair = (a.name, b.name) if a.name < b.name else (b.name, a.name)
            if ball.shoulder_until_s.get(pair, 0.0) > now_s or not shoulder_contact(a, b, ball.position):
                continue
            ball.shoulder_until_s[pair] = now_s + SHOULDER_COOLDOWN_S
            duel = resolve_shoulder_duel(a, b)
            winner, loser = duel.winner, duel.loser
            _log(ball, now_s, DUEL_EPAULE, winner.team, winner.name, duel.issue + (", faute" if duel.foul else ""),
                 loser.name)
            if duel.foul:
                event = FoulEvent(now_s / 60.0, winner.team, winner.name, loser.name, loser.position.x,
                                  loser.position.y, foul_severity(), "coup franc")
                _settle_advantage(ball, fouls)  # avantage en cours : acquis et tracé, comme `_foul` (réserve A1)
                _whistle(ball, event, players, now_s, fouls)
                return
            gap = loser.position - winner.position
            if gap.length() > 1e-9:
                ball.shoulder_push[loser.name] = (gap.normalized() * (SHOULDER_PUSH_M / SHOULDER_PUSH_STEPS),
                                                  SHOULDER_PUSH_STEPS)
            _unsettle(loser, ball, now_s)


def _goalkeeper(team: str, players: list[PlayerState]) -> PlayerState | None:
    """Gardien de `team`, ou `None` si l'effectif n'en compte aucun (cas synthétique sans
    gardien, voir docs/PLAN_V2.md Phase 1) -- `shooting.shot_probability` s'en accommode (repli
    neutre, jamais une erreur)."""
    return next((p for p in players if p.team == team and p.poste == "GK"), None)


def _clear_offside(ball: BallState) -> None:
    """Efface le signalement de la passe en cours. Le flottement des défenseurs (`hesitation`) n'est PAS effacé :
    celui qui a levé la main attend le sifflet, ou la fin du flottement, même si la passe est morte entre-temps
    (« play the whistle », directive du 28/10/2026). Il expire tout seul à `now_s + HESITATION_S`."""
    ball.offside_watch = set()


@dataclass
class LateSetPiece:
    """Fin de période (ticket v2-coach-et-gestion-de-match/03) : l'arbitre ne siffle pas tant qu'un corner, un coup
    franc ou un penalty accordé n'est pas joué ; l'action qui en découle va à son terme (prochain ballon mort ou
    changement de possession), `GRACE_S` au plus ; butoir `hard_stop_s` contre une chaîne de corners sans fin."""
    hard_stop_s: float = float("inf")
    team: str | None = None  # équipe du dernier coup de pied arrêté attendu
    grace_until_s: float | None = None

    def whistle(self, ball: BallState, players: list[PlayerState], now_s: float) -> bool:
        if now_s >= self.hard_stop_s:
            return True
        r = ball.restart
        if r is not None and r.kind in (CORNER, FREE_KICK, PENALTY):
            self.team, self.grace_until_s = r.team, None
            return False
        if self.team is None or r is not None:
            return True
        if self.grace_until_s is None:
            self.grace_until_s = now_s + GRACE_S
        holder_team = next((p.team for p in players if p.name == ball.holder), None)
        return now_s >= self.grace_until_s or holder_team not in (None, self.team)


def _award_offside_free_kick(ball: BallState, offender: PlayerState, players: list[PlayerState], now_s: float) -> None:
    """Coup franc indirect simplifié (ticket v2-collectif/23) : le ballon va au défenseur de champ le plus proche
    de l'endroit de la faute -- jamais au gardien, pour ne pas fabriquer une passe en retrait catastrophique. Le
    fautif est écarté de l'action `OFFSIDE_OUT_S` secondes, le temps qu'il recule (directive du propriétaire,
    28/10/2026). Pas de barrière ni de sortie de balle : le moteur n'a pas encore de coups de pied arrêtés."""
    defenders = [p for p in players if p.team != offender.team and p.poste != "GK"]
    if not defenders:  # effectif synthétique sans joueur de champ adverse : tout le monde peut tirer
        defenders = [p for p in players if p.team != offender.team]
    _clear_offside(ball)
    ball.hesitation = {}  # le sifflet tombe : plus personne n'attend, le jeu repart
    ball.receiver = None
    ball.readers = {}
    ball.velocity = Vec2(0.0, 0.0)
    ball.offside_out_until[offender.name] = now_s + OFFSIDE_OUT_S
    if not defenders:
        ball.holder = None
        return
    where = ball.position  # lieu de la faute, à quelques dizaines de centimètres du fautif
    taker = min(defenders, key=lambda p: p.position.distance_to(where))
    ball.position = taker.position
    ball.holder = taker.name
    ball.receiving = True
    ball.engaged, ball.engaged_holder = set(), taker.name
    ball.next_decision_s = now_s + reception_delay_s(taker, [p for p in players if p.team == offender.team])


def _log(ball: BallState, now_s: float, kind: str, team: str | None, player: str | None, detail: str | None = None,
         other: str | None = None, start: bool = False, seen: bool | None = None) -> None:
    """Écrit un événement dans le journal du match (ticket v2-realisme/19b), s'il y en a un ; aucun effet sur le jeu."""
    if ball.log is not None:
        ball.log.add(now_s / 60.0, kind, team, player, detail, other, start, seen)


def _seen_by(memory: PerceptionMemory | None, observer: PlayerState, observed: PlayerState, now_s: float) -> bool | None:
    """Le porteur voyait-il l'adversaire qui lui prend le ballon (ticket v2-realisme/08f, mesure) ? None sans mémoire."""
    return None if memory is None else memory.is_seen(observer.name, observed.name, now_s)


# Dernier événement après lequel un toucher adverse est une perte de balle (ticket 19b), et la façon de la nommer.
_LOST_BY = {PASSE: "passe interceptée", REMISE: "passe interceptée", CONTROLE_RATE: "contrôle",
            TOUCHE_LONGUE: "conduite"}


def _whistle(ball: BallState, event: FoulEvent, players: list[PlayerState], now_s: float,
             fouls: list[FoulEvent] | None, after_advantage: bool = False) -> None:
    """Faute sifflée (ticket v2-collectif/30) : ballon mort au lieu de la faute, coup franc ou penalty pour l'équipe
    fautée ; la passe, le tir ou la conduite en cours s'arrêtent. `after_advantage` : l'arbitre revient à une faute
    laissée en avantage, déjà écrite au journal à sa minute (ticket v2-realisme/19e)."""
    victim_team = "away" if event.team == "home" else "home"
    ball.restart = foul_restart(victim_team, Vec2(event.x, event.y), players, now_s)
    ball.advantage, ball.set_piece = None, None
    ball.holder, ball.velocity, ball.shot_for, ball.dribble = None, Vec2(0.0, 0.0), None, None
    ball.shot_flight, ball.pending = None, None
    ball.receiver, ball.readers, ball.released_by, ball.plan = None, {}, None, None
    _ground(ball)
    ball.pass_from, ball.rebound, ball.shot_wide = None, False, False
    ball.hesitation = {}
    _clear_offside(ball)
    if fouls is not None:
        fouls.append(replace(event, outcome=ball.restart.kind))
    detail = f"{ball.restart.kind}, après avantage" if after_advantage else ball.restart.kind
    _log(ball, now_s, FAUTE, event.team, event.player, detail, event.victim)


def _settle_advantage(ball: BallState, fouls: list[FoulEvent] | None) -> None:
    """L'avantage est acquis : la faute n'est plus sifflée (elle reste tracée, pour les cartons du ticket 09a). Rien
    n'est écrit au journal : la faute l'a été quand l'avantage a été accordé (réserve A1 de l'expert, 19b ; ticket 19e)."""
    if ball.advantage is not None and fouls is not None:
        fouls.append(ball.advantage[0])
    ball.advantage = None


def _foul(ball: BallState, fouler: PlayerState, victim: PlayerState, players: list[PlayerState], now_s: float,
          fouls: list[FoulEvent] | None) -> None:
    """Faute de `fouler` sur `victim`, porteur du ballon (ticket v2-collectif/30) : avantage si son équipe garde le
    ballon dans une zone qui vaut le coup (`ADVANTAGE_DANGER_MIN`), sinon coup de sifflet immédiat. Une faute pendant
    un avantage met fin au premier (acquis) et se juge à son tour."""
    _settle_advantage(ball, fouls)
    event = FoulEvent(now_s / 60.0, fouler.team, fouler.name, victim.name, victim.position.x, victim.position.y,
                      foul_severity(), "avantage")
    if danger(victim.position, victim.team) >= ADVANTAGE_DANGER_MIN:
        ball.advantage = (event, now_s + ADVANTAGE_S)
        _log(ball, now_s, FAUTE, event.team, event.player, "avantage", event.victim)  # à sa minute (ticket 19e)
    else:
        _whistle(ball, event, players, now_s, fouls)


def _check_advantage(ball: BallState, players: list[PlayerState], now_s: float,
                     fouls: list[FoulEvent] | None) -> bool:
    """Avantage en cours : l'arbitre revient à la faute si l'équipe fautée a perdu le ballon (retourne True) ; il est
    acquis au bout de `ADVANTAGE_S`. Un ballon libre (passe, contrôle raté) n'est pas encore perdu."""
    if ball.advantage is None:
        return False
    event, until_s = ball.advantage
    holder = next((p for p in players if p.name == ball.holder), None)
    if holder is not None and holder.team == event.team:
        _whistle(ball, event, players, now_s, fouls, after_advantage=True)
        return True
    if now_s >= until_s:
        _settle_advantage(ball, fouls)
    return False


def _received_as(ball: BallState, player: PlayerState, aerial: bool) -> str:
    """Comment `player` reçoit le ballon qu'il touche (origine d'un tir, ticket v2-collectif/28b)."""
    if ball.rebound:
        return "rebond"
    if ball.pass_from is None or ball.last_pass_team != player.team:
        return "récupération"
    if aerial:
        return "centre"
    return _pass_kind(ball.pass_from, player)


def _pass_kind(start: Vec2, player: PlayerState) -> str:
    """Passe partie de `start` vers `player` : en retrait, en profondeur (gain d'au moins `DEEP_ORIGIN_M`) ou au sol."""
    gain = (player.position.x - start.x) * (1.0 if player.team == "home" else -1.0)
    return "passe en retrait" if gain < 0.0 else "passe en profondeur" if gain >= DEEP_ORIGIN_M else "passe au sol"


def _danger_origin(ball: BallState, player: PlayerState) -> str:
    """Comment est née la situation dangereuse de `player` (ticket v2-collectif/28c), vocabulaire du tir : porteur,
    l'origine de son tir s'il tirait ; coéquipier du porteur, la passe à venir ; ballon libre, la façon dont il le
    recevrait."""
    if ball.holder == player.name:
        return _shot_origin(ball, player, ball.set_piece is not None and ball.set_piece.taker == player.name)
    if ball.holder is not None:
        return _pass_kind(ball.position, player)
    return _received_as(ball, player, ball.first_drop)  # même règle qu'au contact (ticket v2-hauteur-ballon/02c)


def _shot_origin(ball: BallState, shooter: PlayerState, set_piece: bool) -> str:
    """Comment le tireur a eu le ballon : coup franc, récupération (tacle, ballon perdu adverse), dribble au-delà de
    `DRIBBLE_ORIGIN_M` depuis son contrôle, sinon la façon dont il l'a reçu (`_received_as`)."""
    if set_piece:
        return "coup franc"
    came = ball.came_from
    if came is None or came[0] != shooter.name:
        return "récupération"
    return "dribble" if shooter.position.distance_to(came[2]) > DRIBBLE_ORIGIN_M else came[1]


def _shank(ball: BallState, shooter: PlayerState, goal: Vec2, now_s: float) -> None:
    """Tir dévissé (ticket v2-collectif/35b) : ballon lent, très écarté, libre ; le tireur ne le rejoue pas aussitôt, et
    c'est lui le dernier toucheur si le ballon sort."""
    ball.holder = None
    ball.velocity = shank_velocity(shooter, goal, SHOT_SPEED_MPS)
    ball.position = clamp_to_pitch(shooter.position + ball.velocity.normalized() * CONTROL_RADIUS_M)
    ball.last_toucher = shooter.name
    ball.control_ban_until_s[shooter.name] = now_s + MISS_RETRY_S
    ball.released_by, ball.receiver, ball.readers, ball.last_pass_team = None, None, {}, shooter.team


def _keeper_reaches(ball: BallState, flight: ShotFlight, start: Vec2, end: Vec2, dt: float, players: list[PlayerState],
                    now_s: float, shots: list[ShotEvent] | None) -> bool:
    """Arrêt par portée (ticket v2-realisme/05b) : quand le ballon passe au plus près du gardien pendant ce pas, il
    l'atteint si l'écart tient dans sa portée à cet instant (`shooting.keeper_reach_m`) et si le bas du ballon passe sous
    son plafond (`portee.player_ceiling_m` : mains dans sa surface, tranches de champ hors de sa surface, ticket
    v2-hauteur-ballon/03b ; même modèle que sur le ballon libre). Jugé une fois par tir ; le temps de vol et l'écart sont
    tracés. Atteint : arrêt avec l'issue du ticket 28b. Retourne vrai si le gardien a touché."""
    done = flight.origin.distance_to(start)
    step = start.distance_to(end)
    if done + step < flight.keeper_at_m:
        return False
    share = min(1.0, max(0.0, (flight.keeper_at_m - done) / step)) if step > 1e-9 else 0.0
    elapsed = flight.elapsed_s + share * dt
    point = start + (end - start) * share
    flight.keeper_at_m = None
    keeper = _goalkeeper("away" if flight.team == "home" else "home", players)
    if keeper is None:
        return False
    gap = keeper.position.distance_to(point)
    # au-dessus de ses mains (03b) : il ne l'atteint pas, quel que soit l'écart ; xG après frappe 1 (tir cadré qu'il ne
    # peut pas toucher, même règle que sans gardien)
    above = hauteur.step_height(ball.z, ball.vz, share * dt).z > portee.player_ceiling_m(keeper)
    rank = flight.rank if shots is not None else -1
    if rank >= 0:
        shots[rank] = replace(shots[rank], keeper_time_s=elapsed, keeper_gap_m=gap,
                              keeper_speed_mps=ball.velocity.length(),  # vitesse au début du pas (réserve A4, 05h)
                              post_shot_xg=1.0 if above else post_shot_xg(gap, elapsed))  # ticket 06a
    if above or gap > keeper_reach_m(elapsed):
        return False
    goal = _OPPONENT_GOAL[flight.team]
    outcome = save_outcome(flight.chance, flight.origin, goal)
    if outcome == HELD and not in_penalty_area(flight.team, keeper.position):
        outcome = PARRIED  # hors de sa surface, jamais à la main (ticket v2-realisme/03d)
    if rank >= 0:
        shots[rank] = replace(shots[rank], outcome=outcome)
    ball.shot_flight = None
    _log(ball, now_s, ARRET, keeper.team, keeper.name, outcome)
    _keeper_save(ball, keeper, outcome, flight.origin, goal, flight.team, players, now_s, point, flight.speed_mps)
    return True


def _blocked(ball: BallState, flight: ShotFlight, start: Vec2, end: Vec2, dt: float, players: list[PlayerState],
             now_s: float, shots: list[ShotEvent] | None) -> bool:
    """Contre physique (ticket v2-realisme/05c) : le tir en vol touche le premier défenseur de champ adverse qu'il frôle à
    sa portée (`shooting.block_reach_m`, selon le temps écoulé depuis la frappe) ; chacun tente une fois par tir et contre
    avec la chance `BLOCK_CHANCE`. Contré : le ballon touche sa portée au point où il y entre (réserve A1 de l'expert, 05c)
    et repart de ce point, libre, dévié selon l'endroit de l'impact (`possession.deflect`, ticket 05d) ; point de contact
    et angle de sortie tracés. Retourne vrai si contré."""
    defenders = [p for p in players if p.team != flight.team and p.poste != "GK" and p.name not in flight.tried]
    for entry, gap, player in _contacts(start, end, dt, defenders, radius=BLOCK_WIDTH_M):
        if gap > block_reach_m(flight.elapsed_s + entry * dt):
            continue  # pas encore à sa portée : il peut encore le toucher plus loin
        if hauteur.step_height(ball.z, ball.vz, entry * dt).z > portee.player_ceiling_m(player):
            continue  # tir au-dessus de sa tête (ticket v2-hauteur-ballon/03a ; ponytail : instant d'entrée seul)
        flight.tried.add(player.name)
        if TIR.random() >= BLOCK_CHANCE:
            continue  # au contact, le ballon passe quand même
        reach = block_reach_m(flight.elapsed_s + entry * dt)
        seg = end - start
        shot = seg.normalized()
        # sa place à l'instant du contact (réserve A1 de l'expert, ticket 05d, repris au 05g) : il a bougé pendant le pas
        body = player.position - player.velocity * (dt * (1.0 - entry))
        along = (body.x - start.x) * shot.x + (body.y - start.y) * shot.y
        closest = start + shot * min(max(along, 0.0), seg.length())  # passage au plus près du corps
        back = math.sqrt(max(0.0, reach * reach - gap * gap))
        point = start + shot * max(0.0, min(max(along, 0.0), seg.length()) - back)  # entrée dans sa portée
        out = deflect(ball.velocity, closest, body, reach, TIR)
        exit_deg = math.degrees(math.acos(max(-1.0, min(1.0, out.normalized().x * shot.x + out.normalized().y * shot.y))))
        if shots is not None and flight.rank >= 0:
            shots[flight.rank] = replace(shots[flight.rank], outcome="contré", block_x=point.x, block_y=point.y,
                                         block_exit_deg=exit_deg, post_shot_xg=None)
        ball.velocity = out
        ball.position = clamp_to_pitch(point + out.normalized() * CONTROL_RADIUS_M)
        _ground(ball)  # touché : repart du sol, comme tout ballon touché (02a1, repris au 02a2 ; selon la hauteur : ticket 03)
        ball.shot_flight, ball.shot_wide, ball.rebound = None, False, True
        ball.last_toucher = player.name
        ball.control_ban_until_s[player.name] = now_s + MISS_RETRY_S
        ball.released_by, ball.receiver, ball.readers, ball.last_pass_team = None, None, {}, flight.team
        _log(ball, now_s, CONTRE, player.team, player.name)
        return True
    return False


def _keeper_save(ball: BallState, keeper: PlayerState, outcome: str, origin: Vec2, goal: Vec2, shooter_team: str,
                 players: list[PlayerState], now_s: float, at: Vec2, shot_speed_mps: float = SHOT_SPEED_MPS) -> None:
    """Suite d'un arrêt (ticket v2-collectif/28b) au point de contact `at` (réserve A2 du 05b) : capté, le gardien a le
    ballon, amené à ce point (ponytail : pas de plongeon animé) ; repoussé ou claqué, le ballon repart de ce point, libre."""
    if outcome == HELD:
        keeper.position = clamp_to_pitch(at)
        ball.holder = keeper.name
        ball.next_decision_s = now_s + reception_delay_s(keeper, [p for p in players if p.team == shooter_team])
        ball.receiving = True
        ball.position = keeper.position
        ball.velocity = Vec2(0.0, 0.0)
        return
    ball.holder = None
    _ground(ball)  # touché : repart du sol, comme tout ballon touché (02a1, repris au 02a2 ; vraie parade : ticket 03)
    ball.velocity = parry_velocity(origin, goal, at, outcome, shot_speed_mps)  # tête : sa vitesse de départ (15c)
    ball.position = clamp_to_pitch(at + ball.velocity.normalized() * CONTROL_RADIUS_M)
    ball.last_toucher = keeper.name
    ball.control_ban_until_s[keeper.name] = now_s + MISS_RETRY_S
    ball.released_by, ball.receiver, ball.readers, ball.last_pass_team = None, None, {}, shooter_team
    ball.rebound = True


def _play_penalty(ball: BallState, taker: PlayerState, players: list[PlayerState],
                  shots: list[ShotEvent] | None = None, minute: float = 0.0) -> None:
    """Penalty provisoire (ticket v2-collectif/30, remplacé par `v2-attributs-restants/02a`) : conversion neutre
    `PENALTY_CONVERSION` ; raté, le gardien garde le ballon (ponytail : ni poteau ni ballon repoussé avant le 02a)."""
    ball.last_toucher = taker.name
    goal = _OPPONENT_GOAL[taker.team]
    scored = TIR.random() < PENALTY_CONVERSION
    if shots is not None:
        shots.append(ShotEvent(minute, taker.team, taker.name, taker.position.x, taker.position.y,
                               PENALTY_CONVERSION, "but" if scored else HELD, "penalty"))
    _log(ball, minute * 60.0, TIR_EVENT, taker.team, taker.name, "penalty")
    if scored:
        ball.velocity = (goal - ball.position).normalized() * SHOT_SPEED_MPS
        ball.shot_for = taker.team
        return
    keeper = _goalkeeper("away" if taker.team == "home" else "home", players)
    if keeper is not None:
        ball.holder, ball.position = keeper.name, keeper.position
        ball.receiving = True


def _play_restart(ball: BallState, players: list[PlayerState], now_s: float,
                  restarts: list[RestartEvent] | None, shots: list[ShotEvent] | None = None) -> None:
    """Ballon mort (ticket v2-collectif/29) : posé au point de remise jusqu'à la reprise, puis joué par le preneur, par
    une passe vers le receveur de `restart.restart_target`. Pas de hors-jeu sur une remise en jeu. Coup franc (ticket
    v2-collectif/30) : le preneur a le ballon et décide aussitôt comme dans le jeu, frapper ou passer (hors-jeu
    compris) ; penalty provisoire : `_play_penalty`."""
    r = ball.restart
    ball.position, ball.velocity = r.spot, Vec2(0.0, 0.0)
    if now_s < r.until_s:
        return
    ball.restart = None
    taker = next((p for p in players if p.name == r.taker), None)
    if taker is None:
        return  # effectif synthétique sans preneur : ballon libre au point de remise
    taker.position = r.spot  # ponytail : un preneur en retard est posé au point ; à animer si la relecture le montre
    if r.kind == PENALTY:
        if restarts is not None:
            restarts.append(RestartEvent(r.minute, r.kind, r.team, r.spot.x, r.spot.y, r.last_toucher,
                                         now_s - r.minute * 60.0, False, None, True))
        _log(ball, now_s, REMISE, r.team, taker.name, r.kind)
        _play_penalty(ball, taker, players, shots, now_s / 60.0)
        return
    if r.kind == FREE_KICK:  # événement tracé à sa décision, quand on sait s'il frappe
        ball.holder, ball.set_piece = taker.name, r
        ball.receiving, ball.next_decision_s = False, now_s
        return
    target = restart_target(taker, r.kind, players)
    if restarts is not None:
        restarts.append(RestartEvent(r.minute, r.kind, r.team, r.spot.x, r.spot.y, r.last_toucher,
                                     now_s - r.minute * 60.0, target is not None
                                     and taker.position.distance_to(target.position) > LONG_RESTART_M,
                                     target.name if target is not None else None))
    _log(ball, now_s, REMISE, r.team, taker.name, r.kind, target.name if target is not None else None,
         start=r.kind == KICKOFF)
    opponents = [p for p in players if p.team != taker.team]
    if target is None:  # personne à servir : il garde le ballon et joue
        ball.holder = taker.name
        ball.receiving = True
        ball.next_decision_s = now_s + reception_delay_s(taker, opponents)
        return
    ball.velocity = pass_velocity(taker, target, opponents)
    ball.pass_from, ball.rebound, ball.shot_wide = taker.position, False, False
    ball.last_toucher = ball.released_by = taker.name
    ball.last_pass_team = taker.team
    ball.receiver = target.name
    ball.plan = None
    _clear_offside(ball)
    if is_aerial(r.kind, taker, target):  # ballon en l'air : touchable sous le plafond de chaque joueur (03a)
        ball.readers = {}
        _launch_aerial(ball, taker.position.distance_to(target.position))
        ball.set_piece_cross = r.kind == CORNER and in_penalty_area(taker.team, target.position)  # 15a1
        _select_aerial(ball, players, taker.team, r.kind, now_s)
    else:
        ball.readers = pass_readers(taker.position, ball.velocity, target.position, opponents)
        _end_aerial_selection(ball)


def _ground(ball: BallState) -> None:
    """Ballon posé au sol (ticket v2-hauteur-ballon/02a1) : hauteur et vitesse verticale nulles, mode « sol »."""
    ball.mode, ball.z, ball.vz, ball.landed = SOL, 0.0, 0.0, False
    ball.set_piece_cross = False
    _end_aerial_selection(ball)


def _end_aerial_selection(ball: BallState) -> None:
    """Fin de la sélection sur ballon aérien (ticket v2-realisme/15a2) : coéquipiers retenus libérés, ballon plus
    disputé. Les défenseurs retenus (`readers`) sont libérés par l'appelant."""
    ball.aerial_support, ball.aerial_contested = {}, False
    ball.aerial_beaten = set()  # duels aériens perdus sur ce ballon (15b)
    ball.second_ball, ball.aerial_duel_probability = {}, None  # seconds ballons, dernier duel (15e)


def _select_aerial(ball: BallState, players: list[PlayerState], team: str, context: str, now_s: float) -> None:
    """Sélection des joueurs qui attaquent un ballon aérien qui vient d'être lancé (ticket v2-realisme/15a2) : au plus
    deux joueurs de champ éligibles par équipe (`anticipation.aerial_selection`). Défenseurs retenus : lecteurs de la
    passe (`readers`, rôle LECTURE, point de lecture = leur point d'attaque) ; coéquipiers du receveur retenus :
    `aerial_support` ; ballon disputé si un défenseur retenu arrive au plus tard avec le receveur. Tenue jusqu'au
    premier contact (sol ou joueur), puis règle du ballon libre (11g)."""
    other = "away" if team == "home" else "home"
    mates = aerial_selection(players, team, ball.position, ball.velocity, ball.z, ball.vz, ball.receiver,
                             ball.released_by)
    rivals = aerial_selection(players, other, ball.position, ball.velocity, ball.z, ball.vz)
    ball.readers = {name: point for name, point, _ in rivals}
    ball.aerial_support = {name: point for name, point, _ in mates if name != ball.receiver}
    # disputé : un défenseur retenu y est au plus tard en même temps que le receveur (marge au moins égale, à l'epsilon
    # près) ; receveur non éligible : dès qu'un défenseur est retenu (décision du propriétaire du 28/11/2026)
    own = next((margin for name, _, margin in mates if name == ball.receiver), None)
    ball.aerial_contested = any(own is None or margin >= own - ARRIVAL_EPSILON_S for _, _, margin in rivals)
    # seconds ballons (ticket v2-realisme/15e) : les deux équipes attaquent ce ballon ; chacune envoie un joueur non
    # retenu vers la zone de retombée probable, en deçà du point du duel (milieu des deux premiers points d'attaque)
    ball.second_ball = {}
    if mates and rivals:
        duel_at = (mates[0][1] + rivals[0][1]) * 0.5
        point = second_ball_point(duel_at, ball.velocity)
        taken = {name for name, _, _ in mates} | {name for name, _, _ in rivals} | {ball.receiver, ball.released_by}
        for side in (team, other):
            name = second_ball_player(players, side, point, taken)
            if name is not None:
                ball.second_ball[name] = point
    if ball.aerial_log is not None:
        ball.aerial_log.append(AerialSelectionEvent(
            now_s / 60.0, team, context, ball.receiver, any(name == ball.receiver for name, _, _ in mates),
            tuple((name, margin) for name, _, margin in mates), tuple((name, margin) for name, _, margin in rivals),
            ball.aerial_contested, tuple(ball.second_ball)))


def _launch_aerial(ball: BallState, distance_m: float) -> None:
    """Ballon frappé en l'air vers un point à `distance_m` (ticket v2-hauteur-ballon/02a1) : durée de vol tirée du freinage
    horizontal en vol (`freinage.travel_time_s`, traînée seule, ticket v2-realisme/14a2b), vitesse verticale `g·T / 2`, il
    retombe sur le point visé. Vitesse totale au-delà de `hauteur.MAX_STRIKE_MPS` (passe de plus de ~67 m) ou angle de
    départ au-delà de `hauteur.MAX_LAUNCH_ANGLE_DEG` (passe trop molle) : `vz` réduit, vol plus court, il retombe avant le
    point visé et rebondit ou roule vers lui."""
    # pas du produit : les remises et les passes ne connaissent pas le pas de la simulation (`--pas` d'un banc le change)
    speed = ball.velocity.length()
    flight = freinage.travel_time_s(distance_m, speed, TICK_SECONDS, airborne=True)
    ball.mode, ball.z, ball.vz, ball.landed = SOL, 0.0, hauteur.launch_vz(flight, speed), False


def _step_ball(ball: BallState, dt: float, players: list[PlayerState], now_s: float = 0.0,
               decisions: list[DecisionRecord] | None = None,
               offsides: list[OffsideEvent] | None = None, modes: dict[str, str] | None = None,
               restarts: list[RestartEvent] | None = None, fouls: list[FoulEvent] | None = None,
               shots: list[ShotEvent] | None = None,
               receptions: list[ReceptionEvent] | None = None,
               memory: PerceptionMemory | None = None) -> str | None:
    """Avance le ballon d'un tick (mutation en place) : si un joueur le contrôle déjà, un
    adversaire à portée directe peut d'abord tenter un tacle (Phase 3, Tackling/Strength/
    Balance/Aggression ; au plus un par confrontation, v2-socle/03) ; sinon, après son temps de réception (`possession.reception_delay_s`, v2-socle/06)
    puis toutes les `DECISION_INTERVAL_S`, il choisit de tirer, passer ou
    conduire (Phase 5, `decision.choose_action`, Decisions) -- tir résolu par Finishing/Composure
    contre le gardien (Phase 4), passe par Passing/Technique (Phase 2), conduite = il garde le
    ballon et avance (voir `simulate_match`). Loin de tout porteur, trajectoire physique simple,
    et tout joueur à son contact tente de contrôler le ballon (First Touch) -- un contrôle raté
    le fait partir dans une direction imprévisible plutôt que d'être proprement reçu (interaction
    passive, comme en Phase 1, pas un rebond volontaire). Retourne l'équipe qui vient de marquer
    ("home"/"away"), ou `None`. Ballon sorti : remise en jeu (ticket v2-collectif/29). Fautes et avantage : ticket
    v2-collectif/30."""
    if _check_advantage(ball, players, now_s, fouls):
        return None
    if ball.restart is not None:
        _play_restart(ball, players, now_s, restarts, shots)
        return None
    if ball.holder is not None:
        holder = next((p for p in players if p.name == ball.holder), None)
        if holder is None:
            ball.holder = None  # détenteur introuvable (ne devrait pas arriver hors test) -- ballon relâché
            return None
        ball.position = holder.position
        _ground(ball)  # ballon tenu : au sol (ticket v2-hauteur-ballon/02a1)
        ball.last_toucher = holder.name
        ball.released_by = None  # ballon tenu : plus de passe en cours (sa passe, s'il en fait une, le redéfinit)

        if ball.engaged_holder != holder.name:  # nouveau porteur : nouvelles confrontations
            ball.engaged, ball.engaged_holder = set(), holder.name
            ball.pending = None  # geste d'un ancien porteur (ticket v2-realisme/07e)
        # un défenseur battu resté à moins de 3 m retente une fois relevé (réserve A4 du ticket 25, traitée au ticket 08)
        ball.engaged = {n for n in ball.engaged if ball.tackle_ban_until_s.get(n, 0.0) > now_s
                        and any(p.name == n and p.position.distance_to(holder.position) < CONFRONTATION_END_M for p in players)}
        candidates = [p for p in players
                      if p.name not in ball.engaged and ball.tackle_ban_until_s.get(p.name, 0.0) <= now_s
                      and ball.offside_out_until.get(p.name, 0.0) <= now_s
                      and ball.unsettled_until_s.get(p.name, 0.0) <= now_s]  # déséquilibré : pas de tacle (12c)  # le fautif recule, il ne défend pas
        challenger = best_placed_tackler(holder, candidates, TACKLE_RADIUS_M)  # le mieux placé tente (11p)
        # tacle par derrière en dernier recours (ticket v2-realisme/11h) : hors urgence, l'angle et Decisions modèrent le
        # taux, passé par le temps d'exposition (même loi exponentielle que `should_attempt_tackle`)
        attempt_factor = 1.0 if challenger is None else tackle_attempt_factor(
            challenger, holder, defensive_urgency(holder, _OPPONENT_GOAL[holder.team], players, challenger),
            in_penalty_area(holder.team, holder.position))  # surface que défend le tacleur : penalty en cas de faute
        if challenger is not None and should_attempt_tackle(effective_rating(challenger, "Aggression"),
                                                            dt * attempt_factor):
            ball.engaged.add(challenger.name)
            result = resolve_tackle(challenger, holder)
            if not result.won:
                ball.tackle_ban_until_s[challenger.name] = now_s + FAILED_TACKLE_RECOVERY_S
            if result.won:
                _log(ball, now_s, PERTE, holder.team, holder.name, "tacle", challenger.name,
                     seen=_seen_by(memory, holder, challenger, now_s))
                ball.holder = challenger.name
                ball.hesitation.pop(challenger.name, None)  # il a le ballon : il joue, il n'attend plus
                # nouveau porteur : contrôle et lève la tête avant de décider (v2-socle/06)
                ball.next_decision_s = now_s + reception_delay_s(challenger, [p for p in players if p.team != challenger.team])
                ball.receiving = True
                ball.velocity = Vec2(0.0, 0.0)
                _clear_offside(ball)  # nouveau porteur : la passe signalée est terminée
            elif getattr(result, "foul", False):  # faute : avantage ou coup de sifflet (ticket v2-collectif/30)
                _foul(ball, challenger, holder, players, now_s, fouls)
            if not result.won and not getattr(result, "foul", False):  # tacle subi sans perdre le ballon, sans faute (12c)
                _unsettle(holder, ball, now_s)
            # Tacle raté sans faute, ou avantage : le porteur garde le ballon ce tick
            return None

        if now_s < ball.next_decision_s:
            return None  # conduite ou rotation en cours : le porteur garde le ballon jusqu'à sa prochaine réévaluation
        ball.next_decision_s = now_s + DECISION_INTERVAL_S
        ball.receiving = False

        opponent_team = "away" if holder.team == "home" else "home"
        goal = _OPPONENT_GOAL[holder.team]
        keeper = _goalkeeper(opponent_team, players)
        rivals = [p for p in players if p.team != holder.team]
        pending, ball.pending = ball.pending, None
        if pending is not None and pending[0] == holder.name and now_s <= pending[2] + DECISION_INTERVAL_S:
            # Rotation finie (ticket v2-realisme/07e) : le geste décidé part, s'il a gardé le ballon pendant la rotation,
            # même loi et même délai qu'à la décision (`decision.rotation_keep_probability`).
            action = pending[1]
            lost = dribble_lost(holder, rivals, action.rotation_s)
            if action.kind == "pass":  # le receveur a bougé pendant la rotation : la passe va où il est
                action = replace(action, target=next((p for p in players if p.name == action.target.name), action.target))
            # ligne fermée pendant la rotation (réserve A1 de l'expert) : il renonce et redécide, déjà tourné
            # relance longue en l'air (ticket v2-collectif/15a) : pas de ligne à fermer, elle part
            if lost or action.kind != "pass" or getattr(action, "lofted", False) or not lane_closed_during_turn(
                    holder, action.target, rivals, getattr(action, "backheel", False), pending[3]):
                return _execute(ball, holder, action, players, rivals, goal, keeper, now_s, False, fouls, shots, lost=lost,
                                memory=memory)
        # plan de passe (ticket v2-collectif/14) : lu par son receveur à sa première décision, effacé à toute décision
        planned = ball.plan[1] if ball.plan is not None and ball.plan[0] == holder.name else None
        # jeu à une touche (ticket v2-collectif/31a) : il juge ses options tout de suite, ses passes sans rotation comme
        # jouées de première ; une autre action (conduite, tir, passe après rotation) : il contrôle, comme avant
        first, ball.one_touch = ball.one_touch, None
        if first is not None and first[0] == holder.name and now_s <= first[1] and ball.set_piece is None:
            seen = memory.perceived_opponents(holder, rivals, now_s, keeper.name if keeper else None) \
                if memory is not None else None
            if ball.felt is None or ball.felt[0] != holder.name:
                ball.felt = (holder.name, {})
            action = choose_action(holder, players, goal, keeper, (modes or {}).get(holder.team), planned,
                                   ball.felt[1], False, seen, one_touch=True)
            if action.kind == "pass" and getattr(action, "one_touch", False):
                ball.plan = None
                ball.pass_from, ball.rebound, ball.shot_wide = None, False, False
                _record_decision(decisions, memory, holder, rivals, action, now_s, False)
                return _execute(ball, holder, action, players, rivals, goal, keeper, now_s, False, fouls, shots,
                                lost=False, memory=memory)
            _orient(holder, first[3], first[2])  # il contrôle finalement : orienté ou non, tiré à la réception (31b)
            ball.next_decision_s = now_s + reception_delay_s(holder, rivals, first[2], first[4])
            ball.receiving = True
            return None
        ball.plan = None
        # erreur sur les directions de conduite gardée pendant sa possession (ticket 33, A4) ; nouveau porteur, nouvelle
        # idée de l'espace -- ponytail: un joueur qui reperd puis reprend le ballon sans autre porteur entre-temps la garde
        if ball.felt is None or ball.felt[0] != holder.name:
            ball.felt = (holder.name, {})
        # coup franc (ticket v2-collectif/30) : il frappe ou passe, jamais ne conduit
        set_piece = ball.set_piece is not None and ball.set_piece.taker == holder.name
        ball.pass_from, ball.rebound, ball.shot_wide = None, False, False  # nouvelle action : l'origine d'un tir à venir repart de lui
        # le porteur juge ses options sur les adversaires tels qu'il les perçoit (ticket v2-realisme/08d) ; le gardien, devant
        # le tireur, reste à sa vraie place ; la résolution (passe, tir, conduite) reste sur les vraies positions
        seen_opponents = memory.perceived_opponents(holder, rivals, now_s, keeper.name if keeper else None) \
            if memory is not None else None
        action = choose_action(holder, players, goal, keeper, (modes or {}).get(holder.team), planned,  # ticket 11
                               ball.felt[1], set_piece, seen_opponents, False,
                               builds_up(holder),  # zone de construction : relance longue envisagée (15a)
                               build_up_pressed(holder, players))  # sous pressing : troisième homme (15b1)
        if set_piece:
            r, ball.set_piece = ball.set_piece, None
            if restarts is not None:
                target = getattr(action, "target", None)
                restarts.append(RestartEvent(r.minute, r.kind, r.team, r.spot.x, r.spot.y, r.last_toucher,
                                             now_s - r.minute * 60.0, target is not None
                                             and holder.position.distance_to(target.position) > LONG_RESTART_M,
                                             target.name if target is not None else None, action.kind == "shot"))
            _log(ball, now_s, REMISE, r.team, holder.name, r.kind, getattr(getattr(action, "target", None), "name", None))
        _record_decision(decisions, memory, holder, rivals, action, now_s, set_piece)
        # il se retourne d'abord (ticket v2-realisme/07e) ; le tireur d'un coup franc s'est placé face à son geste
        turn = 0.0 if set_piece else getattr(action, "rotation_s", 0.0)
        if turn > 0.0:
            ball.dribble = None
            target = getattr(action, "target", None)
            chance = pass_success_probability(holder, target, rivals, getattr(action, "backheel", False),
                                              lofted=getattr(action, "lofted", False)) if action.kind == "pass" else 1.0
            ball.pending = (holder.name, action, now_s + turn, chance)
            ball.next_decision_s = now_s + turn
            return None
        return _execute(ball, holder, action, players, rivals, goal, keeper, now_s, set_piece, fouls, shots,
                        lost=action.kind == "dribble" and dribble_lost(holder, rivals), memory=memory)
    return _step_loose_ball(ball, dt, players, now_s, decisions, offsides, modes, restarts, fouls, shots, receptions,
                            memory)


def _record_decision(decisions: list[DecisionRecord] | None, memory: PerceptionMemory | None, holder: PlayerState,
                     rivals: list[PlayerState], action, now_s: float, set_piece: bool) -> None:
    """Écrit la décision du porteur au journal des décisions (ADR 0001), s'il est tenu."""
    if decisions is None:
        return
    target = getattr(action, "target", None)
    seen_back = memory.reading(holder, rivals, now_s) if memory is not None else MemoryReading()  # 08b, lecture seule
    decisions.append(DecisionRecord(now_s / 60.0, holder.name, holder.team, action.kind,
                                    target.name if target is not None else None,
                                    getattr(action, "considered", 1), getattr(action, "best", True),
                                    getattr(action, "best_kind", None), getattr(action, "gap", 0.0),
                                    0.0 if set_piece else getattr(action, "rotation_s", 0.0),
                                    getattr(action, "backheel", False),
                                    len(unseen(holder, rivals)), len(unseen(holder, rivals, PRESSURE_RADIUS_M)),
                                    seen_back.age_mean_s, seen_back.error_mean_m, seen_back.error_max_m,
                                    seen_back.stale, sum(near.position.distance_to(holder.position) <= PRESSURE_RADIUS_M
                                                         for near in rivals),
                                    getattr(action, "one_touch", False), getattr(action, "lofted", False),
                                    *(getattr(action, "short_long", None) or (None, None))))


def _execute(ball: BallState, holder: PlayerState, action, players: list[PlayerState], rivals: list[PlayerState],
             goal: Vec2, keeper: PlayerState | None, now_s: float, set_piece: bool, fouls: list[FoulEvent] | None,
             shots: list[ShotEvent] | None, lost: bool, memory: PerceptionMemory | None = None) -> None:
    """Exécute l'action du porteur : conduite, tir ou passe ; `lost` : ballon perdu en conduite (04a) ou pendant la
    rotation qui précède la passe ou le tir (ticket v2-realisme/07e), même issue (04b)."""
    point = getattr(action, "point", None)
    ball.dribble = (holder.name, point) if action.kind == "dribble" and point is not None else None
    if lost:
        # Ballon perdu en conduite (ticket v2-realisme/04a), même risque que celui de l'évaluation. Où il va (ticket
        # 04b) : à l'adversaire au contact, comme un tacle gagné, ou libre devant le porteur (touche trop longue).
        ball.dribble = None
        heading = (point - holder.position) if point is not None else holder.velocity
        if heading.length() < 1e-9:
            heading = goal - holder.position
        taker, ball.velocity = lost_carry_outcome(holder, rivals, heading)
        if taker is not None:
            _log(ball, now_s, PERTE, holder.team, holder.name, "conduite" if action.kind == "dribble" else "rotation",
                 taker.name, seen=_seen_by(memory, holder, taker, now_s))
            ball.holder = taker.name
            ball.hesitation.pop(taker.name, None)
            ball.next_decision_s = now_s + reception_delay_s(taker, [p for p in players if p.team != taker.team])
            ball.receiving = True
            ball.velocity = Vec2(0.0, 0.0)
            _clear_offside(ball)
            return None
        _log(ball, now_s, TOUCHE_LONGUE, holder.team, holder.name)
        ball.holder = None
        ball.position = clamp_to_pitch(holder.position + ball.velocity.normalized() * CONTROL_RADIUS_M)
        ball.control_ban_until_s[holder.name] = now_s + MISS_RETRY_S
        ball.last_toucher, ball.released_by, ball.receiver, ball.readers = holder.name, None, None, {}
        return None
    if action.kind == "shot":
        header = getattr(action, "header", False)  # tête au but (ticket v2-realisme/15c)
        speed = header_speed_mps(holder) if header else SHOT_SPEED_MPS
        _settle_advantage(ball, fouls)  # un tir réalise l'avantage (loi 12 ; réserve A1 de l'expert, ticket 30)
        _clear_offside(ball)  # la passe signalée est morte : le ballon est tiré
        # tête (15c) : l'adversaire battu dans le duel aérien, encore en l'air, ne gêne ni ne contre cette tête
        beaten = getattr(action, "beaten", frozenset())
        opponents = [p for p in players if p.team != holder.team and p.name not in beaten]
        shot_at = holder.position

        def record(outcome: str) -> None:  # tir tracé avec son issue (ticket v2-collectif/28b)
            if shots is not None:
                # tête (15c) : qualité et xG neutre de la frappe au même endroit x `HEADER_XG_FACTOR` (estimateurs)
                factor = HEADER_XG_FACTOR if header else 1.0
                shots.append(ShotEvent(now_s / 60.0, holder.team, holder.name, shot_at.x, shot_at.y,
                                       factor * occasion_quality(holder, goal, keeper, opponents), outcome,
                                       _shot_origin(ball, holder, set_piece),
                                       xg=factor * neutral_xg(holder, goal, keeper, opponents),
                                       post_shot_xg=0.0 if outcome == SHANKED else None, header=header))
            _log(ball, now_s, TIR_EVENT, holder.team, holder.name, outcome)
        # visée selon le gardien (ticket v2-realisme/05l) ; tête : Heading, jamais dévissée (15c)
        error = (draw_shot_error(holder, goal, opponents, keeper, header=True) if header
                 else draw_shot_error(holder, goal, opponents, keeper))
        if error is None:
            record(SHANKED)  # dévissé (ticket v2-collectif/35b)
            _shank(ball, holder, goal, now_s)
            return None
        # Tir en vol (tickets v2-realisme/05a et 05b, allumé au 05h) : aucun tirage du but ni du contre ici, l'issue se
        # lit sur son trajet : contre si un défenseur le touche (05c), arrêt si le gardien l'atteint, but ou sortie de
        # but sur la ligne.
        record(FLYING)
        axis = (goal - holder.position).normalized()
        c, s = math.cos(error[0]), math.sin(error[0])
        heading = Vec2(axis.x * c - axis.y * s, axis.x * s + axis.y * c)
        ball.holder = None
        ball.velocity = heading * speed
        flight = ShotFlight(holder.team, shot_at, math.tan(error[1]), len(shots) - 1 if shots is not None else -1,
                            shot_probability(holder, goal, keeper, opponents, header=True) if header
                            else shot_probability(holder, goal, keeper, opponents), speed_mps=speed)
        flight.tried |= beaten  # le battu du duel ne contre pas la tête (15c)
        # Point d'arrivée sur la ligne et passage au plus près du gardien (ticket v2-realisme/05b) : il ne va que sur
        # un tir qui finira dans le cadre.
        to_line = (goal.x - shot_at.x) / heading.x if abs(heading.x) > 1e-9 else -1.0
        arrival = shot_at + heading * to_line
        # tir depuis la ligne même (to_line = 0, rebond sur la ligne) : cadré lui aussi, jugé par le gardien à l'instant
        # 0 (ticket v2-realisme/18h : avec `> 0`, il n'était pas cadré mais entrait quand même, sans jugement)
        flight.on_target = (to_line >= 0.0 and abs(arrival.y - GOAL_CENTER_Y) < GOAL_WIDTH_M / 2.0
                            and SHOT_AIM_HEIGHT_M + to_line * flight.slope < GOAL_HEIGHT_M)
        if keeper is not None:
            flight.keeper_from = keeper.position
        if shots is not None and (not flight.on_target or keeper is None):  # xG après frappe (06a) : hors cadre 0
            shots[-1] = replace(shots[-1], post_shot_xg=1.0 if flight.on_target else 0.0)
        if flight.on_target and keeper is not None:
            along = (keeper.position.x - shot_at.x) * heading.x + (keeper.position.y - shot_at.y) * heading.y
            flight.keeper_at_m = min(max(along, 0.0), to_line)
        # Hauteur (ticket v2-hauteur-ballon/02a2) : frappé du sol, le ballon passe la ligne avec le bas à la hauteur tirée
        # (`line_height_m`, cohérente avec l'issue) ; vitesse verticale au temps de trajet exact du moteur, en vol (traînée
        # seule, ticket v2-realisme/14a2b ; ponytail : `TICK_SECONDS`, comme `_launch_aerial`). Tir parti trop bas
        # (hauteur négative) : il retombe où la droite visée touche le sol (`ground_strike_m`), puis rebondit ou roule
        # jusqu'à la ligne (02a1). Tir qui ne va pas vers la ligne : à plat. Pas de borne de vitesse de frappe sur un tir
        # (décision du propriétaire du 27/11/2026) : la hauteur à la ligne décide de l'issue.
        _ground(ball)
        if to_line > 0.0:
            sigma = shot_error_sigma(holder, goal, opponents, header=True) if header else \
                shot_error_sigma(holder, goal, opponents)
            at_line = line_height_m(flight.slope, sigma, to_line, 2.0 * BALL_RADIUS_M)
            landing = ground_strike_m(at_line, to_line)
            ball.vz = hauteur.launch_vz_to(max(0.0, at_line), freinage.stepped_travel_time_s(
                landing, speed, TICK_SECONDS, airborne=True))
        ball.shot_flight = flight
        ball.shot_wide = not flight.on_target  # hors du cadre (ticket v2-realisme/03k)
        ball.last_toucher = ball.released_by = holder.name
        ball.receiver, ball.readers, ball.last_pass_team = None, {}, holder.team
        return None

    if action.kind == "pass":
        backheel = getattr(action, "backheel", False)
        lofted = getattr(action, "lofted", False)  # relance longue en l'air (ticket v2-collectif/15a)
        _log(ball, now_s, PASSE, holder.team, holder.name,
             TALONNADE if backheel else RELANCE_LONGUE if lofted else None, action.target.name)
        ball.velocity = pass_velocity(holder, action.target, [p for p in players if p.team != holder.team], backheel,
                                      getattr(action, "one_touch", False), lofted)  # de première (ticket v2-collectif/31a)
        ball.pass_from = holder.position
        ball.holder = None
        ball.released_by = holder.name
        ball.last_pass_team = holder.team
        ball.receiver = action.target.name
        follow = getattr(action, "follow", None)
        ball.plan = (action.target.name, follow, now_s) if follow is not None else None
        opponents = [p for p in players if p.team != holder.team]
        if lofted:  # vol aérien (ticket v2-collectif/29) : touchable seulement sous le seuil « aérien » (02a1)
            ball.readers = {}
            _launch_aerial(ball, holder.position.distance_to(action.target.position))
            # coup franc lobé vers la surface : centre de coup de pied arrêté (ticket v2-realisme/15a1)
            ball.set_piece_cross = set_piece and in_penalty_area(holder.team, action.target.position)
            _select_aerial(ball, players, holder.team, "passe lobée", now_s)
        else:
            ball.readers = pass_readers(holder.position, ball.velocity, action.target.position, opponents)
            _end_aerial_selection(ball)
        _flag_offside(ball, holder, players, now_s)
    else:
        ball.velocity = Vec2(0.0, 0.0)  # conduite : le ballon suit le porteur (voir `simulate_match`)
    return None


def _flag_offside(ball: BallState, passer: PlayerState, players: list[PlayerState], now_s: float) -> None:
    """Hors-jeu (ticket v2-collectif/23) : jugement AU DÉPART de la passe, sur les positions réelles. Le signalement ne
    vaut coup franc que si l'un de ces joueurs touche ensuite le ballon."""
    mates = [p for p in players if p.team == passer.team and p.name != passer.name]
    opponents = [p for p in players if p.team != passer.team]
    _clear_offside(ball)
    flagged = offside_at_pass(passer.team, ball.position, mates, opponents)
    if flagged:
        ball.offside_watch = set(flagged)
        # « Play the whistle » : les défenseurs qui voient le drapeau lèvent la main et attendent (ils ne
        # s'arrêtent pas : le moteur ne siffle qu'au contact du ballon).
        for opponent in opponents:
            if PERCEPTION.random() < sees_the_flag_probability(effective_rating(opponent, "Anticipation")):
                ball.hesitation[opponent.name] = now_s + HESITATION_S


def _step_loose_ball(ball: BallState, dt: float, players: list[PlayerState], now_s: float,
                     decisions: list[DecisionRecord] | None, offsides: list[OffsideEvent] | None,
                     modes: dict[str, str] | None, restarts: list[RestartEvent] | None, fouls: list[FoulEvent] | None,
                     shots: list[ShotEvent] | None, receptions: list[ReceptionEvent] | None,
                     memory: PerceptionMemory | None = None) -> str | None:
    """Ballon sans porteur : vol, contacts, sorties, buts (suite de `_step_ball`)."""
    ball.engaged_holder = None  # ballon libre : les confrontations en cours sont finies (v2-socle/03)
    if ball.shot_for is not None:
        # tir cadré en route : personne ne le touche (le gardien est battu d'avance), il avance en ligne droite jusqu'à
        # la ligne de but, où le but est compté et l'équipe qui a encaissé engage (ticket v2-collectif/29)
        if ball.position.distance_to(_OPPONENT_GOAL[ball.shot_for]) > ball.velocity.length() * dt:
            ball.position = ball.position + ball.velocity * dt
            return None
        team, ball.shot_for = ball.shot_for, None
        _log(ball, now_s, BUT, team, ball.last_toucher)
        _settle_advantage(ball, fouls)  # but pendant l'avantage : acquis
        ball.velocity = Vec2(0.0, 0.0)
        ball.restart = kickoff("away" if team == "home" else "home", players, now_s)
        return team
    start = ball.position
    end = ball.position + ball.velocity * dt
    out = exit_point(start, end)
    flight = ball.shot_flight
    # ponytail : contre jugé avant le gardien dans un même pas (3 m à 30 m/s) ; un défenseur derrière le gardien est rare
    if flight is not None and _blocked(ball, flight, start, end, dt, players, now_s, shots):
        return None
    if flight is not None and flight.keeper_at_m is not None and _keeper_reaches(ball, flight, start, end, dt, players,
                                                                                     now_s, shots):
        return None
    if flight is not None and out is not None:
        # Tir en vol sur la ligne (ticket v2-realisme/05a) : but s'il passe entre les poteaux et sous la barre ; sinon il
        # sort comme tout ballon (sortie de but).
        team, rank = flight.team, flight.rank
        ball.shot_flight = None
        line, point = out
        # bas du ballon à l'instant où il franchit la ligne, sur sa trajectoire (ticket v2-hauteur-ballon/02a2 ; avant :
        # droite visée + pente) ; but si le haut du ballon passe sous la barre
        step = start.distance_to(end)
        share = start.distance_to(point) / step if step > 1e-9 else 0.0
        line_z = hauteur.step_height(ball.z, ball.vz, share * dt).z
        between = line == "but" and abs(point.y - GOAL_CENTER_Y) < GOAL_WIDTH_M / 2.0
        scored = between and line_z + 2.0 * BALL_RADIUS_M < GOAL_HEIGHT_M
        if shots is not None and rank >= 0:
            shots[rank] = replace(shots[rank], outcome="but" if scored else OVER if between else WIDE, line_z_m=line_z)
        if scored:
            _log(ball, now_s, BUT, team, ball.last_toucher)
            _settle_advantage(ball, fouls)
            ball.position, ball.velocity = point, Vec2(0.0, 0.0)
            _ground(ball)  # ballon mort, posé pour l'engagement (02a2)
            ball.restart = kickoff("away" if team == "home" else "home", players, now_s)
            return team
    if out is not None:  # ballon sorti (ticket v2-collectif/29) : mort, remise en jeu pour l'adversaire du dernier toucheur
        line, point = out
        toucher = next((p for p in players if p.name == ball.last_toucher), None)
        if ball.advantage is not None and toucher is not None and toucher.team != ball.advantage[0].team:
            _whistle(ball, ball.advantage[0], players, now_s, fouls)  # sortie perdue pendant l'avantage : on y revient
            return None
        _settle_advantage(ball, fouls)
        ball.restart = award(line, point, toucher, players, now_s)
        ball.position, ball.velocity = point, Vec2(0.0, 0.0)
        ball.receiver, ball.readers, ball.released_by, ball.plan = None, {}, None, None
        _ground(ball)
        ball.pass_from, ball.rebound, ball.shot_wide = None, False, False
        _clear_offside(ball)
        return None
    ball.position = end
    z0, vz0 = ball.z, ball.vz
    # en vol au début du pas (en l'air ou qui monte) : traînée seule, pas de roulement (ticket v2-realisme/14a2b)
    ball.velocity = freinage.step_velocity(ball.velocity, dt, z0 > 0.0 or vz0 > 0.0)
    if flight is not None:
        flight.elapsed_s += dt
    # Hauteur (ticket v2-hauteur-ballon/02a1) : chute exacte sur le pas, rebonds (vitesse horizontale × 0,85 chacun)
    airborne = z0 > 0.0 or vz0 != 0.0  # ballon en vol ou qui rebondit : plafond de chaque joueur ci-dessous (03a)
    in_first_flight = airborne and not ball.landed  # pas encore touché le sol depuis son lancement (02c)
    height = hauteur.step_height(z0, vz0, dt)
    if height.first_contact_s is not None:
        ball.landed = True  # premier contact au sol pendant ce pas (02c)
        if in_first_flight:  # fin de la sélection aérienne (15a2) : règle du 11g ; ses lecteurs, seuls possibles en vol
            ball.readers = {}
            beaten = ball.aerial_beaten  # battus d'un duel aérien (15b) : jusqu'à l'instant du rebond, pas avant
            duel_chance = ball.aerial_duel_probability  # chance du duel tranché, pour sa déviation (15e)
            _end_aerial_selection(ball)
            ball.aerial_beaten, ball.aerial_duel_probability = beaten, duel_chance
    ball.z, ball.vz = height.z, height.vz
    ball.velocity = ball.velocity * height.horizontal_keep
    ball.mode = AERIEN if hauteur.is_aerial(ball.z) else SOL  # pour l'API seulement ; contacts : plafonds (03a)
    if ball.velocity.length() < BALL_STOPPED_MPS:
        ball.receiver = None  # passe morte : ballon libre pour tous, plus de receveur désigné
        ball.readers = {}  # plus de passe à couper (ticket v2-collectif/25)
        _clear_offside(ball)  # plus de passe en cours : plus de hors-jeu à siffler
    if ball.shot_flight is not None:
        if ball.velocity.length() >= BALL_STOPPED_MPS:
            return None  # tir en vol : personne ne le touche avant la ligne (05b et 05c)
        # ponytail : tir mort avant la ligne (77 m de roulement à 30 m/s, davantage en vol), rendu au jeu, issue « en vol » ; plus un tir à côté
        # en vol non plus (réserve A5 de l'expert, 05h)
        ball.shot_flight, ball.shot_wide = None, False

    # Contact sur le trajet (ticket v2-collectif/25) : le ballon touche tout joueur qu'il frôle PENDANT le pas, pas
    # seulement au point d'arrivée ; le premier atteint tente le premier, quelle que soit son équipe. Le receveur visé
    # d'une passe l'attend et tend la jambe : il la touche à `RECEIVER_REACH_M` (ticket v2-realisme/18i).
    # Ballon en vol (ticket v2-hauteur-ballon/03a) : chacun le touche au premier instant de son passage à portée où le
    # ballon est sous son plafond (`portee`), sinon il passe au-dessus ; le premier qui l'atteint tente le premier. Au
    # sol, instant d'entrée et ordre de `_ball_contacts` inchangés.
    # Receveur visé qui allait à la poitrine (15a1) alors qu'un adversaire peut lui disputer le ballon à l'instant où sa
    # tête l'atteindrait : il l'attaque de la tête, ballon disputé (ticket v2-realisme/15c, réserve A2 de l'expert au 15b).
    reachable = []
    for entry, gap, player in _ball_contacts(start, ball.position, dt, players, ball):
        contact_s = entry * dt
        if airborne:
            exit_s = _exit_share(start, ball.position, dt, player, _reach_radius(player, ball)) * dt
            ceiling = _contact_ceiling(player, ball, in_first_flight)
            if player.name == ball.receiver and ceiling < portee.player_ceiling_m(player):
                head_s = _reach_instant(z0, vz0, portee.player_ceiling_m(player), entry * dt, exit_s,
                                        height.first_contact_s)
                if head_s is not None and _aerial_rival(player, head_s, start, ball.position, dt, z0, vz0,
                                                        height.first_contact_s, players, ball, now_s) is not None:
                    ball.aerial_contested = True
                    ceiling = portee.player_ceiling_m(player)
            contact_s = _reach_instant(z0, vz0, ceiling, entry * dt, exit_s, height.first_contact_s)
            if contact_s is None:
                continue  # le ballon passe au-dessus de lui
        reachable.append((contact_s, gap, player))
    reachable.sort(key=lambda hit: (hit[0], hit[1]))  # tri stable : au sol, l'ordre de `_ball_contacts`
    for contact_s, _, player in reachable:
        if now_s < ball.offside_out_until.get(player.name, 0.0):
            continue  # écarté de l'action après un coup franc : il recule, il ne joue pas ce ballon
        if now_s < ball.control_ban_until_s.get(player.name, 0.0):
            continue  # il vient de rater son contrôle : le ballon lui échappe
        if now_s < ball.unsettled_until_s.get(player.name, 0.0):
            continue  # déséquilibré après un contact perdu (ticket v2-realisme/12c) : il ne joue pas ce ballon
        if player.name in ball.aerial_beaten and (height.first_contact_s is None or contact_s < height.first_contact_s):
            continue  # il a perdu le duel aérien sur ce ballon (ticket v2-realisme/15b) : il le laisse passer jusqu'au sol
        disputed = False  # un duel aérien a eu lieu sur ce contact (15b) : le gagnant joue de la tête (15c)
        beaten, duel_chance = frozenset(), None
        if airborne and player.name not in ball.offside_watch:
            keeps, disputed = _wins_aerial_duel(player, contact_s, start, ball.position, dt, z0, vz0,
                                                height.first_contact_s, players, ball, now_s, in_first_flight)
            if not keeps:
                continue  # duel aérien perdu : le ballon va à l'adversaire, à son instant de contact
            disputed = disputed or bool(ball.aerial_beaten)  # gagnant d'un duel tranché plus tôt sur ce ballon
            beaten = frozenset(ball.aerial_beaten)  # lu avant `_ground`, qui oublie les battus
            duel_chance = ball.aerial_duel_probability  # lu avant `_ground` (15e)
        if player.name in ball.offside_watch:
            # Il touche le ballon en position de hors-jeu : coup franc indirect, même si le contrôle échoue
            # (« s'il le touche, c'est sifflé, point barre », directive du 28/10/2026).
            if offsides is not None:
                offsides.append(OffsideEvent(minute=now_s / 60.0, team=player.team, player=player.name,
                                             x=ball.position.x, y=ball.position.y))
            _log(ball, now_s, HORS_JEU, player.team, player.name)
            _award_offside_free_kick(ball, player, players, now_s)
            return None
        last = ball.log.last_event() if ball.log is not None else None
        if last is not None and last.kind in _LOST_BY and last.team != player.team:  # perte de balle (ticket 19b)
            _log(ball, now_s, PERTE, last.team, last.player, _LOST_BY[last.kind], player.name)
        ball.last_toucher = player.name  # contrôlé ou non, il l'a touché (ticket v2-collectif/29)
        # reçu à sa première retombée (02c) : il touche le ballon avant l'impact du pas, ballon qui redescend (en
        # montée : passe ordinaire, décision du propriétaire du 27/11/2026) ; lu avant `_ground`. Instant du contact
        # (03a) à la place de l'instant d'entrée à sa portée.
        caught_first_drop = (in_first_flight
                             and (height.first_contact_s is None or contact_s < height.first_contact_s)
                             and hauteur.height_at(z0, vz0, contact_s)[1] < 0.0)
        # tranche touchée ; au plafond exact (instant calculé par `_reach_instant`), l'arrondi peut le laisser un rien
        # au-dessus : ramené au plafond (tête, ou mains du gardien dans sa surface, 03b)
        band = portee.player_band(player, min(hauteur.step_height(z0, vz0, contact_s).z,
                                              _contact_ceiling(player, ball, in_first_flight))) if airborne else portee.PIED
        received = _received_as(ball, player, caught_first_drop)
        _ground(ball)  # touché : le ballon repart du sol (02a1)
        intended = ball.receiver == player.name
        ball.pass_from, ball.rebound, ball.shot_wide = None, False, False
        opponents = [p for p in players if p.team != player.team]
        ball.readers = {}  # la passe est finie, contrôlée ou non : personne ne court plus la couper
        ball.receiver = None
        ball.released_by = None  # quelqu'un d'autre a touché le ballon : le passeur peut de nouveau le jouer
        _clear_offside(ball)
        if disputed and band == portee.TETE:
            # duel aérien gagné de la tête (ticket v2-realisme/15c) : pas de contrôle, le ballon est joué aussitôt ; duel
            # serré : il peut n'être que dévié au contact des deux têtes (ticket v2-realisme/15e)
            if duel_chance is not None and deflected_in_duel(duel_chance):
                at = start + (ball.position - start) * (contact_s / dt) if dt > 0.0 else ball.position
                z_at, vz_at = hauteur.height_at(z0, vz0, contact_s)
                _deflect_in_duel(ball, player, at, max(0.0, z_at), vz_at, now_s)
            else:
                _play_header(ball, player, players, now_s, received, fouls, shots, memory, beaten)
            break
        if attempt_control(player, ball.velocity, opponents):
            # jeu à une touche (ticket v2-collectif/31a) : passe au sol qui lui est destinée, joueur de champ ; il décide
            # dès le tick suivant, et contrôle comme avant si son choix n'est pas une passe sans rotation
            first_time = intended and not caught_first_drop and player.poste != "GK" and thinks_one_touch(player, opponents)
            # contrôle orienté (ticket v2-collectif/31b), tiré à la réception ; appliqué s'il contrôle (pas de première)
            oriented = orients_control(player, ball.velocity)  # ballon dur : moins souvent orienté (31c)
            kind = reception_type(player.facing, player.position, player.team)  # au contact, avant d'orienter (07d)
            running = player.velocity.length() >= FACING_RUN_SPEED_MPS  # lancé dans sa course : pas « à l'aveugle »
            blind = blind_reception(player.facing, ball.velocity, running)  # ballon dans le dos (07d, A1 du 07c)
            timed_kind = DOS_AU_JEU if blind else kind  # type qui règle la durée du contrôle
            if receptions is not None:  # type de réception, tracé (ticket v2-realisme/07c)
                seen_back = memory.reading(player, opponents, now_s) if memory is not None else MemoryReading()  # 08b
                receptions.append(ReceptionEvent(
                    minute=now_s / 60.0, team=player.team, player=player.name, poste=player.poste,
                    kind=kind,
                    facing_goal_deg=facing_to_goal_deg(player.facing, player.position, player.team),
                    ball_facing_deg=_ball_facing_deg(player.facing, ball.velocity),
                    origin=received, intended=intended, memory_age_s=seen_back.age_mean_s,
                    memory_error_mean_m=seen_back.error_mean_m, memory_error_max_m=seen_back.error_max_m,
                    oriented=oriented, first_time=first_time, ball_speed_mps=ball.velocity.length(), blind=blind,
                    facing_run=player.facing_run, x=player.position.x, y=player.position.y, band=band))  # 07g, 10d, 03a
            ball.holder = player.name
            ball.came_from = (player.name, received, player.position)
            ball.hesitation.pop(player.name, None)  # il a le ballon : il joue, il n'attend plus
            ball.position = player.position
            ball.one_touch = None
            if first_time:
                ball.one_touch = (player.name, now_s + 2.0 * DECISION_INTERVAL_S, oriented, ball.velocity, timed_kind)
                ball.next_decision_s = now_s
            else:
                _orient(player, ball.velocity, oriented)
                ball.next_decision_s = now_s + reception_delay_s(player, opponents, oriented, timed_kind)
            ball.receiving = True
            ball.velocity = Vec2(0.0, 0.0)
        else:
            # Contrôle raté : le ballon s'échappe vraiment (déviation, moitié de sa vitesse) et le même joueur ne peut
            # retenter qu'après `MISS_RETRY_S` ; il repart du bord du joueur, jamais superposé.
            _log(ball, now_s, CONTROLE_RATE, player.team, player.name)
            ball.velocity = missed_control_velocity(player, ball.velocity, opponents)
            ball.position = clamp_to_pitch(player.position + ball.velocity.normalized() * CONTROL_RADIUS_M)
            ball.control_ban_until_s[player.name] = now_s + MISS_RETRY_S
        break
    if height.first_contact_s is not None:
        ball.aerial_beaten = set()  # au sol, les duels aériens perdus sont oubliés, après les contacts du pas (15b)
    return None


def _free_to_play(player: PlayerState, ball: BallState, now_s: float) -> bool:
    """Le joueur peut jouer ce ballon : ni écarté après un coup franc, ni après un contrôle raté, ni déséquilibré
    (mêmes filtres que la boucle de contact de `_step_loose_ball`), ni battu dans un duel aérien sur ce ballon (15b)."""
    return (now_s >= ball.offside_out_until.get(player.name, 0.0)
            and now_s >= ball.control_ban_until_s.get(player.name, 0.0)
            and now_s >= ball.unsettled_until_s.get(player.name, 0.0)
            and player.name not in ball.aerial_beaten and player.name not in ball.offside_watch)


def _window_shares(r0: Vec2, r1: Vec2, radius: float) -> tuple[float, float, float] | None:
    """Entrée, sortie (parts 0 à 1 du segment relatif `r0` -> `r1`) dans le disque de rayon `radius`, et distance la
    plus courte ; `None` si le segment n'y entre pas."""
    seg = r1 - r0
    a = seg.x * seg.x + seg.y * seg.y
    if a < 1e-12:
        return (0.0, 1.0, r0.length()) if r0.length() < radius else None
    b = 2.0 * (r0.x * seg.x + r0.y * seg.y)
    c = r0.x * r0.x + r0.y * r0.y - radius * radius
    disc = b * b - 4.0 * a * c
    if disc < 0.0:
        return None
    root = math.sqrt(disc)
    entry, out = (-b - root) / (2.0 * a), (-b + root) / (2.0 * a)
    if out < 0.0 or entry > 1.0:
        return None
    s = min(1.0, max(0.0, -(r0.x * seg.x + r0.y * seg.y) / a))
    return max(0.0, entry), min(1.0, out), (r0 + seg * s).length()


def _aerial_rival(first: PlayerState, contact_s: float, start: Vec2, end: Vec2, dt: float, z0: float, vz0: float,
                  ground_s: float | None, players: list[PlayerState], ball: BallState,
                  now_s: float) -> tuple[PlayerState, float, Vec2] | None:
    """Adversaire de champ de `first` qui peut toucher le ballon aérien dans les `AERIAL_DUEL_WINDOW_S` qui suivent
    l'instant de contact de `first` (`contact_s`, depuis le début du pas), à son plafond (`portee.player_ceiling_m`)
    et au-dessus de ses pieds : le plus tôt arrivé (puis le plus proche, puis le nom). Ballon et joueurs prolongés en
    ligne droite sur la fenêtre. Rend (rival, instant de son contact, point du ballon à l'instant de `first`)."""
    ball_v = (end - start) * (1.0 / dt)
    at = start + ball_v * contact_s
    window_end = at + ball_v * AERIAL_DUEL_WINDOW_S
    best = None
    for q in players:
        if q.team == first.team or q.poste == "GK" or not _free_to_play(q, ball, now_s):
            continue
        q0 = q.position - q.velocity * (dt - contact_s)  # sa place à l'instant de contact de `first`
        shares = _window_shares(at - q0, window_end - (q0 + q.velocity * AERIAL_DUEL_WINDOW_S), _reach_radius(q, ball))
        if shares is None:
            continue
        ceiling = portee.player_ceiling_m(q)
        reach = _reach_instant(z0, vz0, ceiling, contact_s + shares[0] * AERIAL_DUEL_WINDOW_S,
                               contact_s + shares[1] * AERIAL_DUEL_WINDOW_S, ground_s)
        if reach is None:
            continue
        z = max(0.0, hauteur.height_at(z0, vz0, reach)[0])
        if portee.player_band(q, min(z, ceiling)) == portee.PIED:
            continue  # ballon à ses pieds : pas un duel aérien
        key = (reach, shares[2], q.name)
        if best is None or key < best[0]:
            best = (key, q)
    return None if best is None else (best[1], best[0][0], at)


def _wins_aerial_duel(player: PlayerState, contact_s: float, start: Vec2, end: Vec2, dt: float, z0: float, vz0: float,
                      ground_s: float | None, players: list[PlayerState], ball: BallState, now_s: float,
                      in_first_flight: bool) -> tuple[bool, bool]:
    """Duel aérien (ticket v2-realisme/15b) : `player`, premier à toucher le ballon en vol, joueur de champ, au-dessus de
    ses pieds, le dispute à l'adversaire qui peut le toucher dans la fenêtre (`_aerial_rival`). Chance : hauteurs
    atteintes, Strength, élans (`duel.aerial_duel_probability`), tirée sur le flux DUEL. Vrai s'il garde le contact
    (pas de rival, ou duel gagné) ; perdu, il est battu sur ce ballon (`ball.aerial_beaten`) et le rival le touche à
    son instant. Tracé (`trace.AerialDuelEvent`), sans entrée au journal des événements. Rend (garde le contact, duel
    disputé) : le second vrai seulement si un rival a été trouvé (le gagnant joue alors de la tête, ticket 15c)."""
    if player.poste == "GK":
        return True, False  # gardien : mains (03b) ; sorties aériennes au v2-attributs-restants/03a
    ceiling = _contact_ceiling(player, ball, in_first_flight)
    if portee.player_band(player, min(max(0.0, hauteur.height_at(z0, vz0, contact_s)[0]), ceiling)) == portee.PIED:
        return True, False
    found = _aerial_rival(player, contact_s, start, end, dt, z0, vz0, ground_s, players, ball, now_s)
    if found is None:
        return True, False
    rival, _, at = found
    ball.aerial_contested = True  # ballon disputé (réserve A2 de l'expert au 15b, ticket 15c)
    first_reach, rival_reach = portee.player_ceiling_m(player), portee.player_ceiling_m(rival)
    probability = aerial_duel_probability(player, rival, first_reach, rival_reach,
                                          aerial_momentum_mps(player, at), aerial_momentum_mps(rival, at))
    wins = resolve_aerial_duel(probability)
    ball.aerial_duel_probability = probability  # pour la déviation du duel (15e)
    loser = rival if wins else player
    ball.aerial_beaten.add(loser.name)
    if ball.aerial_duel_log is not None:
        ball.aerial_duel_log.append(AerialDuelEvent(now_s / 60.0, player.name, player.team, rival.name, first_reach,
                                                    rival_reach, probability, (player if wins else rival).name,
                                                    at.x, at.y))
    return wins, True


def _deflect_in_duel(ball: BallState, player: PlayerState, at: Vec2, z_at: float, vz_in: float, now_s: float) -> None:
    """Tête déviée dans le duel (ticket v2-realisme/15e) : le ballon, arrivé à `at` avec sa vitesse horizontale et la
    vitesse verticale `vz_in`, touche la tête du gagnant sans être joué ; déviation physique du 05d (`possession.deflect`,
    corps de rayon `CONTROL_RADIUS_M` centré sur le joueur, flux DUEL), vitesse verticale renvoyée vers le haut avec la
    même restitution, depuis la hauteur du contact `z_at` (réserve A1 de l'expert : pas du sol) ; ballon libre, que le
    dévieur ne rejoue pas aussitôt. Tracé comme une tête (`HeaderEvent`), au
    journal comme un contrôle raté (le ballon lui échappe)."""
    ball.velocity = deflect(ball.velocity, at, player.position, CONTROL_RADIUS_M, DUEL_FLUX)
    ball.position = clamp_to_pitch(player.position + ball.velocity.normalized() * CONTROL_RADIUS_M)
    ball.z, ball.vz = z_at, DEFLECTION_RESTITUTION * abs(vz_in)  # repart de la tête, vers le haut
    ball.holder, ball.receiver, ball.readers, ball.pass_from = None, None, {}, None
    ball.last_toucher = player.name
    ball.control_ban_until_s[player.name] = now_s + MISS_RETRY_S
    _log(ball, now_s, CONTROLE_RATE, player.team, player.name, DEVIEE)
    if ball.header_log is not None:
        ball.header_log.append(HeaderEvent(now_s / 60.0, player.team, player.name, DEVIEE, None, ball.velocity.length(),
                                           player.position.x, player.position.y))


@dataclass(frozen=True)
class _HeaderShot:
    """Tête au but (ticket v2-realisme/15c), exécutée par le chemin du tir (`_execute`) avec `header` vrai."""
    kind: str = "shot"
    header: bool = True
    beaten: frozenset = frozenset()  # adversaires battus dans le duel aérien : ni pression ni contre sur cette tête


def _play_header(ball: BallState, player: PlayerState, players: list[PlayerState], now_s: float, received: str,
                 fouls: list[FoulEvent] | None, shots: list[ShotEvent] | None,
                 memory: PerceptionMemory | None, beaten: frozenset = frozenset()) -> None:
    """Le gagnant d'un duel aérien joue le ballon de la tête (ticket v2-realisme/15c, geste choisi par
    `tete.choose_header`) : tête au but par la résolution physique du tir (05a, Heading à la place de Finishing, ballon
    à `tete.header_speed_mps`), sans pression ni contre de l'adversaire battu dans le duel (`beaten`) ; remise de la tête, en l'air, au coéquipier choisi (direction tirée selon Heading,
    vitesse de la passe plafonnée à celle de sa tête, sélection aérienne 15a2 et hors-jeu comme une passe) ; dégagement
    de la tête, en l'air, à l'opposé de son but (`tete.clearance_distance_m`). Tracé (`trace.HeaderEvent`)."""
    mates = [p for p in players if p.team == player.team]
    opponents = [p for p in players if p.team != player.team]
    kind, target = choose_header(player, mates, opponents)
    ball.position = player.position
    ball.came_from = (player.name, received, player.position)  # origine d'une tête au but (28b)
    if kind == TETE_AU_BUT:
        keeper = _goalkeeper("away" if player.team == "home" else "home", players)
        _execute(ball, player, _HeaderShot(beaten=beaten), players, opponents, _OPPONENT_GOAL[player.team], keeper, now_s, False,
                 fouls, shots, lost=False, memory=memory)
    else:
        if target is not None:
            distance = player.position.distance_to(target.position)
            speed = min(header_speed_mps(player), freinage.launch_speed(distance, IDEAL_ARRIVAL_MPS))
            aim = (target.position - player.position).normalized()
        else:
            distance, speed, aim = clearance_distance_m(player), header_speed_mps(player), clearance_direction(player)
        ball.velocity = turned(aim, header_direction_sigma_rad(player), PASSE_FLUX) * speed
        _log(ball, now_s, PASSE, player.team, player.name, kind, target.name if target is not None else None)
        ball.holder = None
        ball.pass_from = player.position
        ball.last_toucher = ball.released_by = player.name
        ball.last_pass_team = player.team
        ball.receiver = target.name if target is not None else None
        ball.plan = None
        ball.readers = {}
        _launch_aerial(ball, distance)
        _select_aerial(ball, players, player.team, kind, now_s)
        if target is not None:
            _flag_offside(ball, player, players, now_s)
    if ball.header_log is not None:
        ball.header_log.append(HeaderEvent(now_s / 60.0, player.team, player.name, kind,
                                           target.name if target is not None else None, ball.velocity.length(),
                                           player.position.x, player.position.y))


def _orient(player: PlayerState, ball_velocity: Vec2, oriented: bool) -> None:
    """Contrôle orienté (ticket v2-collectif/31b) : le premier contact tourne aussitôt le corps vers le jeu, côté but,
    en gardant devant lui le ballon reçu (`reception.open_facing`, règle du 07c). Non orienté : le cap ne bouge pas."""
    if oriented and ball_velocity.length() > 1e-9:
        player.facing = open_facing(player.position, player.position - ball_velocity, player.team, player.facing)


def _ball_facing_deg(facing: Vec2, ball_velocity: Vec2) -> float:
    """Angle entre le cap du receveur et la direction d'où vient le ballon (ticket v2-realisme/07c) : 0 s'il lui fait
    face, 180 s'il arrive dans son dos ; 0 pour un ballon arrêté."""
    if ball_velocity.length() < 1e-9:
        return 0.0
    coming_from = ball_velocity * -1.0
    return math.degrees(math.acos(max(-1.0, min(1.0, (facing.x * coming_from.x + facing.y * coming_from.y)
                                                 / coming_from.length()))))


def _reach_instant(z0: float, vz0: float, ceiling: float, t_in: float, t_out: float,
                   ground_s: float | None) -> float | None:
    """Premier instant de [`t_in`, `t_out`] où le bas du ballon (`z0`, `vz0` au début du pas) est sous `ceiling`, ou
    `None` (ticket v2-hauteur-ballon/03a). Après le premier rebond du pas, seul l'instant d'entrée compte : un ballon qui
    rebondit au-dessus d'un plafond ne redescend pas dessous dans le même pas."""
    if hauteur.step_height(z0, vz0, t_in).z <= ceiling:
        return t_in
    if ground_s is not None and t_in >= ground_s:
        return None
    return portee.first_reachable_s(z0, vz0, ceiling, t_in, t_out if ground_s is None else min(t_out, ground_s))


def _contact_ceiling(player: PlayerState, ball: BallState, in_first_flight: bool) -> float:
    """Plafond de contact de `player` sur le ballon en vol (ticket v2-hauteur-ballon/03a) : sa tête en saut (mains du
    gardien dans sa surface, 03b), sauf pour le receveur visé sur le premier vol de la passe, qui laisse descendre le
    ballon jusqu'à sa poitrine (`portee.player_body_ceiling_m`) : personne ne le lui conteste encore (ticket
    v2-realisme/15a1, option A du propriétaire du 27/11/2026 ; le ballon disputé reprend la tête au 15a2). Centre de
    coup de pied arrêté dans la surface (`ball.set_piece_cross`, corner ou coup franc, option 2 du propriétaire du
    28/11/2026, réserve A1 de l'expert) ou ballon disputé (`ball.aerial_contested`, un adversaire retenu qui y arrive au
    plus tard avec lui, ticket 15a2) : le receveur garde sa tête. Après le premier contact au sol, plafond ordinaire."""
    if in_first_flight and player.name == ball.receiver and not ball.set_piece_cross and not ball.aerial_contested:
        return portee.player_body_ceiling_m(player)
    return portee.player_ceiling_m(player)


def _reach_radius(player: PlayerState, ball: BallState) -> float:
    """Rayon de contact de `player` avec le ballon en jeu (même règle que `_ball_contacts`)."""
    if player.name == ball.receiver:
        return RECEIVER_REACH_M
    if player.name in ball.readers:
        return READER_REACH_M
    return CONTROL_RADIUS_M


def _exit_share(start: Vec2, end: Vec2, dt: float, player: PlayerState, radius: float) -> float:
    """Part du pas (0 à 1) où le ballon sort du rayon `radius` du joueur, en mouvement relatif comme `_contacts` ; 1
    s'il y est encore en fin de pas (ticket v2-hauteur-ballon/03a)."""
    r0 = start - (player.position - player.velocity * dt)
    seg = (end - player.position) - r0
    a = seg.x * seg.x + seg.y * seg.y
    if a < 1e-12:
        return 1.0
    b = 2.0 * (r0.x * seg.x + r0.y * seg.y)
    c = r0.x * r0.x + r0.y * r0.y - radius * radius
    disc = b * b - 4.0 * a * c
    if disc < 0.0:
        return 1.0
    return min(1.0, max(0.0, (-b + math.sqrt(disc)) / (2.0 * a)))


def _ball_contacts(start: Vec2, end: Vec2, dt: float, players: list[PlayerState],
                   ball: BallState) -> list[tuple[float, float, PlayerState]]:
    """`_contacts` du ballon en jeu : `CONTROL_RADIUS_M` pour tous, sauf le receveur visé de la passe en cours, à
    `RECEIVER_REACH_M` (ticket v2-realisme/18i), et les défenseurs qui l'ont lue, à `READER_REACH_M` (ticket 18j)."""
    if ball.receiver is None and not ball.readers:
        return _contacts(start, end, dt, players, ball.released_by)
    others = [p for p in players if p.name != ball.receiver and p.name not in ball.readers]
    receiver = [p for p in players if p.name == ball.receiver]
    readers = [p for p in players if p.name in ball.readers and p.name != ball.receiver]
    hits = (_contacts(start, end, dt, others, ball.released_by)
            + _contacts(start, end, dt, receiver, ball.released_by, RECEIVER_REACH_M)
            + _contacts(start, end, dt, readers, ball.released_by, READER_REACH_M))
    hits.sort(key=lambda hit: (hit[0], hit[1]))  # même ordre que `_contacts`
    return hits


def _contacts(start: Vec2, end: Vec2, dt: float, players: list[PlayerState],
              released_by: str | None = None, radius: float = CONTROL_RADIUS_M) -> list[tuple[float, float, PlayerState]]:
    """Joueurs que le ballon frôle à moins de `radius` (par défaut `CONTROL_RADIUS_M`) pendant le pas, de `start` à `end`, triés par
    instant de contact (0 = début du pas). Mouvement relatif : le joueur a lui aussi bougé pendant ce pas (sa
    position de début est estimée par sa vitesse). `released_by` : passeur du ballon, qui ne touche pas sa passe
    tant qu'elle s'éloigne de lui."""
    hits = []
    for player in players:
        r0 = start - (player.position - player.velocity * dt)  # ballon vu du joueur, en début de pas
        r1 = end - player.position  # et en fin de pas
        seg = r1 - r0
        length2 = seg.x * seg.x + seg.y * seg.y
        # Sa propre passe qui part de ses pieds : il ne la touche pas en la lâchant. « Elle s'éloigne » se juge sur la
        # distance, pas sur la direction de r0 : au départ r0 est presque nul et sa direction n'est que l'erreur
        # d'estimation de sa position de début de pas (ticket v2-collectif/26).
        if (player.name == released_by and length2 >= 1e-12 and r0.length() < CONTROL_RADIUS_M
                and r1.length() >= r0.length()):
            continue
        s = 0.0 if length2 < 1e-12 else min(1.0, max(0.0, -(r0.x * seg.x + r0.y * seg.y) / length2))
        closest = r0 + seg * s
        if closest.length() < radius:
            # instant d'entrée dans le rayon (pas seulement du point le plus proche) : le premier atteint tente
            # le premier
            if length2 < 1e-12 or r0.length() < radius:
                entry = 0.0
            else:
                back = math.sqrt(max(0.0, radius**2 - closest.length() ** 2) / length2)
                entry = max(0.0, s - back)
            hits.append((entry, closest.length(), player))
    hits.sort(key=lambda hit: (hit[0], hit[1]))  # à égalité (déjà au contact), le plus proche d'abord
    return hits


KEEPER_TO_BALL_ACTIONS = ("aller au ballon", "venir au ballon")  # sortie et prise de balle du gardien (11f, réserve A1)


def _step_player(
    player: PlayerState,
    ball: BallState,
    dt: float,
    minute: float,
    players: list[PlayerState] | None = None,
    runs: dict[str, tuple[Vec2, float]] | None = None,
    intentions: dict[str, Intention] | None = None,
    situations: SituationTracker | None = None,
    bloc: Bloc | None = None,
    defense: DefensiveRoles | None = None,
    transition: TransitionPlay | None = None,
    played_minute: float | None = None,
    scanning: bool = False,
) -> PlayerState:
    """Un tick d'un joueur : son cerveau (`cerveau.think` : perception, interprétation, décision) donne son
    intention, puis l'exécution le déplace vers la cible, à l'intensité voulue (ADR 0001). `runs` : espaces visés
    par les coéquipiers du porteur (Off the Ball) ; `intentions` : si fourni, reçoit l'intention du joueur ; `bloc` :
    bloc de référence de chaque équipe (ticket v2-collectif/04), où il se replace et d'où partent ses appels ;
    `defense` : rôles défensifs de l'équipe sans ballon (ticket v2-collectif/07)."""
    perceived = situations.perceived(player, minute * 60.0) if situations is not None else None
    previous = intentions.get(player.name) if intentions is not None else None  # réaction à la perte (ticket 10)
    intention = think(player, ball, players or [], minute, runs, perceived, bloc, defense, transition, previous, scanning)
    if intentions is not None:
        intentions[player.name] = intention
    # Temps de jeu (`played_minute`) transmis à `step`, qui ne le lit plus depuis la réserve d'énergie (ticket
    # v2-realisme/12e) ; ponytail: paramètre gardé pour ses appelants, à retirer au premier ticket qui touche `step`.
    # Cap (tickets v2-realisme/07a et 07c) : il regarde le ballon ; receveur visé d'une passe en vol, il s'ouvre vers le
    # but adverse en gardant le ballon devant lui (`reception.open_facing`), le temps que sa rotation le permet.
    look_at = ball.position
    turning = ball.pending is not None and ball.pending[0] == player.name
    if turning:  # il se retourne vers son geste (ticket 07e)
        action = ball.pending[1]  # vers la position actuelle du receveur (A4 de l'expert)
        look_at = next((p.position for p in (players or []) if p.name == action.target.name), action.target.position) \
            if action.kind == "pass" else _OPPONENT_GOAL[player.team]
    elif ball.holder == player.name:
        # porteur : le ballon est à ses pieds (à sa position du tick précédent) ; il s'oriente selon sa course et garde
        # son cap à l'arrêt (ticket 07e : avant, en course lente, il « regardait » ce point derrière lui)
        look_at = None
    elif ball.receiver == player.name and ball.holder is None:
        look_at = player.position + open_facing(player.position, ball.position, player.team, player.facing) * 50.0
    # évitement des coéquipiers (ticket v2-realisme/11f) : cible infléchie ou intensité réduite, côté tenu 0,2 s ; le
    # receveur visé, le gardien qui va au ballon et le désigné sur ballon libre ont la priorité, comme le porteur
    # (réserve A1). Le gardien garde toujours le rôle « gardien » (`cerveau._keeper`) : sa sortie ou sa prise de balle se
    # lit à son action, celle que `decide` donne au ballon libre et au receveur (rejet A1 du passage 2 de l'expert).
    # Le gardien qui va au ballon passe avant le désigné de champ sur ballon libre (« ballon du gardien »), lu dans les
    # intentions du pas (ou du précédent pour un gardien pas encore joué).
    if player.poste == "GK":
        priority = intention.action in KEEPER_TO_BALL_ACTIONS
    else:
        keeper_out = intentions is not None and any(
            p.poste == "GK" and p.team == player.team and p.name in intentions
            and intentions[p.name].action in KEEPER_TO_BALL_ACTIONS for p in players or [])
        priority = intention.role == RECEVEUR or (intention.role == BALLON_LIBRE and not keeper_out
                                                  and nearest_field_player(player, ball, players or [player]))
    avoid = avoid_teammates(player, intention.target, intention.intensity, players or [], ball.holder, minute * 60.0,
                            player.avoid_side, player.avoid_side_until_s, intention.target_velocity, priority)
    moved = step(player, dt, avoid.target, minute if played_minute is None else played_minute, avoid.intensity,
                 avoid.target_velocity, look_at=look_at, turning=turning)
    return replace(moved, avoid_side=avoid.side, avoid_side_until_s=avoid.side_until_s)


def _record_pressers(defense: DefensiveRoles, players: list[PlayerState], minute: float, last: dict[str, str],
                     records: list[PressRecord]) -> None:
    """Trace les changements de presseur de chaque équipe (ticket v2-realisme/10a), lecture seule."""
    by_name = {p.name: p for p in players}
    current = {by_name[n].team: (n, a) for n, a in defense.assignments.items() if a.role == PRESSEUR}
    for team in ("home", "away"):
        name, assigned = current.get(team, ("", None))
        if name == last.get(team, ""):
            continue
        last[team] = name
        reference = assigned.reference if assigned is not None else None
        records.append(PressRecord(minute, team, name, by_name[name].poste if name else "",
                                   assigned.zone if assigned is not None else None,
                                   assigned.target.distance_to(reference) if reference is not None else None))


def _record_line_exits(defense: DefensiveRoles, players: list[PlayerState], minute: float,
                       last: dict[str, tuple[str, bool, bool, bool]], records: list[LineExitRecord]) -> None:
    """Trace les changements d'état des défenseurs centraux (ticket v2-realisme/10b), lecture seule : sorti de sa ligne
    pour presser, marquer ou couvrir, place couverte par un partenaire, place menacée par un adversaire."""
    for p in players:
        if p.poste != "DC":
            continue
        assigned = defense.assignments.get(p.name)
        state = ("", False, False, False)
        if assigned is not None and assigned.role in (PRESSEUR, MARQUAGE, COUVERTURE) and assigned.reference is not None:
            place = assigned.reference
            if line_exit(p.position, place, own_goal(p.team)):
                covered = any(m.team == p.team and m.poste != "GK" and m.name != p.name
                              and m.position.distance_to(place) <= HOLE_FILLED_M for m in players)
                threatened = any(m.team != p.team and m.poste != "GK" and m.position.distance_to(place) <= HOLE_DANGER_M
                                 for m in players)
                state = (assigned.role, True, covered, threatened)
        if last.get(p.name, ("", False, False, False)) != state:
            last[p.name] = state
            records.append(LineExitRecord(minute, p.team, p.name, state[0], *state[1:]))


def simulate_match(
    home_club: Club,
    away_club: Club,
    *,
    duration_minutes: float = 90.0,
    tick_seconds: float = TICK_SECONDS,
    record_every: int = 10,
    observer: Callable[[float, list[PlayerState], BallState, str | None], None] | None = None,
    on_start: Callable[[MatchTrace], None] | None = None,
) -> MatchTrace:
    """Simule un match de bout en bout (Phase 1 : déplacement seul, pas encore de score) et
    retourne sa trace complète (voir `trace.py`). `record_every` : un tick sur N est conservé dans
    la trace (sous-échantillonnage du rendu, le calcul physique tourne à `tick_seconds` quoi qu'il
    arrive). `observer` : appelé à chaque tick avec (instant en s, joueurs, ballon, équipe qui vient de
    marquer ou None) -- lecture seule, pour les mesures (`scripts/measure_v2.py`), sans effet sur le jeu. `on_start` :
    reçoit la trace dès sa création, avant le premier tick : l'API la lit pendant qu'elle se remplit (rejeu en direct)."""
    # Flux aléatoires par sous-système (ticket v2-realisme/01a, D-V13) : un seul tirage du module `random` donne
    # la base du match ; chaque sous-système en dérive sa propre suite (01b).
    seed_streams(random.getrandbits(64))
    home_lineup = pick_best_formation(home_club)
    away_lineup = pick_best_formation(away_club)

    home_positions = initial_positions(home_lineup, attacking_right=True)
    away_positions = initial_positions(away_lineup, attacking_right=False)

    players = _build_players(home_lineup, "home", home_positions) + _build_players(away_lineup, "away", away_positions)
    ball = BallState(position=Vec2(PITCH_LENGTH_M / 2.0, PITCH_WIDTH_M / 2.0), velocity=Vec2(0.0, 0.0))
    # Coup d'envoi du match (ticket v2-collectif/29) par l'équipe tirée au sort (Loi 8) ; l'autre engage la 2e période
    # (ticket v2-coach-et-gestion-de-match/07).
    first = "home" if ARBITRAGE.random() < 0.5 else "away"
    ball.restart = kickoff(first, players, 0.0, dead_s=0.0)

    trace = MatchTrace(home=home_club.name, away=away_club.name, tick_seconds=tick_seconds * record_every)
    ball.log = EventLog(trace.events)  # journal des événements (ticket v2-realisme/19b)
    ball.aerial_log = trace.aerial_selections  # sélections sur ballon aérien (ticket v2-realisme/15a2)
    ball.aerial_duel_log = trace.aerial_duels  # duels aériens (ticket v2-realisme/15b)
    ball.header_log = trace.headers  # têtes jouées (ticket v2-realisme/15c)

    memory = PerceptionMemory(players, 0.0)  # ce que chacun a vu des autres (ticket v2-realisme/08b) : décision du porteur (08d), marquage et ligne (08e)
    scans = ScanTracker()  # tours de tête qui rafraîchissent cette mémoire (ticket v2-realisme/08c)
    scanning: set[str] = set()  # qui tourne la tête : en défense, il ne suit plus le ballon (ticket v2-realisme/08e)
    runs: dict[str, tuple[Vec2, float]] = {}  # espace visé par chaque joueur sans ballon (Off the Ball)
    intentions: dict[str, Intention] = {}  # intention de chaque joueur au dernier tick (ADR 0001)
    trace.reaction_delays_s = {p.name: reaction_delay_s(p) for p in players}
    if on_start is not None:
        on_start(trace)
    situations = SituationTracker(delays_s=dict(trace.reaction_delays_s))  # situation de jeu (ticket v2-collectif/03)
    bloc = Bloc.from_players(players)  # bloc de référence dynamique (ticket v2-collectif/04)
    defense = DefensiveRoles()  # rôles défensifs (ticket v2-collectif/07)
    transition = TransitionPlay()  # contre-attaque ou conservation après une récupération (ticket v2-collectif/11)
    chances = ChanceTracker(trace.chances)  # danger et grosses occasions, lecture seule (ticket v2-collectif/28c)
    scoring_team = None
    n_ticks = int(duration_minutes * 60.0 / tick_seconds)
    half_tick = n_ticks // 2
    # Temps additionnel (ticket v2-coach-et-gestion-de-match/03) : annoncé à la fin du temps réglementaire de chaque
    # période, puis la période se termine à la fin annoncée, sauf coup de pied arrêté déjà accordé (voir `LateSetPiece.whistle`).
    period, period_start_tick, regular_end_tick = 1, 0, half_tick
    end_tick: int | None = None
    last_situation: dict[str, str] = {}  # dernière situation tracée par équipe
    last_presser: dict[str, str] = {}  # dernier presseur tracé par équipe (ticket v2-realisme/10a)
    last_exit: dict[str, tuple[str, bool, bool, bool]] = {}  # dernier état tracé de chaque central (ticket v2-realisme/10b)
    last_depth: dict[str, str] = {}  # dernier couvreur de la profondeur tracé, par équipe (ticket v2-realisme/10c)
    late = LateSetPiece()
    i = 0
    while True:
        minute = i * tick_seconds / 60.0
        if end_tick is None and i >= regular_end_tick:
            start_min = period_start_tick * tick_seconds / 60.0
            n = added_minutes(period, duration_minutes / 2.0,
                              sum(1 for g in trace.goals if g.minute >= start_min),
                              sum(1 for f in trace.fouls if f.outcome == PENALTY and f.minute >= start_min),
                              f"{home_club.name}|{away_club.name}",
                              fouls=sum(1 for f in trace.fouls if f.minute >= start_min),
                              restarts=sum(1 for r in trace.restarts if r.minute >= start_min))
            trace.added_minutes.append(n)
            end_tick = i + round(n * 60.0 / tick_seconds)
            late = LateSetPiece(hard_stop_s=end_tick * tick_seconds + HARD_STOP_S)
        if end_tick is not None and i >= end_tick and late.whistle(ball, players, i * tick_seconds):
            chances.close_all(minute)
            if period == 2:
                break
            period, period_start_tick, end_tick = 2, i, None
            regular_end_tick = i + (n_ticks - half_tick)
        if i == period_start_tick and period == 2:
            # Mi-temps (ticket v2-coach-et-gestion-de-match/07) : l'action en cours s'arrête (passe ou tir en vol,
            # hors-jeu signalé, remise en attente), chacun reprend sa place de départ et l'autre équipe engage.
            # Même sens de jeu qu'en 1re période : l'écran retourne la scène (terrain symétrique, rien n'y dépend du
            # côté). Le replacement est immédiat : la pause n'est pas jouée, l'écran la cache derrière un bandeau.
            for p in players:
                p.position, p.velocity = p.home_target, Vec2(0.0, 0.0)
            ball = BallState(position=Vec2(PITCH_LENGTH_M / 2.0, PITCH_WIDTH_M / 2.0), velocity=Vec2(0.0, 0.0))
            ball.log = EventLog(trace.events)  # le journal continue en 2e période (ticket v2-realisme/19b)
            ball.aerial_log = trace.aerial_selections
            ball.aerial_duel_log = trace.aerial_duels
            ball.header_log = trace.headers
            ball.restart = kickoff("away" if first == "home" else "home", players, i * tick_seconds, dead_s=0.0)
            situations = SituationTracker(delays_s=dict(trace.reaction_delays_s))
            memory = PerceptionMemory(players, i * tick_seconds)  # tous alignés : chacun connaît la place de tous
            scans, scanning = ScanTracker(), set()
            bloc, defense, transition = Bloc.from_players(players), DefensiveRoles(), TransitionPlay()
            runs.clear()
            intentions.clear()
            scoring_team = None
            trace.second_half_start_minute = minute
        # Trace des seuls changements, d'une période à l'autre aussi (le suivi est remis à neuf à la mi-temps).
        for team, situation in situations.update(i * tick_seconds, ball, players, scoring_team).items():
            if situation != last_situation.get(team):
                last_situation[team] = situation
                trace.situations.append(SituationRecord(minute, team, situation))
        transition.update(situations, ball, players, i * tick_seconds)
        # la ligne et le marquage lisent la mémoire de perception (ticket v2-realisme/08e)
        bloc.update(players, ball, i * tick_seconds, memory)  # hauteur de ligne sans ballon (tickets 05 et 23)
        defense.update(players, ball, bloc, i * tick_seconds, situations.current, memory)  # contre-pressing (ticket 10)
        _record_pressers(defense, players, minute, last_presser, trace.pressers)
        _record_line_exits(defense, players, minute, last_exit, trace.line_exits)
        for team in ("home", "away"):  # couverture de la profondeur (ticket v2-realisme/10c), lecture seule
            cover = bloc.depth_cover.get(team, "")
            if last_depth.get(team, "") != cover:
                last_depth[team] = cover
                trace.depth_covers.append(DepthCoverRecord(minute, team, cover))
        played = played_minute(minute, trace.second_half_start_minute, half_tick * tick_seconds / 60.0)
        players = [_step_player(p, ball, tick_seconds, minute, players, runs, intentions, situations, bloc, defense,
                                transition, played_minute=played, scanning=p.name in scanning) for p in players]
        for loser in _resolve_player_collisions(players):  # contact perdu : Balance (ticket v2-realisme/12c)
            _unsettle(loser, ball, i * tick_seconds)
        _shoulder_duels(players, ball, i * tick_seconds, trace.fouls)  # duel d'épaule à la course (11c)
        scanning = scans.update(players, ball.holder, i * tick_seconds, tick_seconds, trace.scans)  # tours de tête (08c)
        memory.update(players, i * tick_seconds, scanning)
        scoring_team = _step_ball(ball, tick_seconds, players, i * tick_seconds, trace.decisions, trace.offsides,
                                  transition.mode, trace.restarts, trace.fouls,
                                  trace.shots, trace.receptions, memory)
        if scoring_team is not None:
            scorer = next((p for p in players if p.name == ball.last_toucher), None)  # l'engagement n'y touche pas
            trace.record_goal(scoring_team, minute, scorer.name if scorer is not None else None,
                              scorer is not None and scorer.team != scoring_team)
        chances.update(minute, ball, players, trace.shots, lambda p: _danger_origin(ball, p))
        if observer is not None:
            observer(i * tick_seconds, players, ball, scoring_team)

        trace.record_ball(minute, ball.position, ball.mode, ball.holder,  # piste fine du ballon (v2-correctifs-ecran/04a)
                          dead=ball.restart is not None, z=ball.z)  # ballon mort, pour les coupures de l'écran (04b)
        if i % record_every == 0:
            trace.record(
                minute,
                [PlayerSnapshot(name=p.name, team=p.team, poste=p.poste, position=p.position,
                                intention=intentions.get(p.name), role=p.role, energy=p.condition.energy,
                                facing=p.facing)
                 for p in players],
                BallSnapshot(position=ball.position, holder=ball.holder, mode=ball.mode, dead=ball.restart is not None,
                             z=ball.z),
            )
        i += 1

    return trace
