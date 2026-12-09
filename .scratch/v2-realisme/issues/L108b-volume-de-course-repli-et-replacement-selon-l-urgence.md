# L108b: Volume de course (2/2) : repli et replacement selon l'urgence

**Origine :** découpage du prérequis A du `L08a` (décisions du propriétaire du 09/12/2026), après `L108a`. Constat, repères réels (Bradley 2009, résumé lu ; seuil 14,4 km/h et distance totale provisoires) et ajustements du propriétaire : voir `L108a-volume-de-course-appels-selon-l-urgence.md`.

**Constat (09/12/2026, sonde de 12 matchs) :** au-dessus de 14,4 km/h, le repli fait 11 à 21 % de la course des attaquants (820 à 860 m chez les ailiers au-dessus de 19,8 km/h), le replacement 13 à 20 % chez les attaquants et 41 % chez les défenseurs. Le repli à la perte se fait toujours à l'intensité du presseur (`defense._PRESS_INTENSITY`, 0,55 à 1,0, ≈ 25 km/h pour un joueur moyen), danger réel ou non ; le replacement sans ballon à 0,45 à 0,65 de la vitesse max (≈ 17 km/h), toujours au-dessus de 14,4 km/h.

**What to build :** urgence = ballon dans la moitié de terrain du joueur (côté de son but).
- **Repli** : urgent, intensité actuelle (courbe du presseur sur le contexte « repli après la perte ») ; sinon course de retour, même contexte, courbe `_RETURN_INTENSITY` = 0,55 à 0,70 (0,625 à la note moyenne).
- **Replacement sans ballon** : urgent, courbe actuelle (`_REPLACE_INTENSITY`) ; sinon trot rapide, `_REPLACE_CALM_INTENSITY` = 0,37 à 0,53 (0,45 à la note moyenne, ≈ 13,8 km/h), Work Rate. Le plancher du marquage et de la couverture (`follow_intensity`) reste la courbe actuelle.
- Valeurs : cibles de calibration dans leurs plages (même règle que `L108a`).

**Hors périmètre :** pressing (`L08c`), défenseurs centraux (écart connu, `L109`), fatigue (`L109`).

**Attributs :** aucun nouveau ; Work Rate et le contexte « repli après la perte » gardent leur rôle.

**Constantes produit (écrites avant le code) :** urgence = ballon dans sa moitié ; `_RETURN_INTENSITY` = (0,625, 0,075, 0,55, 0,70) ; `_REPLACE_CALM_INTENSITY` = (0,45, 0,08, 0,37, 0,53).

**Blocked by :** `L108a`.

**Bloque :** `L109`, `L08a`, `L45`, `L46`, `L47`.

**Status:** livré (09/12/2026), validé expert + QC (réserves acceptées par le propriétaire : écart C1 des attaquants, « J'accepte A1 » ; bornes de la marge Work Rate et hausse cumulée des buts, « J'accepte A1 et A2 »)

## Estimation

2 h 30 de travail effectif (analyse 20 min, développement 40 min, tests 45 min, intégration, sonde et mesures 45 min). Confiance : moyenne. Temps machine à part : sondes, deux séries de 100 matchs, suite complète.

## Révision : urgence individuelle (09/12/2026)

**Décision du propriétaire (réserve A2 refusée, puis modèle validé) :** « Le modèle "course contre la menace" est validé […] Les 3 constantes (35 m, 4 m/s, 0,5 s) sont validées », avec quatre ajustements : Work Rate module la marge ; la menace vient du porteur ou du joueur visé par une passe adverse, lue par Anticipation ; le joueur revient à sa place dans le bloc (pas une coordonnée fixe) ; validation par sonde et série contre `L108a`.

**Ce qui est codé (`defense.retreat_urgent`, appelé par `cerveau.decide` pour le repli et le replacement) :**
- temps de la menace = distance du porteur adverse (ou, passe adverse en vol, du receveur visé une fois la passe lue après son délai de réaction ; avant, du ballon) à la zone de danger (`DANGER_ZONE_M` = 35 m de son but), à sa vitesse vers ce but, au moins `THREAT_MIN_SPEED_MPS` = 4 m/s ;
- perçu avec le délai de réaction d'Anticipation (courbe existante, ajouté au temps) et l'erreur de jugement de Decisions (courbe existante `decision.perception_error`, tirée une fois par épisode sans ballon dans le flux `DEFENSE`) ;
- temps de retour = distance à sa place dans le bloc (`bloc.target` au repli, `bloc.replacement` au replacement : la place suit le ballon et le coulissement) à son allure hors urgence ;
- il sprinte si retour > menace − marge ; marge `_URGENCY_MARGIN_S` selon Work Rate : 99 → 1,0 s, 55 → 0,5 s, 11 → 0 s (proposée par Claude dans la direction donnée par le propriétaire, « plus le Work Rate est élevé, plus la marge est grande », 0,5 s validée à la note moyenne ; **bornes 1,0 s et 0 s acceptées par le propriétaire le 09/12/2026 : « J'accepte A1 et A2 »**) ;
- parti au sprint, il le reste jusqu'à être revenu derrière le ballon ou arrivé à sa place (`bloc.ARRIVAL_M`, 1 m, seuil existant) ; épisode fini dès que son équipe a le ballon (`defense.end_threat_episode`, à chaque pas de son cerveau, quel que soit son rôle) ;
- la ligne médiane ne déclenche plus rien ; son équipe en possession : pas de menace, replacement au trot rapide.

**Critères ajoutés par le propriétaire :**
- [x] V1. Plus de départ groupé robotique : les joueurs partent à des moments différents (sonde `mesures/L108b-sonde-synchronisation.py` : part des départs au sprint faits au même pas qu'au moins deux coéquipiers, contre `L108a`) — départs groupés (3 joueurs ou plus d'une équipe au même pas) 27,5 % → 18,1 % des départs, pas avec 3 départs ou plus 364 → 238 par match (− 35 %) ; le reste vient des autres déclencheurs (pressing, changements de rôle)
- [x] V2. Charge : les attaquants économisent de l'énergie par rapport au `L108a` seul (sonde de charge, énergie finale et course au-dessus de 14,4 km/h) — énergie finale AD 0,67 → 0,72, AG 0,65 → 0,72, BU 0,61 → 0,63, MOC 0,81 → 0,83 ; course au-dessus de 14,4 km/h AD 6 042 → 5 888 m, AG 6 278 → 6 180 m, BU stable (6 263 → 6 273 m) : économie plus faible qu'avec la règle de la ligne médiane (AD 5 806 m), puisque les attaquants sprintent maintenant sur menace réelle, aussi dans le camp adverse
- [x] V3. Sécurité : pas d'augmentation des buts encaissés en transition par rapport au `L108a` (série de 100 matchs) — contre `L108a` : buts en transition − 0,08 ± 0,38, buts après un ballon gagné + 0,08, buts + 0,30, tirs + 0,02 (tous dans le bruit) ; hauteur du bloc inchangée

## Acceptance criteria

- [ ] C1. Chaque poste, course au-dessus de 14,4 km/h entre 0,8 et 1,6 fois le repère de Bradley 2009 (sonde de 12 matchs) — **atteint pour les défenseurs et milieux**, DC 1 835 m (1,0), LB 3 041 m (1,17), RB 3 582 m (1,37), MDC 3 498 m (1,24), MC 4 048 m (1,43) ; **manqué pour les attaquants**, AD 5 806 m, AG 5 964 m, BU 6 121 m (≈ 2,5 fois les 2 341 m des attaquants, 1,9 fois les 3 138 m des excentrés), MOC 5 479 m (1,9 fois le repère des milieux centraux). **écart accepté par le propriétaire le 09/12/2026 (« J'accepte A1 »)**, critère repris aux `L45` à `L47` ; essai `L108c` retiré ; cause : les attaquants bougent sans arrêt (14,4 à 15 km), à reprendre avec `L45` à `L47`
- [x] C2. Appels par match comparables à ± 15 % ; aucun poste sous 10 km de distance totale — appels du banc − 1,8 par match contre `L108a` (dans le bruit) ; DC 10,7 km au plus bas
- [x] C3. Buts par match et tirs par équipe sans écart significatif au-delà de ± 10 % ; buts encaissés en transition défensive dans le bruit — contre `L108a` : buts − 0,02, tirs − 0,30, buts en transition + 0,13, buts après un ballon gagné − 0,20 (tous dans le bruit)
- [x] Déterminisme, suite complète, durée réelle relevée — urgence individuelle corrigée (passage 2) : empreintes identiques sur deux exécutions (`622d89718a25242a`, `c96ffc206921f34b`, `c553d0fcb3c91c40`) ; suite complète, état exact : 4 372 passés, 5 ignorés (tests NLG) ; durée réelle 5 h 30 contre 5 h (2 h 30 + 2 h 30 annoncées pour la reprise, + 10 %). Premier passage (règle de la ligne médiane, retirée) : — empreintes identiques sur deux exécutions (`ee350b344f15fe59`, `6763b6293ef63da1`, `fa47acee12bb4b59`) ; suite complète sur l'état exact (`main` + `L108a` + `L108b`) : 4 366 passés, 5 ignorés (tests NLG, attendu sur le PC) ; durée réelle 2 h 40 contre 2 h 30 (+ 7 %))

## Comments

**09/12/2026, sonde de 12 matchs (PC, `mesures/L108b-sonde-charge.txt`, code `main` + `L108a` + `L108b`) :** au-dessus de 14,4 km/h, voir C1 ; au-dessus de 19,8 km/h, AD 1 864 m, AG 2 000 m, BU 2 048 m, MOC 1 663 m, DC 404 m. Énergie finale : ailiers 0,74, BU 0,63, MOC 0,86, défenseurs et milieux 0,96 à 1,00. Course rapide restante des attaquants : appels 22 à 25 %, replacement et repli 25 à 43 %, marquage 10 à 16 %, pressing 8 à 20 % (détail : `mesures/L108c-sonde-attaquants.txt`).

**09/12/2026, série de 100 matchs (PC ; `mesures/L108b-apres-100.json`, comparaisons `mesures/L108b-comparaison.log` contre `L108a` et `mesures/L108ab-comparaison.log` contre `main`) :** voir C2 et C3 ; contre `main`, buts 5,80 → 6,21 (+ 7 %, dans le bruit), buts en transition 1,75 → 2,32 (significatif, venu surtout du `L108a`, accepté par le propriétaire le 09/12/2026 : « Oui, clôturer »). Hauteur du bloc sans ballon inchangée.

**09/12/2026, documentation :** `docs/CARTE_ATTRIBUTS_V2.md` (Work Rate : replacement hors urgence au trot rapide ; contexte « repli après la perte » : course de retour hors urgence). Tests : `test_v2engine_transition_defensive.py` (repli hors urgence, nouveau test d'urgence), `test_v2engine_intensite_role.py` (replacement au trot rapide hors urgence).

**09/12/2026, revue de clôture, passage 1 :** expert `APPROVED_WITH_RESERVATIONS` (empreinte `cf6e129b…`). A1 (C1 manqué pour AD, AG, BU, MOC) : **acceptée par le propriétaire : « J'accepte A1 »** ; critère de charge repris aux `L45` à `L47`. A2 (urgence = moitié de terrain du ballon, bascule binaire et synchrone) : **refusée par le propriétaire** : « Je refuse la bascule binaire […] L'urgence doit être une décision individuelle, pas un interrupteur global » ; elle doit se fonder sur la distance du joueur au ballon, la distance de l'adversaire au but et sa vitesse, modulée par Anticipation et Decisions, la ligne médiane au plus comme repère ; constante éventuelle proposée avant le code. A3 (facultatif) : commentaire `defense.py` du `_PRESS_INTENSITY` à corriger avec la reprise.

**09/12/2026, mesures de l'urgence individuelle (PC ; sonde de charge `mesures/L108b-2-sonde-charge.txt`, synchronisation `mesures/L108a-sonde-synchronisation.txt` et `mesures/L108b-2-sonde-synchronisation.txt`, série `mesures/L108b-2-apres-100.json`, comparaisons `mesures/L108b-2-comparaison.log` contre `L108a` et `mesures/L108ab-2-comparaison.log` contre `main`) :** course au-dessus de 14,4 km/h, DC 1 778 m (0,97 fois le repère), LB 3 029 m (1,16), RB 3 470 m (1,33), MDC 3 354 m (1,19), MC 4 052 m (1,43) ; attaquants AD 5 888 m, AG 6 180 m, BU 6 273 m, MOC 5 562 m (écart A1 accepté). Contre `L108a` : appels − 7,4 par match (dans le bruit), distance totale la plus basse DC 10,8 km. Contre `main`, cumul `L108a` + `L108b` : buts 5,80 → 6,53 (+ 12,6 %, significatif ; + 0,43 au `L108a` seul, + 0,30 dans le bruit au `L108b`), buts en transition + 0,36 (significatif, venu du `L108a`, accepté).

**09/12/2026, vérifications de l'urgence individuelle :** déterminisme et suite, voir les critères. Un test d'outillage échouait au premier passage (`test_mesure_ecart_meilleur_choix.py`) : la sonde de recalcul des choix ne connaissait pas le dégagement au pied du `L43b`, choisi dans le nouveau déroulé du match 0 ; elle l'écarte désormais comme le geste de la tête (`scripts/mesure_ecart_meilleur_choix.py`). Réserve A3 du passage 1 (commentaire de `_PRESS_INTENSITY`) corrigée.

**09/12/2026, revue de clôture, passage 2 :** expert `REJECTED` (empreinte `e1488d91…`). A1 [bloquant] : la lecture de la menace n'était oubliée que dans `retreat_urgent`, jamais appelé quand son équipe a le ballon (rôles porteur, appel, tenir) : erreur de Decisions figée jusqu'au coup d'envoi et verrou de sprint hérité, départ sans jugement à la perte suivante. Corrigé : `defense.end_threat_episode`, appelé au début de `cerveau.think` à chaque pas ; test par le cerveau réel. A2 [réserve] : verrou jamais levé pour un joueur dont la place est devant le ballon (attaquant qui reste haut) : levé aussi à l'arrivée à sa place (`bloc.ARRIVAL_M`, seuil existant, pas de constante nouvelle) ; test. A3 [facultatif] : docstrings de `retreat_intensity` et `replacement_intensity` mises à jour. Les mesures V1 à V3, le déterminisme et la suite sont refaits sur le code corrigé (fichiers `L108b-3-*`).

**09/12/2026, mesures après les corrections du passage 2 (PC ; `mesures/L108b-3-sonde-charge.txt`, `mesures/L108b-3-sonde-synchronisation.txt`, série `mesures/L108b-3-apres-100.json`, comparaisons `mesures/L108b-3-comparaison.log` contre `L108a`, `mesures/L108ab-3-comparaison.log` contre `main`, vérifications `mesures/L108b-3-verifications.txt`) :**
- V1 : départs groupés 18,2 % des départs (`L108a` : 27,5 %), pas avec 3 départs ou plus 245 par match (`L108a` : 364, − 33 %).
- V2 : énergie finale AD et AG 0,72 (`L108a` : 0,65 à 0,67), BU 0,63 (0,61), MOC 0,84 (0,81) ; course au-dessus de 14,4 km/h AD 5 897 m, AG 6 148 m, BU 6 238 m (`L108a` : 6 042, 6 278, 6 263 m).
- V3 : contre `L108a`, buts en transition + 0,16 ± 0,43 (dans le bruit), buts après un ballon gagné + 0,07.
- C1 (défenseurs et milieux) : DC 1 805 m (0,98 fois le repère), LB 3 058 m (1,17), RB 3 524 m (1,35), MDC 3 549 m (1,26), MC 4 035 m (1,43).
- C2 : appels + 1,2 par match (dans le bruit), distance totale la plus basse DC 10,9 km.
- C3 : contre `L108a`, buts 6,23 → 6,80 (+ 0,57 ± 0,70, + 9 %, dans le bruit mais à surveiller : les trois séries du `L108b` donnent − 0,02, + 0,30, + 0,57), tirs + 0,19. Contre `main`, cumul `L108a` + `L108b` : buts 5,80 → 6,80 (+ 17 %, significatif), buts en transition + 0,60 (significatif).

**09/12/2026, revue de clôture, passage 3 :** expert `APPROVED_WITH_RESERVATIONS` (empreinte `322f1ebe…`) : anomalies du passage 2 corrigées et testées. A1 (bornes de la marge Work Rate, 1,0 s à 99 et 0 s à 11) et A2 (hausse cumulée des buts contre `main` : 5,80 → 6,80, + 17 %, buts en transition + 0,60, significatifs ; part du `L108b` dans le bruit) : **acceptées par le propriétaire : « J'accepte A1 et A2 »** ; suivi des buts et des buts en transition inscrit au `L109`. A3 (facultatif, commentaire long) : laissé.

**09/12/2026, clôture :** contrôle qualité `VALIDÉ`, décision de clôture `VALIDÉ` (expert `APPROVED_WITH_RESERVATIONS`, passage 3, réserves acceptées). Durée réelle 5 h 30 contre 5 h (+ 10 %).
