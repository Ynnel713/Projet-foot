# L20a3: Conduite du marqueur sur la passe : coller, rester à distance, passer devant

**Status:** livré (20/12/2026), validé expert + QC ; étape 1 (mesure seule) : C0 et Q2 positives ; décision du propriétaire (DEC-178, Fred niveau 3) : aucun correctif dans `L20a3`, clos en mesure seule, « coller » volet candidat du `L20b`, D-45 ouverte ; phase 2 (défense), troisième partie de `L20a`, découpé le 20/12/2026 sur décision du propriétaire (« GO découpage L20a1, L20a2, L20a3, lancer L20a1 ») ; après `L20a2`.

**Conception (Fred, `L20a`) :** le titre de marquage survit au départ de la passe ; s'il peut être au contact côté but avant le ballon (temps de vol réel), le marqueur presse côté but (« coller ») ; sinon il garde le marquage côté but (« rester ») ; « passer devant » reste la lecture de passe (Anticipation). **Condition :** remesurer l'atteinte après `L20a2` ; parmi les marqueurs déjà à leur distance, elle valait 5,0 % (M2), au seuil où Fred juge sa conception fausse (passes de 0,5 à 0,8 s) ; si elle reste à 5 % ou moins, retour à Fred (niveau 3) puis au propriétaire avant le code.

**Résultat du `L20a2` (20/12/2026, 100 matchs, PC) :** Q0 négative (2,8 % [2,6 ; 3,0]) : cause non confirmée, instrument limité (délai de réaction au moins égal au vol, tolérance de 1 m ; réserve A1 de l'expert acceptée par le propriétaire). La capacité contrefactuelle d'un marqueur tenu (4,5 %, modèle A, DEC-175) **n'est pas** la métrique de la condition ci-dessus (atteinte observée parmi les marqueurs déjà à leur distance). **Au lancement, avant tout jugement de cause ni code :** remesurer cette condition et mesurer la distance marqueur–receveur à l'arrivée du ballon, réelle contre tenue ; puis Fred (niveau 3) et le propriétaire si la condition est atteinte. Porteur de la dette D-45 (marqueur à 7 m au départ de la passe, sans être la cause) ; lire avec D-44 (modèle du délai de réaction ; le receveur va au ballon sans délai).

**Blocked by :** `L20a2`. **Bloque :** `L20b`, `L21`, `L24`, `L54`.

## Lancement (20/12/2026)

Texte du propriétaire : « lance L20a3 ». Étape 1 : mesure seule, aucun fichier de `v2engine/` ; aucun code moteur avant le résultat et, si la condition est atteinte, avant Fred (niveau 3) et le propriétaire.

## Étape 1 — Mesure (contrat écrit le 20/12/2026, avant la série)

**Moteur mesuré :** `claude/v2-realisme-staging` au `e4ea0647` (moteur du `L20a1`, quatrième version, `f3c0d672` : aucun fichier de `v2engine/` modifié depuis). **Machine :** PC, graines 0 à 99, 18 processus.

**Population et définitions (reprises de M2 et du `L20a2`) :** départs de passe vers un receveur de champ ayant un marqueur attitré (affectation `MARQUAGE` au dernier `DefensiveRoles.update` avec porteur), un par passe. **Marqueur à sa distance au départ :** distance marqueur–receveur moins `marking_distance_m` ≤ 1 m (définition de M2, 20,7 % des départs). **Point de contact :** côté but du point de réception (`anticipation.receiving_point`), à `stop_distance_m` du marqueur (calcul de M2). **Temps de vol :** `freinage.travel_time_s`, arrêt du ballon sinon. **Réception :** premier porteur après le départ ; reçue si c'est le receveur visé ; distance lue à ce pas.

**C0 — condition du ticket (conception de Fred) :** parmi les départs avec marqueur à sa distance, part où il peut être au point de contact avant le ballon, en **modèle A** (DEC-175 : élan gardé pendant `reaction_delay_s`, puis `movement.time_to_reach_s` ; point atteint à `bloc.ARRIVAL_M` près, constante existante). Intervalle à 95 % par grappes de match. M2 (5,0 %) était en modèle B (délai compté à l'arrêt) : B est recalculé en information pour la reproduction.
- **Règle :** **négative** (intervalle entièrement ≤ 5 %) : condition atteinte ; la conception « coller si atteignable » ne trouve presque jamais de cas ; Fred (niveau 3) puis le propriétaire, aucun code. **Positive** (entièrement > 5 %) : conception tenable ; contrat de l'étape 2 (correctif) écrit, Fred puis constantes au propriétaire, avant le code. **Ambiguë** (intervalle à cheval sur 5 %, ou moins de 2 000 départs à sa distance) : graines 100 à 199, puis le propriétaire tranche.

**Q2 — proximité à la réception, réelle contre tenue (D-45, avant tout jugement de cause) :** dénominateur : départs avec marqueur à sa distance **et** passe reçue par le receveur visé. Statistique : part où le marqueur est encore à sa distance à la réception (distance au receveur − `marking_distance_m` ≤ 1 m, même tolérance qu'au départ).
- **Règle (contre 50 %) :** **positive** (entièrement au-dessus) : un marqueur tenu le reste pendant le vol ; pour les départs où le marqueur n'est pas à sa distance (environ 79 %), l'écart observé à la réception (6,16 m en médiane, base du `L20a`) existait déjà au départ (tenue, D-45) ; Q2 n'explique pas toute la base. **Négative** (entièrement en dessous) : l'écart naît pendant le vol ; la part du marqueur et celle du receveur (D-44) se lisent à la décomposition ; cause à diagnostiquer, non attribuée. **Ambiguë :** graines 100 à 199, puis le propriétaire.
- La distance de marquage visée est relue à la réception (`marking_distance_m` dépend de l'état du joueur).
- **« Tenue » se lit sur des marqueurs observés** (à leur distance au départ), pas sur un contrefactuel simulé : aucune conduite absente du moteur n'est inventée. Le groupe « pas à sa distance au départ » est rapporté en information, sans comparaison causale (populations non appariées).

**Ce que fera chaque issue (DEC-108 point 3) :**
- C0 négative : retour à Fred (niveau 3) sur la conception, puis au propriétaire ; Q2 dit où naît l'écart (pendant le vol : la piste est la conduite pendant le vol et D-44 ; avant : la tenue D-45) ; aucun code avant décision.
- C0 positive : contrat de l'étape 2 (coller ou rester, conception de Fred), soumis avant le code ; Q2 en contexte.
- C0 ou Q2 ambiguë : graines 100 à 199, puis le propriétaire.

**Information (jamais lue pour les règles) :** distance à la réception (quartiles) et variation depuis le départ, part au contact (`TACKLE_RADIUS_M`, 1,5 m) et côté but, pour les marqueurs à leur distance, les autres et tous ; atteinte A sur tous les départs ; avant-centre à sa distance ; parmi les cas atteignables, part effectivement au contact à la réception.

**Avis de Fred sur le contrat (20/12/2026, niveau 1, appliqué avant la série ; avis rendu sans les chiffres de l'essai) :** option (a) retenue ; (b) contrefactuel simulé rejeté (conduite inventée) ; (c) C0 en modèle B rejeté (DEC-175). C0 sans biais de construction. Ajouts à Q2, **en information seulement** (règles et seuils inchangés) : (1) témoin de retour vers la moyenne : même persistance sur la fenêtre de même durée qui précède le départ, porteur présent à chaque pas (aucune passe en vol) ; (2) décomposition exacte de la variation de distance pendant le vol en part du receveur (marqueur figé) et part du marqueur ; (3) survie : part des passes non reçues et part coupée par le marqueur lui-même, groupe « à sa distance » ; (4) issues de Q2 reformulées (ci-dessus) ; (5) distance de marquage relue à la réception. **Critère d'arrêt de l'instrument :** neutre 100 sur 100, autotest vert, reproduction de M2 (intervalle de la part à sa distance contenant 20,7 %, atteinte B parmi eux contenant 5,0 %) ; sinon ni C0 ni Q2 ne sont lus, retour.

**Validité de l'instrument :** sonde neutre (empreintes identiques à `L20a2-sonde-100.json`, 100 sur 100) ; autotest (8 contrôles : marqueur au point, marqueur lancé en A et en B, marqueur loin, vol long, lecture « à sa distance ») ; reproduction de M2 (part à sa distance 20,7 %, atteinte B parmi eux 5,0 %).

**Puissance :** environ 8 500 départs à sa distance sur 100 matchs (20,7 % de 41 300) ; demi-largeur attendue de C0 sous 1 point ; seuil de lecture 2 000.

**Seuils de lecture** (5 %, 1 m, 50 %, 2 000) : seuils de la sonde, jamais des constantes du moteur.

**Classification de l'étape 1 :** mesure seule (aucun fichier de `v2engine/`). **Critère d'arrêt :** règles C0 et Q2 appliquées ; aucun code avant la décision qui suit l'issue.

**Sonde :** `.scratch/v2-realisme/mesures/l20a3_sonde_conduite.py` (sous-classe de la sonde du `L20a2`).

**Essai (2 matchs, graines 0 et 1, PC, ne sert à aucune décision) :** neutre 2 sur 2, autotest passé, M2 reproduite (20,5 % à sa distance). Un premier témoin sans passe, sélectionné sur la fin de la fenêtre, était tautologique (100 %) : retiré avant la série ; seul le témoin sélectionné au début de la fenêtre est gardé.

### Résultat (20/12/2026, 100 matchs, graines 0 à 99, PC, 18 processus, 12,3 min)

Journal `L20a3-sonde-100.log`, données `L20a3-sonde-100.json`. **Validité :** empreintes identiques à `L20a2-sonde-100.json` 100 sur 100 (neutre) ; autotest passé (8 contrôles) ; 413,1 départs par match (41 309) ; reproduction de M2 : marqueur à sa distance 20,6 % [20,0 ; 21,2] (M2 20,7 %), atteinte en modèle B parmi eux 5,2 % [4,6 ; 5,9] (M2 5,0 %) : critère d'arrêt de l'instrument atteint, C0 et Q2 lisibles.

**C0 (critère déclaré, modèle A) :** 8 503 départs à sa distance ; contact côté but atteignable avant le ballon **7,9 % [7,2 ; 8,6]** : **issue positive** (entièrement au-dessus de 5 %). La conception de Fred est tenable selon sa propre condition : contrat de l'étape 2, Fred puis constantes au propriétaire, avant le code. Poids faible : 7,9 % de 20,6 % des départs, soit environ 1,6 % des passes vers un receveur marqué (6,7 par match) ; modèle A sur tous les départs 3,0 %.

**Q2 (critère déclaré) :** 5 772 départs à sa distance avec passe reçue ; marqueur encore à sa distance à la réception **77,7 % [76,2 ; 79,2]** : **issue positive.** Un marqueur à sa distance au départ le reste le plus souvent pendant le vol ; pour les départs où il ne l'est pas (79,4 %), l'écart à la réception existait déjà au départ (distance 8,94 m au départ, 7,19 m à la réception, en médiane) ; Q2 n'explique pas toute la base.

**Information (jamais lue pour les règles) :**
- témoin sans passe (Fred) : sur une fenêtre de même durée avant le départ, sans passe en vol, marqueur à sa distance au début : encore à sa distance à la fin dans 86,4 % [85,4 ; 87,4] ; la passe en coûte donc environ 9 points (77,7 %) ;
- décomposition pendant le vol (à sa distance, médianes) : le receveur éloigne de + 1,15 m, le marqueur rapproche de − 1,25 m ; le receveur éloigne de plus de 1 m dans 52,9 % des cas, le marqueur dans 4,1 % : la perte pendant le vol vient du receveur qui va au ballon, le marqueur suit ;
- distance à la réception : à sa distance au départ 1,72 / 2,59 / 3,73 m (au contact 19,4 %, côté but 51,0 %) ; pas à sa distance 4,42 / 7,19 / 11,39 m (au contact 2,7 %) ; tous 3,46 / 6,12 / 10,36 m (base du `L20a` : 6,16 m) ;
- survie (à sa distance) : passe non reçue 30,3 %, dont coupée par le marqueur lui-même 13,0 % et par un autre adversaire 15,6 % ;
- cas atteignables (A) et passe reçue : 1,1 par match, au contact à la réception 25,9 % ;
- avant-centre à sa distance : 20,3 par match, atteinte A 13,3 % ;
- distance de marquage relue à la réception : identique à celle du départ (écart 0,00 m aux trois quartiles).

**Lecture :** la distance du marqueur à la réception est héritée du départ de la passe (D-45, tenue avant la passe) bien plus qu'elle ne se perd pendant le vol ; « coller » ne concerne qu'une petite part des passes (environ 1,6 %) ; un marqueur à sa distance coupe lui-même 13 % des passes (« passer devant » existe déjà).

**Règle appliquée :** C0 positive : contrat de l'étape 2 à écrire, Fred puis le propriétaire, avant le code. Q2 positive : en contexte.

**Fred (20/12/2026, niveau 3, au vu du résultat) :** option (c) : aucun correctif dans `L20a3`, clos en mesure seule. Raisons : la mesure ne désigne pas le vol comme cause (Q2 positive ; la perte pendant le vol vient du receveur qui va au ballon, comportement réel ; l'écart de la base est hérité du départ, D-45) ; un correctif pendant le vol agirait là où l'écart se voit, pas là où il naît ; garder le titre de marquage pendant le vol ferait une seconde couche à côté du presseur du point de réception (`v2engine/defense.py:620-629`, `:654`, `:703`) pour environ 1 cas par match ; la règle « atteignable » mélangerait deux lois du délai de réaction (DEC-175 contre `arrival_time_s` et `_keep`, D-44). Options écartées : (a) conception complète (environ un pressing collé de plus par match ; risque de pressing en excès, `L184`, et de central sorti sans couverture) ; (b) « rester » seul (mécanisme sans cause mesurée, couche concurrente du presseur). Écart à la règle pré-enregistrée (« C0 positive : contrat de l'étape 2 ») : d'où le niveau 3. Si Fred se trompe : environ un receveur marqué par match n'est pas collé jusqu'au `L20b`, réversible, mesuré par lui. Confiance moyenne (part des cas atteignables où le presseur du point de réception est déjà l'ancien marqueur, non mesurée ; cause de D-45 non établie).

**Décision du propriétaire (20/12/2026) :** « C, rien dans L20a3 ». Conséquences : étape 2 non créée, aucun fichier de `v2engine/` ; « coller » devient un volet candidat du `L20b`, mesuré à son lancement (part des cas atteignables où le presseur du point de réception est l'ancien marqueur, part au contact à la réception), dans la couche du presseur ; D-45 reste ouverte, cause à diagnostiquer, porteur non nommé par le propriétaire : « porteur à nommer — cas restant », rendez-vous porte 2 (`L54`) ; aucun ticket créé (DEC-108 point 1). Leçon en section 9 de `docs/agents/revision-feuille-de-route.md`.

**Classification :** mesure seule (aucun fichier de `v2engine/`). **Critère d'arrêt :** atteint (règles C0 et Q2 appliquées ; décision du propriétaire sur la suite).

**Décisions de Fred :** niveau 1 (contrat, DEC-177, appliqué avant la série) ; niveau 3 (suite, DEC-178, tranché par le propriétaire).

**Témoins (moteur inchangé, règle 4) :** sans objet, aucun code ; ceux du `L20a1` valent (buts 6,26, tirs 35,6 par match).

**Tests :** suite complète PC (en parallèle, 18 processus, 6 min 06) : 4 546 passés, 5 ignorés (tests NLG, venv absent), même compte que le `L20a2` ; aucun test ajouté (aucun code moteur) ; points à vérifier à l'écran : aucun (moteur inchangé).

## Estimation

- **Étape 1 (mesure) :** 1 h 20 (contrat 20 min, sonde et autotest 30 min, Fred 10 min, lecture et rapport 20 min) ; clôture allégée environ 40 min. Confiance : moyenne. Machine à part : essai de 2 matchs (2 min), série de 100 matchs (environ 13 min, 18 processus).
- Estimation initiale du ticket : 1 h 30. Confiance : faible.
- **Durée réelle (étape 1, hors clôture) :** environ 1 h 25 contre 1 h 20 estimées (+ 6 %) : contrat 20 min, sonde et autotest 30 min, deux avis de Fred et ajouts au contrat 15 min, lecture, rapport et documentation 20 min. Machine : deux essais de 2 matchs (1,5 min chacun) et une série de 12,3 min.

## Comments

- 20/12/2026, clôture, passage 1 : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ. A1 (RÉDACTION, colonne « cible » de D-45 qui citait encore la conduite pendant le vol) corrigée sans solliciter le propriétaire (DEC-148) ; A2 (facultatif : Q2 sans le biais de survie) noté pour le `L20b`.
- 20/12/2026, clôture, passage 2 : expert APPROVED (A1 vérifiée) ; QC VALIDÉ ; décision de clôture : VALIDÉ.
