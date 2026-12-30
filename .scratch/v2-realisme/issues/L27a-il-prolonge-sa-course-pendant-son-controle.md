# L27a: Il prolonge sa course pendant son contrôle

**Status:** livré (30/12/2026), validé expert + QC ; clos sans code moteur gardé : direction refusée avant le code, contrôle un peu long codé, jugé sur 200 matchs puis retiré ; phase 4 (attaque, collectif) ; premier lot du `L27` découpé, avancé en tête du chantier « circuits de jeu » (DEC-345, délégation du propriétaire du 29/12/2026, DEC-343)

**Origine :** `L190e`. Servi sur une aile, notre joueur n'y est plus que dans 46 % des cas à la fin de son contrôle, et 45 % quand il rend le ballon (réel 88 %). Pendant son contrôle il marche vers le centre du but adverse, où qu'il soit (`v2engine/cerveau.py`, `decide`). Sur 6 508 vrais contrôles, des trois cibles essayées, sa propre course est la plus proche de sa vraie place après 1,0 s (écart 1,42 m, contre 1,60 vers l'espace libre et 1,68 vers le but).

**Ce que verra le spectateur :** le joueur lancé contrôle dans sa course ; celui qui décroche contrôle en reculant ; celui qui attend reste en place. On ne voit plus tout le monde se tourner vers le but à chaque contrôle.

**What to build :**
1. Direction pendant le contrôle (ci-dessous) : vérification, calcul à blanc, code, série.
2. Contrôle continu, plus de tout ou rien (`26a`), avec D-139 : contrat et série à part, écrits après la lecture du premier.

**Dettes portées :** D-139 (second changement). Lues sans être closes : D-77 (seuils de la DEC-247 non lus), D-59, D-135.

**Classification :** systémique. **Critère d'arrêt :** ci-dessous.

**Blocked by :** aucun. **Bloque :** la règle du passeur (DEC-347 ; la largeur, D-141, reste en dette).

## Règle à coder (Fred, niveau 3, DEC-345)

- **Quand** : ballon en cours de contrôle (`ball.receiving`), joueur de champ. Gardien, durées de contrôle et contrôle orienté inchangés.
- **Cap** : direction de sa vitesse au début du contrôle, tenue jusqu'à la fin. Moins de 0,5 m/s : pas de cap, il reste sur place (seuil sous lequel `movement.step` ne lit déjà plus la direction de course).
- **Cible** : sa place + cap x 10 m (`DRIBBLE_REACH_M`). Si le point à 2 m (`DRIBBLE_STEP_M`) sort du terrain, la part du cap qui sort est retirée : il longe la ligne ; s'il ne reste rien, il s'arrête.
- **Allure** : 40 % (`RECEPTION_SPEED_FACTOR`), inchangée.
- Aucune constante nouvelle, aucun attribut lu, aucun tirage, aucune règle de poste ni de côté. La cible « but » est remplacée : pas de couche de plus.

## Contrat du premier changement (30/12/2026, avant toute lecture de Metrica ou d'un calcul à blanc pour cette forme)

**Forme choisie après lecture** : elle l'a été sur les 20 matchs SkillCorner, qui ne votent donc plus. **Hypothèse :** la cible « centre du but » cause l'essentiel de la sortie de l'aile entre la réception et la fin du contrôle.

**Avant le code** (`scripts/sonde_course_controle.py`, qui joue exactement la forme à coder)
- **A1b, deux vrais matchs jamais lus** : Metrica Sports, matchs 1 et 2, tous les joueurs suivis. Passes reçues par un joueur de champ, possession du receveur d'au moins 1,0 s ; passes de la tête et étiquetées en l'air écartées, les autres passes hautes ne se distinguent pas. Même calcul qu'au `L190e` : 1,0 s de `movement.step` depuis sa vraie place et sa vraie vitesse, notes à 55. **Vote** : écart (course) − écart (but) sous 0 dans **chacun** des deux matchs, au point, **et** intervalle à 95 % des deux réunis entièrement sous 0, par tirage de receveurs (deux matchs ne permettent pas un tirage par matchs : intervalle trop étroit, déclaré).
- **A2, portée** (lue seulement si A1b passe) : 36 matchs, graines 12416 à 12451 ; chaque contrôle rejoué à côté. **R** : parmi les joueurs sur une aile à la réception, part encore sur l'aile en fin de contrôle. **Vote**, au point : R rejoué au moins à mi-chemin entre le moteur et la part réelle quand le joueur rend le ballon. Validité : 0,675 / 0,462 / 0,454 et 0,972 / 0,879, à 0,001 près ; contrôle rejoué vers le but, R à 2 points près. Sans vote : R selon que le receveur est rentré vers l'axe ou non pendant la passe (D-137).
- **Un point manqué** : pas de code pour la direction, question close au `L27`, pas de troisième forme ; le ticket passe au `26a`. Si A2 échoue par les seuls joueurs rentrés pendant la passe, la cause nommée est la course d'arrivée (D-137) ; sinon, cause non établie.
- **Limites** : le réel n'est lu que sur 1,0 s, nos contrôles durent 1,5 s en médiane ; en A2 les adversaires suivent le porteur du match, A2 refuse mais ne valide pas.

**Contrôle de sonde (30/12/2026, avant lecture) : `SÉRIE POSSIBLE`** pour A1b et A2.
- **Puissance d'A1b** : 440 et 474 contrôles, 26 et 23 receveurs. Demi-intervalle de course − but : 0,12 m, 0,14 m, 0,09 m réunis ; un écart de 0,13 m est vu 8 fois sur 10 (un peu optimiste : tirage par receveurs). SkillCorner donnait 0,25 m.
- Calage vérifié : à l'image de réception, receveur à 0,21-0,23 m du ballon en médiane. 72 réceptions sur 933 suivent directement un coup de pied arrêté (30 touches), non retirées.
- Le code devra lire la vitesse au même instant que la sonde : au contact.

**Série** (avant / après, graines 0 à 99, GitHub ; manqué ou alerte rejoué sur 100 à 199)
- **C1** : R au moins à mi-chemin, hausse établie.
- **C2** : part des contrôles où le joueur perd 0,5 m de terrain ou plus en 1,0 s : hausse établie, et pas établie au-dessus du réel (22 %).
- **C3** : part des passes au sol jouées depuis une aile (base 11,7 %, réel 42,8 %) : hausse établie, sans niveau visé.
- **Gardes** : passes au sol qui reculent de 10 m ou plus, pas de hausse établie (la plus exposée) ; ballons perdus par le receveur, dans la bande max(5 % ; 1,96 x erreur type) ; ballons emmenés hors du terrain par le porteur, pas de hausse établie ; batterie, ligne 2 (+ 5 % contre 2,493, puis 2,533), dettes, « 99 contre 11 ».
- **Témoins** : D-59, D-77, D-135, D-139, buts, tirs, face-à-face, effet écran, effet par tranche de First Touch (un contrôle plus long prolonge la course plus longtemps : cumul R1 à diagnostiquer).
- **Arrêt** : C1, C2 ou C3 manqué et confirmé, ou garde non tenue : retrait, leçon, passage au `26a`.

## Résultat du premier changement (30/12/2026) : forme juste au réel, refusée dans nos matchs, pas de code

**A1b, Metrica** (`mesures/L27a-metrica.log`) : tenu. Écart à la vraie place après 1,0 s, course − but : − 0,294 m [− 0,418 ; − 0,187] et − 0,307 [− 0,459 ; − 0,172] ; réunis − 0,301 [− 0,385 ; − 0,210] (1,300 contre 1,600 m, 914 contrôles).

**A2, calcul à blanc** (`mesures/L27a-a-blanc.log`, branche `mesure/l27a-blanc`, 36 matchs, validité tenue ; témoin à − 1,9 point pour 2 admis) : **manqué, dans le sens contraire**.

| Sur l'aile à la réception, encore sur l'aile en fin de contrôle | Moteur | À blanc, course |
|---|---|---|
| Tous | 68,7 % | 63,2 % (− 5,5 points [− 6,5 ; − 4,5]) ; il fallait 79,2 |
| Rentré vers l'axe pendant la passe (4 224 joueurs) | 61,2 % | 49,7 % |
| Non rentré (2 378 joueurs) | 82,0 % | 87,2 % |

- L'échec vient des seuls joueurs rentrés pendant la passe : **la cause nommée est la course d'arrivée vers le ballon (D-137)**, comme prévu au contrat. Chez ceux qui ne rentrent pas, la course tient mieux l'aile.
- Donc pas de code pour la direction, question close au `L27`, pas de troisième forme. La règle du receveur (`L190c`) reste fermée par le propriétaire (29/12/2026) : elle n'est pas rouverte ici ; le fait est porté à D-137.

## Contrat du second changement : un contrôle réussi peut laisser le ballon à un pas (30/12/2026, avant toute lecture corrigée ; Fred, niveau 3, DEC-346)

**Aujourd'hui** : un contrôle réussi colle toujours le ballon au pied, hors de portée de l'adversaire. **Ce que verra le spectateur :** le ballon parfois à un pas du pied, que le joueur va chercher ; marqué de très près, il se le fait prendre ; seul, rien ne lui arrive.

**Règle.** Contact au pied ou au corps d'un joueur de champ (`attempt_control`) ; gardien, tête et jeu en une touche inchangés.
1. Écart gaussien autour du pied : p = chance de contrôle actuelle, R = `RECEIVER_REACH_M` (portée de jambe) ; écart-type σ = R / √(−2 ln(1 − p)) ; distance σ·√(−2 ln(1 − u)), u étant le tirage actuel ; direction uniforme (un tirage de plus).
2. Au-delà de R : contrôle raté, inchangé, et exactement aussi fréquent qu'aujourd'hui.
3. En deçà : le ballon est posé là, le joueur va le chercher, durée de contrôle inchangée.
4. Tant qu'il ne l'a pas rejoint, un adversaire apte strictement plus près que lui le rend libre.
Aucune constante nouvelle, aucune lecture d'attribut de plus (First Touch, Composure, gêne et vitesse du ballon entrent par p, une fois). Forme gaussienne non vérifiée au réel. Cumul à lire : First Touch faible rate plus, contrôle plus longtemps, et laisse le ballon plus loin.

**Classification :** systémique. **Hypothèse :** recevoir serré ne coûte rien parce que le ballon contrôlé est toujours hors de portée.

**Biais corrigé d'abord** : au `L190d`, nos contrôles ratés sortaient du compte. Ici, une réception est le premier contact, réussi ou raté.

**Avant le code** (`scripts/sonde_controle_serre.py`, moteur inchangé, une seule lecture) : 36 matchs neufs (graines 12452 à 12487), 20 vrais.
- **Validité** : ancienne définition sur les graines du `L190d` (12380 à 12415) : perdu par lui-même 2,5 / 2,1 / 1,7 / 1,5 / 1,6 % ; sinon arrêt. Suivi « ballon perdu » testé (tir, faute obtenue, 5,0 et 5,1 s, contrôle raté), comme le demande D-139.
- **B1, prémisse** : excès « perdu par lui-même dans les 5 s », adversaire à 0-3 m moins 12 m et plus **à la réception**, réel − moteur entièrement au-dessus de 0 aux images − 2, 0 et + 2. Sinon : pas de code.
- **B2, portée** : règle rejouée à côté ; ballons rendus libres à 0-3 m et pas déjà perdus par lui-même, tous supposés perdus, au moins la moitié de l'écart restant avec le réel à 0-3 m, au point. Sinon : pas de code.
- **Sans vote** : passe suivante, plus tard, contrôles ratés, tranches de First Touch.
- **Amendement (30/12/2026, avant toute lecture ; contrôleur : `À CORRIGER`, quatre points, corrigés)** : (1) rien à combler à 0-3 m : pas de code. (2) B2 est une estimation, biaisée dans les deux sens : tous les ballons libres supposés perdus la gonflent ; les adversaires, qui suivent le porteur du match et non le ballon posé à côté, la réduisent. Un refus de B2 ne prouve pas que la règle ne suffirait jamais. (3) Au réel, un contrôle totalement raté peut ne pas être compté comme une réception : pertes réelles plutôt sous-estimées ; B1 en devient plus sévère, **B2 plus facile**. Seuls les receveurs vus par la caméra comptent. (4) Puissance : 1 431 vraies réceptions à 0-3 m (image 0), demi-intervalle de l'excès réel 1,6 à 1,9 point ; un écart de 2,5 à 3 points est vu 8 fois sur 10 (estimé) ; l'ancienne définition donnait environ 7.

**Série** (avant / après, graines 0 à 99 ; manqué ou alerte rejoué sur 100 à 199)
- **C1** : perdu par lui-même, adversaire à 3 m ou moins à la réception : hausse établie, au moins la moitié de l'écart comblée. **C2** : même part pas établie au-dessus du réel ; à 8 m et plus, pas de hausse établie. **C3** : ballon gardé 5 s, écart entre 12 m et plus et 0-3 m : hausse établie vers le réel.
- **Gardes** : contrôles ratés pour 100 passes visées dans la bande max(5 % ; 1,96 x erreur type) ; face-à-face et tirs adverses dans les 15 s d'une perte, pas de hausse établie au-delà de la bande (la plus exposée) ; batterie, ligne 2, dettes, « 99 contre 11 ».
- **Témoins** : D-75, D-76, D-77, D-135, buts, tirs, passes en retrait, effet écran, First Touch.
- **Arrêt** : B1 ou B2 manqué, pas de code ; C1 à C3 manqué et confirmé, ou garde non tenue, retrait ; **pas de seconde forme**. D-139 reste alors en dette, et le chantier passe au lot de largeur (D-141).

## Second changement : calcul à blanc tenu, règle codée (30/12/2026, `mesures/L27a-controle-serre.log`)

Validité tenue (cinq valeurs du `L190d` redonnées). 36 matchs neufs, 20 vrais ; branche `mesure/l27a-serre`.

| Perdu par lui-même dans les 5 s, adversaire à la réception | Moteur | Réel | Rendu libre à blanc, en plus |
|---|---|---|---|
| 0-3 m | 4,4 % | 10,4 % | 6,5 |
| 3-5 m | 3,4 % | 5,4 % | 0,9 |
| 5-8 m | 2,8 % | 2,7 % | 0,3 |
| 8-12 m | 2,2 % | 0,9 % | 0,0 |
| 12 m et plus | 1,0 % | 0,1 % | 0,0 |

- **B1 tenu** : excès réel − moteur + 6,9 points [+ 5,0 ; + 8,9] ; + 7,4 à − 2 ; + 6,0 à + 2.
- **B2 tenu** : 6,5 points rendus libres à 0-3 m pour 6,0 [4,3 ; 7,7] à combler (3,0 demandés).
- Sans vote : First Touch ne gradue presque pas la part rendue libre (6,2 / 6,9 / 7,1 % sous 60, de 60 à 74, 75 et plus) ; sous 60, le joueur perd déjà plus par lui-même (7,4 contre 3,8 et 4,0 %).

**Code** (`possession.control_gap`, `match._leave_ahead`, `_long_control_lost`, `BallState.long_control`, `cerveau.decide`) : règle de la fiche. Deux écarts de forme, sans effet sur la loi : la distance est tirée après la réussite, sachant qu'elle est réussie (même loi, vérifiée contre la sonde) ; l'adversaire est lu à partir du pas qui suit le contact (0,1 s). Événement tracé : « touche longue », détail « contrôle ».

**Série de jugement** : graines 0 à 99, GitHub ; moteur d'avant `759ce32f` (identique au `L205`). `scripts/sonde_controle_serre.py juger` (C1 à C3, contrôles ratés) ; banc, trace, ligne, alignement, écran et gardes comme au `L205`. Le relevé « perdu par lui-même » et le banc jouent des affiches différentes : séries séparées.

**Précisions avant lecture** (contrôleur, `SÉRIE POSSIBLE`, 30/12/2026) : (1) garde des contres : la ligne 7 de la batterie lit les tirs adverses dans les 15 s d'une perte ; la ligne 12, **tous** les face-à-face du match ; les grosses occasions adverses dans les 15 s d'une perte sont données sans vote. (2) Garde des contrôles ratés : part des premiers contacts sur passe au sol, moyenne par match, et non « pour 100 passes visées ». (3) C1 à C3 ne lisent que les passes au sol ; environ la moitié des ballons rendus libres (estimé, non relevé) suivent un autre ballon (interception, passe haute, remise), lus par la batterie seulement. (4) Rejeu sur 100 à 199 : il faudra aussi un « avant » de la sonde.

### Série de jugement, graines 0 à 99 (30/12/2026, branche `mesure/l27a-jugement`) : points manqués, rejeu prévu au contrat

| Point | Avant → après (réel) | Écart | |
|---|---|---|---|
| C1, perdu par lui-même à 0-3 m | 4,6 → 8,0 % (10,4) | + 3,4 points [+ 3,0 ; + 3,7] | tenu |
| C2, à 0-3 m, pas au-dessus du réel | 8,0 contre 10,4 % | − 2,4 [− 4,1 ; − 0,7] | tenu |
| C2, à 8 m et plus, pas de hausse établie | 1,9 → 2,2 % (0,6) | + 0,3 [+ 0,0 ; + 0,6] | **manqué, de justesse** |
| C3, ballon gardé 5 s, écart entre 12 m et plus et 0-3 m | 8,4 → 9,8 points (22,7) | + 1,4 [− 0,5 ; + 2,8] | **manqué** |
| Contrôles ratés | 3,59 → 3,61 % | dans la bande | tenu |
| Batterie, 12 lignes | aucune alerte ; tirs adverses dans les 15 s 8,48 → 8,01 | | tenu |
| Ligne 2 de la porte 3 (plafond 2,618) | 2,505 → 2,780 | + 11,0 % | **dépassé** |
| Dettes : ballons libres disputés | 125 → 164 par match | + 31,1 % | **hors bande** |
| Dettes : course rapide DC, MDC | − 4,7 %, − 6,7 % | bande ± 5 % | DC tenu, **MDC hors bande** |

Témoins : buts 6,89 → 5,47, tirs par équipe 18,1 → 14,1, face-à-face 15,5 → 12,9 ; pressings récupérateurs 16,0 → 18,9 % (D-82) ; **sans vote, grosses occasions adverses dans les 15 s d'une perte 28,4 → 34,9 (+ 22,7 %)**. Effet écran : dans la bande. Relevés : `L27a-jugement.log`, `L27a-batterie.log`, `L27a-ecran.log`, `L27a-gardes.log`.

**Rejeu** sur les graines 100 à 199, avant et après, mêmes lectures (ligne 2 contre 2,533) : un point manqué deux fois, ou une garde non tenue deux fois, et la règle est retirée.

### Rejeu, graines 100 à 199 (30/12/2026, branche `mesure/l27a-rejeu`) : manques confirmés, règle retirée

| Point | Avant → après (réel) | Écart | Sur les deux séries |
|---|---|---|---|
| C1, perdu par lui-même à 0-3 m | 4,4 → 8,1 % (10,4) | + 3,7 points [+ 3,3 ; + 4,1] | tenu deux fois |
| C2, à 8 m et plus | 1,8 → 2,4 % (0,6) | + 0,5 [+ 0,3 ; + 0,8] | **manqué deux fois** |
| C3, ballon gardé 5 s | 7,8 → 9,5 points (22,7) | + 1,7 [− 0,2 ; + 3,6] | **manqué deux fois** |
| Ligne 2 de la porte 3 (plafond 2,660) | 2,515 → 2,785 | + 10,7 % | **dépassée deux fois** |
| Ballons libres disputés | 124 → 161 par match | + 29,2 % | **hors bande deux fois** |
| Course rapide DC, MDC | − 5,1 %, − 7,6 % | bande ± 5 % | **MDC hors bande deux fois**, DC une fois |
| Tirs adverses dans les 15 s d'une perte | 7,68 → 8,46 | + 10,2 %, bande 10,1 | alerte ici seulement |

Témoins, même sens deux fois : buts 6,76 → 5,59, tirs par équipe 18,3 → 14,6, face-à-face 15,3 → 13,7, pressings récupérateurs 15,8 → 18,5 % ; grosses occasions adverses dans les 15 s d'une perte + 18,3 %.

Relevés : `L27a-rejeu-jugement.log`, `L27a-rejeu-batterie.log`, `L27a-rejeu-gardes.log`.

**Moteur rétabli** (`git diff 759ce32 -- v2engine` vide) ; code gardé sur `mesure/l27a-rejeu` (commit `32785aa2`). Pas de seconde forme.

**Ce qui est établi, et reste :**
1. au réel, un joueur qui contrôle prolonge sa course (Metrica, matchs neufs) ; chez nous, le faire ferait sortir plus de joueurs de l'aile, parce que 64 % de nos receveurs placés sur une aile à la réception sont rentrés vers l'axe pendant la passe (D-137) ;
2. contrôles ratés comptés, un receveur serré perd lui-même le ballon dans 4,4 à 4,6 % des cas, contre 10,4 au réel (D-139) ;
3. laisser le ballon à un pas comble environ 60 % de cet écart, mais la règle agit à tous les contacts, pas aux seules passes : + 30 % de ballons libres, et les défenseurs changent plus souvent de rôle. Que le surplus de ballons libres cause ces changements de rôle n'est pas démontré.
4. voies de perte à 0-3 m, excès sur 12 m et plus (lignes « Sans vote » des deux relevés de jugement), moteur actuel : perdu par lui-même environ la moitié du manque (7 points sur 14), passe suivante 3, plus tard 4 ; avec la règle retirée, il restait 4, 4 et 5 ; perdu par lui-même mêle contrôle, tacle et sortie ; cause inconnue.

**Puissance de C3** (non déclarée avant la série, manque à la DEC-148 ; calcul de l'expert) : erreur type 0,8 à 1,0 point, donc seul un effet d'environ 2,3 à 2,7 points est vu 8 fois sur 10 avec 100 matchs. Les deux séries réunies donnent environ + 1,5 point [+ 0,25 ; + 2,7] : effet réel mais petit, que chaque série seule ne pouvait pas établir. Le retrait tient sans C3 (C2, ligne 2, ballons libres et MDC, manqués deux fois).

**Prévus au contrat et non lus, règle retirée** : « 99 contre 11 » sur le moteur modifié ; témoins D-75, D-76, D-77, D-135, passes en retrait et First Touch sur la série ; effet écran au rejeu.

## Suite

D-141 relue à cette clôture, comme prévu (DEC-347) : atteindre son critère par un seul correctif est presque impossible (il faudrait que tous les joueurs soient exactement à leur place), pas de lot de largeur. Le chantier passe à la règle du passeur (`L190`, « Suite »).

## Points à vérifier à l'écran

Aucun : le jeu n'a pas changé.

## Décisions de Fred
- DEC-346 (niveau 3) : contrôle un peu long. Appliquée au titre de la délégation du propriétaire (DEC-343) ; retirée après deux séries.

- DEC-347 (niveau 3) : D-141 et lot suivant. Appliquée au titre de la délégation du propriétaire (DEC-343), sauf les deux points réservés au propriétaire.
- DEC-345 (niveau 3) : règle, contrat et ordre. Appliquée au titre de la délégation du propriétaire (DEC-343).

## Estimation

Premier changement : sonde et tests 40 min, code et tests 45 min, série et lecture 40 min. Second (`26a`) : contrat, code et tests 1 h 15, série et lecture 40 min. Documentation et clôture 45 min. **Total ≈ 4 h 45**, confiance faible ; au-delà de 4 h, gardé en un ticket parce que la DEC-340 interdit un ticket de mesure seule et que le premier changement peut être refusé avant le code. Machine à part : trois à cinq séries GitHub (20 à 35 min), suite complète (43 min au `L190e`).

Durée réelle : environ 1 h 55 de travail effectif contre 4 h 45 (− 60 % ; approchée, déduite de l'horloge). Écart : direction refusée avant le code, règle du contrôle courte (environ 60 lignes) puis retirée, sans documentation du moteur. Machine à part : quatre séries GitHub (36, 72, 504 et 400 matchs, de 15 à 45 min chacune), tests du moteur 14 min, suite complète à la clôture.

## Acceptance criteria

- [x] Contrat daté avant toute lecture ; contrôle de sonde `SÉRIE POSSIBLE` avant chaque lecture
- [x] A1b, puis A2, lus une seule fois ; code seulement si les deux passent
- [x] Série avant / après, gardes, témoins ; retrait si un point est manqué et confirmé
- [x] `26a` : contrat à part, puis code ou refus
- [x] Tests, suite complète, tableau des tickets restants

## Comments

- 30/12/2026, Claude : créé à l'ouverture du lot (DEC-345). Événements Metrica des matchs 1 et 2 pris au dépôt public déjà utilisé par `suivi_reel` (autorisation du propriétaire du 29/12/2026 : « SkillCorner et Metrica ») ; ils restent dans `data/externe`, hors de Git.
- 30/12/2026, Claude : premier changement refusé avant le code (A2) ; second codé, jugé et retiré (C2, C3 et trois gardes manqués deux fois). Un travail de réunion GitHub échoué (téléchargement) relancé seul, même code et mêmes matchs. Question sur la venue au ballon (D-137) posée au propriétaire le 30/12/2026, sans réponse à la clôture.
- 30/12/2026, clôture, passage 1 : contrôle qualité `REFUSÉ` (relevé réel `real_match` sans test, C3 du jugement mal couvert) : tests ajoutés, chiffres inchangés, aucun écart trouvé. Expert `APPROVED_WITH_RESERVATIONS` : quatre réserves de FOND, acceptées au titre de la délégation du propriétaire du 29/12/2026 (DEC-343 : « Je valide toutes les recommandations des experts donc ne me sollicite pas ») et appliquées : A1, conclusion fausse sur les voies de perte (ci-dessus, D-139) ; A2, puissance de C3 ; A3, D-139 garde son porteur, le `L27` ; A4, questions sur D-137 et D-141 inscrites au `L144`. A5 à A8 (RÉDACTION) et A9 (facultatif) corrigées.
- 30/12/2026, clôture, passage 2 : contrôle qualité `VALIDÉ` ; expert `APPROVED_WITH_RESERVATIONS`, deux réserves de RÉDACTION (dettes portées par le `L27` ; phrase du `L144` sur D-137) et une remarque facultative (DEC-346), corrigées.
- 30/12/2026, clôture, passage 3 : expert `APPROVED`, contrôle qualité `VALIDÉ`, clôture `VALIDÉ`.
- 30/12/2026, clôture, passage 4 : enregistrement bloqué au passage 3 (liste des fichiers figés trop large, fiche comprise) ; liste ramenée aux sept fichiers figés, contenu inchangé ; expert `APPROVED`, clôture `VALIDÉ`.
