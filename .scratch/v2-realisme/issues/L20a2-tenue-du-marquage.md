# L20a2: Tenue du marquage : le marqueur ne tient pas sa distance au départ de la passe

**Status:** livré (20/12/2026), validé expert + QC ; étape 1 (diagnostic, mesure seule) : Q0 négative, cause non confirmée (instrument limité, réserve A1 acceptée), pas de correctif (condition du propriétaire), dette D-45 portée par `L20a3` ; phase 2 (défense), deuxième partie de `L20a`, découpé le 20/12/2026 sur décision du propriétaire (« GO découpage L20a1, L20a2, L20a3, lancer L20a1 ») ; après `L20a1`.

**Constat mesuré (M2 du `L20a`, 100 matchs, PC, `L20a-m2-100.log`) :** au départ d'une passe vers un receveur marqué, le marqueur est à 7,17 m en médiane (quartiles 4,30 / 11,53) de son attaquant pour une distance de marquage visée de 2,92 m : écart médian 4,38 m ; il est à 7,17 m de son point de marquage et court vers lui à 3,18 m/s ; son titre date de moins de 1 s dans 31,9 % des cas. Pendant le vol, il perd son titre (`v2engine/defense.py:620-629`, M1 : jamais presseur dans 81,4 % des cas).

**Systémique : diagnostic d'abord (aucun code avant le résultat).** Hypothèses à départager, écrites au lancement avec leur règle à trois issues (DEC-108) : le titre change trop souvent (attribution `_closest_to` recalculée, `:701-721`) ; le point de marquage bouge plus vite que le marqueur (cible sur la position perçue de l'attaquant) ; le marqueur arrive d'une autre tâche (bloc, couverture) au moment où l'attaquant entre dans `DANGER_M`. Puis correctif à la cause, et conservation du titre pendant le vol (conception de Fred).

**Blocked by :** `L20a1`. **Bloque :** `L20a3`, `L20b`, `L54`.

## Décision du propriétaire au lancement (20/12/2026)

Texte du propriétaire : « lance L20a2 — diagnostic seul, aucun code avant résultat. Critères, définition du marqueur et dénominateur écrits avant la série. Si le diagnostic ne confirme pas le marqueur à 7 m comme cause, pas de correctif. » ; « Ordre phase 2 : L20a2 → L20a3 → L20b → L23 → L99 → L152 → L164 → L52 → L93 → L65 → L55 → L57 → L54 (porte 2). » ; « D-43 : porteur nommé avant clôture, sinon « cas restant » avec rendez-vous. D-42 reste portée par L24. » ; « L20a1 : ne fusionne pas avant la porte 2. Pas de cinquième version sur L20a2. »

Conséquences : aucun fichier de `v2engine/` dans l'étape 1 ; l'étape 2 (correctif) n'est créée que si Q0 est positive **et** Q1 désigne une cause ; un correctif qui échoue n'est pas repris en versions successives : arrêt et retour au propriétaire.

## Étape 1 — Diagnostic (contrat écrit le 20/12/2026, avant la série)

**Moteur mesuré :** `claude/v2-realisme-staging` au `f3c0d672` (`L20a1`, quatrième version). **Machine :** PC, graines 0 à 99, 18 processus.

**Marqueur attitré (définition, reprise de M2) :** défenseur dont l'affectation `MARQUAGE` vise le receveur au dernier `DefensiveRoles.update` avec un porteur avant le départ de la passe. **Départ de la passe :** premier `update` sans porteur, receveur visé de l'équipe du passeur (comme M1 et M2). **Point de marquage :** cible de cette affectation (`_goal_side` de la position perçue, à `marking_distance_m`).

**Dénominateur commun :** départs de passe vers un receveur de champ ayant un marqueur attitré, un par passe (M2 : 409 par match).

**Q0 — le marqueur à 7 m est-il la cause ? (condition du propriétaire)**
- **Échec de tenue à la réception, capacité :** depuis son état réel au départ de la passe, le marqueur ne peut pas atteindre, avant le ballon, son point de marquage autour du point de réception (côté but du point de réception, à `marking_distance_m`) : temps d'arrivée commun (`arrival_time_s`) + délai de réaction (`reaction_delay_s`) > temps de vol réel (`freinage.travel_time_s`, arrêt du ballon sinon). C'est la capacité, pas le comportement : le titre perdu pendant le vol (M1) relève de `L20a3`.
- **Contrefactuel « marqueur tenu » :** le même marqueur, placé au départ de la passe à son point de marquage autour de la position réelle du receveur, avec la vitesse du receveur ; même calcul.
- **Second contrefactuel (information) :** marqueur placé au même point, avec sa vitesse réelle ; s'il n'atteint pas le point quand le premier l'atteint, la cause est l'orientation de la course, pas la distance.
- **Dénominateur Q0 :** départs en échec de capacité. **Statistique :** part de ces départs où le marqueur tenu aurait atteint le point (la distance au départ suffit à expliquer l'échec), intervalle à 95 % par grappes de match.
- **Règle :** **positive** (intervalle entièrement au-dessus de 50 %) et départs en échec de capacité au moins 20 % du dénominateur commun : la distance au départ est la cause ; Q1 est lue. Intervalle au-dessus de 50 % mais échec sous 20 % des départs : **ambiguë** (cause sans poids), retour au propriétaire. **Négative** (entièrement en dessous) : même tenu, le marqueur n'arrive pas ; la distance n'est pas la cause ; **pas de correctif** (décision du propriétaire), dette nommée et retour au contrat de `L20a3` (Fred, niveau 3, puis propriétaire). **Ambiguë :** graines 100 à 199, puis le propriétaire tranche.

**Q1 — d'où vient l'écart ? (lue seulement si Q0 est positive)** Dénominateur : départs **en échec de capacité et** dont l'écart à la distance de marquage dépasse 2 m (seuil de M2) ; le même classement sur l'écart > 2 m seul est rapporté en information. Chaque départ reçoit une seule classe :
- **C1, relais (H1, le titre change trop souvent)** : titre de moins de 1 s, et un autre défenseur marquait cet attaquant dans les 2 s précédant l'attribution ;
- **C3, nouvelle tâche (H3, le marqueur arrive d'ailleurs)** : titre de moins de 1 s, sans autre marqueur de cet attaquant dans les 2 s précédentes (rôle précédent du marqueur et entrée récente de l'attaquant dans `DANGER_M` relevés en information) ;
- titre d'au moins 1 s, rapprochement du point de marquage sur la dernière seconde (baisse de la distance au point, m/s) :
  - **C2, le point fuit (H2)** : rapprochement < 0,5 m/s et point qui se déplace à 2 m/s ou plus ;
  - **C4, le marqueur ne court pas** : rapprochement < 0,5 m/s et point qui se déplace à moins de 2 m/s ;
  - **C5, en approche** : rapprochement ≥ 0,5 m/s (titre pris de loin, pas encore arrivé ; écart à l'attribution relevé).
- **Règle :** une classe parmi C1 à C4 dont l'intervalle est entièrement au-dessus de 50 % est la cause : **positive**, l'étape 2 (correctif à la cause, dans la couche de la classe) est écrite et soumise avant le code. Aucune classe : **ambiguë**, tableau des classes à Fred puis au propriétaire (regrouper, étendre la série ou clore en dette), sans code. Une victoire de C5 (en approche, couche à corriger non désignée) donne l'issue **ambiguë**, jamais un correctif. C2 et C4 sont des sous-cas du titre stable : si leur somme dépasse 50 % sans qu'aucune ne le fasse seule, c'est le cas ambigu.
- Les seuils 1 s, 2 s, 2 m, 0,5 m/s et 2 m/s sont des seuils de lecture de la sonde, jamais des constantes du moteur.

**Avis de Fred sur le contrat (20/12/2026, niveau 1, appliqué avant la série) :** Q0 teste la condition du propriétaire ; trois biais corrigés : part des départs en échec exigée (Q0 presque positive par construction), second contrefactuel à vitesse réelle (vitesse confondue avec la distance), Q1 sur l'intersection des deux dénominateurs ; C5 vainqueur = ambiguë.

**Essai (2 matchs, graines 0 et 1, PC, ne sert à aucune décision) :** sonde neutre 2 sur 2, autotest passé ; M2 reproduite (écart médian 4,16 m, distance médiane 7,23 m, titre récent 32,6 %) ; capacité réelle 1,7 %, capacité « tenue » 1,9 %, Q0 0,4 %. L'instrument est aveugle : le délai de réaction (`reaction_delay_s`, `anticipation.py:32`, 0,4 à 1,0 s, 0,72 s pour un joueur moyen) est compté comme un temps d'arrêt et dépasse presque tout le vol (0,50 / 0,70 / 0,80 s) ; Q0 sortirait négative par construction, par le délai et non par la distance.

**Fred (20/12/2026, niveau 3) :** option (c) : pendant le délai de réaction, chaque marqueur (réel et tenu) continue sur sa lancée (vitesse du départ de la passe), puis le temps d'arrivée commun se calcule depuis la position atteinte ; version actuelle (arrêt pendant le délai) gardée en information ; autotest ajouté avec un vol réaliste de 0,7 s. Ni (a) garder l'arrêt (le test est aveugle, physiquement faux), ni (b) retirer le délai (lecture instantanée, favorise le marqueur tenu). Si Fred se trompe : le marqueur tenu paraît plus capable qu'en réalité et Q0 penche vers « positive » ; un correctif resterait soumis à Q1 et au propriétaire avant le code. Critère écrit avant la série modifié après un essai, et qui décide du « pas de correctif » : **question au propriétaire avant la série**, en attente.

**Décision du propriétaire (20/12/2026, avant la série) :** « A. Pendant le délai de réaction, le marqueur continue de courir sur sa lancée, puis corrige vers son point. B refusé : l'immobilité est un artefact de calcul, pas un comportement — il rend Q0 négative par construction (1,9 %). C refusé : compréhension instantanée = Anticipation supprimée, avantage sans attribut. » Avec cinq conditions : vérifier que le moteur fait déjà A ; symétrie pour le receveur (et le gardien) ; Anticipation reste l'attribut du délai (« un attribut, un seul effet ») ; pré-enregistrement du changement de modèle, seuils et règle inchangés ; D-43 portée par `L23`.

**Pré-enregistrement (20/12/2026, avant la série) : modèle de mesure B → A.**
- **Raison :** essai de 2 matchs (ne sert à aucune décision), capacité « tenue » 1,9 % en modèle B : artefact du délai compté à l'arrêt.
- **Modèle A :** la capacité (réelle et tenue) se calcule par la loi du moteur `movement.time_to_reach_s(marqueur, point, delay_s=reaction_delay_s(marqueur))` (`movement.py:262`, L163, DEC-076) : pendant le délai, il garde sa vitesse, puis il court au point avec sa montée en vitesse. Point atteint à `bloc.ARRIVAL_M` près (1 m, constante existante, `bloc.py:143`). Vol plus court que le délai : sa position sur sa lancée à l'arrivée du ballon, à 1 m près. Le modèle B reste rapporté en information.
- **Inchangés :** dénominateurs, seuils de Q0 (50 %, 20 % de départs en échec, 2 000 échecs au moins), classes et seuils de Q1, règle de décision (positive, négative, ambiguë ; pas de correctif si Q0 n'est pas positive). L'essai n'est pas une série : aucun seuil réécrit.
- **Point 2, le moteur fait-il A ? (lu dans le code)** Le corps d'un joueur n'est jamais figé : sa vitesse tend vers la vitesse voulue avec la constante de temps de son Acceleration (`movement.py:425`), il garde donc son élan. La loi A existe dans le moteur (`time_to_reach_s`, paramètre `delay_s`), mais aucune estimation de la défense ne l'utilise : elles ajoutent le délai de réaction comme un temps mort à l'arrêt, c'est-à-dire le modèle B (`reception.pinned_from_behind`, loi du `L20a1`, `reception.py:111` ; `defense._keep`, `defense.py:602` ; couvreur `:844` ; compensation `:924` ; chasseur `cerveau.py:167`). `decision.py:58-69` a un troisième modèle (élan gardé pendant `REACTION_S` = 0,3 s fixe, sans attribut). Le vrai marqueur, lui, change de cible dès le départ de la passe, sans délai (rôles recalculés à chaque pas, `defense.py:620-626`). A est donc un **contrefactuel de capacité** fondé sur la loi de mouvement du moteur, pas le comportement observé. Le défaut (trois modèles du même délai, estimations en B) est inscrit en dette nommée **D-44** (`docs/DETTES.md`). Un correctif éventuel devra changer le moteur par une loi, avec critères pré-enregistrés.
- **Point 3, symétrie :** le receveur du moteur va à son point de réception sans délai, à vitesse de pointe (`anticipation.meeting_point`, `:83-95`). Q0 se lit sur ce receveur réel, pour le marqueur réel comme pour le marqueur tenu : aucun comportement du receveur n'est simulé. Le receveur réel étant plus rapide qu'un receveur en A, ce choix désavantage le marqueur, et Q0 penche vers « la distance n'est pas la cause », jamais l'inverse. La variante « receveur en modèle A » (lancée pendant son propre délai, puis course au ballon ; comportement absent du moteur, déclaré comme tel ; ballons au sol) est rapportée en information. Gardien : hors de la population (receveurs et marqueurs de champ).
- **Point 4, Anticipation :** le délai reste `reaction_delay_s` (Anticipation seule, `anticipation.py:32-39`), avec la même durée ; A change ce qui se passe pendant le délai (élan gardé), pas sa durée. Aucun autre attribut n'entre ; un seul effet d'Anticipation dans la mesure.
- **Autotest ajouté :** vol réaliste de 0,7 s, marqueur au point (A : atteint ; B : non atteint) ; marqueur lancé vers son point.

**Information (jamais lue pour les règles) :** écart, distance et ancienneté par poste (avant-centre à part) ; répartition du rôle précédent du marqueur ; écart à l'attribution ; reproduction des chiffres de M2 (écart médian 4,38 m, titre récent 31,9 %) sur le moteur du `L20a1`.

**Validité de l'instrument :** sonde neutre (empreintes identiques à `L20a1-v4-sonde-100.json`, 100 sur 100) ; autotest du contrefactuel (marqueur au point avec un long vol : atteint ; à 40 m avec un vol court : non atteint) et du classement (une scène par classe).

**Puissance :** environ 41 000 départs sur 100 matchs (M2) ; demi-largeur attendue de l'intervalle de Q0 sous 2 points ; sous 2 000 départs en échec, Q0 est déclarée ambiguë.

**Classification de l'étape 1 :** mesure seule. **Critère d'arrêt :** règles appliquées ; étape 2 créée seulement si Q0 et Q1 sont positives.

**Estimation de l'étape 1 :** 1 h 15 (contrat 20 min, sonde et autotest 35 min, lecture et rapport 20 min). Confiance : moyenne. Machine à part : sonde d'environ 13 min (18 processus).

### Résultat (20/12/2026, 100 matchs, graines 0 à 99, PC, 18 processus, 12,7 min)

Sonde `.scratch/v2-realisme/mesures/l20a2_sonde_cause_ecart.py`, journal `L20a2-sonde-100.log`, données `L20a2-sonde-100.json`. **Validité :** empreintes identiques à `L20a1-v4-sonde-100.json` 100 sur 100 (neutre) ; autotest passé (10 contrôles, dont le vol réaliste de 0,7 s) ; 413,1 départs par match (41 309) ; M2 proche (écart médian 4,34 m contre 4,38 ; distance médiane 7,15 m contre 7,17) ; titre récent 35,1 % [34,6 ; 35,6] contre 31,9 % : + 3,2 points, hors intervalle, moteur du `L20a1` (réserve A3 de l'expert, rédaction).

**Q0 (critère déclaré, modèle A) :** départs en échec de capacité 40 267, soit **97,5 %** des départs (seuil 20 % atteint, seuil 2 000 atteint) ; parmi eux, le marqueur tenu aurait atteint son point dans **2,8 % [2,6 ; 3,0]** : **issue négative.** Même placé à sa distance de marquage au départ de la passe, le marqueur n'est presque jamais à 1 m de son point à l'arrivée du ballon. **Cause non confirmée, instrument limité** (réserve A1 de l'expert, acceptée par le propriétaire) : le délai de réaction (0,72 s) dure au moins autant que la plupart des vols (0,60 s) ; pendant ce temps le marqueur tenu suit sa lancée, et le critère se réduit à « le receveur s'écarte de moins de 1 m (`ARRIVAL_M`) de sa propre course », presque indépendamment de la distance de départ ; la variante « receveur en modèle A » (15,2 %) va dans ce sens. La proximité du marqueur à la réception (réelle contre tenue) n'a pas été mesurée.

**Règle appliquée :** pas de correctif (décision du propriétaire au lancement) ; Q1 non lue ; dette nommée **D-45** ; retour au contrat de `L20a3` (Fred, niveau 3, puis propriétaire) ; la capacité contrefactuelle d'un marqueur tenu (4,5 %) n'est pas la métrique de la condition du `L20a3` (atteinte observée parmi les marqueurs déjà à leur distance, 5,0 % en M2) : elle se remesure au lancement du `L20a3`, avec la distance marqueur–receveur à l'arrivée du ballon, réelle contre tenue, avant tout jugement de cause.

**Information (jamais lue pour la règle) :**
- capacité réelle 2,5 % [2,3 ; 2,7], capacité tenue 4,5 % [4,3 ; 4,8] ; temps de vol 0,50 / 0,60 / 0,80 s ;
- modèle B (délai à l'arrêt) : capacité réelle 1,7 %, tenue 1,9 %, Q0 0,3 % : A ne change pas le sens de l'issue ;
- variante « receveur en modèle A » (absente du moteur, déclarée ; ballons au sol, 98,0 % des départs) : Q0 15,2 % [14,5 ; 15,8], toujours négative ; un receveur qui réagirait lui aussi avec délai ne suffit pas à rendre la distance responsable ;
- second contrefactuel (point tenu, vitesse réelle du marqueur) : 3,4 % des échecs ; parmi les cas atteints par le marqueur tenu, 32,1 % ne le sont plus à sa vitesse réelle (orientation de la course, effet minoritaire sur une part déjà faible) ;
- classes de Q1 (non lues) : en approche 44,1 %, nouvelle tâche 30,4 %, relais 11,5 %, point qui fuit 10,9 %, ne court pas 3,2 % ; titre récent : rôle précédent aucun 65,5 %, marquage d'un autre 17,5 %, presseur 9,9 %, couverture 5,1 % ; attaquant entré dans `DANGER_M` depuis moins de 1 s : 6,0 % ;
- avant-centre : distance 4,90 m en médiane, capacité réelle 6,0 %, tenue 9,0 %.

**Lecture (à confirmer par la mesure de proximité du `L20a3`) :** le receveur du moteur va au ballon sans délai, à vitesse de pointe (`anticipation.meeting_point`), alors qu'un défenseur paie un délai de réaction d'Anticipation de 0,4 à 1,0 s pour une passe de 0,5 à 0,8 s. L'écart naît au moins en partie pendant le vol. C'est la question du `L20a3` (conduite du marqueur pendant le vol) et de D-44 (modèle du délai), pas celle de la tenue avant la passe.

**Classification :** mesure seule (aucun fichier de `v2engine/`). **Critère d'arrêt :** atteint (règle appliquée, issue négative).

**Dette D-45 (`docs/DETTES.md`) :** le marqueur est à 7,15 m de son attaquant au départ de la passe (écart à sa distance de marquage 4,34 m) ; cause de l'échec de tenue non confirmée (Q0 2,8 %, instrument limité) ; proximité à la réception non mesurée ; porteur `L20a3` ; rendez-vous porte 2 (`L54`).

**Témoins (moteur inchangé, règle 4) :** sans objet, aucun code ; ceux du `L20a1` valent (buts 6,26, tirs 35,6 par match).

**Tests :** suite complète PC (en parallèle, 6 min 15) : 4 546 passés, 5 ignorés (tests NLG, venv absent), même compte que le `L20a1` ; aucun test ajouté (aucun code moteur) ; points à vérifier à l'écran : aucun (moteur inchangé).

**Estimation et durée réelle :** estimé 1 h 15 pour l'étape 1 ; réel environ 1 h 50 (écart + 47 %), dû à deux allers-retours de conception de la mesure avant la série (biais relevés par Fred, puis le délai compté à l'arrêt, décision du propriétaire et vérifications demandées). Machine : deux essais de 2 matchs (2 min chacun) et une série de 12,7 min.

## Estimation

2 h (diagnostic 1 h, correctif 1 h). Confiance : faible. Machine : sonde et séries avant et après.
- 20/12/2026, clôture, passage 1 : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ. A1 (FOND, interprétation causale plus forte que l'instrument) acceptée par le propriétaire : « Accepter A1 (Recommandé) » ; A2 (FOND, critère 1 du `L186` tautologique) acceptée : « Accepter A2 (Recommandé) » ; A3 (RÉDACTION, « M2 reproduite ») corrigée ; A4 (facultatif, deux tickets dans une clôture) noté. Décision de clôture : VALIDÉ.
