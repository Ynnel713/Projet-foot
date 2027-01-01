"""Décision du porteur (Phase 5, ticket v2-cerveau-joueurs/01 ; refondue au ticket v2-collectif/33). Deux étages :
- valeur FACTUELLE de chaque option (tirer, passer à chaque coéquipier envisagé, conduire dans cinq directions),
  calculée avec les vraies capacités du porteur dans une monnaie commune, le danger attendu (`danger.py`) ;
- PERCEPTION : le porteur prend l'option qu'il croit la meilleure. Sa perception des valeurs est brouillée par
  Decisions (ampleur de l'erreur), Composure (sous pression seulement) et Anticipation (part du déplacement des
  défenseurs qu'il prolonge) ; Vision filtre les coéquipiers envisagés. Exécution dans la valeur, mental dans la
  perception, sans double comptage (docs/CARTE_ATTRIBUTS_V2.md).
Seul le CHOIX est décidé ici : la réussite du tir, de la passe ou du duel reste résolue par
`shooting.py`/`possession.py`/`duel.py`."""

from __future__ import annotations

import math
from dataclasses import dataclass, field, replace

from v2engine.attributes import success_probability
from v2engine.condition import effective_rating
from v2engine.contextes import (GOUT_DU_RISQUE, IDEE_DE_PREMIERE, LECTURE_DU_PRESSING, TIMING_DE_LA_PROFONDEUR,
                                contextual_rating)
from v2engine.danger import danger, loss_cost
from v2engine.entente import read_probability, understanding_note
from v2engine.duel import hook_point, hook_probability, take_on_defender, take_on_point, take_on_probability
from v2engine import freinage, personnalite
from v2engine.flux import DECISION, DUEL, PERCEPTION
from ligue1sim.pitch_geometry import GOAL_WIDTH_M, PENALTY_AREA_WIDTH_M
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2, exit_point, in_penalty_area
from v2engine.movement import (PlayerState, accel_tau_s, max_speed_mps, reach_in_m, time_to_cover_s,
                               turn_rate_rad_s)
from v2engine.off_ball import OPEN_LANE_PROBABILITY
from v2engine.offside import is_clearly_offside, pass_margin_m, perceived_defence_line, progress
from v2engine.possession import (BACKHEEL_MAX_M, BALL_STOPPED_MPS, IDEAL_ARRIVAL_MPS, LONG_PASS_M, MAX_PASS_MPS,
                                  control_probability, header_clearance_reach, header_spread,
                                  keeper_kick_reach_m, max_pass_reach_m, pass_accuracy_probability,
                                  pass_success_probability, pass_travel_s,
                                  PRESSURE_RADIUS_M, pressure, reception_delay_s)
from v2engine.shooting import SHOOTING_RANGE_M, shot_outcome_shares
from v2engine.tete import header_max_speed_mps

# Constantes produit validées par le propriétaire (24/10/2026).
DECISION_INTERVAL_S = 0.5  # le porteur réévalue ses options deux fois par seconde
# Vitesse balle au pied (ticket v2-realisme/04d, constantes proposées le 08/11/2026, validées d'office ; chiffres réels :
# non trouvés, ordres de grandeur) : part de la vitesse max (Pace reste la vitesse max). Sans adversaire à 5 m : 0,85 à
# Dribbling 55 (valeur d'avant), 0,90 à 99, 0,80 à 11 (courbe commune des attributs) ; au contact, jusqu'à
# `CONTACT_SLOWDOWN` de cette part en moins, au prorata de la gêne. Une seule fonction, `dribble_speed_factor`, sert à
# l'évaluation de l'espace atteint (`free_point`) et au déplacement du porteur (`cerveau`).
_CARRY_SPEED = (0.85, 0.05)  # baseline, amplitude (Dribbling)
CONTACT_SLOWDOWN = 0.15
# Decisions -> probabilité de prendre la meilleure option : 99 -> 95 %, 55 -> 70 %, 11 -> 45 %. Même FORME de courbe
# que le guide (quasi plate entre 45 et 55), mais centrée sur 70 % : un joueur moyen choisit bien la plupart du temps.
# Pas de poids par poste (`register_weights`) : bien choisir son action compte autant à tous les postes.
_BEST_CHOICE_BASELINE = 0.70
_BEST_CHOICE_AMPLITUDE = 0.25

# Monnaie commune (ticket v2-collectif/33, constantes validées le 03/11/2026 par délégation du propriétaire) : valeur
# d'une option = chance de garder le ballon x danger de l'endroit atteint - chance de le perdre x danger qu'y aurait
# l'adversaire. Les anciens poids de volume (tir 0,1, passe 0,25, conduite 0,04) ont disparu.
# Conduite : cinq directions (droit au but, diagonales, côtés ; le retrait passe par la passe), espace libre testé
# tous les 2 m jusqu'à 10 m : un point est libre si le porteur, balle au pied, y arrive au moins 0,3 s avant tout
# adversaire. Course d'un adversaire (corrigée le 04/11/2026 après la revue de l'expert, modèle à temps de réaction
# type Spearman 2018) : il garde son élan pendant `REACTION_S`, puis court droit au point à sa vitesse max, sans
# montée en vitesse ; jamais plus vite que sa vitesse max, et un défenseur lancé vers le point y arrive avant un
# défenseur arrêté. Chance de garder le ballon : courbe Dribbling 99 -> 95 %, 55 -> 83 %,
# 11 -> 71 % au contact ; sans adversaire à 5 m, seule une mauvaise touche le fait perdre, un dixième de ce risque
# (`FREE_TOUCH_SHARE`, ajouté le 04/11/2026 : sans lui, une conduite dans le vide perdait le ballon 17 fois sur 100).
# Ticket v2-realisme/04a : cette chance est celle d'une conduite de `DRIBBLE_REFERENCE_S` ; la même fonction sert à
# l'évaluation (`keep_ball_probability`) et à la résolution (`dribble_lost`, un tirage par intervalle de décision). La
# part perdue sous pression que la passe et le tir gardent (`PRESSURE_KEEP_SHARE`) n'en fait plus partie : la
# pression qui prend le ballon à un porteur est le tacle, qui reste tiré à part dans `match` (pas de double compte).
DRIBBLE_DIRECTIONS_DEG = (0.0, 45.0, -45.0, 90.0, -90.0)
DRIBBLE_STEP_M, DRIBBLE_REACH_M, DRIBBLE_MARGIN_S = 2.0, 10.0, 0.3
REACTION_S = 0.3
_KEEP_BALL = (0.83, 0.12)  # baseline, amplitude (Dribbling)
PRESSURE_KEEP_SHARE = 0.3  # part de la chance de garder perdue au contact d'un adversaire (passe ; plus la conduite, 04a) ; 0,5
# avant le `format-court/03b`, où elle se lisait au départ du ballon ; lue à son arrivée, au réel : ballon perdu dans les 5 s 23 points plus
# souvent avec un adversaire à 3 m ou moins qu'à 12 m et plus (`L27a`)
FREE_TOUCH_SHARE = 0.1
# Durée d'une conduite évaluée (ticket v2-realisme/04a, proposée le 08/11/2026, validée d'office) : la chance de garder
# le ballon vaut pour une conduite de cette durée ; la perte tirée à chaque intervalle s'en déduit :
# 1 - garde^(intervalle / durée). 1,5 s : la conduite évaluée va jusqu'à 10 m (`DRIBBLE_REACH_M`) à 85 % de la vitesse
# d'un joueur moyen (environ 7 m/s), soit 1,4 s ; au-delà de 10 m, le porteur réévalue (`DECISION_INTERVAL_S`).
DRIBBLE_REFERENCE_S = 1.5
# Se réorienter avant l'action (ticket v2-realisme/07e, constantes recommandées et validées par délégation du
# propriétaire, 13/11/2026 ; chiffres réels non trouvés). Une passe ou un tir dans une direction éloignée du cap
# (`PlayerState.facing`, 07a) part après la rotation qui manque : (angle - cône libre) / vitesse de rotation (Agility,
# 07f). Cône libre : ± 90° pour la passe (intérieur ou extérieur du pied jusqu'à son côté), ± 60° pour le tir (une
# frappe demande un corps plus face au but). Pendant la rotation, il garde le ballon sous la même loi de perte que la
# conduite (`keep_ball_probability` rapportée à la durée) : la décision l'applique à la valeur de l'option, l'exécution
# la tire avec le même délai (`match`). La conduite se réoriente au ticket 07b.
PASS_FREE_CONE_DEG = 90.0
SHOT_FREE_CONE_DEG = 60.0
# Sélection des frappes de loin (ticket v2-realisme/18m, valeur validée par le propriétaire le 21/11/2026). Hors de la
# surface, le porteur ne frappe que si la frappe vaut, à ses yeux, au moins `LONG_SHOT_MARGIN` de plus que la meilleure
# option pour continuer (même monnaie que `shot_value` et `option_value` : points de chance de but). Elle entre dans la
# règle de choix de `choose_action` : sur la valeur perçue (le choix reste brouillé par Decisions) et sur le meilleur
# choix factuel (`best`, `gap`), jugé avec la même règle ; la valeur des options (`evaluate_options`) et l'exécution
# (Long Shots) ne changent pas. Pas sur coup de pied arrêté (frappe directe). Premier essai à 0,03 (50 matchs appariés) :
# tirs hors surface de 12,86 à 7,04 par équipe, cible non atteinte (environ 4,1, Opta) ; 0,05 retenu par le propriétaire.
# Ramenée à 0 au ticket v2-realisme/05l (22/11/2026, recommandation retenue par délégation du propriétaire) : elle
# compensait une frappe de loin surévaluée (chance d'un tir propre environ deux fois la table cible). Gardien et visée
# recalés, 50 matchs appariés : 0,05 -> 0,55 tir hors surface par équipe, 0,02 -> 1,17, 0 -> 2,64 (repère environ 4,1),
# conversion hors surface 7,6 % (réel 4,2 %). Règle gardée (constante réglable).
LONG_SHOT_MARGIN = 0.0
# Talonnade (même ticket) : vers un coéquipier dans le dos (hors du cône de la passe) à `BACKHEEL_MAX_M` au plus, la
# passe part sans rotation, moins précise (`possession.BACKHEEL_ERROR_FACTOR`, Technique). Flair règle la chance qu'il
# y pense à cette décision (docs/CARTE_ATTRIBUTS_V2.md : tendance à tenter l'inattendu) ; la valeur de l'option tranche
# ensuite. Courbe commune : baseline, amplitude, min, max (99 -> 0,12, 55 -> 0,06, 11 -> 0,005). Fréquence visée : 1 à 4
# talonnades par match (ordre de grandeur, borne haute StatsBomb : 5,2 passes « Other » par match) ; premier essai à
# 0,30 / 0,15 / 0,01 : 7,9 par match sur 12 matchs, d'où ces valeurs (réglage du 13/11/2026, par délégation).
_BACKHEEL_IDEA = (0.06, 0.06, 0.005, 0.2)
# Jeu à une touche (ticket v2-collectif/31a, valeurs proposées et validées par le propriétaire le 13/11/2026) : à la
# réception d'une passe au sol qui lui est destinée, le receveur pense à jouer de première selon la moyenne de First
# Touch et Technique (linéaire ; proposé à 11 -> 8 %, 55 -> 22 %, 99 -> 40 %, niveau calé ensuite comme validé, x 1,75 :
# 5,2 % puis 9,1 % des passes décidées sur 6 matchs), et plus souvent sous pression (x 1,5 au contact :
# faute de temps pour contrôler ; la précision baisse, elle, par `possession.pass_error_sigmas`). Il décide alors tout de
# suite (Decisions, `choose_action`) ; si son choix est une passe sans rotation (07e), elle part de première, sinon il
# contrôle comme avant. Réel : 7,4 à 9,3 % des passes au pied du jeu courant partent au moment de la réception (calcul
# du 13/11/2026 sur les données ouvertes StatsBomb, 45 matchs : Ligue 1 et Premier League 2015-16, Bundesliga 2023-24 ;
# méthode StatsBomb, écart de 0,0 s entre la réception et la passe) : niveau à caler sur environ 9 %.
_ONE_TOUCH_IDEA_POINTS: tuple[tuple[float, float], ...] = ((11.0, 0.14), (55.0, 0.385), (99.0, 0.70))
ONE_TOUCH_PRESSURE_GAIN = 0.5
# Ballon perdu pendant la rotation qui précède la passe ou le tir (ticket v2-realisme/04b, constantes proposées le
# 08/11/2026, validées d'office ; chiffres réels : non trouvés, dette signalée au L151) : touche trop longue, il s'arrête
# devant le porteur à une distance tirée dans `LONG_TOUCH_M`, dans un angle de +/- `LONG_TOUCH_DEG` autour de sa direction.
# Personne ne reçoit le ballon d'office (ticket v2-realisme/L151, DEC-045 et DEC-050) : seul le tacle prend le ballon au
# contact ; la dépossession au plus proche (`DISPOSSESSION_RADIUS_M`, sans attribut) est retirée.
LONG_TOUCH_M = (1.5, 4.0)
LONG_TOUCH_DEG = 30.0
# Valeur future d'une passe (ticket v2-collectif/13, validé par le propriétaire le 01/11/2026) : part de la valeur qui
# vient de la meilleure passe suivante du receveur (réussite x danger atteint, ticket 33), le reste du danger au
# receveur. La suite vaut au moins la position atteinte (il garde le ballon) : sans
# meilleure suite, la passe garde sa valeur d'avant. Pas de suite en contre-attaque (décisions du 01/11/2026).
_FOLLOW_UP_SHARE = 0.4
# Espace devant le receveur (lot v2-realisme/L42b, ticket 30b ; constante proposée par Claude, validée par délégation du
# propriétaire le 08/12/2026 ; chiffre réel non trouvé). Diagnostic du L42a : une option évidente (coéquipier libre, mieux
# placé) est ignorée dans 42 % des cas parce que sa passe vaut moins que le choix fait, la valeur ne voyant que la case du
# receveur. Le danger atteint par une passe au sol compte aussi `SPACE_SHARE` du gain jusqu'au dernier point libre devant
# lui, vers le but (`free_point`, même règle que la conduite du porteur, 10 m au plus), dont les adversaires partent avec
# l'avance du trajet du ballon (`possession.pass_travel_s`) : il doit d'abord contrôler (d'où la moitié). Un receveur
# marqué n'a pas d'espace : rien ne change. Pas pour une passe en profondeur : son point visé est déjà dans l'espace.
# Seulement pour un receveur devant le porteur (plus avancé vers le but adverse) : l'espace devant un partenaire resté
# derrière faisait revenir la passe en retrait d'un milieu qui a le champ libre devant lui (constat du propriétaire du
# 04/11/2026, `test_midfielder_with_open_field_ahead_drives_rather_than_plays_back` : 0,7 -> 10,8 % à Decisions 95).
# Sans le trajet du ballon (première version), le receveur partait en même temps que les défenseurs : passes réussies
# - 0,7 point, pertes + 8 par match, sans gain significatif (expert, A3). Essai à 1,0 (avant la restriction « devant ») :
# pertes dans les 5 s + 1,4 point, passes réussies - 0,9 point : 0,5 gardé. Mesure finale : `docs/INDICATEURS_V2.md` § 110.
SPACE_SHARE = 0.5
# Plan de passe (ticket v2-collectif/14, validé par le propriétaire le 02/11/2026) : la suite prévue par le passeur est
# transmise au receveur. À sa première décision, il l'adopte selon son Teamwork (même courbe que tenir le bloc,
# `defense._STAYS` : 99 -> 100 %, 55 -> 85 %, 11 -> 65 %), puis la tient si la passe reste jouable (réussite au moins
# `OPEN_LANE_PROBABILITY`) et que sa Vision la voit : sa valeur est alors majorée de `PLAN_BONUS`. Sinon il l'abandonne.
PLAN_BONUS = 0.3
_ADOPT_PLAN = (0.85, 0.2, 0.65, 1.0)  # baseline, amplitude, min, max
PLAN_HELD, PLAN_DROPPED, PLAN_UNSEEN, PLAN_REFUSED = "tenu", "abandonné", "non vu", "refusé"

# Troisième homme en construction (ticket v2-collectif/15b1, constantes validées par le propriétaire le 17/11/2026,
# constat avant le code : 8,3 troisièmes hommes par match, 9,6 % des passes courtes de construction, sans être cherchés).
# Sous pressing (`bloc.build_up_pressed`), le porteur lit la structure du pressing, une fois par décision (flux
# décision), avec la chance `reads_third_man_probability` (contexte « lecture du pressing ») : 11 -> 15 %, 55 -> 45 %,
# 99 -> 80 %. S'il la lit, la suite du receveur (ticket 13) vers un coéquipier libre DERRIÈRE la première ligne, quand
# le receveur est devant elle ou sur elle, vaut `1 + THIRD_MAN_BONUS` fois plus : le pressing cassé vaut plus que la
# position atteinte, encore basse dans son camp. Première ligne : le `FIRST_LINE_RANK`-ième adversaire de champ le plus
# proche de son but. Valeurs non trouvées (choix de modèle) ; repère réel : non trouvé.
_READS_THIRD_MAN = ((11.0, 0.15), (55.0, 0.45), (99.0, 0.80))  # (note du contexte, chance de lire)
FIRST_LINE_RANK = 3
THIRD_MAN_BONUS = 0.5

# Zone saturée (lot v2-collectif/L43a, constantes proposées par Claude, validées par délégation du propriétaire le
# 09/12/2026 : « Considère que je valide automatiquement toutes tes recommandations et les avis d'expert. Cherche un
# réalisme optimal »). Une option qui finit en zone saturée (`SATURATED_OPPONENTS` adversaires de champ ou plus à
# `bloc.FREE_M` du point atteint, définition du `L42b`) y fait reperdre le ballon plus souvent que ne le suppose la
# grille de danger, qui ne voit pas la foule. Diagnostic et vérifications de l'expert (100 matchs, PC, code 54ce4cc ;
# ballon perdu par l'équipe dans les 5 s, actions suivies d'un tir de l'équipe écartées) :
# - conduite ou geste : 32,6 % (point atteint en zone saturée) contre 27,9 %, + 4,7 ± 0,7 points ; la chance de garder
#   ne voit pas la foule au point atteint : `SATURATED_EXTRA_LOSS_CARRY` ;
# - passe au sol reçue : + 6,0 points en tout, mais la gêne du receveur, déjà dans la valeur (`PRESSURE_KEEP_SHARE`),
#   en explique davantage (+ 7,9) ; receveur sans adversaire à 5 m, où elle ne compte rien : + 3,1 ± 1,1 points
#   (14,6 contre 11,5 %) : `SATURATED_EXTRA_LOSS_PASS`, seulement pour ce receveur.
# Le surcroît est une perte en ce point, pondérée comme toute perte (`zone_penalty`). Passes en l'air, centres et tirs
# exclus (mesure sur les passes au sol ; leur valeur a sa loi). Chiffre réel : non trouvé (mesure du moteur).
SATURATED_OPPONENTS = 3
SATURATED_EXTRA_LOSS_CARRY = 0.05
SATURATED_EXTRA_LOSS_PASS = 0.03

# Relance longue (ticket v2-collectif/15a, validé par le propriétaire le 17/11/2026). Dans sa zone de construction
# (`bloc.builds_up` : gardien ou défenseur dans ses 35 m), le porteur envisage en plus une passe longue EN L'AIR vers
# chaque coéquipier haut (`LONG_BALL_POSTES`) situé à plus de `possession.LONG_PASS_M` et à portée de frappe
# (`possession.max_pass_reach_m`), même hors de la portée de sa Vision : c'est un schéma d'équipe connu, pas une passe à
# repérer. Personne ne la coupe en vol (vol aérien des remises) ; sa réussite suit `AERIAL_WON` et `AERIAL_MISSED` (plus bas).
# Perdue, elle l'est là où elle retombe. Decisions et Composure jouent par la perception, comme pour toute option.
# `LONG_BALL_WON`, centres seulement depuis le `format-court/03d` : part des retombées que le centreur pense voir gagnées par son
# coéquipier (estimation d'un joueur : le duel aérien n'existe pas encore, ticket v2-realisme/15b).
LONG_BALL_WON = 0.5
# `format-court/03d` : toute passe en l'air autre qu'un centre est gardée selon sa précision et la gêne du receveur à la retombée
# (`pressure_on_arrival`, au carré) : `AERIAL_WON` si elle est précise, `AERIAL_MISSED` sinon, receveur libre puis serré. Mesuré sur le
# moteur, ballon encore à l'équipe 3 s après la réception, comme une passe au sol ; valeurs choisies entre les ajustements de deux
# mesures, vérifiées sur le moteur livré (96 matchs, 7 071 ballons, jugé 83 %, obtenu 82 % ; `03d-loi.log`). `CHIP_KEPT` : un ballon piqué dans la course n'est gardé que dans cette part de ces cas (144 matchs, 248 ballons,
# `piques.py` : il file trop loin après sa chute). Partout sur le terrain, une passe lobée vers un partenaire vu, ou un ballon piqué,
# est pesé à `LOB_MIN_M` ou plus, face aux autres options, sans condition sur la passe au sol.
AERIAL_WON = (0.93, 0.55)
AERIAL_MISSED = (0.79, 0.33)
CHIP_KEPT = 0.5
LOB_MIN_M = 15.0
LONG_BALL_POSTES = frozenset({"BU", "ATT", "SA", "AG", "AD", "MOC"})
# Contre au départ d'une relance longue (ticket v2-collectif/15e2b, R2, constantes validées par le propriétaire le
# 03/12/2026) : un ballon frappé en l'air n'a pas encore pris de hauteur au premier mètre ; un adversaire à
# `LAUNCH_BLOCK_M` ou moins du porteur, à `LAUNCH_BLOCK_CONE_DEG` ou moins de l'axe de la frappe, le contre (taux mesuré
# dans le moteur, scène et 20 matchs : 83 à 92 %). Le porteur le voit : la réussite de cette relance est multipliée par
# (1 - `LAUNCH_BLOCK_PROBABILITY`). Pas pour un ballon lâché des mains (Loi 12, `match.HANDS_RELEASE_PROTECTED_M`) ni
# pour un centre. Fréquence réelle d'un dégagement contré : non trouvée.
LAUNCH_BLOCK_M = 2.0
LAUNCH_BLOCK_CONE_DEG = 30.0
LAUNCH_BLOCK_PROBABILITY = 0.9

# Centre (ticket v2-attributs-restants/01, constantes validées par le propriétaire le 23/11/2026) : le porteur dans les
# `CROSS_ZONE_DEPTH_M` derniers mètres, hors de la largeur de la surface (plus de `PENALTY_AREA_WIDTH_M` / 2 de l'axe),
# envisage un centre vers chaque coéquipier de champ dans la surface adverse (hors-jeu évident exclu) : passe en l'air
# (vol du ticket v2-hauteur-ballon/02a1), que personne ne coupe en vol, dont Crossing règle la précision et le dosage à la
# place de Passing (`possession.pass_accuracy_probability`, `dosage_quality`), avec la loi d'écart commune des passes
# (`possession.pass_error_sigmas`, lot v2-realisme/L38a) ; la retombée se joue au premier qui l'atteint (atteinte en hauteur,
# ticket v2-hauteur-ballon/03a) ; le porteur l'estime gagnée avec `LONG_BALL_WON`, jusqu'au duel
# aérien (`v2-realisme/15b`). Repères réels (cités de mémoire, à confirmer) : 20 à 25 % de centres réussis, 15 à 20
# centres par équipe et par match. Centres variés (tendu, en retrait) : ticket 11.
CROSS_ZONE_DEPTH_M = 35.0
# Coureurs qui arrivent (ticket v2-realisme/43g ; constantes proposées par Claude, validées par le propriétaire le
# 01/12/2026 ; chiffres réels non trouvés) : le centreur compte aussi comme cible un attaquant de surface désigné encore
# hors de la surface, au point où il recevra le centre (sa zone, ramenée à la ligne du hors-jeu s'il la respecte,
# `attaque_surface.reception_spots`), s'il peut l'atteindre en `CROSS_RUNNER_HORIZON_S` (un centre de 25 à 35 m vole
# environ 1,5 à 2,5 s), depuis sa vitesse vers ce point, avec la montée en vitesse du moteur (Pace, Acceleration ;
# `movement.distance_covered_m`, réserve A1 de l'expert : un coureur arrêté couvre environ 9 m en 2 s, lancé 17 m) et si le centreur lit sa course : Vision, courbe de la passe clé
# (`key_pass_spot_probability`, 99 -> 90 %, 55 -> 50 %, 11 -> 10 %), un tirage par coureur et par décision (flux DECISION).
# Le centre vise alors ce point, pas sa position du moment (`Action.spot`).
CROSS_RUNNER_HORIZON_S = 2.0
# Passe en profondeur (lot v2-collectif/L40a, ticket 32a ; constantes proposées par Claude, validées par le propriétaire
# le 08/12/2026 ; chiffres réels non trouvés). Un coéquipier en appel dans le dos (ticket 16, appel en arc 09i : seulement
# une fois qu'il plonge, l'appel a démarré) est aussi visé au point où il arrive derrière la ligne quand le ballon y
# arrive (sa course depuis sa vitesse, Pace et Acceleration, `movement.reach_in_m`), et non à ses pieds (`Action.spot`).
# Le passeur doit voir l'appel (Vision, courbe de la passe clé, un tirage par coureur et par décision, comme le centre
# vers un coureur lancé du 43g). Le point doit laisser `THROUGH_SPACE_M` avant la ligne de but et le gardien, et le
# coureur y arriver `THROUGH_RACE_MARGIN_S` avant le premier adversaire (`race_arrival_s` : avec la montée en vitesse,
# comme le coureur), tels que le passeur les perçoit.
# Timing : il juge la course et la ligne du hors-jeu sur la position du coureur d'il y a `through_read_lag_s` (contexte
# « timing de la passe en profondeur », Vision, Passing, Decisions ; 0,5 s à 11, 0,25 s à 55, 0,05 s à 99) : en retard,
# il croit en jeu un coureur déjà au-delà de la ligne, que l'arbitre siffle au départ du ballon (jugement sur les vraies
# positions, `offside.offside_at_pass`), ou vise un point que le coureur a déjà dépassé. Dosage dans la course : le
# ballon est frappé pour arriver à la vitesse du coureur plus `possession.IDEAL_ARRIVAL_MPS`, la même vitesse relative
# qu'une passe idéale à un joueur arrêté (règle physique, sans constante) ; à 6 m/s, comme une passe dans les pieds, un
# coureur lancé à 8 m/s le dépassait, et le ballon ne le rattrapait qu'au but. Précision et longueur : la loi d'écart de la passe (Passing, lot L38a) : trop courte, le défenseur la
# coupe ; trop longue, le gardien sort.
THROUGH_SPACE_M = 8.0
THROUGH_RACE_MARGIN_S = 0.3
THROUGH_SEARCH_M = 40.0  # constante de calcul : longueur de course explorée, au-delà le ballon ne le rattrape pas
THROUGH_READ_LAG_S = ((11.0, 0.5), (55.0, 0.25), (99.0, 0.05))
# Passe d'anticipation (lot v2-collectif/L40b ; constante proposée par Claude, validée par délégation du propriétaire le
# 08/12/2026 ; chiffre réel non trouvé) : seulement vers un coéquipier « près de la ligne », à `ANTICIPATION_LINE_M` ou
# moins de la ligne du hors-jeu qu'il perçoit. Premier essai sans cette limite (4 matchs de 30 min, PC) : 75 % des passes
# en profondeur étaient des anticipations, contre moins de la moitié visée. Seulement vers un joueur offensif
# (`LONG_BALL_POSTES` : attaquants, ailiers, meneur), qui joue sur la ligne (série de 100 matchs sans cette limite :
# 58 % d'anticipations, 21 passes en profondeur par match contre 9 avant le lot).
ANTICIPATION_LINE_M = 5.0


def in_cross_zone(position: Vec2, goal: Vec2) -> bool:
    """Le porteur peut-il centrer : dans les `CROSS_ZONE_DEPTH_M` derniers mètres avant la ligne du but `goal`, hors
    de la largeur de la surface ?"""
    return abs(goal.x - position.x) <= CROSS_ZONE_DEPTH_M and abs(position.y - PITCH_WIDTH_M / 2.0) > PENALTY_AREA_WIDTH_M / 2.0

# Vision (ticket v2-cerveau-joueurs/02, constantes validées par le propriétaire le 24/10/2026) : QUELS coéquipiers le
# porteur envisage. Portée 99 -> 50 m, 55 -> 30 m, 11 -> 10 m ; une passe qui fait gagner au moins
# `_KEY_PASS_GAIN_M` vers le but n'est repérée qu'avec la probabilité 99 -> 90 %, 55 -> 50 %, 11 -> 10 %. Le
# coéquipier le plus proche est toujours vu. Même courbe partagée que les autres attributs (`success_probability`),
# bornes en mètres pour la portée. Pas de poids par poste : bien voir le jeu compte à tous les postes.
_VISION_RANGE_M = (30.0, 20.0, 10.0, 50.0)  # baseline, amplitude, min, max
_KEY_PASS_GAIN_M = 15.0
_KEY_PASS_SPOT = (0.5, 0.4)  # baseline, amplitude
# Joueur libre repéré au-delà de la portée (lot v2-realisme/L42b, ticket 30b ; constante proposée par Claude, validée par
# délégation du propriétaire le 08/12/2026 ; chiffre réel non trouvé). Diagnostic du L42a : 35 % des options évidentes
# ignorées le sont hors de portée de Vision, et la tranche Vision 46 à 64 ne joue que 0,8 % de passes de plus de 30 m. Un
# coéquipier de champ libre (aucun adversaire à moins de `bloc.FREE_M`) au-delà de la portée, à portée de passe
# (`possession.max_pass_reach_m`), est repéré à cette décision avec la chance : 11 -> 5 %, 40 -> 7 %, 55 -> 18 %,
# 62 -> 25 %, 75 -> 41 %, 99 -> 50 % (courbe commune) ; repéré ainsi, il n'a pas de second tirage de passe clé.
_FREE_SPOT = (0.25, 0.25, 0.05, 0.5)  # baseline, amplitude, min, max

# Goût du risque (ticket v2-attributs-contextes/05, lot L14 ; constantes proposées le 07/12/2026, validées par
# délégation du propriétaire ; chiffres réels non trouvés). Options risquées à fort gain : contournement et crochet, tir
# hors de la surface (jeu courant et tir direct sur coup franc ; pas de la tête), passe qui fait gagner `_KEY_PASS_GAIN_M` vers le but (même seuil que
# la passe clé de la Vision ; centres exclus). Le porteur en perçoit la valeur majorée d'une part de la meilleure valeur
# réelle (la même échelle que son erreur de perception) : note du contexte « goût du risque » 99 -> + 0,15, 55 -> 0,
# 11 -> - 0,15, linéaire et bornée. Le joueur sans goût du risque joue simple ; la valeur réelle et le meilleur choix
# factuel ne changent pas.
NET_DOUBT, FREE_ONLY = 0.0, 1.0  # essais du 1.14, à retirer
RISK_APPETITE_SPAN = 0.15
RISK_APPETITE_NEUTRAL = 55.0
RISK_APPETITE_HALF_RANGE = 44.0
RISKY_GESTURES = frozenset({"take_on", "hook"})

# Transition défense-attaque (ticket v2-collectif/11, constantes validées par le propriétaire le 01/11/2026 ; part réelle
# des contre-attaques non trouvée). À la récupération, le porteur choisit entre contre-attaque et conservation. La
# contre-attaque est le bon choix si les adversaires de champ derrière le ballon ne dépassent pas de plus de
# `COUNTER_MAX_EXCESS` ses coéquipiers de champ devant lui.
# Decisions règle la probabilité de prendre le bon choix (même courbe que `choose_action`).
CONTRE_ATTAQUE, CONSERVATION = "contre-attaque", "conservation"
COUNTER_MAX_EXCESS = 2
# Dans la nouvelle monnaie (ticket 33), même sens : en contre-attaque, le gain de danger pèse plus et la perte moins ;
# en conservation, l'inverse. (gain, perte) ; le tir n'en dépend pas.
_TRANSITION_WEIGHTS = {None: (1.0, 1.0), CONTRE_ATTAQUE: (1.3, 0.7), CONSERVATION: (0.7, 1.3)}

# Perception (ticket 33). Decisions : écart-type de l'erreur sur chaque valeur perçue, en part de cette valeur, au plus de la
# meilleure (`format-court/03h` ; avant, en part de la meilleure pour toutes), linéaire entre les repères de `_ERROR_POINTS`,
# réglé le 04/11/2026 pour que le taux de meilleur choix suivi,
# en moyenne sur un match, suive la courbe validée (`best_choice_probability` : 95 / 70 / 45 %) ; non recalé au `format-court/03h` :
# 58 % suivis de 20 à 39, 67 de 40 à 79, 70 à 80 et plus, écart trop serré (D-153, à recaler au `03g`) ; mesuré par
# `scripts/measure_v2_meilleur_choix.py`. Composure : erreur multipliée par 1 + gêne x k, k 99 -> 0,2, 55 -> 0,6,
# 11 -> 1 (rien sans adversaire à moins de 5 m). Anticipation : part de l'élan des adversaires (pendant leur temps de
# réaction) qu'il prolonge en jugeant l'espace libre (99 -> 100 %, 55 -> 65 %, 11 -> 30 %).
_ERROR_POINTS = ((11.0, 1.1), (40.0, 0.42), (55.0, 0.36), (75.0, 0.26), (99.0, 0.08))  # (Decisions, part de la valeur jugée)
# Meilleur choix suivi : choix qui perd moins de 10 % de la valeur du meilleur (« erreur légère » du panneau) ; entre
# deux options presque équivalentes, prendre l'une ou l'autre n'est pas une erreur (validé le 04/11/2026).
BEST_CHOICE_TOLERANCE = 0.1

# Choix du geste de la tête (ticket v2-realisme/15c1, report fusion-sur-main/04c ; constantes validées par le
# propriétaire le 24/11/2026 ; aucune source trouvée, ordres de grandeur). Au contact de la tête, un joueur de champ juge
# ses options en une touche, sans tirage « pense-t-il à jouer de première » (en l'air, on ne peut pas attendre) : passe
# de la tête (de première, à `HEADER_PASS_RANGE_M` au plus), tir de la tête (à `HEADER_SHOT_RANGE_M` au plus du but),
# dégagement (dans sa moitié, droit devant, à la portée que donne le choc, ticket L57b ; direction : dette D-80 ; valeur :
# son équipe le récupère à l'arrivée avec `CLEARANCE_KEEP_SHARE` ; `CLEARANCE_DISTANCE_M` : au pied seulement), ou amorti
# (contrôle, comme avant) quand la meilleure option à ses yeux se joue au pied (conduite, passe après rotation, tir plus
# loin). Choix : Decisions et Vision, rôles existants. Exécution provisoire neutre : les notes du geste
# (`HEADER_NEUTRAL_ATTRIBUTES`) valent `HEADER_NEUTRAL_NOTE` dans l'évaluation et l'exécution des gestes de la tête,
# jusqu'aux tickets 15c2 à 15c4. Remise de la tête (ticket v2-realisme/L55a, DEC-229) : Passing n'est plus neutre, la
# remise la lit dans son contexte (Heading 0,7, Passing 0,3) et dans le dosage ; Technique reste neutre et ne règle plus
# la remise (précision du jeu de première retirée pour la tête) ; le dégagement lit Heading seul (ticket L57b) ; le tir
# (L56) garde ses notes neutres.
HEADER_PASS_RANGE_M = 20.0
HEADER_SHOT_RANGE_M = 16.0
CLEARANCE_DISTANCE_M = 30.0
CLEARANCE_KEEP_SHARE = 0.21
HEADER_NEUTRAL_ATTRIBUTES = ("Technique", "Crossing", "Finishing", "Long Shots")
HEADER_NEUTRAL_NOTE = 50
# Choix en deux temps (revue de l'expert, A4, 04/11/2026). 1) La direction de conduite : son erreur sur chaque
# direction est tirée une fois pendant sa possession et gardée (il se fait une idée de l'espace et s'y tient ; tirée
# toutes les 0,5 s, elle le faisait zigzaguer entre directions de valeur égale, 80 % des directions étant bloquées :
# 45 % des conduites consécutives changeaient de cap de 90° ou plus). 2) Conduire, passer à tel coéquipier ou tirer :
# une erreur par option, retirée à chaque décision ; la conduite y compte pour UNE option (sa direction retenue), et
# non cinq, qui lui donnaient cinq chances de paraître la meilleure.
_COMPOSURE_K = (0.6, -0.4)
_ANTICIPATION_SHARE = (0.65, 0.35)


@dataclass(frozen=True)
class Action:
    # "shot" | "pass" | "dribble" | "clearance" (dégagement de la tête, ticket v2-realisme/15c1) | "take_on"
    # (contournement, ticket v2-realisme/04g : `target` le défenseur, `point` le point visé derrière lui) | "hook"
    # (crochet, ticket v2-realisme/04h, lot L19 : `target` le défenseur, `point` le point visé de côté)
    kind: str
    value: float
    target: PlayerState | None = None  # coéquipier visé, pour une passe
    considered: int = 1  # options envisagées à cette décision (journal des décisions, ADR 0001)
    best: bool = True  # meilleure option prise (Decisions)
    follow: str | None = None  # suite prévue pour le receveur d'une passe, s'il en a une meilleure (ticket 14)
    plan: str | None = None  # sort du plan reçu : PLAN_HELD, _DROPPED, _UNSEEN ou _REFUSED (ticket 14)
    point: Vec2 | None = None  # cible de conduite, tenue jusqu'à la décision suivante (ticket 33)
    best_kind: str | None = None  # meilleur choix factuel de cette décision (ticket 33)
    gap: float = 0.0  # valeur réelle perdue par rapport au meilleur choix factuel, en part de celui-ci (ticket 33)
    rotation_s: float = 0.0  # rotation avant que la passe ou le tir parte (ticket v2-realisme/07e)
    backheel: bool = False  # passe en talonnade (ticket v2-realisme/07e)
    one_touch: bool = False  # passe jouée de première, sans contrôle (ticket v2-collectif/31a)
    # valeur telle que le porteur la perçoit (ticket v2-realisme/08d) : évaluée sur les positions perçues des adversaires
    # (mémoire de perception, 08b) ; `value` reste la valeur RÉELLE (journal du meilleur choix) ; `None` : perçue = réelle
    seen_value: float | None = None
    lofted: bool = False  # relance longue en l'air (ticket v2-collectif/15a)
    cross: bool = False  # centre, passe en l'air réglée par Crossing (ticket v2-attributs-restants/01)
    lob: bool = False  # passe lobée vers un partenaire vu (`format-court/03d`)
    # meilleures valeurs réelles d'une passe courte (au sol) et d'une relance longue, quand une relance longue était
    # envisagée : le « pourquoi » du choix court ou long au journal des décisions (ticket v2-collectif/15a)
    short_long: tuple[float | None, float] | None = None
    # centre vers un coureur qui arrive (ticket v2-realisme/43g) : point de réception visé ; `None` : là où est le receveur
    spot: Vec2 | None = None
    through: bool = False  # passe en profondeur vers un appel dans le dos, visée à `spot` (lot v2-collectif/L40a)
    arrival_mps: float = IDEAL_ARRIVAL_MPS  # vitesse d'arrivée visée : celle du coureur pour une passe en profondeur
    # passe d'anticipation (lot v2-collectif/L40b) : en profondeur vers un coéquipier qui n'a pas encore lancé son appel
    anticipation: bool = False
    # passe au sol dans les pieds d'un coéquipier lancé dans un appel dans le dos (lot L40b, mésentente tracée)
    feet_of_run: bool = False
    # ce que la décision a calculé, pour le diagnostic du joueur libre (lot v2-realisme/L42a, `joueur_libre`), sans
    # effet sur le jeu : coéquipiers vus (Vision), puis non jugés hors-jeu, puis candidats ; options évaluées ; valeur
    # perçue sans erreur de l'option choisie
    audit: tuple = field(default=(), compare=False, repr=False)
    cost: float = 0.0  # part attendue de la perte dans `value` (en moins) : l'enjeu de l'option, gain et perte ajoutés, en découle (`1.14`)


def turn_angle_deg(facing: Vec2, direction: Vec2) -> float:
    """Angle (0-180°) entre le cap et la direction du geste ; direction nulle : 0."""
    if direction.length() < 1e-9:
        return 0.0
    d = direction.normalized()
    return math.degrees(math.acos(max(-1.0, min(1.0, facing.x * d.x + facing.y * d.y))))


def rotation_delay_s(holder: PlayerState, direction: Vec2, free_cone_deg: float) -> float:
    """Rotation qui manque avant que le geste parte (ticket v2-realisme/07e) : l'angle au-delà du cône libre, à la
    vitesse de rotation du porteur (Agility, 07f). Même valeur à la décision et à l'exécution."""
    excess = turn_angle_deg(holder.facing, direction) - free_cone_deg
    return 0.0 if excess <= 0.0 else math.radians(excess) / turn_rate_rad_s(effective_rating(holder, "Agility"))


def rotation_keep_probability(holder: PlayerState, gene: float, delay_s: float) -> float:
    """Chance de garder le ballon pendant la rotation (ticket 07e) : la loi de perte de la conduite sur cette durée."""
    return 1.0 - dribble_loss_probability(holder, gene, delay_s) if delay_s > 0.0 else 1.0


def with_rotation(value: float, holder: PlayerState, mode: str | None, keep: float) -> float:
    """Valeur d'une option précédée d'une rotation (ticket 07e) : sa valeur s'il garde le ballon pendant la rotation,
    sinon le ballon perdu à sa place (pondéré par la transition, comme toute perte)."""
    if keep >= 1.0:
        return value
    _, loss_weight = _TRANSITION_WEIGHTS[mode]
    return keep * value - (1.0 - keep) * loss_weight * loss_cost(holder.position, holder.team)


def backheel_idea_probability(holder: PlayerState) -> float:
    """Chance que le porteur pense à une talonnade à cette décision (Flair, ticket 07e)."""
    baseline, amplitude, low, high = _BACKHEEL_IDEA
    return success_probability(effective_rating(holder, "Flair"), baseline=baseline, amplitude=amplitude,
                               min_prob=low, max_prob=high)


def risk_appetite(holder: PlayerState) -> float:
    """Majoration perçue des options risquées, en part de la meilleure valeur réelle (contexte « goût du risque »,
    ticket v2-attributs-contextes/05) : négative sous la note neutre, jamais au-delà de `RISK_APPETITE_SPAN`."""
    t = (contextual_rating(holder, GOUT_DU_RISQUE) - RISK_APPETITE_NEUTRAL) / RISK_APPETITE_HALF_RANGE
    return RISK_APPETITE_SPAN * min(1.0, max(-1.0, t))


def is_risky_option(holder: PlayerState, option: Action, goal: Vec2) -> bool:
    """Option risquée à fort gain (ticket v2-attributs-contextes/05) : geste du duel, frappe hors de la surface, passe
    (hors centre) qui fait gagner au moins `_KEY_PASS_GAIN_M` vers le but."""
    if option.kind in RISKY_GESTURES:
        return True
    if option.kind == "shot":
        return not in_penalty_area(holder.team, holder.position)
    if option.kind == "pass" and option.target is not None and not option.cross:
        reached = option.spot if option.spot is not None else option.target.position  # passe en profondeur (L40a)
        gained = holder.position.distance_to(goal) - reached.distance_to(goal)
        return gained >= _KEY_PASS_GAIN_M
    return False


def _taste(holder: PlayerState, option: Action, goal: Vec2, tastes: dict[str, float]) -> float:
    """Penchant du porteur pour cette option (`personnalite`, format-court/02), entre -1 et 1."""
    reached = option.spot if option.spot is not None else (option.target.position if option.target is not None else None)
    name = personnalite.family(option.kind, holder.position, goal, reached, in_penalty_area(holder.team, holder.position),
                               option.lofted, option.cross, option.through)
    return personnalite.pull(name, tastes[name]) if name is not None else 0.0


def one_touch_idea_probability(receiver: PlayerState, opponents: list[PlayerState]) -> float:
    """Chance que le receveur d'une passe pense à jouer de première (ticket v2-collectif/31a) : First Touch et
    Technique (contexte « idée de jouer de première » du registre), plus souvent sous pression."""
    note = contextual_rating(receiver, IDEE_DE_PREMIERE)
    note = min(max(note, _ONE_TOUCH_IDEA_POINTS[0][0]), _ONE_TOUCH_IDEA_POINTS[-1][0])
    base = _ONE_TOUCH_IDEA_POINTS[-1][1]
    for (n0, v0), (n1, v1) in zip(_ONE_TOUCH_IDEA_POINTS, _ONE_TOUCH_IDEA_POINTS[1:]):
        if note <= n1:
            base = v0 + (note - n0) / (n1 - n0) * (v1 - v0)
            break
    return min(1.0, base * (1.0 + ONE_TOUCH_PRESSURE_GAIN * pressure(receiver, opponents)))


def thinks_one_touch(receiver: PlayerState, opponents: list[PlayerState]) -> bool:
    """Tirage (flux décision) : le receveur pense-t-il à jouer de première (ticket v2-collectif/31a) ?"""
    return DECISION.random() < one_touch_idea_probability(receiver, opponents)


def reads_third_man_probability(holder: PlayerState) -> float:
    """Chance que le porteur, en construction sous pressing, lise un troisième homme à cette décision (ticket 15b1) :
    contexte « lecture du pressing » (Vision, Anticipation, Decisions), interpolé entre les repères, borné."""
    note = contextual_rating(holder, LECTURE_DU_PRESSING)
    points = _READS_THIRD_MAN
    note = min(max(note, points[0][0]), points[-1][0])
    (n0, v0), (n1, v1) = next(pair for pair in zip(points, points[1:]) if note <= pair[1][0])
    return v0 + (note - n0) / (n1 - n0) * (v1 - v0)


def _from_own_goal(team: str, x: float) -> float:
    """Distance à son propre but dans l'axe du terrain (domicile défend x = 0)."""
    return x if team == "home" else PITCH_LENGTH_M - x


def first_pressing_line(team: str, opponents: list[PlayerState]) -> float | None:
    """Hauteur de la première ligne de pressing adverse, en distance au but de `team` : le `FIRST_LINE_RANK`-ième
    adversaire de champ le plus proche de ce but (ticket 15b1). None s'il y a moins d'adversaires de champ."""
    heights = sorted(_from_own_goal(team, p.position.x) for p in opponents if p.poste != "GK")
    return heights[FIRST_LINE_RANK - 1] if len(heights) >= FIRST_LINE_RANK else None


def adopt_plan_probability(player: PlayerState) -> float:
    baseline, amplitude, low, high = _ADOPT_PLAN
    return success_probability(effective_rating(player, "Teamwork"), baseline=baseline, amplitude=amplitude,
                               min_prob=low, max_prob=high)


def vision_range_m(vision: float) -> float:
    baseline, amplitude, low, high = _VISION_RANGE_M
    return success_probability(vision, baseline=baseline, amplitude=amplitude, min_prob=low, max_prob=high)


def key_pass_spot_probability(vision: float) -> float:
    baseline, amplitude = _KEY_PASS_SPOT
    return success_probability(vision, baseline=baseline, amplitude=amplitude)


def free_spot_probability(vision: float) -> float:
    """Chance de repérer un coéquipier libre au-delà de la portée de Vision (lot v2-realisme/L42b, `_FREE_SPOT`)."""
    baseline, amplitude, low, high = _FREE_SPOT
    return success_probability(vision, baseline=baseline, amplitude=amplitude, min_prob=low, max_prob=high)


def visible_teammates(holder: PlayerState, teammates: list[PlayerState], goal: Vec2,
                      opponents: list[PlayerState] | None = None) -> list[PlayerState]:
    """Coéquipiers que le porteur envisage pour une passe (Vision, voir `_VISION_RANGE_M`) : à portée, et pour une
    passe qui fait gagner beaucoup de terrain, seulement s'il la repère à cette décision-ci. Le plus proche est
    toujours vu, même à Vision très basse. Avec `opponents` : un coéquipier de champ libre au-delà de la portée, à portée
    de passe, peut être repéré (`free_spot_probability`, un tirage par coéquipier, lot v2-realisme/L42b)."""
    if not teammates:
        return []
    from v2engine.bloc import FREE_M  # import local : bloc importe restart, qui importe ce module
    vision = effective_rating(holder, "Vision")
    reach = vision_range_m(vision)
    spot = key_pass_spot_probability(vision)
    holder_to_goal = holder.position.distance_to(goal)
    nearest = min(teammates, key=lambda p: holder.position.distance_to(p.position))
    seen = []
    for mate in teammates:
        if mate is not nearest:
            length = holder.position.distance_to(mate.position)
            if length > reach:
                if opponents is not None and mate.poste != "GK" and length <= max_pass_reach_m() \
                        and (not FREE_ONLY or all(o.position.distance_to(mate.position) >= FREE_M for o in opponents)) \
                        and PERCEPTION.random() < free_spot_probability(vision):
                    seen.append(mate)  # joueur libre repéré au-delà de la portée (L42b)
                continue
            if holder_to_goal - mate.position.distance_to(goal) >= _KEY_PASS_GAIN_M and PERCEPTION.random() >= spot:
                continue
        seen.append(mate)
    return seen


def evaluate_options(holder: PlayerState, players: list[PlayerState], goal: Vec2, keeper: PlayerState | None,
                     mode: str | None = None, planned: str | None = None,
                     seen_opponents: list[PlayerState] | None = None, one_touch: bool = False,
                     build_up: bool = False, pressed: bool = False,
                     box_runners: dict[str, Vec2] | None = None,
                     beaten: frozenset[str] = frozenset(),
                     deep_runners: frozenset[str] = frozenset(), audit: dict | None = None,
                     header_ball: Vec2 | None = None) -> list[Action]:
    """Les options du porteur avec leur valeur FACTUELLE (ticket v2-collectif/33 : danger attendu, vraies capacités),
    de la meilleure à la moins bonne : un tir à portée (`SHOOTING_RANGE_M`), une passe par coéquipier envisagé (Vision),
    une conduite par direction (`DRIBBLE_DIRECTIONS_DEG`). `mode` : choix de
    transition de son équipe, contre-attaque ou conservation (ticket v2-collectif/11), sinon `None`. `planned` :
    coéquipier que son passeur a prévu pour la suite (plan de passe, ticket v2-collectif/14). `seen_opponents` : les
    adversaires tels que le porteur les perçoit (ticket v2-realisme/08d, mémoire de perception) ; les tirs et les passes
    reçoivent alors aussi leur valeur perçue (`Action.seen_value`), sans tirage de plus (un seul passage pour les deux
    étages). Les conduites perçues se calculent dans `choose_action`. Seuls les adversaires changent : la gêne du
    porteur (au contact, il la sent), les coéquipiers et le gardien restent réels. `one_touch` : le receveur juge ses
    passes sans rotation comme jouées de première (précision du geste, ticket v2-collectif/31a). `build_up` : porteur
    dans sa zone de construction, relances longues en l'air envisagées en plus (ticket v2-collectif/15a). `pressed` :
    construction sous pressing, le porteur peut y lire un troisième homme (ticket v2-collectif/15b1). `box_runners` :
    attaquants de surface désignés de son équipe et leur point de réception (ticket v2-realisme/43g), cibles de centre
    possibles même hors de la surface. `beaten` : défenseurs battus encore déséquilibrés, qu'il ne recontourne pas
    (ticket v2-realisme/04r). `deep_runners` : coéquipiers lancés dans un appel dans le dos, visés aussi par une passe en
    profondeur (lot v2-collectif/L40a, `through_spot`). `audit` : rempli, s'il est donné, des coéquipiers vus, non jugés
    hors-jeu et candidats (diagnostic du joueur libre, lot v2-realisme/L42a), sans tirage de plus. `header_ball` :
    contact de la tête (ticket v2-realisme/L55a), vitesse du ballon reçu : les passes de première sont des remises de la
    tête, jugées avec la loi de leur exécution (note de la tête, plafond du choc, `tete.header_max_speed_mps`)."""
    opponents = [p for p in players if p.team != holder.team]
    mates = [p for p in players if p.team == holder.team and p.name != holder.name]
    # Hors-jeu (ticket v2-collectif/23, deuxième passe du 28/10/2026) : le porteur ne sert pas un coéquipier qu'il
    # voit nettement au-delà de la ligne -- mais ce qu'il voit dépend de sa Vision. Trois leviers, tous sur la Vision
    # (docs/CARTE_ATTRIBUTS_V2.md, audit A12) : la portée (`visible_teammates`), le seuil de tolérance
    # (`pass_margin_m`, angle mort de 0,85 m à Vision 0 à 0,3 m à Vision 100) et l'erreur de lecture de la ligne (`perceived_defence_line`, 0,05 à 0,25 m).
    # Les deux derniers se composent en un seul seuil effectif, d'où les passes que l'arbitre siffle.
    vision = effective_rating(holder, "Vision")
    margin = pass_margin_m(vision)
    seen_line = perceived_defence_line(holder.team, opponents, vision)
    visible = visible_teammates(holder, mates, goal, opponents)  # joueur libre hors de portée (lot L42b)
    teammates = [p for p in visible
                 if not is_clearly_offside(holder.team, p.position, holder.position, opponents, margin, seen_line)]
    gene = pressure(holder, opponents)
    holder_to_goal = holder.position.distance_to(goal)
    seen_full = teammates  # suites possibles du receveur (ticket 13)
    if mode == CONTRE_ATTAQUE and gene == 0.0:  # seule une passe qui fait avancer compte (ticket v2-collectif/11)
        teammates = [p for p in teammates if p.position.distance_to(goal) < holder_to_goal]
    if audit is not None:  # diagnostic du joueur libre (lot L42a)
        audit.update(seen=frozenset(p.name for p in visible), onside=frozenset(p.name for p in seen_full),
                     candidates=frozenset(p.name for p in teammates))

    # Plan reçu (ticket 14) : adopté selon Teamwork (un tirage), jamais en contre-attaque.
    held = planned if planned is not None and mode != CONTRE_ATTAQUE \
        and DECISION.random() < adopt_plan_probability(holder) else None

    team = holder.team
    options = dribble_options(holder, opponents, gene, mode, projection=1.0)
    if not one_touch:  # contournement d'un défenseur à portée (ticket v2-realisme/04g, lot L18)
        options += take_on_options(holder, opponents, gene, mode, seen_opponents, beaten)
        options += hook_options(holder, opponents, gene, mode, seen_opponents, beaten)  # crochet (04h, lot L19)
    if holder_to_goal <= SHOOTING_RANGE_M:
        # qualité de l'occasion (ticket 28a) : chance de but, contres compris (même loi qu'à la résolution) ; depuis le
        # ticket v2-realisme/18k, un tir non marqué rend le ballon à l'adversaire (`shot_value`)
        goal_chance, blocked = shot_outcome_shares(holder, goal, keeper, opponents, mates)  # écrans (ticket 05k)
        turn = rotation_delay_s(holder, goal - holder.position, SHOT_FREE_CONE_DEG)  # ticket 07e
        keep_turn = rotation_keep_probability(holder, gene, turn)
        value = with_rotation(shot_value(holder, mode, goal_chance, blocked, goal), holder, mode, keep_turn)
        seen_value = None
        if seen_opponents is not None:  # même tir, adversaires perçus (08d)
            seen_chance, seen_blocked = shot_outcome_shares(holder, goal, keeper, seen_opponents, mates)
            seen_value = with_rotation(shot_value(holder, mode, seen_chance, seen_blocked, goal), holder, mode, keep_turn)
        # part de la perte : ce que le tir vaut en moins de la chance de but
        options.append(Action("shot", value, rotation_s=turn, seen_value=seen_value, cost=keep_turn * goal_chance - value))
    # suite du receveur (ticket 13) : meilleure passe suivante vers un coéquipier que le porteur voit lui-même ; le
    # passeur n'en fait pas partie (pas d'aller-retour) ; pas de suite en contre-attaque (on joue vite vers l'avant)
    share = 0.0 if mode == CONTRE_ATTAQUE else _FOLLOW_UP_SHARE
    # troisième homme (ticket 15b1) : lu ou non à cette décision, un tirage, seulement s'il y a une suite à valoriser
    third_man = pressed and share > 0.0 and DECISION.random() < reads_third_man_probability(holder)
    # talonnade (ticket 07e) : il y pense ou non à cette décision (Flair), un tirage s'il a un coéquipier à portée
    backheel_ok = None
    for mate in teammates:
        turn = rotation_delay_s(holder, mate.position - holder.position, PASS_FREE_CONE_DEG)  # ticket 07e
        backheel = turn > 0.0 and holder.position.distance_to(mate.position) <= BACKHEEL_MAX_M
        if backheel and backheel_ok is None:
            backheel_ok = DECISION.random() < backheel_idea_probability(holder)
        # passe après rotation, et sa talonnade si le porteur y pense
        for heel in (False, True) if backheel and backheel_ok else (False,):
            first = one_touch and (heel or turn == 0.0)  # de première : seulement sans rotation (ticket 31a)
            # remise de la tête (ticket L55a) : plafond du choc vers ce coéquipier
            cap = header_max_speed_mps(header_ball, mate.position - holder.position, holder) \
                if header_ball is not None and first and not heel else None
            if cap == 0.0:  # le choc ne peut pas l'envoyer vers lui : pas de remise (ticket L57b, DEC-250)
                continue
            # difficulté du geste (ticket L55b) : même fonction que l'exécution (`match._head`)
            spread = header_spread(holder, mate.position, header_ball, cap) if cap is not None else 1.0
            option = _pass_option(holder, mate, opponents, seen_full, team, mode, share, held, margin,
                                  seen_line, gene, 0.0 if heel else turn, heel, first, third_man=third_man,
                                  header_cap_mps=cap, header_spread=spread)
            if seen_opponents is not None:  # même passe, adversaires perçus (08d)
                option = replace(option, seen_value=_pass_option(holder, mate, seen_opponents, seen_full, team, mode,
                                                                 share, held, margin, seen_line, gene,
                                                                 0.0 if heel else turn, heel, first,
                                                                 third_man=third_man, header_cap_mps=cap,
                                                                 header_spread=spread).value)
            options.append(option)
    def aerial(aimed: PlayerState, **kinds) -> Action:  # passe en l'air vers `aimed` : valeur réelle, et perçue
        turn = rotation_delay_s(holder, aimed.position - holder.position, PASS_FREE_CONE_DEG)
        real, seen = (None if rivals is None else _pass_option(
            holder, aimed, rivals, seen_full, team, mode, share, held, margin, seen_line, gene, turn, False, lofted=True, **kinds)
            for rivals in (opponents, seen_opponents))
        return real if seen is None else replace(real, seen_value=seen.value)
    if deep_runners and not one_touch:  # passe en profondeur vers un appel dans le dos (lot v2-collectif/L40a)
        lag = through_read_lag_s(holder)  # timing : il lit la course avec ce retard
        believed = opponents if seen_opponents is None else seen_opponents
        for mate in mates:
            if mate.name not in deep_runners:
                continue
            seen_mate = replace(mate, position=mate.position - mate.velocity * lag)
            if holder.position.distance_to(seen_mate.position) > vision_range_m(vision) \
                    or is_clearly_offside(team, seen_mate.position, holder.position, opponents, margin, seen_line) \
                    or DECISION.random() >= key_pass_spot_probability(vision):  # il voit l'appel, ou non
                continue
            # ballon piqué dans sa course, par-dessus la défense (`format-court/03d`) : il retombe devant lui, à la vitesse d'une passe
            chip = through_spot(holder, seen_mate, believed, goal, keeper, seen_line, lofted=True)
            if chip is not None and holder.position.distance_to(chip[0]) >= LOB_MIN_M:
                option = aerial(replace(mate, position=chip[0], velocity=Vec2(0.0, 0.0)), arrival_mps=chip[1], through=True,
                                third_man=third_man)
                options.append(replace(option, target=mate, spot=chip[0], through=True, arrival_mps=chip[1]))
            found = through_spot(holder, seen_mate, believed, goal, keeper, seen_line)
            if found is None:
                continue
            spot, arrival = found
            aimed = replace(mate, position=spot, velocity=Vec2(0.0, 0.0))
            turn = rotation_delay_s(holder, spot - holder.position, PASS_FREE_CONE_DEG)
            option = _pass_option(holder, aimed, opponents, seen_full, team, mode, share, held, margin, seen_line, gene,
                                  turn, False, third_man=third_man, arrival_mps=arrival, through=True)
            if seen_opponents is not None:
                option = replace(option, seen_value=_pass_option(holder, aimed, seen_opponents, seen_full, team, mode,
                                                                 share, held, margin, seen_line, gene, turn, False,
                                                                 third_man=third_man, arrival_mps=arrival,
                                                                 through=True).value)
            options.append(replace(option, target=mate, spot=spot, through=True, arrival_mps=arrival))
    if not one_touch:  # passe lobée vers un partenaire vu (`format-court/03d`)
        believed = opponents if seen_opponents is None else seen_opponents
        for mate in teammates:
            length = holder.position.distance_to(mate.position)
            if mate.poste == "GK" or length < LOB_MIN_M \
                    or (build_up and mate.poste in LONG_BALL_POSTES and length > LONG_PASS_M) \
                    or (in_cross_zone(holder.position, goal) and in_penalty_area(team, mate.position)) \
                    or is_clearly_offside(team, mate.position, holder.position, opponents, margin, seen_line):
                continue  # relance longue et centre : envisagés plus bas
            options.append(replace(aerial(mate), lob=True))
    if not one_touch:  # passe d'anticipation (lot v2-collectif/L40b)
        # dans l'espace derrière la ligne vers un coéquipier vu, devant lui, près de la ligne (`ANTICIPATION_LINE_M`), qui
        # n'a pas lancé d'appel ; le passeur doit voir l'espace (Vision, courbe de la passe clé, un tirage par coéquipier,
        # comme l'appel du L40a) ; il parie que le coéquipier va partir de l'arrêt, droit vers le but (`through_spot` sur son double immobile), et pèse la chance qu'il
        # lise l'intention (entente du duo, qu'il connaît) ; mêmes conditions d'espace et de course que le L40a
        believed = opponents if seen_opponents is None else seen_opponents
        side = [p for p in players if p.team == team]
        ahead_of = _from_own_goal(team, holder.position.x)
        for mate in teammates:
            if mate.poste not in LONG_BALL_POSTES or mate.name in deep_runners \
                    or _from_own_goal(team, mate.position.x) <= ahead_of \
                    or seen_line is None or progress(team, mate.position.x) < seen_line - ANTICIPATION_LINE_M:
                continue
            if DECISION.random() >= key_pass_spot_probability(vision):  # il voit l'espace derrière la ligne, ou non
                continue
            found = through_spot(holder, replace(mate, velocity=Vec2(0.0, 0.0)), believed, goal, keeper, seen_line,
                                 from_rest=True)
            if found is None:
                continue
            spot, arrival = found
            read = read_probability(understanding_note(holder, mate, side))
            aimed = replace(mate, position=spot, velocity=Vec2(0.0, 0.0))
            turn = rotation_delay_s(holder, spot - holder.position, PASS_FREE_CONE_DEG)
            option = _pass_option(holder, aimed, opponents, seen_full, team, mode, share, held, margin, seen_line, gene,
                                  turn, False, third_man=third_man, arrival_mps=arrival, through=True, read=read)
            if seen_opponents is not None:
                option = replace(option, seen_value=_pass_option(holder, aimed, seen_opponents, seen_full, team, mode,
                                                                 share, held, margin, seen_line, gene, turn, False,
                                                                 third_man=third_man, arrival_mps=arrival,
                                                                 through=True, read=read).value)
            options.append(replace(option, target=mate, spot=spot, through=True, arrival_mps=arrival,
                                   anticipation=True))
    if deep_runners:  # appel servi dans les pieds : mésentente tracée (lot L40b), sans effet sur la valeur
        options = [replace(o, feet_of_run=True) if o.kind == "pass" and not o.through and not o.lofted
                   and o.target is not None and o.target.name in deep_runners else o for o in options]
    if build_up and not one_touch:  # relance longue en l'air (ticket v2-collectif/15a)
        reach = keeper_kick_reach_m(holder) if holder.poste == "GK" else max_pass_reach_m()  # Kicking (ticket 03c1)
        for mate in mates:
            length = holder.position.distance_to(mate.position)
            if mate.poste not in LONG_BALL_POSTES or not LONG_PASS_M < length <= reach \
                    or is_clearly_offside(team, mate.position, holder.position, opponents, margin, seen_line):
                continue
            turn = rotation_delay_s(holder, mate.position - holder.position, PASS_FREE_CONE_DEG)
            option = _pass_option(holder, mate, opponents, seen_full, team, mode, share, held, margin, seen_line, gene,
                                  turn, False, lofted=True)
            if seen_opponents is not None:
                option = replace(option, seen_value=_pass_option(holder, mate, seen_opponents, seen_full, team, mode,
                                                                 share, held, margin, seen_line, gene, turn, False,
                                                                 lofted=True).value)
            options.append(option)
    if not one_touch and in_cross_zone(holder.position, goal):  # centre (ticket v2-attributs-restants/01)
        for mate in mates:
            if mate.poste == "GK":
                continue
            # coureur qui arrive (ticket v2-realisme/43g) : évalué et visé à son point de réception, par son double
            spot = None if in_penalty_area(team, mate.position) else _arriving_spot(holder, mate, box_runners)
            aimed = mate if spot is None else replace(mate, position=spot, velocity=Vec2(0.0, 0.0))
            if not in_penalty_area(team, aimed.position) \
                    or is_clearly_offside(team, aimed.position, holder.position, opponents, margin, seen_line):
                continue
            turn = rotation_delay_s(holder, aimed.position - holder.position, PASS_FREE_CONE_DEG)
            option = _pass_option(holder, aimed, opponents, seen_full, team, mode, share, held, margin, seen_line, gene,
                                  turn, False, lofted=True, cross=True)
            if seen_opponents is not None:
                option = replace(option, seen_value=_pass_option(holder, aimed, seen_opponents, seen_full, team, mode,
                                                                 share, held, margin, seen_line, gene, turn, False,
                                                                 lofted=True, cross=True).value)
            options.append(option if spot is None else replace(option, target=mate, spot=spot))
    if planned is not None and mode != CONTRE_ATTAQUE:  # sort du plan, pour la mesure (ticket 14)
        # abandonné : la cible est vue mais la ligne s'est fermée ; non vu : hors de sa Vision ou hors-jeu évident
        target = next((m for m in teammates if m.name == held), None)
        state = PLAN_REFUSED if held is None else PLAN_UNSEEN if target is None \
            else PLAN_HELD if pass_success_probability(holder, target, opponents) >= OPEN_LANE_PROBABILITY \
            else PLAN_DROPPED
        options = [replace(o, plan=state) for o in options]
    return sorted(options, key=lambda a: a.value, reverse=True)


def through_read_lag_s(holder: PlayerState) -> float:
    """Retard de lecture de l'appel dans le dos par le passeur (lot v2-collectif/L40a) : contexte « timing de la passe
    en profondeur », linéaire par morceaux entre les repères de `THROUGH_READ_LAG_S`, borné."""
    note = contextual_rating(holder, TIMING_DE_LA_PROFONDEUR)
    points = THROUGH_READ_LAG_S
    note = min(max(note, points[0][0]), points[-1][0])
    (n0, v0), (n1, v1) = next(pair for pair in zip(points, points[1:]) if note <= pair[1][0])
    return v0 + (note - n0) / (n1 - n0) * (v1 - v0)


def through_spot(holder: PlayerState, runner: PlayerState, opponents: list[PlayerState], goal: Vec2,
                 keeper: PlayerState | None, line: float | None, from_rest: bool = False,
                 lofted: bool = False) -> tuple[Vec2, float] | None:
    """Point visé par une passe en profondeur vers `runner` (lot v2-collectif/L40a), tel que le passeur le voit
    (`runner` : sa position lue avec retard ; `opponents` : ceux qu'il perçoit ; `line` : la ligne du hors-jeu qu'il
    croit), et vitesse d'arrivée visée. Dans sa course, le ballon arrive à sa vitesse plus `IDEAL_ARRIVAL_MPS` : la même
    vitesse relative qu'une passe idéale à un joueur arrêté, qu'il prend sans casser sa foulée. Le point est le premier
    de sa course, mètre par mètre, où
    le ballon arrive avec lui ou avant lui. `None` si le ballon ne le rattrape pas avant `THROUGH_SEARCH_M`, ou si ce
    point n'est pas derrière la ligne, laisse moins de `THROUGH_SPACE_M` avant la ligne de but ou le gardien, sort du
    terrain, ou si un adversaire y arrive moins de `THROUGH_RACE_MARGIN_S` après le coureur. `from_rest` : passe
    d'anticipation (lot v2-collectif/L40b), le coureur part de l'arrêt au départ du ballon ; le ballon est dosé pour
    arriver à la vitesse qu'il aura atteinte en ce point plus `IDEAL_ARRIVAL_MPS` (même règle que pour un coureur lancé).
    `lofted` : ballon piqué (`format-court/03d`), qui retombe à `IDEAL_ARRIVAL_MPS` : plus lent, il attend le coureur plus loin."""
    if line is None:
        return None
    forward = 1.0 if holder.team == "home" else -1.0
    speed = runner.velocity.length()
    # sa course : sa direction s'il court vers l'avant, sinon droit vers le but adverse
    heading = runner.velocity * (1.0 / speed) if speed > 1.0 and forward * runner.velocity.x > 0.5 * speed \
        else Vec2(forward, 0.0)
    v0 = max(0.0, runner.velocity.x * heading.x + runner.velocity.y * heading.y)
    arrival = IDEAL_ARRIVAL_MPS + (0.0 if lofted else v0)  # même vitesse relative qu'une passe idéale à un joueur arrêté
    vmax = max_speed_mps(effective_rating(runner, "Pace"))
    tau = accel_tau_s(effective_rating(runner, "Acceleration"))
    spot = travel = None
    for step in range(1, int(THROUGH_SEARCH_M) + 1):
        point = runner.position + heading * float(step)
        run_s = time_to_cover_s(v0, vmax, tau, float(step))
        if from_rest:  # sa vitesse en ce point, montée en vitesse du moteur (`movement.step`)
            arrival = IDEAL_ARRIVAL_MPS + vmax - (vmax - v0) * math.exp(-run_s / tau)
        ball_s = pass_travel_s(holder.position.distance_to(point), arrival_mps=arrival, lofted=lofted)
        if ball_s <= run_s:
            spot, travel = point, ball_s
            break
    if spot is None or progress(holder.team, spot.x) <= line or not 0.0 < spot.y < PITCH_WIDTH_M:
        return None
    if abs(goal.x - spot.x) < THROUGH_SPACE_M or (keeper is not None
                                                   and keeper.position.distance_to(spot) < THROUGH_SPACE_M):
        return None
    if any(race_arrival_s(o, spot) < travel + THROUGH_RACE_MARGIN_S for o in opponents):
        return None
    return spot, arrival


def race_arrival_s(opponent: PlayerState, point: Vec2) -> float:
    """Temps pour qu'un adversaire atteigne `point` dans la course à une passe en profondeur (lot v2-collectif/L40a) :
    il garde son élan pendant `REACTION_S` (comme `arrival_s`), puis court droit au point avec la montée en vitesse du
    moteur (Pace, Acceleration ; `movement.distance_covered_m`), comme le coureur (`movement.reach_in_m`) : un défenseur
    arrêté ne part pas à sa vitesse max."""
    start = opponent.position + opponent.velocity * REACTION_S
    distance = start.distance_to(point)
    if distance < 1e-9:
        return REACTION_S
    to_point = point - start
    v0 = max(0.0, (opponent.velocity.x * to_point.x + opponent.velocity.y * to_point.y) / distance)
    return REACTION_S + time_to_cover_s(v0, max_speed_mps(effective_rating(opponent, "Pace")),
                                         accel_tau_s(effective_rating(opponent, "Acceleration")), distance)


def _arriving_spot(holder: PlayerState, mate: PlayerState, box_runners: dict[str, Vec2] | None) -> Vec2 | None:
    """Point de réception d'un attaquant de surface désigné encore hors de la surface (ticket v2-realisme/43g), s'il
    l'atteint en `CROSS_RUNNER_HORIZON_S` (montée en vitesse depuis sa vitesse vers ce point) et si le centreur lit sa
    course (Vision, un tirage) ; sinon `None`."""
    spot = (box_runners or {}).get(mate.name)
    if spot is None:
        return None
    # réserve A1 de l'expert : distance couverte en `CROSS_RUNNER_HORIZON_S` avec la montée en vitesse du moteur
    # (`movement.step`, τ selon Acceleration), depuis sa vitesse vers son point : un coureur arrêté n'est pas un coureur lancé
    if mate.position.distance_to(spot) > reach_in_m(mate, spot, CROSS_RUNNER_HORIZON_S):
        return None
    return spot if DECISION.random() < key_pass_spot_probability(effective_rating(holder, "Vision")) else None


def launch_blocked(holder: PlayerState, aim: Vec2, opponents: list[PlayerState]) -> bool:
    """Un adversaire contre-t-il au départ une relance en l'air du porteur vers `aim` (ticket v2-collectif/15e2b, R2) ?
    Oui s'il est à `LAUNCH_BLOCK_M` ou moins du porteur et à `LAUNCH_BLOCK_CONE_DEG` ou moins de l'axe de la frappe.
    Jamais pour un ballon lâché des mains par le gardien (Loi 12)."""
    if holder.in_hands and holder.poste == "GK":
        return False
    ax, ay = aim.x - holder.position.x, aim.y - holder.position.y
    axis = math.hypot(ax, ay)
    if axis < 1e-6:
        return False
    for rival in opponents:
        rx, ry = rival.position.x - holder.position.x, rival.position.y - holder.position.y
        gap = math.hypot(rx, ry)
        if gap > LAUNCH_BLOCK_M:
            continue
        if gap < 1e-6:
            return True
        cos = max(-1.0, min(1.0, (rx * ax + ry * ay) / (gap * axis)))
        if math.degrees(math.acos(cos)) <= LAUNCH_BLOCK_CONE_DEG:
            return True
    return False


def _pass_option(holder: PlayerState, mate: PlayerState, opponents: list[PlayerState],
                 seen_full: list[PlayerState], team: str, mode: str | None, share: float, held: str | None,
                 margin: float, seen_line: float, gene: float, turn: float, backheel: bool,
                 one_touch: bool = False, lofted: bool = False, third_man: bool = False, cross: bool = False,
                 arrival_mps: float = IDEAL_ARRIVAL_MPS, through: bool = False, read: float = 1.0,
                 header_cap_mps: float | None = None, header_spread: float = 1.0) -> Action:
    """Valeur d'une passe vers `mate` (tickets 13, 14, 33), après `turn` secondes de rotation (07e), en talonnade
    ou non, jouée de première ou non (31a), au sol ou en relance longue en l'air (15a). `third_man` : le porteur lit
    le pressing (ticket 15b1) ; la suite vers un coéquipier derrière la première ligne, quand `mate` est devant elle
    ou sur elle, est majorée de `THIRD_MAN_BONUS`. `read` : chance que le receveur lise une passe d'anticipation
    (lot v2-collectif/L40b, `entente.read_probability`) ; non lue, elle est comptée perdue. `header_cap_mps` : remise
    de la tête (ticket v2-realisme/L55a), plafond du choc, et `header_spread` (L55b) : même loi que son exécution."""
    # le ballon arrive (v2-socle/04) ; en l'air, rien ne la coupe en vol et la retombée se dispute (ticket 15a)
    if cross:
        success = pass_success_probability(holder, mate, opponents, lofted=True, cross=True) * LONG_BALL_WON * read
    elif lofted:  # gêne du receveur à la retombée, et précision de la passe (`format-court/03d`)
        landing = pressure_on_arrival(mate, opponents, pass_travel_s(holder.position.distance_to(mate.position), lofted=True))
        accurate = pass_accuracy_probability(holder, mate, opponents, lofted=True, through=through)
        precise, missed = (free - (free - tight) * landing ** 2 for free, tight in (AERIAL_WON, AERIAL_MISSED))
        success = (accurate * precise + (1.0 - accurate) * missed) * (CHIP_KEPT if through else 1.0) * read
    else:
        success = pass_success_probability(holder, mate, opponents, backheel, one_touch, arrival_mps=arrival_mps,
                                           through=through, header_cap_mps=header_cap_mps,
                                           header_spread=header_spread) * read
    if lofted and not cross and launch_blocked(holder, mate.position, opponents):  # ticket v2-collectif/15e2b, R2
        success *= 1.0 - LAUNCH_BLOCK_PROBABILITY
    # temps disponible : il garde le ballon assez longtemps pour jouer (A9 reclassé au ticket 13) ; au sol, gêne lue à l'arrivée du ballon
    flight_s = pass_travel_s(holder.position.distance_to(mate.position),
                             MAX_PASS_MPS if header_cap_mps is None else header_cap_mps, arrival_mps)
    if lofted and not cross:
        bother = 0.0  # déjà dans `AERIAL_WON` et `AERIAL_MISSED`, mesurées 3 s après la réception
    else:
        bother = pressure(mate, opponents) if cross or through else pressure_on_arrival(mate, opponents, flight_s)
    keep = success * (1.0 - PRESSURE_KEEP_SHARE * bother)
    ahead = _from_own_goal(team, mate.position.x) > _from_own_goal(team, holder.position.x)
    if ahead and not lofted and not through:  # L42b ; en profondeur, le point visé est déjà dans l'espace (`aimed`)
        now = receiver_space_danger(mate, opponents, flight_s)
    else:
        now = danger(mate.position, team)
    future, follow = now, None
    if share:
        line = first_pressing_line(team, opponents) if third_man else None
        if line is not None and _from_own_goal(team, mate.position.x) > line:
            line = None  # le receveur est déjà derrière la ligne : pas de troisième homme

        def broken(n: PlayerState) -> float:  # suite qui casse la première ligne (ticket 15b1)
            return 1.0 + THIRD_MAN_BONUS if line is not None and _from_own_goal(team, n.position.x) > line else 1.0
        best_next, nxt = max(((pass_success_probability(mate, n, opponents) * danger(n.position, team) * broken(n),
                               n.name)
                              for n in seen_full if n.name != mate.name  # son double compris (ticket 43g)
                              and not is_clearly_offside(team, n.position, mate.position, opponents, margin,
                                                         seen_line)),
                             key=lambda vn: vn[0], default=(0.0, None))
        if best_next > now:  # la suite vaut au moins la position atteinte (il garde le ballon)
            future, follow = best_next, nxt
    reached = (1.0 - share) * now + share * future
    if mate.name == held and success >= OPEN_LANE_PROBABILITY:  # plan tenu, encore jouable (ticket 14)
        reached *= 1.0 + PLAN_BONUS
    # perdue : à mi-chemin au sol, là où elle retombe en l'air
    lost_at = mate.position if lofted else Vec2((holder.position.x + mate.position.x) / 2.0,
                                                (holder.position.y + mate.position.y) / 2.0)
    # zone visée saturée, receveur sans adversaire à 5 m (lot v2-collectif/L43a) ; passes au sol seulement
    crowd = SATURATED_EXTRA_LOSS_PASS if not (lofted or cross) and pressure(mate, opponents) == 0.0 else 0.0
    crowded = zone_penalty(holder, mode, keep, reached, mate.position, opponents, crowd)
    turned = rotation_keep_probability(holder, gene, turn)
    value = with_rotation(option_value(holder, mode, keep, reached, lost_at) - crowded, holder, mode, turned)
    cost = turned_cost(loss_share(holder, mode, keep, lost_at) + crowded, holder, mode, turned)
    return Action("pass", value, mate, follow=follow, rotation_s=turn, backheel=backheel, one_touch=one_touch,
                  lofted=lofted, cross=cross, cost=cost)


def pressure_on_arrival(mate: PlayerState, opponents: list[PlayerState], flight_s: float) -> float:
    """Gêne que `mate` subira quand le ballon lui arrivera dans `flight_s` secondes (`format-court/03b`) : même loi que `pressure`, chaque
    adversaire rapproché de ce qu'il court vers lui d'ici là, sa réaction (`REACTION_S`) déduite. Un joueur libre dans l'axe est vite
    rejoint, un joueur libre dans un couloir garde son espace."""
    run_s = max(0.0, flight_s - REACTION_S)
    gap = min((mate.position.distance_to(o.position) - reach_in_m(o, mate.position, run_s) for o in opponents), default=math.inf)
    return min(1.0, max(0.0, 1.0 - gap / PRESSURE_RADIUS_M))


def receiver_space_danger(mate: PlayerState, opponents: list[PlayerState], flight_s: float = 0.0) -> float:
    """Danger atteint par une passe au sol vers `mate` (lot v2-realisme/L42b) : celui de sa case, plus `SPACE_SHARE` du
    gain jusqu'au dernier point libre devant lui, droit vers le but adverse (`free_point`, adversaires réels ou perçus
    selon l'appel). Il ne part qu'à l'arrivée du ballon : les adversaires ont `flight_s` secondes d'avance (trajet de la
    passe, `possession.pass_travel_s` ; remarque A3 de l'expert). Sans espace libre devant lui : le danger de sa case."""
    here = danger(mate.position, mate.team)
    forward = Vec2(1.0 if mate.team == "home" else -1.0, 0.0)
    space = free_point(mate, opponents, forward, 1.0, delay_s=flight_s)
    return here if space is None else here + SPACE_SHARE * max(0.0, danger(space, mate.team) - here)


def option_value(holder: PlayerState, mode: str | None, keep: float, reached: float, lost_at: Vec2) -> float:
    """Monnaie commune (ticket 33) : s'il garde le ballon, le danger d'ici plus le gain (pondéré par la transition) ;
    s'il le perd, le danger qu'aurait l'adversaire là où il le perd (pondéré aussi)."""
    here = danger(holder.position, holder.team)
    gain_weight, loss_weight = _TRANSITION_WEIGHTS[mode]
    return keep * (here + gain_weight * (reached - here)) - (1.0 - keep) * loss_weight * loss_cost(lost_at, holder.team)


def loss_share(holder: PlayerState, mode: str | None, keep: float, lost_at: Vec2) -> float:
    """Part de la perte dans `option_value` : ce qu'il perd s'il perd le ballon en `lost_at`, à la chance de le perdre."""
    return (1.0 - keep) * _TRANSITION_WEIGHTS[mode][1] * loss_cost(lost_at, holder.team)


def turned_cost(cost: float, holder: PlayerState, mode: str | None, keep: float) -> float:
    """`Action.cost` après une rotation : même loi que `with_rotation`."""
    return keep * cost + (1.0 - keep) * _TRANSITION_WEIGHTS[mode][1] * loss_cost(holder.position, holder.team)


def shot_value(holder: PlayerState, mode: str | None, goal_chance: float, blocked: float, goal: Vec2) -> float:
    """Valeur du tir dans la monnaie commune (ticket v2-realisme/18k) : la chance de but, moins ce que coûte un tir non
    marqué, comme la perte d'une passe ou d'une conduite (`loss_cost`, pondérée par la transition) : contré, le ballon est
    perdu près du tireur ; à côté, au-dessus, dévissé ou arrêté, il revient à l'adversaire à son but (sortie de but,
    gardien). Aucune constante nouvelle. Approximation : le tir claqué en corner (environ 3 % des tirs) compte comme une
    perte."""
    _, loss_weight = _TRANSITION_WEIGHTS[mode]
    missed = max(0.0, 1.0 - goal_chance - blocked)
    cost = blocked * loss_cost(holder.position, holder.team) + missed * loss_cost(goal, holder.team)
    return goal_chance - loss_weight * cost


def keep_ball_probability(holder: PlayerState, gene: float) -> float:
    """Chance de garder le ballon en conduisant pendant `DRIBBLE_REFERENCE_S` (tickets 33 et v2-realisme/04a) : Dribbling
    compte d'autant plus qu'un adversaire est proche, un dixième de ce risque sans adversaire à 5 m. Seule fonction du
    risque de perdre le ballon en route (la gêne à l'arrivée, `pressure_on_arrival`, s'y ajoute dans l'évaluation) : l'évaluation de l'option et le tirage de la perte (`dribble_lost`) l'appellent."""
    baseline, amplitude = _KEEP_BALL
    skill = success_probability(effective_rating(holder, "Dribbling"), baseline=baseline, amplitude=amplitude)
    contested = FREE_TOUCH_SHARE + (1.0 - FREE_TOUCH_SHARE) * gene  # 0,1 sans adversaire à 5 m, 1 au contact
    return 1.0 - (1.0 - skill) * contested


def dribble_speed_factor(holder: PlayerState, gene: float) -> float:
    """Part de sa vitesse max à laquelle le porteur conduit sous la gêne `gene` (0 sans adversaire à 5 m, 1 au contact) :
    Dribbling sans adversaire, moins `CONTACT_SLOWDOWN` x `gene` (ticket v2-realisme/04d)."""
    baseline, amplitude = _CARRY_SPEED
    free = success_probability(effective_rating(holder, "Dribbling"), baseline=baseline, amplitude=amplitude)
    return free * (1.0 - CONTACT_SLOWDOWN * gene)


def dribble_loss_probability(holder: PlayerState, gene: float, duration_s: float) -> float:
    """Chance de perdre le ballon en conduisant `duration_s` secondes sous la gêne `gene` : la chance de garder de
    `keep_ball_probability`, rapportée à la durée (événement par unité de temps, indépendant du pas)."""
    return 1.0 - keep_ball_probability(holder, gene) ** (duration_s / DRIBBLE_REFERENCE_S)


def dribble_lost(holder: PlayerState, opponents: list[PlayerState], duration_s: float = DECISION_INTERVAL_S) -> bool:
    """Tirage de la perte du ballon sur un intervalle de décision de conduite (ticket v2-realisme/04a)."""
    return DUEL.random() < dribble_loss_probability(holder, pressure(holder, opponents), duration_s)


def long_touch_velocity(heading: Vec2) -> Vec2:
    """Vitesse du ballon perdu pendant la rotation (ticket v2-realisme/07e) : touche trop longue dans la direction
    `heading` (vitesse de départ pour que le ballon, freiné, s'arrête à la distance tirée), flux DUEL. Aucun attribut,
    aucun adversaire : le ballon est libre (ticket v2-realisme/L151, DEC-050)."""
    distance = DUEL.uniform(*LONG_TOUCH_M)
    angle = math.radians(DUEL.uniform(-LONG_TOUCH_DEG, LONG_TOUCH_DEG))
    d = heading.normalized()
    direction = Vec2(d.x * math.cos(angle) - d.y * math.sin(angle), d.x * math.sin(angle) + d.y * math.cos(angle))
    return direction * freinage.launch_speed(distance, BALL_STOPPED_MPS)


def arrival_s(opponent: PlayerState, point: Vec2, projection: float = 1.0) -> float:
    """Temps pour qu'un adversaire atteigne `point` : il garde son élan pendant `REACTION_S` (la part `projection`
    de cet élan, telle que le porteur la voit), puis court droit au point à sa vitesse max."""
    # ponytail: pas de montée en vitesse ni de trajectoire courbe ; jamais plus rapide que la vitesse max depuis t = 0
    start = opponent.position + opponent.velocity * (projection * REACTION_S)
    return REACTION_S + start.distance_to(point) / max_speed_mps(effective_rating(opponent, "Pace"))


def free_point(holder: PlayerState, opponents: list[PlayerState], heading: Vec2, projection: float,
               speed_factor: float | None = None, delay_s: float = 0.0) -> Vec2 | None:
    """Dernier point libre dans la direction `heading` (tous les `DRIBBLE_STEP_M` jusqu'à `DRIBBLE_REACH_M`) : le
    porteur, balle au pied, y arrive `DRIBBLE_MARGIN_S` avant tout adversaire, dont il prolonge le déplacement pour
    la part `projection` (1 : le vrai ; moins : ce que son Anticipation lui fait voir, `arrival_s`). `speed_factor` :
    part de sa vitesse max balle au pied (`dribble_speed_factor`, ticket 04d) ; sans lui, celle sans adversaire.
    `delay_s` : il ne part qu'après ce délai (receveur qui attend le ballon, lot v2-realisme/L42b). `None` : rien de libre."""
    if speed_factor is None:
        speed_factor = dribble_speed_factor(holder, 0.0)
    speed = max_speed_mps(effective_rating(holder, "Pace")) * speed_factor
    reached = None
    for step in range(1, int(DRIBBLE_REACH_M / DRIBBLE_STEP_M) + 1):
        point = holder.position + heading * (step * DRIBBLE_STEP_M)
        if not (0.0 <= point.x <= PITCH_LENGTH_M and 0.0 <= point.y <= PITCH_WIDTH_M):
            break
        run_s = delay_s + step * DRIBBLE_STEP_M / speed
        if any(arrival_s(o, point, projection) < run_s + DRIBBLE_MARGIN_S for o in opponents):
            break
        reached = point
    return reached


def goal_entry(holder: PlayerState, opponents: list[PlayerState], heading: Vec2, projection: float,
               speed_factor: float, reached: Vec2 | None) -> tuple[Vec2, float] | None:
    """Entrée dans le but balle au pied dans la direction `heading` (ticket v2-realisme/L201) : le point qu'il vise,
    derrière la ligne, et le temps pour la franchir, si le chemin est libre jusqu'à elle. `reached` : son dernier point
    libre (`free_point`) ; la ligne vient au pas suivant, entre les poteaux, et il la franchit avant tout adversaire,
    gardien compris, avec la même marge. `None` sinon."""
    start = holder.position if reached is None else reached
    beyond = start + heading * DRIBBLE_STEP_M
    if holder.position.distance_to(beyond) > DRIBBLE_REACH_M + 1e-6:  # au-delà de ce qu'il envisage (`free_point`)
        return None
    out = exit_point(start, beyond)
    if out is None or out[0] != "but" or abs(out[1].y - PITCH_WIDTH_M / 2.0) >= GOAL_WIDTH_M / 2.0:
        return None
    run_s = holder.position.distance_to(out[1]) / (max_speed_mps(effective_rating(holder, "Pace")) * speed_factor)
    if any(arrival_s(o, out[1], projection) < run_s + DRIBBLE_MARGIN_S for o in opponents):
        return None
    return beyond, run_s


def dribble_options(holder: PlayerState, opponents: list[PlayerState], gene: float, mode: str | None,
                    projection: float) -> list[Action]:
    """Une conduite par direction (`DRIBBLE_DIRECTIONS_DEG`). Sans espace libre dans une direction, il y va quand
    même au duel, sans gain (valeur de garder le ballon sur place). Toujours cinq options, dans le même ordre.
    Près d'une ligne (ticket v2-realisme/L201), aucune constante : chemin libre jusque dans le but, un but vaut 1, comme
    au tir (`shot_value`), s'il garde le ballon jusqu'à la ligne ; premier pas hors du terrain, à côté du but, ballon
    perdu là où il sort."""
    forward = 1.0 if holder.team == "home" else -1.0
    keep = keep_ball_probability(holder, gene)
    speed_factor = dribble_speed_factor(holder, gene)
    _, loss_weight = _TRANSITION_WEIGHTS[mode]
    options = []
    for angle in DRIBBLE_DIRECTIONS_DEG:
        rad = math.radians(angle)
        # sur le côté : exactement parallèle à la ligne de but (cos(90°) vaut 6e-17, assez pour « sortir » en x = 0, L201)
        heading = Vec2(forward * math.cos(rad) if abs(angle) < 90.0 else 0.0, math.sin(rad))
        reached = free_point(holder, opponents, heading, projection, speed_factor)
        entry = goal_entry(holder, opponents, heading, projection, speed_factor, reached)
        if entry is not None:
            lost = dribble_loss_probability(holder, gene, entry[1])
            options.append(Action("dribble", (1.0 - lost) - lost * loss_weight * loss_cost(holder.position, holder.team),
                                  point=entry[0], cost=loss_share(holder, mode, 1.0 - lost, holder.position)))
            continue
        point = reached or holder.position + heading * DRIBBLE_STEP_M
        out = exit_point(holder.position, point)
        if out is not None and (out[0] == "touche" or abs(out[1].y - PITCH_WIDTH_M / 2.0) >= GOAL_WIDTH_M / 2.0):
            options.append(Action("dribble", -loss_weight * loss_cost(out[1], holder.team), point=point,
                                  cost=loss_share(holder, mode, 0.0, out[1])))
            continue
        end = reached or holder.position
        gained = danger(end, holder.team)
        # même loi que le receveur d'une passe (`format-court/03b`) : gêné là où il arrive, il aura moins de temps pour jouer ; sans elle, un
        # gardien ou un central montait balle au pied jusqu'à l'adversaire
        speed = max_speed_mps(effective_rating(holder, "Pace")) * speed_factor
        bother = pressure_on_arrival(replace(holder, position=point), opponents, holder.position.distance_to(point) / speed)
        held = keep * (1.0 - PRESSURE_KEEP_SHARE * bother)
        crowded = zone_penalty(holder, mode, held, gained, end, opponents, SATURATED_EXTRA_LOSS_CARRY)
        if holder.poste == "GK":
            crowded += empty_goal_cost(holder, point, speed)
        options.append(Action("dribble", option_value(holder, mode, held, gained, holder.position) - crowded, point=point,
                              cost=loss_share(holder, mode, held, holder.position) + crowded))
    return options


# Prix du but que le gardien laisse vide en conduisant le ballon (`format-court/03h`, D-71), par seconde où il en est loin : calé sur
# 20 vrais matchs (`gardien_reel.py`), où il avance d'au moins 8 m balle au pied 0,8 fois par durée de match court.
EMPTY_GOAL_COST_PER_S = 0.0025


def empty_goal_cost(keeper: PlayerState, point: Vec2, speed_mps: float) -> float:
    """Ce que coûte au gardien de conduire jusqu'à `point` à `speed_mps` : le temps de la conduite, puis celui de revenir, moins celui
    qu'il mettrait à revenir d'ici. Nul s'il se rapproche assez de son but."""
    goal = Vec2(0.0 if keeper.team == "home" else PITCH_LENGTH_M, PITCH_WIDTH_M / 2.0)
    back = (point.distance_to(goal) - keeper.position.distance_to(goal)) / max_speed_mps(effective_rating(keeper, "Pace"))
    return EMPTY_GOAL_COST_PER_S * max(0.0, keeper.position.distance_to(point) / speed_mps + back)


def own_box(holder: PlayerState, point: Vec2) -> bool:
    """`point` est-il dans la surface que défend l'équipe du porteur ?"""
    return in_penalty_area("away" if holder.team == "home" else "home", point)


def saturated(point: Vec2, team: str, opponents: list[PlayerState]) -> bool:
    """Zone saturée autour de `point` pour l'équipe `team` (lot v2-collectif/L43a, définition du `L42b`) :
    `SATURATED_OPPONENTS` adversaires de champ ou plus à moins de `bloc.FREE_M`."""
    from v2engine.bloc import FREE_M  # import local : bloc importe restart, qui importe ce module
    return sum(o.team != team and o.poste != "GK" and o.position.distance_to(point) < FREE_M
               for o in opponents) >= SATURATED_OPPONENTS


def zone_penalty(holder: PlayerState, mode: str | None, keep: float, reached: float, point: Vec2,
                 opponents: list[PlayerState], extra: float) -> float:
    """Ce que coûte à une option de finir en zone saturée (lot v2-collectif/L43a) : sur la part `keep` où il garde le
    ballon, la part `extra` le reperd en `point` ; elle perd la valeur gardée (danger d'ici plus le gain pondéré) et
    paie la perte (pondérée par la transition, comme dans `option_value`). Zéro hors zone saturée."""
    if extra <= 0.0 or not saturated(point, holder.team, opponents):
        return 0.0
    here = danger(holder.position, holder.team)
    gain_weight, loss_weight = _TRANSITION_WEIGHTS[mode]
    kept = here + gain_weight * (reached - here)
    return keep * extra * (kept + loss_weight * loss_cost(point, holder.team))


def _duel_gesture_value(holder: PlayerState, mode: str | None, chance: float, point: Vec2,
                        opponents: list[PlayerState]) -> float:
    """Valeur d'un geste du duel (contournement 04g, crochet 04h) dans la monnaie commune : réussi, le danger du point
    visé (moins ce que coûte une zone saturée, L43a) ; raté, le ballon perdu là où il est. Chance avec la vulnérabilité
    du défenseur vers ce côté (04r)."""
    reached = danger(point, holder.team)
    return (option_value(holder, mode, chance, reached, holder.position)
            - zone_penalty(holder, mode, chance, reached, point, opponents, SATURATED_EXTRA_LOSS_CARRY))


def take_on_options(holder: PlayerState, opponents: list[PlayerState], gene: float, mode: str | None,
                    seen_opponents: list[PlayerState] | None = None,
                    beaten: frozenset[str] = frozenset()) -> list[Action]:
    """Contournements possibles (ticket v2-realisme/04g, lot L18) : face au défenseur à portée (`duel.take_on_defender`),
    un par côté, seulement si le point visé est dans le terrain et libre des autres adversaires (même règle que
    `free_point` : il y arrive, balle au pied, `DRIBBLE_MARGIN_S` avant eux). Le côté choisi est celui qui vaut le plus à
    ses yeux. `seen_opponents` : valeur perçue (08d), sur le défenseur tel qu'il le perçoit (élan et cap compris).
    `beaten` : défenseurs battus encore déséquilibrés (ticket 04r), qu'il ne recontourne pas."""
    return _duel_gesture_options("take_on", take_on_point, take_on_probability, holder, opponents, gene, mode,
                                 seen_opponents, beaten)


def hook_options(holder: PlayerState, opponents: list[PlayerState], gene: float, mode: str | None,
                 seen_opponents: list[PlayerState] | None = None,
                 beaten: frozenset[str] = frozenset()) -> list[Action]:
    """Crochets possibles (ticket v2-realisme/04h, lot L19) : face au même défenseur que le contournement, un par côté
    (`duel.hook_point`, chance `duel.hook_probability`), mêmes règles de terrain, d'espace libre et de perception que
    `take_on_options`."""
    return _duel_gesture_options("hook", hook_point, hook_probability, holder, opponents, gene, mode, seen_opponents,
                                 beaten)


def _duel_gesture_options(kind: str, point_of, chance_of, holder: PlayerState, opponents: list[PlayerState],
                          gene: float, mode: str | None, seen_opponents: list[PlayerState] | None,
                          beaten: frozenset[str]) -> list[Action]:
    """Options d'un geste du duel (`kind`), un par côté : voir `take_on_options`. Le gardien n'en tente que dans sa
    surface, adversaire déjà sur lui (à portée du geste, `take_on_defender`) : lot v2-realisme/L94."""
    if holder.poste == "GK" and not own_box(holder, holder.position):
        return []
    defender = take_on_defender(holder, opponents, beaten)
    if defender is None:
        return []
    others = [o for o in opponents if o.name != defender.name]
    speed = max_speed_mps(effective_rating(holder, "Pace")) * dribble_speed_factor(holder, gene)
    seen_defender = None if seen_opponents is None else next(
        (o for o in seen_opponents if o.name == defender.name), None)
    options = []
    for side in (1, -1):
        point = point_of(holder, defender, side)
        if not (0.0 <= point.x <= PITCH_LENGTH_M and 0.0 <= point.y <= PITCH_WIDTH_M):
            continue
        run_s = holder.position.distance_to(point) / speed
        if any(arrival_s(o, point) < run_s + DRIBBLE_MARGIN_S for o in others):
            continue
        seen_value = None if seen_defender is None else _duel_gesture_value(
            holder, mode, chance_of(holder, seen_defender, side), point, seen_opponents)
        chance = chance_of(holder, defender, side)
        crowded = zone_penalty(holder, mode, chance, danger(point, holder.team), point, opponents, SATURATED_EXTRA_LOSS_CARRY)
        options.append(Action(kind, _duel_gesture_value(holder, mode, chance, point, opponents), target=defender, point=point,
                              seen_value=seen_value, cost=loss_share(holder, mode, chance, holder.position) + crowded))
    return options


def best_choice_probability(decisions: float) -> float:
    return success_probability(decisions, baseline=_BEST_CHOICE_BASELINE, amplitude=_BEST_CHOICE_AMPLITUDE)


def _curve(note: float, shape: tuple[float, float]) -> float:
    baseline, amplitude = shape
    return success_probability(note, baseline=baseline, amplitude=amplitude, min_prob=0.0, max_prob=2.0)


def error_at(note: float) -> float:
    """Écart-type de l'erreur de jugement à la note `note`, en part de la valeur jugée (`_ERROR_POINTS`)."""
    note = min(max(note, _ERROR_POINTS[0][0]), _ERROR_POINTS[-1][0])
    (n0, e0), (n1, e1) = next(pair for pair in zip(_ERROR_POINTS, _ERROR_POINTS[1:]) if note <= pair[1][0])
    return e0 + (note - n0) / (n1 - n0) * (e1 - e0)


def perception_error(holder: PlayerState, gene: float) -> float:
    """Écart-type de l'erreur de perception, en part de la valeur jugée : Decisions, puis Composure sous
    pression seulement (ticket 33)."""
    error = error_at(effective_rating(holder, "Decisions"))
    return error * (1.0 + gene * _curve(effective_rating(holder, "Composure"), _COMPOSURE_K))


def anticipation_share(holder: PlayerState) -> float:
    """Part du déplacement des adversaires que le porteur prolonge pendant sa conduite (ticket 33)."""
    return min(1.0, _curve(effective_rating(holder, "Anticipation"), _ANTICIPATION_SHARE))


def choose_action(holder: PlayerState, players: list[PlayerState], goal: Vec2, keeper: PlayerState | None,
                  mode: str | None = None, planned: str | None = None,
                  felt: dict[int, float] | None = None, set_piece: bool = False,
                  seen_opponents: list[PlayerState] | None = None, one_touch: bool = False,
                  build_up: bool = False, pressed: bool = False, header: bool = False,
                  ball_velocity: Vec2 | None = None, box_runners: dict[str, Vec2] | None = None,
                  cushion: bool = True, beaten: frozenset[str] = frozenset(),
                  deep_runners: frozenset[str] = frozenset(), header_z_m: float = 0.0) -> Action | None:
    """Prend l'option qu'il CROIT la meilleure (ticket 33) : valeur réelle brouillée par sa perception (Decisions,
    Composure sous pression), conduites jugées avec son Anticipation. Deux options proches font hésiter même un très
    bon joueur ; un joueur faible se trompe surtout entre options voisines. `planned` : ticket v2-collectif/14.
    `felt` : son erreur sur chaque direction de conduite (en écarts-types), gardée pendant sa possession ; complétée
    ici si besoin. `set_piece` : coup franc (ticket v2-collectif/30), il frappe ou passe, la conduite n'est pas une
    option. `seen_opponents` : les adversaires tels qu'il les perçoit (ticket v2-realisme/08d, mémoire de perception, 08b) :
    les tirs, les passes et les conduites sont jugés sur leurs positions perçues, la valeur RÉELLE (`best`, `gap`)
    reste calculée sur les vraies positions, et l'exécution aussi. `None` : il perçoit les vraies positions.
    `one_touch` : receveur qui pense à jouer de première (ticket v2-collectif/31a). `build_up` : zone de construction,
    relances longues envisagées (ticket v2-collectif/15a). `pressed` : sous pressing, troisième homme (15b1).
    `header` : contact de la tête (ticket v2-realisme/15c1), options restreintes et dégagement (`header_options`) ;
    `holder` est alors son double aux notes du geste neutres (`header_twin`) et `one_touch` vrai ; `ball_velocity` :
    vitesse du ballon qui arrive, pour la chance de l'amortir. `box_runners` : coureurs de surface et leur point de
    réception (ticket v2-realisme/43g, `evaluate_options`). `cushion` faux (contact de la tête disputé, ticket
    v2-realisme/43i) : pas d'amorti, gestes de la tête seulement (`header_options`). `beaten` : ticket 04r ;
    `deep_runners` : lot L40a (`evaluate_options`). `header_z_m` : hauteur du contact de la tête, d'où part un dégagement
    (ticket v2-realisme/L57b, `header_options`). `None` : contact de la tête sans aucun geste possible (DEC-250)."""
    found: dict = {}  # diagnostic du joueur libre (lot v2-realisme/L42a), sans tirage
    incoming = ball_velocity if ball_velocity is not None else Vec2(0.0, 0.0)
    options = evaluate_options(holder, players, goal, keeper, mode, planned, seen_opponents, one_touch, build_up,
                               pressed, box_runners, beaten, deep_runners, audit=found,
                               header_ball=incoming if header else None)  # remise de la tête (L55a)
    evaluated = tuple(options)

    def audited(seen_chosen: float) -> tuple:
        return (found.get("seen", frozenset()), found.get("onside", frozenset()), found.get("candidates", frozenset()),
                evaluated, seen_chosen)
    if header:
        options = header_options(holder, options, goal, mode, players, incoming, cushion, header_z_m)
        if not options:  # ni dégagement, ni remise que le choc permette : il ne touche pas le ballon (DEC-250)
            return None
    elif not (set_piece or one_touch):  # dégagement au pied, pressé dans sa zone de construction (lot L43b)
        options = options + foot_clearance_options(holder, players, mode, seen_opponents)
    if set_piece:  # ni conduite, ni passe d'anticipation (lot L40b) : la remise se joue arrêtée
        options = [o for o in options if o.kind not in ("dribble", "take_on", "hook") and not o.anticipation] or options
    # frappe de loin (ticket v2-realisme/18m) : la marge fait partie de la règle de choix, perçue comme réelle ; le
    # meilleur choix factuel (`best`, `gap`, courbe de Decisions) se juge avec la même règle
    margin = 0.0 if set_piece or in_penalty_area(holder.team, holder.position) else LONG_SHOT_MARGIN

    def choice_value(option: Action) -> float:
        return option.value - margin if option.kind == "shot" else option.value
    best = max(options, key=choice_value)
    longs = [o.value for o in options if o.lofted and not o.lob and not o.through]  # passes lobées et ballons piqués à part
    shorts = [o.value for o in options if o.kind == "pass" and not o.lofted]
    tagged = dict(considered=len(options), best_kind=best.kind,
                  short_long=(max(shorts) if shorts else None, max(longs)) if longs else None)
    if len(options) == 1:
        return replace(best, best=True, audit=audited(best.value), **tagged)
    opponents = [p for p in players if p.team != holder.team]
    gene = pressure(holder, opponents)
    # conduites telles qu'il les voit : même direction, espace jugé avec son Anticipation (dans l'ordre des directions)
    share = anticipation_share(holder)
    # la valeur RÉELLE d'une conduite vue autrement reste celle de la vraie direction (il s'arrête où l'espace
    # s'arrête) ; une direction se reconnaît à son point réel, distinct d'une direction à l'autre
    real_dribbles = dribble_options(holder, opponents, gene, mode, 1.0)
    direction = {real.point: i for i, real in enumerate(real_dribbles)}
    seen_world = opponents if seen_opponents is None else seen_opponents
    seen_as = {} if share >= 1.0 and seen_opponents is None else {
        real.point: seen for real, seen in zip(real_dribbles, dribble_options(holder, seen_world, gene, mode, share))}
    if header and seen_as:  # amorti : conduites perçues pondérées comme les réelles (réserve A1 de l'expert, 15c1)
        cushioned = header_cushion(holder, players, mode, incoming)
        seen_as = {point: replace(seen, value=cushioned(seen.value)) for point, seen in seen_as.items()}
    felt = {} if felt is None else felt
    error = perception_error(holder, gene)
    sigma = error * max(abs(choice_value(best)), 1e-3)
    for index in range(len(real_dribbles)):
        if index not in felt:
            felt[index] = PERCEPTION.gauss(0.0, 1.0)
    # 1) direction qu'il retient : la meilleure à ses yeux, avec son erreur gardée sur chaque direction
    # personnalité (format-court/02) : habitude de rentrer ou de longer, puis penchant pour chaque famille d'options ; pas de
    # la tête. Seule la valeur perçue change
    tastes, habit = (None, 0.0) if header or holder.personality is None else holder.personality[:2]
    pull = personnalite.FORCE * max(abs(choice_value(best)), 1e-3)
    drive = max((o for o in options if o.kind == "dribble"), default=None,
                key=lambda o: seen_as.get(o.point, o).value + felt[direction[o.point]] * sigma
                + (pull * personnalite.side_bias(habit, holder.position, o.point) if habit else 0.0))
    # 2) cette conduite contre chaque passe et le tir, une erreur fraîche par option
    # goût du risque (ticket v2-attributs-contextes/05) : options risquées majorées à ses yeux, pas de la tête
    appetite = 0.0 if header else risk_appetite(holder) * max(abs(choice_value(best)), 1e-3)
    perceived = []
    for option in ([drive] if drive is not None else []) + [o for o in options if o.kind != "dribble"]:
        seen = seen_as.get(option.point, option) if option.kind == "dribble" else option
        seen_value = seen.value if seen.seen_value is None else seen.seen_value  # tir et passe : valeur perçue (08d)
        if appetite and is_risky_option(holder, option, goal):
            seen_value += appetite
        if option.kind == "shot":
            seen_value -= margin  # frappe de loin : nettement meilleure ou rien (ticket v2-realisme/18m)
        taste = _taste(holder, option, goal, tastes) * pull if tastes else 0.0
        seen_value += taste
        base = seen_value - taste - (appetite if appetite and is_risky_option(holder, option, goal) else 0.0) \
            + (margin if option.kind == "shot" else 0.0)  # valeur perçue sans goût du risque ni marge (L42a)
        # erreur à la mesure de ce qui est en jeu (`format-court/03h`, puis `1.14`) : ce qu'il peut gagner et ce qu'il peut perdre, ajoutés ;
        # sinon l'option où ils se compensent, la plus incertaine, serait la mieux jugée. Au plus celle de la meilleure option : sinon
        # une passe sans intérêt se croit aussi bonne qu'un tir face au but vide
        doubt = min(sigma, error * max(abs(choice_value(option)) if NET_DOUBT else option.value + 2.0 * option.cost, 1e-3))
        perceived.append((seen_value + PERCEPTION.gauss(0.0, doubt), option, seen.point, base))
    _, chosen, point, seen_chosen = max(perceived, key=lambda t: t[0])
    # valeur perdue, en part de la meilleure ; une option presque équivalente compte comme le meilleur choix
    gap = (choice_value(best) - choice_value(chosen)) / max(abs(choice_value(best)), 1e-9)
    return replace(chosen, point=point, best=gap < BEST_CHOICE_TOLERANCE, gap=gap, audit=audited(seen_chosen), **tagged)


def header_twin(player: PlayerState, neck_share: float = 1.0) -> PlayerState:
    """Double de `player` pour un geste de la tête (ticket v2-realisme/15c1) : notes du geste neutres
    (`HEADER_NEUTRAL_ATTRIBUTES` à `HEADER_NEUTRAL_NOTE`), le reste identique (joueur sans fiche : notes par défaut) ;
    provisoire, jusqu'aux tickets 15c2-15c4. `neck_share` : part du fouet du cou à cette hauteur de contact
    (`tete.neck_share`, ticket v2-realisme/L55c)."""
    return replace(player, neck_share=neck_share, with_head=True,
                   attributes={**(player.attributes or {}),
                               **{a: HEADER_NEUTRAL_NOTE for a in HEADER_NEUTRAL_ATTRIBUTES}})


def clearance_direction(holder: PlayerState) -> Vec2:
    """Direction d'un dégagement, tête et pied : droit devant, vers le but adverse (dette D-80)."""
    return Vec2(1.0 if holder.team == "home" else -1.0, 0.0)


def clearance_point(holder: PlayerState, distance_m: float = CLEARANCE_DISTANCE_M) -> Vec2:
    """Point visé d'un dégagement : `distance_m` droit devant, vers le but adverse, dans le terrain (direction : dette
    D-80). Au pied, `CLEARANCE_DISTANCE_M` ; de la tête, la portée que donne le choc (ticket v2-realisme/L57b)."""
    x = min(max(holder.position.x + clearance_direction(holder).x * distance_m, 0.0), PITCH_LENGTH_M)
    return Vec2(x, holder.position.y)


def foot_clearance_options(holder: PlayerState, players: list[PlayerState], mode: str | None,
                           seen_opponents: list[PlayerState] | None = None) -> list[Action]:
    """Dégagement au pied (lot v2-collectif/L43b, volet du 24/11/2026 du ticket fusionné `15c`) : un joueur de champ
    pressé (un adversaire à `possession.PRESSURE_RADIUS_M` ou moins) dans sa zone de construction (ses
    `bloc.BUILD_UP_ZONE_M`) peut envoyer le ballon loin devant, sans receveur. Même point et même valeur que le
    dégagement de la tête (`clearance_point`, `CLEARANCE_KEEP_SHARE`) : aucune constante nouvelle. La monnaie commune
    décide : il l'emporte quand garder le ballon près de son but coûte trop (perte devant sa surface, `loss_cost`).
    Contre au départ (ticket v2-realisme/L57b, DEC-249) : même règle et même probabilité que la relance longue
    (`launch_blocked`, `LAUNCH_BLOCK_PROBABILITY`) ; contré, le ballon est perdu sur place. Valeur réelle sur les vrais
    adversaires, valeur perçue sur `seen_opponents`."""
    from v2engine.bloc import BUILD_UP_ZONE_M  # import local : bloc importe restart, qui importe ce module
    if holder.poste == "GK" or _from_own_goal(holder.team, holder.position.x) >= BUILD_UP_ZONE_M \
            or pressure(holder, [p for p in players if p.team != holder.team]) == 0.0:
        return []
    point = clearance_point(holder)
    clear = option_value(holder, mode, CLEARANCE_KEEP_SHARE, danger(point, holder.team), point)

    def valued(opponents: list[PlayerState]) -> float:
        block = LAUNCH_BLOCK_PROBABILITY if launch_blocked(holder, point, opponents) else 0.0
        return (1.0 - block) * clear + block * option_value(holder, mode, 0.0, 0.0, holder.position)
    rivals = [p for p in players if p.team != holder.team]
    block = LAUNCH_BLOCK_PROBABILITY if launch_blocked(holder, point, rivals) else 0.0
    return [Action("clearance", valued(rivals), point=point, seen_value=None if seen_opponents is None else valued(seen_opponents),
                   cost=(1.0 - block) * loss_share(holder, mode, CLEARANCE_KEEP_SHARE, point)
                   + block * loss_share(holder, mode, 0.0, holder.position))]


def first_time_clearance(player: PlayerState, players: list[PlayerState], mode: str | None, ball_velocity: Vec2,
                         seen_opponents: list[PlayerState] | None = None) -> Action | None:
    """Dégagement de première d'un défenseur qui récupère ou intercepte près de son but, gêné (`format-court/03h`) : c'est ainsi que naissent
    la plupart des vrais dégagements (20 matchs SkillCorner : deux sur trois après une récupération ou une interception, durée médiane nulle).
    Il compare le dégager (`foot_clearance_options`) à le contrôler : chance de réussir le contrôle (`control_probability`), puis de ne pas
    être gêné quand il pourra jouer (`pressure_on_arrival` après `reception_delay_s`), dans la monnaie commune (`option_value`). Même erreur
    de jugement que pour toute décision (Decisions, Composure). `None` : il contrôle."""
    opponents = [p for p in players if p.team != player.team]
    kicks = foot_clearance_options(player, players, mode, seen_opponents)
    if not kicks:
        return None
    seen = opponents if seen_opponents is None else seen_opponents
    keep = control_probability(player, ball_velocity, opponents) * (
        1.0 - PRESSURE_KEEP_SHARE * pressure_on_arrival(player, seen, reception_delay_s(player, seen)))
    settle = option_value(player, mode, keep, danger(player.position, player.team), player.position)
    kick = kicks[0]
    wanted = kick.value if kick.seen_value is None else kick.seen_value
    error = perception_error(player, pressure(player, opponents))
    doubt = PERCEPTION.gauss(0.0, 1.0) * error * max(abs(wanted), abs(settle))
    return kick if wanted + doubt > settle else None


def in_own_half(player: PlayerState) -> bool:
    """`player` est dans sa moitié de terrain (`home` défend x = 0)."""
    return player.position.x < PITCH_LENGTH_M / 2.0 if player.team == "home" else player.position.x > PITCH_LENGTH_M / 2.0


def header_options(holder: PlayerState, options: list[Action], goal: Vec2, mode: str | None,
                   players: list[PlayerState], ball_velocity: Vec2, cushion: bool = True,
                   header_z_m: float = 0.0) -> list[Action]:
    """Options au contact de la tête (ticket v2-realisme/15c1) : le tir à `HEADER_SHOT_RANGE_M` au plus, les passes
    de première à `HEADER_PASS_RANGE_M` au plus deviennent des gestes de la tête ; conduites et passes après rotation
    restent, elles valent l'amorti (contrôle puis jeu au pied) ; un tir plus loin, une passe de première plus longue
    sont écartés (ni de la tête ni de première). Dans sa moitié, un dégagement en plus, valeur dans la monnaie
    commune : son équipe le récupère à l'arrivée avec `CLEARANCE_KEEP_SHARE`, sinon l'adversaire l'a là. Amorti : les
    options au pied supposent le ballon contrôlé ; leur valeur est pondérée par la chance de réussir le contrôle
    (`possession.control_probability`, même loi que la réception), le contrôle raté perdant le ballon sur place.
    Ticket v2-realisme/43i : l'amorti est joué en laissant descendre le ballon jusqu'à la poitrine (`match`) ; `cushion`
    faux (ballon disputé) : pas d'amorti ; hors de sa moitié, s'il n'a ni tir ni remise à portée, dernier recours : la
    remise de la tête la moins mauvaise, sans limite de distance (réserve A2 de l'expert : jamais de tir de la tête
    au-delà de `HEADER_SHOT_RANGE_M`) ; le dégagement reste dans sa moitié (un dégagement vers la ligne de but adverse y
    vaudrait le danger du but : 30 % des têtes d'attaquant au premier passage), sauf filet de sécurité sans aucun geste.
    Dégagement (ticket v2-realisme/L57b) : jugé là où le choc envoie le ballon depuis la hauteur du contact `header_z_m`
    (`possession.header_clearance_reach`), comme il est joué. Quand le choc ne peut pas envoyer le ballon vers l'avant
    (vitesse 0, DEC-250), pas de dégagement : le dernier recours est la remise, dans les deux moitiés ; sans remise
    possible, liste vide (il ne touche pas le ballon)."""
    cushioned = header_cushion(holder, players, mode, ball_velocity)
    kept = []
    for o in options:
        if o.kind == "shot" and holder.position.distance_to(goal) > HEADER_SHOT_RANGE_M:
            continue
        if o.kind == "pass" and o.one_touch and holder.position.distance_to(o.target.position) > HEADER_PASS_RANGE_M:
            continue
        if o.kind in ("take_on", "hook"):  # ni contournement ni crochet de la tête (04g, 04h) : il amortit d'abord
            continue
        if o.backheel:  # pas de talonnade de la tête (réserve A3 de l'expert) ; déviation vers l'arrière : 15c2
            continue
        if not header_gesture(o):  # amorti (laisser descendre, 43i), puis jeu au pied
            if not cushion:
                continue
            o = replace(o, value=cushioned(o.value), cost=-cushioned(-o.cost),
                        seen_value=None if o.seen_value is None else cushioned(o.seen_value))
        kept.append(o)
    speed, reach = header_clearance_reach(holder, clearance_direction(holder), ball_velocity, header_z_m)
    clears = speed > 0.0  # 0 : direction impossible pour le choc (`tete.header_max_speed_mps`), pas une vitesse (DEC-250)
    if not cushion and not kept and not (clears and in_own_half(holder)):  # disputé, ni tir ni remise à portée (43i)
        kept = [o for o in options if o.kind == "pass" and o.one_touch and not o.backheel]  # remise seulement (A2)
    if clears and (in_own_half(holder) or (not cushion and not kept)):  # disputé sans autre geste : il dégage
        point = clearance_point(holder, reach)
        value = option_value(holder, mode, CLEARANCE_KEEP_SHARE, danger(point, holder.team), point)
        kept.append(Action("clearance", value, point=point, cost=loss_share(holder, mode, CLEARANCE_KEEP_SHARE, point)))
    return sorted(kept, key=lambda a: a.value, reverse=True)


def header_cushion(holder: PlayerState, players: list[PlayerState], mode: str | None, ball_velocity: Vec2):
    """Pondération de l'amorti (ticket v2-realisme/15c1) : une option au pied, de valeur `v` ballon contrôlé, vaut
    `c x v - (1 - c) x perte sur place`, `c` la chance de réussir le contrôle (`possession.control_probability`).
    Appliquée aux valeurs réelles et perçues (`header_options`) et aux conduites perçues (`choose_action`, A1)."""
    opponents = [p for p in players if p.team != holder.team]
    control = control_probability(holder, ball_velocity, opponents)
    _, loss_weight = _TRANSITION_WEIGHTS[mode]
    missed = loss_weight * loss_cost(holder.position, holder.team)

    def cushioned(value: float) -> float:
        return control * value - (1.0 - control) * missed
    return cushioned


def header_gesture(action: Action) -> bool:
    """L'action choisie au contact de la tête se joue de la tête (tir, passe de première, dégagement) ; sinon amorti."""
    return action.kind in ("shot", "clearance") or (action.kind == "pass" and action.one_touch)


def counter_is_favorable(holder: PlayerState, players: list[PlayerState]) -> bool:
    """Contre-attaque jouable : adversaires de champ derrière le ballon (entre lui et le but visé) moins coéquipiers
    de champ devant lui, porteur exclu, au plus `COUNTER_MAX_EXCESS` (ticket v2-collectif/11)."""
    forward = 1.0 if holder.team == "home" else -1.0
    ahead = [p for p in players if p.poste != "GK" and p is not holder
             and forward * (p.position.x - holder.position.x) > 0.0]
    behind = sum(p.team != holder.team for p in ahead)
    return behind - (len(ahead) - behind) <= COUNTER_MAX_EXCESS


def choose_transition(holder: PlayerState, players: list[PlayerState]) -> str:
    """Choix du porteur qui vient de récupérer le ballon : le bon choix (contre-attaque si elle est jouable, sinon
    conservation) avec la probabilité donnée par Decisions, sinon l'autre."""
    best, other = (CONTRE_ATTAQUE, CONSERVATION) if counter_is_favorable(holder, players) else (CONSERVATION, CONTRE_ATTAQUE)
    return best if DECISION.random() < best_choice_probability(effective_rating(holder, "Decisions")) else other
