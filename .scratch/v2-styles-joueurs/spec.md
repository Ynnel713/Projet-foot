# Chantier v2-styles-joueurs : styles de joueurs calculés depuis les attributs

**Demande du propriétaire (05/12/2026)** : les styles de joueurs (piston, mezzala, pivot, box to box, ailier intérieur…) ne sont plus saisis à la main. Le moteur les **calcule** à partir des attributs, pour que chaque joueur exprime ses qualités comme dans le vrai football. Un style modifie un peu la façon de jouer (placement, choix, rôle), dans le respect strict des attributs, et son expression dépend du contexte : attributs, consignes du coach, dispositif, score.

**Statut :** validé par le propriétaire le 05/12/2026, catalogue redéfini le même jour (décisions en fin de document) ; ticket 01 implémenté, en validation.

## Ce qui existe déjà (vérifié dans le code le 05/12/2026)

- `v2engine/roles.py` : 20 rôles (« style de joueur » pour le propriétaire), un rôle par défaut par poste, remplacé par un rôle dédié lu dans la colonne « Catégorie » de `data/joueurs.xlsx`. Règles de formation du `13h` (pistons en défense à trois, un seul latéral piston en défense à quatre).
- La colonne « Catégorie » n'est remplie que pour **906 joueurs sur 7 473 (12 %)**. Les 88 % restants jouent leur rôle par défaut : aujourd'hui, presque tous les DC, latéraux et ailiers ont le même comportement.
- Le rôle agit déjà sur le jeu : place avec et sans ballon (`bloc.ROLE_PLACE_WITH_BALL`, `ROLE_PLACE_WITHOUT_BALL`, `ROLE_PLACE_BUILD_UP`), appels (`cerveau.CALLER_ROLES`, `off_ball.HALF_SPACE_ROLES`), attaque de la surface (`attaque_surface.HOLDING_ROLES`, `MIDFIELD_ROLES`), attaquant qui reste haut (`bloc.STAY_HIGH_ROLES`).
- Données utiles au calcul : 47 attributs (1 à 99), taille FM (96 % des joueurs), pied fort (39 %), gestes préférés (25 % avec au moins un geste réel).

## Principes

1. **Le style est un profil, pas un niveau.** Il dit ce qui *distingue* le joueur parmi ceux de son poste. Chaque attribut est ramené à un écart à la moyenne du poste (écart-type, z-score). Un joueur de Ligue 2 de 1,94 m, costaud et lent est un pivot, même si ses notes sont modestes. Le style ne rend personne meilleur : la réussite reste aux attributs.
2. **Calcul simple et lisible.** Pour chaque style du poste : score = moyenne pondérée des écarts (poids positifs pour ce qui le porte, négatifs pour ce qui l'écarte), plus un petit bonus si un geste préféré ou le pied fort le confirme. Le style retenu est toujours le meilleur score parmi les styles du poste ; son intensité suit la netteté des points forts (redéfinition du 05/12/2026).
3. **Déterministe et stable.** Aucune part de hasard. Moyennes et écarts-types par poste figés dans une table de référence, régénérée par un script sur décision : ajouter un joueur à la base ne change pas le style des autres.
4. **Calculé pour le poste occupé.** Un MC aligné en MDC reçoit son style de MDC (la fonction prend le poste de la composition).
5. **Règle anti double comptage (R1 de `CARTE_ATTRIBUTS_V2.md`).** Le style donne une **intention** : où se placer, quelle option préférer, quand partir. Il ne redonne jamais une **capacité** ou une **réussite** déjà portée par un attribut. Exemple : l'attaquant de profondeur part plus souvent dans le dos, mais sa vitesse reste Pace et le moment de l'appel reste Off the Ball. Le pivot est cherché sur les ballons longs, mais le duel aérien reste à la taille, Jumping Reach et Strength.
6. **Expression selon le contexte.** Un même style s'exprime différemment selon le dispositif (un latéral offensif est piston en défense à trois, latéral qui monte en défense à quatre), les consignes du coach (une consigne défensive retient le piston, qui reste piston) et le score (mené à la 75e, le box to box se projette davantage). Le style fixe la direction, le contexte en règle l'ampleur.
7. **La « Catégorie » saisie à la main devient un jeu de contrôle** (décision 1) : le moteur ne la lit plus, elle sert à mesurer l'accord du calcul.

## Catalogue (redéfini par le propriétaire le 05/12/2026 : 19 styles, 8 familles de postes)

**Règle du propriétaire :** « Je ne veux pas que tu confondes les rôles tactiques et les consignes d'équipe (ex : Pressing, Contre-attaque) avec les profils intrinsèques du joueur. Le style doit définir qui est le joueur, ses zones d'influence préférées, ses mouvements naturels et ses choix balle au pied. Un attaquant Pivot doit être un Pivot, qu'il soit dans une équipe qui presse ou qui défend bas. » Objectif : « Que Pedri (Mezzala) et Bellingham (Box-to-Box) aient à peu près le même niveau global, mais que leurs déplacements sur le terrain soient totalement différents. Le style du joueur oriente ses mouvements, la tactique de l'équipe vient juste moduler tout ça. »

**Toujours un style, avec une intensité :** « toujours un style mais si pas de point fort l'effet du style sera juste amoindri. Inversement si les points forts sont très marqués cela devra aussi se ressentir. » Le joueur reçoit le meilleur score parmi les styles de son poste ; intensité = score / score médian de sa famille de postes, bornée à [0,25 ; 2].

Légende : **+** attributs qui portent le style (poids 2 en gras, 1 sinon) ; **−** attributs qui l'écartent ; *bonus* : geste préféré ou pied. Poids exacts : `v2engine/style_joueur.py`.

| Famille (postes) | Style | Qui il est sur le terrain | Calcul |
|---|---|---|---|
| Gardiens (GK) | Gardien | style unique (décision du 05/12/2026) | — |
| Latéraux (LB, RB) | Latéral défensif | reste derrière le ballon, défend son couloir | + **Marking**, **Tackling**, **Positioning**, Strength ; − Off the Ball, Crossing |
| | Piston | occupe tout le couloir, monte très haut, centre | + **Crossing**, **Off the Ball**, Pace, Acceleration, Stamina, Work Rate, Dribbling ; − Marking ; *bonus* « Gets Forward Whenever Possible » |
| | Latéral inversé | rentre dans l'axe en possession, relais à côté de la sentinelle ; joue du côté de son mauvais pied | + **Passing**, **Vision**, Technique, Decisions, First Touch ; − Crossing, Pace ; fermé du côté du pied fort, pied inconnu : profil seul |
| Défenseurs centraux (DC) | Stoppeur | sort sur l'attaquant qui décroche, gagne les duels | + **Strength**, **Aggression**, Tackling, Jumping Reach, Bravery ; − Positioning |
| | Libéro relanceur | conduit balle au pied, passe verticale ou longue | + **Passing**, **Vision**, Composure, First Touch, Technique ; − Strength ; *bonus* « Bring Ball Out of Defence » |
| | Défenseur de zone | tient sa zone et la ligne, lit le jeu | + **Positioning**, **Anticipation**, Concentration, Decisions ; − Aggression |
| Milieux (MDC : sentinelle, regista, box to box ; MC : les cinq ; MOC : meneur de jeu, mezzala, box to box) | Sentinelle | devant la défense, couvre et joue simple | + **Positioning**, Anticipation, Tackling, Concentration, Teamwork ; − Off the Ball, Dribbling |
| | Regista | meneur profond : organise de bas, longues passes, changements d'aile | + **Passing**, **Vision**, Composure, Decisions, Technique ; − Off the Ball ; *bonus* « Dictates Tempo » |
| | Box to box | couvre tout le terrain, porte le ballon, arrive dans la surface | + **Stamina**, **Work Rate**, Off the Ball, Tackling, Pace, Strength ; − Flair |
| | Mezzala | part du demi-espace, conduit et se projette vers le but | + **Dribbling**, **Off the Ball**, Technique, Agility, Finishing ; − Positioning |
| | Meneur de jeu (n°10) | entre les lignes, dernière passe | + **Vision**, **Technique**, **Flair**, Passing, First Touch ; − Work Rate, Tackling ; *bonus* « Tries Killer Balls Often » |
| Ailiers (AG, AD) | Ailier classique | reste large, déborde et centre | + **Crossing**, Pace, Acceleration, Dribbling ; − Finishing, Long Shots |
| | Ailier inversé | rentre sur son pied fort, frappe ou combine | + **Finishing**, Long Shots, Dribbling, Technique ; − **Crossing** ; fermé du côté du pied fort, bonus du côté du mauvais pied, *bonus* « Cuts Inside From » |
| | Meneur excentré | crée le jeu depuis le côté | + **Vision**, **Passing**, Technique, Decisions ; − Pace |
| Attaquants (BU, ATT, SA) | Pivot | dos au but, point d'appui, cible des ballons longs ; 1,80 m au moins | + **Taille**, **Strength**, Heading, Jumping Reach, Balance ; − Pace, Acceleration |
| | Faux neuf | décroche entre les lignes pour combiner | + **Vision**, **Passing**, Technique, First Touch, Dribbling ; − Off the Ball, Finishing |
| | Attaquant de profondeur | sur l'épaule du dernier défenseur, appels dans le dos | + **Pace**, **Acceleration**, **Off the Ball** ; − Strength, Heading |
| | Renard des surfaces | reste dans la surface, sent le ballon, finit | + **Finishing**, **Anticipation**, Composure, Off the Ball ; − Work Rate, Passing |

*Catalogue initial (30 styles, avec un style par défaut par famille, dont gardien libéro et dominateur, couvreur, récupérateur, attaquant pressant, attaquant excentré) : remplacé le 05/12/2026 ; voir l'historique Git de ce fichier.*

## Premier prototype (05/12/2026, PC, script jetable hors dépôt)

Calcul ci-dessus sur les 7 473 joueurs, écarts à la moyenne de la famille de poste, bonus de 0,4 écart-type par geste préféré ou pied fort, seuil 0,5.

| Famille | Répartition obtenue |
|---|---|
| Gardiens | défaut 65 %, libéro 20 %, dominateur 15 % |
| Latéraux | défaut 55 %, piston 18 %, défensif 16 %, inversé 11 % |
| DC | défaut 56 %, relanceur 21 %, stoppeur 14 %, couvreur 10 % |
| MDC | sentinelle 56 %, regista 22 %, récupérateur 15 %, box to box 7 % |
| MC | relayeur 48 %, regista 14 %, mezzala 13 %, récupérateur 12 %, box to box 12 % |
| MOC | défaut 62 %, meneur 20 %, mezzala 9 %, second attaquant 9 % |
| Ailiers | couloir 60 %, intérieur 21 %, meneur excentré 11 %, attaquant excentré 8 % |
| Attaquants | avant-centre 38 %, pivot 16 %, profondeur 13 %, pressant 13 %, faux neuf 11 %, buteur axial 9 % |

Accord avec la « Catégorie » saisie à la main : **40 % exact** au seuil 0,5 (43 % au seuil 0,3). Bon sur regista (40/50), piston (55/85), ailier intérieur (74/128), pivot (17/34). Faible sur second attaquant (2/62) et buteur axial (12/80) : la base range sous ces étiquettes des joueurs dont les notes ne se distinguent pas (attaquants « complets »), à revoir au ticket 01. Poids, bonus et seuil sont des **constantes produit à valider** (ticket 01).

## Réglage retenu au ticket 01 (05/12/2026)

Remarques du propriétaire en cours de ticket : le style vient des **points forts** du joueur (une note moyenne dans l'absolu, si c'est l'une de ses meilleures, est son atout) ; la **taille** n'est pas un niveau mais pèse dans le profil (pas de pivot à 1,68 m). Calcul retenu : écart à la moyenne de la famille, moins l'écart moyen du joueur (profil relatif, taille exclue) ; une faiblesse sur un attribut qui porte le style compte à moitié, sauf la taille ; pivot exclu sous 1,80 m ; seuil 0,35. Accord avec la « Catégorie » : 39,1 %. **Remplacé** après la redéfinition du catalogue : toujours un style avec une intensité, accord 53,4 % ; détails dans le ticket 01.

## Découpage

| Ticket | Titre | Estimation | Change le jeu |
|---|---|---|---|
| 01 | Calcul du style, table de référence, tracé sans effet | 5 h 15 (révisée) | non |
| 02 | Bascule : le rôle du joueur vient du style calculé | 2 h 30 | oui (série) |
| 03 | Style affiché dans l'API et l'interface | 2 h | non (UI) |
| 04 | ~~Gardiens : libéro et dominateur~~ abandonné (style unique) | — | — |
| 05 | Défenseurs centraux : stoppeur, libéro relanceur, défenseur de zone | 3 h 45 | oui (3 séries) |
| 06 | Latéraux : latéral défensif, piston, latéral inversé | 2 h 45 | oui |
| 07 | Milieux : sentinelle, regista, box to box, mezzala, meneur de jeu | 3 h | oui |
| 08 | Ailiers : ailier classique, ailier inversé, meneur excentré | 2 h 45 | oui |
| 09 | Attaquants (1) : attaquant de profondeur et pivot | 3 h 15 | oui (2 séries) |
| 10 | Attaquants (2) : faux neuf et renard des surfaces | 3 h 30 | oui (2 séries) |
| 11 | Expression selon le contexte : consignes du coach et score | 3 h 45 | oui |
| 12 | Validation : chaque style se voit, aucun ne fabrique de la qualité | 3 h | non (mesure) |
| **Total** | | **35 h 30** | |

Ordre : 01 → 02 → 03 en parallèle des tickets de comportement 05 à 10 (indépendants entre eux, un à la fois pour les séries) → 11 → 12. Tout passe avant la calibration (`L80`, règle du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

## Décisions du propriétaire (05/12/2026)

1. **Colonne « Catégorie »** : le moteur ne la lit plus ; elle reste dans la base comme jeu de contrôle du calcul (accord visé ≥ 50 %, ticket 01).
2. **Choix du style par le coach** : pas dans ce chantier. Plus tard, choix parmi les deux meilleurs styles calculés du joueur (ticket 13, reporté).
3. **Catalogue** : complet, 30 styles dont 10 nouveaux ; **remplacé le 05/12/2026** par le catalogue du propriétaire (19 styles, qui est le joueur, jamais une consigne d'équipe).
5. **Toujours un style** avec une intensité (pas de point fort : effet amoindri ; points forts très marqués : effet renforcé).
6. **Milieux selon le poste** : MDC sentinelle, regista, box to box ; MC les cinq ; MOC meneur de jeu, mezzala, box to box.
7. **Pied** : styles inversés fermés du côté du pied fort ; pied inconnu : profil seul.
8. **Gardiens** : un seul style « gardien ».
4. **Calendrier** : tickets 01 à 10 tout de suite, avant `v2-realisme/L08` ; tickets 11 et 12 après les lots des styles du coach (`L08` à `L12`) et la gestion du score (`L78`). Tout passe avant la calibration (`L80`).
