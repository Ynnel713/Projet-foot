# L20a1: Receveur pris dans le dos : il ne s'ouvre plus vers le but pendant le vol du ballon

**Status:** livré (20/12/2026), validé expert + QC ; phase 2 (défense), première partie de `L20a`, découpé le 20/12/2026 sur décision du propriétaire (« GO découpage L20a1, L20a2, L20a3, lancer L20a1 »).

**Origine :** `L20a` (ancien `10l`, volet receveur repris du `10p`) ; base, avis de Fred et décisions Q1 et Q2 du propriétaire : `.scratch/v2-realisme/issues/L20a-marquage-du-receveur-dos-au-but.md`.

**Ce que fera le joueur :** le receveur d'une passe qui sent un adversaire capable d'être au contact dans son dos à l'arrivée du ballon ne s'ouvre plus vers le but pendant le vol : il regarde le ballon. Il reçoit donc souvent dos au jeu. Le contrôle orienté à la réception (pivot instantané vers le but) reste possible : le blocage codé en première version a été retiré (réserve A3, décision du propriétaire du 20/12/2026), le défaut est la dette D-42 ; la suite (protéger, se retourner en éliminant, remiser) relève de `L21` et `L24`.

**Constat mesuré (base `L20a`, 100 matchs, PC) :** avec un adversaire à 1,5 m ou moins côté but, réception dos au jeu 0,5 % [0,3 ; 0,7], de face 87,8 % ; 58,7 % de ces réceptions sont orientées. Cause (Fred, vérifiée) : pendant le vol, `reception.open_facing` (`v2engine/match.py:2042-2043`) l'ouvre vers le but quel que soit le contact, dans un cône de 90° (`reception.py:22`) qui interdit de finir dos au jeu (seuil 120°) ; `_orient` (`match.py:1852-1856`) le rouvre au contrôle.

## Conception (Fred, niveau 3, décisions du propriétaire du 19/12/2026)

- **Une seule règle, dans `reception.py`** : `pinned_from_behind(receveur, point, adversaires perçus, temps restant)` est vraie si un adversaire de champ, côté but attaqué du point de réception, peut se trouver à `TACKLE_RADIUS_M` (1,5 m, Q1 : « 1,5 m, distance de tacle (Recommandé) », repère réel non trouvé) de ce point avant que le ballon y arrive : temps d'arrivée commun (`movement.time_to_reach_s`) jusqu'au point à 1,5 m sur la ligne adversaire–point, plus son délai de réaction (`anticipation.reaction_delay_s`) s'il n'y est pas déjà.
- **Adversaires perçus** : ceux de la mémoire du receveur (`PerceptionMemory.perceived_opponents`, mises à jour au rythme du scan `08c` ; un adversaire à 2 m ou moins est senti à sa vraie place, `SENSED_RADIUS_M`).
- **Pendant le vol** : si la règle est vraie, le receveur regarde le ballon (`look_at = ball.position`) au lieu de `open_facing` ; temps restant = temps de vol réel du moteur (`freinage.travel_time_s`, arrêt du ballon sinon).
- **À la réception** (Q2 : « A. Bloquer jusqu'au L24 (Recommandé) ») : la même règle, temps restant nul, bloque le contrôle orienté (`_orient`, deux appels : `match.py:1163`, `:1719`) jusqu'au `L24`.
- Aucun attribut nouveau, aucune constante nouvelle (`TACKLE_RADIUS_M`, délai de réaction, temps d'arrivée et temps de vol existants). Registre des couches mis à jour (ouverture du receveur).

## Contrat d'acceptation (écrit avant le code et avant la série « après »)

- **Classification : systémique** (l'orientation à la réception alimente la protection, les duels, le choix du receveur et la possession ; lot systémique `L20`) ; attend la porte 2.
- **Critères déclarés (sonde `l20a_sonde_marquage.py`, 100 matchs, graines 0 à 99, PC, contre la base `L20a-base-100.json`) :**
  1. parmi les réceptions avec un adversaire au contact dans le dos, part dos au jeu : intervalle à 95 % entièrement au-dessus de 50 % (base 0,5 %) ;
  2. dos au jeu de l'avant-centre (`BU`, `ATT`), toutes réceptions : borne basse au-dessus de 1,1 % (base) ;
  3. réceptions orientées malgré le contact : intervalle sous 5 % (base 58,7 %).
- **Gardes (`bench_series --comparer`, avant `L20a1-avant-100.json`) :** batterie fixe des 12 indicateurs (`docs/agents/portes.md`), en bande max(± 5 %, ± 1,96·SE) ; témoins buts, tirs, face-à-face (règle 4) ; passes réussies et pertes de balle rapportées.
- **Tests :** unitaires de la règle (adversaire côté but à portée : vrai ; côté passeur : faux ; trop loin pour le temps de vol : faux ; déjà au contact, temps nul : vrai) ; comportemental (receveur visé, défenseur collé dans le dos : il ne s'ouvre pas ; sans défenseur : il s'ouvre) ; registre des couches ; suite complète au compte attendu ; déterminisme (deux exécutions, mêmes empreintes).
- **Critère d'arrêt :** les trois critères tenus et aucune garde hors bande non expliquée ; si un critère échoue, arrêt et retour à Fred puis au propriétaire, sans seconde version.

## Résultat de la série (20/12/2026, 100 matchs, graines 0 à 99, PC)

Code : `v2engine/reception.py` (`pinned_from_behind`, `flight_time_s`) et `v2engine/match.py` (vol vers la ligne 2047, réception ligne 1692). Tests : `tests/test_v2engine_receveur_pris_dans_le_dos.py` (6 passés), registre des couches à jour (`tests/test_registre_couches_v2.py` passé). Sonde `L20a1-sonde-apres-100.log`, bench `L20a1-avant-100.json` et `L20a1-apres-100.json`, comparaison `L20a1-comparaison.log`.

- **Critère 1 : ÉCHEC.** Avec contact dans le dos, dos au jeu **9,9 % [9,0 ; 10,8]** (base 0,5 %, cible au-dessus de 50 %) ; de face 59,2 % (base 87,8 %), de profil 30,9 % (base 11,7 %).
- **Critère 2 : tenu.** Avant-centre, dos au jeu 3,0 % [2,7 ; 3,4] (base 1,1 %).
- **Critère 3 : tenu.** Contrôles orientés malgré le contact 0,0 % (base 58,7 %).
- **Gardes :**
  - **hors-jeu** −0,76 par match sur 4,66 (−16 %, ± 0,53) : **hors bande** (max 5 % ; 11,4 %), alerte, rejeu sur les graines 100 à 199 dû ;
  - buts +0,47 sur 5,78 (+8 %, bande 10,7 %) ; tirs par équipe +3 % ; face-à-face +0,6 sur 20,6 ; hauteur du bloc −0,28 m ;
  - le reste de la batterie est dans la bande.
- **Critère d'arrêt atteint :** arrêt, sans seconde version.

**Avis de Fred (20/12/2026, niveau 3) :**
- **Le critère 1 était mal formulé (erreur de Fred).** Regarder le ballon ne donne « dos au jeu » (plus de 120° du but) que si la passe vient de l'arrière ; sur une passe latérale ou une remise, être de face ou de profil est réaliste. Changer le critère après la série revient au propriétaire.
- **Mesure M3, sans code moteur,** sur les réceptions avec contact dans le dos ; elle départage trois explications :
  - (b) géométrie : part où regarder le ballon donnerait dos au jeu ;
  - (a) prédicat tardif : part des vols où la règle était vraie ;
  - (c) rotation : écart entre le cap et la direction du ballon au contact.
- **Recommandation :** garder le correctif sur la branche ; lancer M3 et le rejeu du hors-jeu ; puis le propriétaire choisit entre reformuler le critère 1 selon M3 (si b ou c domine), une seconde version (si a domine) ou le retrait.
- **Hors-jeu :** aucun mécanisme évident ; piste du receveur qui voit moins la profondeur, à diagnostiquer.

## M3 et rejeu des gardes (20/12/2026, décision du propriétaire « Mesurer avant de trancher (Recommandé) »)

- **M3** (`l20a1_m3_sonde_geometrie.py`, `L20a1-m3-100.log`, neutre 100 sur 100 contre la série après, 3 340 réceptions avec contact dans le dos) :
  - (b) géométrie : regarder le ballon donnerait dos au jeu dans 27,7 % [26,4 ; 29,0] des cas, impossible dans 72,3 % ;
  - (a) règle vraie au moins une fois pendant le vol 62,3 %, au dernier pas 50,5 % ; à géométrie possible, vraie au dernier pas 52,3 % [49,6 ; 55,1] ;
  - (c) règle vraie et géométrie possible : cap non suivi (plus de 30° du ballon) 53,1 % [48,3 ; 57,9], dos au jeu obtenu 45,5 % [41,1 ; 49,8] ;
  - dos au jeu à géométrie possible 26,1 % [23,4 ; 28,7], impossible 3,7 %.
- **Rejeu sur les graines 100 à 199** (série avant dans le worktree `C:\simulafoot-series\L20a1-avant`, base `d58e17ed`) :
  - hors-jeu −9,7 % (bande 11,0 %, non significatif) : **alerte non confirmée** ;
  - les 12 indicateurs sont dans la bande (buts −1,5 %, tirs +0,8 %, face-à-face −1,7 %).
- **Fred (niveau 3) :**
  - (b) explique le seuil inatteignable, mais le sous-ensemble à géométrie possible montre un défaut réel ;
  - (a) la règle se retourne pendant le vol (vraie dans 62 % des vols, au dernier pas dans 50 %). Deux écarts à sa conception : règle évaluée à chaque pas au lieu du rythme du scan, et délai de réaction recompté à chaque pas au lieu d'une fois depuis le départ de la passe. Les corriger est légitime : aucune constante, ce sont des temps du jeu déjà dérivés ;
  - (c) la rotation limitée par Agility est une limite physique réelle, amplifiée par (a) ; elle se juge après correction de (a) ;
  - options : **A**, seconde version limitée à (a), avec un critère fixé avant la série sur la géométrie possible (règle vraie au contact en nette hausse par rapport à 52,3 %, dos au jeu au-dessus de 50 % quand la règle est vraie), recommandée ; **B**, accepter la version actuelle et reformuler, déconseillée ; **C**, retirer, déconseillée.

## Seconde version (20/12/2026, décision du propriétaire « A. Seconde version ciblée (Recommandé) »)

**Code :**
- le délai de réaction du défenseur court depuis le départ de la passe (`pinned_from_behind(..., reacted_s=…)`) ;
- la lecture est faite au départ de la passe puis à chaque tour de tête du receveur (`scanning`, 08c), et gardée entre deux tours dans `BallState.receiver_pinned` ;
- la lecture est effacée à chaque nouvelle passe (`match.py`, les deux endroits où `ball.receiver` est posé) ;
- la réception (contrôle orienté bloqué au contact) est inchangée ;
- aucune constante nouvelle ;
- tests : 8 passés (délai compté une fois, lecture tenue jusqu'au tour de tête suivant).

**Critères de la seconde version (écrits avant la série, sur les réceptions avec contact dans le dos où regarder le ballon donnerait dos au jeu, sonde M3) :**
1. règle vraie au dernier pas : borne basse de l'intervalle au-dessus de 55,1 % (borne haute de la première version, 52,3 % [49,6 ; 55,1]) ;
2. dos au jeu quand la règle est vraie : intervalle entièrement au-dessus de 50 % (première version 45,5 % [41,1 ; 49,8]) ;
3. dos au jeu de l'avant-centre, toutes réceptions : borne basse au-dessus de 1,1 % (critère 2 d'origine, sonde de base) ;
4. contrôles orientés malgré le contact : intervalle sous 5 % (critère 3 d'origine, sonde de base).

**Gardes :** batterie des 12 indicateurs contre `L20a1-avant-100.json`, en bande ; une alerte est rejouée sur les graines 100 à 199. **Critère d'arrêt :** un critère échoue, arrêt et retour au propriétaire ; pas de troisième version sans sa décision.

## Résultat de la seconde version (20/12/2026, 100 matchs, graines 0 à 99, PC ; sondes neutres 100 sur 100)

Journaux : `L20a1-v2-m3-100.log`, `L20a1-v2-sonde-100.log`, `L20a1-v2-comparaison.log`.

| Critère | Résultat | Avant | Cible | Verdict |
|---|---|---|---|---|
| 1. Règle vraie au dernier pas | **23,6 % [21,0 ; 26,1]** | v1 : 52,3 % | > 55,1 % | **échec** |
| 2. Dos au jeu quand la règle est vraie | 55,5 % [47,7 ; 63,3] | v1 : 45,5 % | > 50 % | **échec** (intervalle trop large) |
| 3. Avant-centre dos au jeu | 3,8 % [3,5 ; 4,2] | base : 1,1 % | > 1,1 % | tenu |
| 4. Contrôles orientés malgré le contact | 0 % | base : 58,7 % | < 5 % | tenu |

- **Information :** dos au jeu avec contact 7,0 % (v1 9,9 %) ; sans contact 0,8 % (base 0,3 %).
- **Gardes :** les 12 indicateurs sont dans la bande ; face-à-face +7,4 % pour une bande de 7,8 %, à la limite.
- **Critère d'arrêt atteint.**

**Fred (niveau 3) :**
- Le défaut n'est que partiellement en amont. La population du critère 1 est faite de défenseurs **au contact** à l'arrivée du ballon : c'est la détection qui manque, et `L20a2` ne la corrigera pas.
- Il recommande une troisième version : l'entrée d'un défenseur dans le rayon senti relance la lecture, **à sens unique** (vers « pris » seulement ; seul un tour de tête la remet à « libre »).
- Repli : retrait, puis reprise après `L20a2`.
- Le rayon de 2 m (`SENSED_RADIUS_M`, ticket `48`, validé par le propriétaire le 03/12/2026) avait été réservé au porteur (« Seul le porteur en profite ; la mémoire, le marquage et la ligne défensive restent sur la vue »). L'étendre au receveur est un nouvel usage, à décider par le propriétaire.

## Troisième version (20/12/2026, décision du propriétaire « Troisième version (Recommandé) »)

**Code :**
- pendant le vol, entre deux tours de tête, un adversaire de champ qui entre à `SENSED_RADIUS_M` (2 m, ticket `48`) ou moins dans le dos du receveur, côté but attaqué, fait passer la lecture à « pris » ;
- à sens unique : seul un tour de tête peut la remettre à « libre » ;
- c'est la même règle (`pinned_from_behind`, temps nul, rayon senti) ; le rayon du ticket `48` est étendu au receveur par décision du propriétaire ;
- aucune autre constante ;
- test ajouté (9 passés).

**Critères (inchangés, écrits avant la série) :** les critères 1 à 4 de la seconde version.

**Gardes déclarées en plus :**
- dos au jeu sans contact dans le dos : rapporté contre la base (0,3 %) et la seconde version (0,8 %) ;
- face-à-face : en bande contre la série avant.

**Critère d'arrêt :** si un critère échoue, retrait du correctif (repli décidé), sans quatrième version.

## Résultat de la troisième version (20/12/2026, 100 matchs, graines 0 à 99, PC ; sondes neutres 100 sur 100, déterminisme : deux exécutions, mêmes empreintes)

Journaux : `L20a1-v3-m3-100.log`, `L20a1-v3-sonde-100.log`, `L20a1-v3-comparaison.log`.

| Critère | Résultat | v1 / v2 | Cible | Verdict |
|---|---|---|---|---|
| 1. Règle vraie au dernier pas (géométrie possible) | **75,2 % [72,6 ; 77,7]** | 52,3 % / 23,6 % | > 55,1 % | tenu |
| 2. Dos au jeu quand la règle est vraie | **63,7 % [60,0 ; 67,4]** | 45,5 % / 55,5 % | > 50 % | tenu |
| 3. Avant-centre dos au jeu | **11,7 % [11,0 ; 12,4]** | 3,0 % / 3,8 % (base 1,1 %) | > 1,1 % | tenu |
| 4. Contrôles orientés malgré le contact | **0 %** | base 58,7 % | < 5 % | tenu |

**Information :**
- avec contact dans le dos, dos au jeu 24,3 % (base 0,5 %) ; à géométrie possible 51,3 %, impossible 13,8 % ;
- toutes réceptions, dos au jeu 2,8 % (base 0,3 %) ;
- garde déclarée, dos au jeu sans contact (à 1,5 m) : 2,0 % (base 0,3 %, v2 0,8 %). Explication : le rayon senti vaut 2 m, le contact de la sonde 1,5 m ; un défenseur entre 1,5 et 2 m ferme le receveur ;
- 11,7 % de réceptions dos au jeu pour l'avant-centre : repère réel non trouvé (Fred), à lire à la porte 2.

**Gardes (12 indicateurs contre `L20a1-avant-100.json`) :** toutes dans leur bande : buts + 3,3 % (bande 10,4 %) ; tirs par équipe + 0,7 % ; face-à-face + 1,7 % (bande 6,3 %) ; hors-jeu − 5,4 % (bande 13,1 %) ; pressings suivis d'une récupération − 2,4 % ; course rapide − 1,6 %.

**Gardes des dettes :** série courante du registre `docs/agents/gardes-dettes.json` remplacée par `L20a1-v3-apres-100.json` (`tests/test_gardes_dettes.py`, 7 passés, les trois dettes dans leur bande).

**Suite complète (PC, en parallèle, 6 min 19) : 4 545 passés, 5 ignorés** (4 536 + 9 tests du ticket).

**Fichiers :**
- `v2engine/reception.py` (`pinned_from_behind`, `flight_time_s`) ;
- `v2engine/match.py` (lecture du receveur pendant le vol, contrôle orienté bloqué au contact, lecture effacée à chaque passe) ;
- `v2engine/ball_state.py` (`receiver_pinned`) ;
- `tests/test_v2engine_receveur_pris_dans_le_dos.py`, `docs/REGISTRE_COUCHES_V2.md`, `docs/agents/gardes-dettes.json` ;
- sondes `l20a_sonde_marquage.py`, `l20a_m1_sonde_role_vol.py`, `l20a_m2_sonde_tenue.py`, `l20a1_m3_sonde_geometrie.py`.

**À vérifier à l'écran :** un attaquant qui reçoit une passe en retrait avec un défenseur collé dans le dos reste tourné vers le ballon et reçoit dos au but, sans pivot instantané ; sans défenseur, il s'ouvre comme avant.

**Décisions de Fred :** DEC-173 et DEC-174 (niveau 3, toutes soumises au propriétaire et validées) ; mesures M1, M2 et M3 (niveau 1).

## Clôture

- **Estimation :** 1 h 15. **Réel :** environ 2 h 45 (+ 120 %). Cause : deux versions ont échoué sur leurs critères. La v1 avait un critère mal posé (géométrie) et une règle qui changeait d'avis en vol. La v2 détectait trop tard. Chaque échec a demandé une mesure (M3, rejeu) et un passage chez Fred et chez le propriétaire.
- **Machine :** séries avant et après de 100 matchs, trois fois (≈ 10 min chacune) ; sondes (≈ 12 min chacune, sept au total) ; rejeu sur les graines 100 à 199 (2 × 10 min) ; suite complète deux fois (6 min 20).

## Passage 1 de la clôture et quatrième version (20/12/2026)

**Verdicts :** expert **REJECTED** (rapport `L20a1-expert-1.md` dans le scratchpad de la session) ; QC **REFUSÉ** (refus n° 1). Motif commun : le test de légitimité (`docs/AUTHORED_RULES.md`, section 2) et le classement des seuils au registre des constantes manquaient. Ils auraient dû être écrits avant le code ; ils sont écrits ci-dessous, après coup, et le propriétaire en est informé.

**Réserves de fond, soumises au propriétaire une par une (avis de Fred d'abord, niveau 3) :**
- **A2** (le rayon senti de 2 m servait de rayon de contact : deux définitions du contact, 2,0 % de dos au jeu sans contact contre 0,3 % en base) : « Accepter A2 (Recommandé) ». Entre deux tours de tête, la même loi est relue sur ce que le receveur perçoit, à sens unique ; le rayon de 2 m redevient un simple filtre de perception (`perceived_opponents`).
- **A3** (blocage tout ou rien du contrôle orienté à 1,5 m, sans attribut ni source) : « Retirer le blocage » (Fred et Claude recommandaient de le garder à titre provisoire). Le blocage est retiré ; le pivot instantané au contact reste la dette D-42 (candidat porteur `L24`).
- Facultatifs : A5 corrigé (`bool(rivals) and` retiré) ; A4 sans objet après A2 (une même loi, plus de seuil à 2 m).

**Test de légitimité (`docs/AUTHORED_RULES.md`, section 2) des éléments de la quatrième version :**
- **Élément : règle « pris dans le dos » pendant le vol** (`reception.pinned_from_behind`, appelée par `match.py` pour le cap du receveur).
  - (a) Type : **loi**. Comparaison continue de temps : temps d'arrivée commun du défenseur (Pace, Acceleration, réserve d'énergie) plus son délai de réaction (Anticipation), compté une fois depuis le départ de la passe, contre le temps de vol réel du ballon (`freinage.travel_time_s`). La distance visée (1,5 m, valeur de `TACKLE_RADIUS_M`) est le point d'arrivée de la course du défenseur, pas un déclencheur : paramètre de loi (géométrique) non sourcé, à calibrer (CAL-01), classement accepté par le propriétaire le 20/12/2026 (réserve A1 du passage 2) ; l'usage du tacle debout reste `inconnu`, dette D-43. Les adversaires sont ceux que perçoit le receveur (mémoire, tours de tête, rayon senti du ticket `48`, inscrit au registre, type `inconnu`).
  - (b) Sans objet : pas de séquence authored, aucune signature d'état.
  - (c) Sans objet : pas de constante physique nouvelle.
  - (d) Ablation : sans la règle, le receveur s'ouvre vers le but quel que soit l'adversaire dans son dos (base : dos au jeu 0,5 % avec contact, 87,8 % de face). La loi générale (`open_facing`) ne produit pas ce comportement, même aux attributs extrêmes : ce n'est pas une rustine. Ablation d'attribut : un défenseur plus lent ou à Anticipation basse arrive plus tard et ferme moins souvent (monotone par construction, tests `test_opponent_behind_but_too_far_for_the_flight_does_not_pin_him` et `test_defender_reaction_runs_from_the_pass_departure`).
  - (e) Contradiction : aucune. La règle choisit seulement le point regardé pendant le vol ; la rotation reste celle d'Agility (07a), le type de réception celui du 07c, le contrôle celui du 07d.
- **Lecture au rythme des tours de tête et à sens unique entre deux tours :** ce n'est pas un seuil. Le rythme est celui du scan existant (08c, Vision) ; le sens unique empêche la règle de changer d'avis pendant le vol (défaut mesuré en v1).
- **Registre (`docs/REGISTRE_CONSTANTES.md`) :** deux lignes distinctes pour les 1,5 m : point d'arrivée du `L20a1`, paramètre de loi non sourcé à calibrer (CAL-01) ; portée du tacle debout, `inconnu`, dette D-43. Rayon senti (`SENSED_RADIUS_M`, 2 m) : seuil de perception sans source, `inconnu`, code existant du ticket `48`, filtre de perception seul. Aucun nombre nouveau.

**Critères de la quatrième version (écrits avant la série) :** les critères 1 à 3 de la seconde version restent inchangés. Le critère 4 (contrôle orienté) tombe avec le blocage (décision du propriétaire). Gardes : batterie des 12 indicateurs en bande ; dos au jeu sans contact rapporté (base 0,3 %, v3 2,0 %) ; face-à-face en bande. **Critère d'arrêt :** si un critère échoue, retrait du correctif, sans cinquième version.

## Résultat de la quatrième version (20/12/2026, 100 matchs, graines 0 à 99, PC ; sondes neutres 100 sur 100 ; déterminisme : deux exécutions, mêmes empreintes)

Journaux : `L20a1-v4-m3-100.log`, `L20a1-v4-sonde-100.log`, `L20a1-v4-comparaison.log`.

| Critère | Résultat | v3 | Cible | Verdict |
|---|---|---|---|---|
| 1. Règle vraie au dernier pas (géométrie possible) | **75,5 % [72,6 ; 78,4]** | 75,2 % | > 55,1 % | tenu |
| 2. Dos au jeu quand la règle est vraie | **69,9 % [67,1 ; 72,8]** | 63,7 % | > 50 % | tenu |
| 3. Avant-centre dos au jeu | **9,4 % [8,7 ; 10,1]** | 11,7 % (base 1,1 %) | > 1,1 % | tenu |

**Information :**
- Avec contact dans le dos, la part de réceptions dos au jeu passe à 24,8 % (base 0,5 %) ; à géométrie possible, 54,0 %.
- Contrôles orientés malgré le contact : 56,6 %, contre 58,7 % en base (blocage retiré, D-42).
- Dos au jeu sans contact à 1,5 m : 1,9 % (base 0,3 %, v3 2,0 %). L'écart ne venait donc pas du seuil de 2 m : il vient de la loi d'anticipation. Le receveur se ferme sur un défenseur qui pouvait arriver au contact (temps de course et de réaction contre temps de vol), mais qui n'y est pas à la réception, parce qu'il ne court pas vers le point. C'est à lire à la porte 2 avec `L20a2` (tenue du marquage).

**Gardes (12 indicateurs contre `L20a1-avant-100.json`) :** toutes dans leur bande ; buts + 8,3 % (bande 10,6 %), tirs par équipe + 0,4 %, face-à-face + 0,5 % (bande 6,3 %), hors-jeu − 9,4 % (bande 13,1 %), pressings suivis d'une récupération − 1,8 %. Gardes des dettes : série courante du registre remplacée par `L20a1-v4-apres-100.json` (7 passés).

**Suite complète (PC, en parallèle, 6 min 19) : 4 545 passés, 5 ignorés.** Passage 3 (un test ajouté, docstring et commentaire) : **4 546 passés, 5 ignorés** (PC, en parallèle, 6 min 33).

**Fichiers de la quatrième version :** `v2engine/reception.py`, `v2engine/match.py` (lecture du receveur pendant le vol ; blocage du contrôle orienté retiré), `v2engine/ball_state.py`, `tests/test_v2engine_receveur_pris_dans_le_dos.py` (10 tests, dont « défenseur senti trop tard : ne ferme pas » et, au passage 3, « défenseur ni vu ni senti : lu à sa dernière position vue », avec la mémoire de perception) ; `v2engine/perception_memory.py` (commentaire seulement, passage 3) ; registre des constantes, registre des couches, D-42 de `docs/DETTES.md`.

**Durée réelle mise à jour :** environ 3 h 30 au total (estimation 1 h 15, + 180 %), avec le passage 1 de la clôture, les réserves et la quatrième version.

**Blocked by :** `L18` (livré). **Bloque :** `L20a2`, `L20a3`, `L20b`, `L21`, `L24`, `L54`.

## Estimation

1 h 15 (code 25 min, tests 20 min, séries et comparaison 15 min, documentation et clôture 15 min). Confiance : moyenne. Machine à part : série avant (bench, ~10 min), série après (bench et sonde, ~25 min), suite complète (~7 min).

## Comments

- 20/12/2026, Claude : créé au découpage de `L20a` ; série « avant » lancée sur le moteur inchangé depuis `L163` (`236986cb`).
- 20/12/2026, passage 1 de la clôture : expert REJECTED (A1 bloquant : test de légitimité et registre des constantes absents ; A2 et A3 FOND ; A4, A5 facultatifs) ; QC REFUSÉ (même motif, refus n° 1) ; réserves soumises une par une au propriétaire : « Accepter A2 (Recommandé) », « Retirer le blocage » (A3) ; quatrième version codée et mesurée, test de légitimité écrit au ticket (après coup, propriétaire informé), constantes inscrites au registre.
- 20/12/2026, passage 2 : expert APPROVED_WITH_RESERVATIONS (A1 FOND : classement des 1,5 m ; A2, A3, A4 RÉDACTION ; A5 facultatif) ; QC VALIDÉ ; A1 soumise au propriétaire (avis de Fred, niveau 3 : d'accord à deux conditions) : « A1 accepté (option A). Classe les 1,5 m de L20a1 en « paramètre de loi » : point d'arrivée d'une course, non déclencheur, non sourcé, à calibrer à CAL-01 » ; « Inscris deux lignes distinctes au registre » ; « Fais les trois corrections de rédaction, puis passage 3 expert + QC sans nouvelle série de matchs. Pas de cinquième version ». A2 à A4 corrigées, A5 faite (test avec mémoire de perception) ; aucun changement de comportement (docstring et commentaire seulement dans `v2engine/`).
- 20/12/2026, passage 3 : expert APPROVED (deux harmonisations facultatives faites : DEC-174 et « candidat `L24` ») ; QC VALIDÉ ; clôture VALIDÉ.
