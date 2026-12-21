# L52a: Défense du centre en retrait (base mesurée d'abord)

**Status:** livré (21/12/2026), validé expert + QC ; clos en mesure seule (aucun fichier de `v2engine/` ni de `tests/`), issue négative (DEC-218), étape 2 (correctif) non créée, dette D-57 ; phase 2 (défense), rang du `L52`.

**Origine :** découpage du `L52` au lancement, DEC-217 (décision du propriétaire du 21/12/2026 : « Oui, découper ») : `L52a` (ce ticket, ticket fusionné `v2-realisme/10h`) → `L52b` (compensation d'un trou au milieu, `v2-realisme/10i`). Chacun mesure sa base d'abord, puis, si le défaut est confirmé, corrige à la cause ; chacun a sa propre clôture.

**Blocked by :** aucun (`10f` livré le 21/11/2026). **Bloque :** `L52b` (ordre seulement), la porte 2 (`L54`).

**Ce que le ticket doit changer à l'écran (si la base confirme le défaut) :** quand un attaquant adverse arrive au ras de la ligne de but, dans la surface ou tout près, un défenseur ou un milieu revenu tient la zone du point de penalty et de l'arc, au lieu que tous reculent sur la ligne ; la passe en retrait vers cette zone trouve un défenseur sur sa route.

**Constat du code (21/12/2026) :** les zones de la surface du `10f` (premier poteau, point de penalty, second poteau, retrait : `defense.BOX_ZONES`) ne s'allument que si le porteur est dans un couloir extérieur, hors de la largeur de la surface (`defense.box_zone_spots`, `v2engine/defense.py:252`). Porteur entré dans la surface près de la ligne : plus aucune zone tenue ; il ne reste que presseur, couverture, marquage et compensations.

## Contrat (écrit avant la série)

Contrat de l'étape 1 (base) : DEC-218 (avis de Fred, niveau 1, 21/12/2026). Seuils d'instrument, aucun n'est une constante produit ; aucun repère réel pour les seuils (à dire tel quel au rapport). Sonde : `.scratch/v2-realisme/mesures/l52a_sonde_retrait.py`.

- **Classification :** étape 1 diagnostic, mesure seule (aucun fichier de `v2engine/` ni de `tests/`) ; étape 2 (correctif) seulement sur issue positive, classification et constantes posées à son propre contrat (nouvel avis de Fred, vraisemblablement niveau 3 : déclencheur partagé avec l'attaque, `decision.in_cross_zone`, `v2engine/decision.py:248-251` ; lecture d'attribut nouvelle ; portée des zones sans attribut). **Critère d'arrêt :** une seule série de sonde, graines 0 à 99, PC, 18 processus ; graines 100 à 199 seulement si l'issue est ambiguë ou la puissance insuffisante ; aucune seconde version de la sonde après lecture.
- **Effet attendu à l'écran et indicateur qui le mesure (DEC-187) :** quand le porteur lâche le ballon au ras de la ligne, à côté du petit rectangle, un défenseur se tient entre le point de penalty et l'arc ; I1 compte, au pas où le porteur lâche ou perd le ballon, les épisodes sans défenseur de champ dans cette zone.
- **Situations S** (pas de 0,1 s) : porteur adverse de champ, ballon tenu (hors réception), à 6 m ou moins de sa ligne de but. **Strate A** (décisive) : écart latéral au centre du but entre 9,16 et 20,16 m (à côté du petit rectangle, définition du retrait d'American Soccer Analysis, 2021, « Where Goals Come From: The Five Progressive Passes ») ; **A0** (9,16 m ou moins : position de frappe) et **B** (20,16 à 25,16 m, zones du `10f` allumées, témoin) rapportées. Épisode : suite de pas S d'une même équipe au ballon, sans coupure de plus de 0,5 s.
- **Zone Z** (décisive) : profondeur 9 à 20 m de la ligne, écart latéral 9,16 m ou moins (point de penalty et arc, cible du `10h`). **Z'** (sensibilité, non décisive) : 5,5 à 16,5 m, même largeur (zone d'arrivée publiée).
- **I1 (décisif) :** part des épisodes de A sans défenseur de champ dans Z au pas où le porteur lâche ou perd le ballon (dernier pas S suivi d'un pas où il n'a plus le ballon) ; épisodes finis autrement (porteur sorti de S en gardant le ballon, fin de match) comptés et rapportés à part, hors I1. Rapportés : part de tous les pas S, distance du défenseur le plus proche au point de penalty, poste et rôle du tenant.
- **Rapportés au même instant :** I1b attaquant de l'équipe du porteur dans Z, avec et sans défenseur à 3 m ou moins de lui ; I1c ligne porteur → point de penalty coupée (défenseur à 1,5 m ou moins du segment) ; I4 défenseurs de champ libres au calcul des zones (sans rôle, ou en zone de surface, ou suiveurs du pressing d'équipe, qui sont pris parmi les libres après les zones), en A et en B ; état réel des zones (`zones_held`) relevé à chaque pas, part des pas de A avec des zones encore actives (marge de 2 m) ; I2 défenseurs à 6 m ou moins de leur ligne ; I3 réceptions dans Z après un pas S, libres à 3 m, tir en 3 s, buts (volumes, jamais décisifs, règle d'or).
- **Issues (DEC-108) :**
  - **Positive, cause = extinction des zones :** strate A, I1 ≥ 30 % avec borne basse de l'IC > 20 %, ET A − B ≥ 10 points avec IC de la différence excluant 0, ET I4 en A ≥ 1 en médiane → contrat du correctif (étendre l'activation des zones existantes), nouvel avis de Fred, constantes au propriétaire.
  - **Défaut, cause ailleurs :** I1 ≥ 30 % sans l'une des deux autres conditions → pas de correctif dans ce ticket, dette nommée (`docs/DETTES.md`) avec son lot porteur, retour au propriétaire.
  - **Négative :** borne haute de l'IC de I1 < 30 % → dette nommée, pas de correctif.
  - **Ambiguë :** IC qui chevauche un seuil → graines 100 à 199, puis le propriétaire tranche.
- **Puissance :** demi-largeur de l'IC à 95 % de I1 en A ≤ 7,5 points (environ 300 épisodes) ; sinon graines 100 à 199 ; si elle reste au-dessus après 200 matchs, ou moins de 1 épisode de A par match : la rareté est le résultat (fréquence rapportée), dette « situation rare » et propriétaire. **IC :** bootstrap par match, 2 000 rééchantillonnages, graine 20261221.
- **Validation de la sonde (DEC-185), avant la série :** empreintes identiques à `L188-l99-sonde-100.json` (moteur `fb274824`, inchangé au `3a069b32`, mesure seule) ; contrôle de recalcul à 0 écart (chaque rôle « zone de surface » vu par l'enveloppe correspond à `box_zone_spots` recalculé sur le même pas ; aucun rôle de zone en A hors marge) ; autotest en scène (porteur à 3 m de la ligne, écart latéral 15 m, un défenseur au point de penalty puis aucun) ; 10 pas vérifiés à la main par catégorie (Z tenue, Z vide, B) ; atteignabilité de chaque catégorie à l'essai de 2 matchs, sans fixer de seuil.
- **Essai vu avant le contrat (DEC-185, point 4) :** un essai de 2 matchs de la première version de la sonde (I1 au premier pas, strate A sur toute la largeur de la surface) a été lancé avant l'écriture de ce contrat ; seule sa neutralité (empreintes) est lue ; aucun seuil n'en vient (seuils de Fred, rendus avant toute lecture).

## Validation de la sonde (DEC-185), avant la série

- **Neutralité :** essai de 2 matchs (graines 0 et 1) de la version du contrat : empreintes identiques à `L188-l99-sonde-100.json`, 2 sur 2 (première version : 2 sur 2 aussi).
- **Contrôle de recalcul à 0 écart :** 58 641 pas contrôlés sur l'essai, 0 rôle de zone hors du recalcul de `box_zone_spots`, 0 rôle de zone en A hors marge.
- **Autotest en scène :** porteur adverse à 3 m de la ligne, écart latéral 15 m : sans défenseur dans Z, Z vide, deux défenseurs sur la ligne, avant-centre libre dans Z ; un MDC au point de penalty : Z tenue, tenant « MDC / zone de surface », attaquant plus libre, ligne de passe coupée ; un milieu sur la ligne de passe hors de Z : ligne coupée, Z vide. OK.
- **Atteignabilité :** sur les graines 100 à 109 (hors série) : A, Z tenue 235 pas ; A, Z vide 49 pas ; B 30 pas. Aucun seuil tiré de ces chiffres.
- **Cas vérifiés à la main :** 10 pas par catégorie (A, Z tenue ; A, Z vide ; B), graines 100 à 109, positions imprimées (`.scratch/v2-realisme/mesures/L52a-validation-exemples-100-109.log`) et recalculées hors de la sonde ; 2 pas du match 1 vérifiés de bout en bout (strate, Z, distance au point de penalty, défenseurs sur la ligne, attaquant marqué à 2,77 m, libres, pas du lâcher). 28 sur 30 identiques ; les 2 écarts viennent de l'arrondi des positions imprimées (défenseur à 20,0 m pile du bord de Z, défenseur à 6,0 m pile de la ligne), pas d'une erreur de comptage.
- **Précision d'instrument (écrite avant la série, DEC-185 point 4) :** l'état des zones et le compte des libres (I4) sont ceux que la défense a calculés au début du pas, sur les positions d'avant le déplacement, alors que strate, Z et attaquants se lisent sur les positions d'après (celles de l'écran) : décalage d'un pas (0,1 s), constaté sur un cas B (porteur à 20,14 m d'écart latéral au calcul des zones, 20,58 m au pas observé). Rapportés seulement, sans effet sur I1. I4 compte les défenseurs de champ sans rôle, en zone de surface ou suiveurs du pressing d'équipe, sans le filtre « dans son camp, non réservé » des candidats aux zones (défenseurs près de leur but : écart attendu nul ou faible).
- **Empreinte de la sonde :** sha256 `883dabf4c76d…`, code figé pour la série.

## Résultat de la base (21/12/2026)

Données `.scratch/v2-realisme/mesures/L52a-base-100.json`, journal `L52a-base-100.log` (100 matchs, graines 0 à 99, PC, 18 processus, 15,1 min ; sonde `883dabf4c76d…`). **Validité :** empreintes identiques à `L188-l99-sonde-100.json` 100 sur 100 ; contrôle de recalcul des zones : 2 744 329 pas, 0 rôle de zone hors recalcul, 0 rôle de zone en A hors marge.

| Indicateur (au lâcher) | A (décisive) | A0 | B (témoin) |
|---|---|---|---|
| Épisodes finis par un lâcher (par match) | 184 (1,84) | 597 (5,97) | 28 (0,28) |
| **I1 Z vide** | **9,8 % [6,1 ; 13,3]** | 9,5 % [7,1 ; 12,0] | 7,1 % [0,0 ; 16,7] |
| Z' vide (sensibilité) | 9,8 % | 11,4 % | 0,0 % |
| Zones du `10f` actives (part des pas) | 3,1 % | 0,0 % | 94,0 % |
| I4 défenseurs libres (médiane) | 6 | 6 | 6 |
| I1b attaquant dans Z ; libre à 3 m | 71,7 % ; 32,6 % | 50,3 % ; 22,6 % | 75,0 % ; 28,6 % |
| I1c ligne porteur → point de penalty coupée | 80,4 % | 81,7 % | 89,3 % |
| Défenseur le plus proche du point de penalty (médiane) | 3,58 m | 4,65 m | 1,90 m |
| I2 défenseurs à 6 m ou moins de la ligne (moyenne des pas) | 2,73 | 2,75 | 2,97 |
| I3 réceptions dans Z après un pas S (par match) ; libres à 3 m ; tir en 3 s ; buts | 0,25 ; 24 % ; 56 % ; 3 | 0,35 ; 23 % ; 40 % ; 0 | 0,03 ; 0 % ; 0 % ; 0 |

A − B (Z vide) : + 2,6 points [− 8,0 ; + 11,9]. Tenants de Z en A : MC sans rôle 46, MDC marquage 40, MDC sans rôle 40, MC marquage 34, DC marquage 29, DC sans rôle 27 (pas cumulés des tenants). Témoins : buts 5,97, tirs 35,46 par match (moteur d'aujourd'hui, inchangé).

**Issue (règle du contrat) : négative.** Borne haute de I1 en A (13,3 %) sous 30 % ; puissance tenue (demi-largeur 3,6 points ≤ 7,5 ; 1,84 épisode de A par match ≥ 1). À l'écran : quand le porteur arrive au ras de la ligne à côté du petit rectangle, la zone du point de penalty et de l'arc est tenue dans neuf épisodes sur dix, par des milieux et des centraux qui reviennent ou marquent, sans que les zones du `10f` s'allument ; tous ne reculent pas sur la ligne (2,7 défenseurs à 6 m ou moins). L'absence de défenseur dans la zone, décrite par le `10h`, n'est pas observée dans le moteur d'aujourd'hui ; le marquage dans cette zone reste ouvert (D-57 : passe en retrait non coupée dans 19,6 % des lâchers, attaquant libre à 3 m dans 32,6 %). **Suite (DEC-108) :** pas de correctif, étape 2 non créée ; question ouverte en dette D-57 (présence sans marquage : un attaquant libre à 3 m dans la zone tenue dans 32,6 % des lâchers ; situation rare, liée au jeu trop axial, `L189`), relecture à la porte 2.

**Points à vérifier à l'écran :** aucun changement de jeu ; à l'occasion d'un visionnage, un attaquant libre dans la zone du retrait alors qu'un milieu s'y trouve (D-57).

## Estimation

| Poste | Durée |
|---|---|
| Analyse et contrat (avis de Fred) | 40 min |
| Sonde de base et validation (DEC-185) | 1 h 10 |
| Lecture de la base, documentation | 30 min |
| Correctif à la cause, tests, série avant/après (si la base confirme) | 1 h 30 |
| **Total (travail effectif)** | **3 h 50** |

Confiance : moyenne. Hypothèses : sonde composée sur le gabarit `l20a_sonde_marquage.py` ; correctif dans la seule couche des zones de la surface (`defense.py`) ; une seule série de base.
Temps machine, non compté : série de base 100 matchs (environ 10 min), série après (environ 10 min), suite complète (environ 7 min).

Durée réelle (mesure seule) : 2 h 15 contre 2 h 20 estimées pour la partie diagnostic (analyse et contrat 40, sonde et validation 65, lecture et documentation 30) ; partie correctif (1 h 30) non engagée ; total 2 h 15 contre 3 h 50 (− 41 %, cause : issue négative, correctif non créé).

## Acceptance criteria

- [x] Contrat écrit avant la série : classification, critère d'arrêt, hypothèses et issues (DEC-108, DEC-218)
- [x] Sonde validée avant la série (DEC-185) : empreintes identiques au moteur d'aujourd'hui, contrôle de recalcul, autotest, cas vérifiés à la main
- [x] Base mesurée sur 100 matchs (PC, graines 0 à 99) : issue négative, dette D-57
- [x] Partie correctif sans objet (issue négative, aucun code moteur) : ni constante, ni série avant/après, ni batterie, ni registre des couches à changer
- [x] Suite complète passée : PC, 21/12/2026, en parallèle (`-n 18`), 7 min 36 : 4 570 passés, 5 ignorés (tests NLG), égal à l'attendu après le `L188`
- [x] Durée réelle relevée : 2 h 15 contre 3 h 50 (− 41 %, correctif non engagé ; diagnostic 2 h 15 contre 2 h 20), `docs/agents/suivi-estimations.md`

## Comments

- 21/12/2026, passage 1 : expert APPROVED (A1 FACULTATIF : porteur de D-57 à nommer à la porte 2, comme prévu ; A2 FACULTATIF : formulation du constat négatif adoucie, appliquée) ; QC VALIDÉ (réserve de méthode : antériorité du contrat et empreinte de la sonde non vérifiables par git ; mineur : attribut `ends` inutilisé dans la sonde) ; clôture VALIDÉ (`cloture.py decision`, base `3a069b32`, empreinte `6d96a87d…`).
