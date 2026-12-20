# L186: Déclenchement du pressing collectif sur la difficulté du receveur (lot porteur de D-37 et de D-35)

**Status:** livré (20/12/2026), validé expert + QC ; mesure seule au final (correctif retiré par sa règle, aucun fichier de `v2engine/` dans le diff) ; lancé le 20/12/2026 sur dérogation du propriétaire, voir « Lancement » ; phase 2 (défense), vague 1, rang 48 : juste avant la porte 2 (`L54`), après `L57` ; créé le 20/12/2026 sur demande du propriétaire.

**Demande du propriétaire (20/12/2026) :** « Crée dans la roadmap phase 2 le lot porteur D-37 « Déclenchement du pressing collectif sur la difficulté du receveur », phase 2, vague 1, rang juste avant L54 (après L57), documentation seule, aucun code moteur à ce stade. […] But : le pressing d'équipe ne part que si le receveur est réellement en difficulté — dos au jeu, ou temps d'arrivée du défenseur le plus proche inférieur au temps de contrôle et de jeu du receveur — et non sur toute passe en retrait. Pas de seuil de distance fixe. Ne touche ni D-36, ni la montée de 5 m, ni la limite de dernière ligne. Contrat pré-enregistré avant toute série : hypothèse, dénominateur, critères (part des lancements avec receveur en difficulté, taux de récupération dans l'épisode, 12 gardes), règle de décision ; une seule série ; retrait si échec ; pas de deuxième version. »

**Dérogation :** ce lot pressing est créé avant la porte 2 alors que la décision du 19/12/2026 disait « Pas de nouveau lot pressing isolé avant la porte 2 » : la demande ci-dessus, écrite et datée du propriétaire, vaut décision pour ce seul lot (règle 3 de l'ordre des phases).

**Origine :**
- **D-37, volet temps** (reformulée au `L184b`, DEC-170) : l'équipe passe 75,6 % de son temps de défense face à un porteur en fenêtre de pressing (borne basse réelle 17 %, DEC-168) ; passe en retrait et réception en reculant tiennent 76,0 % du temps actif (`L184`) ; l'atteinte n'en est pas la cause (`L184b`, 31,7 % hors d'atteinte) ; le déclencheur lit l'événement (le ballon recule, `v2engine/defense.py:557-559`), pas la difficulté du receveur (85,8 % des réceptions en reculant face au jeu, 50,7 % des receveurs sans adversaire à moins de 5 m).
- **`L185`** (DEC-172) : 98,5 % [98,4 ; 98,6] du temps actif ouvert par ces deux déclencheurs suit une réception découverte ; un défenseur déjà à moins de 3 m du receveur sépare les pressings qui récupèrent (17,5 % contre 14,3 %, + 3,2 points) : piste, jamais un seuil (pas de distance fixe).
- **D-35** (sortie du pressing par condition, temps mort 7,0 % du temps actif, `L184`) : acceptée en phase 2, portée par ce lot (voir « Dettes »).

**Ce que fera le joueur (si le correctif est gardé) :** quand un adversaire reçoit une passe en retrait face au jeu, avec le temps de contrôler et de jouer avant qu'un défenseur l'atteigne, l'équipe ne lance plus la course collective ; elle la lance quand le receveur reçoit dos au jeu, ou quand le défenseur le plus proche peut l'atteindre avant qu'il ait contrôlé et joué.

**Périmètre :** le déclencheur du pressing d'équipe sur passe en retrait et réception en reculant (`v2engine/defense.py:536-559`), une seule couche (registre `docs/REGISTRE_COUCHES_V2.md`). **Hors périmètre :** D-36, la montée fixe de 5 m, la limite de la dernière ligne, le contre-pressing, le contrôle raté, la durée `TRIGGER_S`, le style Pressing (`L174`, phase 5).

## Contrat (pré-enregistré à la création, 20/12/2026 ; repris au lancement, avant le code, avec Fred puis le propriétaire)

**Receveur en difficulté (définition) :** au moment où le déclencheur lirait l'événement, (a) le receveur reçoit dos au jeu (`ReceptionEvent.kind`, lu au contact), **ou** (b) le temps d'arrivée commun du défenseur le plus proche jusqu'au receveur (`movement.time_to_reach_s`, délai de réaction d'Anticipation compris) est inférieur au temps de contrôle et de jeu du receveur (temps de contrôle du moteur et temps de décision déjà calculé, `v2engine/match.py:1720`). Aucun seuil de distance, aucune constante nouvelle. Le modèle du délai (temps mort à l'arrêt ou élan gardé, dette D-44) est tranché au lancement, avant le code, en cohérence avec D-44.

**Hypothèse :** les lancements du pressing d'équipe par passe en retrait et réception en reculant visent surtout des receveurs qui ne sont pas en difficulté ; n'en lancer que sur un receveur en difficulté réduit le temps actif sans baisser le taux de récupération par épisode.

**Dénominateur :** lancements du pressing d'équipe par passe en retrait ou réception en reculant (un par épisode), 100 matchs, graines 0 à 99, PC, 18 processus ; série avant dans un worktree de la révision de base.

**Critères (déclarés avant la série, testés seuls, `bench_series --comparer --criteres`) :**
1. **Grandeur indépendante du filtre** (réserve A2 de l'expert du `L20a2`, acceptée par le propriétaire le 20/12/2026 : « Accepter A2 (Recommandé) ») : la part des lancements avec receveur en difficulté vaudrait 100 % par construction après le correctif ; elle reste mesurée sur la base (règle « base d'abord ») pour justifier le lot, mais le critère 1 est remplacé au lancement par une grandeur que le filtre ne fixe pas (part du temps passé en pressing d'équipe, ou récupérations par lancement), avec dénominateur, seuil et puissance déclarés avant la série ;
2. **Taux de récupération dans l'épisode :** ne baisse pas (bande de garde DEC-155, max(± 5 %, ± 1,96·SE apparié)) ; une hausse est attendue, jamais une cible ; calcul de puissance déclaré au lancement (DEC-148) ;
3. **Batterie fixe de 12 indicateurs** et gardes exécutables des dettes acceptées (`docs/agents/portes.md`, « Batterie de non-dégradation et gardes des dettes ») dans leur bande ; garde dure : couverture du presseur ne baisse pas ;
4. **Témoins** (règle 4 des phases 1 et 2) : buts, tirs, face-à-face, jamais une cible ; temps actif en fenêtre de pressing rapporté en information.

**Règle de décision :** les quatre critères tenus : correctif gardé, systémique, attend la porte 2. Un critère manqué : **retrait du code**, D-37 (volet temps) revient à la porte 2 avec les chiffres de la série ; **une seule série, pas de deuxième version** (décision du propriétaire du 20/12/2026). Lecture ambiguë du critère 1 : graines 100 à 199, puis le propriétaire tranche.

**Test de légitimité (`docs/AUTHORED_RULES.md`, section 2 ; DEC-113) :** au contrat, avant le code ; la condition doit être une loi branchée sur des attributs (Anticipation, Pace, Acceleration ; First Touch et Decisions pour le temps de contrôle et de jeu), sans constante de réglage.

**Classification :** systémique (déclencheur collectif ; cause dans la lecture de l'événement). **Critère d'arrêt :** règle de décision appliquée après la série unique.

## Lancement (20/12/2026)

**Dérogation à l'ordre de la phase 2 (règle 3), décision du propriétaire du 20/12/2026 :** « Oui — dérogation accordée pour L186 seul : lance-le maintenant, avant L20b2 et le reste de la phase 2. Décision écrite et datée, citée dans le ticket, valable pour ce ticket seulement (règle 3). Aucun autre lot ne se déplace. »

**Délai de réaction (D-44), décision du propriétaire du 20/12/2026 :** « pas de nouveau modèle dans L186. Le test d'atteinte utilise la définition réelle du moteur, déclarée en une ligne au ticket, et une seule définition — pas deux lois mélangées dans la même décision. Si cette définition rend le filtre intestable, tu t'arrêtes et tu me demandes ; D-44 reste portée par L164, rendez-vous porte 2. »

**Critère 1, décision du propriétaire du 20/12/2026 :** « Critère 1 remplacé avant la série par une grandeur indépendante du filtre, seuil et puissance déclarés avant (réserve A2) ; l'indicateur mesure l'effet attendu à l'écran (DEC-185) — ici : part du temps en pressing, lancements, récupérations, et non la simple part de lancements filtrés. »

**Lecture du moteur (avant le code) :**
- déclencheur : `DefensiveRoles._watch_triggers` (`v2engine/defense.py:555-559`), appelé à chaque `update` (`defense.py:618`) avec le vrai porteur (`ball.holder`) ; il part au premier pas où un coéquipier du porteur précédent tient le ballon, donc juste après la réception (`v2engine/match.py:1715`) ;
- temps de contrôle et de jeu du receveur : déjà calculé à la réception, `ball.next_decision_s` (`reception_delay_s(player, opponents, oriented, timed_kind)`, `match.py:1720` ; jeu à une touche : `now_s`, `match.py:1717`) ;
- atteinte, définition réelle du moteur (une seule, celle de `defense.py` : `_keep`, `defense.py:602` ; couverture, `defense.py:844` ; et du `L185`) : temps mort du délai de réaction ajouté à la course, `arrival_time_s(défenseur, point) + reaction_delay_s(défenseur)`.

## Contrat exécutable (DEC-188 : Fred niveaux 1 et 3, décisions du propriétaire du 20/12/2026 ; écrit avant le code et avant la série de base)

**Ordre de la boucle (correction de lecture de Fred) :** `_step_player` (`match.py:2278`) tourne avant `_step_ball` (`match.py:2286`) ; entre la réception (`_step_ball` du pas i) et le déclencheur (`defense.update` du pas i+1, `match.py:2264`), aucun joueur ne bouge : seul `_orient` a pu tourner le receveur, et l'horloge a avancé de 0,1 s ; la vitesse du ballon est remise à zéro à la réception (`match.py:1725`).

**Effet attendu à l'écran (DEC-187), une ligne :** sur une passe en retrait ou une réception en reculant, reçue face au jeu sans défenseur capable d'arriver avant que le receveur ait contrôlé et joué, l'équipe ne part plus en course collective ; elle reste en bloc.

**Receveur en difficulté = (a) OU (b), évalué une fois, au pas du déclencheur :**
- **(a) dos au jeu** = la définition du moteur pour la durée du contrôle, `timed_kind` (`match.py:1697-1699`) : `DOS_AU_JEU` si contrôle à l'aveugle (`reception.blind_reception` : ballon à plus de 90° du cap d'un joueur non lancé), sinon `reception.reception_type` (corps à plus de `BACK_MIN_DEG` = 120° du but adverse). Décision du propriétaire du 20/12/2026 : « Q1 — A. « Dos au jeu » = même définition que le contrôle : corps à plus de 120° du but adverse, ou ballon reçu dans le dos à l'arrêt, gardé au moment du contact. Réutiliser la définition existante, écrite au ticket avant la série ; si le 120° est une constante, le classer paramètre/définition, pas rustine. Pas de second seuil. » Classement : `BACK_MIN_DEG` (120°) et `BLIND_MIN_DEG` (90°) sont des **paramètres de définition** existants (`reception.py:21-28`, tickets 07c et 07d), réutilisés tels quels, aucun second seuil. Le type est **gardé au contact** dans l'état du ballon (couple nom du receveur, `timed_kind`), écrit seulement au contrôle réussi (`match.py:1713-1724`), remis à `None` à toute autre attribution de `ball.holder`, lu par le déclencheur seulement si le nom correspond au porteur ;
- **(b) atteint avant d'avoir contrôlé et joué** = loi du `L185`, définition réelle du moteur (une seule ; décision du propriétaire sur D-44) : min, sur les joueurs de champ de l'équipe qui défend, de `arrival_time_s(p, point) + reaction_delay_s(p)`, `point` à `TACKLE_RADIUS_M` (1,5 m, constante existante, partagée et non recopiée) du receveur sur la droite qui les joint, 0 si déjà à portée ; atteint si ce temps ≤ max(0, `ball.next_decision_s` − instant) ; sans le retranchement `reacted_s` de `pinned_from_behind` ; « ≤ » et « < » équivalents (délai ≥ 0,4 s) ;
- **limite connue de l'instrument :** le défenseur est compté comme réagissant à la réception (délai entier), pas au départ de la passe ; l'atteinte est sous-estimée (D-44, portée par `L164`, rendez-vous porte 2) ; temps restant diminué d'un pas (0,1 s), sensibilité « + 0,1 s » rapportée en information ;
- **portée :** tout lancement « passe en retrait » ou « réception en reculant », initial ou relance ; un lancement refusé ne ferme aucune fenêtre ouverte (D-35 hors périmètre). Contre-pressing et contrôle raté inchangés.

**Test d'intestabilité (critère d'arrêt de la base, décision du propriétaire sur D-44) :** sur la base, la part des lancements en difficulté sort de [5 % ; 95 %], ou une branche ((a) seule, (b) seule) est vide, ou la baisse prédite de P est inférieure à deux fois l'effet minimal détectable : arrêt, question au propriétaire, aucun code. Zone ambiguë (part entre 5 et 10 % ou 90 et 95 %, ou baisse prédite entre 2 et 4 fois l'effet minimal détectable) : retour au propriétaire avec les chiffres avant le code.

**Critères (décision du propriétaire du 20/12/2026 : « Q2 — A. Critère 1 : baisse du temps en pressing collectif et des joueurs qui suivent la course ; critère 2 : taux de récupération par lancement sans baisse ; garde : récupérations totales par match sans baisse ; retrait si l'un manque. Condition : puissance et effet minimal détectable déclarés avant la série pour les critères 1 et 2 ; dénominateurs fixés (lancements, matchs). « Sans ampleur visée » n'exempte pas du calcul de puissance. ») :**
1. **Critère 1 (verdict), deux indicateurs, les deux tenus :**
   - 1a : P = part du temps de défense de l'équipe (dénominateur D3 du `L184` : pas hors ballon mort face à un porteur adverse ou une passe adverse en vol) passée en fenêtre de pressing d'équipe ouverte ; unité : équipe-match (200 par série) ; règle : intervalle à 95 % de l'écart apparié par graine entièrement sous 0 ;
   - 1b (indicateur direct) : joueurs-secondes en suivi du pressing d'équipe par équipe et par match (somme, sur les pas de défense D3, des joueurs de champ avec `follows` vrai pendant une fenêtre ouverte) ; même règle ;
   - pas d'ampleur cible (DEC-168) ; prédiction mécanique déclarée avant la série « après » (P et 1b recalculés sur la base en ne gardant que les lancements en difficulté et les autres déclencheurs) ; baisse significative mais inférieure à la moitié de la baisse prédite : lecture ambiguë, graines 100 à 199, puis le propriétaire tranche (seuil de lecture, pas une constante du moteur) ;
   - puissance : SE apparié estimé sur la base (√2·écart-type par équipe-match / √200, corrélation supposée nulle), effet minimal détectable = 2,8·SE, déclarés au ticket avant la série « après ».
2. **Critère 2 :** taux de récupération par lancement = part des lancements (retrait ou recul, relances comprises, attribution au dernier lancement qui tient la fenêtre, comme au `L185`) après lesquels un joueur de l'équipe qui presse devient porteur avant la fin de la fenêtre ; dénominateur : lancements gardés ; non-baisse, bande DEC-155 ; puissance et effet minimal détectable déclarés avant la série « après » (SE par grappes de matchs). Épisodes en information. Ce critère est une garde, pas une preuve de meilleur ciblage (le `L185` le prédit presque mécanique).
3. **Garde des récupérations totales :** récupérations de l'équipe par match, toutes origines (changement de possession au profit de l'équipe qui défendait, hors ballon mort et remises en jeu), dénominateur équipe-match ; non-baisse, bande DEC-155 ; puissance et effet minimal détectable déclarés avant la série « après ».
4. **Batterie de 12 indicateurs et gardes des dettes** (`docs/agents/portes.md`) dans leur bande ; garde dure : couverture du presseur ne baisse pas. **Sens prédit écrit avant la série** (décision du propriétaire du 20/12/2026 : « Q4 — A. Prédiction écrite avant la série : distance à haute vitesse et hauteur du bloc en baisse, compacité incertaine ; seuils inchangés ; sortie de bande = alerte, rejeu sur 100–199, décision propriétaire ; jamais réinterprétée après coup. »).
5. **Gardes du `L185` (étape 2) reprises** (décision du propriétaire du 20/12/2026 : « Q3 — A pour l'espace dans le dos et les courses adverses dans le dos. Réserve sur le PPDA. […] Écrire avant la série le sens attendu : PPDA en hausse vers la bande réelle ; alerte seulement si sortie de bande ou baisse. ») : espace dans le dos de la défense et courses adverses dans le dos sans dégradation (bande DEC-155) ; **PPDA : sens attendu en hausse vers la bande réelle (base 6,1, repère réel 11 à 12) ; alerte seulement si sortie de bande ou baisse.**
6. **Témoins** (règle 4) : buts, tirs, face-à-face, jamais une cible ; lancements par match par classe en information (en partie fixés par le filtre).

**Sonde (Fred niveau 1, DEC-185) :** sous-classe de `l185_sonde_ballon_couvert.py` ; à chaque lancement retrait ou recul, au pas du lancement : (a) reconstitué depuis le `ReceptionEvent` du porteur au contact (`blind` → `DOS_AU_JEU`, sinon `kind`), `kind` seul en sensibilité ; (b) la loi ci-dessus ; catégories : (a) seule, (b) seule, les deux, aucune ; une touche ; déjà à portée ; porteur gardien ; sans réception. Contrefactuels P et 1b. Validation : neutralité (empreintes 100 sur 100) ; chiffres du `L185` et du `L184` retrouvés sur le moteur du `L185` (`9133a47`, le moteur a changé depuis : `f3c0d672`, `L20a1`) : 363,8 lancements par équipe et par match, H2 « et » 98,5 %, H2 « ou » 58,5 %, P 75,6 % ; correspondance `ReceptionEvent` ≥ 99 % hors « sans réception » ; au moins 10 cas vérifiés à la main (3 dos, 3 atteints, 3 ni l'un ni l'autre, 1 à une touche) ; autotest de 5 scènes ; chaque catégorie non vide. Sonde « après » : le champ gardé concorde à 100 % avec la reconstitution.

**Issues de la base (écrites avant) :** positive (testable) → code, puis série unique ; négative (intestable) → arrêt, question au propriétaire, aucun code ; ambiguë → retour au propriétaire avec les chiffres avant le code.

## Validation de la sonde (20/12/2026, DEC-185)

Sonde `.scratch/v2-realisme/mesures/l186_sonde_difficulte.py` (sous-classe du `L185` ; capture de `timed_kind` au contact par enveloppes neutres de `match.reception_type` et `match.blind_reception`). Essai de 2 matchs sur le moteur actuel : contrôle technique seulement, aucune décision (DEC-185 point 3). Autotest : 5 scènes du contrat et capture, OK.

Validation sur le moteur du `L185` (`9133a47`, worktree `C:\simulafoot-series\L186-moteur-L185`, 100 matchs, PC, 18 processus, 12,4 min ; `L186-validation-moteur-L185-100.json` et `.log`) :
- neutralité : empreintes identiques à `L185-couvert-100.json`, 100 sur 100 ;
- chiffres retrouvés à l'identique : 363,8 lancements par équipe et par match ; H2 « et » 98,5 % [98,4 ; 98,6] ; H2 « ou » 58,5 % [58,0 ; 59,0] ; P 75,6 % [75,2 ; 76,0] ;
- capture au contact trouvée 99,89 % ; correspondance avec `trace.receptions` 100,00 %, type et aveugle identiques 100,00 % ;
- chaque catégorie non vide ((a) seule 13,4 %, (b) seule 27,6 %, les deux 8,2 %, aucune 50,8 % ; une touche 48,6 % ; déjà à portée 6,5 % ; gardien 3,1 % ; sans réception 0,1 %) ;
- 12 cas vérifiés à la main (3 dos au jeu dont 2 à l'aveugle, 3 atteints, 3 ni l'un ni l'autre, 1 à une touche, 1 déjà à portée, 1 sans réception) : chaque classement suit la définition (type et aveugle au contact ; arrivée réaction comprise contre temps restant ; une touche : temps restant nul) ;
- information (moteur du `L185`) : récupération pendant la fenêtre 15,4 % (lancements gardés) contre 14,7 % (refusés) ; 27,1 récupérations par équipe et par match pendant la fenêtre des lancements refusés.

## Base (20/12/2026, moteur actuel, `469f21f6`, moteur identique à `f3c0d672`)

100 matchs, PC, 18 processus ; `L186-base-100.json` et `.log` ; empreintes identiques à `L20a3-sonde-100.json` 100 sur 100 (sonde neutre) ; capture trouvée 99,91 %, correspondance avec la trace 100,00 %.
- lancements retrait / recul : 366,8 par équipe et par match ; P 75,9 % [75,4 ; 76,3] ; PPDA 5,93 ; témoins : buts 6,26, tirs 35,6 par match ;
- catégories : (a) seule 13,3 %, (b) seule 27,1 %, les deux 8,8 %, **aucune 50,8 %** ; **en difficulté 49,2 % [48,8 ; 49,6]** (retrait 39,7 %, recul 60,9 %) ; une touche 48,5 % (en difficulté 27,3 %) ; déjà à portée 6,5 % ; gardien 3,0 % ; sans réception 0,1 % ; sensibilités : `kind` seul 4,7 % dos, « + 0,1 s » 51,4 % en difficulté ;
- **testabilité : positive** (part 49,2 % dans [10 % ; 90 %], branches non vides, baisse prédite de P / effet minimal détectable = 23,9 ≥ 4) : code, puis série unique ;
- récupération pendant la fenêtre : gardés 14,7 % [14,3 ; 15,1], refusés 14,9 % [14,6 ; 15,3] ; récupérations pendant la fenêtre des lancements refusés : 27,8 par équipe et par match ; récupérations totales 108,7 par équipe et par match.

## Seuils, puissance et prédictions (déclarés le 20/12/2026, avant le code et avant la série « après »)

Dénominateurs fixés : équipe-match (200 par série : 100 matchs, graines 0 à 99) pour 1a, 1b et la garde ; lancements retrait / recul gardés, grappes par match, pour le critère 2. Écart apparié par graine ; SE prudent = √2·écart-type / √n (corrélation supposée nulle) ; effet minimal détectable (EMD) = 2,8·SE (puissance 80 %, bilatéral 5 %).

| Indicateur | Base | Prédit (mécanique) | SE prudent | EMD | Règle |
|---|---|---|---|---|---|
| 1a P | 75,76 % | 54,75 % (− 21,0 pt) | 0,31 pt | 0,88 pt | IC 95 % apparié entièrement sous 0 ; ambigu si baisse < 10,5 pt |
| 1b suivi (joueurs-s par équipe-match) | 12 309 | 8 284 (− 4 025) | 143 | 400 | IC 95 % apparié entièrement sous 0 ; ambigu si baisse < 2 013 |
| 2 récupération par lancement | 14,8 % | 14,7 % (gardés) | 0,20 pt | 0,56 pt | pas de baisse hors bande max(± 0,74 pt, ± 1,96·SE apparié) |
| Garde récupérations totales | 108,7 | — | 1,14 | 3,19 | pas de baisse hors bande max(± 5,44, ± 1,96·SE apparié) |

Le critère 2 et la garde sont des gardes de non-baisse ; leur EMD (0,56 pt ; 3,19) est inférieur à la demi-largeur de leur bande (0,74 pt ; 5,44) : une baisse de la taille de la bande est détectable. Récupérations pendant la fenêtre des lancements refusés : 27,8 par équipe et par match, soit 5 fois la bande de la garde : la garde décide si ces ballons sont repris ailleurs.

**Prédictions écrites avant la série** (décisions du propriétaire du 20/12/2026, Q3 et Q4) : distance à haute vitesse et hauteur du bloc en baisse, compacité incertaine ; PPDA en hausse vers la bande réelle (base 5,93 ; repère réel 11 à 12), alerte seulement si sortie de bande ou baisse ; espace dans le dos et courses adverses dans le dos : sans dégradation (hausse = dégradation). Témoins buts, tirs, face-à-face : rapportés, jamais une cible.

## Résultat de la série (20/12/2026, série unique)

**Correctif mesuré** (archivé : `.scratch/v2-realisme/mesures/L186-correctif-retire.patch`, contenu de `tests/test_v2engine_reception_gardee.py` compris) : `defense.in_difficulty` et filtre dans `DefensiveRoles._watch_triggers` (passe en retrait et réception en reculant lancées seulement sur un receveur en difficulté, (a) ou (b) du contrat) ; champ `BallState.received` (type gardé au contact, posé au contrôle réussi, remis à `None` aux autres attributions du ballon) ; `TACKLE_RADIUS_M` déplacé dans `duel.py` et partagé.

**Sonde** (`L186-apres-sonde-100.json`, 100 matchs, graines 0 à 99, PC, appariée contre `L186-base-100.json`) : instrument valide après correctif (champ gardé concordant avec la reconstitution 100 %, lancements hors difficulté 0).

| Indicateur (déclaré avant la série) | Base | Après | Écart apparié [IC 95 %] | Règle | Verdict |
|---|---|---|---|---|---|
| 1a P = temps en pressing / temps de défense face à un porteur | 75,80 % | 53,90 % | − 21,90 pt [− 22,43 ; − 21,37] | IC sous 0 ; ambigu si baisse < 10,5 pt (prédit − 21,0) | tenu |
| 1b joueurs-secondes de suivi (équipe-match) | 12 309 | 8 037 | − 4 272 [− 4 424 ; − 4 119] | IC sous 0 ; ambigu si baisse < 2 013 (prédit − 4 025) | tenu |
| 2 récupération par lancement (pendant la fenêtre) | 14,79 % | 15,48 % | + 0,69 pt [+ 0,23 ; + 1,15] | sans baisse hors bande ± 0,74 pt | tenu |
| **Garde : récupérations totales (équipe-match)** | **108,73** | **100,73** | **− 8,01 [− 9,98 ; − 6,03]** | **sans baisse hors bande ± 5,44** | **échec** |
| PPDA (information, sens attendu : hausse ; garde dure : baisse) | 5,99 | 6,74 | + 0,75 [+ 0,59 ; + 0,92] | hausse attendue vers 11 à 12 | conforme |
| Espace dans le dos (m, sonde du `L185`, hausse = dégradation) | 26,96 | 27,50 | + 0,54 [+ 0,42 ; + 0,66] | bande ± 1,35 | dans la bande |
| Témoins buts / tirs par match (sonde) | 6,26 / 35,65 | 5,72 / 34,92 | — | témoins, jamais une cible | — |

PPDA : 5,93 contre 6,66 en rapport des sommes (passes adverses / actions défensives, toutes équipes), 5,99 contre 6,74 en moyenne par match ; même sens.

**Lecture :** le filtre fait ce qu'il vise à l'écran (moins de temps en course collective, moins de suiveurs, récupération par lancement gardée) mais l'équipe récupère 8 ballons de moins par match : les lancements refusés récupéraient autant que les gardés (base : 14,9 % contre 14,7 %, 27,8 récupérations par équipe et par match pendant leur fenêtre) et ces ballons ne sont pas repris ailleurs. Ce risque était écrit avant la série (« la garde décide si ces ballons sont repris ailleurs »).

**Banc** (`bench_series`, `L186-avant-100.json` contre `L186-apres-100.json`, 100 matchs, graines 0 à 99, PC ; `L186-comparaison.log`, tableau par `.scratch/v2-realisme/mesures/l186_gardes.py` ; bande DEC-155 max(± 5 %, ± 1,96·SE apparié)) :

| Indicateur | Avant | Après | Écart apparié [IC 95 %] | Bande | Dégradation | Lecture |
|---|---|---|---|---|---|---|
| 1 compacité autour du ballon (m) | 11,82 | 12,04 | + 0,22 [+ 0,14 ; + 0,30] | ± 0,59 | deux sens | dans la bande (significatif) |
| 2 distance défense-milieu sans ballon (m) | 13,95 | 13,96 | + 0,01 [− 0,03 ; + 0,06] | ± 0,70 | deux sens | dans la bande |
| 3 hauteur du bloc sans ballon (m) | 32,88 | 32,81 | − 0,08 [− 0,28 ; + 0,13] | ± 1,64 | deux sens | dans la bande |
| 4 pressings suivis d'une récupération en 5 s (part) | 0,204 | 0,189 | − 0,015 [− 0,018 ; − 0,012] | ± 0,010 | baisse | **sortie de bande** |
| 5 couverture du presseur (part) | 0,607 | 0,601 | − 0,007 [− 0,011 ; − 0,002] | ± 0,030 | baisse (garde dure) | dans la bande (significatif) |
| 6 défense préventive, possession installée : un de plus (part) | 0,883 | 0,897 | + 0,014 [+ 0,009 ; + 0,019] | ± 0,044 | baisse | dans la bande (hausse) |
| 7 tirs de l'adversaire dans les 15 s d'une perte, par match | 10,10 | 9,64 | − 0,46 [− 1,30 ; + 0,38] | ± 0,84 | hausse | dans la bande |
| 8 hors-jeu par match | 4,22 | 3,86 | − 0,36 [− 0,97 ; + 0,25] | ± 0,61 | deux sens | dans la bande |
| 9 distance au-dessus de 19,8 km/h (part) | 0,0737 | 0,0719 | − 0,0018 [− 0,0027 ; − 0,0009] | ± 0,0037 | deux sens | dans la bande (significatif) |
| 10 buts par match (témoin) | 6,26 | 5,72 | − 0,54 [− 1,22 ; + 0,14] | ± 0,68 | hausse | dans la bande |
| 11 tirs par équipe (témoin) | 17,67 | 17,37 | − 0,30 [− 1,02 ; + 0,42] | ± 0,88 | hausse | dans la bande |
| 12 gardien : face-à-face par match (témoin) | 20,69 | 19,84 | − 0,85 [− 2,00 ; + 0,30] | ± 1,15 | hausse | dans la bande |
| garde n° 18 : ballon libre, épisodes disputés par match | 478,0 | 549,1 | + 71,2 [+ 64,9 ; + 77,4] | ± 23,9 | deux sens | **sortie de bande** |
| garde n° 22 / D-41 : distance au-dessus de 19,8 km/h par joueur (m), DC | 416,6 | 392,6 | − 24,0 [− 35,6 ; − 12,4] | ± 20,8 | deux sens | **sortie de bande** |
| garde n° 4 et 17 : idem, MDC | 783,3 | 745,6 | − 37,7 [− 64,7 ; − 10,6] | ± 39,2 | deux sens | dans la bande (significatif) |
| garde du `L185` : appels dans le dos par match (courses adverses) | 83,28 | 77,47 | − 5,81 [− 8,46 ; − 3,16] | ± 4,16 | hausse | dans la bande (baisse) |

**Contre les prédictions écrites avant la série (Q3, Q4) :** distance à haute vitesse en baisse : conforme (− 2,4 %, significatif, dans la bande) ; hauteur du bloc en baisse : non observée (− 0,08 m, non significatif) ; compacité incertaine : + 0,22 m (+ 1,9 %, dans la bande) ; PPDA en hausse : conforme (sans atteindre la bande réelle) ; espace dans le dos et courses adverses dans le dos sans dégradation : conformes (l'espace monte de 0,54 m dans la bande ; les appels dans le dos baissent de 7 %, sens favorable). Trois sorties de bande hors critères (batterie 4, gardes n° 18 et n° 22) : sans rejeu sur les graines 100 à 199, le correctif étant retiré par la règle (une alerte de porte se rejoue pour décider d'un code gardé, pas d'un code retiré) ; elles disent dans le même sens que la garde que les ballons non pressés deviennent des ballons libres disputés et que les récupérations rapides baissent.

## Décision : correctif retiré (20/12/2026)

**Règle déclarée avant la série** (décision du propriétaire du 20/12/2026, Q2 : « retrait si l'un manque » ; création : « une seule série ; retrait si échec ; pas de deuxième version ») : la garde des récupérations totales est en échec ; **le code est retiré**, sans nouvelle version et sans seconde série. Ce n'est pas une décision reprise au propriétaire : la règle s'applique, il en est informé.

**Retrait :** `git checkout` de `v2engine/ball_state.py`, `defense.py`, `duel.py`, `match.py` et de `tests/test_v2engine_pressing.py` ; `tests/test_v2engine_reception_gardee.py` supprimé ; ligne « Lancer le pressing d'équipe » et mention `defense.in_difficulty` retirées de `docs/REGISTRE_COUCHES_V2.md`. Diff final : aucun fichier de `v2engine/` (clôture allégée, mesure seule). Gardés : DEC-188, DEC-189, la paire Anticipation + Teamwork et sa scène rare (indépendantes du correctif, voir ci-dessous), la sonde `l186_sonde_difficulte.py`, toutes les mesures.

**Ce que cela laisse à l'écran :** inchangé par rapport à la base : l'équipe part en course collective sur toute passe en retrait et toute réception en reculant, receveur en difficulté ou non (75,8 % du temps de défense face à un porteur en fenêtre de pressing).

**Paire Anticipation + Teamwork (DEC-189), gardée :** déclarée dans `docs/CARTE_ATTRIBUTS_V2.md` (« Paires déclarées », `tenir sa place` seulement) ; scène rare déterministe `_lane_read_on_reception` (`_LANE_SCENE`, graine 12, 0,5 s) dans `RARE_SCENES` de `tests/test_attribut_99_contre_11.py`, mutations Anticipation (`contextes`) et Teamwork (`bloc`), test `test_anticipation_et_teamwork_gardent_chacun_leur_role_sur_la_place`. **Réserve sur l'ordre :** la scène rare a été écrite pendant la série de la sonde, pas avant comme le demandait la décision du propriétaire (« avec la scène rare qui le prouve, écrite avant la série ») ; elle ne dépend pas de la série (cas préexistant, vu au `L138a`, mesure M1 : 100 % de l'effet d'Anticipation par la ligne de passe lue), ni du correctif (le filtre n'est pas appelé à l'instant de la scène) ; elle passe sur le moteur de base après le retrait.

**Étiquette de la preuve (réserve A1 de l'expert, acceptée par le propriétaire le 20/12/2026) :** **preuve post-hoc — scène déterministe (graine 12) trouvée pendant la série ; existence seulement, fréquence non revendiquée ; rôles séparés vérifiés par mutation sur moteur actuel**. La scène reste au test de non-régression ; toute future utilisation de la paire comme critère (fréquence, typicalité) exige une scène pré-enregistrée avant série ; sans effet sur le verdict du `L186` (correctif retiré sur la garde des récupérations). Décision du propriétaire du 20/12/2026 : « A, avec étiquetage obligatoire au ticket et dans la table « Paires déclarées » : « preuve post-hoc — scène déterministe (graine 12) trouvée pendant la série ; existence seulement, fréquence non revendiquée ; rôles séparés vérifiés par mutation sur moteur actuel ». L'écart d'ordre est inscrit à la leçon. La scène reste au test de non-régression. Toute future utilisation de la paire comme critère (fréquence, typicalité) exigera une scène pré-enregistrée avant série. Sans effet sur le verdict L186, qui reste retiré sur la garde des récupérations. »

## Dettes

- **D-37 (volet temps) :** portée par ce lot ; **correctif retiré, revient à la porte 2 (`L54`)** avec les chiffres de la série : filtrer les lancements sur la difficulté du receveur coupe autant de récupérations qu'il retire de pressing (− 21,9 points de temps en pressing, − 8,0 récupérations par équipe et par match) ; question ouverte : par quoi le pressing qui vise un receveur hors difficulté récupère-t-il le ballon (passe suivante interceptée, ballon libre, receveur poussé vers l'arrière) ?
- **D-35 :** acceptée en phase 2, porteur nommé ce lot, rendez-vous porte 2 (`L54`), sans code (décision du propriétaire du 20/12/2026) ; non traitée par le correctif (hors périmètre) ; revient à la porte 2 sans chiffre nouveau.
- **Non touchées :** D-36, D-34, D-38 (suivent D-36).

**Blocked by :** `L57` (rang) ; aucune dépendance de code. **Bloque :** `L54`.

## Estimation

2 h 40 au lancement (contrat repris avec Fred et le propriétaire 30 min, code 50 à 80 lignes 60 min, tests 30 min, série appariée et clôture 40 min). Confiance : faible. Machine : séries avant et après de 100 matchs (environ 10 min chacune). Aucun travail maintenant (documentation seule).

**Réel :** environ 2 h 55 (175 min) contre 2 h 40 estimées, + 9 % (dans la marge) : la validation de la sonde sur le moteur du `L185` et la paire Anticipation + Teamwork (DEC-189), non prévues, ont été compensées par un code plus court que prévu. Machine (hors total) : validation de la sonde 12,4 min, base, sonde après, banc avant et après (environ 10 à 15 min chacun), suites de tests.

**Tests après retrait (PC, 20/12/2026) :** `tests/test_attribut_99_contre_11.py` et `tests/test_gardes_dettes.py` : 32 passés (5 min 30, `-n 6`), registre `docs/agents/gardes-dettes.json` inchangé (empreinte moteur revenue à la base) ; suite complète en parallèle (`-n 18`) : **4 548 passés, 5 ignorés** (6 min 06 ; 4 546 avant le ticket, + 2 : scène rare paramétrée et test des rôles de la paire).

## Comments

- 20/12/2026, Claude : créé sur demande du propriétaire pendant la série du `L20a2` ; aucun fichier de `v2engine/`.
- 20/12/2026, Claude : série unique jouée ; garde des récupérations totales en échec ; correctif retiré par la règle déclarée, archivé ; paire DEC-189 gardée ; clôture allégée (mesure seule).
- 20/12/2026, clôture, passage 1 : expert `APPROVED_WITH_RESERVATIONS` ; QC `VALIDÉ` (journal `559de411`). A1 [FOND] scène rare de la paire écrite pendant la série, non avant : acceptée par le propriétaire le 20/12/2026 avec étiquetage (citation dans « Décision : correctif retiré ») ; A2 [RÉDACTION] commentaire de `_LANE_SCENE` sans mention du moteur retiré : corrigé ; A3 [facultatif] rejouer `test_integration_paires_et_acceptations_servent_encore` à la prochaine porte.
- 20/12/2026, clôture, passage 2 : expert `APPROVED` (A1 citée et appliquée, A2 corrigée ; facultatif : test d'intégration des paires à la prochaine porte) ; QC `VALIDÉ` (journal `1f8484a6`) ; décision de clôture `VALIDÉ`.
