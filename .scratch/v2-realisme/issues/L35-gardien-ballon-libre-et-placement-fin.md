# L35: Gardien : ballon libre et placement fin

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** course au point d'interception ; placement avant la frappe.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L35` ») :

- **`v2-realisme/03m`** (P1, 1 h 40 ; change le jeu, série avant/après à part) : Gardien : course au ballon libre jugée sur le point d'interception de l'adversaire. Fichier : `.scratch/v2-realisme/issues/03m-gardien-course-sur-le-point-d-interception-adverse.md`.
  - What to build : dans `gardien.race`, le temps de l'adversaire est pris à son propre point d'interception (`loose_ball_target` pour lui), et le gardien ne sort que s'il arrive avant l'adversaire à l'endroit où celui-ci toucherait le ballon (ou que ce point est derrière le sien sur la trajectoire). Mesurer : part des sorties disputées gagnées, buts encaissés après une sortie, sorties par match.
- **`v2-realisme/03n`** (P2, 2 h 15 ; change le jeu, série avant/après à part) : Gardien : placement fin avant la frappe. Fichier : `.scratch/v2-realisme/issues/03n-gardien-placement-fin.md`.
  - What to build : - **Angle fermé** : sur un tir depuis un côté, le gardien se décale légèrement vers le premier poteau (ne jamais se faire battre au premier poteau), sans ouvrir grand le second. - **Passe d'approche** : quand une passe part vers un receveur en position de tirer, le gardien se replace déjà vers la bissectrice du point de réception (anticipation), au lieu de suivre seulement le ballon. - **Se poser avant la frappe** : quand un tireur arme (porteur à portée de tir, orienté vers le but), le gardien ralentit pour être sur ses appuis au départ du tir ; sinon il garde son élan (`03f`), ce qui l'expose au contre-pied. - **Justesse selon le gardien (Positioning)** : un gardien bien placé tient la bissectrice et la bonne profondeur ; un gardien moins bon s'en écarte un peu (écart tiré, gardé un instant, jamais absurde), ce qui ouvre un côté ou l'expose au lob (`v2-attributs-restants/10b`). […]

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L80`, `L84` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** livré (06/12/2026), validé expert + QC

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/03m` | 1 h 40 |
| `v2-realisme/03n` | 2 h 15 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 35** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [x] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant chaque série, section « Lancement » et suivantes)
- [x] Une série avant/après par changement de comportement du moteur, sur la même machine (PC) : six séries de 100 matchs (`03m`, `03n` géométrique, Positioning, marge au contact, correctifs, code livré)
- [x] Diff de code moteur du lot : 400 lignes au plus (≈ 150 lignes : `gardien.py` + 137 / − 10, `cerveau.py` + 13 / − 2)
- [x] Suite complète passée, compte comparé à l'attendu : 4 137 passés, 5 ignorés (NLG), PC, en parallèle, 2 min 53 (4 126 sur `main` + 11 cas ajoutés)
- [x] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)
- [x] Déterminisme : trois matchs de 15 min calculés deux fois, mêmes empreintes (`.scratch/v2-realisme/mesures/L35-empreintes.py`, `L35-empreintes.txt`, PC)

Critères des tickets fusionnés, au bilan :
- `03m` : scène « attaquant sur la trajectoire du ballon roulant : pas de sortie » tenue (test) ; sorties disputées gagnées + 3 points **non tenu** en série (changement 1 : + 0,6 point apparié ; lot livré contre `main` : + 3,9 points apparié, IC [− 2,1 ; + 9,9], dans le bruit, 11,5 % → 16,8 % agrégé) ; buts encaissés après une sortie : tir adverse dans les 5 s 18,4 % → 16,4 % (bruit) ; suite reportée au `L35b` (preuve : sonde).
- `03n` : scènes angle fermé, passe d'approche, appuis posés tenues (tests) ; gardien posé au tir + 7,8 points (critère + 10 **non tenu de peu**) ; contre-pied 2,6 % → 2,0 % (bruit) ; buts sur tirs excentrés dans le bruit ; justesse selon Positioning **retirée** (tirs + 1,9 par équipe), reportée au `L35c` ; premier poteau non mesuré directement (côté du tir non tracé).

**Durée réelle :** environ 2 h 40 de travail effectif (analyse 30 min, développement 55 min, tests 30 min, intégration, diagnostics et vérifications 45 min) contre 3 h 35 estimées, − 26 % ; durée non chronométrée, estimée après coup. Temps machine hors total : six séries de 100 matchs (19 à 21 min chacune), trois sondes de 38 matchs (≈ 4 min), deux suites arrêtées et une suite complète (2 min 53), empreintes (≈ 2 min). 11 cas de test ajoutés.

## Comments

### Lancement (06/12/2026, PC)

Demande du propriétaire (06/12/2026) : « lance le L35 sur les gardiens », PC entièrement disponible (20 processeurs logiques : séries à `--processus 19`). Seuils et constantes acceptés d'avance (« Considéré que je valide toujours tes recommandations et les avis d'expert ainsi que les commit et push si les conditions le permettent donc ne me sollicite pas », 03/12/2026). Branche `claude/v2-realisme-L35`, partie de `main` (`0288d8b`).

Estimation reprise au lancement : 03m 1 h 40 (analyse 20 min, développement 25 min, tests 30 min, intégration et vérifications 25 min) ; 03n 2 h 15 ; lot 3 h 35, confiance moyenne. Temps machine, hors total : deux séries de 100 matchs par changement (≈ 10 min chacune à 19 processus), suite complète en parallèle (≈ 2 à 3 min).

#### Changement 1 : `03m`, course jugée sur le point de contact

Constat au code (06/12/2026) : le point visé par le gardien (`loose_ball_target`, part `loose_ball_lead` du chemin vers le point d'arrêt) est près du ballon ; l'adversaire qui vient à la rencontre d'un ballon roulant le touche plus loin sur la trajectoire, plus tôt. Comparer les temps au seul point du gardien (03d) lui donne des courses perdues d'avance.

Règle codée : la course de 03d reste exigée ; en plus, chacun est jugé à son propre point de contact (`gardien.contact` : premier point de la trajectoire réelle freinée qu'il atteint à temps, `defense.arrival_time_s`, pas de 0,1 s comme `meeting_point`). Le gardien ne sort que s'il touche le ballon avant tout adversaire de champ, avec sa marge (`rush_margin_s`, inchangée). Aucune constante produit nouvelle. Ballon arrêté : course identique à 03d. La règle retire des sorties, n'en ajoute aucune (les ballons qui roulent vers le gardien, attaquant derrière, restent à lui ; sortir sur ceux que 03d lui refuse à tort est hors périmètre). La trace dit « l'adversaire coupe la trajectoire avant lui (x s contre y s) ». Le banc garde la définition de 03d pour « sortie disputée » (temps au point visé), comparable avant/après.

Critères (posés avant la série, 100 matchs appariés, PC) :
- sorties disputées gagnées (part) : hausse d'au moins 3 points ;
- ballons avec sortie, ballon à 3 s à l'adversaire (part) : en baisse ;
- ballons avec sortie, tir adverse dans les 5 s (part) : en baisse ;
- sorties par match : au moins 60 % de l'avant (le gardien sort encore) ;
- buts, tirs, passes par match : dans le bruit ou expliqués ; durée machine par match : + 10 % au plus.


#### Changement 2 : `03n`, placement géométrique (angle fermé, passe d'approche, appuis posés)

Découpage annoncé (06/12/2026) : le `03n` porte deux changements de comportement distincts, mesurés à part (règle de la révision, leçon du `52b`) : la géométrie (sans attribut), puis la justesse selon Positioning (changement 3). Le lot passe de 2 à 3 séries avant/après ; estimation inchangée.

Constantes (chiffres réels non trouvés : seule la consigne d'entraîneur « ne jamais se faire battre au premier poteau », sans mesure publique ; ordres de grandeur proposés par Claude, acceptés par délégation) : décalage vers le premier poteau `NEAR_POST_SHIFT_M` 0,5 m, entier à `NEAR_POST_FULL_M` 16 m de l'axe du but, nul dans l'axe d'un poteau, ballon à `NEAR_POST_RANGE_M` 30 m ou moins ; passe d'approche : réception à `APPROACH_RANGE_M` 25 m ou moins, bissectrice du point à `APPROACH_SHARE` 0,7 du chemin ballon-réception ; se poser : porteur adverse à `SET_RANGE_M` 25 m ou moins qui ne s'éloigne pas du but, gardien à `SET_RADIUS_M` 1,5 m ou moins de sa place, petits pas à `SET_INTENSITY` (0,12, celle du face-à-face).

Critères (100 matchs appariés, PC ; avant = série « après » du changement 1) :
- gardien au tir, en placement : posé (part, sous 1,5 m/s) en hausse d'au moins 10 points ;
- tirs cadrés jugés : gardien à contre-pied (part) en baisse ;
- tirs cadrés jugés, excentré : buts (part) en baisse ou dans le bruit ;
- gardien au tir : écart à la bissectrice : hausse de 0,5 m au plus (le décalage voulu est de 0,5 m au plus) ;
- buts, tirs cadrés, part cadrée : dans le bruit ou expliqués.
- Non mesuré directement : tirs au premier poteau (le côté du tir n'est pas tracé) ; l'indicateur « excentré » en tient lieu.

#### Changement 3 : `03n`, justesse du placement selon Positioning

Constantes (mêmes sources) : erreur moyenne 0,5 m à la note 60 (médiane des 50 gardiens notés de la base, de 25 à 80), − 0,01 m par point, bornée à 0,15-0,95 m (11 / 55 / 99 : 0,95 / 0,55 / 0,15 m ; base : 0,85 m à 25, 0,30 m à 80) ; distance uniforme de 0 au double, direction au hasard, gardée 3 s (flux `placement`), place toujours dans la surface. Sans notes : aucune erreur. Rôle nouveau de Positioning, inscrit à la carte (`docs/CARTE_ATTRIBUTS_V2.md`) ; Positioning reste dans la liste de transition du test de rayon (le rôle du gardien n'est pas un contexte du registre, ADR 0002 : à décider avec le propriétaire s'il doit le devenir).

Critères (100 matchs appariés, PC ; avant = série « après » du changement 2) :
- gardien au tir, écart à la bissectrice par tranche de Positioning : ordonné ([0 ; 50[ > [50 ; 65[ > [65 ; +[) après, et l'écart moyen croît de 0,2 à 0,8 m ;
- buts par match et part des tirs cadrés arrêtés : dans le bruit ou expliqués (effet attendu faible, quelques centièmes de but par match).

### Résultats (06/12/2026, PC, 100 matchs appariés par série, `--processus 19`)

Relevés : `.scratch/v2-realisme/mesures/L35-03m-avant-100.json` (`main`, `0288d8b`), `L35-03m-apres-100.json`, `L35-03n-apres-100.json`, `L35-pos-apres-100.json`, `L35-final-apres-100.json` ; comparaisons `L35-*-comparaison.txt`. Durée machine : 19 à 21 min par série (≈ 200 à 220 s par match et par processus).

**Changement 1 (`03m`, course au contact, marge inchangée)** : sorties par match 4,66 → 4,14 (− 0,52, significatif ; 89 % de l'avant, critère ≥ 60 % tenu) ; sorties disputées gagnées 11,5 % → 13,0 % (+ 0,6 point apparié, dans le bruit : critère + 3 points **non tenu**) ; ballon à 3 s à l'adversaire et tir adverse dans les 5 s : inchangés (critères **non tenus**) ; buts − 0,03 (bruit) ; durée par match sans hausse. Conclusion : la règle retire des sorties, pas les bonnes en priorité ; la marge au contact est trop courte (voir la sonde).

**Sonde des sorties** (`L35-sonde-sorties.py`, 38 matchs, code du changement 1 ; une première version comptait à tort les tirages d'Eccentricity refusés comme sorties, corrigée) : 160 sorties, 135 accordées par la course, 25 inattendues (2 ballons gagnés par le gardien, 15 par l'adversaire). Sorties accordées, toutes sur ballon en mouvement : avance au contact inférieure à 1 s, 82 sorties, 5 ballons au gardien, 45 à l'adversaire, 10 buts encaissés dans les 15 s ; 1 s ou plus, 53 sorties, 25 au gardien. D'où la marge au contact (`CONTACT_EXTRA_MARGIN_S`, + 0,5 s sur ballon en mouvement), mesurée au changement 4.

**Changement 2 (`03n` géométrique)** : gardien posé au départ du tir 73,9 % → 82,2 % (+ 7,8 points, IC [5,4 ; 10,1], significatif ; critère + 10 points **non tenu de peu**) ; vitesse au tir 1,24 → 1,12 m/s ; contre-pied 2,6 % → 2,0 % (bruit, sens attendu) ; buts sur tirs excentrés 36,1 % → 36,9 % (bruit, critère tenu) ; écart à la bissectrice + 0,03 m (critère ≤ 0,5 m tenu) ; buts − 0,27 et part cadrée − 0,7 point (bruit).

**Changement 3 (Positioning)** : écart à la bissectrice au tir 0,54 → 0,63 m (+ 0,09 m, significatif) : l'erreur existe, plus faible que le critère posé (+ 0,2 à 0,8 m, **non tenu** : critère mal calibré, seule la composante perpendiculaire à la bissectrice d'une erreur de direction au hasard compte, et elle se mêle à l'écart existant). Ordre par tranche de note **non tenu** en match ([0 ; 50[ 0,72 m, [50 ; 65[ 0,57 m, [65 ; +[ 0,66 m ; avant déjà non ordonné : 0,64 / 0,42 / 0,60 ; 11 matchs seulement dans la tranche basse, tranches confondues avec les équipes) ; l'ordre est vérifié en scène A/B (99 < 60 < 11, test). Effet secondaire : posé au tir − 3,8 points (significatif), l'erreur étant retirée toutes les 3 s même quand le tireur arme ; corrigé au changement 4 (erreur gardée tant que le tireur arme). Buts + 0,28 (bruit), part cadrée − 2,4 points (limite du bruit).

#### Changement 4 : marge au contact, fenêtre des sorties inattendues au contact, erreur gardée quand le tireur arme

Trois corrections issues des mesures, mesurées ensemble : leurs indicateurs sont disjoints (sorties accordées ; sorties inattendues ; gardien posé au tir). Constante nouvelle : `CONTACT_EXTRA_MARGIN_S` 0,5 s (ballon en mouvement ; ballon arrêté : 03d inchangé), acceptée par délégation. Critères (avant = changement 3) : sorties disputées gagnées en hausse d'au moins 3 points ; ballon à 3 s à l'adversaire en baisse ; sorties par match au moins 50 % de la série `L35-03m-avant` (4,66) ; gardien posé au tir revenu au moins au niveau du changement 2 (82 %, à 2 points près) ; buts et tirs dans le bruit.

**Résultat du changement 4 (série `L35-final-apres-100.json`, avant = changement 3) : rejeté.** Sorties par match 4,61 → 2,69 ; sorties disputées gagnées 14,0 % → 7,1 % (− 8 points apparié, significatif) ; sorties réussies 15,2 % → 8,2 % (significatif) ; posé au tir 78,1 % → 79,9 % (+ 1,2 point, bruit) ; buts + 0,22 (bruit). Cause probable : l'avance au contact se recalcule à chaque instant ; avec 1 s exigée, un gardien déjà sorti fait demi-tour dès qu'elle passe sous le seuil (la sonde ne lisait que le premier instant de chaque sortie). La marge au contact (`CONTACT_EXTRA_MARGIN_S`) est retirée du code et de ses tests ; la fenêtre des sorties inattendues au contact et l'erreur gardée quand le tireur arme sont conservées.

#### Changement 5 : code final (changement 3, plus fenêtre des sorties inattendues au contact et erreur gardée quand le tireur arme)

Critères (avant = changement 3, `L35-pos-apres-100.json`) : gardien posé au tir au moins 80 % (niveau du changement 2 à 2 points près) ; sorties disputées gagnées et sorties réussies sans baisse significative ; sorties par match au moins 60 % de `main` (4,66) ; buts, tirs cadrés, passes dans le bruit.

Suite à proposer (hors lot, preuve : sonde) : une sortie engagée qui ne fait pas demi-tour (hystérésis) et une course vers le point de contact plutôt que vers `loose_ball_target` ; ce n'est qu'avec elles qu'une marge au contact plus grande pourra être essayée.

**Résultat du changement 5 (série `L35-final2-apres-100.json`, avant = changement 3)** : posé au tir 78,1 % → 79,0 % (bruit ; critère ≥ 80 % non tenu de peu) ; sorties 4,61 → 4,13 (bruit) ; sorties disputées gagnées − 1,8 point (bruit) ; buts + 0,51 (bruit). **Bilan du lot à ce stade contre `main`** (`L35-lot-comparaison.txt`, première version) : tirs par équipe 16,0 → 18,5 (+ 2,5, significatif), sorties de but + 2,6 (significatif), passes − 19 (significatif). Origine : le changement 3 seul (tirs + 1,9 par équipe, sorties de but + 2,5, passes − 28, tous significatifs). Le tireur lit la place exacte du gardien (`shooting.keeper_position_factor`) : un gardien légèrement mal placé lui montre une meilleure occasion, il frappe plus souvent et plus souvent à côté ; le moteur tire déjà trop.

**Décision (06/12/2026) : la justesse selon Positioning est retirée du lot** (code, tests, carte des attributs) et reportée au ticket `L35c` (réglage avec la lecture du tireur). L'indicateur « gardien au tir, Positioning [tranche] : écart à la bissectrice » reste au banc pour la suite. Le lot livre : `03m` (course jugée au point de contact, marge inchangée ; fenêtre des sorties inattendues au contact) et `03n` géométrique (angle fermé, passe d'approche, appuis posés). La suite des sorties est reportée au `L35b` (sortie engagée, course vers le point de contact).

#### Changement 6 : code livré (changement 2, plus fenêtre des sorties inattendues au contact)

Série `L35-final3-apres-100.json`, avant = changement 2 (`L35-03n-apres-100.json`) : mesure la seule fenêtre des sorties inattendues. Critères : sorties par match, sorties disputées gagnées, buts, tirs : dans le bruit ou en mieux ; tirs par équipe sans hausse significative contre `main`.

**Résultat du changement 6 (code livré, `L35-final3-apres-100.json`, avant = changement 2)** : sorties 4,08 → 3,99, sorties disputées gagnées 17,2 % → 16,8 %, tirs par équipe 16,1 → 16,4 (bruit) ; buts + 0,38 apparié (IC [0,01 ; 0,75], à la limite), compensé sur l'ensemble : lot livré contre `main` + 0,08 but (bruit). 146 lignes significatives sur ≈ 3 300 comparées, le taux attendu de faux positifs à 5 %. Critères tenus.

#### Clôture (06/12/2026)

- Expert (passage 1) : APPROVED_WITH_RESERVATIONS. Contrôle qualité : VALIDÉ. Décision de clôture : VALIDÉ (réserves acceptées).
- Réserve A1 : une sortie engagée peut s'interrompre si un adversaire coupe la trajectoire au pas suivant ; condition : `L35b` traité avant toute hausse de la marge au contact.
- Réserve A2 : critères chiffrés des tickets fusionnés non tenus (03m : sorties disputées gagnées + 3 points, + 3,9 non significatif ; 03n : gardien posé + 10 points, + 7,8 obtenu).
- Réserves acceptées par le propriétaire, ses mots : « J'accepte » (réponse à « Acceptes-tu les réserves A1 et A2 de l'expert pour clôturer le L35 ? »).
- Facultatif (non bloquant) : A3 bascule d'intensité sans hystérésis ; A4 indicateur « écart au point visé » à aligner sur `placement` ; A5 sauts de cible à l'entrée et à la sortie d'une passe d'approche. QC : `NEAR_POST_RANGE_M` et `APPROACH_RANGE_M` recopiées en dur depuis `shooting`.
