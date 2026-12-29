# L190c: Le receveur juge s'il attaque le ballon ou s'il l'attend

**Status:** livré (29/12/2026), validé expert + QC ; règle codée, jugée, retirée : aucun code moteur gardé ; suite soumise au propriétaire (DEC-336, proposée)

**Origine :** DEC-334, validée par le propriétaire le 29/12/2026 : « A ». Dette D-137. Révise la règle du propriétaire du 25/10/2026 (`v2-socle/01` : le point « qu'il atteint le plus tôt »).

**Demande du propriétaire (29/12/2026, pendant le ticket) :** « Un receveur devrait juger s'il vaut mieux attaquer le ballon ou l'attendre selon le contexte, la pression et la qualité de la passe ».

**Le défaut :** dès que la passe part, notre receveur court au premier endroit où il peut toucher le ballon, sans regarder l'adversaire. Il vient de 3,13 m vers le passeur, le vrai de − 0,24 ; à passe égale, il se rapproche de l'adversaire de 2,51 m de plus que le vrai (`L190b`).

**Ce que fera le joueur (règle de la DEC-334) :** il reste sur la course qu'il avait au départ de la passe et prend le ballon là où elle le mène. Il règle son allure : il trottine s'il a le temps, il sprinte s'il est en retard. Si un adversaire qu'il voit peut toucher le ballon avant, il avance juste assez pour être le premier ; si aucun endroit ne le permet, il fonce comme aujourd'hui.

| Critère du propriétaire | Dans cette règle |
|---|---|
| Pression | oui : premier contact possible de chaque adversaire perçu |
| Qualité de la passe | en partie : passe trop courte ou derrière sa course, il s'adapte ; **passe lente mais qui arrive jusqu'à lui : libre, il l'attend** |
| Contexte (zone, espace, suite du jeu) | non |

**Classification :** systémique (receveur, pressing pendant une passe, gardien, bloc de surface).

**Critère d'arrêt :** étape 1, baisse prévue de l'écart sous 50 % en borne haute : pas de code, propriétaire. Étape 2 : celui de la DEC-334, inchangé.

**Découpage (Fred, niveau 3) :** cette règle d'abord, le jugement complet juste après, avant le choix du passeur. **Propriétaire, 29/12/2026 : « Je valide tes propositions »**, en réponse au tableau ci-dessous et à cet ordre, avant tout chiffre. Le critère d'arrêt de l'étape 1 reste entier. Question gardée à part : Decisions, note de plus dans ce geste.

**Jugement visé (validé par le propriétaire le 29/12/2026) :** trois choix, attaquer le ballon, l'attendre ou rester dans sa course ; un seul jugement, refait pendant toute la passe, qui compare le risque (qui y sera avant), le gain (ce qu'il pourra jouer de là) et le temps. Il peut se tromper.

| Situation | Ce qu'il ferait | Règle du `L190c` |
|---|---|---|
| Seul, bonne passe dans les pieds | il l'attend et s'oriente vers le jeu | oui |
| Seul, passe molle | il va la chercher pour ne pas perdre de temps | non, il l'attend : jugement complet |
| Défenseur dans le dos | il attaque le ballon et le protège | en partie : il avance si le défenseur peut le devancer |
| Défenseur qui vient couper | il attaque, ou lui laisse le ballon s'il arrive trop tard | en partie : il n'abandonne jamais le ballon |
| Lancé, espace devant lui | il garde sa course et prend le ballon dedans | oui |
| Dos au but, serré près de la surface | il vient au ballon et remet en une touche | en partie : il ne lit ni la zone ni la remise |

**Blocked by :** rien. **Bloque :** la partie « choix du passeur » du `L190` (il doit savoir où son partenaire prendra le ballon).

**Hypothèse (DEC-108) :** rester sur sa course, sauf menace perçue, retire au moins la moitié de l'écart de 2,51 m. Négatif : arrêt, propriétaire. Positif : résultat et découpage au propriétaire, puis étape 2. Aucun verdict : propriétaire, pas de série de plus.

**Effet attendu à l'écran, et indicateur qui le mesure (DEC-187) :** un receveur libre prend le ballon dans sa course au lieu de foncer dessus. Indicateur : rapprochement dû au receveur pendant le vol, réel − moteur, à passe égale (`L190b`).

## Étape 1 : contrat, écrit avant toute lecture

**Population :** les passes du `L190b`, sans changement. Celles reçues par un autre que le joueur visé, en profondeur, mal comprises ou en l'air gardent leur valeur du match : la règle n'y change rien. Celles qu'un des deux rejeux ne touche jamais aussi.

**Rejeu :** receveur seul, pas à pas, loi de course du moteur (`movement.step`), jusqu'au contact à portée de jambe, contre un ballon laissé libre. Deux fois :
- **témoin** : le point du moteur (`receiving_point`), pleine intensité ; il doit retrouver le match ;
- **règle** : parmi les places du ballon qu'il peut toucher depuis sa place du moment, avant tout adversaire perçu (gardien compris, premier contact possible, ni délai ni marge), la plus proche de sa course au même instant, la plus tôt à égalité ; allure qu'il faut pour y être ; aucune : comme le témoin.

Adversaires : places relevées dans le match, vraies et telles que le receveur les croit ; après la réception du match, vitesse tenue.

**Mesure qui vote :** baisse = 1 − (écart avec la règle ÷ écart avec le témoin), écart = celui du `L190b` (réel − moteur du rapprochement dû au receveur, mêmes cases, même fonction), intervalle à 95 % par matchs, mêmes tirages des deux côtés.

| Baisse | Verdict | Suite |
|---|---|---|
| borne haute sous 50 % | pas de code | propriétaire |
| borne haute à 50 % ou plus | code possible (« serré » si l'intervalle contient 50 %) | propriétaire : découpage, puis étape 2 |
| moins de 80 % de nos passes couvertes dans un des calculs, ou témoin à plus de 5 % (environ 0,13 m) de l'écart du match | aucun verdict | propriétaire |

**« Non robuste au rejeu »** s'ajoute au verdict si une des deux lectures suivantes dirait l'inverse (pas de code contre code possible) : adversaires gardant leur vitesse du départ ; passes rangées avec la durée de vol du témoin. Le seuil de 50 % ne bouge pas et le verdict non plus : un « pas de code » non robuste arrête quand même, et il est remis tel quel au propriétaire, avec les deux chiffres.

**Chiffre connu à retrouver d'abord :** écart du match voisin de − 2,51 m [− 2,60 ; − 2,42] (`L190b`, même moteur, graines neuves). Hors de [− 2,76 ; − 2,26] : aucune autre lecture avant d'en avoir la cause.

**Sans vote :** baisse avec les passes rangées selon la durée du témoin ; baisse si les adversaires lus gardent leur vitesse du départ, et si aucune menace n'est lue (plafond de la règle) ; rapprochement, déplacement vers le passeur, correction, durée, des trois façons et au réel ; part des passes où la menace avance le point, sans point valable, retard au contact, adversaires au-delà du relevé, passes à portée d'un adversaire avant lui, adversaire le plus proche, vitesse au contact ; ballons jamais touchés avec chaque façon ; dispersion du déplacement.

**Quand le vrai receveur vient-il ? (sans vote)** Ce qu'il change vers le passeur après le départ (correction), et part de ceux qui viennent de plus de 1 m, restent à 1 m près, s'éloignent de plus de 1 m ; réel, moteur et règle ; correction et parts à distance passeur-receveur égale (poids du réel) ; moins de 100 passes : non lu.

| Lecture | Classes |
|---|---|
| Adversaire le plus proche au départ | 2, 4, 6, 9 m |
| Vitesse de la passe sur ses 0,5 premières secondes | trois tiers des passes réelles |
| Sens de la passe, du passeur au receveur au départ | vers l'avant (moins de 45°), de côté, en retrait (plus de 135°) |
| Course au départ | vers le but adverse, vers son but, presque arrêté (moins de 1 m/s) |
| Tiers du terrain | les trois |
| Adversaire et vitesse | 4 m, croisé avec les trois tiers de vitesse |

**Dit d'avance :**
- Les adversaires du calcul courent vers l'ancien point, plus près du passeur : la règle les croit donc trop menaçants et fait venir le receveur. **La baisse est sous-estimée**, d'environ 4 points sur l'essai du contrôleur (427 passes, graines 21 et 22, contre des adversaires à vitesse tenue). Ce n'est pas une correction à appliquer : au jeu, l'adversaire réagira au nouveau point.
- Pour la même raison, le calcul ne dit rien des ballons coupés ni de l'espace à la réception. Seule une série du moteur changé le dira.
- L'élan (0,46 de l'écart) n'est pas traité : la règle garde la course du départ. La baisse peut donc plafonner près de la moitié.
- Après un contrôle raté, le match continue quand le rejeu s'arrête au premier contact : le témoin s'écarte alors du match, comme la règle.
- Les lectures du réel donnent des hypothèses, pas des causes ; passes réussies seulement ; « dos au but » n'est pas lisible (pas d'orientation du corps), la course au départ en est un substitut.
- La clause « sauf menace » a un appui réel si le vrai receveur vient davantage avec un adversaire à moins de 2 m, ou de 2 à 4 m, qu'à 6 à 9 m, intervalles de la correction (m) séparés. Sinon elle le perd : dit au propriétaire, sans retoucher la règle. Passes réussies seulement : celui qui n'est pas venu et s'est fait devancer manque, ce qui peut gonfler cet appui.
- Une baisse nettement au-dessus de 100 % veut dire que la règle en fait trop : dit au propriétaire.
- Le jugement complet fera parfois venir le joueur davantage : il pourra reprendre une partie du gain.

**Série :** 36 matchs, vraies notes, graines 13 200 à 13 235 (neuves), GitHub ; 20 matchs réels. **Puissance** (passes réelles, baisse plantée) : demi-largeur de 2 points à 50 %, sans le bruit propre au rejeu.

## Validation de la sonde (29/12/2026, avant la série)

`scripts/sonde_receveur_a_blanc.py`, `tests/test_sonde_receveur_a_blanc.py` (75 tests).

- **Elle ne change pas le match** : empreintes identiques avec et sans elle (graines 3, 5, 9 ; contrôleur : 21, 22, 24) ; deux exécutions identiques ; mêmes passes que le `L190b`.
- **Relecture indépendante du rejeu** (graine 6, 152 rejeux, quatre façons) : mêmes contacts, même place. Contrôleur : 244 rejeux, graine 24. Les lois du moteur (`first_touch`, `can_be_at`, `step`) sont réutilisées, pas contrôlées.
- **Verdicts atteignables sur les vraies passes du `L190b`** : baisses plantées de 0 à 100 % retrouvées.
- **73 fautes plantées, 73 vues**, un témoin intact survit. Le premier compte, 59 sur 59, était faux (données absentes des copies, deux tests toujours en échec) ; le vrai était 36 sur 59 ; tests ajoutés.
- **Contrôleur, passage 1 : `À CORRIGER`** (biais du rejeu non déclaré, témoin sans tolérance, parts brutes) ; **passage 2 : `SÉRIE POSSIBLE`**, sonde `0a828fac`.

## Résultats de l'étape 1 (29/12/2026, GitHub, `mesures/L190c-a-blanc.log`)

36 matchs (38 504 passes, 36 989 rejouées), 20 réels (9 126). Chiffre connu retrouvé : − 2,49 m [− 2,58 ; − 2,39]. Témoin à 1,4 % du match.

**Verdict déclaré : pas de code ; non robuste au rejeu.** Baisse prévue 0,466 [0,434 ; 0,497], borne haute sous 0,50. Critère d'arrêt atteint : **rien n'est codé, retour au propriétaire.**

| Lecture | Baisse |
|---|---|
| **Règle (vote)** : l'écart passe de − 2,52 à − 1,35 m [− 1,47 ; − 1,23] | **0,47 [0,43 ; 0,50]** |
| rangée avec la durée de vol du témoin | 0,52 [0,50 ; 0,54] |
| adversaires à la vitesse du départ | 0,51 [0,48 ; 0,54] |
| aucune menace lue (plafond) | 0,58 [0,54 ; 0,61] |

**Sans vote :** vers le passeur, + 3,11 m au match, + 0,99 avec la règle, − 0,24 au réel ; contact 0,29 s plus tard ; passes à portée d'un adversaire avant lui, 4 % des deux façons ; adversaire le plus proche 5,08 → 5,48 m, à 3 m ou moins 28 → 26 % (adversaires qui ne réagissent pas) ; point avancé par la menace, 27 % des passes, aucun point valable, 23 %.

**Calcul fait après lecture** (partage du `L190b` appliqué à la règle) : la part née pendant le vol passe de − 1,34 à − 0,10 m [− 0,16 ; − 0,04] ; tout le reste est de l'élan, − 1,24 m [− 1,38 ; − 1,10], la course d'avant la passe. Le seuil portait sur l'écart entier, dont 46 % était connu hors de portée ; même sans aucune menace, la règle n'atteindrait que 58 %.

**Quand le vrai receveur vient-il ?** Environ 70 % restent à 1 m près de leur course ; 78 % des nôtres viennent de plus de 1 m.

| | Correction vers le passeur, réel | Viennent de plus de 1 m |
|---|---|---|
| adversaire à moins de 2 m | + 0,05 m [− 0,18 ; + 0,34] | 21 % |
| 2 à 4 m | − 0,10 [− 0,21 ; + 0,02] | 13 % |
| 6 à 9 m | − 0,39 [− 0,56 ; − 0,26] | 9 % |
| 9 m et plus | − 0,13 [− 0,18 ; − 0,08] | 13 % |
| passe lente, adversaire à moins de 4 m | + 0,46 [− 0,02 ; + 0,74] | 25 % |
| passe lente, adversaire à 4 m ou plus | − 0,24 [− 0,36 ; − 0,12] | 11 % |
| passe rapide, adversaire à 4 m ou plus | − 0,29 [− 0,43 ; − 0,18] | 11 % |

- La clause « sauf menace » garde son appui (intervalles séparés de la classe 6 à 9 m), petit (0,3 à 0,4 m) et pas régulier.
- **Seul, le vrai receveur ne va pas chercher la passe lente** : contraire à la deuxième situation du tableau. « Lente » : tiers le plus lent des passes réelles, moins de 9,6 m/s au départ ; une passe vraiment molle est plus rare et n'est pas isolée ici.
- Sens de la passe, course au départ, tiers du terrain : effets de 0,2 m au plus.

## Étape 2 : contrat (écrit le 29/12/2026, avant la série ; DEC-335, propriétaire : « A »)

**Ce qui change :** sur une passe au sol, le receveur garde la course qu'il avait au départ de la passe et prend le ballon dedans, à l'allure qu'il lui faut. Si un adversaire qu'il perçoit peut toucher le ballon avant, il le prend plus tôt. Aucun point possible : premier contact, pleine allure, comme avant. Gardien, passe en l'air et passe en profondeur : inchangés. Remise en jeu jouée au sol : même règle.

**Où :** `anticipation.staying_point` et `anticipation.meeting` ; un seul rendez-vous par pas, calculé dans la boucle du match avant la défense (`ball.meeting`), rendu par `receiving_point` à tous ses lecteurs (receveur, défense, attaque de la surface, gardien, orientation du corps).

**Classification :** systémique (receveur, pressing pendant la passe, gardien). Fusion avec la phase 4, jamais avant sa porte.

**Critère changé après lecture :** « écart entier à − 1,25 m » ne vote plus. Le seuil de l'étape 1 portait sur l'écart entier alors que l'élan, 46 %, était connu hors de portée (erreur de Fred) ; accepté par le propriétaire. La moitié de l'écart entier reste due à la clôture du `L190`.

Moteur changé contre `c1aeb3e0`, cloud (GitHub), graines 0 à 99, appariées ; réel : relevé local des 20 matchs. Bande : max(5 % ; 1,96 × erreur type).

| | Critère | Tenu si | Prévu à blanc |
|---|---|---|---|
| C1 | écart de correction (réel − moteur, à passe égale) | à 0,67 m de 0 au plus du côté négatif, borne la plus éloignée comprise | − 0,10 |
| C2 | correction vers le passeur (moyenne) | borne haute à + 1,46 m au plus | + 1,07 |
| C3 | réceptions avec un adversaire à 3 m ou moins | baisse établie (intervalle à 95 % sous 0) | 28 → 26 % |
| C4 | écart entier | rapproché de 0, établi | − 2,5 → − 1,35 |
| G1 | passes perdues, par passe | pas de hausse hors de la bande | non prévu |
| G2 | contrôles ratés du receveur visé, par passe | pas de hausse hors de la bande | non prévu |
| G3 | batterie de 12 lignes | aucune alerte confirmée | non prévu |
| G4 | ligne 2 de la porte 3, contre 2,493 (100 à 199 : 2,533) | + 5 % au plus, écart moyen | non prévu |
| G5 | gardes des dettes, « 99 contre 11 », suite complète | tenus | |

- **Un manqué est rejoué sur les graines 100 à 199** (jouées dans le même envoi, lues seulement en cas d'alerte ou de manqué). Confirmé : retrait du code, propriétaire, pas de seconde version, aucun délai ni marge ajouté à la menace.
- **C1 dépassé** (borne basse au-delà de + 0,67 m) : le receveur en fait trop ; propriétaire.
- **C3 est le vrai juge** : l'espace du receveur. Confiance faible, la défense réagit au nouveau point.
- **G3** : règle commune. Buts, tirs, face-à-face : témoins, jamais un réglage de volume.
- **Sans vote** : élan, durée du vol, vitesse au contrôle, contrôles tentés par passe, part des pas avec un rendez-vous, espace au départ et à la réception, nombre de passes, 8 lignes de défense, dérive contre la porte 1, écran (`ECRAN-01`).
- **Non relevé** : réussite prévue des passes contre obtenue (demandée par Fred), faute de prévision écrite dans l'action jouée ; les passes perdues (G1) en tiennent lieu. La table du risque de passe n'est pas retouchée.
- **Validité** : empreintes de la base égales à celles du `L205` (même moteur) ; quatre matchs rejoués à l'identique ; sondes neutres.
- **Déjà vu avant la série** : 143 passes de contrôle (graines 4 et 7, quelques minutes de jeu) : le receveur du match suit le rejeu de la règle dans 85 % des cas ; aucun critère lu.

### Sonde de l'étape 2 et sa validation

`.scratch/v2-realisme/mesures/l190c_sonde.py` (`course190` dans `l106_releves.py`) : le relevé des passes du `L190b`, plus les contrôles du receveur visé. Passe perdue (G1) : premier porteur adverse, ou ballon mort. Contrôle raté (G2) : raté du receveur visé avant qu'un joueur ne tienne le ballon.

- **Neutre** : graine 11, cinq minutes de jeu, les six sondes ensemble : match identique au match sans sonde, chaque relevé identique à la sonde seule.
- **Tests** : 21 pour la lecture, 26 pour la règle dans le moteur. Erreurs plantées exprès : 46 sur 46 attrapées, le témoin survit.
- **Règle de la sonde à blanc et règle du moteur** : mêmes points et mêmes allures sur 150 situations tirées au sort.

### Contrôle de la sonde (`simulafoot-test-advisor`, 29/12/2026) : SÉRIE POSSIBLE

Ajouts qu'il demande, écrits avant la série :

- **C3 et passes perdues** : une passe serrée coupée par l'adversaire sort du compte de C3. Relevé en plus, sans vote : réceptions libres (adversaire à plus de 3 m) par passe tentée, appariées. Si C3 est tenu sans que cette part monte, on ne dit pas « l'espace a augmenté » : présenté au propriétaire.
- **Base à retrouver**, à 10 % près : écart de correction − 1,35 m, correction vers le passeur + 3,12 m, écart entier − 2,5 m ; ligne 2, lignes 4 et 17 et empreintes du `L205`. Sinon : relevé à revoir, aucune conclusion.
- **Sens de la comparaison** : part des pas avec un rendez-vous nulle dans « avant », moteur `c9614606c570ec73`.
- **Puissance de C3** : ± 0,5 point environ sur 100 matchs, pour 2 points prévus.
- **Manqué puis tenu au rejeu** : compte comme tenu, avec les deux chiffres au rapport.
- **Couverture** sous 80 % des passes : C1 et C4 illisibles, comme à l'étape 1.

## Résultats de l'étape 2 (29/12/2026, GitHub, `mesures/L190c-serie.log`) : règle retirée

Moteur changé `5cd9386dd23591e6` (révision `e4a1f4a5`, branche `mesure/L190c-2`, où le code reste lisible) contre `c9614606c570ec73`.

**Validité.** Base identique au `L205` (empreintes, 200 matchs sur 200 ; ligne 2 : 2,505 et 2,515) et aux chiffres connus de la sonde (correction − 1,35 m, venue vers le passeur + 3,11, écart entier − 2,51). Quatre matchs rejoués à l'identique.

| | Critère | Graines 0 à 99 | Graines 100 à 199 | Lecture |
|---|---|---|---|---|
| C1 | écart de correction (m) | − 1,35 → + 0,06 [− 0,00 ; + 0,12] | − 1,34 → + 0,07 [+ 0,01 ; + 0,12] | tenu |
| C2 | correction vers le passeur (m) | + 3,11 → + 0,94 [+ 0,91 ; + 0,96] | + 3,13 → + 0,95 [+ 0,93 ; + 0,97] | tenu |
| **C3** | **réceptions avec un adversaire à 3 m ou moins** | **30,3 → 38,3 %** (+ 26 % [+ 25 ; + 28]) | **30,1 → 38,2 %** (+ 27 % [+ 25 ; + 29]) | **manqué, confirmé** |
| C4 | écart entier (m) | − 2,51 → − 1,60 | − 2,49 → − 1,59 | tenu |
| G1 | passes perdues, par passe | 11,3 → 10,0 % | 11,1 → 10,2 % | tenu |
| G2 | contrôles ratés du receveur visé, par passe | + 1,7 % [− 1,9 ; + 5,3] | + 4,2 % [+ 1,0 ; + 7,5] | tenu, de peu |
| **G3** | **batterie** | compacité + 8,0 %, pressings récupérateurs − 10,4 %, couverture du presseur − 14,5 % | + 8,2 %, − 8,6 %, − 14,8 % | **trois alertes confirmées** |
| G4 | ligne 2 de la porte 3 | 2,369, − 5,0 % contre 2,493 | 2,346, − 7,4 % contre 2,533 | tenu |
| G5 | « 99 contre 11 » | 94 tests passés | | tenu ; suite jouée avec la règle : 4 échecs, non corrigés car règle retirée ; gardes des dettes non jugées |

**Verdict : règle retirée** (DEC-335), moteur rendu à l'identique (`c9614606c570ec73`). Pas de seconde version sans décision écrite du propriétaire.

**Sans vote** (200 matchs, mêmes sens) : écran, course inutile après une passe + 33 %, attaquant laissé seul + 1,1 à 1,3 point, les deux dégradés ; tirs − 10 %, face-à-face − 18 à − 21 %, buts dans la bande ; vitesse du receveur au contrôle 3,34 → 1,86 m/s ; réceptions libres par passe tentée − 10 % ; espace au départ 7,79 → 8,15 m, à la réception 4,96 → 4,71 m ; les huit lignes de défense vertes. **Élan** (course d'avant la passe, hors de portée de la règle) : écart au réel − 1,16 → − 1,65 m (− 1,15 → − 1,66) ; c'est pourquoi l'écart entier ne gagne que 0,9 m quand la correction en gagne 1,4. Dérive contre la porte 1 : non lue, la règle étant retirée.

**Pourquoi elle échoue : cause non établie** (calculs faits après lecture ; la règle change elle-même la durée et la longueur des passes, donc des associations, pas des preuves). Réceptions serrées : 30,2 % avant, 38,2 % après.

| À répartition égale de | Taux d'avant sur les passes d'après | Taux d'après sur les passes d'avant |
|---|---|---|
| durée | 35,6 % | 37,8 % |
| durée et espace au départ | 38,5 % | 34,0 % |
| longueur | 31,5 % | 37,2 % |
| longueur et espace au départ | 32,2 % | 36,0 % |

- **Ballon plus long à arriver** (1,31 → 1,62 s, réel 1,29 ; passes de 13,1 → 15,6 m) : explique de 0,4 à 5,4 points sur 8 selon le sens du calcul, durée seule. Le relevé ne la désigne pas.
- **Premier, même de justesse** : la règle demande seulement de toucher le ballon avant l'adversaire (DEC-334, précision 3) ; elle accepte par construction un adversaire à 1 ou 2 m. Part dans la hausse non mesurée. À longueur et espace égaux, la règle ajoute 5,8 à 6,0 points sur 8. Ajouter une marge serait un réglage après lecture : exclu.
- Avant la règle, la durée était déjà la vraie : ni l'une ni l'autre n'explique le manque d'espace d'origine (D-137).

**Le calcul à blanc s'est trompé de sens sur C3** (28 → 26 % prévu) : les adversaires y gardaient leur course du match. Un rejeu du receveur seul ne juge pas l'espace.

**Ce qui reste au dépôt** : les deux sondes, leurs tests, les relevés. Tests de la loi (26) retirés avec elle ; ils sont dans `e4a1f4a5`.

**Suite complète sur l'état final (règle retirée)** : 6 010 passés, 0 échec, 0 ignoré (29 min 36) ; puis 4 tests ajoutés à la revue, fichier rejoué : 6 014.

**Avec la règle, avant le retrait** : la suite complète jouée avec la règle donnait 6 033 passés et 4 échecs : la série courante des gardes (attendu) et trois tests de sondes dont la graine ne convenait plus (six minutes sans tir, une case d'une seule lecture, un gardien taclé).

## Suite proposée (Fred, niveau 3, soumise au propriétaire : DEC-336)

- **Règle close** : pas de second essai, pas de marge ajoutée après lecture. La part du vol de D-137 reste une dette, relue à la porte 4.
- **Choix du passeur maintenant** (ordre de la DEC-335), dans un lot qui code : base et calcul à blanc en première étape, pas de nouveau ticket de mesure seule. Règle et constantes soumises au propriétaire avant le code.
- **Vitesse du ballon** : dette D-138, porteur proposé `L161` (même formule).
- **Première version de Fred, retirée avant d'être soumise** : vérifier d'abord la vitesse des passes sur le réel, puis rejuger la règle. Elle reposait sur un seul sens du calcul (réserve A1 de l'expert).
- **DEC-256** : `L45a`, `L190a`, `L190b` et ce ticket n'ont gardé aucun code ; la question « course du receveur » s'arrête ici, en dette. Aucun ticket créé.

## Points à vérifier à l'écran

Aucun : le jeu n'a pas changé.

## Décisions de Fred

- **DEC-334, précisions (niveau 2)** : course du départ figée ; allure nécessaire ; gardien adverse compté ; un seul point, calculé avant la défense ; rejeu jusqu'au contact à portée de jambe.
- **DEC-334, demande du propriétaire (niveau 3, soumise)** : la règle comme première brique, le jugement complet juste après et avant le choix du passeur. Rejetés : une valeur unique par point dès maintenant (courbe et poids à inventer, note du jugement non choisie) ; un départage entre points proches (tolérance sans origine).

- **DEC-336 (niveau 3, soumise)** : règle retirée et close ; choix du passeur ensuite ; vitesse du ballon en dette.

## Estimation

| | Étape 1 | Étape 2 |
|---|---|---|
| Analyse, contrat | 25 min | 30 min |
| Développement | 35 min | 60 min |
| Tests | 25 min | 50 min |
| Vérifications, clôture | 35 min | 90 min |
| **Total** | **2 h** | **3 h 50** |

Au-delà de 4 h en tout : découpé en deux étapes avec arrêt entre elles, dans un seul ticket (DEC-256, pas de quatrième ticket de mesure sans code sur cette question). Confiance : moyenne pour l'étape 1, faible pour l'étape 2. Machine à part : série de l'étape 1, environ 10 min ; étape 2, environ 2 h de séries et 28 min de suite complète.

Durée réelle : environ 2 h 30 de travail effectif pour les deux étapes contre 5 h 50 (− 57 % ; approchée, déduite de l'horloge). Écart : règle retirée, donc ni cartes, ni registre, ni documentation du moteur à écrire ; sondes du `L190b` reprises. Machine à part : série de l'étape 2, 50 min ; deux suites complètes, environ 30 min chacune ; « 99 contre 11 », 15 min.

## Comments

- 29/12/2026, passage 1 : expert `APPROVED_WITH_RESERVATIONS` (A1, FOND : cause « ballon trop lent » lue dans un seul sens du calcul ; A2 à A4, RÉDACTION) ; contrôle qualité `REFUSÉ` (couverture de 80 % et dépassement de zéro non appliqués par le script de lecture, sans effet sur la série).
- 29/12/2026, passage 2 : expert `APPROVED`, réserves levées par correction, aucune à faire accepter ; contrôle qualité `VALIDÉ`. Lecture de C1 et C4 alignée sur le contrat après la série, série relue, mêmes chiffres. Clôture `VALIDÉ`.
