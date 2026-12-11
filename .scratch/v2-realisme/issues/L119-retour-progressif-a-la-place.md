# L119: Retour progressif à la place, point tenu converti (P4, modèle d'abord)

**Origine :** `L112` (P4 : le cycle immobile, retour, immobile fait 74 % des arrêts), `L112b` (même cycle en possession), `L115` (P4 ; point tenu du `L98` tranché comme rustine : point fixe qui avance par sauts de 1 m).

**What to build :**
1. **Modèle, avant le code, posé avec celui du `L105`** : une seule loi de retour à la place pour les deux équipes, allure selon l'écart (au lieu de « immobile sous la tolérance, puis retour jusqu'à 1 m ») ; le décalage personnel à la place (point tenu du `L98`) suivi en continu, sans bande morte de `ARRIVAL_M` ni `HOLD_MEMORY_S` ; un seul calcul du moment du départ (urgence `L108b`, bascule `L105`) et la répartition de Work Rate entre allure et moment. Teamwork reste lu une fois (`L114`).
2. Correction selon le modèle validé.

**Ressemblance :** `L98c`, version 2 (le point tenu converti seul en glissement continu : changements de sens latéral + 5,8 %, au-delà de la borne) ; ici la conversion se fait avec la réécriture de la tolérance.

**Blocked by :** `L118a` (`L118b`, s'il est créé, passe après la porte A, décision du propriétaire du 10/12/2026). **Bloque :** `L120`, `L119b` (smoke test des P-fixes), puis `L105`.

**Recalage après le `L116` (point 0 de la roadmap, 10/12/2026, sonde 100 matchs, PC)** : le `L116` absorbe la part « tirage de l'erreur de Positioning » des sauts de place (5,07 → 0,50 par minute ; sauts de cible de plus de 1 m en défense, toutes causes, environ 29,8 → 25,8 par minute, − 13 %) et une partie des arrêts (défense, replacement : 9,88 → **8,57** par minute, − 13 % ; possession, tenir sa place : 10,88 → **10,86**, inchangé). **Base recalée** : défense replacement 8,57, possession tenir 10,86 ; l'objectif « − 30 % » se lit sur cette base (au plus 6,0 et 7,6). **Nouveau** : « tenir sa place → se replacer » 3,66 → **3,94** par minute (+ 8 %) et arrêts « arrivé à sa cible » 2,83 → 1,90 (A2 de l'expert du `L116`) : une place qui glisse sort plus souvent de la tolérance de Teamwork ; c'est le mécanisme de ce ticket (loi de retour selon l'écart au lieu du seuil), à suivre dans ses critères. La hauteur de ligne devient la première cause de saut de place (6,87 par minute, 26,6 % des sauts au lieu de 23,1 %), ce qui concerne le `L120`.

**Status:** livré (11/12/2026), validé expert + QC

## Estimation

**Réestimation avant la chaîne (10/12/2026, décision du propriétaire)** : **6 h 50**, en deux étapes, chacune avec sa clôture (**étape modèle** et **étape correction** ; l'identifiant `L119b` est désormais celui du smoke test des P-fixes, roadmap « portes » du 10/12/2026) : modèle **1 h 55** = travail 35 min (posé avec celui du `L105`, point à surveiller de l'expert du `L115` ; le modèle du départ est rédigé une fois pour les deux tickets, sa part `L105` est comptée au `L105`) + clôture 80 ; correction **4 h 55** = travail 3 h 35 (développement 60 min, tests 35, mesures et lecture 50, profil Teamwork et Work Rate 30, seconde version probable 40, la version 2 du `L98c` ayant fait monter les oscillations) + clôture 80. Correction au-delà de 4 h, examinée pour découpage : non, un seul mécanisme (retour à la place et point tenu, même référence mobile), seconde version comprise. Règle : travail + **80 min par clôture** (intégration × 1,5 du registre, environ 30 min, plus la clôture expert + QC, environ 50 min ; réel des `L113` et `L114` : 100 et 65 min). Contrat compris : classification et critère d'arrêt relus, modèle soumis au propriétaire, critères déclarés au comparateur (`--criteres`) avant la série.

Estimation initiale : modèle 1 h ; correction 3 h 30. Confiance : faible. Temps machine à part : sonde et banc avant/après, profil Teamwork et Work Rate, suite complète.

## Modèle (11/12/2026, validé par le propriétaire : « GO pour le modèle, une seule clôture »)

**Ce qui existe (lu dans le code, base `L118a`, `3c6913c`)** :
- `Bloc.replacement` (`bloc.py:805-829`) : immobile tant que l'écart à la place reste sous la tolérance de Teamwork (`teamwork_tolerance_m`, 2 m à Teamwork 99, 9 m à 11) ; au-delà, retour jusqu'à `ARRIVAL_M` (1 m) ; puis point tenu (`_hold`, `:831-855`), point fixe qui avance par sauts de 1 m quand la place a glissé de plus de `ARRIVAL_M`, oublié après `HOLD_MEMORY_S` (0,5 s). D'où le cycle immobile → retour → immobile (74 % des arrêts au `L112`).
- Allure de retour (`defense.replacement_intensity`, Work Rate) : trot en possession (`_HOLD_INTENSITY`), trot rapide sans ballon hors urgence (`_REPLACE_CALM_INTENSITY`), course sans ballon en urgence (`_REPLACE_INTENSITY`).
- Moment de départ : trois déclencheurs : seuil de Teamwork (bloc installé), urgence (`retreat_urgent`, `L108b` : course contre la menace lue avec `reaction_delay_s`, Anticipation, erreur de Decisions, marge `urgency_margin_s`, Work Rate), repli à la perte (`cerveau.py:553-570`, sans seuil).
- Base après le `L117` (sonde, 100 matchs, PC) : arrêts défense replacement 8,54 par minute, possession tenir sa place 10,85 ; « tenir sa place → se replacer » 3,93 par minute ; « arrivé à sa cible » 1,89.

**Loi de retour proposée (une seule, deux équipes)** :
- Le joueur vise **toujours sa place** (référence du bloc plus l'erreur de Positioning qui glisse, `L116`), sans bande morte ni point tenu : `_hold`, `HOLD_MEMORY_S`, l'ensemble `returning` et l'usage de `ARRIVAL_M` dans `replacement` sont retirés.
- **Allure selon l'écart** : intensité = allure de retour × min(1, écart / tolérance de Teamwork). La tolérance de Teamwork n'est plus un seuil mais **l'écart à partir duquel il revient à pleine allure** : discipliné (2 m), il revient vite dès un petit écart ; peu discipliné (9 m), il revient lentement tant que l'écart reste modeste. Même courbe, lue une fois (`L114` : le retard de ligne en dérive déjà).
- **Décalage personnel suivi en continu** : quand sa place glisse avec le ballon, il la suit à l'allure que lui donne son écart ; son retard d'équilibre (vitesse de la place × tolérance / allure) remplace le point tenu : environ 1 m à Teamwork 99, 4 à 5 m à 11 pour une place qui glisse à 2 m/s. Plus de sauts de 1 m.
- **Aucune constante nouvelle** : allure (Work Rate) et tolérance (Teamwork) existent ; l'arrivée reste celle du mouvement (`movement.step`, freinage, `ARRIVAL_DEADZONE_M`).
- Étiquette (sondes, écran) : « tenir sa place » tant que l'écart reste sous la tolérance, « se replacer » au-delà ; la cible et l'allure ne sautent plus au passage du seuil.

**Moment du départ, posé avec le `L105`** (un seul calcul) :
- En bloc installé, plus de moment de départ : le retour est continu.
- Après un événement (perte, passe adverse lue, menace), le moment est le **délai de réaction** du joueur (`reaction_delay_s`, Anticipation), lu une fois : c'est déjà celui de l'urgence (`L108b`) ; le `L105` l'appliquera au signal commun de bascule (perte ou récupération), sans terme propre de Work Rate ni de Decisions.
- **Work Rate** : l'allure (courbes existantes) et la marge d'urgence (`urgency_margin_s`, inchangée : décider de sprinter plus tôt), deux grandeurs distinctes, sans rôle nouveau. **Decisions** : l'erreur de jugement de la menace (inchangée). **Teamwork** : la tolérance, devenue gain de la loi de retour (lue une fois). **Anticipation** : le délai de réaction (lu une fois par décision).

**Risque principal** (`L98c`, version 2 : glissement continu seul, changements de sens latéral + 5,8 %) : un joueur qui suit en continu une place qui va et vient change plus souvent de sens. Ici l'allure tombe à presque rien pour un petit écart (au lieu de suivre le glissement à 1 m près), ce qui doit amortir ces va-et-vient ; à vérifier en premier (`sonde_suivi_place`), critère d'arrêt sinon.

**Contrat d'acceptation** :
- Classification : **systémique** (attend la porte A, comme le `L117`).
- Critère d'arrêt : charge par poste hors bande (critère déclaré), changements de sens latéral en hausse de plus de 5 %, ou écart Teamwork 99 / 11 réduit de plus de moitié : arrêt, retour au modèle.
- Critères déclarés au comparateur avant la série : distance au-dessus de 19,8 km/h (charge), hors-jeu, buts en transition ; arrêts, « tenir → se replacer », coulissement sur 5 s, sens latéral par les sondes (avant/après, même machine).
- Profil Teamwork 99 / 11 et Work Rate 99 / 11 rapporté, sens conservé.

## Acceptance criteria

- **Classification** : systémique (modèle d'abord ; diagnostic déjà fait aux `L112` et `L112b`).
- **Critère d'arrêt** : charge par poste hors bande (critère déclaré), ou écart Teamwork 99 / 11 réduit de plus de moitié : arrêt, retour au modèle.
- [x] Arrêts par minute en baisse d'au moins 30 % sur la base recalée après le `L116` (défense replacement 8,57 → au plus 6,0 ; possession tenir 10,86 → au plus 7,6 ; base initiale du `L112` : 9,99 et 10,84) : sonde 100 matchs (PC), base `L118a` (même moteur que le `L117`) : défense replacement **8,54 → 5,98** (− 30 %), possession tenir sa place **10,85 → 5,03** (− 54 %) ; effet observé (pas une preuve, hors critère) : cible à 10 m/s ou plus 30,1 → 22,3 et 23,2 → 2,8 par minute, cohérent avec le mécanisme
- [x] « Tenir sa place → se replacer » (3,94 par minute après le `L116`) pas en hausse : **3,93 → 2,15** ; « arrivé à sa cible » 1,89 → 1,92
- [ ] Coulissement sur 5 s 0,25 → au moins 0,30 : **0,26 → 0,25**, non atteint (sur 2 s : 0,16 → 0,15 ; place 0,39). **Réserve acceptée par le propriétaire** (« J'accepte les deux réserves, lance la clôture », 11/12/2026) : le retour à la place ne freine pas le coulissement, c'est la place elle-même (hauteur de ligne et glissement du bloc avec le ballon) ; reporté au `L120`
- [x] Point tenu (`Bloc._hold`, `HOLD_MEMORY_S`, `returning`, `holds`) retiré ; changements de sens latéral **4,72 → 4,40** par minute (− 7 %, `sonde_suivi_place`) ; arrêts sans ballon 6,95 → 5,35
- [x] Hors-jeu, ligne, compacité, buts et xG en transition dans le bruit : critères déclarés (`--criteres`) contre `L117-apres-100` : hors-jeu − 0,3, buts en transition − 0,24, compacité − 0,08 m, non significatifs ; part au-dessus de 19,8 km/h + 0,0014 (significatif, effet de dénominateur : km par joueur − 0,24) ; charge par poste dans la bande (aucun poste significatif)
- [x] Écarts 99 / 11 rapportés (mesures : `L119-profils-ecarts.log`, `L119-comparaison-profil-teamwork.log`, `L119-comparaison-profil-workrate.log` ; base `L119-avant-profil-teamwork` et `-workrate`), aucun réduit de moitié ; sens conservé sur les indicateurs portés par l'attribut, **avec une exception lue comme du bruit** (remarque du QC) : hors-jeu pour 100 appels dans le dos au profil Work Rate + 0,371 → − 0,891 (hors-jeu par équipe + 0,56 → + 0,14, effectif faible) ; au profil Teamwork, quelques indicateurs proches de zéro changent aussi de signe (scans, longueur, vitesse de repli). Work Rate : km + 1,54 → + 1,48, course intense + 626 → + 622 m, pressing + 120 s, repli à 1,5 s + 0,535 → + 0,519 m/s. Teamwork : solutions laissées au porteur adverse − 0,025 → − 0,062, écart-type défense-milieu + 0,17 → + 0,21, stretch index + 0,26 → + 0,27 ; **km par joueur + 0,07 → + 1,2** (le discipliné revient à pleine allure dès 2 m d'écart). **Réserve acceptée par le propriétaire** (même message) : effet indirect de Teamwork sur le volume de course (la discipline décide quand il revient, Work Rate l'allure), noté dans `docs/CARTE_ATTRIBUTS_V2.md`, relu à la porte A
- [x] Tests de scène : 4 réécrits (allure selon l'écart, place qui glisse suivie sans point tenu, place immobile rejointe lentement, aucune mémoire du retour) et 3 adaptés ; déterminisme : 5 matchs rejoués deux fois, mêmes empreintes (PC) ; suite complète (PC, en parallèle) : **4 411 passés, 5 ignorés** (NLG)

## Comments

- **11/12/2026, passage 1** : expert **APPROVED_WITH_RESERVATIONS** (rapport `L119-expert-1.md`, empreinte `11e06c15…`) ; QC **VALIDÉ** (journal, entrée `8f24c77d`).
  - Réserve A1 (expert) : la décision d'urgence (`retreat_urgent`, `L108b`) calcule le temps de retour à l'allure non pondérée et garde le sprint jusqu'à `ARRIVAL_M`, alors que l'allure exécutée est pondérée par `return_share`. **Acceptée** : « A1 (décision d'urgence → L105) : accepté à condition que ce soit dans le périmètre du L105, pas un ticket annexe ni une rustine. Le contrat du L105 doit dire explicitement que la décision d'urgence utilise le délai de réaction (Anticipation) déjà en place, sans nouvelle constante, et le mesurer (mêmes graines, avant/après). » Inscrite au `L105`.
  - Réserve A2 (expert) : la fermeture d'une ligne de passe lue (`04b`, Positioning) prend l'allure pondérée par Teamwork. **Acceptée** : « A2 (fermeture de ligne liée à Teamwork → carte des attributs) : accepté comme effet indirect documenté, à relire à la porte A avec la réserve déjà prise sur Teamwork→distance (contrôle de double comptage vs Work Rate). Si double comptage confirmé → diagnostic ciblé, pas d'ajustement d'allure. » Notée dans `docs/CARTE_ATTRIBUTS_V2.md` (ligne Teamwork) et au `L121`.
  - Réserves du propriétaire avant la clôture (« J'accepte les deux réserves, lance la clôture ») : coulissement non relevé (reporté au `L120`) ; Teamwork + 1,2 km entre 99 et 11 (carte des attributs, relu à la porte A).
  - Facultatifs (expert) : A3, colonne « point tenu » de la sonde toujours vide (vestige de comparaison avec la base) ; A4, chevauchements corrigés + 2,7 %, à surveiller à la porte A.
  - Remarques du QC, non bloquantes, consignées telles quelles : signe inversé du hors-jeu pour 100 appels dans le dos au profil Work Rate (bruit, « sens conservé » nuancé) ; renvoi aux mesures des profils rendu explicite ; points visés à 10 m/s ou plus en forte baisse, cohérent avec le mécanisme, effet observé et non preuve.
  - Décision de clôture : **VALIDÉ** (réserves acceptées).
  - Classification systémique : pas de fusion dans `main` avant la porte A verte (`L121`).