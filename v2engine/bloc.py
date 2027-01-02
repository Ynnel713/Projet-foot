"""Bloc de référence dynamique (ticket v2-collectif/04) : la place d'un joueur loin du ballon n'est plus sa position
de coup d'envoi mais une position de référence dans le bloc de son équipe. Le bloc suit le ballon (surtout dans la
longueur) et change de forme selon la situation de jeu perçue (ticket 03) : resserré sans ballon, étiré avec.

Deux attributs, en deux temps distincts (règle R2, docs/CARTE_ATTRIBUTS_V2.md) : Positioning calcule la place
(erreur de placement), puis Teamwork décide d'y retourner (écart toléré avant de se replacer).

Constantes validées par le propriétaire le 27/10/2026 (valeurs de départ, ajustables) :
- suivi du ballon : 63 % de son décalage au centre du terrain en longueur (50 % avant le `format-court/1.13`, DEC-400 ; lu
  sur de vrais matchs, 0,61 à 0,66), 30 % en largeur (Frencken et al. 2012 :
  le centre de l'équipe suit surtout le ballon dans la longueur ; parts exactes non trouvées), plages 30-70 % et 15-45 % ;
- forme sans ballon 32 x 40 m, avec ballon 42 x 46 m (longueur x largeur, joueurs de champ ; réel 31-46 x 35-48 m,
  bloc médian de la Coupe du monde 2022 à 27,2 x 40,1 m) ;
- Positioning, erreur de placement tirée toutes les 5 s : 99 -> 0,5 m, 55 -> 2 m, 11 -> 4 m (ordre de grandeur) ;
  depuis le ticket v2-realisme/L116, elle glisse d'un tirage au suivant au lieu de sauter (`glided_error`) ;
- Teamwork, écart toléré : 99 -> 2 m, 55 -> 5 m, 11 -> 9 m (ordre de grandeur) ;
- avec ballon, le bloc montait de 8 m vers le but adverse (`POSSESSION_ADVANCE_M`, 27/10/2026), sans règle sur la
  hauteur de sa dernière ligne : les centraux restaient près de leur gardien. Remplacé par le calage sur la ligne
  (ticket v2-realisme/09j, ci-dessous).

Hauteur de la dernière ligne avec ballon (ticket v2-realisme/09j, constantes validées par le propriétaire le 16/11/2026 ;
recalée sur 20 vrais matchs au `format-court/03a`) : comme sans ballon, le bloc
se cale sur la hauteur de sa dernière ligne, `H = 47 + 0,65 x (ballon - 52,5)` depuis son but, bornée entre 15 et 55 m.
Tout le bloc monte avec elle, les décalages des rôles (02d) à l'intérieur. Les corrections de la ligne sans ballon
(pression sur le porteur, attaquant adverse le plus avancé) ne s'appliquent pas : se protéger du contre relève de la
défense préventive (09g). Le retard de réaction au Teamwork faible (`line_lag_s`) s'applique.

Distances entre les lignes avec ballon (ticket v2-realisme/09e, constantes validées par le propriétaire le 16/11/2026 ;
réel avec ballon, SkillCorner, `docs/INDICATEURS_V2.md` : défense-milieu 13,7 m (11,1-16,6), milieu-attaque 14,3 m
(11,5-17,2), longueur 33,9 m) : lignes = moyenne des centraux (DC), des milieux axiaux (MDC, MC, MOC), des avant-centres
(BU), dans la forme avec ballon mise à l'échelle. Un écart défense-milieu hors de 10-15 m, ou milieu-attaque hors de
10-20 m, est ramené à la borne la plus proche : la ligne et tout ce qui est devant elle se déplacent, les joueurs entre
deux lignes sont étirés en proportion (décalages des rôles du 02d conservés). La dernière ligne reste sur `H` ; le bloc
avec ballon raccourcit en conséquence (il n'est pas remis à 42 m).

Hauteur de la ligne défensive sans ballon (ticket v2-collectif/05, revue par le ticket v2-collectif/23 le
28/10/2026) : le bloc se place pour que sa dernière ligne soit à la plus basse de deux hauteurs, jamais à moins
de 5 m de son but :
- 32 m de son but ballon au centre, suivant le ballon comme le bloc, jusqu'à 3,2 m de plus quand il est sur la touche
  (`format-court/1.13`, DEC-400 : lu sur 20 matchs SkillCorner) ; + 5 m si le porteur adverse est pressé (adversaire à moins de 3 m), - 5 m s'il est libre
  (le plus proche à 9 m ou plus), progressif entre les deux. Pendant le vol d'une passe adverse (ticket
  v2-realisme/L51b, DEC-061), la ligne garde la lecture faite sur le passeur au dernier pas où il avait le ballon,
  et relit au contrôle du receveur : pas de retour à une position « neutre » pendant le vol (0 sans lecture de la
  possession en cours) ;
- au plus 5 m AU-DESSUS de l'attaquant adverse le plus avancé (`offside.TRAP_DEPTH_M`), moins ce que l'attaquant
  gagne sur 30 m sur le défenseur le plus lent de la ligne (vitesses max, Pace : capacité, règle R5). Jusqu'au
  ticket 23, la ligne devait rester 2 m DERRIÈRE cet attaquant : sans hors-jeu c'était le seul garde-fou, et il
  interdisait le piège par construction. Le hors-jeu le remplace : la ligne peut monter au-dessus de l'attaquant,
  au risque d'être prise dans le dos (mesuré, ticket 23) ;
- jamais plus loin de son but que le ballon (ticket v2-realisme/L191, DEC-234, écart nul, aucune constante) : un
  attaquant derrière le ballon est toujours en jeu (loi 11), une ligne tenue devant le ballon ne piège personne et
  ouvre l'espace dans son dos ; la borne n'agit que lorsque le ballon est plus près du but que la ligne calculée ;
- la ligne monte en bloc, mais chaque défenseur la suit avec un retard d'autant plus grand que son Teamwork est
  faible (`line_lag_s`, dérivé de l'écart toléré : 99 -> 0 s, 55 -> 0,88 s, 11 -> 1,5 s). Le Positioning n'est pas relu ici : il agit déjà
  par l'erreur de placement du ticket 04, qui décale le défenseur de la ligne de la même façon. C'est la faille
  collective : un seul défenseur en retard remet tout le monde en jeu, puisque le hors-jeu se juge sur les
  positions réelles.

Place avec ballon propre au rôle (ticket v2-realisme/02d, constantes proposées par Claude le 06/11/2026 et validées
par délégation ; chiffres réels non trouvés, ordres de grandeur tactiques) : avec ballon, chaque joueur est décalé de
`ROLE_PLACE_WITH_BALL[rôle]` = (avance vers le but adverse, écart à l'axe vers la touche ; négatif = rentre) AVANT la
mise à l'échelle du bloc. La forme décalée sert aussi à mesurer le bloc avec ballon (centre, longueur, largeur) : les
rôles redistribuent les joueurs DANS le bloc 42 x 46 m déjà calibré, sans le déplacer ni l'agrandir (1 m de bloc en
plus = environ 1,4 tir par équipe, mesuré au ticket 04). Un rôle absent de la table, ou vide, ne bouge pas : le
comportement d'avant 02d.

Place sans ballon propre au rôle (ticket v2-realisme/02e, mêmes principes, table `ROLE_PLACE_WITHOUT_BALL`) : le bloc
sans ballon reste 32 x 40 m, calé sur la hauteur de sa dernière ligne. Les rôles redistribuent les joueurs dans ce
bloc ; personne ne passe derrière la dernière ligne de la forme de départ (`without_ball_place`), la ligne reste donc
celle des défenseurs. Le repli défensif propre à chaque rôle (qui suit son latéral, qui reste prêt à ressortir) en
découle ; la couverture et les zones arrivent au ticket 10.

Placement de construction (ticket v2-realisme/25b, constantes proposées par Claude et validées par le propriétaire le
17/11/2026 ; chiffres réels non trouvés, ordres de grandeur tactiques) : quand le ballon est au gardien, à un défenseur
dans ses 35 m (`BUILD_UP_ZONE_M`) ou que l'équipe a une sortie de but (pendant la passe qui en part aussi, jusqu'au
contrôle suivant), la place avec ballon reçoit en plus `ROLE_PLACE_BUILD_UP[rôle]` (avance, écart vers la touche), en
mètres sur le terrain, après la mise à l'échelle du bloc : les centraux s'ouvrent vers les angles de la surface, la
sentinelle ou le regista décroche dans l'axe, les latéraux montent et s'ouvrent, les relayeurs vont dans les
demi-espaces. Sous pressing haut (adversaires de champ dans nos 35 m : 2 ou moins, écartement complet ; 4 ou plus,
moitié ; linéaire entre), l'écart vers la touche est réduit : les joueurs restent plus près du porteur. Personne ne
s'ouvre à moins de 2 m de la touche. La hauteur de la dernière ligne (09j) n'est pas changée ; la place reste ensuite
tenue avec la tolérance du Teamwork (`replacement`).

Couverture de la profondeur (ticket v2-realisme/10c, constantes proposées par Claude et validées par délégation du
propriétaire le 19/11/2026 ; chiffres réels non trouvés, ordres de grandeur tactiques) : quand une passe en profondeur
est possible -- porteur adverse non pressé (aucun défenseur à `PRESSED_M` ou moins) et dernière ligne sans ballon à
`DEPTH_SPACE_M` = 25 m au moins de son but --, le défenseur de la dernière ligne de la forme de départ le plus éloigné
du ballon dans la largeur se place `DEPTH_DROP_M` = 3 m plus bas que la ligne, vers son but. Pas si un attaquant est
déjà au-delà de la ligne : le décalage ne remet jamais en jeu, à cet instant, un attaquant hors jeu (piège du ticket
23). Le défenseur retenu est lu dans `Bloc.depth_cover` (tracé, `MatchTrace.depth_covers`). Pendant le vol d'une passe
adverse (ticket v2-realisme/L51b, DEC-061), le couvreur désigné au départ reste en couverture, sans nouveau tirage ;
seules les conditions de l'espace (ligne à `DEPTH_SPACE_M` au moins, personne au-delà) sont relues : si l'une tombe, il
cesse et n'est pas remplacé avant le contrôle suivant.

Positioning en défense (ticket v2-attributs-contextes/04b, lot L15 ; constantes proposées par Claude le 07/12/2026 et
validées par délégation du propriétaire ; chiffres réels non trouvés, ordres de grandeur) :
- couverture de la profondeur lue (contexte « couverture de la profondeur », Positioning 0,6 et Anticipation 0,4) : le
  défenseur désigné ci-dessus ne recule que s'il lit la menace, chance 11 -> 40 %, 62 -> 65 %, 99 -> 90 %, un tirage par
  couvreur et par porteur, gardé quand le couvreur change de côté et revient (`depth_read_probability`) ; sinon il reste
  sur la ligne et `depth_cover` est vide ;
- placement sur une ligne de passe (contexte « placement sur une ligne de passe », mêmes poids) : en défense placée
  (pas en transition défensive : il revient d'abord dans le bloc), un joueur de champ sans rôle (tenue du bloc) dont la position est à `LANE_REACH_M` = 3 m ou moins de la ligne
  entre le porteur adverse et un receveur à `LANE_RANGE_M` = 8 à 30 m de lui, entre 20 et 80 % de cette ligne, peut aller
  s'y placer si ce point est à `LANE_FROM_PLACE_M` = 5 m ou moins de sa place dans le bloc (il ne quitte pas sa zone) :
  chance 11 -> 15 %, 62 -> 40 %, 99 -> 65 %, un tirage par défenseur, porteur et receveur (`lanes` ; tiré pour tout
  joueur de champ sans ballon, appliqué par la tenue du bloc seule) ; il y va comme à sa place, à l'allure que lui donne son écart (`replacement`, `return_share`, ticket v2-realisme/L119). La lecture de la passe en vol (`anticipation.
  pass_readers`) reste distincte : ici, la passe n'est pas encore partie.

Attaquant de pointe qui reste haut (ticket v2-realisme/09f, lot L01 ; constantes proposées par Claude et validées par
délégation du propriétaire le 04/12/2026 ; chiffres réels non trouvés, ordre de grandeur tactique) : sans ballon, un
seul joueur par équipe, l'attaquant de pointe (`Bloc.outlets`), ne descend pas sous `STAY_HIGH_MIN_M` = 45 m de son but.
C'est l'avant-centre (poste BU ou ATT) dont le rôle est marqué « reste haut » (`STAY_HIGH_ROLES` : avant-centre, buteur
axial, pivot) ; s'il y en a deux, le plus avancé de la formation de départ. Un « second attaquant » décroche : il n'est
pas retenu. La hauteur est en deçà de la ligne médiane : dans sa moitié de terrain, il n'est jamais hors jeu au moment
d'une passe (Loi 11). Il sort du bloc de 32 m seulement quand le bloc est bas ; la forme et la ligne des autres ne
changent pas. Mesure préalable (19 matchs, PC, 04/12/2026) : ballon à moins de 25 m de son but, il était sous 45 m un
quart du temps (médiane 51,5 m, 10e centile 37 m)."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from v2engine.attributes import success_probability
from v2engine.condition import effective_rating
from v2engine.contextes import COUVERTURE_DE_LA_PROFONDEUR, LIGNE_DE_PASSE, contextual_rating
from v2engine.geometry import PITCH_LENGTH_M, PITCH_WIDTH_M, Vec2, clamp_to_pitch
from v2engine.ball_state import BallState
from v2engine.couloirs import EXTERIEURS, lateral
from v2engine.flux import PLACEMENT
from v2engine.movement import PlayerState, reachable_speed_mps
from v2engine.offside import TRAP_DEPTH_M
from v2engine.restart import GOAL_KICK
from v2engine.situation import DEFENSE_PLACEE, DERNIER_TIERS, FINAL_THIRD_M, POSSESSION_INSTALLEE, TRANSITION_DEFENSIVE

if TYPE_CHECKING:
    from v2engine.perception_memory import PerceptionMemory

BLOCK_SHIFT = (0.63, 0.3)  # part du décalage du ballon suivie par le bloc : longueur, largeur
SHAPE_WITHOUT_BALL = (32.0, 40.0)  # longueur, largeur visées (m)
SHAPE_WITH_BALL = (42.0, 46.0)
POSITIONING_REDRAW_S = 5.0
# baseline, amplitude, min, max (inversés : bonne note = petite valeur, voir `_inverse`)
_POSITIONING_ERROR_M = (2.5, 2.0, 0.5, 4.0)
_TEAMWORK_TOLERANCE_M = (6.0, 4.0, 2.0, 9.0)
ARRIVAL_M = 1.0  # place atteinte à 1 m près (pas une constante produit : l'erreur de Positioning va de 0,5 à 4 m)
LINE_HEIGHT_M = 32.0  # dernière ligne, depuis son but, ballon au centre du terrain et porteur ni pressé ni libre
LINE_TOUCHLINE_M = 3.2  # elle se tient d'autant plus haut quand le ballon est sur la touche, en proportion de son écart à l'axe
# Avec ballon (ticket v2-realisme/09j, validées le 16/11/2026) : dernière ligne ballon au centre, suivi du ballon, plancher,
# plafond (2,5 m au-delà de la ligne médiane, atteint ballon à 40 m du but adverse). Recalés au `format-court/03a` sur 20 vrais
# matchs (SkillCorner) : le défenseur le plus reculé y est à 10 m derrière un ballon au centre, 3 m derrière un ballon à 22 m de son
# but, 17 m derrière un ballon à 67 m ; 40 et 0,5 le laissaient 4 m trop bas au centre.
LINE_HEIGHT_WITH_BALL_M = 47.0
LINE_BALL_FOLLOW = 0.65
LINE_MIN_WITH_BALL_M, LINE_MAX_WITH_BALL_M = 15.0, 55.0
PRESSURE_STEP_M = 5.0  # la ligne monte (porteur pressé) ou recule (porteur libre) d'autant
PRESSED_M, FREE_M = 3.0, 9.0  # distance du défenseur le plus proche au porteur : pressé en dessous, libre au-delà
CUSHION_RUN_M = 30.0  # rabaissement de la ligne quand elle est plus lente que l'attaquant le plus avancé
# Réaction de la ligne (ticket v2-collectif/23, directive « piège collectif » du 28/10/2026) : la ligne monte en
# bloc, mais un défenseur au Teamwork faible suit avec un retard -- c'est la faille qui laisse
# l'attaquant en jeu (le classique appel dans le dos d'une ligne qui monte). Retard maximal, à l'écart toléré maximal ; le
# retard dérive de l'écart toléré (ticket v2-realisme/L114) : 99 -> 0 s, 55 -> 0,88 s, 11 -> 1,5 s.
LINE_LAG_MAX_S = 1.5
# Coulissement sans ballon (ticket v2-realisme/10e, lot L02, validées par le propriétaire le 04/12/2026 : « oui », puis 50 %
# au lieu de 25 % côté opposé, « ok avec ta recommandation », pour que le bloc se resserre au lieu de seulement glisser) :
# part du décalage latéral du ballon suivie côté ballon (30 % pour tout le bloc avant), rentrée maximale du côté opposé
# vers le centre du bloc, ballon sur la touche ; fondu entre les deux côtés (pas une constante produit)
SLIDE_BALL_SIDE = 0.45
SLIDE_FAR_TUCK = 0.5
_SLIDE_BLEND_M = 10.0
_SLIDE_AXIS_M = 1.0  # un joueur du côté opposé ne rentre pas à moins de 1 m de l'axe du terrain (garde du ticket 04)
# Milieux axiaux sans ballon (`format-court/1.06`, lue sur 20 vrais matchs, `glissement_poste.py`) : ils glissent d'un bloc avec
# le ballon, des deux côtés (0,48 ; intervalle 0,47 à 0,50), sans se resserrer et sans rester de leur côté de l'axe ; côté ballon, la limite
# « pas au-delà du ballon » s'applique comme aux autres
MIDFIELD_SLIDE = 0.48
SLIDING_MIDFIELD = frozenset({"MDC", "MC", "MOC"})
DEPTH_SPACE_M = 25.0  # couverture de la profondeur (ticket v2-realisme/10c) : espace minimal derrière la ligne
DEPTH_DROP_M = 3.0  # recul du défenseur couvreur sous la ligne
# Positioning en défense (ticket v2-attributs-contextes/04b, lot L15) : courbes des deux contextes (baseline, amplitude,
# min, max : 11 -> min, 62 -> baseline, 99 -> max), portée et longueurs de la ligne de passe
_DEPTH_READ = (0.65, 0.25, 0.40, 0.90)
_LANE_READ = (0.40, 0.25, 0.15, 0.65)
LANE_REACH_M = 3.0
LANE_RANGE_M = (8.0, 30.0)
LANE_SPAN = (0.2, 0.8)  # part de la ligne porteur-receveur où le défenseur se place
LANE_FROM_PLACE_M = 5.0  # écart maximal du point de ligne à sa place dans le bloc (réserve C2 de la relecture)
_DEPTH_MARGIN_M = 5.0  # le bloc garde sa dernière ligne à 5 m de son but (marge de `formation`), pas une constante produit
_CENTER = Vec2(PITCH_LENGTH_M / 2.0, PITCH_WIDTH_M / 2.0)
# rôle -> (avance, écart à l'axe) en mètres sur la forme de départ, avec ballon. Les 20 rôles de `roles.ROLES` y
# figurent (un test le vérifie) : 0 = reste à sa place de départ.
ROLE_PLACE_WITH_BALL: dict[str, tuple[float, float]] = {
    "gardien": (0.0, 0.0), "défenseur central": (0.0, 0.0),
    "latéral": (5.0, 1.0), "latéral défensif": (-3.0, -2.0), "piston": (12.0, 4.0),
    "sentinelle": (-4.0, 0.0), "récupérateur": (-6.0, 0.0), "regista": (-4.0, 0.0),
    "milieu relayeur": (0.0, 0.0), "box to box": (4.0, 0.0), "mezzala": (2.0, 3.0),
    "meneur": (4.0, 0.0), "milieu offensif": (6.0, 0.0),
    "ailier de couloir": (8.0, 2.0), "ailier intérieur": (6.0, -8.0), "meneur excentré": (2.0, -5.0),
    "second attaquant": (-2.0, 0.0), "avant-centre": (3.0, 0.0), "buteur axial": (5.0, 0.0), "pivot": (-5.0, 0.0),
}
# Même table, sans ballon (ticket v2-realisme/02e, constantes proposées par Claude le 06/11/2026, validées par
# délégation ; chiffres réels non trouvés, ordres de grandeur tactiques). Les défenseurs ne bougent pas : leur ligne
# est celle du bloc (`Bloc.update`). Le piston, l'ailier de couloir et le récupérateur redescendent ; l'ailier
# intérieur et le meneur excentré restent plus hauts qu'eux ; les attaquants restent hauts, prêts à ressortir.
ROLE_PLACE_WITHOUT_BALL: dict[str, tuple[float, float]] = {
    "gardien": (0.0, 0.0), "défenseur central": (0.0, 0.0),
    "latéral": (0.0, -2.0), "latéral défensif": (0.0, -3.0), "piston": (-10.0, -3.0),
    "sentinelle": (-3.0, 0.0), "récupérateur": (-5.0, 0.0), "regista": (-2.0, 0.0),
    "milieu relayeur": (0.0, 0.0), "box to box": (-2.0, 0.0), "mezzala": (-2.0, -2.0),
    "meneur": (-2.0, 0.0), "milieu offensif": (-2.0, 0.0),
    "ailier de couloir": (-8.0, -2.0), "ailier intérieur": (-2.0, -5.0), "meneur excentré": (-3.0, -4.0),
    "second attaquant": (-2.0, 0.0), "avant-centre": (3.0, 0.0), "buteur axial": (5.0, 0.0), "pivot": (2.0, 0.0),
}
# Placement de construction (ticket v2-realisme/25b, validées le 17/11/2026) : rôle -> (avance, écart vers la touche) en
# mètres sur le terrain, ajoutés à la place avec ballon. Un rôle absent ne bouge pas.
ROLE_PLACE_BUILD_UP: dict[str, tuple[float, float]] = {
    "défenseur central": (0.0, 8.0), "sentinelle": (-6.0, 0.0), "regista": (-8.0, 0.0), "récupérateur": (-3.0, 0.0),
    "latéral": (6.0, 10.0), "latéral défensif": (3.0, 8.0), "piston": (0.0, 6.0),
    "milieu relayeur": (0.0, 4.0), "mezzala": (0.0, 4.0), "box to box": (0.0, 4.0),
}
BUILD_UP_ZONE_M = 35.0  # porteur défenseur dans ses 35 m ; pressing haut compté dans la même zone
BUILD_UP_BUILDERS = frozenset({"GK", "DC", "LB", "RB", "LWB", "RWB"})
BUILD_UP_PRESS_COUNT = (2, 4)  # adversaires de champ dans la zone : écartement complet jusqu'au 1er, réduit dès le 2nd
BUILD_UP_PRESS_SPREAD = 0.5  # part de l'écart vers la touche gardée sous pressing haut
BUILD_UP_TOUCHLINE_M = 2.0  # personne ne s'ouvre plus près de la touche
# Durée d'une bascule complète du placement de construction (C1, ticket v2-realisme/L133, DEC-021) : la part appliquée
# à la place de l'équipe glisse de 0 à 1 (et de 1 à 0), l'écartement vers sa cible à la même vitesse (DEC-023), au
# lieu de sauter. 11,7 m de
# décalage du latéral médian en 3 s : l'allure de possession la plus haute (environ 4 m/s). Choisie par le
# propriétaire le 12/12/2026 (« 3 s (Recommandé) »).
BUILD_UP_RAMP_S = 3.0
# Bornes des écarts entre lignes avec ballon (ticket v2-realisme/09e) et postes de chaque ligne
GAP_DEF_MID_M = (10.0, 15.0)
GAP_MID_ATT_M = (10.0, 20.0)
_LINE_POSTES = ({"DC"}, {"MDC", "MC", "MOC"}, {"BU"})
_ON_AXIS_M = 1.0  # parti à moins de 1 m de l'axe, pas de côté : seule l'avance s'applique
_WITHOUT_BALL = (DEFENSE_PLACEE, TRANSITION_DEFENSIVE)
# Attaquant de pointe (ticket v2-realisme/09f) : hauteur minimale sans ballon, depuis son but (en deçà de la ligne
# médiane : jamais hors jeu), rôles et postes qui restent hauts
STAY_HIGH_MIN_M = 45.0
STAY_HIGH_ROLES = frozenset({"avant-centre", "buteur axial", "pivot"})
STAY_HIGH_POSTES = frozenset({"BU", "ATT"})
# Largeur en possession (ticket v2-realisme/09b, lot L04 ; constantes proposées par Claude et retenues par délégation du
# propriétaire le 04/12/2026 ; chiffres réels non trouvés, ordres de grandeur tactiques) : en possession installée, le
# joueur de champ le plus large de la forme avec ballon, de chaque côté (`Bloc.wide`), tient le couloir extérieur : sa
# place de référence reste à `WIDTH_HOLD_M` au moins de l'axe (11 m de la touche, 2,84 m dans le couloir extérieur).
# 25 m proposés d'abord, ramenés à la demi-largeur de la forme avec ballon (`SHAPE_WITH_BALL`) avant toute mesure : ballon
# au centre, le bloc calibré n'est pas élargi (1 m de bloc = environ 1,4 tir par équipe, ticket 04) ; la règle n'agit que
# quand le bloc glisse vers le ballon et viderait le couloir opposé.
WIDTH_HOLD_M = 23.0
# Fondu de la règle au dernier tiers (réserve A1 de l'expert, 04/12/2026 ; proposé par Claude et retenu par délégation) :
# entière tant que le ballon est à moins de `FINAL_THIRD_M` (70 m) du but de l'équipe, elle s'efface linéairement sur
# `WIDTH_FADE_M` au-delà (nulle à 80 m), en possession installée comme au dernier tiers. Elle suit le ballon, pas la
# situation perçue : la place ne saute pas quand l'équipe passe au dernier tiers (seuil sans hystérésis).
WIDTH_FADE_M = 10.0
_HELD_SITUATIONS = (POSSESSION_INSTALLEE, DERNIER_TIERS)


def _progress(team: str, x: float) -> float:
    """Distance à son propre but, dans l'axe du terrain (domicile défend x = 0)."""
    return x if team == "home" else PITCH_LENGTH_M - x


def slide_offset(lateral: float, ball_offset: float) -> float:
    """Coulissement sans ballon (ticket 10e) : décalage en largeur ajouté à la place d'un joueur à `lateral` m du centre
    du bloc (positif d'un côté), ballon à `ball_offset` m de l'axe du terrain. Côté ballon, il suit le ballon à
    `SLIDE_BALL_SIDE` au lieu de `BLOCK_SHIFT[1]` ; côté opposé, il rentre vers le centre du bloc d'une part de son écart
    qui croît jusqu'à `SLIDE_FAR_TUCK`, ballon sur la touche. Entre -`_SLIDE_BLEND_M` et +`_SLIDE_BLEND_M` du centre, les
    deux effets se fondent (pas de saut d'un côté à l'autre)."""
    if ball_offset == 0.0:
        return 0.0
    side = max(-1.0, min(1.0, lateral * math.copysign(1.0, ball_offset) / _SLIDE_BLEND_M))  # +1 côté ballon, -1 opposé
    follow = (SLIDE_BALL_SIDE - BLOCK_SHIFT[1]) * ball_offset * max(side, 0.0)
    reach = min(abs(ball_offset) / _CENTER.y, 1.0)  # 0 ballon dans l'axe, 1 sur la touche
    tuck = -lateral * SLIDE_FAR_TUCK * reach * max(-side, 0.0)
    return follow + tuck


def builds_up(holder: PlayerState) -> bool:
    """Le porteur est-il dans sa zone de construction (ticket 25b) : gardien ou défenseur (`BUILD_UP_BUILDERS`) dans
    ses `BUILD_UP_ZONE_M` ? Lu aussi par la décision (relance courte ou longue, ticket v2-collectif/15a)."""
    return holder.poste in BUILD_UP_BUILDERS and _progress(holder.team, holder.position.x) < BUILD_UP_ZONE_M


def build_up_rivals(team: str, players: list[PlayerState]) -> int:
    """Adversaires de champ dans la zone de construction de `team` (ses `BUILD_UP_ZONE_M`), ticket 25b."""
    return sum(1 for p in players if p.team != team and p.poste != "GK"
               and _progress(team, p.position.x) < BUILD_UP_ZONE_M)


def build_up_pressed(holder: PlayerState, players: list[PlayerState]) -> bool:
    """Le porteur construit-il sous pressing (ticket v2-collectif/15b1) : dans sa zone de construction, avec au moins
    `BUILD_UP_PRESS_COUNT[0]` adversaires de champ dans cette zone (même seuil que le placement du ticket 25b) ?"""
    return builds_up(holder) and build_up_rivals(holder.team, players) >= BUILD_UP_PRESS_COUNT[0]


def _remember(history: list[tuple[float, float]], now_s: float, height: float) -> None:
    """Ajoute la hauteur de ligne du tick et oublie ce qui dépasse le plus long retard possible (`LINE_LAG_MAX_S`)."""
    history.append((now_s, height))
    while len(history) > 1 and now_s - history[0][0] > LINE_LAG_MAX_S:
        history.pop(0)


def _inverse(note: float, params: tuple[float, float, float, float]) -> float:
    baseline, amplitude, low, high = params
    return low + high - success_probability(note, baseline=baseline, amplitude=amplitude, min_prob=low, max_prob=high)


def positioning_error_m(player: PlayerState) -> float:
    return _inverse(effective_rating(player, "Positioning"), _POSITIONING_ERROR_M)


def glided_error(state: tuple[Vec2, Vec2, float], now_s: float, bound_m: float) -> Vec2:
    """Erreur de Positioning qui glisse du tirage précédent `a` au suivant `b` en `POSITIONING_REDRAW_S` (ticket
    v2-realisme/L116) : `cos(u·π/2)·a + sin(u·π/2)·b`, `u` allant de 0 à 1. Deux tirages indépendants et isotropes : le
    carré moyen de l'erreur est le même qu'avant à chaque instant, et la cible ne saute plus. Bornée à la borne des
    tirages (deux fois l'erreur moyenne, la même qu'avant) : sans elle, deux tirages proches de leur maximum et de même
    direction la porteraient jusqu'à √2 fois plus loin."""
    previous, following, drawn_s = state
    u = min(max((now_s - drawn_s) / POSITIONING_REDRAW_S, 0.0), 1.0)
    error = previous * math.cos(u * math.pi / 2.0) + following * math.sin(u * math.pi / 2.0)
    length = error.length()
    return error * (bound_m / length) if length > bound_m else error


def depth_read_probability(player: PlayerState) -> float:
    """Chance que le couvreur désigné lise la profondeur et recule (contexte « couverture de la profondeur », 04b)."""
    baseline, amplitude, low, high = _DEPTH_READ
    return success_probability(contextual_rating(player, COUVERTURE_DE_LA_PROFONDEUR), baseline=baseline,
                               amplitude=amplitude, min_prob=low, max_prob=high)


def lane_read_probability(player: PlayerState) -> float:
    """Chance qu'un défenseur près d'une ligne de passe aille s'y placer (contexte « placement sur une ligne de passe »,
    04b)."""
    baseline, amplitude, low, high = _LANE_READ
    return success_probability(contextual_rating(player, LIGNE_DE_PASSE), baseline=baseline, amplitude=amplitude,
                               min_prob=low, max_prob=high)


def lane_point(defender: Vec2, holder: Vec2, receivers: list[PlayerState]) -> tuple[str, Vec2] | None:
    """Ligne de passe la plus proche de `defender` (receveur, point de la ligne), parmi celles qu'il peut fermer : receveur
    à `LANE_RANGE_M` du porteur, point entre `LANE_SPAN` de la ligne, au plus `LANE_REACH_M` de lui (déjà dessus compris :
    il la tient) ; `None` sinon."""
    best: tuple[float, str, Vec2] | None = None
    for receiver in receivers:
        path = receiver.position - holder
        length = path.length()
        if not LANE_RANGE_M[0] <= length <= LANE_RANGE_M[1]:
            continue
        rel = defender - holder
        share = (rel.x * path.x + rel.y * path.y) / (length * length)
        if not LANE_SPAN[0] <= share <= LANE_SPAN[1]:
            continue
        point = holder + path * share
        gap = defender.distance_to(point)
        if gap <= LANE_REACH_M and (best is None or (gap, receiver.name) < best[:2]):
            best = (gap, receiver.name, point)
    return None if best is None else (best[1], best[2])


def teamwork_tolerance_m(player: PlayerState) -> float:
    """Écart qu'il tolère à sa place (Teamwork) : 99 -> 2 m, 55 -> 4 m, 11 -> 9 m. Lu pour l'étiquette « tenir sa place »
    (`holds_place`) et le retard de ligne (`line_lag_s`, L114) ; plus pour l'allure de retour depuis le ticket
    v2-realisme/L128 (`return_share`)."""
    return _inverse(effective_rating(player, "Teamwork"), _TEAMWORK_TOLERANCE_M)


def return_share(player: PlayerState, point: Vec2) -> float:
    """Loi de retour à la place (ticket v2-realisme/L119 ; distance du ticket v2-realisme/L128, option 3 et décision
    DEC-001 acceptées par le propriétaire le 12/12/2026) : part de son allure de retour (Work Rate,
    `defense.replacement_intensity`) selon son écart à sa place, min(1, écart / `ARRIVAL_M`). Plus de bande morte ni de
    point tenu : il suit sa place en continu, à pleine allure de retour jusqu'à 1 m d'elle, puis en proportion de
    l'écart. Teamwork n'y est plus lu (double comptage avec Work Rate mesuré au L126) : son décrochage quand la place
    glisse vient de sa montée en vitesse (Acceleration). Teamwork garde l'étiquette `holds_place` et le retard de ligne
    (`line_lag_s`, L114)."""
    return min(1.0, player.position.distance_to(point) / ARRIVAL_M)


def return_time_s(player: PlayerState, distance_m: float, speed_mps: float) -> float:
    """Temps pour revenir à `ARRIVAL_M` de sa place depuis `distance_m`, à l'allure réellement exécutée par la loi de
    retour (`return_share`) quand sa pleine allure de retour vaut `speed_mps` (ticket v2-realisme/L105, réserve A1 de
    l'expert au L119) : pleine allure jusqu'à `ARRIVAL_M` (ticket v2-realisme/L128), donc (écart - `ARRIVAL_M`) / allure.
    Sans constante nouvelle ; l'accélération et le freinage sont ignorés, comme avant. `player` est gardé pour les
    appelants."""
    if distance_m <= ARRIVAL_M:
        return 0.0
    return (distance_m - ARRIVAL_M) / speed_mps


def holds_place(player: PlayerState, point: Vec2) -> bool:
    """Étiquette seulement (sondes, écran ; ticket v2-realisme/L119) : « tenir sa place » tant que son écart reste sous
    sa tolérance, « se replacer » au-delà ; ni la cible ni l'allure ne sautent au passage."""
    return player.position.distance_to(point) <= teamwork_tolerance_m(player)


def line_lag_s(player: PlayerState) -> float:
    """Retard avec lequel `player` suit la montée de sa ligne : il dérive de l'écart qu'il tolère à sa place, seule
    lecture de Teamwork pour l'écart du joueur à la ligne (ticket v2-realisme/L114, décision du propriétaire) ; 0 s
    pour l'écart minimal, `LINE_LAG_MAX_S` pour l'écart maximal, proportionnel entre les deux (99 -> 0 s, 62 -> 0,64 s,
    55 -> 0,88 s, 11 -> 1,5 s). L'écart de placement dû au Positioning est déjà tiré par `target` (ticket 04), et un
    défenseur décalé joue lui aussi l'attaquant en jeu -- deux effets distincts, un attribut chacun (règles R1 et R2
    de la carte)."""
    low, high = _TEAMWORK_TOLERANCE_M[2], _TEAMWORK_TOLERANCE_M[3]
    return (teamwork_tolerance_m(player) - low) / (high - low) * LINE_LAG_MAX_S


@dataclass
class _Shape:
    center: Vec2  # centre de la formation de départ (moyenne des joueurs de champ)
    length: float
    width: float
    back: float  # écart en x au centre du joueur de plus petit x (négatif)
    front: float  # écart en x au centre du joueur de plus grand x (positif)


def with_ball_line(team: str, ball_x: float) -> float:
    """Hauteur de la dernière ligne avec ballon, depuis son but (ticket v2-realisme/09j)."""
    height = LINE_HEIGHT_WITH_BALL_M + (_progress(team, ball_x) - _CENTER.x) * LINE_BALL_FOLLOW
    return min(max(height, LINE_MIN_WITH_BALL_M), LINE_MAX_WITH_BALL_M)


def with_ball_place(player: PlayerState) -> Vec2:
    """Place de départ du joueur décalée selon son rôle, pour le jeu avec ballon (ticket 02d)."""
    return _role_place(player, ROLE_PLACE_WITH_BALL)


def deepest_x(shape: _Shape, team: str) -> float:
    """Abscisse de la dernière ligne de la forme de départ (celle des défenseurs)."""
    return shape.center.x + (shape.back if team == "home" else shape.front)


def without_ball_place(player: PlayerState, deepest: float) -> Vec2:
    """Place de départ décalée selon son rôle, pour le jeu sans ballon (ticket 02e). Personne ne passe derrière la
    dernière ligne de la forme de départ (`deepest`) : un piston ou un récupérateur qui redescend rejoint la ligne
    des défenseurs, il ne la recule pas."""
    place = _role_place(player, ROLE_PLACE_WITHOUT_BALL)
    return Vec2(max(place.x, deepest) if player.team == "home" else min(place.x, deepest), place.y)


# Expression du style (chantier v2-styles-joueurs, ticket 02 ; proposée par Claude et retenue par délégation du
# propriétaire, 03/12/2026) : les décalages de place du rôle sont multipliés par STYLE_EXPRESSION_BASE + (1 -
# STYLE_EXPRESSION_BASE) x intensité du style, soit 1 pour un joueur médian (tables inchangées), 0,625 au minimum
# d'intensité (0,25), 1,5 au maximum (2) : « si pas de point fort l'effet du style sera juste amoindri. Inversement si
# les points forts sont très marqués cela devra aussi se ressentir » (propriétaire, 05/12/2026). Atténué plutôt que
# l'intensité brute : un piston au maximum monte de 18 m au lieu de 12, pas de 24.
STYLE_EXPRESSION_BASE = 0.5


def style_expression(player: PlayerState) -> float:
    """Facteur appliqué aux décalages de place du rôle de `player` selon l'intensité de son style."""
    return STYLE_EXPRESSION_BASE + (1.0 - STYLE_EXPRESSION_BASE) * player.style_intensity


def _role_place(player: PlayerState, table: dict[str, tuple[float, float]]) -> Vec2:
    ahead, wide = table.get(player.role, (0.0, 0.0))
    k = style_expression(player)
    ahead, wide = ahead * k, wide * k
    start = player.home_target
    forward = 1.0 if player.team == "home" else -1.0
    side = start.y - _CENTER.y
    if abs(side) > _ON_AXIS_M:  # vers la touche de son côté (ou vers l'axe, sans le franchir)
        side = math.copysign(max(abs(side) + wide, 0.0), side)
        return Vec2(start.x + forward * ahead, _CENTER.y + side)
    return Vec2(start.x + forward * ahead, start.y)


def _depth(shape: _Shape, team: str, place: Vec2, sx: float) -> float:
    """Distance, mise à l'échelle, d'une place de la forme à sa dernière ligne, vers le but adverse."""
    return ((place.x - (shape.center.x + shape.back)) if team == "home" else (shape.center.x + shape.front - place.x)) * sx


def line_gap_knots(players: list[PlayerState], shape: _Shape, team: str) -> tuple[tuple[float, float, int], ...]:
    """Ticket v2-realisme/09e : un point de passage par ligne présente (profondeur de la ligne avant, après, indice de la
    ligne dans `_LINE_POSTES`) qui ramène les écarts entre les lignes de la forme avec ballon dans leurs bornes. Une
    ligne absente (pas de BU, par exemple) n'est pas contrainte."""
    sx = SHAPE_WITH_BALL[0] / shape.length if shape.length > 0 else 1.0
    levels = []
    for postes in _LINE_POSTES:
        depths = [_depth(shape, team, with_ball_place(p), sx) for p in players if p.poste in postes]
        levels.append(sum(depths) / len(depths) if depths else None)
    knots: list[tuple[float, float, int]] = []
    for index, (level, bounds) in enumerate(zip(levels, (None, GAP_DEF_MID_M, GAP_MID_ATT_M))):
        if level is None:
            continue
        if not knots:
            moved = level
        elif bounds is None or level <= knots[-1][0]:
            moved = knots[-1][1] + (level - knots[-1][0])
        else:
            moved = knots[-1][1] + min(max(level - knots[-1][0], bounds[0]), bounds[1])
        knots.append((level, moved, index))
    return tuple(knots)


def remap_depth(knots: tuple[tuple[float, float, int], ...], depth: float, poste: str = "") -> float:
    """Profondeur après correction des écarts. Un joueur d'une ligne suit sa ligne d'un bloc (la moyenne de la ligne
    tombe sur sa cible) ; les autres : identité avant la première ligne, linéaire entre deux lignes, décalage de la
    dernière ligne au-delà."""
    for level, moved, index in knots:
        if poste in _LINE_POSTES[index]:
            return depth + (moved - level)
    if not knots or depth <= knots[0][0]:
        return depth if not knots else depth + (knots[0][1] - knots[0][0])
    for (a, a2, _), (b, b2, _) in zip(knots, knots[1:]):
        if depth <= b:
            return a2 + (depth - a) * (b2 - a2) / (b - a) if b > a else b2
    return depth + (knots[-1][1] - knots[-1][0])


def _build_up_place(player: PlayerState, x: float, y: float, spread: float) -> tuple[float, float]:
    """Place avec ballon (x, y) décalée pour la construction (ticket 25b) : avance vers le but adverse, écart vers la
    touche de son côté (réduit par `spread`, jamais à moins de BUILD_UP_TOUCHLINE_M de la touche, jamais vers l'axe).
    Le côté est celui de sa place de départ, comme `_role_place` (ticket v2-realisme/L133, DEC-022) : un central que le
    bloc fait glisser de l'autre côté de l'axe s'écarte toujours vers sa touche. Parti dans l'axe (à moins de 1 m), il
    ne s'écarte pas."""
    ahead, wide = ROLE_PLACE_BUILD_UP.get(player.role, (0.0, 0.0))
    k = style_expression(player)
    ahead, wide = ahead * k, wide * k
    x += ahead * (1.0 if player.team == "home" else -1.0)
    start = player.home_target.y - _CENTER.y
    if abs(start) > _ON_AXIS_M and wide:
        sign = math.copysign(1.0, start)
        toward = (y - _CENTER.y) * sign  # distance à l'axe, comptée vers sa touche (négative de l'autre côté)
        limit = max(toward, _CENTER.y - BUILD_UP_TOUCHLINE_M)
        y = _CENTER.y + sign * min(toward + wide * spread, limit)
    return x, y


def _shape_of(pts: list[Vec2]) -> _Shape:
    xs, ys = [p.x for p in pts], [p.y for p in pts]
    cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
    return _Shape(Vec2(cx, cy), max(xs) - min(xs), max(ys) - min(ys), min(xs) - cx, max(xs) - cx)


@dataclass
class Bloc:
    """Forme de départ de chaque équipe (`from_players`), erreurs de placement en cours et joueurs en train de se
    replacer."""
    shapes: dict[str, _Shape]
    # forme de départ décalée par les rôles (ticket 02d) : sert au bloc avec ballon ; égale à `shapes` sans rôle
    shapes_ball: dict[str, _Shape] = field(default_factory=dict)
    shapes_low: dict[str, _Shape] = field(default_factory=dict)  # idem sans ballon (ticket 02e)
    # joueur -> (tirage précédent, tirage suivant, instant du tirage précédent) : l'erreur glisse de l'un à l'autre (L116)
    errors: dict[str, tuple[Vec2, Vec2, float]] = field(default_factory=dict)
    lines: dict[str, float] = field(default_factory=dict)  # équipe -> hauteur de sa dernière ligne sans ballon (`update`)
    # équipe -> (instant, hauteur) : courte mémoire de la ligne, pour que chaque défenseur la suive avec son
    # propre retard (`line_lag_s`, ticket v2-collectif/23)
    line_history: dict[str, list[tuple[float, float]]] = field(default_factory=dict)
    # même chose avec ballon (ticket v2-realisme/09j) : hauteur de la dernière ligne et sa courte mémoire
    lines_ball: dict[str, float] = field(default_factory=dict)
    line_history_ball: dict[str, list[tuple[float, float]]] = field(default_factory=dict)
    gap_knots: dict[str, tuple[tuple[float, float, int], ...]] = field(default_factory=dict)  # écarts entre lignes (09e)
    # équipe en construction -> part de l'écartement gardée (1 sans pressing, 0,5 sous pressing haut), ticket 25b
    build_up: dict[str, float] = field(default_factory=dict)
    # placement de construction appliqué (ticket v2-realisme/L133) : équipe -> part (0 à 1) et écartement effectif, qui
    # glissent vers la phase en `BUILD_UP_RAMP_S` ; instant de la dernière mise à jour
    build_up_share: dict[str, float] = field(default_factory=dict)
    build_up_spread: dict[str, float] = field(default_factory=dict)
    _build_up_clock: float | None = None
    depth_cover: dict[str, str] = field(default_factory=dict)  # équipe -> défenseur qui couvre la profondeur (10c)
    # équipe sans ballon -> terme de pression lu sur le porteur adverse de la possession en cours, tenu pendant le vol de
    # sa passe (ticket v2-realisme/L51b) ; oublié hors possession adverse
    release_pressure: dict[str, float] = field(default_factory=dict)
    outlets: dict[str, str] = field(default_factory=dict)  # équipe -> attaquant de pointe qui reste haut (09f)
    # équipe -> (joueur qui tient le couloir extérieur gauche, puis droit) en possession installée (ticket 09b)
    wide: dict[str, tuple[str, str]] = field(default_factory=dict)
    # Positioning en défense (ticket v2-attributs-contextes/04b) : (équipe, couvreur, porteur) -> lu ; joueur -> point
    # de la ligne de passe qu'il ferme ; (défenseur, porteur, receveur) -> lu ; oubliés quand le porteur change
    depth_reads: dict[tuple[str, str, str], bool] = field(default_factory=dict)
    lanes: dict[str, Vec2] = field(default_factory=dict)
    lane_reads: dict[tuple[str, str, str], bool] = field(default_factory=dict)

    @classmethod
    def from_players(cls, players: list[PlayerState]) -> Bloc:
        shapes, shapes_ball, shapes_low, outlets, wide = {}, {}, {}, {}, {}
        for team in {p.team for p in players}:
            forwards = [p for p in players if p.team == team and p.poste in STAY_HIGH_POSTES and p.role in STAY_HIGH_ROLES]
            if forwards:  # le plus avancé de la formation de départ, puis l'ordre des noms (ticket 09f)
                outlets[team] = min(forwards, key=lambda p: (-_progress(team, p.home_target.x), p.name)).name
            field_players = [p for p in players if p.team == team and p.poste != "GK"]
            if not field_players:  # équipe sans joueur de champ : pas de bloc, chacun garde sa place de départ
                continue
            shapes[team] = _shape_of([p.home_target for p in field_players])
            shapes_ball[team] = _shape_of([with_ball_place(p) for p in field_players])
            deepest = deepest_x(shapes[team], team)
            shapes_low[team] = _shape_of([without_ball_place(p, deepest) for p in field_players])
            if len(field_players) >= 2:  # les plus larges de la forme avec ballon, puis l'ordre des noms (ticket 09b)
                side = {p.name: lateral(team, with_ball_place(p).y) for p in field_players}
                left = min(field_players, key=lambda p: (side[p.name], p.name)).name
                # jamais le même joueur des deux côtés (réserve A5 de l'expert : écarts tous égaux)
                right = min((p for p in field_players if p.name != left), key=lambda p: (-side[p.name], p.name)).name
                wide[team] = (left, right)
        knots = {team: line_gap_knots([p for p in players if p.team == team], shape, team)
                 for team, shape in shapes_ball.items()}
        return cls(shapes, shapes_ball, shapes_low, gap_knots=knots, outlets=outlets, wide=wide)

    def width_lane(self, player: PlayerState) -> int | None:
        """Couloir extérieur que `player` tient en possession installée (indice de `couloirs.LANES`), ou None (ticket
        09b)."""
        pair = self.wide.get(player.team)
        if pair is None or player.name not in pair:
            return None
        return EXTERIEURS[pair.index(player.name)]

    def update(self, players: list[PlayerState], ball: BallState, now_s: float = 0.0,
               memory: PerceptionMemory | None = None) -> None:
        """Hauteur de la dernière ligne de chaque équipe, sans ballon et avec ballon (une fois par tick). `memory` :
        mémoire de perception (ticket v2-realisme/08e) : l'attaquant le plus avancé est celui que le défenseur le plus bas
        de l'équipe (celui qui cale la ligne) perçoit comme tel, à la place où il le perçoit : une course dans son dos qu'il
        n'a pas vue ne fait pas redescendre la ligne. Sans mémoire : les vraies positions."""
        holder = next((p for p in players if p.name == ball.holder), None) if ball.holder else None
        # passe en vol : son receveur visé, qui ne sert qu'à reconnaître une passe adverse (ticket v2-realisme/L51b)
        receiver = next((p for p in players if p.name == ball.receiver), None) \
            if holder is None and ball.receiver and ball.last_pass_team is not None else None
        self._update_build_up(players, ball, holder)
        self._ramp_build_up(now_s)
        for team in self.shapes:
            self.lines_ball[team] = with_ball_line(team, ball.position.x)  # ticket v2-realisme/09j
            _remember(self.line_history_ball.setdefault(team, []), now_s, self.lines_ball[team])
            own = [p for p in players if p.team == team and p.poste != "GK"]
            rivals = [p for p in players if p.team != team and p.poste != "GK"]
            if not own or not rivals:
                self.lines.pop(team, None)
                continue
            height = LINE_HEIGHT_M + (_progress(team, ball.position.x) - _CENTER.x) * BLOCK_SHIFT[0] \
                + LINE_TOUCHLINE_M * abs(ball.position.y - _CENTER.y) / _CENTER.y
            # passe adverse en vol (ticket v2-realisme/L51b, DEC-061) : la ligne garde la lecture faite sur le passeur
            in_flight = receiver is not None and receiver.team != team and ball.last_pass_team == receiver.team
            if holder is not None and holder.team != team:
                gap = min(p.position.distance_to(holder.position) for p in own)
                free = min(max((gap - PRESSED_M) / (FREE_M - PRESSED_M), 0.0), 1.0)  # 0 pressé, 1 libre
                self.release_pressure[team] = PRESSURE_STEP_M * (1.0 - 2.0 * free)
                height += self.release_pressure[team]
            elif in_flight:
                height += self.release_pressure.get(team, 0.0)
            else:  # ballon libre hors passe, à l'équipe ou mort : plus de possession adverse en cours
                self.release_pressure.pop(team, None)
            if memory is None:
                deepest = max(rivals, key=lambda p: -_progress(team, p.position.x))  # attaquant le plus près de notre but
                deepest_x = deepest.position.x
            else:  # tel que le défenseur le plus bas le perçoit
                anchor = min(own, key=lambda p: _progress(team, p.position.x))
                where = {p.name: memory.perceived_position(anchor, p.name, now_s).x for p in rivals}
                deepest = max(rivals, key=lambda p: -_progress(team, where[p.name]))
                deepest_x = where[deepest.name]
            back = min(_progress(team, p.home_target.x) for p in own)
            # ligne la plus basse de la forme de départ (bandes espacées d'au moins 10 m : 1 m de tolérance suffit)
            slowest = min(reachable_speed_mps(p) for p in own if _progress(team, p.home_target.x) <= back + 1.0)
            gain = max(0.0, 1.0 - slowest / reachable_speed_mps(deepest)) * CUSHION_RUN_M
            # ticket 23 : la ligne peut se tenir jusqu'à TRAP_DEPTH_M au-dessus de l'attaquant le plus avancé ;
            # si elle est plus lente que lui, le gain de vitesse la fait redescendre (critère Pace du ticket 05).
            # Vitesses atteignables à cet instant (ticket v2-realisme/L08a) : une dernière ligne fatiguée recule.
            # ticket v2-realisme/L191 (DEC-234) : la ligne ne se tient jamais plus loin de son but que le ballon (loi 11 :
            # un attaquant derrière le ballon est toujours en jeu, une ligne au-dessus du ballon ne piège personne).
            height = min(height, _progress(team, deepest_x) + TRAP_DEPTH_M - gain, _progress(team, ball.position.x))
            self.lines[team] = max(height, _DEPTH_MARGIN_M)
            _remember(self.line_history.setdefault(team, []), now_s, self.lines[team])
            # couverture de la profondeur (ticket v2-realisme/10c) : porteur adverse non pressé, espace dans le dos,
            # personne au-delà de la ligne ; le défenseur de la dernière ligne le plus éloigné du ballon dans la largeur
            # pendant le vol d'une passe adverse, le couvreur désigné au départ reste, sans nouveau tirage, tant que
            # l'espace existe (ticket v2-realisme/L51b) ; s'il cesse, personne ne le remplace avant le contrôle suivant
            kept = self.depth_cover.pop(team, None)
            space = self.lines[team] >= DEPTH_SPACE_M and _progress(team, deepest_x) >= self.lines[team]
            if in_flight and kept is not None and space:
                self.depth_cover[team] = kept
            elif holder is not None and holder.team != team and gap > PRESSED_M and space:
                last = [p for p in own if _progress(team, p.home_target.x) <= back + 1.0]
                far = max(last, key=lambda p: abs(p.position.y - ball.position.y))
                key = (team, far.name, holder.name)
                if key not in self.depth_reads:  # un tirage par couvreur et porteur (04b)
                    self.depth_reads = {k: v for k, v in self.depth_reads.items() if k[2] == holder.name}
                    self.depth_reads[key] = PLACEMENT.random() < depth_read_probability(far)
                if self.depth_reads[key]:
                    self.depth_cover[team] = far.name
        self._update_lanes(players, holder)

    def _update_lanes(self, players: list[PlayerState], holder: PlayerState | None) -> None:
        """Lignes de passe fermées par les joueurs de champ de l'équipe sans ballon (ticket v2-attributs-contextes/04b) :
        la plus proche de chacun (`lane_point`), s'il l'a lue (un tirage par défenseur, porteur et receveur). Ballon en vol,
        libre ou à un gardien : aucune."""
        self.lanes.clear()
        if holder is None or holder.poste == "GK":
            self.lane_reads.clear()
            return
        if any(key[1] != holder.name for key in self.lane_reads):
            self.lane_reads = {key: read for key, read in self.lane_reads.items() if key[1] == holder.name}
        receivers = [p for p in players if p.team == holder.team and p.name != holder.name and p.poste != "GK"]
        for defender in players:
            if defender.team == holder.team or defender.poste == "GK" \
                    or self.depth_cover.get(defender.team) == defender.name:
                continue
            lane = lane_point(defender.position, holder.position, receivers)
            if lane is None:
                continue
            key = (defender.name, holder.name, lane[0])
            if key not in self.lane_reads:
                self.lane_reads[key] = PLACEMENT.random() < lane_read_probability(defender)
            if self.lane_reads[key]:
                self.lanes[defender.name] = lane[1]

    def _update_build_up(self, players: list[PlayerState], ball: BallState, holder: PlayerState | None) -> None:
        """Phase de construction de chaque équipe (ticket 25b) et écartement gardé selon le pressing adverse. Ballon en vol
        ou libre, hors remise : la phase continue jusqu'au contrôle suivant."""
        if ball.restart is not None:
            building = ball.restart.team if ball.restart.kind == GOAL_KICK else None
        elif holder is not None:
            building = holder.team if builds_up(holder) else None
        else:
            building = next(iter(self.build_up), None)
        self.build_up.clear()
        if building is None:
            return
        rivals = build_up_rivals(building, players)
        low, high = BUILD_UP_PRESS_COUNT
        pressed = min(max((rivals - low) / (high - low), 0.0), 1.0)
        self.build_up[building] = 1.0 - pressed * (1.0 - BUILD_UP_PRESS_SPREAD)

    def _ramp_build_up(self, now_s: float) -> None:
        """Part du placement de construction appliquée à chaque équipe (ticket v2-realisme/L133, DEC-021) : elle avance
        vers 1 pendant la phase, vers 0 hors phase, d'une bascule complète en `BUILD_UP_RAMP_S` ; l'écartement effectif
        avance vers celui de la phase à la même vitesse (1 / `BUILD_UP_RAMP_S` par seconde, DEC-023 : la place bouge
        alors au plus de l'écart du rôle / `BUILD_UP_RAMP_S` m/s, quelle qu'en soit la cause) et reste figé pendant
        l'extinction. Le premier appel ne fait que poser l'horloge."""
        dt = 0.0 if self._build_up_clock is None else max(now_s - self._build_up_clock, 0.0)
        self._build_up_clock = now_s
        step = dt / BUILD_UP_RAMP_S
        for team in set(self.build_up) | set(self.build_up_share):
            share = self.build_up_share.get(team, 0.0)
            target = self.build_up.get(team)
            if target is not None:
                if share <= 0.0:  # forme qui s'installe : son écartement part de celui de la phase
                    self.build_up_spread[team] = target
                else:
                    spread = self.build_up_spread.get(team, target)
                    gap = step
                    self.build_up_spread[team] = min(max(target, spread - gap), spread + gap)
                share = min(share + step, 1.0)
            else:
                share = max(share - step, 0.0)
            if share > 0.0:
                self.build_up_share[team] = share
            else:
                self.build_up_share.pop(team, None)
                self.build_up_spread.pop(team, None)

    def in_build_up(self, team: str) -> bool:
        """L'équipe est-elle en phase de construction (ticket 25b) ?"""
        return team in self.build_up

    def _line_for(self, player: PlayerState, now_s: float, with_ball: bool = False) -> float | None:
        """Hauteur de ligne telle que `player` la perçoit : la ligne d'il y a `line_lag_s(player)` secondes. `with_ball` :
        la ligne avec ballon (ticket v2-realisme/09j)."""
        line = (self.lines_ball if with_ball else self.lines).get(player.team)
        if line is None:
            return None
        history = (self.line_history_ball if with_ball else self.line_history).get(player.team)
        lag = line_lag_s(player)
        if not history or lag <= 0.0:
            return line
        wanted = now_s - lag
        seen = history[0][1]
        for instant, value in history:
            if instant <= wanted:
                seen = value
            else:
                break
        return seen

    def reference(self, player: PlayerState, ball: Vec2, situation: str, now_s: float = 0.0) -> Vec2:
        """Place du joueur dans le bloc, sans l'erreur de Positioning. Le gardien garde sa place de départ.
        `now_s` sert au retard de réaction (`line_lag_s`) : sans lui (0.0), un joueur au Teamwork faible voit la
        ligne de l'entrée la plus ancienne de l'historique au lieu de la ligne courante -- passer l'instant du tick
        dans le moteur, la valeur par défaut ne sert qu'aux tests sans historique."""
        shape = self.shapes.get(player.team)
        if shape is None or player.poste == "GK":
            return player.home_target
        with_ball = situation not in _WITHOUT_BALL
        start, anchor = player.home_target, shape.center  # le bloc reste centré sur le centre de la forme de départ
        if with_ball:  # place décalée par le rôle, et forme mesurée sur ces places (ticket 02d)
            shape, start = self.shapes_ball.get(player.team, shape), with_ball_place(player)
        elif player.team in self.shapes_low:  # idem sans ballon (ticket 02e)
            start = without_ball_place(player, deepest_x(shape, player.team))
            shape = self.shapes_low[player.team]
        length, width = SHAPE_WITH_BALL if with_ball else SHAPE_WITHOUT_BALL
        sx = length / shape.length if shape.length > 0 else 1.0
        sy = width / shape.width if shape.width > 0 else 1.0
        cx = anchor.x + (ball.x - _CENTER.x) * BLOCK_SHIFT[0]
        cy = anchor.y + (ball.y - _CENTER.y) * BLOCK_SHIFT[1]
        line = self._line_for(player, now_s, with_ball)
        if with_ball and line is None:  # pas encore de mise à jour (scène de test) : la ligne du ballon donné
            line = with_ball_line(player.team, ball.x)
        if line is not None:  # le bloc se cale sur la hauteur de sa dernière ligne : sans ballon (ticket 05), avec (09j)
            cx = line - shape.back * sx if player.team == "home" else PITCH_LENGTH_M - line - shape.front * sx
        # la forme entière reste sur le terrain, ses lignes extrêmes à 5 m au moins de chaque ligne de but
        cx = min(max(cx, _DEPTH_MARGIN_M - shape.back * sx), PITCH_LENGTH_M - _DEPTH_MARGIN_M - shape.front * sx)
        offset = start - shape.center
        x = cx + offset.x * sx
        if not with_ball and self.depth_cover.get(player.team) == player.name:  # couverture de la profondeur (10c)
            x += -DEPTH_DROP_M if player.team == "home" else DEPTH_DROP_M
        if not with_ball and self.outlets.get(player.team) == player.name:  # attaquant de pointe (ticket 09f)
            x = max(x, STAY_HIGH_MIN_M) if player.team == "home" else min(x, PITCH_LENGTH_M - STAY_HIGH_MIN_M)
        knots = self.gap_knots.get(player.team) if with_ball else None
        if knots:  # écarts entre les lignes ramenés dans leurs bornes (ticket 09e)
            depth = _depth(shape, player.team, start, sx)
            x += (remap_depth(knots, depth, player.poste) - depth) * (1.0 if player.team == "home" else -1.0)
        y = cy + offset.y * sy
        if not with_ball:  # coulissement (ticket v2-realisme/10e)
            before = y - _CENTER.y
            midfield = player.poste in SLIDING_MIDFIELD
            y += ((MIDFIELD_SLIDE - BLOCK_SHIFT[1]) * (ball.y - _CENTER.y) if midfield
                  else slide_offset(offset.y * sy, ball.y - _CENTER.y))
            if before * (ball.y - _CENTER.y) > 0.0 and abs(y - _CENTER.y) > abs(ball.y - _CENTER.y):
                # côté ballon : le coulissement ne le pousse pas au-delà du ballon vers la touche (réserve A1 de l'expert)
                y = _CENTER.y + math.copysign(max(abs(ball.y - _CENTER.y), abs(before)), before)
            if not midfield and before * (ball.y - _CENTER.y) < 0.0:  # côté opposé : il reste de son côté de l'axe du terrain (ticket 04)
                keep = min(abs(before), _SLIDE_AXIS_M)
                if (y - _CENTER.y) * before <= 0.0 or abs(y - _CENTER.y) < keep:
                    y = _CENTER.y + math.copysign(keep, before)
        share = self.build_up_share.get(player.team, 0.0) if with_ball else 0.0
        if share > 0.0:  # placement de construction (ticket 25b), appliqué à sa part (ticket v2-realisme/L133)
            bx, by = _build_up_place(player, x, y, self.build_up_spread[player.team])
            x, y = x + share * (bx - x), y + share * (by - y)
        if situation in _HELD_SITUATIONS:  # largeur tenue (ticket v2-realisme/09b), effacée au-delà de 70 m
            y = self._held_width(player, y, _progress(player.team, ball.x))
        return clamp_to_pitch(Vec2(x, y))

    def _held_width(self, player: PlayerState, y: float, ball_progress: float = 0.0) -> float:
        """`y` ramené à `WIDTH_HOLD_M` au moins de l'axe, du côté de son couloir, si `player` tient un couloir extérieur
        (ticket 09b) ; sinon `y` inchangé. `ball_progress` : distance du ballon au but de l'équipe ; au-delà de
        `FINAL_THIRD_M`, la correction s'efface sur `WIDTH_FADE_M` (réserve A1 de l'expert)."""
        held = self.width_lane(player)
        if held is None:
            return y
        sign = -1.0 if held == EXTERIEURS[0] else 1.0  # gauche : écart à l'axe négatif
        if lateral(player.team, y) * sign >= WIDTH_HOLD_M:
            return y
        held_y = _CENTER.y + sign * WIDTH_HOLD_M * (1.0 if player.team == "home" else -1.0)
        weight = min(max((FINAL_THIRD_M + WIDTH_FADE_M - ball_progress) / WIDTH_FADE_M, 0.0), 1.0)
        return y + (held_y - y) * weight

    def target(self, player: PlayerState, ball: Vec2, situation: str, now_s: float) -> Vec2:
        """Place visée : la référence, décalée sans ballon de l'erreur de Positioning du moment (placement défensif de
        zone, règle R3 ; tirée toutes les 5 s, direction quelconque, distance uniforme entre 0 et deux fois l'erreur
        moyenne, et qui glisse d'un tirage au suivant, ticket v2-realisme/L116). Le gardien n'est pas concerné."""
        if situation not in _WITHOUT_BALL or player.poste == "GK":
            return self.reference(player, ball, situation, now_s)
        return clamp_to_pitch(self.reference(player, ball, situation, now_s) + self.placement_error(player, now_s))

    def placement_error(self, player: PlayerState, now_s: float) -> Vec2:
        """Erreur de placement du moment (Positioning) : sert à sa place dans le bloc comme à la couverture (ticket
        v2-collectif/07), une seule erreur par joueur. Tirée toutes les 5 s comme avant le ticket v2-realisme/L116, mais
        elle glisse du tirage précédent au suivant au lieu de sauter (`glided_error`). Un joueur qu'on n'a pas interrogé
        depuis plus de deux tirages repart du dernier tirage connu."""
        state = self.errors.get(player.name)
        if state is None:
            state = (self._draw_error(player), self._draw_error(player), now_s)
        elif now_s >= state[2] + POSITIONING_REDRAW_S:
            drawn_s = state[2] + POSITIONING_REDRAW_S if now_s < state[2] + 2.0 * POSITIONING_REDRAW_S else now_s
            state = (state[1], self._draw_error(player), drawn_s)
        self.errors[player.name] = state
        return glided_error(state, now_s, 2.0 * positioning_error_m(player))

    def error_at(self, player: PlayerState, now_s: float) -> Vec2 | None:
        """Erreur en cours d'un joueur, la même que celle du jeu, sans nouveau tirage (lecture seule, pour les
        sondes) ; None s'il n'en a pas encore."""
        state = self.errors.get(player.name)
        return None if state is None else glided_error(state, now_s, 2.0 * positioning_error_m(player))

    @staticmethod
    def _draw_error(player: PlayerState) -> Vec2:
        angle = PLACEMENT.uniform(0.0, 2.0 * math.pi)
        distance = PLACEMENT.uniform(0.0, 2.0 * positioning_error_m(player))
        return Vec2(math.cos(angle) * distance, math.sin(angle) * distance)

    def replacement(self, player: PlayerState, ball: Vec2, situation: str, now_s: float) -> Vec2:
        """Place à rejoindre, toujours (ticket v2-realisme/L119) : il la suit en continu, à l'allure que lui donne son
        écart (`return_share`) ; plus de seuil de départ, de retour à 1 m près ni de point tenu (L98). Ligne de passe
        lue (04b) : il la ferme, même loi. Le gardien rejoint la sienne."""
        place = self.target(player, ball, situation, now_s)
        if player.poste == "GK":
            return place
        lane = self.lanes.get(player.name) if situation == DEFENSE_PLACEE else None
        if lane is not None and lane.distance_to(place) <= LANE_FROM_PLACE_M:  # ligne de passe lue (04b) : il la ferme
            return lane
        return place
