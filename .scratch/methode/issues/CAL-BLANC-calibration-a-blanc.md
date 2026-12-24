# CAL-BLANC: Calibration à blanc

**Status:** livré (24/12/2026), validé expert + QC (DEC-261) ; section « Outillage et méthode » ; copie jetable, aucun réglage gardé.

**What to build :** une réponse écrite à une question : avec les leviers qui existent aujourd'hui, peut-on approcher **4,5 puis 2,7 buts par match**, par lesquels, et les attributs restent-ils visibles ? Les essais se font dans une copie du moteur hors du dépôt, effacée à la fin.

**Classification :** mesure seule ; aucun fichier de `v2engine/` modifié dans le dépôt. **Critère d'arrêt :** environ 3 h, ou issue « négative » ci-dessous pour 4,5 : réponse « non atteint, levier manquant ».

## Contrat (écrit avant tout essai)

- **Leviers** : valeurs continues déjà présentes dans le moteur, listées ci-dessous avant le premier essai ; ni règle nouvelle, ni seuil. Chacun est essayé seul, puis les plus efficaces ensemble.
- **Liste des leviers (écrite le 24/12/2026, avant le premier essai)**, un seul essai par levier, valeur choisie large pour voir une direction :

| Levier | Valeur du moteur → essai | Ce que verrait le spectateur |
|---|---|---|
| conduite | garder le ballon au contact, `_KEEP_BALL` 0,83 → 0,70 | le porteur perd plus souvent le ballon quand on le serre |
| lecture | lire la passe adverse, `_READ_PASS` 0,40 → 0,60 | plus de passes coupées |
| marquage | distance au joueur marqué, `_MARKING_M` 2,5 → 1,5 m | des attaquants moins libres |
| ligne | hauteur de la dernière ligne, `LINE_HEIGHT_M` 35 → 28 m | moins d'espace dans le dos |
| appels | appels en profondeur, `_DEPTH_RUN` 0,35 → 0,15 | moins de courses dans le dos |
| contre | tir contré par un défenseur sur la trajectoire, `BLOCK_CHANCE` 0,6 → 0,9 | plus de tirs contrés |
| dispersion | imprécision du tir, `SHOT_ERROR_SIGMA_RAD` 0,18 → 0,25 | plus de tirs à côté |
| gêne | effet du défenseur sur le tir, `SHOT_ERROR_PRESSURE_GAIN` 1 → 2 | tir plus raté quand on est serré |
| gardien | réaction, `KEEPER_REACTION_S` 0,30 → 0,22 s | plus d'arrêts |

- **Bornes déplacées avec trois leviers** (dit ici parce que l'attribut y vit) : lecture, plafond 0,80 → 0,90 ; marquage, amplitude 1,5 → 1,0 et bornes 1 à 4 m → 0,5 à 2,5 m ; appels, amplitude 0,25 → 0,15 et bornes 0,10 à 0,60 → 0,05 à 0,30.
- **Combinaison** : les leviers dont l'écart apparié est négatif, du plus fort au plus faible, ajoutés ensemble : combinaison A = les trois premiers, B = tous ceux qui baissent (C = les cinq premiers, seulement s'ils sont six ou plus) ; 20 matchs chacune, graines 1 à 20. **Retenue** pour 4,5 : la plus petite dont la baisse appariée vaut au moins 0,9 but (5,41 − 4,5) ; pour 2,7 : au moins 2,7 buts ; si aucune n'y arrive, celle qui baisse le plus. La moyenne brute ne sert pas à choisir : sur les graines 1 à 20, le moteur d'aujourd'hui est déjà à 4,95 (5,56 sur 21 à 99). À 20 matchs, un écart apparié a un intervalle d'environ ± 1,5 but : un levier seul peut être mal classé ; seul le rejeu sur des graines neuves (21 à 99) donne la réponse. **Si la combinaison retenue rate la cible au rejeu**, la suivante, plus grande, est rejouée, jusqu'à la plus forte ; « levier manquant » seulement si l'issue de la plus forte est négative (voir Issues). La réponse dit combien de combinaisons ont été rejouées : plusieurs essais sur les mêmes graines aident un peu le hasard.
- **Protocole** : 20 matchs, graines 1 à 20, PC, comparés graine par graine au moteur d'aujourd'hui ; combinaison retenue rejouée sur 79 matchs, graines 21 à 99. Moteur de base : série existante `L57b-apres2-100.json` (même moteur ; match d'essai identique).
- **Lecture** (corrigée le 24/12/2026 avant la série ; seul un contrôle technique d'un match par levier, graine 1, avait été joué, aucun choix n'en a été tiré ; réserve A5 de l'expert : l'ancienne règle, « l'intervalle contient la cible », pouvait être remplie sans aucun réglage) : une cible est **atteinte** si la baisse appariée est démontrée (intervalle à 95 % sous 0) et si la moyenne est au plus égale à la cible ; **établie** si la borne haute de l'intervalle l'est aussi ; sinon **non atteinte**. À 20 matchs, l'intervalle vaut environ ± 1,0 but (± 19 %) : une direction seulement ; à 79 matchs, environ ± 0,5 but pour la moyenne et ± 0,75 pour l'écart apparié (calcul du contrôleur de sonde, écarts supposés indépendants). La base vaut 5,56 sur les graines 21 à 99 : il faut y perdre 1,06 but pour 4,5 et 2,86 pour 2,7. Puissance à 79 matchs pour « atteinte » à 4,5 : 45 % si la vraie baisse est de 0,9 but, 83 % à 1,2, 98 % à 1,5 ; « établie » : environ une chance sur deux à 1,5 but, 96 % à 2.
- **Moteur de base sur les graines 1 à 99** : 5,43 buts par match, donc au-dessus des deux cibles.
- **Prix payé** : tirs, tirs cadrés, xG, passes, passes réussies, centres, corners, face-à-face, fautes et tacles rapportés à côté, hors-jeu compris (`docs/SANITY_BAND.md`). L'xG se compare à la base pour conduite, lecture, marquage, ligne et appels seulement : contre, dispersion, gêne et gardien changent la règle de calcul de l'xG elle-même ; pour eux, lire les tirs et les face-à-face.
- **Levier gardien** : la borne basse du temps de réaction (0,18 s) ne bouge pas ; à 0,22 s, Reflexes ne compte plus au-dessus de 85.
- **Outils** : `.scratch/methode/mesures/cal_blanc.py` (copies et matchs) et `cal_blanc_analyse.py` (lecture), validés avant la série : `cal-blanc-validation.txt` ; la lecture « prix » et la préparation des copies ont été corrigées et validées après, à la revue (ajouts datés du même fichier), sans rejouer de match.
- **Attributs** : sur la combinaison retenue, Aggression, Tackling, Decisions (visibles aujourd'hui entre 60 et 85), équipe à 85 contre équipe à 60, 20 matchs par attribut (indices 602 à 621 : 10 affiches jouées deux fois, rôles inversés), **moteur d'aujourd'hui et combinaison retenue pour la cible la plus basse atteinte ; si aucune ne l'est, la plus forte combinaison rejouée**, pour ne pas imputer à la calibration un effet déjà perdu ; métriques d'ATT-01b (fautes, tacles gagnés, écart au meilleur choix ; buts / xG pour Finishing), intervalle sur les 10 moyennes par affiche (Student) ; Anticipation, lue par le levier « lecture », en « effet encore établi » (+ 13 % en décembre, sous 15 %) ; Finishing en information (aucun effet établi aujourd'hui, D-27) ; « reste visible » : intervalle hors de 0 dans le bon sens et écart d'au moins 15 %.
- **Portée de la réponse sur les attributs** : elle vaut pour ces attributs seulement. Dribbling, Marking, Off the Ball et Reflexes, que d'autres leviers touchent, ne sont pas testés ici (`ATT-02`). Decisions est lu par l'écart au meilleur choix, une grandeur interne, pas un effet à l'écran. Demi-intervalles attendus à 10 affiches (tirés d'ATT-01b) : fautes ± 2,9 pour un effet de 14,1 ; tacles gagnés ± 1,3 pour 2,9 ; écart au meilleur choix ± 0,005 pour 0,084 ; interceptions ± 3,1 pour 11,7. Les 10 affiches font 9 paires de clubs (la dixième reprend la première, autre graine).
- **Issues, dites séparément pour 4,5 et pour 2,7** : positive = atteinte ou établie, leviers cités à `L80` à `L82` ; négative = la plus forte combinaison garde la borne basse de sa moyenne au-dessus de la cible, dette nommée avec le levier manquant, avant la phase 5 ; ambiguë = moyenne au-dessus de la cible, cible dans l'intervalle (ou baisse non démontrée) : ni oui ni non, la réponse donne le nombre de matchs ou la baisse qui manque. Dans tous les cas, aucune valeur trouvée ici n'est reprise.

## Réponse (24/12/2026, PC ; `cal-blanc-lecture.txt`)

Séries : 180 matchs pour les neuf leviers, 99 pour la combinaison, 200 pour les attributs. **Une seule combinaison possible et une seule rejouée** : trois leviers seulement ont un écart négatif (gêne − 0,35, dispersion − 0,35, contre − 0,30 ; aucun démontré seul), donc A = B = les trois ensemble, et pas de C.

**1. Peut-on approcher 4,5 puis 2,7 buts ?**

| Rejeu, 79 matchs, graines 21 à 99 | Moteur d'aujourd'hui | Combinaison A | Écart apparié [IC 95 %] |
|---|---|---|---|
| Buts par match | 5,56 | 4,35 [3,78 ; 4,93] | − 1,20 [− 1,90 ; − 0,50] |
| Tirs par équipe | 16,4 | 12,9 | − 3,4 [− 4,2 ; − 2,7] |
| Tirs cadrés | 36,8 % | 31,7 % | − 5,2 points [− 7,9 ; − 2,4] |
| Buts par tir (tous matchs réunis) | 17,0 % | 16,8 % | par match : − 0,9 point [− 3,1 ; + 1,3] |
| Face-à-face du gardien par match | 18,1 | 22,1 | + 4,1 [+ 2,8 ; + 5,3] |

- **4,5 : issue positive, « atteinte » mais non « établie »** : baisse démontrée, moyenne sous 4,5, borne haute au-dessus (4,93). Sur les graines 1 à 20, qui avaient servi au choix, la baisse n'était que de 0,25 [− 1,36 ; + 0,86].
- **2,7 : issue négative, non atteint avec les réglages essayés** (un seul dosage par levier) : la plus forte combinaison garde sa borne basse à 3,78. **Levier manquant, déduit et non mesuré** : la facilité des occasions (dette D-83). Calcul : à 16,8 % de tirs marqués, 2,7 buts demandent 16 tirs par match, soit 8 par équipe, sous le repère de 11 à 14 ; dans ce repère, on aurait 3,7 à 4,7 buts.

**2. Par lesquels ?** Par les trois leviers qui agissent au moment du tir, et surtout parce que les joueurs **tirent moins** (3,4 tirs de moins par équipe). Un tir qui part marque aussi souvent qu'avant : aucune baisse des buts par tir n'est démontrée. Tirs (12,9 pour un repère de 12 à 13) et tirs cadrés (32 % pour 33 à 35 %) sont alors proches du réel ; il reste environ 17 % de tirs marqués, contre environ 11 % au réel (2,7 buts pour 25 tirs, déduit de `docs/SANITY_BAND.md`). Aucun levier de défense, de marquage, d'appel ni de gardien n'a montré de baisse à 20 matchs (intervalles d'environ ± 1 à 1,6 but : une baisse modérée a pu échapper). Le gardien n'est donc pas innocenté : + 0,70 [− 0,48 ; + 1,88] ne dit même pas le sens.

**Prix payé** (écarts démontrés) : passes + 20 par match [+ 4 ; + 36] (+ 1,5 %), face-à-face + 4,1, centres + 0,5 par équipe, part des tirs de près 63 → 74 %, arrêts − 2,5. Passes réussies, corners, fautes, tacles, hors-jeu et penaltys : aucun écart démontré. L'xG n'est pas comparable (les trois leviers changent sa règle).

**3. Les attributs restent-ils visibles ?** Cinq attributs testés sur 34 (équipe à 85 contre équipe à 60, 20 matchs par attribut) : Aggression, Tackling et Decisions restent visibles ; Anticipation garde un effet établi mais passe sous le seuil de 15 % ; Finishing est à confirmer. Aucune réponse pour les 29 autres sous ces réglages (`ATT-02` les lit sur le moteur réel, pas sous ces réglages) :

| Attribut | Moteur d'aujourd'hui | Combinaison A | Lecture |
|---|---|---|---|
| Aggression (fautes) | + 81 % | + 85 % [+ 10,7 ; + 17,3 fautes] | visible |
| Tackling (tacles gagnés) | + 83 % | + 75 % [+ 3,2 ; + 6,1] | visible |
| Decisions (écart au meilleur choix) | − 55 % | − 58 % [− 0,102 ; − 0,088] | visible (grandeur interne) |
| Anticipation (interceptions) | + 15 % [+ 7,8 ; + 14,2] | + 10 % [+ 3,6 ; + 10,9] | effet encore établi, sous 15 % ; baisse entre les deux non démontrée (− 3,8 [− 9,3 ; + 1,8] interceptions, apparié par affiche) |
| Finishing (buts / xG), information | + 9 %, non établi | + 31 % [+ 0,07 ; + 0,66] | un effet apparaît sur 20 matchs ; à confirmer par `ATT-02`, D-27 inchangée |

**Limites** : buts comptés sur un moteur dont la porte 2 est rouge ; un seul essai par levier ; attributs non testés listés au contrat. Aucune valeur d'essai n'est reprise dans le moteur (règle d'or).

**Ce que cela change** : les leviers du tir peuvent ramener le moteur vers 4,5 buts **pendant** la calibration. Ils ne servent pas à passer le go/no-go de `L124` (DEC-142), lu avant tout réglage sur le moteur tel qu'il est : à 5,43 buts (graines 1 à 99), ce serait un no-go aujourd'hui ; la baisse doit venir des phases 2 à 5. Pour 2,7, la piste la plus probable, à confirmer, est de rendre les occasions plus difficiles (phases 3 et 4).

## Estimation

3 h (choix des leviers 40 min, essais et lecture 1 h 20, attributs 20 min, réponse et clôture 40 min). Confiance : faible. Temps machine : environ 1 h 40 (18 matchs à la fois ≈ 2 min 30 : leviers 180 matchs, combinaisons 40 à 60, rejeu 79 à 158, attributs 200).

## Acceptance criteria

- [x] Liste des leviers écrite avant le premier essai
- [x] Réponse écrite aux trois questions, avec intervalles
- [x] Copie effacée, `git diff` vide sur `v2engine/`

## Comments

- 24/12/2026, Claude : créé (DEC-261).
- 24/12/2026, Claude : contrôleur de sonde `SÉRIE POSSIBLE` au second passage (cinq points de critères corrigés avant la série). Relevés gardés au dépôt en version réduite aux grandeurs lues (`cal-blanc-leviers.jsonl`, `cal-blanc-combinaison.jsonl`, `cal-blanc-attributs.jsonl`), même lecture que les relevés complets. Copies de `C:\simulafoot-series\CAL-BLANC` effacées.
- 24/12/2026, passage 1 : expert `APPROVED_WITH_RESERVATIONS` (A1, conséquence pour `L124` fausse ; A2, « hors de portée » et levier manquant dits établis alors qu'ils sont déduits ; A3, passes sans intervalle ; A4 facultatif) ; contrôle qualité `REFUSÉ` (écart des passes démontré alors que le texte disait le contraire ; lecture du prix non validée, combinaison non reconstructible, préparation interrompue non vue). Tout est corrigé dans le sens demandé, puis relu.
- 24/12/2026, passage 2 : expert `APPROVED`, réserves A1 à A4 levées ; contrôle qualité `VALIDÉ` ; clôture `VALIDÉ`.
- 24/12/2026, remarque du propriétaire après livraison : réponse 3 reformulée, « Oui pour ceux qui étaient testés » était trop favorable à Anticipation (+ 15 % → + 10 %, seuil de 15 %) ; aucun chiffre changé, aucun match rejoué. Porteur et rendez-vous de D-83 précisés dans `docs/DETTES.md`.
- Durée réelle : environ 1 h 15 de travail effectif (estimé 3 h, − 58 %) : leviers réduits à un essai chacun, une seule combinaison possible, lecture d'`ATT-01b` réutilisée. Machine : 28 + 17 + 33 min.
