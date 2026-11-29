# 02b: Report des sorties et relances du gardien (03b3a, 03b3b, 03c1, 03c2)

**Découpé du 02 le 29/11/2026.**

**What to build:** reporter sur la base `v2-attributs-restants/03b3a` (Rushing Out, `e924fb1`), `03b3b` (Eccentricity, `b90ea8c`), `03c1` (Kicking, `1659620`), `03c2` (Throwing, `21837aa`), avec leurs tests ; conflits résolus sur le code de la base (`decision.py`, `possession.py`, `movement.py`). Carte des attributs et indicateurs repris comme au 02a. Repris de la clôture du 02a : `FUMBLE_SPEED_MPS` relevé à (1,6 ; 2,7) m/s (décision du propriétaire du 29/11/2026, « Relever à 1,6-2,7 m/s » : ballon relâché à 1 à 3 m du gardien avec la loi de freinage de la base), borne basse (≥ 1 m) au test du ballon relâché, commentaire corrigé ; § 82 complété (part de la baisse des captés due au retrait de A8) ; commentaire du test Reflexes 12 m / 20 m reformulé.

**Blocked by:** 02a.

**Bloque :** 03.

**Estimation** (29/11/2026) : analyse 20 min, report et résolution 40 min, tests 25 min, intégration et vérifications 25 min ; total 1 h 50 ; confiance moyenne. Révisée à l'ouverture (reprises du 02a) : 2 h 05, seuil de 2 h dépassé de peu, non redécoupé (une série par lot). Temps machine à part : série après (40 min), suite complète (17 min).

**Status:** livré (29/11/2026), validé expert + QC (réserves A1 à A3 acceptées par le propriétaire : portées de Kicking et longs ballons du gardien revus au `v2-collectif/22c` ou au `15e`, mesures V1 et V2 reportées au § 83 au ticket `03`)

## Acceptance criteria

- [x] Tests des quatre tickets repris et verts ; suite complète au compte attendu : 3 734 passés, 0 ignoré, 14 désélectionnés (3 700 + 34) ; quatre tests adaptés, voir Résultats
- [x] Série de 50 matchs appariée avant (après le 02a) / après : sorties, sorties inattendues, relances longues au pied et à la main, possession après relance ; comparées aux séries livrées sur la branche (`docs/INDICATEURS_V2.md` § 83 ; séries forcées de la branche non rejouées, voir Résultats)
- [x] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions (matchs 0 et 1 : `85550ec6…`, `4c6fe808…`)
- [x] Carte des attributs et indicateurs repris pour ces quatre tickets (carte : lignes appliquées par les commits d'origine, portées du Kicking mises à jour ; § 83 ; renvois des tickets 03b3a, 03b3b, 03c1, 03c2)

## Résultats (29/11/2026)

- Report : cherry-pick sans commit de `e924fb1`, `b90ea8c`, `1659620`, `21837aa` ; documents des commits d'origine : version de la base (déjà réunis au 01a), sauf la carte (lignes appliquées sans conflit).
- Conflits résolus : gardes et rayons des attributs (union : Rushing Out (Tendency), Eccentricity, Kicking, Throwing ajoutés aux attributs de la base) ; `gardien.race` : point visé par `loose_ball_target` de la base (loi de freinage), sans le frottement de la branche ; `match._play_restart` : lancement en l'air de la base (`_launch_aerial`) avec la passe frappée selon Kicking (`lofted`) ; `possession` : `_launch_speed` et `max_pass_reach_m` avec plafond `cap_mps` sur la loi de freinage (`freinage.launch_speed`, `distance_to_slow`), `keeper_kick_reach_m` ; `movement.PlayerState` : `in_hands` à côté de `height_m` de la base ; réception : `in_hands` après l'enregistrement de la base (`band`).
- Kicking : vitesses de la branche inchangées ; portées 72 / 77,5 / 82 / 86 m à 35 / 60 / 80 / 99 avec la loi de la base (52,9 à 65,4 m sur la branche) ; commentaire de `possession` et carte mis à jour.
- Tests adaptés au modèle de la base : (1) `test_v2engine_relance_au_pied` : portées attendues de la loi de freinage ; receveur de la scène de décision à 80 m (entre les portées à 60 et à 80) au lieu de 61 m ; ballon en l'air reconnu à `vz > 0` (la base n'a plus de mode « aérien » qui retient le ballon) ; (2) `test_v2engine_relance_a_la_main` : match de 45 min au lieu de 15 à la même graine (aucun arrêt capté en 15 min sur la base, premier ballon en main à la 38e minute).
- Reprises de la clôture du `02a` : `FUMBLE_SPEED_MPS` (1,6 ; 2,7) m/s, décision du propriétaire du 29/11/2026 (« Relever à 1,6-2,7 m/s »), arrêt à 1,04 à 2,83 m ; test : vitesse dans les bornes de la constante et arrêt complet entre 1 et 3 m ; commentaire de `shooting` corrigé ; § 82 complété (part de la baisse des captés due au retrait de A8) ; commentaire du test Reflexes 12 m / 20 m reformulé (observation).
- Série et lecture : § 83. Sorties + 0,92 par match et gardien plus haut de 0,48 m (significatifs, sens de la branche) ; buts − 0,70 [− 1,54 ; + 0,14], dans le bruit, sens opposé aux légères hausses de la branche, à surveiller au `22c`. Séries forcées de la branche non rejouées (25 à 40 min chacune) : l'effet de chaque note est prouvé par les scènes de test reprises.
- Suite complète : 3 734 passés, 0 ignoré, 14 désélectionnés (16 min 29). Déterminisme : matchs 0 et 1 rejoués deux fois, mêmes empreintes (`85550ec6…`, `4c6fe808…`).
- Temps machine : série après 35 min, suite 16 min, déterminisme 9 min.

## Comments

**29/11/2026, clôture, passage 1.** Expert : demande de vérifications (sorties inattendues et relances en match), exécutées (V1 : `03b3b-serie.py`, V2 : `03c-serie.py`, 50 matchs chacune, empreinte du dépôt inchangée), puis APPROVED_WITH_RESERVATIONS (empreinte `4d9c6d25…`). QC : VALIDÉ (réserve de forme : séries forcées de la branche non rejouées). Clôture : VALIDÉ (réserves acceptées).
- Mesures V1 : 0,120 sortie inattendue par gardien et par match (branche 0,18), 0 sous Eccentricity 41, 1 ballon gagné sur 12, 1 but encaissé dans les 15 s. V2 : lancers 1,27 par gardien et par match, 10,8 m, 95,2 % gardés ; longs ballons 4,28, 31,0 m (90e centile 46,8), 81,0 % gardés ; sorties de but longues 55,2 %.
- A1 [réserve] portées de Kicking 71,7 à 85,8 m au lieu de 52,9 à 65,4 m (vitesses inchangées, loi de freinage de la base) ; acceptée par le propriétaire : « J'accepte, revoir au 22c ».
- A2 [réserve] longs ballons du gardien plus courts que sur la branche (31,0 m contre 41,4 m ; 81 % gardés contre 85,8 %), non attribuables à ce ticket, cause probable le modèle de hauteur de la base ; acceptée : « J'accepte, mesure plus tard » : `03c-serie.py` sur `ec6cc03` au `15e` ou au `22c`.
- A3 [réserve] critère 2 coché avant les mesures V1 et V2 ; acceptée : « J'accepte, report au 03 » : V1, V2 et l'écart A2 au § 83 au début du ticket `03`.
- A4 [facultatif] plafond `hauteur.MAX_STRIKE_MPS` : frappe plus tendue au-delà de 30 m/s horizontaux (cibles au-delà de 66 m), à voir avec `15b`. A5 [facultatif] `in_hands` reste vrai quand le gardien conduit hors de sa surface (repris de la branche), au `05a` ou `10b`. A6 [facultatif] borne de vitesse du test du ballon relâché lue sur la constante.
- À surveiller : contacts francs entre coéquipiers + 5,7 par match, buts − 0,70 (22c).
- Durée : estimée 2 h 05 ; réelle environ 2 h 00 (registre) ; temps machine en plus des vérifications : 1 h 20 (V1, V2).
