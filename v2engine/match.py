"""Orchestration d'un match V2, Phase 1 (déplacement, docs/PLAN_V2.md) : place les 22 titulaires
réels d'un match sur un terrain 2D et les fait bouger -- vers leur position de formation, ou vers
le ballon s'ils en sont proches (IA placeholder volontairement simpliste, D-V08 ; la vraie prise
de décision vient en Phase 5+). Calcule une trace complète du match une fois (voir `trace.py`,
D-V04) ; un rendu, pas encore construit, la rejouera ensuite. Une seule fonction pour le mode
"regardé" et le mode "tout simuler sans regarder" (D-V05) : seul le rendu, en aval, est optionnel
-- rien ici ne dépend de si le match sera affiché."""

from __future__ import annotations

import bisect
import math
import random
from collections.abc import Callable
from dataclasses import dataclass, replace

from ligue1sim.clubs import Club
from ligue1sim.lineup import Lineup, pick_best_formation
from ligue1sim.pitch_geometry import GOAL_HEIGHT_M, GOAL_WIDTH_M

from v2engine.attributes import duel_probability
from v2engine.condition import effective_rating, intrinsic_rating
from v2engine.trace import (ARRET, BUT, CONTOURNEMENT, CROCHET, TACLE_GLISSE, CONTRE, CONTROLE_RATE, DEGAGEMENT, DUEL_EPAULE, FAUTE, HORS_JEU, PASSE, PERTE,
                            PLONGEON, REMISE, TACLE_CONTRE, TETE_AMORTI, TETE_DEGAGEMENT, TETE_REMISE, TETE_TIR, TOUCHE_LONGUE,
                            EventLog)
from v2engine.trace import TIR as TIR_EVENT  # `TIR` est le flux aléatoire des tirs (v2engine.flux)
from v2engine.anticipation import pass_readers, reaction_delay_s, receiving_point
from v2engine.entente import MISREAD_TURN_S, read_probability, understanding_note
from v2engine.ball_state import BallState, ShotFlight
from v2engine.bloc import Bloc, build_up_pressed, builds_up
from v2engine.consignes import team_instructions
from v2engine.danger import danger
from v2engine.evitement import avoid_teammates
from v2engine.duel import (CONTACT_MIN_CLOSING_MPS, SHOULDER_COOLDOWN_S, SHOULDER_PUSH_M, SHOULDER_PUSH_STEPS,
                           after_contact_delay_s,
                           after_contact_speed_loss, contact_share, loose_touch_probability, off_balance_penalty,
                           OFF_BALANCE_S, foul_severity, resolve_shoulder_duel, resolve_tackle,
                           shoulder_contact, should_attempt_tackle, defensive_urgency, tackle_attempt_factor,
                           best_placed_tackler, beaten_direction, hook_succeeds, slide_candidates, SLIDE_ATTEMPT_FACTOR,
                           SLIDE_DOWN_S, SLIDE_RADIUS_M, take_on_side, take_on_succeeds,
                           TAKE_ON_BEATEN_S, tackle_deflection)
from v2engine.flux import ARBITRAGE, DUEL, LECTURE, PERCEPTION, TIR, seed_streams
from v2engine.formation import initial_positions
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2, clamp_to_pitch, exit_point, in_penalty_area
from v2engine.attaque_surface import BoxAttacker, reception_spots, select_box_attackers, select_box_guard
from v2engine.movement import FACING_RUN_SPEED_MPS, PlayerState, max_speed_mps, step
from v2engine.cerveau import (BALLON_LIBRE, GOAL_CENTER_Y, OPPONENT_GOAL, RECEVEUR, Intention, designate_chasers,
                              nearest_field_player, think)
from v2engine.perception_memory import MemoryReading, PerceptionMemory
from v2engine.posture import defender_facing
from v2engine.scan import ScanTracker
from v2engine.vision import unseen
from v2engine.decision import (DECISION_INTERVAL_S, choose_action, clearance_direction, dribble_lost,
                               dribble_speed_factor, first_time_clearance, header_gesture, header_twin,
                               long_touch_velocity, thinks_one_touch)
from v2engine.defense import (BACKWARD_PASS_M, COUVERTURE, HOLE_DANGER_M, HOLE_FILLED_M, MARQUAGE, PRESSEUR,
                              DefensiveRoles, line_exit, own_goal)
from v2engine.occasion import ChanceTracker
from v2engine.offside import HESITATION_S, OFFSIDE_OUT_S, offside_at_pass, sees_the_flag_probability
from v2engine.possession import (BALL_STOPPED_MPS, MAX_PASS_MPS, MISS_RETRY_S, attempt_control, deflect,
                                 header_clearance_launch, header_spread, launch_speed_mps, missed_control_velocity,
                                 pass_launch, pass_velocity,
                                 PRESSURE_RADIUS_M,
                                 orients_control, reception_delay_s)
from v2engine.added_time import GRACE_S, HARD_STOP_S, added_minutes
from v2engine.personnalite import personality
from v2engine.horloge import MATCH_MINUTES, SHOWN_HALF_S, MatchClock
from v2engine.roles import STYLE_ROLE, style_plays_its_role, team_roles_from_styles
from v2engine.style_joueur import player_style
from v2engine.jeu_aerien import BALLON_AERIEN, contested, select_attackers
from v2engine.joueur_libre import audit_decision  # diagnostic du joueur libre (lot v2-realisme/L42a)
from v2engine import conduite, effet, freinage, gardien, hauteur, portee, rendez_vous
from v2engine.tete import NECK_MARGIN_M, header_max_speed_mps, neck_share
from v2engine.duel_aerien import BASCULE, DUEL_RADIUS_M, AerialChallenge, AerialDuelResult, LANDING_S, jumped
from v2engine.duel_aerien import EXCESSIVE_SHARE as AERIAL_EXCESSIVE_SHARE, RECKLESS_SHARE as AERIAL_RECKLESS_SHARE
from v2engine.duel_aerien import challenge as aerial_challenge, foul_chance as aerial_foul_chance
from v2engine.duel_aerien import resolve as resolve_aerial_duel, rival as aerial_rival, under as aerial_under
from v2engine.restart import (AERIEN, CORNER, FREE_KICK, KICKOFF, LONG_RESTART_M, PENALTY, PENALTY_CONVERSION, SOL,
                              THROW_IN, award, foul_restart, is_aerial, kickoff, settle_kickoff, restart_target)
from v2engine.shooting import (BLOCK_CHANCE, BLOCK_WIDTH_M, FLYING, FUMBLED, HELD, OVER, PARRIED, SHANKED, SHOT_AIM_HEIGHT_M,
                               SHOT_SPEED_SPREAD, WIDE, block_reach_m, draw_shot_error, fumble_velocity, fumbles, ground_strike_m,
                               KEEPER_DIVE, KEEPER_DIVE_REACH_M, KEEPER_LEAN_MPS, KEEPER_READ_RIGHT, KEEPER_WRONG_FOOTED, keeper_handling,
                               keeper_lean_odds, keeper_profile, keeper_reach_m, keeper_reaction, keeper_return_s, keeper_toward_mps,
                               lateral_reach_m, lean_side_y,
                               line_height_m, neutral_xg, occasion_quality, one_on_one, parry_velocity, post_shot_xg,
                               save_outcome, save_shares, screen_delay_s, screens_between, shank_velocity, shot_error_sigma,
                               shot_probability, shot_speed_mps, TIPPED)
from v2engine.situation import SituationTracker
from v2engine.transition import TransitionPlay
from v2engine.trace import (AerialChallengeRecord, AerialDuelRecord, AerialRecord, BoxAttackRecord, BallSnapshot, DecisionRecord, FoulEvent, MatchTrace, OffsideEvent, PlayerSnapshot, ShotEvent,
                            DepthCoverRecord, HeaderRecord, LineExitRecord, PressRecord, ReceptionEvent, RestartEvent, SituationRecord)
from v2engine.reception import (DOS_AU_JEU, blind_reception, facing_to_goal_deg, flight_time_s, open_facing,
                                 pinned_from_behind, reception_type)

# But adverse d'une équipe, par convention de ce moteur (voir `formation.initial_positions`,
# D-V03 : domicile attaque vers x=PITCH_LENGTH_M, extérieur vers x=0).
_OPPONENT_GOAL = OPPONENT_GOAL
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
PLAYER_RADIUS_M = portee.PLAYER_RADIUS_M
CONTROL_RADIUS_M = portee.CONTROL_RADIUS_M  # distance de contact ballon-joueur (Phase 2), définie dans `portee` (ticket L101)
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
# Relance du gardien lâchée des mains (ticket v2-collectif/15e2b, R1, validé par le propriétaire le 03/12/2026) : la
# Loi 12 punit le joueur qui empêche le gardien de lâcher le ballon des mains ou tente de le jouer pendant qu'il le
# lâche ; aucun adversaire ne touche donc le ballon à moins de `HANDS_RELEASE_PROTECTED_M` de son point de lâcher.
HANDS_RELEASE_PROTECTED_M = 2.0
# Un duel par confrontation (v2-socle/03, validé le 25/10/2026) : un défenseur tente au plus un tacle
# tant qu'il reste à moins de CONFRONTATION_END_M du même porteur ; un tacle raté l'élimine
# FAILED_TACKLE_RECOVERY_S (temps pour se relever et se replacer). Durée réelle non trouvée : ordre de grandeur.
CONFRONTATION_END_M = 3.0
# Défenseur battu (ticket v2-realisme/04r, constante proposée le 07/12/2026, validée par délégation du propriétaire) :
# pendant le déséquilibre initial, il court vers un point lointain dans la direction du déséquilibre (`BEATEN_RUN_M`,
# constante de calcul) à l'allure qu'il avait, au moins `BEATEN_LEAN_INTENSITY` de sa vitesse max : arrêté, il se
# décale quand même du côté où il a mordu, jamais gelé. Chiffre réel : non trouvé.
BEATEN_RUN_M = 20.0
BEATEN_LEAN_INTENSITY = 0.3
FAILED_TACKLE_RECOVERY_S = 1.5
# Pas de calcul du produit (validé le 29/10/2026, ticket v2-collectif/25) : le même pour l'écran (`api/routers/v2.py`)
# et pour le banc (`scripts/measure_v2.py`), pour que les chiffres mesurés décrivent le match regardé.
TICK_SECONDS = 0.1
TALONNADE = "talonnade"  # précision d'une passe en talonnade dans le journal (ticket v2-realisme/07e)
PASSE_LOBEE = "passe lobée"  # vers un partenaire vu, partout sur le terrain (`format-court/03d`)
BALLON_PIQUE = "ballon piqué"  # dans la course, par-dessus la défense (`format-court/03d`)
RELANCE_LONGUE = "relance longue"  # précision d'une relance longue en l'air (ticket v2-collectif/15a)
CENTRE = "centre"  # précision d'un centre dans le journal (ticket v2-attributs-restants/01)
# précisions d'une passe au sol dans le journal (lot v2-collectif/L40a) : passe en profondeur vers un appel dans le dos,
# visée dans sa course (`Action.through`) ; passe en retrait, vers un coéquipier au moins `BACKWARD_PASS_M` plus près de
# son propre but que le passeur (le seuil du déclencheur de pressing, `defense.py`)
PASSE_EN_PROFONDEUR = "passe en profondeur"
PASSE_EN_RETRAIT = "passe en retrait"
# précisions du lot v2-collectif/L40b : passe d'anticipation (en profondeur, avant l'appel) lue ou non lue par le receveur
# (mésentente) ; appel dans le dos servi dans les pieds (mésentente du timing, L40a)
PASSE_D_ANTICIPATION = "passe d'anticipation"
ANTICIPATION_NON_LUE = "passe d'anticipation non lue"
APPEL_DANS_LES_PIEDS = "appel servi dans les pieds"
COUP_FRANC_LOBE = "coup franc lobé"  # origine d'un ballon aérien (trace, ticket v2-realisme/15a2)
DEGAGEMENT_TETE = "dégagement de la tête"  # origine d'un ballon aérien (trace, ticket fusion-sur-main/04c)
DEGAGEMENT_PIED = "dégagement au pied"  # origine d'un ballon aérien (lot v2-collectif/L43b)
REMISE_TETE = "remise de la tête"  # origine d'un ballon aérien (trace, ticket v2-realisme/L55a)
# Avantage (ticket v2-collectif/30, validé le 04/11/2026) : l'arbitre laisse jouer si l'équipe fautée garde le ballon
# là où il vaut au moins ADVANTAGE_DANGER_MIN sur la carte du danger (`danger.danger`, environ 60 m de son propre but
# et au-delà) ; il revient à la faute si elle le perd dans les ADVANTAGE_S secondes (« quelques secondes », loi 12 ;
# part réelle des avantages non trouvée).
ADVANTAGE_DANGER_MIN = 0.02
ADVANTAGE_S = 3.0


def _build_players(lineup: Lineup, team: str, positions: dict[str, Vec2]) -> list[PlayerState]:
    center = Vec2(PITCH_LENGTH_M / 2.0, PITCH_WIDTH_M / 2.0)
    # rôle selon le style calculé (chantier v2-styles-joueurs, ticket 02 ; la catégorie n'est plus lue), puis selon la
    # formation (ticket v2-realisme/13h, lot L07). Poste : celui de la fiche, qui est aussi le poste tenu dans la
    # composition (`Lineup` n'en porte pas d'autre)
    styles = {p.name: player_style(p, p.poste) for p in lineup.players}
    roles = team_roles_from_styles(lineup.formation, [(p.name, p.poste, styles[p.name].style) for p in lineup.players])
    # intensité : seulement si le joueur joue le rôle propre de son style ; un style qui emprunte le rôle par défaut
    # du poste (latéral inversé -> latéral) ou que la formation remplace (piston de la défense à trois) garde
    # l'expression neutre, pour ne pas amplifier des décalages contraires à son profil (réserve A2 de l'expert)
    intensity = {n: (s.intensite if style_plays_its_role(s.style, roles[n], poste) else 1.0)
                 for (n, s), poste in zip(styles.items(), (p.poste for p in lineup.players))}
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
                role=roles[player.name],
                style_intensity=intensity[player.name],
                personality=personality(player, styles[player.name],
                                        STYLE_ROLE.get(styles[player.name].style, roles[player.name]) == roles[player.name]),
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
    # Balance après contact (ticket v2-attributs-contextes/06) : geste en déséquilibre pendant `OFF_BALANCE_S`
    player.off_balance, player.off_balance_until_s = off_balance_penalty(player), now_s + OFF_BALANCE_S
    if ball.holder == player.name:
        ball.next_decision_s = max(ball.next_decision_s, until)
        if DUEL.random() < loose_touch_probability(player):  # sa touche suivante lui échappe (06)
            ball.loose_touch[player.name] = now_s + OFF_BALANCE_S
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
            TOUCHE_LONGUE: "conduite", DEGAGEMENT: "dégagement"}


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
    ball.velocity = shank_velocity(shooter, goal, shot_speed_mps(shooter, goal))
    ball.position = clamp_to_pitch(shooter.position + ball.velocity.normalized() * CONTROL_RADIUS_M)
    ball.last_toucher = shooter.name
    ball.control_ban_until_s[shooter.name] = now_s + MISS_RETRY_S
    ball.released_by, ball.receiver, ball.readers, ball.last_pass_team = None, None, {}, shooter.team


_RETREAT_STEP_M = 0.25  # pas de calcul du chemin du gardien qui recule (`_falls_back`), aucun effet de réglage


def _keeper_reaches(ball: BallState, flight: ShotFlight, start: Vec2, end: Vec2, dt: float, players: list[PlayerState],
                    now_s: float, shots: list[ShotEvent] | None) -> bool:
    """Arrêt par portée (ticket v2-realisme/05b) : quand le ballon passe au plus près du gardien pendant ce pas, il
    l'atteint si l'écart tient dans sa portée à cet instant (`shooting.keeper_reach_m`, élan de la frappe compris, ticket
    03f) et si le bas du ballon passe sous son plafond (`portee.player_ceiling_m` : mains dans sa surface, tranches de
    champ hors de sa surface, ticket v2-hauteur-ballon/03b ; même modèle que sur le ballon libre). Jugé une fois par
    tir ; le temps de vol, l'écart et l'élan sont tracés. Atteint : arrêt avec l'issue du ticket 28b. Retourne vrai si le gardien a touché."""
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
    # ticket 03f (réserve A1 de l'expert) : écart pris depuis ses appuis de la frappe, comme à l'évaluation
    # (`shooting._keeper_cover`) ; son élan de la frappe vers le point de passage (lancé du bon côté ou à contre-pied)
    # remplace la dérive de son inertie pendant le vol, qui n'est pas comptée en plus
    at = flight.keeper_from if flight.keeper_from is not None else keeper.position
    gap = at.distance_to(point)
    moving = flight.keeper_velocity
    toward = keeper_toward_mps(moving, at, point) if moving is not None else 0.0
    # au-dessus de ses mains (03b) : il ne l'atteint pas, quel que soit l'écart ; xG après frappe 1 (tir cadré qu'il ne
    # peut pas toucher, même règle que sans gardien)
    height, ceiling = hauteur.step_height(ball.z, ball.vz, share * dt).z, portee.player_ceiling_m(keeper)
    above = height > ceiling
    rank = flight.rank if shots is not None else -1
    reaction, standing, dive = flight.keeper_profile or keeper_profile(None, False)
    # tir masqué (ticket v2-realisme/05k) : il voit le ballon en retard, selon l'angle du tir avec sa ligne au tireur
    sight, path = at - flight.origin, point - flight.origin  # angle signé du tir avec sa ligne au tireur
    theta = math.atan2(sight.x * path.y - sight.y * path.x, sight.x * path.x + sight.y * path.y)
    delay = screen_delay_s(flight.origin, at, flight.screens, theta, flight.speed_mps)
    if rank >= 0:
        shots[rank] = replace(shots[rank], keeper_time_s=elapsed, keeper_gap_m=gap, keeper_z_m=height,
                              keeper_speed_mps=ball.velocity.length(),  # vitesse au début du pas (réserve A4, 05h)
                              keeper_toward_mps=toward,
                              post_shot_xg=1.0 if above else post_shot_xg(gap, elapsed, toward, height),  # ticket 06a
                              screen_delay_s=delay,
                              keeper_read=None if flight.keeper_read is None else
                              (KEEPER_READ_RIGHT if flight.keeper_read else KEEPER_WRONG_FOOTED),
                              keeper_reaction=keeper_reaction(elapsed, gap, reaction + delay, standing,
                                                              flight.keeper_read is False))
    # ticket L37b : plongeon (ou contre-pied) : au sol `gardien.ground_time_s`, sauf ballon capté (posé plus bas)
    diving = not above and keeper_reaction(elapsed, gap, reaction + delay, standing,
                                           flight.keeper_read is False) in (KEEPER_DIVE, KEEPER_WRONG_FOOTED)
    reach = keeper_reach_m(elapsed, toward, reaction + delay, standing, dive)
    beaten = gap > lateral_reach_m(reach, height)  # un ballon haut s'atteint moins loin (`format-court/03j`)
    if above or beaten:
        if diving:
            _keeper_down(ball, keeper, now_s)
        return False
    goal = _OPPONENT_GOAL[flight.team]
    handling = keeper_handling(keeper)
    outcome = save_outcome(flight.chance, flight.origin, goal, handling)
    fumbled = False
    if outcome == HELD and not in_penalty_area(flight.team, keeper.position):
        outcome = PARRIED  # hors de sa surface, jamais à la main (ticket v2-realisme/03d)
    elif outcome == HELD and fumbles(handling):
        outcome, fumbled = PARRIED, True  # prise relâchée (ticket v2-attributs-restants/03b2)
    if rank >= 0:
        shots[rank] = replace(shots[rank], outcome=outcome, fumbled=fumbled)
    ball.shot_flight = None
    if diving and outcome != HELD:  # capté : il a le ballon en main, pas de temps au sol (ticket L37b)
        _keeper_down(ball, keeper, now_s)
    _log(ball, now_s, ARRET, keeper.team, keeper.name, outcome)
    _keeper_save(ball, keeper, FUMBLED if fumbled else outcome, flight.origin, goal, flight.team, players, now_s, point, flight.speed_mps)
    return True


def _stops_goal_bound(ball: BallState, start: Vec2, out: tuple[str, Vec2] | None, dt: float, z0: float, vz0: float,
                      players: list[PlayerState], now_s: float) -> bool:
    """Passe, centre ou ballon dévié qui va entrer dans le but sans être une frappe (`format-court/03h`) : le gardien l'arrête comme un
    tir, à sa portée (`shooting.keeper_reach_m`, temps écoulé depuis la passe ; ballon dévié : sans plonger), au moment où il passe
    au plus près de lui. Avant, il ne jouait que les ballons à portée de contrôle et en laissait entrer à un mètre de lui. À
    la main si le ballon vient de l'adversaire, sinon repoussé. Rend vrai s'il le touche."""
    if ball.shot_flight is not None or abs(ball.velocity.x) < 1e-6:
        return False
    team = "home" if ball.velocity.x > 0.0 else "away"  # équipe qui marquerait
    goal = _OPPONENT_GOAL[team]
    lag = (goal.x - start.x) / ball.velocity.x
    if lag < 0.0 or abs(start.y + ball.velocity.y * lag - goal.y) >= GOAL_WIDTH_M / 2.0:
        return False
    speed, rolling = ball.velocity.length(), z0 <= 0.0 and vz0 <= 0.0
    if rolling and freinage.distance_to_slow(speed, BALL_STOPPED_MPS) < speed * lag:
        return False  # il s'arrêtera avant la ligne : un ballon comme un autre, qu'il contrôle
    keeper = _goalkeeper("away" if team == "home" else "home", players)
    if keeper is None or not portee.uses_hands(keeper) or now_s < portee.can_touch_from_s(keeper, ball):
        return False  # sorti de sa surface, il joue le ballon comme un joueur de champ
    end = out[1] if out is not None else ball.position
    path = end - start
    length = path.length()
    if length < 1e-9:
        return False
    offset = keeper.position - start
    share = (offset.x * path.x + offset.y * path.y) / (length * length)
    if share < 0.0 or share > 1.0 and out is None:
        return False  # déjà passé, ou pas encore à sa hauteur
    share = min(1.0, share)
    at = start + path * share
    reaction, standing, dive = keeper_profile(keeper, False)
    # temps écoulé depuis la passe, à sa vitesse actuelle : un peu surestimé, le ballon a freiné (la portée plafonne vite)
    elapsed = 0.0 if ball.pass_from is None else ball.pass_from.distance_to(at) / speed
    height = hauteur.step_height(z0, vz0, share * length / speed).z
    if height > portee.player_ceiling_m(keeper) or keeper.position.distance_to(at) > lateral_reach_m(
            min(KEEPER_DIVE_REACH_M, keeper_reach_m(elapsed, 0.0, reaction, standing, dive)), height):  # ses pas, il les a déjà faits
        return False
    handling, theirs = keeper_handling(keeper), ball.last_pass_team != keeper.team
    outcome = save_outcome(0.0, start, goal, handling) if theirs else PARRIED
    if theirs:
        _log(ball, now_s, ARRET, keeper.team, keeper.name, outcome)
    _clear_offside(ball)
    _keeper_save(ball, keeper, outcome, start, goal, team, players, now_s, at, speed)
    ball.pass_from, ball.receiver, ball.readers = None, None, {}  # la passe est finie (A9 de l'expert)
    if not theirs:
        ball.last_pass_team = keeper.team  # repoussé d'un partenaire : il ne peut toujours pas le prendre à la main
    return True


def _falls_back(ball: BallState, flight: ShotFlight, keeper: PlayerState) -> bool:
    """À la frappe (`format-court/03j`, D-170) : tir trop haut pour le gardien quand il passera devant lui. S'il a le temps, il
    recule (`shooting.keeper_return_s`) jusqu'au premier point, au plus loin sa ligne, où le ballon redescendu est à sa portée
    (`format-court/03h`). Le temps de sa course retarde d'autant son plongeon. Rend vrai s'il recule : il y court dès qu'il a réagi
    (`cerveau`), et le tir est jugé là."""
    goal = _OPPONENT_GOAL[flight.team]
    at, line_m = flight.keeper_from, flight.keeper_line_m
    depth = abs(at.x - goal.x)
    when = freinage.travel_time_s(flight.keeper_at_m, flight.speed_mps, TICK_SECONDS, airborne=True)
    if depth < 1e-6 or when is None:
        return False
    heading, ceiling = ball.velocity.normalized(), portee.player_ceiling_m(keeper)
    passing, height = flight.origin + heading * flight.keeper_at_m, hauteur.step_height(ball.z, ball.vz, when).z
    if height <= ceiling:
        return False  # à hauteur de ses mains : il l'a d'où il est, ou il est battu sur le côté, et reculer n'y change rien
    reaction_s, standing_m, dive_mps = flight.keeper_profile
    sight, path = at - flight.origin, passing - flight.origin
    theta = math.atan2(sight.x * path.y - sight.y * path.x, sight.x * path.x + sight.y * path.y)
    reaction_s += screen_delay_s(flight.origin, at, flight.screens, theta, flight.speed_mps)
    steps = max(1, math.ceil(depth / _RETREAT_STEP_M))
    for k in range(1, steps + 1):
        x = at.x + (goal.x - at.x) * k / steps
        along = line_m if k == steps else (x - flight.origin.x) / heading.x
        when = freinage.travel_time_s(along, flight.speed_mps, TICK_SECONDS, airborne=True)
        ready = reaction_s + keeper_return_s(keeper, depth * k / steps)
        if when is None or when <= ready:
            continue
        height = hauteur.step_height(ball.z, ball.vz, when).z
        side = abs(passing.y + heading.y / heading.x * (x - passing.x) - at.y)
        if height > ceiling or side > lateral_reach_m(keeper_reach_m(when, 0.0, ready, standing_m, dive_mps), height):
            continue
        flight.keeper_at_m, flight.keeper_from, flight.keeper_velocity = along, Vec2(x, at.y), None
        flight.keeper_profile, flight.screens, flight.keeper_moves_s = (ready, standing_m, dive_mps), (), reaction_s
        return True
    return False


def _keeper_down(ball: BallState, keeper: PlayerState, now_s: float) -> None:
    """Gardien au sol après un plongeon (ticket v2-attributs-restants/L37b) : pendant `gardien.ground_time_s` il ne se
    déplace pas (`BallState.down_until_s`, comme le glissé raté du 04j) et ne touche pas le ballon
    (`unsettled_until_s`)."""
    until = now_s + gardien.ground_time_s(keeper)
    ball.down_until_s[keeper.name] = max(ball.down_until_s.get(keeper.name, 0.0), until)
    ball.unsettled_until_s[keeper.name] = max(ball.unsettled_until_s.get(keeper.name, 0.0), until)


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
        # cadré : s'il entre sans autre touche, le but est au tireur (ticket v2-realisme/L205)
        ball.deflected = (ball.last_toucher, flight.rank) if flight.on_target and ball.last_toucher is not None else None
        ball.last_toucher, ball.direct = player.name, None
        ball.control_ban_until_s[player.name] = now_s + MISS_RETRY_S
        ball.released_by, ball.receiver, ball.readers, ball.last_pass_team = None, None, {}, flight.team
        _log(ball, now_s, CONTRE, player.team, player.name)
        return True
    return False


def _ball_out(ball: BallState, line: str, point: Vec2, players: list[PlayerState], now_s: float,
              fouls: list[FoulEvent] | None) -> None:
    """Ballon sorti (ticket v2-collectif/29) par `line` au point `point` : mort, remise en jeu pour l'adversaire du dernier
    toucheur ; sortie perdue pendant l'avantage : on revient à la faute."""
    toucher = next((p for p in players if p.name == ball.last_toucher), None)
    if ball.advantage is not None and toucher is not None and toucher.team != ball.advantage[0].team:
        _whistle(ball, ball.advantage[0], players, now_s, fouls)  # sortie perdue pendant l'avantage : on y revient
        return
    _settle_advantage(ball, fouls)
    ball.restart = award(line, point, toucher, players, now_s)
    ball.position, ball.velocity = point, Vec2(0.0, 0.0)
    ball.receiver, ball.readers, ball.released_by, ball.plan = None, {}, None, None
    _ground(ball)
    ball.pass_from, ball.rebound, ball.shot_wide = None, False, False
    _clear_offside(ball)


def _goal(ball: BallState, team: str, point: Vec2, players: list[PlayerState], now_s: float,
          fouls: list[FoulEvent] | None, detail: str | None = None, scorer: str | None = None) -> str:
    """But de `team`, ballon entré en `point` : tracé, avantage acquis, ballon posé pour l'engagement. Rend `team`.
    `scorer` : buteur, si ce n'est pas le dernier toucheur (tir cadré contré, ticket v2-realisme/L205)."""
    ball.goal_by = scorer
    _log(ball, now_s, BUT, team, scorer or ball.last_toucher, detail)
    _settle_advantage(ball, fouls)
    ball.position, ball.velocity = point, Vec2(0.0, 0.0)
    _ground(ball)  # ballon mort, posé pour l'engagement (02a2)
    ball.restart = kickoff("away" if team == "home" else "home", players, now_s)
    return team


def _line_crossed(ball: BallState, line: str, point: Vec2, z: float, players: list[PlayerState], now_s: float,
                  fouls: list[FoulEvent] | None, shots: list[ShotEvent] | None = None, detail: str | None = None) -> str | None:
    """Ballon, libre ou tenu, qui franchit la ligne `line` au point `point`, son bas à la hauteur `z`, sans que personne
    l'ait touché avant (tickets v2-realisme/L201 et L205) : entre les poteaux et sous la barre, but, contre son camp
    compris ; ailleurs, `_ball_out`. Pas de but direct sur une remise en jeu dans son propre but, ni sur une touche dans le
    but adverse : corner ou sortie de but. Contre son camp pendant l'avantage de son équipe : on revient à la faute, comme
    pour une sortie. Tir cadré contré que personne n'a retouché : but du tireur. Rend l'équipe qui marque."""
    if line == "but" and abs(point.y - GOAL_CENTER_Y) < GOAL_WIDTH_M / 2.0 and z + 2.0 * BALL_RADIUS_M < GOAL_HEIGHT_M:
        team = "home" if point.x > PITCH_LENGTH_M / 2.0 else "away"
        toucher = next((p for p in players if p.name == ball.last_toucher), None)
        own = toucher is not None and toucher.team != team
        refused = ball.direct is not None and (own or ball.direct == THROW_IN)
        if not refused and not (own and ball.advantage is not None and ball.advantage[0].team != toucher.team):
            shooter = None
            if ball.deflected is not None:
                shooter, rank = ball.deflected
                if shots is not None and rank >= 0:
                    shots[rank] = replace(shots[rank], outcome="but")  # point de contact du contre gardé
            ball.receiver, ball.readers, ball.released_by, ball.plan = None, {}, None, None
            ball.pass_from, ball.rebound, ball.shot_wide = None, False, False
            _clear_offside(ball)
            return _goal(ball, team, point, players, now_s, fouls, detail, shooter)
    _ball_out(ball, line, point, players, now_s, fouls)
    return None


def _carried_out(ball: BallState, holder: PlayerState, line: str, point: Vec2, players: list[PlayerState], now_s: float,
                 fouls: list[FoulEvent] | None) -> str | None:
    """Ballon emmené hors du terrain par son porteur (ticket v2-realisme/L201) : jugé comme un ballon libre, au sol
    (`_line_crossed`). Rend l'équipe qui marque."""
    ball.holder, ball.touch, ball.dribble, ball.pending, ball.receiving = None, None, None, None, False
    return _line_crossed(ball, line, point, 0.0, players, now_s, fouls, detail="balle au pied")


# Poteaux et barre (lot v2-collectif/L33, ticket 35c ; constantes proposées le 07/12/2026, validées par délégation du
# propriétaire). Montants ronds de `POST_RADIUS_M` de rayon (Loi 1 : poteaux et barre de 12 cm au plus, même largeur que
# la ligne), axe des poteaux sur la ligne de but à `GOAL_WIDTH_M` / 2 + rayon du centre, axe de la barre à
# `GOAL_HEIGHT_M` + rayon (2,44 m : bord bas de la barre). Le ballon (sphère) touche un montant quand son centre passe à
# moins de son rayon plus celui du montant ; il rebondit, composante normale renvoyée à `WOODWORK_RESTITUTION` (ballon
# sur montant métallique à vitesse de tir : non trouvé, ordre de grandeur, sous le 0,70 du rebond au sol), composante
# tangentielle gardée (ponytail : ni frottement ni effet au contact). Suite : rentrant (but), sortant (sortie de but) ou
# renvoyé dans le terrain (ballon libre, second ballon) selon la vitesse renvoyée. Réel : environ 2 % des tirs touchent
# les montants (Premier League 2023-24 : 222, The Analyst, pour environ 10 000 tirs, total estimé). Seul un tir en vol
# touche un montant (ponytail : passes, ballons libres et ballons repoussés le traversent).
POST_RADIUS_M = 0.06
WOODWORK_RESTITUTION = 0.6
POTEAU, BARRE = "poteau", "barre"
RENTRE, SORTIE_DE_BUT, EN_JEU_SOL, EN_JEU_AIR = "rentré", "sortie de but", "en jeu au sol", "en jeu en l'air"
_WOODWORK_SAMPLES = 40  # contact cherché sur 40 points du pas (7,5 cm à 30 m/s), puis affiné par dichotomie
_WOODWORK_BISECTION = 12


def _woodwork_gap(goal: Vec2, centre: Vec2, centre_z: float) -> tuple[float, str, tuple[float, float, float]]:
    """Distance du centre du ballon au montant le plus proche (poteaux : segments verticaux du sol à l'axe de la barre ;
    barre : segment horizontal entre les axes des poteaux), le montant et la normale unitaire (x, y, z) qui en sort."""
    half, bar_z = GOAL_WIDTH_M / 2.0 + POST_RADIUS_M, GOAL_HEIGHT_M + POST_RADIUS_M
    dx, offset = centre.x - goal.x, centre.y - goal.y
    near = goal.y + math.copysign(half, offset)  # poteau du côté du ballon
    candidates = [(POTEAU, (dx, centre.y - near, max(0.0, centre_z - bar_z))),
                  (BARRE, (dx, math.copysign(max(0.0, abs(offset) - half), offset), centre_z - bar_z))]
    kind, (nx, ny, nz) = min(candidates, key=lambda c: math.hypot(*c[1]))
    gap = math.hypot(nx, ny, nz)
    return gap, kind, ((nx / gap, ny / gap, nz / gap) if gap > 1e-12 else (-1.0, 0.0, 0.0))


def _woodwork(ball: BallState, flight: ShotFlight, start: Vec2, end: Vec2, dt: float, players: list[PlayerState],
              now_s: float, shots: list[ShotEvent] | None, fouls: list[FoulEvent] | None) -> str | None | bool:
    """Tir en vol qui touche un poteau ou la barre pendant le pas (lot v2-collectif/L33, ticket 35c) : premier instant où
    le centre du ballon passe à `BALL_RADIUS_M` + `POST_RADIUS_M` d'un montant (hauteur sur la trajectoire du pas,
    `hauteur.step_height`), en s'en approchant. Rebond (`WOODWORK_RESTITUTION`), puis suite selon la vitesse renvoyée,
    prolongée en ligne droite jusqu'à la ligne : but (rend l'équipe), sortie de but (comme tout ballon sorti) ou ballon
    renvoyé dans le terrain, libre (second ballon). Le tir garde l'issue que le montant lui donne (but ; sinon « à côté »
    ou « au-dessus », comme un tir sur le montant est compté hors cadre) et le montant touché (`ShotEvent.woodwork`).
    Rend False sans contact, None ou l'équipe qui marque sinon."""
    goal = _OPPONENT_GOAL[flight.team]
    reach = BALL_RADIUS_M + POST_RADIUS_M
    seg = end - start

    def gap_at(t: float):
        return _woodwork_gap(goal, start + seg * t, hauteur.step_height(ball.z, ball.vz, t * dt).z + BALL_RADIUS_M)

    if gap_at(0.0)[0] <= reach:
        return False  # déjà au contact au début du pas (il vient de rebondir) : pas de second contact
    low, found = 0.0, None
    for k in range(1, _WOODWORK_SAMPLES + 1):
        t = k / _WOODWORK_SAMPLES
        if gap_at(t)[0] <= reach:
            found = t
            break
        low = t
    if found is None:
        return False
    high = found
    for _ in range(_WOODWORK_BISECTION):
        mid = 0.5 * (low + high)
        if gap_at(mid)[0] <= reach:
            high = mid
        else:
            low = mid
    _, kind, (nx, ny, nz) = gap_at(high)
    height = hauteur.step_height(ball.z, ball.vz, high * dt)
    vx, vy, vz = ball.velocity.x, ball.velocity.y, height.vz
    toward = vx * nx + vy * ny + vz * nz
    if toward >= 0.0:
        return False  # il s'en éloigne déjà
    push = (1.0 + WOODWORK_RESTITUTION) * toward
    vx, vy, vz = vx - push * nx, vy - push * ny, vz - push * nz
    point = start + seg * high
    ball.shot_flight, ball.shot_wide = None, False
    ball.position, ball.velocity = point, Vec2(vx, vy)
    ball.z, ball.vz = max(0.0, height.z), vz
    into_goal = (goal.x - point.x) * vx > 0.0 or (goal.x - point.x) * (goal.x - PITCH_LENGTH_M / 2.0) < 0.0
    if into_goal and abs(vx) > 1e-9:
        # prolongé jusqu'à la ligne (déjà derrière : à ce point) : but si le centre passe entre les bords intérieurs des
        # poteaux et sous le bord bas de la barre (le contact est réglé : le ballon ne traverse pas le montant)
        lag = max(0.0, (goal.x - point.x) / vx)
        cross = Vec2(goal.x, point.y + vy * lag)
        cross_z = hauteur.step_height(ball.z, ball.vz, lag).z
        scored = abs(cross.y - goal.y) < GOAL_WIDTH_M / 2.0 and cross_z + BALL_RADIUS_M < GOAL_HEIGHT_M
        outcome = "but" if scored else WIDE if abs(cross.y - goal.y) >= GOAL_WIDTH_M / 2.0 else OVER
        if shots is not None and flight.rank >= 0:
            shots[flight.rank] = replace(shots[flight.rank], outcome=outcome, line_z_m=cross_z, woodwork=kind,
                                         woodwork_exit=RENTRE if scored else SORTIE_DE_BUT)
        if scored:
            _log(ball, now_s, BUT, flight.team, ball.last_toucher)
            _settle_advantage(ball, fouls)
            ball.position, ball.velocity = cross, Vec2(0.0, 0.0)
            _ground(ball)
            ball.restart = kickoff("away" if flight.team == "home" else "home", players, now_s)
            return flight.team
        _ball_out(ball, "but", Vec2(cross.x, min(max(cross.y, 0.0), PITCH_WIDTH_M)), players, now_s, fouls)
        return None
    # renvoyé dans le terrain : ballon libre, second ballon (le montant ne compte pas comme une touche)
    if shots is not None and flight.rank >= 0:
        apex = ball.z + (ball.vz * ball.vz / (2.0 * hauteur.GRAVITY_M_S2) if ball.vz > 0.0 else 0.0)
        shots[flight.rank] = replace(shots[flight.rank], outcome=WIDE if kind == POTEAU else OVER, woodwork=kind,
                                     woodwork_exit=EN_JEU_AIR if apex > hauteur.AERIAL_THRESHOLD_M else EN_JEU_SOL)
    ball.rebound = True
    ball.released_by, ball.receiver, ball.readers, ball.last_pass_team = None, None, {}, flight.team
    return None


def _keeper_save(ball: BallState, keeper: PlayerState, outcome: str, origin: Vec2, goal: Vec2, shooter_team: str,
                 players: list[PlayerState], now_s: float, at: Vec2, shot_speed: float = 0.0) -> None:
    """Suite d'un arrêt (ticket v2-collectif/28b) au point de contact `at` (réserve A2 du 05b) : capté, le gardien a le
    ballon, amené à ce point (ponytail : pas de plongeon animé) ; repoussé, claqué ou relâché (`FUMBLED`, ticket 03b2),
    le ballon repart de ce point, libre."""
    if outcome == HELD:
        keeper.position = clamp_to_pitch(at)
        ball.holder = keeper.name
        keeper.in_hands = True  # capté : ballon en main (ticket v2-attributs-restants/03c2)
        ball.next_decision_s = now_s + reception_delay_s(keeper, [p for p in players if p.team == shooter_team])
        ball.receiving = True
        ball.position = keeper.position
        ball.velocity = Vec2(0.0, 0.0)
        return
    ball.holder = None
    _ground(ball)  # touché : repart du sol, comme tout ballon touché (02a1, repris au 02a2 ; vraie parade : ticket 03)
    if outcome == FUMBLED:  # relâché : ballon lent devant lui (ticket 03b2)
        ball.velocity = fumble_velocity(goal, origin)
    else:
        ball.velocity = parry_velocity(origin, goal, at, outcome, shot_speed)
    ball.position = clamp_to_pitch(at + ball.velocity.normalized() * CONTROL_RADIUS_M)
    if outcome == TIPPED:
        _over_the_bar(ball)
    ball.last_toucher, ball.direct = keeper.name, None
    ball.control_ban_until_s[keeper.name] = now_s + MISS_RETRY_S
    ball.released_by, ball.receiver, ball.readers, ball.last_pass_team = None, None, {}, shooter_team
    ball.rebound = True


def _over_the_bar(ball: BallState) -> None:
    """Ballon claqué par le gardien dont le trajet coupe la ligne de but entre les poteaux : claqué au-dessus de la barre,
    corner (convention de `shooting.parry_velocity`). Il en a maintenant la hauteur (ticket v2-realisme/L205) : son bas passe
    la ligne à la hauteur de la barre, au temps de trajet exact du moteur, comme un tir ; déjà sur la ligne, il y est."""
    out = exit_point(ball.position, ball.position + ball.velocity.normalized() * PITCH_LENGTH_M)
    if out is None or out[0] != "but" or abs(out[1].y - GOAL_CENTER_Y) >= GOAL_WIDTH_M / 2.0:
        return
    distance = ball.position.distance_to(out[1])
    if distance <= 0.0:
        ball.z = GOAL_HEIGHT_M
        return
    ball.vz = hauteur.launch_vz_to(GOAL_HEIGHT_M, freinage.stepped_travel_time_s(distance, ball.velocity.length(), TICK_SECONDS,
                                                                                airborne=True))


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
        ball.velocity = (goal - ball.position).normalized() * shot_speed_mps(taker, goal)
        ball.shot_for = taker.team
        return
    keeper = _goalkeeper("away" if taker.team == "home" else "home", players)
    if keeper is not None:
        ball.holder, ball.position = keeper.name, keeper.position
        keeper.in_hands = True  # penalty arrêté : ballon en main (ticket 03c2)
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
    target = restart_target(taker, r.kind, players, r.supports)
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
    aerial = is_aerial(r.kind, taker, target)
    # sortie de but ou coup franc du gardien joué long : un long ballon en l'air, Kicking (ticket v2-attributs-restants/03c1)
    ball.velocity, aim = pass_launch(taker, target, opponents, lofted=aerial and taker.poste == "GK")
    ball.pass_from, ball.rebound, ball.shot_wide = taker.position, False, False
    ball.last_toucher = ball.released_by = taker.name
    ball.direct = r.kind  # personne d'autre ne l'a encore touché (ticket v2-realisme/L205)
    ball.hands_release = None
    ball.last_pass_team = taker.team
    ball.receiver = target.name
    ball.receiver_pinned = ball.waiting = None  # nouvelle passe : lecture du dos (L20a1) et rendez-vous (03a) à refaire
    ball.plan = None
    _clear_offside(ball)
    if aerial:  # ballon en l'air : touchable sous le plafond de chaque joueur (03a)
        ball.readers = {}
        _launch_aerial(ball, taker.position.distance_to(aim))  # retombe sur le point tiré (lot v2-realisme/L38a)
        ball.top_spin, ball.spin_by = effet.AERIAL_BACKSPIN_RAD_S, taker.name  # frappe sous le ballon : rétro (L29)
        ball.set_piece_cross = r.kind == CORNER and in_penalty_area(taker.team, target.position)  # 15a1
        _select_aerial(ball, players, taker, target.name, r.kind)  # qui attaque le ballon (ticket v2-realisme/15a2)
    else:
        ball.readers = pass_readers(taker.position, ball.velocity, target.position, opponents)


def _place_at_foot(ball: BallState, holder: PlayerState, now_s: float) -> tuple[str, Vec2] | None:
    """Ballon tenu (lot v2-realisme/L17) : dans les mains du gardien, ou au point du tireur d'un coup franc, à sa
    position, comme avant ; au pied (contact, dans le sens de sa course) quand il contrôle ou se retourne ; en conduite,
    sur la trajectoire de la touche en cours (`conduite.ball_at`, en coordonnées terrain depuis le `L17b`). Une touche
    part, du ballon vers le point de sa conduite, quand il l'a rejoint : au contact, ou à portée de pied
    (`RECEIVER_REACH_M`) passé son temps ou arrivé à sa hauteur (il court plus vite que la touche : il le rejoue plus
    tôt) ; sinon le ballon roule jusqu'à ce qu'il le rejoigne. Rend la ligne franchie et le point de sortie si le ballon,
    qui roule ou devant un joueur en course, quitte le terrain pendant le pas (`exit_point`, ticket v2-realisme/L201) ;
    devant un joueur presque arrêté (`conduite.runs`), il suit son corps, qui pivote : il reste sur la ligne, en jeu."""
    before = ball.position
    if any(name != holder.name for name in ball.loose_touch):  # touche lâchée d'un autre porteur : oubliée (06)
        ball.loose_touch = {name: until for name, until in ball.loose_touch.items() if name == holder.name}
    if holder.in_hands or (ball.set_piece is not None and ball.set_piece.taker == holder.name):
        ball.position, ball.touch = holder.position, None
        return None

    def crossed(raw: Vec2) -> tuple[str, Vec2] | None:
        out = exit_point(before, raw)
        if out is not None:
            ball.position = out[1]
        return out
    ahead = holder.position + conduite.heading(holder) * CONTROL_RADIUS_M
    foot = clamp_to_pitch(ahead)
    if ball.receiving or (ball.pending is not None and ball.pending[0] == holder.name):
        ball.position, ball.touch = foot, None  # il contrôle ou se retourne : ballon au pied
        return crossed(ahead) if conduite.runs(holder) else None
    touch = ball.touch if ball.touch is not None and ball.touch.carrier == holder.name else None
    start = foot
    if touch is not None:
        at = conduite.ball_at(touch, now_s)
        out = crossed(at)
        if out is not None:
            return out
        gap = holder.position.distance_to(at)
        later = now_s > touch.start_s + 1e-9  # pas la touche de ce pas-ci
        caught = later and ((gap <= RECEIVER_REACH_M and (conduite.touch_due(touch, now_s) or not conduite.behind_ball(
            touch, holder.position, at))) or gap <= CONTROL_RADIUS_M)
        if not caught:
            ball.position = at
            return None
        start = at
    elif conduite.runs(holder):
        out = crossed(ahead)
        if out is not None:
            return out
    toward = ball.dribble[1] if ball.dribble is not None and ball.dribble[0] == holder.name \
        else _OPPONENT_GOAL[holder.team]
    loose = ball.loose_touch.pop(holder.name, 0.0) > now_s  # touche lâchée après un contact perdu (06)
    ball.touch = conduite.new_touch(holder, now_s, start, toward, CONTROL_RADIUS_M,
                                    conduite.LOOSE_TOUCH_STRETCH if loose else 1.0)
    ball.position = start
    return None


def _ball_won_at_contact(ball: BallState, winner: PlayerState, holder: PlayerState, players: list[PlayerState],
                         now_s: float, memory: PerceptionMemory | None, clean: bool, lost_by: str, blocked_by: str | None,
                         sliding: bool = False) -> None:
    """Le défenseur `winner` gagne le ballon au contact du porteur `holder` : tacle gagné (ticket v2-realisme/11u) ou
    contournement et crochet ratés (ticket v2-realisme/L151, DEC-049), seul calcul du ballon pris au contact (DEC-045).
    `clean` : il le maîtrise (perte tracée `lost_by`) ; sinon le ballon est contré sur sa jambe, libre (tracé
    `blocked_by`, déviation du 11u ; `None` : déjà tracé par l'appelant, plongeon du gardien, L100a1). `sliding` : tacle glissé, il reste au sol après un ballon contré (04j)."""
    if not clean:
        if blocked_by is not None:
            _log(ball, now_s, TACLE_CONTRE, holder.team, holder.name, blocked_by, winner.name)
        # ballon en conduite : la vitesse de sa touche en cours, sinon celle du porteur (`ball.velocity` d'un ballon tenu
        # est nulle ; réserve A2 de l'expert du 11u)
        carried = conduite.ball_velocity(ball.touch, now_s) if ball.touch is not None else holder.velocity
        ball.velocity = tackle_deflection(winner, ball.position, carried, DUEL)
        ball.holder, ball.touch, ball.dribble, ball.pending = None, None, None, None
        ball.last_toucher, ball.released_by, ball.receiver, ball.readers = winner.name, None, None, {}
        ball.receiving = False
        ball.control_ban_until_s[winner.name] = now_s + MISS_RETRY_S  # il l'a touché, pas maîtrisé
        if sliding:  # au sol après son glissé, comme après un glissé raté (04j)
            ball.down_until_s[winner.name] = now_s + SLIDE_DOWN_S
            ball.unsettled_until_s[winner.name] = max(ball.unsettled_until_s.get(winner.name, 0.0), now_s + SLIDE_DOWN_S)
        _clear_offside(ball)  # joué par un défenseur : la passe signalée est terminée
        _unsettle(holder, ball, now_s)  # contact subi (12c) : il dispute le ballon libre après son délai
        return
    _log(ball, now_s, PERTE, holder.team, holder.name, lost_by, winner.name, seen=_seen_by(memory, holder, winner, now_s))
    ball.holder = winner.name
    ball.hesitation.pop(winner.name, None)  # il a le ballon : il joue, il n'attend plus
    # nouveau porteur : contrôle et lève la tête avant de décider (v2-socle/06)
    ball.next_decision_s = now_s + reception_delay_s(winner, [p for p in players if p.team != winner.team])
    ball.receiving = True
    ball.velocity = Vec2(0.0, 0.0)
    _clear_offside(ball)  # nouveau porteur : la passe signalée est terminée


def _touch_intercepted(ball: BallState, holder: PlayerState, players: list[PlayerState], start: Vec2, dt: float,
                       now_s: float) -> PlayerState | None:
    """Ballon poussé devant le porteur, entre deux touches (ticket v2-realisme/04f, lot L17b) : l'adversaire qu'il frôle
    pendant le pas (de `start` à sa position), avant le porteur, l'atteint le premier ; même détection de contact que les
    passes (`_contacts`, `CONTROL_RADIUS_M`). Écartés, comme au contrôle du ballon libre : le joueur au contrôle raté, au
    tacle raté, déséquilibré ou hors-jeu écarté. `None` : personne, le porteur d'abord, ou ballon à portée de sa jambe
    (`RECEIVER_REACH_M`) : il le joue encore, l'adversaire au contact ne le prend que par la dépossession (04b)."""
    if (ball.touch is None or ball.touch.carrier != holder.name
            or holder.position.distance_to(ball.position) <= RECEIVER_REACH_M):
        return None
    able = [p for p in players if p.name == holder.name or (
        p.team != holder.team and ball.control_ban_until_s.get(p.name, 0.0) <= now_s
        and ball.tackle_ban_until_s.get(p.name, 0.0) <= now_s and ball.unsettled_until_s.get(p.name, 0.0) <= now_s
        and ball.offside_out_until.get(p.name, 0.0) <= now_s)]
    hits = _contacts(start, ball.position, dt, able)
    if not hits or hits[0][2].name == holder.name:
        return None
    return hits[0][2]


# Plongeon du gardien dans les pieds (ticket v2-realisme/L100a1, DEC-303) : aucune constante produit ; portée, chance, prise
# et temps au sol sont ceux de l'arrêt et du duel. Précision du calcul : contact cherché sur 5 points du pas (0,02 s).
_DIVE_SAMPLES = 5
DIVE_MISSED = "raté"


def _dive_contact(ball: BallState, holder: PlayerState, keeper: PlayerState, start: Vec2, dt: float,
                  now_s: float) -> Vec2 | None:
    """Où le gardien `keeper` atteint le ballon tenu par `holder` pendant le pas (de `start` à sa position) : premier point
    à sa portée d'arrêt (`shooting.keeper_reach_m`, élan nul), le temps écoulé courant depuis la touche en cours ou depuis
    qu'il peut rejouer le ballon, le plus tardif ; sans touche (contrôle, rotation) : portée debout. `None` : hors de
    portée, gardien au sol ou écarté (`portee.can_touch_from_s`), ou porteur qui s'éloigne du but."""
    able_s = portee.can_touch_from_s(keeper, ball)
    if able_s > now_s or not gardien.not_leaving_goal(keeper, holder):
        return None
    reaction, standing, dive = keeper_profile(keeper, False)
    touch = ball.touch if ball.touch is not None and ball.touch.carrier == holder.name else None
    since_s = now_s if touch is None else max(touch.start_s, able_s)
    for k in range(_DIVE_SAMPLES + 1):
        share = k / _DIVE_SAMPLES
        at = start + (ball.position - start) * share
        elapsed = max(0.0, now_s - dt * (1.0 - share) - since_s)
        if keeper.position.distance_to(at) <= min(KEEPER_DIVE_REACH_M, keeper_reach_m(elapsed, 0.0, reaction, standing, dive)):
            return at
    return None


def _keeper_dive(ball: BallState, holder: PlayerState, players: list[PlayerState], start: Vec2, dt: float, now_s: float,
                 memory: PerceptionMemory | None) -> str | None:
    """Plongeon du gardien dans les pieds du porteur (ticket v2-realisme/L100a1, DEC-303), seul geste du gardien sur un
    ballon tenu : dès que le ballon est à sa portée (`_dive_contact`), One on Ones contre Dribbling
    (`attributes.duel_probability`). Gagné, mains permises : capté selon Handling (part du tir facile, `save_shares`),
    parfois relâché (`fumbles`) ; sinon repoussé, comme un ballon contré. Au sol ensuite (`_keeper_down`), sauf capté ;
    raté, le porteur garde le ballon. Rend l'issue, `None` s'il ne plonge pas."""
    if holder.poste == "GK" or holder.in_hands or (ball.set_piece is not None and ball.set_piece.taker == holder.name):
        return None
    keeper = _goalkeeper("away" if holder.team == "home" else "home", players)
    at = _dive_contact(ball, holder, keeper, start, dt, now_s) if keeper is not None else None
    if at is None:
        return None
    if DUEL.random() >= duel_probability(effective_rating(keeper, "One on Ones"), effective_rating(holder, "Dribbling")):
        _log(ball, now_s, PLONGEON, keeper.team, keeper.name, DIVE_MISSED, holder.name)
        _keeper_down(ball, keeper, now_s)
        return DIVE_MISSED
    ball.position = at
    goal = gardien.own_goal(keeper.team)
    handling = keeper_handling(keeper)
    if portee.uses_hands(keeper, at) and TIR.random() < save_shares(0.0, at, goal, handling)[0]:
        outcome = FUMBLED if fumbles(handling) else HELD
        _log(ball, now_s, PLONGEON, keeper.team, keeper.name, outcome, holder.name)
        ball.touch, ball.dribble, ball.pending, ball.receiving = None, None, None, False
        ball.hesitation.pop(keeper.name, None)
        _clear_offside(ball)  # joué par le gardien : la passe signalée est terminée
        # ballon relâché : seul le sens du terrain est lu (`fumble_velocity`), donné par le but adverse
        _keeper_save(ball, keeper, outcome, _OPPONENT_GOAL[keeper.team], goal, holder.team, players, now_s, at)
    else:
        outcome = PARRIED
        _log(ball, now_s, PLONGEON, keeper.team, keeper.name, outcome, holder.name)
        _ball_won_at_contact(ball, keeper, holder, players, now_s, memory, False, PLONGEON, None)
    if outcome != HELD:
        _keeper_down(ball, keeper, now_s)
    return outcome


def _ground(ball: BallState) -> None:
    """Ballon posé au sol (ticket v2-hauteur-ballon/02a1) : hauteur et vitesse verticale nulles, mode « sol »."""
    ball.mode, ball.z, ball.vz, ball.landed = SOL, 0.0, 0.0, False
    ball.set_piece_cross = False
    _clear_spin(ball)
    _clear_aerial(ball)


def _clear_spin(ball: BallState) -> None:
    """Ballon sans effet (lot v2-realisme/L29)."""
    ball.side_spin, ball.top_spin, ball.spin_by = 0.0, 0.0, None


def _spin_live(ball: BallState) -> bool:
    """Effet encore actif (lot v2-realisme/L29) : premier vol, et le joueur qui l'a donné est le dernier à avoir touché
    le ballon ; sinon il est effacé."""
    if ball.spin_by is None:
        return False
    if ball.landed or ball.spin_by != ball.last_toucher:
        _clear_spin(ball)
        return False
    return True


def _clear_aerial(ball: BallState) -> None:
    """Fin de la sélection sur ballon aérien (ticket v2-realisme/15a2) : au premier contact, sol ou joueur."""
    ball.aerial_attackers, ball.aerial_from, ball.aerial_contested, ball.aerial_kind = {}, None, False, None
    ball.let_drop = set()  # laisser descendre (ticket v2-realisme/43i) : fini au premier contact
    ball.jump_timing = {}  # timing des sauts (ticket v2-realisme/L55c) : un tirage par vol


def _select_aerial(ball: BallState, players: list[PlayerState], passer: PlayerState, receiver: str | None,
                   kind: str) -> None:
    """Joueurs retenus sur le ballon aérien qui vient d'être lancé par `passer` (ticket v2-realisme/15a2) ; tracés par la
    boucle du match (`_record_aerial`, nouvelle sélection repérée par `aerial_seq`)."""
    ball.aerial_attackers = select_attackers(ball, players, passer.team, receiver, passer.name)
    ball.aerial_from, ball.aerial_kind = passer.name, kind  # origine : relance longue, centre, remise... (A2, 04a2)
    ball.aerial_contested = contested(ball.aerial_attackers, passer.team)
    ball.aerial_seq += 1


def _record_aerial(ball: BallState, minute: float, last: list[int], records: list[AerialRecord]) -> None:
    """Trace la sélection du dernier ballon aérien lancé, une fois (ticket v2-realisme/15a2)."""
    if ball.aerial_seq == last[0] or ball.aerial_from is None:
        return
    last[0] = ball.aerial_seq
    for team in ("home", "away"):
        mine = sorted(((n, a) for n, a in ball.aerial_attackers.items() if a.team == team), key=lambda e: e[1].rank)
        records.append(AerialRecord(minute, team, ball.last_pass_team == team, tuple(n for n, _ in mine),
                                    tuple((a.point.x, a.point.y) for _, a in mine), tuple(a.margin_s for _, a in mine),
                                    ball.receiver, ball.aerial_kind))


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


def _launch_from_head(ball: BallState, distance_m: float, z0: float) -> None:
    """Remise de la tête (ticket v2-realisme/L55a, DEC-229) : le ballon part de la hauteur du contact `z0` et retombe sur
    le point visé à `distance_m` : durée de vol tirée du freinage horizontal en vol, comme `_launch_aerial`, vitesse
    verticale `(½·g·T² − z0) / T` (négative : remise piquée vers le sol), au plus `hauteur.max_launch_vz` (remise trop
    molle : il retombe avant le point visé et rebondit ou roule vers lui)."""
    speed = ball.velocity.length()
    flight = freinage.travel_time_s(distance_m, speed, TICK_SECONDS, airborne=True)
    cap = hauteur.max_launch_vz(speed)
    vz = cap if flight is None or flight <= 0.0 else \
        min(cap, (0.5 * hauteur.GRAVITY_M_S2 * flight * flight - z0) / flight)
    ball.mode, ball.z, ball.vz, ball.landed = SOL, z0, vz, False


def _step_ball(ball: BallState, dt: float, players: list[PlayerState], now_s: float = 0.0,
               decisions: list[DecisionRecord] | None = None,
               offsides: list[OffsideEvent] | None = None, modes: dict[str, str] | None = None,
               restarts: list[RestartEvent] | None = None, fouls: list[FoulEvent] | None = None,
               shots: list[ShotEvent] | None = None,
               receptions: list[ReceptionEvent] | None = None,
               memory: PerceptionMemory | None = None,
               aerial_duels: list[AerialDuelRecord] | None = None,
               aerial_challenges: list[AerialChallengeRecord] | None = None,
               headers: list[HeaderRecord] | None = None,
               runs: dict | None = None) -> str | None:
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
    # sélection sur ballon aérien tenue jusqu'au premier contact, sol ou joueur (ticket v2-realisme/15a2)
    if ball.aerial_from is not None and (ball.holder is not None or ball.restart is not None or ball.landed
                                         or ball.shot_flight is not None or ball.last_toucher != ball.aerial_from):
        _clear_aerial(ball)
    if ball.holder is not None or ball.restart is not None:  # nouvelle action (ticket v2-realisme/L205)
        ball.deflected, ball.direct = None, None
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
        before = ball.position
        out = _place_at_foot(ball, holder, now_s)  # devant lui, sur la trajectoire de la touche en cours (lot L17)
        _ground(ball)  # ballon tenu : au sol (ticket v2-hauteur-ballon/02a1)
        taker = _touch_intercepted(ball, holder, players, before, dt, now_s)
        if taker is not None:  # touche trop longue : l'adversaire atteint le ballon avant lui (ticket 04f, lot L17b)
            _log(ball, now_s, TOUCHE_LONGUE, holder.team, holder.name, None, taker.name)
            ball.velocity = conduite.ball_velocity(ball.touch, now_s)
            ball.holder, ball.touch, ball.dribble, ball.pending = None, None, None, None
            ball.last_toucher, ball.released_by, ball.receiver, ball.readers = holder.name, None, None, {}
            return None  # ballon libre : l'adversaire le contrôle ou le manque au pas suivant (First Touch)
        ball.last_toucher = holder.name
        ball.released_by = None  # ballon tenu : plus de passe en cours (sa passe, s'il en fait une, le redéfinit)
        ball.hands_release = None
        dive = _keeper_dive(ball, holder, players, before, dt, now_s, memory)  # avant la ligne et le tacle (L100a1)
        if dive is not None and (dive != DIVE_MISSED or out is None):
            return None
        if out is not None:  # il a emmené le ballon hors du terrain (ticket v2-realisme/L201)
            return _carried_out(ball, holder, *out, players, now_s, fouls)

        if ball.engaged_holder != holder.name:  # nouveau porteur : nouvelles confrontations
            ball.engaged, ball.engaged_holder = set(), holder.name
            ball.pending = None  # geste d'un ancien porteur (ticket v2-realisme/07e)
        # un défenseur battu resté à moins de 3 m retente une fois relevé (réserve A4 du ticket 25, traitée au ticket 08)
        ball.engaged = {n for n in ball.engaged if ball.tackle_ban_until_s.get(n, 0.0) > now_s
                        and any(p.name == n and p.position.distance_to(holder.position) < CONFRONTATION_END_M for p in players)}
        candidates = [p for p in players
                      if p.poste != "GK"  # le gardien plonge, il ne tacle pas (`_keeper_dive`, L100a1)
                      and p.name not in ball.engaged and ball.tackle_ban_until_s.get(p.name, 0.0) <= now_s
                      and ball.offside_out_until.get(p.name, 0.0) <= now_s
                      and ball.unsettled_until_s.get(p.name, 0.0) <= now_s]  # déséquilibré : pas de tacle (12c)  # le fautif recule, il ne défend pas
        challenger = best_placed_tackler(holder, candidates, TACKLE_RADIUS_M)  # le mieux placé tente (11p)
        # tacle par derrière en dernier recours (ticket v2-realisme/11h) : hors urgence, l'angle et Decisions modèrent le
        # taux, passé par le temps d'exposition (même loi exponentielle que `should_attempt_tackle`)
        attempt_factor = 1.0 if challenger is None else tackle_attempt_factor(
            challenger, holder, defensive_urgency(holder, _OPPONENT_GOAL[holder.team], players, challenger),
            in_penalty_area(holder.team, holder.position))  # surface que défend le tacleur : penalty en cas de faute
        tackler, sliding = None, False
        if challenger is not None and should_attempt_tackle(effective_rating(challenger, "Aggression"),
                                                            dt * attempt_factor):
            tackler = challenger
        else:  # tacle glissé sur un porteur qui s'échappe, au-delà du tacle debout (ticket v2-realisme/04j, lot L19)
            slider = best_placed_tackler(holder, slide_candidates(holder, candidates, TACKLE_RADIUS_M), SLIDE_RADIUS_M)
            if slider is not None and should_attempt_tackle(effective_rating(slider, "Aggression"), dt * SLIDE_ATTEMPT_FACTOR
                                                            * tackle_attempt_factor(
                    slider, holder, defensive_urgency(holder, _OPPONENT_GOAL[holder.team], players, slider),
                    in_penalty_area(holder.team, holder.position))):
                tackler, sliding = slider, True
        if tackler is not None:
            challenger = tackler
            ball.engaged.add(challenger.name)
            result = resolve_tackle(challenger, holder, sliding=True) if sliding else resolve_tackle(challenger, holder)
            if not result.won:
                ball.tackle_ban_until_s[challenger.name] = now_s + (SLIDE_DOWN_S if sliding else FAILED_TACKLE_RECOVERY_S)
            if sliding:  # tracé ; raté (faute comprise) : au sol (`BallState.down_until_s`), ni tacle ni contact du ballon
                _log(ball, now_s, TACLE_GLISSE, holder.team, holder.name,
                     "gagné" if result.won else "faute" if result.foul else "raté", challenger.name)
                if not result.won:
                    ball.down_until_s[challenger.name] = now_s + SLIDE_DOWN_S
                    ball.unsettled_until_s[challenger.name] = max(ball.unsettled_until_s.get(challenger.name, 0.0),
                                                                  now_s + SLIDE_DOWN_S)
            if result.won:  # possession propre ou ballon contré (ticket v2-realisme/11u, lot L22)
                _ball_won_at_contact(ball, challenger, holder, players, now_s, memory, getattr(result, "clean", True),
                                     "tacle", "glissé" if sliding else "debout", sliding)
                if not getattr(result, "clean", True):
                    return None
            elif getattr(result, "foul", False):  # faute : avantage ou coup de sifflet (ticket v2-collectif/30)
                _foul(ball, challenger, holder, players, now_s, fouls)
            if not result.won and not getattr(result, "foul", False):  # tacle subi sans perdre le ballon, sans faute (12c)
                _unsettle(holder, ball, now_s)
            # Tacle raté sans faute, ou avantage : le porteur garde le ballon ce tick
            return None

        if now_s < ball.next_decision_s:
            return None  # conduite ou rotation en cours : le porteur garde le ballon jusqu'à sa prochaine réévaluation
        if holder.position.distance_to(ball.position) > RECEIVER_REACH_M:
            return None  # ballon poussé devant lui, hors de portée de pied : il décide en le rejoignant (lot L17, 04e)
        # temps de conduite depuis sa décision précédente, attente du ballon comprise : celui du tirage de perte (04a)
        carried_s = DECISION_INTERVAL_S + max(0.0, now_s - ball.next_decision_s)
        ball.next_decision_s = now_s + DECISION_INTERVAL_S
        ball.receiving = False

        opponent_team = "away" if holder.team == "home" else "home"
        goal = _OPPONENT_GOAL[holder.team]
        keeper = _goalkeeper(opponent_team, players)
        # il lit le gardien où il est vraiment (ticket L100c), et encore au sol après un plongeon (ticket L37b) : même
        # loi qu'à la frappe
        read_keeper = gardien.on_the_ground(keeper, ball.down_until_s, now_s)
        rivals = [p for p in players if p.team != holder.team]
        pending, ball.pending = ball.pending, None
        if pending is not None and pending[0] == holder.name and now_s <= pending[2] + DECISION_INTERVAL_S:
            # Rotation finie (ticket v2-realisme/07e) : le geste décidé part, s'il a gardé le ballon pendant la rotation,
            # même loi et même délai qu'à la décision (`decision.rotation_keep_probability`).
            action = pending[1]
            lost = dribble_lost(holder, rivals, action.rotation_s)
            if action.kind == "pass":  # le receveur a bougé pendant la rotation : la passe va où il est
                action = replace(action, target=next((p for p in players if p.name == action.target.name), action.target))
            # renoncement à la ligne fermée pendant la rotation (07e, A1 de l'expert ; marge de 0,3 posée pour un
            # volume) retiré au ticket v2-realisme/L156 (DEC-056, repli (B)) : la passe décidée part ; défaut rendu,
            # passes jouées dans une ligne fermée, correction à la cause en phase 4 (redécision sur ce qu'il voit)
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
            action = choose_action(holder, players, goal, read_keeper, (modes or {}).get(holder.team), planned,
                                   ball.felt[1], False, seen, one_touch=True)
            if action.kind == "pass" and getattr(action, "one_touch", False):
                ball.plan = None
                ball.pass_from, ball.rebound, ball.shot_wide = None, False, False
                _record_decision(decisions, memory, holder, rivals, action, now_s, False)
                _audit_free_player(decisions, holder, players, goal, action, seen)  # lot v2-realisme/L42a
                return _execute(ball, holder, action, players, rivals, goal, keeper, now_s, False, fouls, shots,
                                lost=False, memory=memory)
            _orient(holder, first[3], first[2])  # il contrôle finalement : orienté ou non, tiré à la réception (31b)
            ball.next_decision_s = now_s + reception_delay_s(holder, rivals if seen is None else seen, first[2], first[4])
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
        # coureurs de surface qui arrivent (ticket v2-realisme/43g) : transmis seulement s'il y en a (sans eux, même appel
        # qu'avant, que les scènes de test remplacent par des fonctions sans ce mot-clé)
        runners = reception_spots(holder.team, ball, players)
        # défenseurs battus encore dépassés (ticket v2-realisme/04r) : transmis seulement s'il y en a (même raison)
        beaten = frozenset(name for name, (_, _, passed) in ball.beaten.items() if passed > now_s)
        # appels dans le dos lancés (lot v2-collectif/L40a) : transmis seulement s'il y en a (même raison) ; pas sur coup
        # franc (`set_piece`), où la remise se joue arrêtée
        deep = frozenset() if set_piece else _deep_runners(runs, now_s)
        action = choose_action(holder, players, goal, read_keeper, (modes or {}).get(holder.team), planned,  # ticket 11
                               ball.felt[1], set_piece, seen_opponents, False,
                               builds_up(holder),  # zone de construction : relance longue envisagée (15a)
                               build_up_pressed(holder, players),  # sous pressing : troisième homme (15b1)
                               **({"box_runners": runners} if runners else {}),
                               **({"beaten": beaten} if beaten else {}),
                               **({"deep_runners": deep} if deep else {}))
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
        _audit_free_player(decisions, holder, players, goal, action, seen_opponents)  # lot v2-realisme/L42a
        # il se retourne d'abord (ticket v2-realisme/07e) ; le tireur d'un coup franc s'est placé face à son geste
        turn = 0.0 if set_piece else getattr(action, "rotation_s", 0.0)
        if turn > 0.0:
            ball.dribble = None
            ball.pending = (holder.name, action, now_s + turn)
            ball.next_decision_s = now_s + turn
            return None
        lost = action.kind == "dribble" and dribble_lost(holder, rivals, carried_s)
        if action.kind in ("take_on", "hook"):  # contournement (04g) ou crochet (04h)
            won, clean = _take_on(ball, holder, action.target.name, action.point, players, now_s, action.kind)
            if not won:  # raté : ballon au défenseur visé, maîtrisé ou contré (ticket v2-realisme/L151, DEC-049)
                gesture = "crochet" if action.kind == "hook" else "contournement"
                defender = next(p for p in players if p.name == action.target.name)
                _ball_won_at_contact(ball, defender, holder, players, now_s, memory, clean, gesture, gesture)
                return None
        return _execute(ball, holder, action, players, rivals, goal, keeper, now_s, set_piece, fouls, shots,
                        lost=lost, memory=memory)
    return _step_loose_ball(ball, dt, players, now_s, decisions, offsides, modes, restarts, fouls, shots, receptions,
                            memory, aerial_duels, aerial_challenges, headers)


def _take_on_passage_s(holder: PlayerState, point: Vec2) -> float:
    """Temps de passage du porteur jusqu'à son point visé derrière le défenseur (ticket v2-realisme/04r), à sa vitesse
    balle au pied au contact (`decision.dribble_speed_factor`, gêne 1) : aucune constante."""
    speed = max_speed_mps(effective_rating(holder, "Pace")) * dribble_speed_factor(holder, 1.0)
    return holder.position.distance_to(point) / speed


def _take_on(ball: BallState, holder: PlayerState, defender_name: str, point: Vec2, players: list[PlayerState],
             now_s: float, kind: str = "take_on") -> tuple[bool, bool]:
    """Résout le contournement décidé (ticket v2-realisme/04g) sur l'état réel du défenseur, même fonction qu'à la
    décision (`duel.take_on_probability`, vulnérabilité du 04r comprise), et le trace. Réussi : le défenseur est battu
    (ticket 04r, `BallState.beaten`) : pendant `TAKE_ON_BEATEN_S` il garde sa course dans la direction du déséquilibre
    (`duel.beaten_direction`), et jusqu'à la fin du passage du porteur (`_take_on_passage_s`) il ne peut ni tacler ni
    toucher le ballon (`unsettled_until_s`) ni être recontourné ; la physique fait le reste. `kind` « hook » : le crochet
    (ticket v2-realisme/04h, lot L19), même résolution avec sa propre chance (`duel.hook_probability`), même état du
    battu, tracé `CROCHET`. Rend (réussi, ballon maîtrisé par le défenseur s'il est raté), un seul tirage
    (`duel.gesture_outcome`, ticket v2-realisme/L151)."""
    defender = next(p for p in players if p.name == defender_name)
    side = take_on_side(holder, defender, point)
    won, clean = (hook_succeeds if kind == "hook" else take_on_succeeds)(holder, defender, side)
    own_box = in_penalty_area("away" if holder.team == "home" else "home", holder.position)
    _log(ball, now_s, CROCHET if kind == "hook" else CONTOURNEMENT, holder.team, holder.name,
         ("réussi" if won else "raté") + (", dans sa surface" if own_box else ""), defender.name)
    if won:
        passed = now_s + max(TAKE_ON_BEATEN_S, _take_on_passage_s(holder, point))
        ball.unsettled_until_s[defender.name] = max(ball.unsettled_until_s.get(defender.name, 0.0), passed)
        ball.beaten[defender.name] = (now_s + TAKE_ON_BEATEN_S, beaten_direction(holder, defender, side), passed)
    return won, clean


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


def _audit_free_player(decisions: list[DecisionRecord] | None, holder: PlayerState, players: list[PlayerState],
                       goal: Vec2, action, seen_opponents: list[PlayerState] | None) -> None:
    """Ajoute à la décision que le porteur vient d'écrire au journal le diagnostic du joueur libre (lot
    v2-realisme/L42a, `joueur_libre.audit_decision`, sans tirage). À part de `_record_decision`, que des sondes de mesure
    enveloppent avec sa signature."""
    if decisions and decisions[-1].player == holder.name and decisions[-1].free_player is None:
        decisions[-1] = replace(decisions[-1], free_player=audit_decision(holder, players, goal, action, seen_opponents))


def _aimed(action) -> PlayerState:
    """Receveur d'une passe tel que la passe le vise : à son point de réception (`Action.spot` : centre vers un coureur
    qui arrive, ticket v2-realisme/43g ; passe en profondeur, lot v2-collectif/L40a), immobile, sinon où il est."""
    spot = getattr(action, "spot", None)
    return action.target if spot is None else replace(action.target, position=spot, velocity=Vec2(0.0, 0.0))


def _deep_runners(runs: dict | None, now_s: float) -> frozenset[str]:
    """Joueurs lancés dans un appel dans le dos (ticket v2-collectif/16) encore tenu, et qui ont plongé (appel en arc,
    ticket 09i : plus en attente le long de la ligne), cibles possibles d'une passe en profondeur (lot L40a)."""
    return frozenset(name for name, run in (runs or {}).items()
                     if len(run) >= 3 and run[1] > now_s and not (len(run) >= 4 and run[3]))


def _execute(ball: BallState, holder: PlayerState, action, players: list[PlayerState], rivals: list[PlayerState],
             goal: Vec2, keeper: PlayerState | None, now_s: float, set_piece: bool, fouls: list[FoulEvent] | None,
             shots: list[ShotEvent] | None, lost: bool, memory: PerceptionMemory | None = None,
             header: tuple[float, float, float] | None = None) -> None:
    """Exécute l'action du porteur : conduite, tir ou passe ; `lost` : ballon perdu en conduite (04a) ou pendant la
    rotation qui précède la passe ou le tir (ticket v2-realisme/07e), même issue (04b). `header` : remise de la tête
    (ticket v2-realisme/L55a), plafond du choc (m/s) et hauteur du contact (m) : la passe part de la tête."""
    point = getattr(action, "point", None)
    # contournement ou crochet : il conduit vers son point (derrière le défenseur, ou de côté)
    carry = action.kind in ("dribble", "take_on", "hook")
    ball.dribble = (holder.name, point) if carry and point is not None else None
    if ball.dribble is not None and not set_piece and not holder.in_hands:
        # il décide le ballon à portée (lot L17) : il le rejoue aussitôt vers son nouveau point (lot L17b, ticket 04f),
        # le ballon ne file plus vers l'ancien pendant qu'il part ailleurs
        # perte en conduite (ticket v2-realisme/L151, DEC-048) : la touche de ce pas lui échappe, allongée comme la
        # touche lâchée après un contact perdu (`LOOSE_TOUCH_STRETCH`, dette à calibrer au L80) ; le terrain la joue
        loose = lost and action.kind == "dribble"
        ball.touch = conduite.new_touch(holder, now_s, ball.position, point, CONTROL_RADIUS_M,
                                        conduite.LOOSE_TOUCH_STRETCH if loose else 1.0)
    elif lost and action.kind == "dribble":  # conduite sans touche de ce pas : la suivante lui échappe, jusqu'à sa décision
        ball.loose_touch[holder.name] = ball.next_decision_s
    if not carry:
        # passe ou tir : frappé à son pied, ballon à portée (lot L17, ticket 04e) ; il part de sa position, comme avant le
        # L17, où sont calées la passe (L38b) et la frappe
        ball.position, ball.touch = holder.position, None
    if lost and action.kind == "dribble":
        return None  # perte en conduite : il garde le ballon, sa touche lâchée se joue sur le terrain (L151, DEC-048)
    if lost:
        # Ballon perdu pendant la rotation (ticket v2-realisme/07e) : touche trop longue, libre devant le porteur ;
        # personne ne le reçoit d'office (ticket v2-realisme/L151, DEC-045 et DEC-050).
        heading = (point - holder.position) if point is not None else holder.velocity
        if heading.length() < 1e-9:
            heading = goal - holder.position
        ball.dribble, ball.velocity = None, long_touch_velocity(heading)
        _log(ball, now_s, TOUCHE_LONGUE, holder.team, holder.name)
        ball.holder = None
        ball.touch = None
        ball.position = clamp_to_pitch(holder.position + ball.velocity.normalized() * CONTROL_RADIUS_M)
        ball.control_ban_until_s[holder.name] = now_s + MISS_RETRY_S
        ball.last_toucher, ball.released_by, ball.receiver, ball.readers = holder.name, None, None, {}
        return None
    if action.kind == "clearance":  # dégagement au pied (lot v2-collectif/L43b)
        ball.holder, ball.dribble = None, None
        _launch_clearance(ball, holder, action.point, players, now_s, fouls, "pied", DEGAGEMENT_PIED)
        return None
    if action.kind == "shot":
        _settle_advantage(ball, fouls)  # un tir réalise l'avantage (loi 12 ; réserve A1 de l'expert, ticket 30)
        _clear_offside(ball)  # la passe signalée est morte : le ballon est tiré
        opponents = [p for p in players if p.team != holder.team]
        mates = [p for p in players if p.team == holder.team and p.name != holder.name]  # écrans possibles (05k)
        shot_at = holder.position
        grounded = gardien.on_the_ground(keeper, ball.down_until_s, now_s)  # encore au sol (ticket L37b)

        def record(outcome: str) -> None:  # tir tracé avec son issue (ticket v2-collectif/28b)
            if shots is not None:
                shots.append(ShotEvent(now_s / 60.0, holder.team, holder.name, shot_at.x, shot_at.y,
                                       occasion_quality(holder, goal, grounded, opponents, mates), outcome,
                                       _shot_origin(ball, holder, set_piece),
                                       xg=neutral_xg(holder, goal, grounded, opponents, mates),
                                       post_shot_xg=0.0 if outcome == SHANKED else None))
            _log(ball, now_s, TIR_EVENT, holder.team, holder.name, outcome)
        error = draw_shot_error(holder, goal, opponents, grounded, mates)  # côté choisi d'après le gardien (L100c)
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
        speed = shot_speed_mps(holder, goal, TIR.gauss(0.0, SHOT_SPEED_SPREAD))
        ball.velocity = heading * speed
        flight = ShotFlight(holder.team, shot_at, math.tan(error[1]), len(shots) - 1 if shots is not None else -1,
                            shot_probability(holder, goal, grounded, opponents), speed_mps=speed)
        # Point d'arrivée sur la ligne et passage au plus près du gardien (ticket v2-realisme/05b) : il ne va que sur
        # un tir qui finira dans le cadre.
        to_line = (goal.x - shot_at.x) / heading.x if abs(heading.x) > 1e-9 else -1.0
        arrival = shot_at + heading * to_line
        # tir depuis la ligne même (to_line = 0, rebond sur la ligne) : cadré lui aussi, jugé par le gardien à l'instant
        # 0 (ticket v2-realisme/18h : avec `> 0`, il n'était pas cadré mais entrait quand même, sans jugement)
        flight.on_target = (to_line >= 0.0 and abs(arrival.y - GOAL_CENTER_Y) < GOAL_WIDTH_M / 2.0
                            and SHOT_AIM_HEIGHT_M + to_line * flight.slope < GOAL_HEIGHT_M)
        if keeper is not None:
            flight.keeper_from, flight.keeper_velocity = keeper.position, keeper.velocity  # appuis à la frappe (03f)
            # ses notes sur l'arrêt (ticket v2-attributs-restants/03b1) : Reflexes, One on Ones en face-à-face
            # ticket L37b : encore au sol après un plongeon, le temps restant s'ajoute à sa réaction
            flight.keeper_profile = keeper_profile(grounded, one_on_one(holder, goal, opponents))
            # joueurs qui lui masquent le tir à la frappe (ticket v2-realisme/05k)
            flight.screens = screens_between(shot_at, keeper.position, [p for p in players
                                                                        if p.name not in (holder.name, keeper.name)])
            # départ anticipé (ticket v2-realisme/03l) : sur sa lecture du tireur, il part tôt du côté où il voit partir
            # le ballon, ou à contre-pied ; élan le long de sa ligne pendant sa réaction (flux `lecture`)
            go, right = keeper_lean_odds(keeper, shot_at, flight.screens, speed)
            if go > 0.0 and LECTURE.random() < go:
                flight.keeper_read = right_side = LECTURE.random() < right
                side = lean_side_y(shot_at, keeper.position, heading) * (1.0 if right_side else -1.0)
                flight.keeper_velocity = keeper.velocity + Vec2(0.0, KEEPER_LEAN_MPS * side)
        if shots is not None and (not flight.on_target or keeper is None):  # xG après frappe (06a) : hors cadre 0
            shots[-1] = replace(shots[-1], post_shot_xg=1.0 if flight.on_target else 0.0)
        if flight.on_target and keeper is not None:
            along = (keeper.position.x - shot_at.x) * heading.x + (keeper.position.y - shot_at.y) * heading.y
            flight.keeper_at_m, flight.keeper_line_m = min(max(along, 0.0), to_line), to_line
        # Hauteur (ticket v2-hauteur-ballon/02a2) : frappé du sol, le ballon passe la ligne avec le bas à la hauteur tirée
        # (`line_height_m`, cohérente avec l'issue) ; vitesse verticale au temps de trajet exact du moteur, en vol (traînée
        # seule, ticket v2-realisme/14a2b ; ponytail : `TICK_SECONDS`, comme `_launch_aerial`). Tir parti trop bas
        # (hauteur négative) : il retombe où la droite visée touche le sol (`ground_strike_m`), puis rebondit ou roule
        # jusqu'à la ligne (02a1). Tir qui ne va pas vers la ligne : à plat. Pas de borne de vitesse de frappe sur un tir
        # (décision du propriétaire du 27/11/2026) : la hauteur à la ligne décide de l'issue.
        _ground(ball)
        if to_line > 0.0:
            at_line = line_height_m(flight.slope, shot_error_sigma(holder, goal, opponents), to_line, 2.0 * BALL_RADIUS_M)
            landing = ground_strike_m(at_line, to_line)
            ball.vz = hauteur.launch_vz_to(max(0.0, at_line), freinage.stepped_travel_time_s(
                landing, speed, TICK_SECONDS, airborne=True))
        if flight.keeper_at_m is not None:
            _falls_back(ball, flight, keeper)
        ball.shot_flight = flight
        ball.shot_wide = not flight.on_target  # hors du cadre (ticket v2-realisme/03k)
        ball.last_toucher = ball.released_by = holder.name
        ball.hands_release = None
        ball.receiver, ball.readers, ball.last_pass_team = None, {}, holder.team
        return None

    if action.kind == "pass":
        backheel = getattr(action, "backheel", False)
        lofted = getattr(action, "lofted", False)  # relance longue en l'air (ticket v2-collectif/15a)
        cross = getattr(action, "cross", False)  # centre, en l'air aussi (ticket v2-attributs-restants/01)
        through = getattr(action, "through", False)  # passe en profondeur vers un appel dans le dos (lot L40a)
        forward = 1.0 if holder.team == "home" else -1.0
        backward = forward * (action.target.position.x - holder.position.x) <= -BACKWARD_PASS_M  # en retrait (L40a)
        # passe d'anticipation (lot v2-collectif/L40b) : le receveur lit l'intention ou non, un tirage au départ du ballon
        anticipation = getattr(action, "anticipation", False)
        misread = anticipation and PERCEPTION.random() >= read_probability(
            understanding_note(holder, action.target, [p for p in players if p.team == holder.team]))
        ball.misread = (action.target.name, now_s + reaction_delay_s(action.target) + MISREAD_TURN_S) if misread \
            else None
        _log(ball, now_s, PASSE, holder.team, holder.name,
             TALONNADE if backheel else CENTRE if cross else BALLON_PIQUE if lofted and through
             else PASSE_LOBEE if getattr(action, "lob", False) else RELANCE_LONGUE if lofted
             else (ANTICIPATION_NON_LUE if misread else PASSE_D_ANTICIPATION) if anticipation
             else PASSE_EN_PROFONDEUR if through else PASSE_EN_RETRAIT if backward
             else APPEL_DANS_LES_PIEDS if getattr(action, "feet_of_run", False) else None, action.target.name)
        # centre vers un coureur qui arrive (ticket v2-realisme/43g) et passe en profondeur (lot L40a) : visés à leur
        # point de réception, pas où est le receveur
        aimed = _aimed(action)
        ball.velocity, aim = pass_launch(holder, aimed, [p for p in players if p.team != holder.team], backheel,
                                         getattr(action, "one_touch", False), lofted,  # de première (ticket 31a)
                                         cross=cross, **({"arrival_mps": action.arrival_mps, "through": True} if through else {}),
                                         **({"header_cap_mps": header[0], "header_spread": header[2]}
                                            if header is not None else {}))  # L55a, L55b
        ball.pass_from = holder.position
        ball.holder = None
        ball.released_by = holder.name
        ball.direct = FREE_KICK if set_piece else None  # ticket v2-realisme/L205
        # relance lâchée des mains par le gardien : protégée au départ (ticket v2-collectif/15e2b, R1, Loi 12)
        ball.hands_release = (holder.team, holder.position) if holder.in_hands and holder.poste == "GK" else None
        ball.last_pass_team = holder.team
        ball.receiver = action.target.name
        ball.receiver_pinned = ball.waiting = None  # nouvelle passe : lecture du dos (L20a1) et rendez-vous (03a) à refaire
        ball.through_pass = through
        follow = getattr(action, "follow", None)
        ball.plan = (action.target.name, follow, now_s) if follow is not None else None
        opponents = [p for p in players if p.team != holder.team]
        if header is not None:  # remise de la tête (ticket v2-realisme/L55a) : elle part de la tête, en l'air
            ball.readers = {}
            _launch_from_head(ball, holder.position.distance_to(aim), header[1])
            _select_aerial(ball, players, holder, action.target.name, REMISE_TETE)
        elif lofted:  # vol aérien (ticket v2-collectif/29) : touchable seulement sous le seuil « aérien » (02a1)
            ball.readers = {}
            # centre (ticket v2-attributs-restants/01) et relance longue : il retombe sur le point tiré, où l'écart
            # d'exécution l'a placé (lot v2-realisme/L38a ; la relance longue visait son receveur auparavant)
            _launch_aerial(ball, holder.position.distance_to(aim))
            ball.top_spin, ball.spin_by = effet.AERIAL_BACKSPIN_RAD_S, holder.name  # frappe sous le ballon : rétro (L29)
            # centre dans la surface : coup franc lobé (15a1) ou centre du jeu (réserve A1 du fusion-sur-main/03, décision du
            # propriétaire « Corriger au ticket 04 ») : le receveur visé garde sa tête
            ball.set_piece_cross = (set_piece or cross) and in_penalty_area(holder.team, aimed.position)
            _select_aerial(ball, players, holder, action.target.name,  # qui attaque le ballon (ticket v2-realisme/15a2)
                           CENTRE if cross else COUP_FRANC_LOBE if set_piece else RELANCE_LONGUE)
        else:
            ball.readers = pass_readers(holder.position, ball.velocity, aimed.position, opponents)
        # Hors-jeu (ticket v2-collectif/23) : jugement AU DÉPART, sur les positions réelles. Le signalement ne
        # vaut coup franc que si l'un de ces joueurs touche ensuite le ballon.
        mates = [p for p in players if p.team == holder.team and p.name != holder.name]
        _clear_offside(ball)
        flagged = offside_at_pass(holder.team, ball.position, mates, opponents)
        if flagged:
            ball.offside_watch = set(flagged)
            # « Play the whistle » : les défenseurs qui voient le drapeau lèvent la main et attendent (ils ne
            # s'arrêtent pas : le moteur ne siffle qu'au contact du ballon).
            for opponent in opponents:
                if PERCEPTION.random() < sees_the_flag_probability(effective_rating(opponent, "Anticipation")):
                    ball.hesitation[opponent.name] = now_s + HESITATION_S
    else:
        ball.velocity = Vec2(0.0, 0.0)  # conduite : le ballon est placé devant le porteur (`_place_at_foot`, lot L17)
    return None


def _step_loose_ball(ball: BallState, dt: float, players: list[PlayerState], now_s: float,
                     decisions: list[DecisionRecord] | None, offsides: list[OffsideEvent] | None,
                     modes: dict[str, str] | None, restarts: list[RestartEvent] | None, fouls: list[FoulEvent] | None,
                     shots: list[ShotEvent] | None, receptions: list[ReceptionEvent] | None,
                     memory: PerceptionMemory | None = None,
                     aerial_duels: list[AerialDuelRecord] | None = None,
                     aerial_challenges: list[AerialChallengeRecord] | None = None,
                     headers: list[HeaderRecord] | None = None) -> str | None:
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
    if flight is not None:  # poteaux et barre (lot v2-collectif/L33, ticket 35c), après le gardien
        hit = _woodwork(ball, flight, start, end, dt, players, now_s, shots, fouls)
        if hit is not False:
            return hit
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
            return _goal(ball, team, point, players, now_s, fouls)
        _ball_out(ball, *out, players, now_s, fouls)
        return None
    # Ballon libre qui franchit une ligne pendant ce pas (ticket v2-realisme/L205) : les joueurs qui l'atteignent au plus
    # tard à l'instant `exit_s` le jouent (sur la ligne, il est encore en jeu, Loi 9) ; la sortie ou le but ne se juge
    # qu'ensuite, si personne ne l'a touché (fin de fonction).
    # Le pas n'est pas raccourci : `_contacts` déduit la place des joueurs de la fin du pas.
    exit_s = math.inf if out is None else dt * start.distance_to(out[1]) / start.distance_to(end)
    ball.position = end
    z0, vz0 = ball.z, ball.vz
    # en vol au début du pas (en l'air ou qui monte) : traînée seule, pas de roulement (ticket v2-realisme/14a2b)
    ball.velocity = freinage.step_velocity(ball.velocity, dt, z0 > 0.0 or vz0 > 0.0)
    first_keep = hauteur.GROUND_HORIZONTAL_KEEP
    if _spin_live(ball):  # effet (lot v2-realisme/L29) : enroulé en vol, rotation avant ou arrière au premier rebond
        if z0 > 0.0 or vz0 > 0.0:
            ball.velocity = effet.curl_velocity(ball.velocity, ball.side_spin, dt)
        first_keep = effet.bounce_keep(ball.velocity.length(), ball.top_spin)
        ball.side_spin, ball.top_spin = effet.spin_after(ball.side_spin, dt), effet.spin_after(ball.top_spin, dt)
    if flight is not None:
        flight.elapsed_s += dt
    # Hauteur (ticket v2-hauteur-ballon/02a1) : chute exacte sur le pas, rebonds (vitesse horizontale × 0,85 chacun)
    airborne = z0 > 0.0 or vz0 != 0.0  # ballon en vol ou qui rebondit : plafond de chaque joueur ci-dessous (03a)
    in_first_flight = airborne and not ball.landed  # pas encore touché le sol depuis son lancement (02c)
    height = hauteur.step_height(z0, vz0, dt, first_keep)
    if height.first_contact_s is not None:
        ball.landed = True  # premier contact au sol pendant ce pas (02c)
        _clear_spin(ball)  # effet perdu au premier contact avec le sol (lot v2-realisme/L29)
        timing = ball.jump_timing  # les contacts de ce pas d'avant l'impact gardent leur tirage (L55c)
        _clear_aerial(ball)  # premier contact : fin de la sélection sur ballon aérien (ticket v2-realisme/15a2)
        ball.jump_timing = timing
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
    reachable = []
    for entry, gap, player in _ball_contacts(start, ball.position, dt, players, ball):
        if entry * dt > exit_s:
            continue  # à sa portée une fois la ligne franchie seulement
        contact_s = first_s = entry * dt
        if airborne:
            _draw_timing(ball, player, hauteur.step_height(z0, vz0, first_s).z)
            ceiling = _jump_ceiling(player, ball, in_first_flight)
            contact_s = first_s = _reach_instant(
                z0, vz0, ceiling, entry * dt,
                _exit_share(start, ball.position, dt, player, _reach_radius(player, ball)) * dt, height.first_contact_s)
            if contact_s is None:
                continue  # le ballon passe au-dessus de lui
            if height.first_contact_s is None or first_s < height.first_contact_s:
                contact_s = _head_instant(player, ceiling, first_s, ball, players, start, ball.position, dt, z0, vz0, now_s)
                if contact_s > dt:
                    continue  # il laisse descendre le ballon jusqu'à son front : tout est rejugé au pas suivant (L55c)
            if contact_s > exit_s:
                continue  # le ballon a franchi la ligne avant de redescendre à lui (L205)
        reachable.append((contact_s, first_s, gap, player))
    reachable.sort(key=lambda hit: hit[:3])  # tri stable : au sol, l'ordre de `_ball_contacts`
    for contact_s, first_s, gap, player in reachable:
        if now_s < portee.can_touch_from_s(player, ball):
            continue  # écarté après un coup franc, contrôle raté, déséquilibré (12c) ou à terre : il ne joue pas ce ballon
        if player.name in ball.offside_watch:
            # Il touche le ballon en position de hors-jeu : coup franc indirect, même si le contrôle échoue
            # (« s'il le touche, c'est sifflé, point barre », directive du 28/10/2026).
            if offsides is not None:
                at = clamp_to_pitch(ball.position)
                offsides.append(OffsideEvent(minute=now_s / 60.0, team=player.team, player=player.name, x=at.x, y=at.y))
            _log(ball, now_s, HORS_JEU, player.team, player.name)
            _award_offside_free_kick(ball, player, players, now_s)
            return None
        # tranche touchée ; au plafond exact (instant calculé par `_reach_instant`), l'arrondi peut le laisser un rien
        # au-dessus : ramené au plafond (tête, ou mains du gardien dans sa surface, 03b)
        z_contact = (min(hauteur.step_height(z0, vz0, contact_s).z, _jump_ceiling(player, ball, in_first_flight))
                     if airborne else 0.0)
        band = portee.player_band(player, z_contact) if airborne else portee.PIED
        duel = None
        challenged = False  # un adversaire lui dispute le ballon de la tête, ou se trouve sous lui (ticket 43i)
        if airborne and band == portee.TETE:  # duel aérien loyal (15b1, report 04b1), ses fautes (15b2, report 04b2)
            excluded = lambda p: _cannot_contest(p, ball, now_s)  # noqa: E731
            # chacun à son propre instant d'atteinte (ticket fusion-sur-main/04b3, réserve A2 de l'expert au 04b1)
            reaches = lambda p, t=contact_s: _reaches_after(p, start, ball.position, dt, z0, vz0, t,
                                                            height.first_contact_s, ball)
            contester = aerial_rival(player, players, z_contact, excluded, reaches)
            beneath = aerial_under(player, players, z_contact, excluded, reaches) if contester is None else None
            challenged = contester is not None or beneath is not None
            if contester is not None or beneath is not None:
                contact = (aerial_challenge(player, contester) if contester is not None
                           else AerialChallenge(BASCULE, beneath, player))
                if _aerial_foul(ball, contact, players, now_s, fouls, aerial_challenges):
                    ball.position = clamp_to_pitch(ball.position)
                    return None  # coup franc sifflé : le ballon est mort
            if contester is not None:
                for p in (player, contester):  # un duel de la tête se saute à deux (L55c)
                    _draw_timing(ball, p)
                duel = resolve_aerial_duel(player, contester, ball.jump_timing[player.name],
                                           ball.jump_timing[contester.name])
                if aerial_duels is not None:
                    aerial_duels.append(AerialDuelRecord(
                        minute=now_s / 60.0, winner=duel.winner.name, loser=duel.loser.name, team=duel.winner.team,
                        winner_height_m=portee.player_height_m(duel.winner),
                        loser_height_m=portee.player_height_m(duel.loser), probability=duel.probability,
                        ball_z_m=z_contact, first=player.name, x=player.position.x, y=player.position.y,
                        kind=ball.aerial_kind))
                # contact perdu pendant le saut (12c), avant le geste (ticket v2-realisme/L55b, DEC-230) : le gagnant du
                # ballon qui a perdu le contact fait sa tête en déséquilibre, avec l'élan qui lui reste
                for p in duel.contact_loser:
                    _unsettle(p, ball, now_s)
                player = duel.winner
                z_contact = min(z_contact, _effective_ceiling(player, ball))  # le gagnant le joue où il arrive (L55c)
                band = portee.player_band(player, z_contact)
        # geste de la tête (ticket v2-realisme/15c1, report fusion-sur-main/04c) : joueur de champ, ballon en l'air touché
        # dans la tranche de la tête ; choisi avant le contact (ticket v2-realisme/43i, option A du propriétaire du
        # 01/12/2026) : plus d'amorti de la tête ; seul sous le ballon, l'amorti devient « laisser descendre » (il ne le
        # touche pas, il le contrôlera plus bas, à la poitrine) ; disputé, ou trop rapide pour descendre à sa poitrine à
        # sa portée (ticket L57a), gestes de la tête seulement
        headed = airborne and band == portee.TETE  # gardien compris hors de sa surface (sinon : mains, L56b)
        neck = neck_share(_effective_ceiling(player, ball) - z_contact) if headed else 1.0  # force selon la hauteur (L55c)
        # laisser descendre : seulement si le ballon arrive à sa poitrine avant de sortir de sa portée (ticket L57a)
        chest_s = _chest_instant(player, ball, start, ball.position, dt, z0, vz0, contact_s) \
            if headed and not challenged else None
        gesture = _header_choice(player, players, now_s, modes, memory, ball.velocity, cushion=chest_s is not None,
                                 down_until_s=ball.down_until_s, neck=neck, z_contact=z_contact) \
            if headed else None
        if headed and gesture is None:
            ball.let_drop.add(player.name)
            if duel is not None:  # aucun geste possible (L57b, DEC-250) : le duel reste gagné, ses joueurs retombent
                _land(ball, duel, z_contact, now_s)
            if chest_s is not None and chest_s <= min(dt, exit_s):  # à sa poitrine avant la fin du pas : il le prend là (L57a)
                bisect.insort(reachable, (chest_s, first_s, gap, player), key=lambda hit: hit[:3])
            continue  # un autre peut toucher le ballon avant qu'il descende
        last = ball.log.last_event() if ball.log is not None else None
        if last is not None and last.kind in _LOST_BY and last.team != player.team:  # perte de balle (ticket 19b)
            _log(ball, now_s, PERTE, last.team, last.player, _LOST_BY[last.kind], player.name)
        ball.last_toucher = player.name  # contrôlé ou non, il l'a touché (ticket v2-collectif/29)
        ball.deflected, ball.direct = None, None
        # reçu à sa première retombée (02c) : il touche le ballon avant l'impact du pas, ballon qui redescend (en
        # montée : passe ordinaire, décision du propriétaire du 27/11/2026) ; lu avant `_ground`. Instant du contact
        # (03a) à la place de l'instant d'entrée à sa portée.
        caught_first_drop = (in_first_flight
                             and (height.first_contact_s is None or contact_s < height.first_contact_s)
                             and hauteur.height_at(z0, vz0, contact_s)[1] < 0.0)
        received = _received_as(ball, player, caught_first_drop)
        _ground(ball)  # touché : le ballon repart du sol (02a1)
        intended = ball.receiver == player.name
        ball.pass_from, ball.rebound, ball.shot_wide = None, False, False
        opponents = [p for p in players if p.team != player.team]
        ball.readers = {}  # la passe est finie, contrôlée ou non : personne ne court plus la couper
        ball.receiver = None
        ball.released_by = None  # quelqu'un d'autre a touché le ballon : le passeur peut de nouveau le jouer
        ball.hands_release = None
        _clear_offside(ball)
        if headed and headers is not None:  # geste de la tête choisi plus haut (ticket 43i)
            headers.append(HeaderRecord(
                minute=now_s / 60.0, team=player.team, player=player.name,
                gesture=_HEADER_GESTURE[gesture.kind] if gesture is not None else TETE_AMORTI,
                target=gesture.target.name if gesture is not None and gesture.target is not None else None,
                ball_z_m=z_contact, x=player.position.x, y=player.position.y))
        if gesture is not None:
            _head(ball, player, gesture, players, now_s, fouls, shots, memory, received, z_contact, neck)
        elif received == "récupération" and (kick := first_time_clearance(
                player, players, (modes or {}).get(player.team), ball.velocity,
                memory.perceived_opponents(player, opponents, now_s) if memory is not None else None)) is not None:
            # dégagement de première (`format-court/03h`) : il ne contrôle pas
            ball.came_from = (player.name, received, player.position)
            ball.position, ball.velocity, ball.holder = player.position, Vec2(0.0, 0.0), None
            _launch_clearance(ball, player, kick.point, players, now_s, fouls, "de première", DEGAGEMENT_PIED)
        elif attempt_control(player, ball.velocity, opponents):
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
            # ballon en main (ticket 03c2) : le gardien le prend dans sa surface, et il ne vient pas de son équipe
            # (règle de la passe en retrait ; ponytail : un ballon de son équipe touché par un adversaire compte de son équipe)
            player.in_hands = player.poste == "GK" and ball.last_pass_team != player.team \
                and in_penalty_area("away" if player.team == "home" else "home", player.position)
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
                # il joue avant l'adversaire qu'il a vu venir (`format-court/1.04`)
                ball.next_decision_s = now_s + reception_delay_s(
                    player, memory.perceived_opponents(player, opponents, now_s) if memory is not None else opponents, oriented, timed_kind)
            ball.receiving = True
            ball.velocity = Vec2(0.0, 0.0)
        else:
            # Contrôle raté : le ballon s'échappe vraiment (déviation, moitié de sa vitesse) et le même joueur ne peut
            # retenter qu'après `MISS_RETRY_S` ; il repart du bord du joueur, jamais superposé.
            _log(ball, now_s, CONTROLE_RATE, player.team, player.name)
            ball.velocity = missed_control_velocity(player, ball.velocity, opponents)
            own = _OPPONENT_GOAL["away" if player.team == "home" else "home"]
            if player.poste == "GK" and (own.x - player.position.x) * ball.velocity.x > 0.0 \
                    and in_penalty_area("away" if player.team == "home" else "home", player.position):
                # dans sa surface, corps derrière le ballon (`format-court/03h`) : mal contrôlé, il rebondit devant lui, jamais à travers
                ball.velocity = Vec2(-ball.velocity.x, ball.velocity.y)
            ball.position = clamp_to_pitch(player.position + ball.velocity.normalized() * CONTROL_RADIUS_M)
            ball.control_ban_until_s[player.name] = now_s + MISS_RETRY_S
        if duel is not None:
            _land(ball, duel, z_contact, now_s)
        break
    else:
        if _stops_goal_bound(ball, start, out, dt, z0, vz0, players, now_s):
            return None
        if out is not None:  # personne ne l'a touché avant la ligne : but, ou ballon sorti (L205 ; v2-collectif/29)
            z = hauteur.step_height(z0, vz0, exit_s, first_keep).z
            return _line_crossed(ball, *out, z, players, now_s, fouls, shots)
    if height.first_contact_s is not None:
        ball.jump_timing = {}  # le ballon a touché le sol : le vol suivant se saute de nouveau (L55c)
    return None


_HEADER_GESTURE = {"pass": TETE_REMISE, "shot": TETE_TIR, "clearance": TETE_DEGAGEMENT}


def _header_choice(player: PlayerState, players: list[PlayerState], now_s: float, modes: dict[str, str] | None,
                   memory: PerceptionMemory | None, ball_velocity: Vec2, cushion: bool = True,
                   down_until_s: dict[str, float] | None = None, neck: float = 1.0, z_contact: float = 0.0):
    """Geste choisi au contact de la tête (ticket v2-realisme/15c1, report fusion-sur-main/04c) : options jugées en une
    touche par son double aux notes du geste neutres (`decision.header_twin`, provisoire), sur les adversaires qu'il
    perçoit (08d) ; rend l'action si elle se joue de la tête (tir, passe de première, dégagement), `None` pour
    l'amorti, qui est « laisser descendre » (ticket v2-realisme/43i). `cushion` faux (ballon disputé, 43i) : pas
    d'amorti, un geste de la tête, ou `None` si le choc n'en permet aucun (L57b, DEC-250). `neck` : part du fouet du cou
    à cette hauteur de contact (L55c) ; `z_contact` : cette hauteur, d'où partirait un dégagement (L57b)."""
    twin = header_twin(player, neck)
    opponent_team = "away" if player.team == "home" else "home"
    keeper = _goalkeeper(opponent_team, players)
    rivals = [p for p in players if p.team != player.team]
    seen = memory.perceived_opponents(player, rivals, now_s, keeper.name if keeper else None) \
        if memory is not None else None
    read_keeper = gardien.on_the_ground(keeper, down_until_s or {}, now_s)  # comme le porteur (tickets L37b, L100c)
    action = choose_action(twin, players, _OPPONENT_GOAL[player.team], read_keeper, (modes or {}).get(player.team), None,
                           {}, False, seen, one_touch=True, header=True, ball_velocity=ball_velocity, header_z_m=z_contact,
                           **({} if cushion else {"cushion": False}))  # sans amorti : seulement si disputé (43i)
    return action if action is not None and header_gesture(action) else None


def _head(ball: BallState, player: PlayerState, action, players: list[PlayerState], now_s: float,
          fouls: list[FoulEvent] | None, shots: list[ShotEvent] | None, memory: PerceptionMemory | None,
          received: str, z_contact: float = 0.0, neck: float = 1.0) -> None:
    """Joue le geste de la tête (ticket v2-realisme/15c1, report fusion-sur-main/04c). Remise (ticket v2-realisme/L55a,
    DEC-229) : passe de son double, vitesse plafonnée par le choc tête contre ballon (`tete.header_max_speed_mps`, ballon
    reçu, direction du coéquipier, corps et élan du joueur), départ à la hauteur du contact `z_contact`. Tir, exécution
    provisoire (L56) : trajectoire actuelle d'un tir (`_execute`, son double aux notes du geste neutres). Dégagement
    (ticket v2-realisme/L57b) : droit devant, toute la force du choc à 45° depuis `z_contact`, écart selon Heading
    (`possession.header_clearance_launch`), joueurs qui l'attaquent retenus au départ comme pour tout ballon aérien
    (règle du 15a2 de main, décision du propriétaire du 01/12/2026 : sans receveur visé, origine « dégagement de la
    tête »). `received` : origine du ballon reçu, pour l'origine d'un tir de la tête (`_shot_origin`).
    `neck` : part du fouet du cou à cette hauteur de contact (`tete.neck_share`, L55c), la même que pour le choix."""
    twin = header_twin(player, neck)
    incoming = ball.velocity  # ballon reçu, avant le geste (L55a)
    ball.came_from = (player.name, received, player.position)  # origine d'un tir de la tête (réserve A2 de l'expert)
    ball.position, ball.velocity = player.position, Vec2(0.0, 0.0)
    _ground(ball)
    ball.holder = None
    if action.kind == "clearance":
        header = header_clearance_launch(twin, clearance_direction(player), incoming, z_contact,
                                         [p for p in players if p.team != player.team])
        _launch_clearance(ball, player, action.point, players, now_s, fouls, "tête", DEGAGEMENT_TETE,
                          header=(*header, z_contact))
        return
    rivals = [p for p in players if p.team != player.team]
    opponent_team = "away" if player.team == "home" else "home"
    header = None
    if action.kind == "pass":  # remise : même plafond et même difficulté que sa décision (`decision.evaluate_options`)
        cap = header_max_speed_mps(incoming, action.target.position - player.position, twin)
        header = (cap, z_contact, header_spread(twin, action.target.position, incoming, cap))  # L55a, L55b
    _execute(ball, twin, action, players, rivals, _OPPONENT_GOAL[player.team], _goalkeeper(opponent_team, players),
             now_s, False, fouls, shots, lost=False, memory=memory, header=header)


def _launch_clearance(ball: BallState, player: PlayerState, point: Vec2, players: list[PlayerState], now_s: float,
                      fouls: list[FoulEvent] | None, detail: str, origin: str,
                      header: tuple[Vec2, float, float] | None = None) -> None:
    """Dégagement (de la tête, ticket v2-realisme/15c1 ; au pied, lot v2-collectif/L43b) : en l'air ; au pied, vers
    `point` à la vitesse d'une passe de cette longueur ; de la tête, `header` : vitesse horizontale, vitesse verticale
    et hauteur de départ données par le choc (ticket v2-realisme/L57b). Sans receveur visé, joueurs qui
    l'attaquent retenus au départ comme pour tout ballon aérien ; hors-jeu jugé au départ, comme une passe."""
    _settle_advantage(ball, fouls)
    _log(ball, now_s, DEGAGEMENT, player.team, player.name, detail)
    ball.readers = {}
    if header is not None:
        ball.velocity, ball.vz, ball.z = header
        ball.mode, ball.landed = SOL, False
    else:
        distance = player.position.distance_to(point)
        ball.velocity = (point - player.position).normalized() * launch_speed_mps(distance)
        _launch_aerial(ball, distance)
    ball.last_toucher = ball.released_by = player.name
    ball.hands_release = None
    ball.receiver, ball.last_pass_team = None, player.team
    _select_aerial(ball, players, player, None, origin)
    # hors-jeu au départ, comme une passe (ticket v2-collectif/23) : sifflé si l'un d'eux touche ensuite le ballon
    flagged = offside_at_pass(player.team, ball.position,
                              [p for p in players if p.team == player.team and p.name != player.name],
                              [p for p in players if p.team != player.team])
    if flagged:
        ball.offside_watch = set(flagged)


def _aerial_foul(ball: BallState, contact: AerialChallenge, players: list[PlayerState], now_s: float,
                 fouls: list[FoulEvent] | None, challenges: list[AerialChallengeRecord] | None) -> bool:
    """Faute du duel aérien (ticket v2-realisme/15b2, report fusion-sur-main/04b2) : tirée pour le fautif possible de
    la situation ; sifflée tout de suite au lieu de la victime (ballon libre : pas d'avantage, comme le duel d'épaule
    du 11c ; un avantage en cours est acquis). Gravité propre au duel aérien. Rend vrai si la faute est sifflée."""
    probability = aerial_foul_chance(contact)
    foul = DUEL.random() < probability
    fouler, victim = contact.fouler, contact.victim
    severity = foul_severity(AERIAL_RECKLESS_SHARE, AERIAL_EXCESSIVE_SHARE) if foul else ""
    if challenges is not None:
        challenges.append(AerialChallengeRecord(
            minute=now_s / 60.0, situation=contact.situation, fouler=fouler.name, victim=victim.name, team=fouler.team,
            probability=probability, foul=foul, severity=severity, x=victim.position.x, y=victim.position.y))
    if foul:
        event = FoulEvent(now_s / 60.0, fouler.team, fouler.name, victim.name, victim.position.x, victim.position.y,
                          severity, "coup franc")
        _settle_advantage(ball, fouls)
        _whistle(ball, event, players, now_s, fouls)
    return foul


def _cannot_contest(player: PlayerState, ball: BallState, now_s: float) -> bool:
    """Adversaire qui ne peut pas disputer le ballon aérien (ticket v2-realisme/15b1), pour les mêmes raisons qu'il ne
    le toucherait pas : passeur du ballon, écarté de l'action, contrôle raté, déséquilibré, signalé hors-jeu à la passe
    (il ne joue pas ce ballon)."""
    return (player.name == ball.released_by or player.name in ball.offside_watch
            or now_s < portee.can_touch_from_s(player, ball))


def _land(ball: BallState, duel: AerialDuelResult, z: float, now_s: float) -> None:
    """Après un duel aérien (ticket v2-realisme/15b1) : le perdant, et tout joueur qui a sauté (ballon au-dessus de sa
    taille), ne peut pas agir pendant `LANDING_S` (porteur : sa décision est repoussée d'autant). Le contact perdu du
    perdant du contact (Strength, à égalité les deux ; 12c, Balance) est appliqué avant le geste (ticket L55b)."""
    until = now_s + LANDING_S
    for p in (duel.winner, duel.loser):
        if p is duel.loser or jumped(p, z):
            if ball.holder == p.name:
                ball.next_decision_s = max(ball.next_decision_s, until)
            else:
                ball.unsettled_until_s[p.name] = max(ball.unsettled_until_s.get(p.name, 0.0), until)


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


def _reaches_after(rival: PlayerState, start: Vec2, end: Vec2, dt: float, z0: float, vz0: float, contact_s: float,
                   ground_s: float | None, ball: BallState) -> bool:
    """L'adversaire `rival` atteint-il le ballon en vol à son propre instant (ticket fusion-sur-main/04b3, réserve A2
    de l'expert au 04b1) : entre le contact du premier atteint (`contact_s`) et la fin du pas, tant que le ballon est
    à `DUEL_RADIUS_M` ou moins de lui (mouvement relatif, comme `_contacts`), le bas du ballon passe-t-il sous son
    plafond (`_effective_ceiling`, tête en saut avec son timing, ticket L55c) ? Même calcul d'instant que le premier atteint
    (`_reach_instant`), sans constante nouvelle. Un défenseur plus petit collé à un grand qui touche le premier un
    ballon qui descend le dispute ainsi un rien plus bas, au lieu de rester dessous."""
    near = _contacts(start, end, dt, [rival], None, DUEL_RADIUS_M)
    if not near:
        return False
    t_in = max(contact_s, near[0][0] * dt)
    t_out = _exit_share(start, end, dt, rival, DUEL_RADIUS_M) * dt
    if t_in > t_out:
        return False
    _draw_timing(ball, rival, hauteur.step_height(z0, vz0, t_in).z)
    return _reach_instant(z0, vz0, _effective_ceiling(rival, ball), t_in, t_out, ground_s) is not None


def _draw_timing(ball: BallState, player: PlayerState, z: float | None = None) -> None:
    """Tire l'écart de timing du saut de `player` sur ce vol du ballon (ticket v2-realisme/L55c), une seule fois (flux
    DUEL), si le bas du ballon à `z` dépasse sa portée debout (`z` absent : il saute de toute façon). Pas pour un
    gardien dans sa surface (mains)."""
    if player.name in ball.jump_timing or portee.uses_hands(player):
        return
    if z is None or z > portee.standing_ceiling_m(player):
        ball.jump_timing[player.name] = DUEL.gauss(0.0, portee.timing_sigma_s(player))


def _effective_ceiling(player: PlayerState, ball: BallState) -> float:
    """Plafond de `player` avec le timing de son saut sur ce vol (lecture seule ; pas encore tiré : aucun écart)."""
    return portee.effective_ceiling_m(player, ball.jump_timing.get(player.name, 0.0))


def _jump_ceiling(player: PlayerState, ball: BallState, in_first_flight: bool) -> float:
    """Plafond de contact (`_contact_ceiling`) avec le timing de son saut (ticket v2-realisme/L55c)."""
    return min(_contact_ceiling(player, ball, in_first_flight), _effective_ceiling(player, ball))


def _reach_window(start: Vec2, end: Vec2, dt: float, player: PlayerState, radius: float) -> tuple[float, float] | None:
    """Instants (s, depuis le début du pas) où le ballon entre dans le rayon `radius` du joueur et en sort, mouvement
    relatif prolongé au-delà du pas (ticket v2-realisme/L55c) : la réponse ne dépend pas de la fin du pas. `None` s'il
    n'y entre pas."""
    r0 = start - (player.position - player.velocity * dt)
    seg = (end - player.position) - r0
    a = seg.x * seg.x + seg.y * seg.y
    c = r0.x * r0.x + r0.y * r0.y - radius * radius
    if a < 1e-12:
        return (0.0, math.inf) if c < 0.0 else None
    half_b = r0.x * seg.x + r0.y * seg.y
    disc = half_b * half_b - a * c
    if disc < 0.0:
        return None
    t_out = (-half_b + math.sqrt(disc)) / a
    if t_out < 0.0:
        return None
    return max(0.0, (-half_b - math.sqrt(disc)) / a) * dt, t_out * dt


def _opponent_instant(player: PlayerState, ball: BallState, players: list[PlayerState], start: Vec2, end: Vec2, dt: float,
                      z0: float, vz0: float, now_s: float) -> float:
    """Premier instant où un adversaire de `player` peut jouer ou disputer le ballon en vol (ticket v2-realisme/L55c,
    DEC-248) : à sa portée (rayon de contact, ou `DUEL_RADIUS_M` pour qui ne joue pas à la main) et sous son plafond
    ordinaire, gardien compris (mains dans sa surface ; hors d'elle, joueur de champ, ticket L56b). Son timing à
    lui n'est pas connu d'avance. Infini si personne."""
    first = math.inf
    for p in players:
        if p.team == player.team or _cannot_contest(p, ball, now_s):
            continue
        radius = _reach_radius(p, ball) if portee.uses_hands(p) else max(_reach_radius(p, ball), DUEL_RADIUS_M)
        window = _reach_window(start, end, dt, p, radius)
        if window is None:
            continue
        t = portee.first_reachable_s(z0, vz0, portee.player_ceiling_m(p), *window)
        if t is not None:
            first = min(first, t)
    return first


def _head_instant(player: PlayerState, ceiling: float, first_s: float, ball: BallState, players: list[PlayerState],
                  start: Vec2, end: Vec2, dt: float, z0: float, vz0: float, now_s: float) -> float:
    """Instant où `player` prend le ballon qu'il atteint dès `first_s`, son plafond étant `ceiling` (ticket
    v2-realisme/L55c, DEC-248) : de la tête, il laisse descendre le ballon jusqu'à son front (`tete.NECK_MARGIN_M` sous
    son plafond, jamais sous l'épaule), sauf si un adversaire peut le jouer avant ou s'il sort de sa portée. Ballon qui
    monte, contact plus bas que la tête, gardien dans sa surface : dès qu'il l'atteint. Peut tomber après la fin du pas."""
    z, vz = hauteur.height_at(z0, vz0, first_s)
    shoulder = portee.SHOULDER_SHARE * portee.player_height_m(player)
    front = max(ceiling - NECK_MARGIN_M, shoulder + 1e-6)  # un rien au-dessus : à l'épaule, c'est déjà la poitrine
    if portee.uses_hands(player) or vz > 0.0 or z <= front:
        return first_s
    window = _reach_window(start, end, dt, player, _reach_radius(player, ball))
    limits = [_opponent_instant(player, ball, players, start, end, dt, z0, vz0, now_s)]
    if window is not None:
        limits.append(window[1])
    front_s = portee.first_reachable_s(z0, vz0, front, first_s, math.inf)
    if front_s is not None:
        limits.append(front_s)
    return max(first_s, min(limits))


def _chest_instant(player: PlayerState, ball: BallState, start: Vec2, end: Vec2, dt: float, z0: float, vz0: float,
                   contact_s: float) -> float | None:
    """Instant (s, depuis le début du pas, au-delà du pas compris) où le bas du ballon touché de la tête à `contact_s`
    passe sous la poitrine de `player` s'il le laisse descendre, `None` s'il sort de sa portée avant (ticket
    v2-realisme/L57a, dette D-78) : on ne laisse descendre qu'un ballon sous lequel on reste."""
    window = _reach_window(start, end, dt, player, _reach_radius(player, ball))
    if window is None or contact_s > window[1]:
        return None
    return portee.first_reachable_s(z0, vz0, portee.player_body_ceiling_m(player), contact_s, window[1])


def _contact_ceiling(player: PlayerState, ball: BallState, in_first_flight: bool) -> float:
    """Plafond de contact de `player` sur le ballon en vol (ticket v2-hauteur-ballon/03a) : sa tête en saut (mains du
    gardien dans sa surface, 03b), sauf pour le receveur visé sur le premier vol de la passe, qui laisse descendre le
    ballon jusqu'à sa poitrine (`portee.player_body_ceiling_m`) : personne ne le lui conteste encore (ticket
    v2-realisme/15a1, option A du propriétaire du 27/11/2026 ; le ballon disputé reprend la tête au 15a2). Centre de
    coup de pied arrêté dans la surface (`ball.set_piece_cross`, corner ou coup franc, option 2 du propriétaire du
    28/11/2026, réserve A1 de l'expert) : le receveur garde sa tête. Après le premier contact au sol, plafond ordinaire."""
    if in_first_flight and player.name == ball.receiver and not ball.head_for_receiver:
        return portee.player_body_ceiling_m(player)
    if player.name in ball.let_drop:  # il laisse descendre le ballon jusqu'à sa poitrine (ticket v2-realisme/43i)
        return portee.player_body_ceiling_m(player)
    return portee.player_ceiling_m(player)


def _reach_radius(player: PlayerState, ball: BallState) -> float:
    """Rayon de contact de `player` avec le ballon en jeu (même règle que `_ball_contacts`)."""
    return portee.reach_radius_m(player, ball)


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
    if ball.hands_release is not None:  # relance lâchée des mains (ticket v2-collectif/15e2b, R1, Loi 12)
        team, point = ball.hands_release
        if start.distance_to(point) < HANDS_RELEASE_PROTECTED_M:
            players = [p for p in players if p.team == team]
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
    memory: PerceptionMemory | None = None,
) -> PlayerState:
    """Un tick d'un joueur : son cerveau (`cerveau.think` : perception, interprétation, décision) donne son
    intention, puis l'exécution le déplace vers la cible, à l'intensité voulue (ADR 0001). `runs` : espaces visés
    par les coéquipiers du porteur (Off the Ball) ; `intentions` : si fourni, reçoit l'intention du joueur ; `bloc` :
    bloc de référence de chaque équipe (ticket v2-collectif/04), où il se replace et d'où partent ses appels ;
    `defense` : rôles défensifs de l'équipe sans ballon (ticket v2-collectif/07)."""
    perceived = situations.perceived(player, minute * 60.0) if situations is not None else None
    previous = intentions.get(player.name) if intentions is not None else None  # réaction à la perte (ticket 10)
    intention = think(player, ball, players or [], minute, runs, perceived, bloc, defense, transition, previous, scanning)
    beaten = ball.beaten.get(player.name)
    if beaten is not None and minute * 60.0 < beaten[0]:  # battu (ticket 04r) : il garde sa course, sans nouvelle cible
        speed = player.velocity.length()
        intention = replace(intention, target=player.position + beaten[1] * BEATEN_RUN_M,
                            intensity=max(BEATEN_LEAN_INTENSITY, speed / max_speed_mps(effective_rating(player, "Pace"))),
                            target_velocity=Vec2(0.0, 0.0))
    if minute * 60.0 < ball.down_until_s.get(player.name, 0.0):  # au sol après un glissé raté (04j) : il freine
        intention = replace(intention, target=player.position, intensity=1.0, target_velocity=Vec2(0.0, 0.0))
    if intentions is not None:
        intentions[player.name] = intention
    # Temps de jeu (`played_minute`) transmis à `step`, qui ne le lit plus depuis la réserve d'énergie (ticket
    # v2-realisme/12e) ; ponytail: paramètre gardé pour ses appelants, à retirer au premier ticket qui touche `step`.
    # Cap (tickets v2-realisme/07a et 07c) : il regarde le ballon ; receveur visé d'une passe en vol, il s'ouvre vers le
    # but adverse en gardant le ballon devant lui (`reception.open_facing`), le temps que sa rotation le permet.
    look_at = ball.position
    posture = None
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
        # pris dans le dos (ticket v2-realisme/L20a1) : un adversaire perçu peut être au contact dans son dos à l'arrivée
        # du ballon : il ne s'ouvre pas, il regarde le ballon. Lu au départ de la passe et à chacun de ses tours de tête
        # (08c) ; entre deux tours, la même loi relue sur ce qu'il perçoit (adversaire senti à 2 m compris,
        # `perceived_opponents`) ne peut que le fermer (sens unique, réserve A2 de l'expert acceptée par le propriétaire le
        # 20/12/2026) ; le délai de réaction du défenseur court depuis le départ de la passe
        pinned = ball.receiver_pinned
        now_s = minute * 60.0
        fresh = pinned is None or pinned[0] != player.name
        if fresh or scanning or not pinned[2]:
            since = now_s if fresh else pinned[1]
            rivals = [p for p in (players or []) if p.team != player.team]
            point = receiving_point(player, ball)
            seen = memory.perceived_opponents(player, rivals, now_s) if memory is not None else rivals
            flight = flight_time_s(ball.position, ball.velocity, point, ball.z > 0.0)
            pinned = ball.receiver_pinned = (player.name, since, pinned_from_behind(
                player, point, seen, flight, TACKLE_RADIUS_M, reacted_s=now_s - since))
        if pinned[2]:
            look_at = ball.position
    else:  # défenseur de la dernière ligne de trois-quarts, ballon et attaquant surveillé (ticket v2-realisme/L53b)
        posture = defender_facing(player, intention, ball, players or [], memory, minute * 60.0)
    # évitement des coéquipiers (ticket v2-realisme/11f) : cible infléchie ou intensité réduite, côté tenu 0,2 s ; le
    # receveur visé, le gardien qui va au ballon et le désigné sur ballon libre ont la priorité, comme le porteur
    # (réserve A1). Le gardien garde toujours le rôle « gardien » (`cerveau._keeper`) : sa sortie ou sa prise de balle se
    # lit à son action, celle que `decide` donne au ballon libre et au receveur (rejet A1 du passage 2 de l'expert).
    # Le gardien qui va au ballon passe avant le désigné de champ sur ballon libre (« ballon du gardien »), lu dans les
    # intentions du pas (ou du précédent pour un gardien pas encore joué).
    if player.poste == "GK":
        priority = intention.action in KEEPER_TO_BALL_ACTIONS
    else:
        # gardien sorti cherché seulement pour le désigné sur ballon libre, le seul qui le lit (ticket acceleration-v2/01b :
        # la recherche, sans effet de bord, parcourait les 22 joueurs pour chaque joueur de champ à chaque pas) ; ballon
        # aérien : le premier retenu de son équipe a la priorité, comme le receveur (ticket v2-realisme/15a2)
        aerial = ball.aerial_attackers.get(player.name)
        first_aerial = intention.role == BALLON_AERIEN and aerial is not None and aerial.rank == 0
        priority = intention.role == RECEVEUR or first_aerial or (
            intention.role == BALLON_LIBRE
            and not (intentions is not None and any(
                p.poste == "GK" and p.team == player.team and p.name in intentions
                and intentions[p.name].action in KEEPER_TO_BALL_ACTIONS for p in players or []))
            and nearest_field_player(player, ball, players or [player]))
    avoid = avoid_teammates(player, intention.target, intention.intensity, players or [], ball.holder, minute * 60.0,
                            player.avoid_side, player.avoid_side_until_s, intention.target_velocity, priority)
    moved = step(player, dt, avoid.target, minute if played_minute is None else played_minute, avoid.intensity,
                 avoid.target_velocity, look_at=look_at, turning=turning, posture=posture,
                 reaction_s=intention.reaction_s)
    # `step` rend un nouvel état : ses deux champs d'évitement sont posés en place, sans `dataclasses.replace` (copie
    # complète des champs, ticket acceleration-v2/01a) ; copie gardée si un appelant lui substitue une fonction qui rend
    # l'état reçu
    if moved is player:
        return replace(moved, avoid_side=avoid.side, avoid_side_until_s=avoid.side_until_s)
    moved.avoid_side = avoid.side
    moved.avoid_side_until_s = avoid.side_until_s
    return moved


def _record_box_attack(attackers: dict[str, BoxAttacker], minute: float, last: dict[str, tuple[str, ...]],
                       records: list[BoxAttackRecord]) -> None:
    """Trace les changements d'attaquants de surface désignés de chaque équipe (ticket v2-realisme/31b1)."""
    for team in ("home", "away"):
        names = tuple(n for n, _ in sorted(((n, a) for n, a in attackers.items() if a.team == team),
                                           key=lambda e: e[1].rank))
        if names == last.get(team, ()):
            continue
        last[team] = names
        records.append(BoxAttackRecord(minute, team, names))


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
    duration_minutes: float = MATCH_MINUTES,
    tick_seconds: float = TICK_SECONDS,
    record_every: int = 10,
    observer: Callable[[float, list[PlayerState], BallState, str | None], None] | None = None,
    on_start: Callable[[MatchTrace], None] | None = None,
) -> MatchTrace:
    """Simule un match de bout en bout (Phase 1 : déplacement seul, pas encore de score) et
    retourne sa trace complète (voir `trace.py`). `record_every` : un tick sur N est conservé dans
    la trace (sous-échantillonnage du rendu, le calcul physique tourne à `tick_seconds` quoi qu'il
    arrive). `duration_minutes` : temps joué des deux périodes, en minutes réelles, hors attentes sautées par l'écran
    (`horloge`) ; le chrono affiché va toujours de 0 à 90. `observer` : appelé à chaque tick avec (instant en s, joueurs, ballon, équipe qui vient de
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
    settle_kickoff(ball.restart, players)

    trace = MatchTrace(home=home_club.name, away=away_club.name, tick_seconds=tick_seconds * record_every)
    # consignes d'équipe (ticket v2-realisme/13a) : lues et tracées, sans effet sur le jeu
    trace.instructions = {"home": team_instructions(home_club.name), "away": team_instructions(away_club.name)}
    # style calculé de chaque titulaire à son poste (chantier v2-styles-joueurs, ticket 01), qui donne son rôle (02)
    trace.player_styles = {p.name: player_style(p, p.poste).style for p in home_lineup.players + away_lineup.players}
    ball.log = EventLog(trace.events)  # journal des événements (ticket v2-realisme/19b)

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
    # Temps additionnel (ticket v2-coach-et-gestion-de-match/03) : annoncé à la fin du temps réglementaire de chaque
    # période, puis la période se termine à la fin annoncée, sauf coup de pied arrêté déjà accordé (voir `LateSetPiece.whistle`).
    period, period_start_tick, added = 1, 0, None
    clock = MatchClock(duration_minutes * 30.0)
    last_situation: dict[str, str] = {}  # dernière situation tracée par équipe
    last_presser: dict[str, str] = {}  # dernier presseur tracé par équipe (ticket v2-realisme/10a)
    last_box: dict[str, tuple[str, ...]] = {}  # derniers attaquants de surface tracés par équipe (ticket 31b1)
    last_exit: dict[str, tuple[str, bool, bool, bool]] = {}  # dernier état tracé de chaque central (ticket v2-realisme/10b)
    last_depth: dict[str, str] = {}  # dernier couvreur de la profondeur tracé, par équipe (ticket v2-realisme/10c)
    late = LateSetPiece()
    last_aerial = [0]  # dernière sélection sur ballon aérien tracée (ticket v2-realisme/15a2)
    i = 0
    while True:
        minute = i * tick_seconds / 60.0
        if added is None and clock.reached():
            start_min = period_start_tick * tick_seconds / 60.0
            added = added_minutes(period, sum(1 for g in trace.goals if g.minute >= start_min),
                                  sum(1 for f in trace.fouls if f.outcome == PENALTY and f.minute >= start_min),
                                  f"{home_club.name}|{away_club.name}",
                                  fouls=sum(1 for f in trace.fouls if f.minute >= start_min),
                                  restarts=sum(1 for r in trace.restarts if r.minute >= start_min))
            trace.added_minutes.append(added)
            late = LateSetPiece()
        time_up = added is not None and clock.reached(added)
        if time_up and late.hard_stop_s == float("inf"):
            late.hard_stop_s = i * tick_seconds + HARD_STOP_S
        if time_up and late.whistle(ball, players, i * tick_seconds):
            chances.close_all(minute)
            if period == 2:
                break
            period, period_start_tick, added, clock = 2, i, None, MatchClock(duration_minutes * 30.0)
            late = LateSetPiece()
        if i == period_start_tick and period == 2:
            # Mi-temps (ticket v2-coach-et-gestion-de-match/07) : l'action en cours s'arrête (passe ou tir en vol,
            # hors-jeu signalé, remise en attente), chacun reprend sa place de départ et l'autre équipe engage.
            # Même sens de jeu qu'en 1re période : l'écran retourne la scène (terrain symétrique, rien n'y dépend du
            # côté). Le replacement est immédiat : la pause n'est pas jouée, l'écran la cache derrière un bandeau.
            for p in players:
                p.position, p.velocity = p.home_target, Vec2(0.0, 0.0)
            ball = BallState(position=Vec2(PITCH_LENGTH_M / 2.0, PITCH_WIDTH_M / 2.0), velocity=Vec2(0.0, 0.0))
            ball.log = EventLog(trace.events)  # le journal continue en 2e période (ticket v2-realisme/19b)
            ball.restart = kickoff("away" if first == "home" else "home", players, i * tick_seconds, dead_s=0.0)
            settle_kickoff(ball.restart, players)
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
        rendez_vous.update(ball, players, i * tick_seconds, memory)  # avant la défense, qui vise le même point (format-court/03a)
        defense.update(players, ball, bloc, i * tick_seconds, situations.current, memory)  # contre-pressing (ticket 10)
        _record_pressers(defense, players, minute, last_presser, trace.pressers)
        _record_line_exits(defense, players, minute, last_exit, trace.line_exits)
        for team in ("home", "away"):  # couverture de la profondeur (ticket v2-realisme/10c), lecture seule
            cover = bloc.depth_cover.get(team, "")
            if last_depth.get(team, "") != cover:
                last_depth[team] = cover
                trace.depth_covers.append(DepthCoverRecord(minute, team, cover))
        # attaque de la surface : désignés de chaque équipe quand un coéquipier peut centrer (ticket v2-realisme/31b1)
        ball.box_attack = select_box_attackers(ball, players, i * tick_seconds)
        _record_box_attack(ball.box_attack, minute, last_box, trace.box_attacks)
        ball.box_guard = select_box_guard(ball, players, i * tick_seconds)  # garde derrière le ballon (ticket 31e)
        ball.chasers = designate_chasers(ball, players)  # chasseur du ballon libre, stable (ticket v2-realisme/11l)
        played = (clock.shown_s + (period - 1) * SHOWN_HALF_S) / 60.0  # minute affichée
        players = [_step_player(p, ball, tick_seconds, minute, players, runs, intentions, situations, bloc, defense,
                                transition, played_minute=played, scanning=p.name in scanning, memory=memory)
                   for p in players]
        for loser in _resolve_player_collisions(players):  # contact perdu : Balance (ticket v2-realisme/12c)
            _unsettle(loser, ball, i * tick_seconds)
        _shoulder_duels(players, ball, i * tick_seconds, trace.fouls)  # duel d'épaule à la course (11c)
        scanning = scans.update(players, ball.holder, i * tick_seconds, tick_seconds, trace.scans)  # tours de tête (08c)
        memory.update(players, i * tick_seconds, scanning)
        scoring_team = _step_ball(ball, tick_seconds, players, i * tick_seconds, trace.decisions, trace.offsides,
                                  transition.mode, trace.restarts, trace.fouls,
                                  trace.shots, trace.receptions, memory, trace.aerial_duels,
                                  trace.aerial_challenges, trace.headers, runs=runs)
        _record_aerial(ball, i * tick_seconds / 60.0, last_aerial, trace.aerial)  # ticket v2-realisme/15a2
        for p in players:  # il n'a plus le ballon : plus en main (ticket v2-attributs-restants/03c2)
            if p.in_hands and ball.holder != p.name:
                p.in_hands = False
            if p.off_balance and i * tick_seconds >= p.off_balance_until_s:  # stable à nouveau (06)
                p.off_balance = 0.0
        if scoring_team is not None:
            # dernier toucheur (l'engagement n'y touche pas), ou tireur d'un tir cadré contré (ticket v2-realisme/L205)
            scorer = next((p for p in players if p.name == (ball.goal_by or ball.last_toucher)), None)
            trace.record_goal(scoring_team, minute, scorer.name if scorer is not None else None,
                              scorer is not None and scorer.team != scoring_team, ball.last_toucher)
            ball.goal_by = None
        chances.update(minute, ball, players, trace.shots, lambda p: _danger_origin(ball, p))
        if observer is not None:
            observer(i * tick_seconds, players, ball, scoring_team)

        # écart du ballon tenu à son porteur (lot v2-realisme/L17) : l'écran le dessine devant le joueur affiché
        carrier = next((p for p in players if p.name == ball.holder), None) if ball.holder is not None else None
        trace.record_ball(minute, ball.position, ball.mode, ball.holder,  # piste fine du ballon (v2-correctifs-ecran/04a)
                          dead=ball.restart is not None, z=ball.z,  # ballon mort, pour les coupures de l'écran (04b)
                          lead=ball.position - carrier.position if carrier is not None else None)
        if i % record_every == 0:
            trace.record(
                minute,
                [PlayerSnapshot(name=p.name, team=p.team, poste=p.poste, position=p.position,
                                intention=intentions.get(p.name), role=p.role, energy=p.condition.energy,
                                facing=p.facing)
                 for p in players],
                BallSnapshot(position=ball.position, holder=ball.holder, mode=ball.mode, dead=ball.restart is not None,
                             z=ball.z),
                clock=clock.shown_s,
            )
        clock.advance(tick_seconds, ball.restart is not None, scoring_team is not None)
        i += 1

    return trace
