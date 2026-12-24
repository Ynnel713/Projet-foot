# L188: Poursuite d'une passe adverse non lue

**Status:** livré (21/12/2026), validé expert + QC (phase 2, ajouté en fin de phase avant la porte 2, `L54` ; systémique, fusion après la porte 2 verte)

**Origine :** ticket créé le 21/12/2026 par décision du propriétaire (DEC-211, `L164b`) : « A : garder, ticket (Recommandé) ». Le `L164b` met les lecteurs de la défense sur le temps d'arrivée commun ; il retire des lecteurs que l'ancienne loi rendait éligibles à tort, et révèle un défaut antérieur de la logique des rôles. Phase 2 (défense), rangé en fin de phase avant sa porte (règle 2 de l'ordre unique des phases).

**Classification :** systémique (cause : l'attribution des rôles pendant une passe adverse, lue par la défense entière) ; fusion après la porte 2 verte.

**Blocked by :** `L164b` (livré sur la branche). **Bloque :** la porte 2 (`L54`).

**Dette portée :** D-55 (`docs/DETTES.md`) ; relit les gardes n° 18 (ballons libres) et MDC (course rapide MDC), ré-acceptées à titre provisoire au `L164b` (`docs/agents/gardes-dettes.json`), contre leur référence précédente (`L142-cand-banc-100.json`).

**Ce que fera le joueur :** pendant une passe adverse en vol qui a un receveur, le joueur le plus proche du ballon qui n'a ni lecture, ni marquage, ni rôle de défense ne court plus après la passe comme après un ballon perdu ; il se comporte comme lorsque le receveur a déjà le ballon (presser, couvrir ou tenir sa place selon la défense). Un vrai ballon perdu (sans receveur) reste disputé comme aujourd'hui.

## État du moteur (lu le 21/12/2026, `L164b`)

- `cerveau.interpret` : `LECTURE` si le joueur a un point de lecture (`cerveau.py:284`) ; pendant une passe adverse en vol, le rôle de défense attribué est gardé (`:286-289`) ; sinon, quand `ball.holder is None`, le joueur de champ sans rôle le plus proche prend `BALLON_LIBRE` (`:298-301`), y compris pendant une passe adverse qui a un receveur.
- Sonde des chasseurs (`.scratch/v2-realisme/mesures/l164b_sonde_chasseurs.py`, 100 matchs, PC) : prises du rôle `BALLON_LIBRE` pendant une passe adverse en vol 392,1 par match (base `9416403c`) → 640,2 (`L164b`) ; vrais ballons libres 248,9 → 244,4.
- Effets mesurés au `L164b` (graines 0 à 99, puis rejeu 100 à 199) : ballons libres disputés + 44,0 % / + 42,5 % ; course rapide MDC - 11,1 % / - 11,7 % ; pressings suivis d'une récupération en 5 s - 17,5 % / - 17,7 % ; DC - 4,8 % / - 7,2 %.

## Conditions (avant tout code)

- **Étape 1, diagnostic** (DEC-108, issues écrites avant la série) : la poursuite explique-t-elle la baisse des pressings récupérateurs et de la course rapide MDC ? Double comptage d'Anticipation à examiner (R1, `docs/CARTE_ATTRIBUTS_V2.md` : Anticipation est déjà lue par `pass_readers`). Négatif (la poursuite n'explique pas la baisse) : retour au propriétaire avant tout code, la baisse des pressings du `L164b` est alors à diagnostiquer seule. Positif : correctif ci-dessous. Ambigu : série étendue aux graines 100 à 199.
- **Correctif à la cause** : une seule branche de rôle pour le joueur sans rôle pendant une passe adverse avec receveur, celle du receveur en possession (`cerveau.py:290-297`) ; aucun seuil, aucune exception par poste ; registre des couches mis à jour.
- Effet attendu à l'écran et indicateur qui le mesure, en une ligne (DEC-187), écrits avant la série ; sonde validée (DEC-185).

## Contrat du diagnostic (21/12/2026, avant la série M1)

- **Classification** : systémique (inchangée). **Critère d'arrêt** : celui de DEC-211, repris par DEC-213.
- **Décisions de Fred** : DEC-213, Q1 niveau 1 (méthode : M0 puis sonde d'attribution M1, aucun contrefactuel), Q2 niveau 2 (porteur virtuel de `defense.update` pour le joueur sans rôle pendant le vol), appliquée seulement si M1 est positive.
- **M0** (séries existantes, `L152-apres-100.json` contre `L164b-apres-100.json`, graines 0 à 99, PC, écarts appariés) : pressings 838,8 → 835,2 par match (- 3,5 [- 10,7 ; + 3,6]) ; pertes de balle 243,2 → 204,5 (- 38,7 [- 42,9 ; - 34,5]) ; part des pressings suivis d'une récupération en 5 s 0,208 → 0,171 (- 0,036 [- 0,040 ; - 0,033]) ; contre-pressings finis par une récupération 25,1 → 14,9. Lecture : le nombre de pressings ne bouge pas, le numérateur baisse avec les pertes de balle ; M0 n'attribue pas la baisse à un canal : M1 suit.
- **M1** : sonde `.scratch/v2-realisme/mesures/l188_sonde_attribution.py` (aucun tirage), worktree de `9416403c` (base du `L164b`) puis `fee27bc2`, 100 matchs, graines 0 à 99, 18 processus, PC. Validité (DEC-185) : indicateurs du match identiques à `L152-apres-100.json` (base) et `L164b-apres-100.json` (après), match par match ; numérateur de la sonde égal au compteur du collecteur dans chaque match ; prises du contexte A à ± 0,5 % de 392,1 et 640,2 ; 10 épisodes vérifiés à la main. Essai de 2 matchs sur `fee27bc2` : 0 écart sur 3 173 et 3 266 indicateurs, numérateur égal.
- **Canaux** (rôle du joueur qui prend le ballon, avant de devenir porteur) : L (`LECTURE`), A (`BALLON_LIBRE` pendant une passe adverse avec receveur), C (`BALLON_LIBRE` sur un vrai ballon libre), R (rôle de défense attribué), O (autre).
- **Issues, écrites avant la série** (baisse du numérateur = base − après, par match) :
  - **Négative** : le canal L porte au moins 2/3 de la baisse du numérateur, le canal A ne baisse pas, et la baisse des mètres MDC au-dessus de 19,8 km/h n'est pas portée par le rôle `BALLON_LIBRE` en contexte A (ses mètres ne baissent pas) → retour au propriétaire avant tout code (question niveau 3 de DEC-213 : corriger quand même la poursuite, ou diagnostic des pressings seul).
  - **Positive** : les canaux A et O (avec C et R, hors L) portent au moins 2/3 de la baisse → correctif Q2 de DEC-213 ; la série du correctif vérifie la causalité (part des pressings récupérateurs en hausse d'au moins 0,018, IC à 95 % hors de 0).
  - **Ambiguë** sinon : série M1 étendue aux graines 100 à 199, puis le propriétaire.
  - **Double comptage d'Anticipation** confirmé si le canal A fait au moins 10 % des gains du ballon par les éligibles de la passe et que ces gains augmentent avec Anticipation (tiers haut contre tiers bas, taux par éligible) ; documenté, retiré par le correctif s'il est posé.
- **Effet attendu à l'écran et indicateur (DEC-187)** : pendant une passe adverse, le joueur sans rôle ne court plus derrière le ballon ; indicateur : prises de `BALLON_LIBRE` en contexte A (sonde des chasseurs), au plus 32 par match.

## Correctif (21/12/2026, DEC-213 Q2, DEC-214)

- **Code** : `defense.DefensiveRoles.pressed_holder` (porteur sur lequel `update` attribue les rôles : le vrai, ou pendant une passe en vol le receveur à son point de réception ; None sur un ballon libre ; source unique) ; `cerveau.pass_holder` (ce porteur virtuel pendant une passe ADVERSE en vol avec receveur) ; `cerveau.interpret` : une seule branche « adversaire porteur » pour le porteur vu ou virtuel (rôle attribué gardé ; sans rôle : PRESSEUR si à moins de `CHASE_RADIUS_M` du porteur, pas au repos et `leaves_the_bloc`, sinon REPLACEMENT) ; `cerveau.decide` : le joueur sans rôle sorti du bloc couvre derrière le presseur du receveur, ou va au point de réception, jamais au ballon en vol. Aucune constante, aucun seuil, aucune lecture d'attribut nouvelle, aucune exception par poste ; sans `defense` (scènes), rien ne change.
- **Registre des couches** : ligne « Presser » (le joueur sans rôle pendant une passe adverse relève de `cerveau.decide`, cible : le point de réception) ; ligne « Aller au ballon libre » (plus pendant une passe adverse avec receveur) ; section 8 : 4 sites `PRESSEUR` dans `cerveau.decide` (un site « aller au ballon » vers le point de réception).
- **Tests** : 5 nouveaux (`tests/test_v2engine_defense.py`) : porteur virtuel exposé ; joueur sorti du bloc qui couvre derrière le presseur du receveur ; joueur discipliné qui se replace ; sans presseur, cible = point de réception, pas le ballon ; vrai ballon libre et absence de rôles inchangés. 4 échouent sans le correctif.

## Résultats (21/12/2026, PC, graines 0 à 99, base `L164b-apres-100.json` = `fee27bc2`)

- Série `L188-apres-100.json` (`bench_series`, 18 processus), comparaison `L188-comparaison.log` (critères déclarés : ballons libres disputés, course au-dessus de 19,8 km/h MDC et DC, pressings récupérateurs, buts, tirs, face-à-face) ; sonde `L188-m1-correctif-100.json` (analyse `L188-m1-correctif-analyse.log`) ; D-21 `L188-l99-sonde-100.json` (`L188-d21.log`, base `L164b-l99-sonde-100.json`).
- **Critère d'arrêt (DEC-211)** :
  - poursuites pendant une passe adverse avec receveur : 640,17 → **0,00** par match (plafond 32) : **tenu** ;
  - vrais ballons libres (prises du rôle en contexte C) : 244,45 → 256,08 (**+ 4,8 %** [+ 2,5 ; + 7,0], bande ± 5 %) : **tenu**, au bord de la bande ;
  - D-21 non perdue : 0,6323 → **0,6345** [0,6249 ; 0,6438], écart + 0,0023 [- 0,0098 ; + 0,0141] : **non dégradée, tenu**.
- **Déterminisme** : les 100 matchs rejoués par la sonde ont leurs indicateurs identiques à `L188-apres-100.json` (deux exécutions, PC).
- **Batterie des 12 indicateurs** (`L188-batterie.log`) : **0 alerte** ; pressings récupérateurs - 0,9 %, couverture du presseur - 0,8 %, course au-dessus de 19,8 km/h - 4,9 % (bande ± 5 %) ; témoins buts + 5,9 % (bande ± 10,5 %), tirs + 2,3 %, face-à-face + 1,3 %, dans leur bande.
- **Économie du ballon inchangée** : pertes de balle - 2,0 par match [- 5,8 ; + 1,8], pressings + 1,3 [- 6,2 ; + 8,8], réceptions « récupération » + 0,6 ; numérateur des pressings récupérateurs - 1,2 [- 4,4 ; + 2,1] (canal poursuite - 10,0, remplacé par les autres rôles + 8,0).
- **Gardes des dettes** (`L188-gardes.log`) :
  - n° 18, ballons libres disputés : 684,1 → **125,3** (- 81,7 % ; - 73,6 % contre la référence précédente `L142-cand-banc-100.json`, 474,9) : hors bande ; l'indicateur ouvre un épisode à la première prise du rôle `BALLON_LIBRE` : la plupart de ses épisodes étaient des poursuites de passes adverses (base `9416403c` : 392,1 prises en contexte A contre 248,9 en contexte C) ; il ne compte plus que les vrais ballons libres (256,1 prises, environ deux par épisode) ;
  - MDC, course au-dessus de 19,8 km/h : 705,0 → 661,8 (**- 6,1 %**, hors bande ; - 16,6 % contre la référence précédente) ; sonde : - 61,1 m par match MDC, dont - 36,2 m de poursuites retirées (prévision de Fred, DEC-213) ;
  - n° 22 / D-41, DC : contre sa référence du registre (`L142-cand-banc-100.json`, candidat de la porte 1) 414,5 → 385,7 (- 7,0 %, hors bande : **cumul** `L164b` + `L188`) ; effet du seul `L188` (contre `L164b-apres-100.json`) 394,7 → 385,6 (**- 2,3 %**, dans la bande) ; la première version de ce relevé présentait à tort le - 7,0 % comme l'effet du `L188` (relevé de Fred, DEC-215).
  - **Rejeu des graines 100 à 199** (`L188-apres-rejeu-100-199.json` contre `L164b-apres-rejeu-100-199.json`, PC, `L188-rejeu-gardes.log`, `L188-rejeu-batterie.log`) : MDC 689,2 → 673,4 (**- 2,3 %**, dans la bande, n = 78) ; DC 386,9 → 391,0 (**+ 1,1 %**, dans la bande) : alerte MDC du `L188` non reproduite au rejeu (effet réel attendu, environ - 4 % sur 200 graines, dont les poursuites retirées) ; DC : le `L188` seul est dans la bande sur les deux moitiés, la garde est rouge par la dérive cumulée depuis la porte 1 (due au `L164b`) ; n° 18 688,1 → 124,2 (- 81,9 %) : reproduite (changement de contenu de l'indicateur) ; batterie : 0 alerte.
- **Suite complète, première exécution** (avant la mise à jour du registre des gardes ; PC, 18 processus, `L188-suite.log`, 7 min 24) : 4 569 passés, 5 ignorés, 1 échec attendu (`test_gardes_dettes.py::test_current_series_matches_the_engine` : série courante du registre des gardes périmée, à mettre à jour après la décision sur les gardes) ; compte cohérent (4 565 au `L164b` + 5 tests nouveaux).
- **Suite complète finale** (après DEC-215 et la mise à jour du registre ; PC, 18 processus, `L188-suite-finale.log`, 7 min 27) : **4 570 passés, 5 ignorés, 0 échec**.
- **Vérification à la main des épisodes** (réserve A1 de l'expert, passage 1 ; DEC-185, critère de DEC-213 ; script hors dépôt, graine 0 (première affiche de la série), enveloppe de `cerveau.interpret` sans tirage, état du ballon relevé à chaque prise) :
  - base `9416403c`, 5 premières prises du rôle `BALLON_LIBRE` classées contexte A : t = 4,9 s, 11,8 s, 49,4 s, 53,3 s, 63,3 s ; dans les cinq, pas de porteur, un receveur désigné de l'équipe adverse et une dernière passe de l'équipe adverse (ballon à 10,4 à 14,6 m/s) ; le joueur n'est pas lecteur (lecteurs listés, lui absent) ; quatre fois le poursuivant est à 0,6 à 0,9 m du ballon, juste après la frappe (l'adversaire au contact du passeur part derrière la passe), une fois à 9,1 m : classement exact, poursuites réelles ;
  - moteur corrigé, 5 premières prises classées contexte C : t = 65,2 s (deux équipes), 79,4 s (deux équipes), 83,6 s ; dans les cinq, ni porteur ni receveur (ballon à 3,3 à 5,8 m/s, receveur effacé) : vrais ballons libres, un chasseur par équipe ; classement exact ;
  - moteur corrigé, contexte A sur un match de 15 minutes, même graine et mêmes équipes : aucune prise ;
  - plus 10 récupérations du numérateur relevées sur le moteur corrigé (graine 0, copie hors dépôt de `l188_sonde_attribution.py` qui imprime les dix premières récupérations créditées) : chacune créditée au dernier rôle tenu avant la prise (lecture, replacement, marquage, vrai ballon libre), cohérente avec l'état du jeu.

## Acceptance criteria

- [x] Étape 1 (diagnostic) avec ses trois issues écrites avant la série (section « Contrat du diagnostic » ; issue négative, DEC-214)
- [x] Contrat : classification (systémique) et critère d'arrêt (DEC-211, repris par DEC-213 et DEC-214) ; critères chiffrés avant la série
- [x] Poursuites pendant une passe adverse avec receveur au plus 5 % de 640 par match : 0,00 par match
- [x] Vrais ballons libres dans la bande DEC-155 contre la base : + 4,8 % [+ 2,5 ; + 7,0], bande ± 5 %
- [x] D-21 non dégradée : 0,6345 [0,6249 ; 0,6438] (0,6323 au `L164b`)
- [x] Gardes n° 18 et MDC relues contre leur référence précédente (et DC) ; batterie des 12 indicateurs (0 alerte, deux moitiés de graines) ; buts, tirs et face-à-face en témoins (dans leur bande) ; références des gardes : DEC-215
- [x] Suite complète passée, compte comparé à l'attendu : 4 570 passés, 5 ignorés, 0 échec (PC, 18 processus, 7 min 27, `L188-suite-finale.log` ; 4 565 au `L164b` + 5 tests nouveaux) ; durée réelle relevée (section « Estimation »)

## Décisions de Fred

- DEC-213 : Q1 niveau 1 (méthode du diagnostic : M0 puis sonde d'attribution M1, aucun contrefactuel) ; Q2 niveau 2 (porteur virtuel de `defense.update` pour le joueur sans rôle pendant le vol), appliquée après DEC-214 ; critère d'arrêt tenu.
- DEC-214 : niveau 3, propriétaire : « A : corriger quand même ».
- DEC-215 : niveau 3, propriétaire : « A, comme Fred » (gardes n° 18, MDC, DC sur `L188-apres-100.json` ; D-55 soldée ; question de lecture de la ligne 13 inscrite aux décisions en attente de la porte 2). Relevé de Fred retenu : le - 7,0 % DC du premier dossier était un cumul `L164b` + `L188`, pas l'effet du `L188`.

## Estimation

Analyse 45 min, développement 45 min, tests 45 min, intégration et vérifications 45 min : total environ 3 h, confiance moyenne (diagnostic dont l'issue décide du correctif). Temps machine à part : sonde des chasseurs base et après (environ 15 min chacune), série de 100 matchs (environ 10 à 15 min), suite complète (environ 6 min).

**Durée réelle** (21/12/2026) : environ 4 h de travail effectif (analyse 75 min, développement 40, tests 30, intégration et vérifications 95) contre 3 h estimées (+ 33 %) : sonde d'attribution M1 avec règle d'éligibilité de la base (environ + 30 min) ; trois gardes hors bande, avis de Fred, correction de la lecture DC et DEC-215 (environ + 40 min). Temps machine à part : environ 1 h 45 (deux sondes M1, série, sonde sur le moteur corrigé, sonde du `L99`, rejeu, deux suites complètes).

## Comments

- **21/12/2026, résultat de M1** (`L188-m1-{base,apres}-100.{json,log}`, `L188-m1-analyse.log`, 100 matchs, graines 0 à 99, PC ; base `9416403c` contre `fee27bc2`) :
  - Validité (DEC-185) : empreintes 100/100 identiques des deux côtés (`L152-apres-100.json`, `L164b-apres-100.json`) ; numérateur de la sonde égal au collecteur dans les 200 matchs ; prises du contexte A 392,05 et 640,17 (± 0,5 % tenu) ; éligibilité de la base lue par le critère en ligne de l'ancienne `pass_readers`, recopié à l'identique (la fonction `reading_point` n'existe qu'à partir du `L164b`) ; 10 épisodes vérifiés à la main le 21/12/2026, après la série (réserve A1 de l'expert, passage 1 ; voir « Vérification à la main des épisodes » ci-dessous).
  - Numérateur (récupérations en 5 s après un pressing) : 174,4 → 143,2 par match (- 31,2 [- 34,7 ; - 27,7]). Par canal : L (lecture) 98,9 → 50,4 (- 48,5 [- 51,3 ; - 45,8], 155 % de la baisse) ; A (poursuite) 4,6 → 10,0 (**+ 5,4** [+ 4,7 ; + 6,2]) ; R (rôle de défense) 43,7 → 55,3 (+ 11,6) ; C - 0,8 (non significatif) ; O + 1,1.
  - MDC au-dessus de 19,8 km/h : 1 186,5 → 1 083,5 m par match (- 103,0 [- 143,6 ; - 62,5]) ; presseur - 89,9 [- 115,1 ; - 64,8], appel - 29,3, receveur visé - 13,4, lecture - 5,2 ; ballon libre en contexte A **+ 16,1** [+ 12,2 ; + 20,1].
  - Poursuites du contexte A : 624,9 par match sur 640,2 par des joueurs **non éligibles** à la lecture (couloir ou temps) ; éligibles au tirage raté 19,6 → 14,2.
  - Éligibles à la lecture par tiers d'Anticipation : - 42 % à - 44 % dans chaque tiers (loi juste du `L164b`).
  - Double comptage d'Anticipation : **non confirmé** ; le canal A fait 1,4 % (base) et 2,3 % (après) des gains du ballon par les éligibles (seuil 10 %) et son taux par éligible baisse avec Anticipation (après : 0,0051, 0,0037, 0,0025 par tiers croissant).
  - **Issue : NÉGATIVE** (critères écrits avant la série) : le canal L porte plus que toute la baisse du numérateur, le canal A monte, et les mètres MDC du rôle ballon libre en contexte A montent. La baisse des pressings récupérateurs et de la course rapide MDC du `L164b` vient de la lecture des passes devenue juste (moins d'éligibles, moins d'interceptions, moins de pressings du presseur après une perte), pas de la poursuite ; la poursuite **ajoute** des récupérations et de la course MDC. Suite (contrat) : retour au propriétaire avant tout code (question de niveau 3 de DEC-213).
- **21/12/2026, décision du propriétaire sur l'issue négative** (DEC-214, Fred niveau 3) : « A : corriger quand même ». Correctif Q2 de DEC-213 ; critère de causalité de l'issue positive sans objet ; critère d'arrêt de DEC-211 inchangé.
- **21/12/2026, clôture, passage 1** : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ (réserves non bloquantes : empreinte de `v2engine` non recalculée par le QC, contrôlée par la suite ; épisodes à la main non prouvés, traités par A1). A1 [FOND] : 10 épisodes de la sonde non vérifiés à la main (critère de DEC-213) ; corrigée (section « Résultats », « Vérification à la main des épisodes ») ; **acceptée par le propriétaire le 21/12/2026 : « Accepter A1 »**. A2 [RÉDACTION] : suite complète citée dans sa première exécution ; corrigée (première exécution et suite finale distinguées), à vérifier par l'expert au passage 2. A3, A4 : facultatives. À surveiller à la porte 2 (expert) : témoins buts en légère hausse (+ 5,9 %, + 2,3 %), course rapide générale au bord de la bande (- 4,9 %), cumul MDC - 16,6 % contre `L142`, lecture de la ligne 13 (n° 18), origine de `CHASE_RADIUS_M`, à l'écran la passe trop longue que personne ne dispute avant son arrêt.
- **21/12/2026, clôture, passage 2** : expert APPROVED (A1 et A2 du passage 1 vérifiées ; deux remarques facultatives de formulation, appliquées) ; QC VALIDÉ (passage 1, code inchangé).
- **21/12/2026, décision de clôture** : VALIDÉ (expert APPROVED au passage 2, QC VALIDÉ) ; systémique, fusion dans `main` après la porte 2 verte.
