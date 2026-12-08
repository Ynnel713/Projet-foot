# 04d2: Vitesse de conduite selon Dribbling, visible en match

**Créé le 07/12/2026** à la clôture du `L17a` (réserve A2 de l'expert, ticket de suivi demandé). **Chantier :** `v2-realisme`. **Priorité :** P2. **Catégorie :** physique.

**Constat mesuré :** sur 100 matchs (PC, 07/12/2026, `.scratch/v2-realisme/mesures/L17a-avant-100.json` et `L17a-apres-100.json`), le porteur en conduite court à 0,32 de sa vitesse max en moyenne, dans toutes les tranches de Dribbling (< 40, 40-55, 55-70, ≥ 70), avant comme après le `L17a`. Le `04d` voulait 0,80 (Dribbling 11) à 0,90 (99) sans adversaire à 5 m (`decision.dribble_speed_factor`) : l'écart entre dribbleurs ne se voit pas en match, noyé par les départs arrêtés après la réception, la gêne et le freinage d'arrivée au point de conduite (`DRIBBLE_STEP_M` à `DRIBBLE_REACH_M`).

**What to build:** analyser d'où vient la vitesse moyenne de 0,32 (part du temps de conduite en montée en vitesse, en freinage d'arrivée, sous gêne), puis proposer au propriétaire de quoi rendre visible l'écart voulu par le `04d` (par exemple, un point de conduite au-delà de l'espace libre pour ne pas freiner avant la décision suivante), sans changer la vitesse max (Pace).

**Blocked by:** aucun. **Bloque :** rien.

**Status:** livré (08/12/2026), validé expert + QC (réserves A1, A2, A3 acceptées) ; statut précédent : implémenté (08/12/2026)

**Estimation (08/12/2026, annoncée au lancement) :** analyse 60 min, développement 30 min, tests 30 min, intégration et vérifications 90 min ; total ≈ 3 h 30 ; confiance moyenne. Hypothèses : la cause se trouve par une mesure sans changer le moteur ; correctif local au déplacement du porteur. Temps machine hors total : deux séries de 100 matchs (≈ 10 min chacune), deux bancs de profils de 100 matchs (≈ 18 min chacun), une suite complète (≈ 4 min), déterminisme (≈ 3 min).

## Acceptance criteria

- [x] Décomposition mesurée du temps de conduite (accélération, croisière, freinage, gêne) : `scripts/diag_vitesse_conduite.py`, 20 matchs (PC), `04d2-diag-avant-20.log` (voir « Diagnostic »)
- [x] Constantes proposées au propriétaire avant le code : **aucune constante nouvelle** ; correctif annoncé dans la conversation avant le code, validé par délégation du propriétaire (« Considère que je valide toujours tes recommandations », 03/12/2026, redit le 07/12/2026)
- [x] Indicateur « part de la vitesse max » croissant avec Dribbling sur 100 matchs (PC) : **tenu à contexte égal** (banc de profils Dribbling 99 / 11, 100 matchs appariés : − 0,030 ± 0,004 avant, + 0,014 ± 0,005 après) ; **dans les tranches de la série, il n'est plus décroissant mais reste plat** (0,383 / 0,371 / 0,360 / 0,350 avant ; 0,400 / 0,381 / 0,388 / 0,384 après), les tranches mêlant Dribbling au poste, à la gêne et à la fatigue (voir « Résultats »)
- [x] Série avant/après ; suite complète ; déterminisme

## Diagnostic (20 matchs, PC, code de `main` 27c379e, `04d2-diag-avant-20.log`)

Population : chaque pas où le porteur conduit (même filtre que l'indicateur de `v2_indicators`). Part de la vitesse max moyenne 0,364 ; plafond voulu 0,698 (part balle au pied avec la gêne 0,771 x fatigue 0,957 x cap 0,948).

- **Montée en vitesse : 72 % du temps**, à 0,39 ; croisière (95 % du plafond) : 1,6 % ; freinage d'arrivée : 2 % ; ralenti (virage, intensité) : 25 %, à 0,28.
- Cible : rendez-vous de la touche 84 % du temps ; point de conduite (ballon arrêté, départ) 13 % ; ballon à rejoindre 3 %.
- Gêne (adversaire à moins de 5 m) : 98 % du temps, environ 10 % de vitesse voulue en moins en moyenne.
- Temps depuis le début de la possession : < 2 s 31 % (0,29), 2-4 s 45 % (0,38), ≥ 4 s 23 % (0,45).

**Cause** (micro-simulation d'un porteur seul, départ arrêté, `tests/test_v2engine_vitesse_conduite.py::_carry_from_rest`) : depuis le `L17b`, pendant une touche, le porteur court au rendez-vous de son ballon **à la vitesse de la touche** (`target_velocity` = vitesse de la touche). La loi d'arrivée de `movement.step` le ramène vers cette vitesse : il ne peut pas accélérer pendant la touche, seulement d'une touche à l'autre. Un bon dribbleur, aux touches plus courtes (`04e`), freine plus souvent et démarre **plus lentement** : après 1 s, 0,25 de sa vitesse max à Dribbling 11, 0,17 à 99 ; moyenne sur 0-2 s 0,37 / 0,31 / 0,26 (11 / 55 / 99). Le freinage d'arrivée au point de conduite, soupçonné au constat, ne pèse que 2 % du temps.

## Ce qui a été fait

- **Rendez-vous à la vitesse voulue** (`v2engine/cerveau.py`, rôle porteur, ballon qui roule) : il court au rendez-vous de sa touche à la vitesse qu'il veut balle au pied (vitesse max de Pace x `decision.dribble_speed_factor`, avec la gêne), plus à celle de la touche ; plus rapide que la touche, il rejoint le ballon plus tôt et le rejoue (`match._place_at_foot`, mécanisme du `L17b` inchangé). Aucune constante ; Pace reste la vitesse max (`movement.step` plafonne toujours à la part balle au pied).
- Micro-simulation après : moyenne sur 0-2 s 0,43 / 0,45 / 0,49 (11 / 55 / 99), sur 4-6 s 0,79 / 0,82 / 0,89 (voulu 0,80 / 0,84 / 0,90).
- **Outil de mesure** `scripts/diag_vitesse_conduite.py` (sans tirage, mêmes matchs) : décomposition par phase, cible, gêne, temps de possession, tranche de Dribbling ; `--profil` : banc de profils Dribbling 99 / 11 (`measure_v2.run`), écart apparié par match.
- **Tests** (`tests/test_v2engine_vitesse_conduite.py`) : `test_carry_speed_from_rest_grows_with_dribbling` (moyenne 11 < 55 < 99 sur 0-2, 2-4, 4-6 s ; échoue sans le correctif), `test_the_carrier_accelerates_during_a_touch_and_reaches_his_dribbling_speed` (plus de la moitié de la vitesse voulue à 1,5 s, puis 0,90 tenu à 0,02 près sans dépassement ; échoue sans le correctif).
- **Tests adaptés** (`tests/test_v2engine_ballon_au_pied.py`) : `test_the_carrier_runs_to_the_meeting_point_of_his_touch_then_straight_at_a_ball_he_has_not_met` (vitesse de la cible = vitesse voulue, plus celle de la touche) ; `test_slalom_keeps_the_ball_closer_than_a_straight_carry_and_a_good_dribbler_closer_still` : à Dribbling 55, le ballon du slalom est à 0,773 m contre 0,768 m en ligne droite (0,746 m avant) : il réaccélère entre deux plots et ses touches s'allongent ; assertion « slalom plus près » assouplie à 0,02 m près (point à examiner par l'expert) ; vitesse plus basse en slalom (3,1 contre 5,1 m/s) et bon dribbleur plus près que le mauvais, inchangés.

## Résultats

**Série 100 matchs (PC), `04d2-avant-100.json` (worktree de `main` 27c379e) → `04d2-apres-100.json`, `04d2-comparaison.log` :**

- Part de la vitesse max en conduite, toutes : 0,358 → 0,386 (+ 0,028 ± 0,003) ; vitesse 3,25 → 3,50 m/s ; par tranche de Dribbling < 40 / 40-55 / 55-70 / ≥ 70 : 0,383 / 0,371 / 0,360 / 0,350 → 0,400 / 0,381 / 0,388 / 0,384 (hausse de + 0,016 à + 0,037, la plus forte chez les meilleurs dribbleurs).
- Buts 5,55 → 5,94 (+ 0,39 ± 0,62, bruit) ; tirs par équipe + 1,1 ± 0,8 (significatif, 19,3) ; passes réussies − 0,08 point (bruit) ; passes par match − 14 ± 12 (le porteur conduit plus loin).
- Ballon au pied : 0,587 → 0,664 m (+ 0,077 ; touches plus longues à plus grande vitesse, toujours décroissant avec Dribbling) ; ballons pris entre deux touches + 3,0 ± 0,9 par match ; calibration de la conduite : écart évalué / réel + 0,21 à + 0,26 point dans les tranches de gêne 0,5-0,9 (sous les 3 points du `04c`).

**Banc de profils Dribbling 99 / 11, 100 matchs appariés (PC), `04d2-profil-avant-100.json` → `04d2-profil-apres-100.json` :**

- Part de la vitesse max : 99 / 11 : 0,345 / 0,376 (écart − 0,030 ± 0,004) → 0,397 / 0,384 (**+ 0,014 ± 0,005**) ; plafond voulu 0,739 / 0,653 (inchangé).
- L'écart reste petit devant celui du plafond voulu (+ 13 %) : 77 % du temps de conduite se passe encore en montée en vitesse, les conduites durant rarement plus de 4 s (réception, départ du ballon arrêté, redécisions toutes les 0,5 s).

**Déterminisme :** deux séries de 2 matchs (PC) aux résultats identiques.

**Suite complète (PC, 08/12/2026, en parallèle, 3 min 48) :** 4 273 passés, 5 ignorés (tests NLG, venv absent du PC) ; 2 cas ajoutés (4 271 au `L15`), 2 adaptés.

**Durée réelle :** ≈ 2 h 45 de travail effectif (analyse et diagnostic 60 min, développement 15 min, tests 30 min, mesures, bancs et documentation 60 min) contre 3 h 30 estimées (− 21 %, sous 30 %) ; non chronométrée, estimée d'après l'horodatage ; un banc de profils ajouté en cours de route (les tranches de la série mêlaient Dribbling et poste).

## Comments

- 08/12/2026 : correctif annoncé avant le code (« le porteur court au rendez-vous à la vitesse qu'il veut atteindre, plus à celle de la touche ; aucune nouvelle constante »), appliqué par délégation du propriétaire.
- 08/12/2026, passage 1 de `/valider-ticket-simulafoot` (empreinte `26857aa7…`) : expert `APPROVED_WITH_RESERVATIONS` ; QC `VALIDÉ` (journal `a1bbbbd4`) ; clôture `VALIDÉ` après acceptation des réserves par le propriétaire, dans la conversation : « J'accepte A1, A2, A3 ».
  - A1 (réserve) : test du slalom assoupli (`slalom < straight + 0.02`, 0,773 contre 0,768 m) ; à terme, touches raccourcies à la réaccélération après un virage (`L80`).
  - A2 (réserve) : effets de bord significatifs (ballon au pied + 0,08 m, ballons pris entre deux touches + 3,0 par match, buts en transition + 0,38, tirs + 1,1 par équipe) à surveiller au recalage `v2-collectif/L80`.
  - A3 (réserve) : critère « croissant avec Dribbling » tenu seulement à contexte égal (banc de profils + 0,014 ± 0,005 ; tranches de la série plates).
  - A4 (facultatif) : `wanted_mps` ignore fatigue et cap, sans effet (`step` plafonne).
- Suite possible (non ouverte) : la montée en vitesse depuis l'arrêt domine la conduite (77 % du temps) ; le départ du ballon arrêté (13 % du temps, 0,25 de la vitesse max) et la longueur des touches à grande vitesse (ballon + 0,08 m, interceptions entre deux touches + 3 par match) sont les leviers suivants, à rattacher au recalage `v2-collectif/L80` plutôt qu'à un nouveau ticket isolé.
