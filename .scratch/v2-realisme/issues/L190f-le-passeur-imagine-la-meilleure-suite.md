# L190f: Le passeur imagine la meilleure suite de chaque partenaire

**Status:** livré (30/12/2026), validé expert + QC ; règle refusée par le calcul à blanc : aucun code moteur, question close en dette (D-142) ; phase 4 (attaque, collectif) ; suite du `L190` (section « Suite », étape 2 ; DEC-347, DEC-348, délégation du propriétaire du 29/12/2026, DEC-343) ; chantier « circuits de jeu »

**Origine :** `L190e` : le choix du passeur pèse 2,8 points [1,8 ; 3,9] sur les 16,3 qui manquent à nos ailes. `L189` : l'espace devant le receveur ne compte presque jamais (0,0 % de l'écart), parce que l'adversaire est supposé courir à sa vitesse maximale pendant tout le vol du ballon (`decision.arrival_s`).

**Ce que verrait le spectateur, si la règle tenait :** de temps en temps, un ailier ou un latéral vraiment seul, avec du champ, servi par une passe courte au lieu d'être ignoré. Les ailes ne se rempliront pas pour autant : l'écart vient surtout du placement.

**What to build :** calcul à blanc de la règle, moteur inchangé ; code seulement s'il est tenu ; série de jugement.

**Dettes portées :** D-59 (définition figée ci-dessous) et D-140 (remesurée, constante inchangée dans ce lot).

**Classification :** systémique (la valeur d'une passe se lit pour toutes les passes). **Critère d'arrêt :** un point du calcul à blanc manqué, pas de code ; S1 ou S2 manqué deux fois, ou garde non tenue et confirmée, retrait ; pas de seconde version. Troisième et dernier ticket sur les ailes (DEC-256) : ensuite dette « l'ailier ou le latéral libre est peu servi », rendez-vous porte 4 (`L144`), et lot suivant, passe et va (`L48`, première moitié).

**Blocked by :** aucun. **Bloque :** `L48` (première moitié).

## Règle (Fred, niveau 3, DEC-348)

Passe au sol ordinaire vers un partenaire (ni en l'air, ni centre, ni en profondeur) :
- **case** : danger de la place du partenaire. **Passe suivante** : calcul actuel, inchangé. **Course** : meilleure des cinq directions du dribbleur, chance de garder le ballon (gêne nulle, elle est déjà comptée ailleurs) x danger du dernier point libre, l'adversaire partant dès le départ du ballon et montant en vitesse (`race_arrival_s`).
- **Valeur atteinte** = case + 0,4 x le plus grand des deux gains : passe suivante − case ; course − le plus grand de (case ; danger là où est déjà le ballon). Jamais les deux ensemble.
- `SPACE_SHARE` (0,5) et la condition « receveur devant » disparaissent ; toutes les autres constantes sont inchangées ; aucune nouvelle ; aucun bonus de côté. En contre-attaque : toujours pas de passe suivante, la course compte.
- **Hors de la règle, par rapport au texte validé le 29/12/2026** : rendre le ballon au passeur (réservé au passe et va, `L48` : il est jugé immobile, le crédit irait aux passes en retrait) ; centrer (réservé au `L39` : le gain viendrait surtout du 0,5 fixe de D-121), relevé sans vote. Tir du receveur : hors de ce lot, comme prévu.

**À la main d'abord** (valeur atteinte, notes moyennes) : ailier en (65 ; 5), adversaire 15 m devant, passe de 15 m : + 3,2 % (Fred annonçait + 5,5 %, avec un vol de 1,46 s ; le moteur compte 1,80 s) ; passe de 25 m : environ + 1 % ; latéral derrière le ballon, milieu axial serré : inchangés. Effet attendu petit ; Fred donne 10 à 20 % de chances de passer le calcul à blanc.

## Contrat du calcul à blanc (30/12/2026, avant toute lecture)

**Série :** `scripts/sonde_passeur_suite.py`, 36 matchs, graines 12488 à 12523, moteur inchangé (`936a4b5`, identique à `759ce32f`). Chaque décision ballon en jeu rejugée avec les mêmes options et les mêmes tirages. Coups francs, têtes et ballon en main exclus. Intervalles à 95 % par matchs, deux côtés ensemble. Il refuse, il ne valide pas.

**Validité** (sinon aucune conclusion) : choix du moteur redonné dans 99 % des décisions au moins ; copie de la formule du moteur exacte à 1e-12 près sur toutes les options ; chiffres connus du `L190d` (+ 0,46 ± 0,11 m ; 7,8 m et 30 % à 10 % près) ; population P d'au moins 10 000 décisions. Manquée : sonde corrigée et mêmes graines rejouées une seule fois, sans toucher à la règle ni aux seuils.

**Population P** (I1 du `L189`), à la décision : porteur de champ hors des couloirs extérieurs, au tiers médian ou offensif ; au moins un ailier ou latéral (AG, AD, LB, RB, LWB, RWB) dans un couloir extérieur, sans adversaire à moins de 9 m (gardien compris), passe au sol à 0,7 ou plus, pas hors-jeu. **Servi** : passe choisie, au sol, en l'air ou en profondeur, vers l'un d'eux ; décisions de première comprises, seulement celles jouées de première.

| | Mesure | Refus si | Puissance déclarée (estimée) |
|---|---|---|---|
| B1 | part de P servie (17,5 % au `L189`) | hausse non établie, ou borne haute sous + 1,0 point | ± 0,3 point ; + 0,4 vu 8 fois sur 10 |
| B2 | passes au sol visant une aile, parmi les passes au sol (23,5 % au `L190e`) | borne haute sous + 1,1 point | ± 0,3 point |
| B3 | passes au sol qui reculent de 10 m ou plus (23,8 %) | hausse établie | ± 0,3 point |
| B4 | avance de liberté du visé | baisse établie | ± 0,025 m (`L190d`) |
| B5 | part de passes ; part de conduites | hors de max(5 % ; 1,96 x erreur type) | bandes d'environ 2,7 et 1,4 points |

Seuils de B1 et B2 : plus petit effet que la série de 100 matchs verrait 8 fois sur 10 ; en dessous, coder ne pourrait pas conclure. B1 qui touche 0 est manqué ; pour B3 et B4, seule une dégradation établie refuse. Pas d'extension.

**Sans vote, aucune suite dans ce ticket :** la même règle avec le centre imaginé (meilleur partenaire vu dans la surface, succès en l'air x 0,5 x danger), pour le `L39` ; part des options où la course l'emporte, et ses directions ; tranches devant / à côté / derrière x couloir x adversaire du visé ; choix changés ; passes vers l'avant ; préférence pour 12 m et plus ; contre-attaque à part ; temps de calcul.

**D-59, définition figée (`L190a`) :** passe au sol du jeu courant, réception de 16,5 à 30 m de la ligne dans le tiers central ; libre = adversaire de champ le plus proche à plus de 5 m. Réel : 24,0 % [19,6 ; 28,8] à la réception, 46,2 % [38,6 ; 54,4] au départ ; moteur 16,8 et 35,0 %. À blanc : le départ seulement, zone lue à la place du visé au départ. Le 54,2 % n'est plus cité.

**D-140, même relevé :** passes au sol reçues, receveur sans adversaire à 5 m au départ, passes suivies d'un tir de l'équipe dans les 5 s écartées (`L43a`) ; perte dans les 5 s, zone saturée moins ailleurs. Borne haute sous + 3,0 points : constante non appuyée, retrait proposé à part ; borne basse au-dessus de 0 et 3,0 dans l'intervalle : appuyée ; sinon non tranchée.

**Issues** : un point manqué, pas de code. Tout tenu : code (DEC-343), règle dite au propriétaire.

**Série de jugement, si code** (graines 0 à 99 ; manqué ou alerte rejoué sur 100 à 199) : **S1** I1 en hausse établie ; **S2** passes vers les ailes en hausse établie, vers le réel (39,8 %). Gardes : retraits de 10 m ou plus et avance de liberté sans dégradation établie ; passes perdues ; batterie ; ligne 2 ; dettes ; effet écran ; « 99 contre 11 ». Témoins : buts, tirs, face-à-face.

**Amendement (30/12/2026, avant toute lecture ; contrôle de sonde : `À CORRIGER`, un point bloquant, corrigé)** : (1) P comptait aussi les réflexions de première finissant en contrôle, jamais servies et rejugées ensuite ; le journal du `L189` ne les compte pas. Retirées de P, chaque côté sur ses choix ; l'effet en points aurait été réduit d'environ 19 %. Essai du contrôleur et de la sonde corrigée, graines 12100 et 12101, hors série, côté moteur seul : P 718 et 698, servies 136 et 107 (17,2 %). (2) Validité ajoutée, côté moteur : base de B1 à 17,5 ± 2 % (en points) et de B2 à 23,5 ± 2 ; exactement les graines 12488 à 12523. (3) Le total de B5 comprend les réflexions qui finissent en contrôle, comme au `L190d`. (4) La base de B3 (23,8 % [23,2 ; 24,5], `L190e-offre-choix.log`, ligne « recule de 10 m ou plus », passes jouées et non choix rejugés ; réel 11,4) est un repère : elle ne vote pas. Seuils inchangés.

## Résultat (30/12/2026, `mesures/L190f-a-blanc.log`, branche `mesure/l190f-blanc`) : refusée, pas de code

36 matchs, 80 467 décisions, 22 291 avec un ailier ou un latéral libre. Validité tenue : témoin, copie, chiffres connus (0,445 m ; 7,78 m ; 30,0 %), bases (17,2 et 23,3 %), graines.

| | Moteur → règle | Écart | |
|---|---|---|---|
| B1, ailier ou latéral libre servi | 17,16 → 17,20 % | + 0,04 point [− 0,02 ; + 0,10] | **manqué** : hausse non établie, et effet dix fois trop petit pour être jugé |
| B2, passes au sol vers une aile | 23,31 → 23,24 % | − 0,07 [− 0,11 ; − 0,03] | **manqué**, en baisse |
| B3, reculent de 10 m ou plus | 24,56 → 24,36 % | − 0,20 [− 0,24 ; − 0,17] | tenu |
| B4, avance de liberté du visé | 0,483 → 0,466 m | − 0,016 [− 0,021 ; − 0,012] | **manqué** |
| B5, passes ; conduites | 55,1 → 55,3 % ; 27,3 → 27,1 % | dans les bandes | tenu |

**Pourquoi.** La course n'est la meilleure suite que pour 5 % des passes au sol évaluées. Quand elle change un choix, c'est surtout une conduite remplacée par une passe (0,18 % des décisions), vers un partenaire de l'axe ou d'un demi-espace, souvent serré. L'ailier libre a déjà son espace, mais sa case vaut peu : courir y ajoute peu.

**Puissance** : demi-intervalles réels 0,06 point (B1) et 0,04 (B2), contre 0,3 déclaré ; l'absence d'effet utile est donc bien établie, ce n'est pas un manque de matchs.

**Sans vote.** Avec le centre imaginé : B1 + 0,03 point, B2 − 0,05 : le centre ne changerait rien non plus ici ; transmis au `L39`. Préférence pour un partenaire très libre : + 0,12 → + 0,13 (réel + 1,93), donc inchangée. Contre-attaque : + 0,2 point, non établi. Temps de calcul : la copie avec la règle et le centre coûte 6,0 ms par décision, les passes du moteur 3,2.

**D-59** : visé devant la surface, libre à 5 m au départ, 34,7 % (réel 46,2) ; règle 34,0. **D-140** : zone saturée, receveur sans adversaire à 5 m, tirs écartés : + 1,0 point [− 0,4 ; + 2,6] de pertes, sous les 3,0 de la constante : **constante non appuyée**, retrait à proposer à part.

**Suite** (contrat, DEC-256) : la question « nos ailes sont vides » a fait trois tickets sans code gardé (`L190e`, `L27a`, `L190f`). Cause nommée : surtout pas le jugement du passeur (2,8 points sur 16,3), et imaginer une course ou un centre ne réduit pas cette part ; le reste se partage entre la place du passeur, les partenaires absents des ailes (D-141) et le receveur qui rentre (D-137). Dette D-142, rendez-vous porte 4. Pas de quatrième ticket. Lot suivant : passe et va (`L48`, première moitié).

## Points à vérifier à l'écran

Aucun : le jeu n'a pas changé.

## Décisions de Fred
- DEC-348 (niveau 3) : règle, exclusions et contrat. Appliquée au titre de la délégation du propriétaire (DEC-343). Dit au rapport : le retour et le centre sortent du texte validé le 29/12/2026.

## Estimation

Sonde et tests 1 h 15, lecture et documentation 45 min, clôture comprise. **Total ≈ 2 h**, confiance moyenne ; si code, 1 h 30 de plus. Machine à part : série de 36 matchs sur GitHub (15 à 20 min), suite complète (38 min).

Durée réelle : environ 1 h 10 de travail effectif contre 2 h (− 42 % ; approchée, déduite de l'horloge). Écart : sonde bâtie sur celle du `L190d`. Machine à part : série GitHub (36 matchs, environ 20 min), lecture 1 min 44, suite complète.

## Acceptance criteria

- [x] Contrat daté avant toute lecture ; contrôle de sonde `SÉRIE POSSIBLE` avant la série
- [x] Valeur nouvelle comparée à la main à l'actuelle, trois cas
- [x] Calcul à blanc lu une seule fois ; code seulement si les cinq points passent
- [x] D-59 et D-140 relues ; centre transmis au `L39`
- [x] Fonctions qui impriment un verdict et branche « zone saturée » testées ; suite complète ; tableau des tickets restants

## Comments

- 30/12/2026, Claude : créé à l'ouverture du lot (DEC-347, DEC-348).
- 30/12/2026, Claude : première lecture arrêtée au bout d'environ 25 min, un relevé sans vote (préférence, 500 tirages) étant trop long ; partie votante lue pendant ce temps avec les mêmes fonctions ; puis relevé complet refait avec 100 tirages pour ce seul relevé (`_taste`), comme au `L190e` : verdict et valeurs votantes identiques.
- 30/12/2026, Claude : série lue ; trois points manqués, pas de code ; D-142 ouverte, D-59 et D-140 relues.
- 30/12/2026, clôture, passage 1 : contrôle qualité `REFUSÉ` (validité « chiffres connus » et passes vers l'avant mal testées) : six tests ajoutés, chiffres inchangés. Expert `APPROVED_WITH_RESERVATIONS`, sans réserve de fond : A1 (transmission au `L48` et au `L39`), A2 (« cause nommée » trop affirmative, place du passeur omise), A3 (zone de D-59), corrigées ; A4 facultative, non reprise.
- 30/12/2026, propriétaire : « Rouvrir une seule fois » (venue au ballon, D-137) ; ticket à part, ouvert après cette clôture.
- 30/12/2026, clôture, passage 2 : contrôle qualité `VALIDÉ`, expert `APPROVED`, clôture `VALIDÉ`.
