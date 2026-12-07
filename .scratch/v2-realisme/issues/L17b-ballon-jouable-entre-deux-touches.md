# L17b: Ballon jouable par un adversaire entre deux touches

**Créé le 07/12/2026** au lancement du lot `L17` (découpage, voir `L17-ballon-au-pied-du-porteur.md`). **Chantier :** `v2-realisme`. Ticket d'origine : `04f` (`.scratch/v2-realisme/issues/04f-ballon-jouable-entre-deux-touches.md`).

**What to build:** entre deux touches, le ballon poussé devant le porteur (`L17a`, `match._place_at_foot`) peut être touché par un adversaire qui l'atteint avant le porteur (même détection de contact que les passes, `match._contacts`) ; la perte de conduite du `04a` est en partie remplacée par ce mécanisme physique, sans double comptage (le tirage du `04a` ne vaut plus que pour la dépossession au contact).

**Blocked by:** `L17a`. **Bloque :** `L27`, `L28`.

**Status:** livré (07/12/2026), validé expert + QC (réserve A1 et écart gêne ≥ 0,9 à − 4,4 acceptés ; suivi `L17c`) ; statut précédent : implémenté (07/12/2026)

## Acceptance criteria

- [x] Constantes produit et chiffres réels (sourcés ou « non trouvé ») proposés avant le code : **aucune constante produit nouvelle** (annoncé au lancement). Seuils repris de l'existant : portée de la jambe `conduite.FOOT_REACH_M` = `shooting.BLOCK_WIDTH_M` = `match.RECEIVER_REACH_M` (1 m), contact `match.CONTROL_RADIUS_M`, roulement `freinage.ROLLING_DECEL_M_S2`, poussée `conduite.TOUCH_PUSH_MPS` (`L17a`). Chiffres réels de fréquence des ballons perdus sur une touche longue : non trouvés.
- [x] Réserve A1 du `L17a` : trajectoire en coordonnées terrain (`conduite.Touch` : origine, direction, vitesse figées à la touche ; `ball_at`, `ball_velocity`, roulement freiné ensuite) ; scènes `test_a_carrier_who_brakes_mid_touch_never_pulls_the_ball_back` (7 m/s → 0 en 1 s en milieu de touche : vitesse du ballon au sol ≥ − 0,1 m/s, aucun écart latéral) et `test_a_ninety_degree_turn_does_not_swing_the_ball_around_him` (pas plus vite que 5 + 3,5 + 0,5 m/s, ligne gardée pendant le virage)
- [x] Interceptions entre deux touches tracées : journal `TOUCHE_LONGUE` avec l'adversaire (`match._touch_intercepted`, test `test_an_opponent_on_the_path_of_the_touch_takes_the_ball_before_the_carrier`) ; indicateurs `conduite : pertes entre deux touches par match` et, par tranche, `perte entre deux touches (part)`, `perte réelle (part)`, `écart évalué / réelle (points)` (`scripts/v2_indicators.py`, `scripts/measure_v2.py`)
- [x] Courbe de calibration du `04c` (sous 3 points par tranche) : tenue dans toutes les tranches de Dribbling (− 0,76 à + 0,17 point) et de gêne de 0 à 0,9 (− 1,50 à + 0,36), comparée à la **perte réelle** (dépossession tirée + tacle gagné + ballon pris entre deux touches). Hors seuil : gêne ≥ 0,9 (− 4,38 point, 0,26 intervalle par match, 26 sur 100 matchs, aucune perte), la même tranche qu'au `L17a` (− 3,7, écart accepté par le propriétaire le 07/12/2026) et le même écart sur la perte tirée (− 4,38) : effectif trop petit, non dû au `L17b` ; **− 4,4 accepté pour le `L17b` par le propriétaire le 07/12/2026** (voir Comments)
- [x] Série avant/après de 100 matchs (PC) ; déterminisme à graine fixée (deux séries de 2 matchs identiques ; scène complète dans les tests)
- [x] Suite complète verte : 4 197 passés, 5 ignorés (NLG), PC, 07/12/2026 ; durée réelle comparée à l'estimation (ci-dessous)

## Ce qui a été fait

- **Trajectoire de la touche** (`v2engine/conduite.py`) : le ballon part de sa position, vers le point de conduite, à la vitesse de course du porteur dans cette direction, plus l'avance (parabole du `L17a`) ; il finit la touche au pied d'un porteur qui garde sa vitesse (`shift_m` : touché à sa hauteur, il est ramené devant ; touché trop loin, la touche est amortie) ; jamais plus vite que course + 3,5 m/s, jamais vers l'arrière ; non rejoint, il roule et s'arrête.
- **Le porteur suit son ballon** (`cerveau.decide`, rôle porteur) : départ arrêté, il conduit vers son point comme avant ; lancé, il court au rendez-vous de la touche (son pied derrière le ballon en fin de touche) à la vitesse de la touche ; ballon hors de portée de sa jambe et touche finie ou ballon dépassé : droit sur le ballon. À chaque décision de conduite, le ballon (à portée) est rejoué vers le nouveau point (`match._execute`).
- **Rejoint** (`match._place_at_foot`) : au contact, ou à portée de jambe passé le temps de la touche ou arrivé à sa hauteur.
- **Ballon pris entre deux touches** (`match._touch_intercepted`) : un adversaire qui touche le ballon (détection des passes, `_contacts`) quand il est **hors de portée de la jambe du porteur** (1 m) le rend libre (journal `TOUCHE_LONGUE`, puis First Touch au contrôle). À portée de jambe, le duel reste la dépossession du `04b`. Un premier essai sans ce seuil donnait 72 ballons pris par match, calibration à + 3 à + 7 points, buts 3,85 sur 20 matchs.
- **Tirage du `04a` en conduite** : la touche trop longue tirée au sort disparaît (`decision.lost_carry_outcome(..., long_touch=False)`) ; sans adversaire qui l'emporte au contact, la perte tirée ne coûte rien (« pertes tirées gardées »). La perte pendant la rotation (`07e`) garde sa touche longue.

## Résultats (100 matchs, PC, `L17a-apres-100.json` → `L17b-apres-100.json`, même commit de base `1d2c82f` pour la série « avant » ; `L17b-comparaison.log`)

- Passes réussies 84,86 → 84,89 % (+ 0,03 ± 0,23) ; buts 5,27 → 5,59 (+ 0,32 ± 0,70, bruit) ; tirs par équipe 16,6 → 17,8 (+ 1,2 ± 0,8, significatif) ; tirs de près 9,8 → 10,2 (bruit).
- Pertes de conduite : touches trop longues tirées 13,95 → 2,08 par match (rotation seulement), remplacées par 8,45 ballons pris entre deux touches ; dépossessions 22,3 → 20,9 ; taux de perte **tiré** par intervalle inchangé (0,0257 → 0,0259), mais pertes de conduite **réelles** 36,2 → 31,4 par match (− 13 % : le ballon pris entre deux touches ne remplace que 60 % des touches longues tirées ; réserve A1 de l'expert, suivi `L17c`).
- Ballon au pied : distance moyenne 0,55 → 0,59 m (toujours décroissante avec Dribbling) ; vitesse de conduite 2,89 → 3,31 m/s (part de la vitesse max 0,32 → 0,36) : le porteur ne freine plus à l'arrivée de chaque point quand son ballon roule devant lui (lien avec le `04d2`).
- Scènes : ligne droite à 5 m/s, distance moyenne 1,0 / 0,77 / 0,66 m à Dribbling 11 / 55 / 99 ; slalom 0,75 m à 3,1 m/s (plus court qu'en ligne droite à 5 m/s, un bon dribbleur plus près).

## Points à vérifier à l'écran

- Le ballon devant le porteur dans les virages serrés et les départs arrêtés ; les ballons pris entre deux touches (le défenseur doit être sur la ligne du ballon, à plus d'un mètre du porteur).

## Comments

- 07/12/2026 — critère du `L17a` « slalom plus court qu'en ligne droite, aussi à la même vitesse » : la comparaison à vitesse égale ne tient plus (0,75 m contre 0,70 m ; dix pas sur quatre-vingts où le porteur, emporté dans le virage, revient chercher son ballon). Décision du propriétaire, dans cette conversation, à la question posée : « Assouplir (Recommandé) ». Le test garde le slalom plus court qu'en ligne droite à pleine vitesse et l'ordre selon Dribbling.
- 07/12/2026 — estimation 3 h 30 (210 min), confiance moyenne ; réel ≈ 5 h (300 min, + 43 %) : la conduite du porteur vers un ballon libre a demandé cinq versions (rendez-vous, poursuite, départ arrêté, touche amortie), chacune mesurée sur des scènes et trois essais de 20 matchs ; le seuil de portée de jambe pour l'interception a été ajouté après le premier essai.
- 07/12/2026 — contrôle qualité, passage 1 : BLOQUÉ (critère de calibration coché alors que la tranche gêne ≥ 0,9 est à − 4,38, au-delà de l'écart − 3,7 accepté au `L17a`). Décision du propriétaire, dans cette conversation, à la question posée : « Accepter -4,4 (Recommandé) ».
- 07/12/2026 — revue expert, passage 1 : APPROVED_WITH_RESERVATIONS. A1 [réserve] : remplacement partiel de la touche longue (8,45 ballons pris contre 13,95 touches tirées), pertes de conduite réelles − 13 %, tirs par équipe 16,6 → 17,8 ; acceptée par le propriétaire, dans cette conversation : « Accepter + suivi (Recommandé) » ; suivi `L17c-calibration-du-risque-de-conduite-sur-la-perte-reelle.md` ; formulation « perte par intervalle inchangée » corrigée (taux tiré, pas perte réelle). A2 [facultatif] : ballon tenu bloqué à la ligne de touche par `clamp_to_pitch` (à traiter si l'écran le montre).
- 07/12/2026 — contrôle qualité, passage 2 : VALIDÉ. Décision de clôture (`cloture.py decision`) : VALIDÉ (expert APPROVED_WITH_RESERVATIONS, réserves acceptées par le propriétaire, QC VALIDÉ).
