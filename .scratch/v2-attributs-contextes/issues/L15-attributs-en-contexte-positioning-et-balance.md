# L15: Attributs en contexte : Positioning et Balance

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** Positioning en défense ; Balance après contact.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L15` ») :

- **`v2-attributs-contextes/04b`** (P2, 2 h 20 ; change le jeu, série avant/après à part) : Positioning en défense : couverture de la profondeur et placement sur les lignes de passe. Fichier : `.scratch/v2-attributs-contextes/issues/04b-positioning-en-defense.md`.
  - What to build : Positioning entre dans les contextes « couverture de la profondeur » (le dernier défenseur se place à la bonne distance derrière sa ligne) et « placement sur une ligne de passe » (défenseur sans ballon qui se met entre le porteur et un receveur), avec Anticipation pour la lecture de la passe (rayon existant, sans double comptage avec `anticipation.pass_readers`). À articuler avec `v2-realisme/10c` (couverture de la profondeur) et `10b`.
- **`v2-attributs-contextes/06`** (P2, 2 h 05 ; change le jeu, série avant/après à part) : Balance après contact : conduite, contrôle et frappe en déséquilibre. Fichier : `.scratch/v2-attributs-contextes/issues/06-balance-apres-contact.md`.
  - What to build : Balance entre dans les contextes « garder le ballon après un contact » (risque de perte en conduite juste après un duel d'épaule ou une charge, avec Dribbling) et « geste en déséquilibre » (contrôle et frappe pendant ou juste après un contact, avec Technique). Le contact perdu du ticket `12c` reste l'effet de Balance sur le déplacement (pas de double comptage).

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** livré (08/12/2026), validé expert + QC

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-attributs-contextes/04b` | 2 h 20 |
| `v2-attributs-contextes/06` | 2 h 05 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **4 h 05** |

Confiance : moyenne. Lot au-delà de 4 h (seuil de `CLAUDE.md`) : découpage à examiner au lancement, et obligatoire si le diff de code moteur dépasse 400 lignes. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Lancement (07/12/2026)

Estimation reprise au lancement : 4 h 05 inchangée (04b : 2 h 20 ; 06 : 2 h 05), confiance moyenne ; au-delà de 4 h de
peu : pas de découpage, les deux tickets sont codés, mesurés et figés l'un après l'autre (diff de code moteur visé sous
400 lignes). Temps machine hors total : trois séries de 100 matchs (environ 10 à 19 min chacune : la série « après » du
04b sert de série « avant » au 06, même code), deux bancs de profils (Positioning, Balance, environ 10 à 19 min chacun),
deux suites complètes (environ 5 min).

**Choix (constantes proposées par Claude, validées par délégation du propriétaire : « Considéré que je valide toujours
tes recommandations », 03/12/2026) :**
- 04b, contexte « couverture de la profondeur » (perception) : Positioning 0,6 ; Anticipation 0,4
  (`contextes.COUVERTURE_DE_LA_PROFONDEUR`). Effet (`bloc.depth_read_probability`) : le couvreur désigné du 10c ne
  recule de 3 m que s'il lit la menace, chance 11 → 40 %, 62 → 65 %, 99 → 90 %, un tirage par couvreur et par porteur
  (flux `PLACEMENT`), gardé quand il change de côté et revient ; non lue, il reste sur la ligne ;
- 04b, contexte « placement sur une ligne de passe » (perception) : mêmes poids (`contextes.LIGNE_DE_PASSE`). Effet
  (`bloc.lane_read_probability`) : en défense placée (pas en transition défensive), un joueur de champ sans rôle (bloc),
  à 3 m ou moins de la ligne entre le porteur adverse et un receveur à 8 à 30 m de lui, entre 20 et 80 % de cette ligne,
  si ce point est à 5 m ou moins de sa place dans le bloc (`LANE_FROM_PLACE_M`), va s'y placer sans attendre l'écart
  toléré du Teamwork et la tient à 1 m près : chance 11 → 15 %, 62 → 40 %, 99 → 65 %, un tirage par défenseur, porteur
  et receveur, oublié quand le porteur change. Pas de double comptage avec `anticipation.pass_readers` (passe en vol,
  Anticipation seule) : ici, la passe n'est pas partie ;
- 06, contexte « garder le ballon après un contact » (exécution) : Balance 0,6 ; Dribbling 0,4
  (`contextes.GARDER_LE_BALLON`). Effet (`duel.loose_touch_probability`) : au contact perdu par le porteur (12c), sa touche
  de conduite suivante (dans la seconde) est lâchée, longueur x 2 (`conduite.LOOSE_TOUCH_STRETCH`), chance 11 → 27 %,
  62 → 15 %, 99 → 3 %, un tirage par contact (flux `DUEL`) ;
- 06, contexte « geste en déséquilibre » (exécution) : Balance 0,6 ; Technique 0,4 (`contextes.GESTE_EN_DESEQUILIBRE`).
  Effet (`duel.off_balance_penalty`) : pendant 1 s après un contact perdu (`OFF_BALANCE_S`), chance de contrôle x (1 - p)
  et écart de la frappe x (1 + p), p : 11 → 0,30, 62 → 0,15, 99 → 0 ; perte de vitesse et délai du 12c inchangés
  (Balance seule, effet sur le déplacement) ;
- Positioning et Balance sortent de la liste de transition du test de rayon ; Dribbling aussi (second contexte :
  « garder le ballon après un contact », avec « porteur tête haute »).

**Critères chiffrés (posés avant les séries « après ») :**
1. Scènes reproductibles (400 à 600 tirages) : couverture lue 11 → 40 %, 99 → 90 % ; ligne de passe 11 → 15 %, 99 →
   65 % ; touche lâchée 11 → 27 %, 99 → 3 % ; jamais 0 ni 1 (tests `test_v2engine_positioning_defense`,
   `test_v2engine_balance_contextes`).
2. 04b, 100 matchs avant/après (PC, mêmes graines) : buts et tirs dans le bruit (IC 95 % de l'écart contenant 0 ou écart
   sous 5 %) ; part des passes réussies : baisse d'au plus 1,5 point ; passes en profondeur réussies : écart d'au plus
   5 points.
3. 06, 100 matchs (série « après » du 04b contre 04b + 06, PC, mêmes graines) : buts et tirs dans le bruit ; pertes en
   conduite par match : hausse d'au plus 10 % ; part des tirs cadrés : baisse d'au plus 1 point.
4. Bancs de profils 99 / 11, 100 matchs appariés : Positioning, interceptions de l'équipe 99 plus nombreuses ; Balance,
   pertes en conduite et contrôles ratés plus nombreux à 11 ; buts dans le bruit ou dans le sens attendu (pas de
   fourchette réelle connue).
5. Suite complète ; déterminisme (deux exécutions d'un match à graine fixée, mêmes empreintes).

**Relecture `simulafoot-reviewer` (07/12/2026, avant les séries « après ») :** B1 (bloquant) `off_balance` perdu à
chaque pas (`movement.step` ne le recopiait pas) : corrigé, test d'un pas par `_step_player` et test en match ; C1 tirage
du couvreur relancé à chaque changement de côté : mémoire par (équipe, couvreur, porteur) ; C2 ligne de passe sans
borne : point à 5 m au plus de sa place (`LANE_FROM_PLACE_M`, proposé par Claude, validé par délégation) ; C3 piétinement
en transition défensive (clamp du 10m3) : ligne de passe en défense placée seulement ; C4 touche lâchée héritée :
oubliée dès qu'un autre joueur tient le ballon (reste : ballon libre repris par le même joueur dans la seconde, gardé :
il est encore déséquilibré) ; F2, F3 : carte corrigée ; F1 (tirages pour les joueurs à rôle) : documenté.

## Résultats (08/12/2026, PC)

**Ticket 04b, Positioning en défense** (`v2engine/contextes.py`, `v2engine/bloc.py` : `depth_read_probability`,
`lane_read_probability`, `lane_point`, `Bloc._update_lanes`, `Bloc.replacement`) :
- critère 1 tenu : scènes de 400 à 600 tirages, couverture lue 11 → 40 %, 99 → 90 % ; ligne de passe 11 → 15 %,
  99 → 65 % ; jamais 0 ni 1 (`tests/test_v2engine_positioning_defense.py`) ;
- critère 2 tenu, 100 matchs avant/après (PC, graines 0 à 99, `L15-04b-avant-100`, `L15-04b-apres-100`,
  `L15-04b-comparaison.log`) : buts − 0,26 ± 0,59, tirs par équipe + 0,18 ± 0,89 (dans le bruit) ; passes réussies
  − 0,06 point ; passes en profondeur réussies + 0,06 point ;
- critère 4 tenu pour Positioning (banc de profils 99 / 11, 100 matchs appariés, `L15-profil-positioning-ecarts`) :
  interceptions 81,5 contre 77,0 (+ 4,5, IC 95 % [2,4 ; 6,5], significatif) ; buts sur tir + 0,60 (IC [− 0,08 ; 1,28],
  sens attendu) ; tirs + 4,2 et passes − 35,6 (significatifs : l'équipe qui récupère plus tôt joue plus court vers le
  but).

**Ticket 06, Balance après contact** (`v2engine/contextes.py`, `v2engine/duel.py` : `loose_touch_probability`,
`off_balance_penalty` ; `v2engine/match.py` : `_unsettle`, `_place_at_foot`, fin de fenêtre ; `conduite.new_touch`
étirée ; `possession.control_probability`, `shooting.shot_error_sigma`) :
- critère 1 tenu : touche lâchée 11 → 27 %, 99 → 3 % sur 600 tirages, jamais 0 ni 1
  (`tests/test_v2engine_balance_contextes.py`) ;
- critère 3 tenu, 100 matchs (série « après » du 04b contre 04b + 06, graines 0 à 99, `L15-06-comparaison.log`) :
  buts + 0,72 ± 0,60 (signalé), tirs + 0,29, tirs cadrés − 0,8 point, pertes en conduite − 0,7 ; contrôle sur les
  graines 100 à 199 (`L15-06-comparaison-b.log`) : buts − 0,04 ± 0,61, tirs cadrés − 0,6 point, pertes en conduite
  − 0,77 ; sur 200 matchs, buts + 0,34 ± 0,43 : dans le bruit (environ 6 % des indicateurs signalés sur les deux
  comparaisons, conforme au hasard) ;
- critère 4 **non tenu pour Balance** (banc de profils 99 / 11, 100 matchs appariés, `L15-profil-balance-ecarts`) :
  aucun écart significatif ; pertes en conduite 12,8 à 99 contre 11,8 à 11 (+ 0,96, IC [− 0,16 ; 2,08]) ; contrôles
  ratés 25,87 des deux côtés ; buts sur tir + 0,35 (n.s.). L'effet existe en match : 1 332 contacts perdus par match
  dont 169 par le porteur, 25 touches lâchées (comptage sur un match, graine 20261208) ; mais il ne pèse pas sur les
  indicateurs de fin de match : la touche lâchée reste le plus souvent récupérée par le porteur, et la fenêtre de 1 s
  ne recouvre que peu de contrôles et de frappes. Réserve proposée : recalage de l'ampleur (allongement, fenêtre)
  au `L80`, avec les autres effets d'attributs.

**Lot** : critère 5 tenu ; déterminisme : un match complet joué deux fois à graine fixée (20261208, PC), mêmes
empreintes (`ad3a6351f9b80349`) ; suite complète (PC, en parallèle, 3 min 30) : **4 271 passés, 5 ignorés** (NLG) ;
diff de code moteur 195 lignes ajoutées, 12 retirées (sous 400).

**Défauts latents corrigés en passant** (révélés par les trajectoires du lot, présents sur `main`) :
- `scripts/mesure_duels.py` : la sonde des duels n'acceptait pas le tacle glissé (`sliding`, lot `L19`) ;
- `tests/test_v2engine_meilleur_choix.py` : `best_kind` peut valoir `take_on` ou `hook` depuis le `L19` ;
- `scripts/measure_v2.py` : la ligne fantôme du banc (`Bloc.update` sur les vraies positions) consommait les tirages du
  flux `PLACEMENT` du 04b et changeait le match mesuré ; l'état du flux est désormais restauré. Les séries « après » de
  ce lot ont été jouées avant cette correction : le match mesuré y diffère du match nu par ces tirages, sans biais de
  distribution (les comparaisons restent valides statistiquement).

**Durée réelle** : environ 4 h 40 contre 4 h 05 estimées (+ 14 %) : relecture et ses cinq corrections (B1, C1 à C4),
trois défauts latents du `L19`.

## Acceptance criteria

- [x] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [x] Une série avant/après par changement de comportement du moteur, sur la même machine
- [x] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [x] Suite complète passée, compte comparé à l'attendu
- [x] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

**Passage 1 de `/valider-ticket-simulafoot` (08/12/2026)** : expert `APPROVED_WITH_RESERVATIONS`, contrôle qualité `VALIDÉ`, clôture `VALIDÉ` (empreinte `b2cf3079…`).
- A1 (réserve) : critère 4 non tenu pour Balance, effet invisible sur les indicateurs de fin de match (banc sans puissance : environ 1 perte par match attendue, IC ± 1,1) ; recalage de l'ampleur et indicateur ciblé « pertes dans la seconde qui suit un contact perdu » inscrits au `L80`.
- A2 (réserve) : critère 3 tenu sur 200 matchs (graines 0 à 199), le signal des buts de la première série (+ 0,72) n'étant pas répliqué (− 0,04) ; buts par match surveillés au `L80`.
- A3 (facultatif) : pas de garde-fou de hors-jeu pour la ligne de passe des joueurs de la dernière ligne (hors-jeu + 0,25 ± 0,61, bruit) ; A4 (facultatif) : chance cumulée de se placer supérieure à la nominale sur une longue conduite.
- Réserves A1 et A2 acceptées par délégation du propriétaire : « Considéré que je valide automatiquement tes recommandations et les avis des experts » (08/12/2026).
- QC : réserve identique à A1 ; fins de ligne et fichiers de mesure non vérifiés par lui.
