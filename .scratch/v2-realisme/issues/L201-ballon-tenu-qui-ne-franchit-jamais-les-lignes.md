# L201: Ballon tenu qui ne franchit jamais les lignes (« mur invisible »)

**Status:** livré (27/12/2026), validé expert + QC (créé le 26/12/2026, phase 3, en tête car il bloque le `L100a1`, règle 2) ; propriétaire, 26/12/2026 : « Oui, corrige d'abord le mur de la ligne de but »

**Classification :** systémique par la cause (simplification de la Phase 1, `geometry.clamp_to_pitch`, touches comprises ; avis de Fred) ; fusion après la porte 3 (`L106`).

**Critère d'arrêt :** celui des paragraphes « K1 à K5 » et « Suite et rejeu » : K1 ou K2 manqué, défaut de code, corrigé et rejoué sur graines neuves ; K3 « manqué » (entrées en hausse et moins rentables que le tir) ou garde cassée et confirmée, arrêt et retour au propriétaire. Joué une fois : K2 manqué à la première série.

**Ce que verra le spectateur.** Aujourd'hui, un joueur qui conduit le ballon jusqu'au bord s'y arrête, ballon au pied, comme contre un mur : l'attaquant qui passe le gardien et entre dans le but ne marque pas, et personne ne sort en touche ou en sortie de but en conduisant. Après : but entre les poteaux, sinon touche, corner ou sortie de but.

**Origine :** contrôle de sonde du `L100a1`. Mesuré sur 100 matchs (`L100a1-base.log`) : 2,24 possessions collées à la ligne de but par match [1,89 ; 2,61], 5,6 s, jusqu'à 11,6 s ; 82 des 193 gardiens traversés finissent ainsi. Touches non mesurées.

**Cause, lue dans le code :** `match._place_at_foot` borne au terrain le ballon tenu (au pied et pendant la touche) ; `exit_point` ne juge que le ballon sans porteur. Dans `decision.dribble_options`, sans point libre dans une direction, il vise quand même à `DRIBBLE_STEP_M` devant lui, même dehors, au prix de « garder le ballon sur place » : le mur rend ce choix gratuit.

## Règle proposée (Fred, niveau 3), aucune constante

1. **Ballon tenu qui franchit une ligne** : même jugement que le ballon libre (`restart.exit_point`). Entre les poteaux : but (contre son camp compris), engagement. Ailleurs : `match._ball_out` (touche, corner, sortie de but). Un adversaire qui touche le ballon avant la ligne passe d'abord (codé : il annule la sortie ou le but, mais ne prend pas encore le ballon, jugé sorti au pas suivant, D-108). Ballon en main et remises en jeu exclus.
2. **Choix du porteur** : une conduite qui finit dehors se paie à son vrai prix, ballon perdu ; entre les poteaux, un but. Même ticket, même série.
3. **Porteur** : ni frein ni marge ajoutés.

## Comptage avant le code (jeu inchangé, sonde `l201_sorties.py`)

100 matchs, graines 3 600 à 3 699, PC, 18 processus, environ 16 min, un seul passage. Une sortie = premier instant d'une possession où le ballon tenu, non borné, serait hors du terrain. Une sortie qui en suit une autre sans arrêt de jeu est une « suite » : avec la règle, le jeu se serait arrêté à la première. **Tout se lit hors suites**, total brut à côté.

| Question | Mesure | Ce qu'on fera |
|---|---|---|
| **S1** combien, et où ? | sorties par match : but, sortie de but ou corner, touche | écrit la hausse attendue des buts et des remises avant la série du correctif ; ne décide de rien |
| **S2** le joueur a-t-il vraiment poussé le ballon dehors ? | part des sorties « posées » : ballon placé par le corps d'un joueur presque arrêté (déplacement réel depuis le pas précédent sous le seuil du moteur, `conduite._HEADING_MPS`) | tout sous 20 % : règle simple ; tout au-dessus : retour à Fred avant le code ; entre les deux : Fred |
| **S3** le choix est-il en cause ? | part des sorties en conduite où le point visé est dehors ou sur la ligne | donnée pour la règle 2 ; ne décide de rien |

- **Limite** : le jeu ne réagit pas ; après une vraie sortie, la suite changerait. S1 est un ordre de grandeur.
- **Buts en plus** : premières sorties entre les poteaux sans but de cette équipe avant le prochain arrêt de jeu. **Buts qui disparaîtraient** : buts réels précédés, dans la même action, d'une autre sortie. Hausse nette = différence. Ordre de grandeur, jeu qui ne réagit pas : ni borne haute, ni prévision.
- **Contrôle de sonde, premier passage : À CORRIGER** (26/12/2026) : possessions successives d'une même action comptées plusieurs fois (11 sorties sur 34 relues), gardien cherché trop tard, vitesse d'un joueur bloqué contre la ligne prise pour un vrai déplacement. Corrigé avant la série.
- **Essai rejoué** (18 matchs, graines 9 400 à 9 417, exclus, `L201-pilote.log`) : 4,56 sorties par match [3,83 ; 5,22] (6,00 suites comprises) : but 1,39 [0,89 ; 1,94], ligne de but 1,11, touche 2,00 ; buts en plus 0,89 [0,50 ; 1,28], dont 0,50 pendant un contrôle ; buts qui disparaîtraient 0,50 [0,22 ; 0,83] ; **hausse nette 0,39 [0,00 ; 0,83]** ; S2 2,4 % ; S3 48 % ; gardien touché dans la seconde avant l'entrée : 0,33 par match. Empreintes égales avec et sans sonde, 9 sur 9 (`L201-neutre.log`).
- **Cas relus pas à pas par le contrôleur** : 9 409 à 2 120,8 s (Amoura entre dans le but après avoir touché le gardien, en conduite) ; 9 403 à 1 701,1 s (même chose pendant un contrôle) ; 9 401 à 2 986,9 puis 2 987,5 s (sort en touche, puis recompté : suite).
- **Puissance** à 100 matchs (demi-largeurs de l'essai divisées par 2,4) : sorties ± 0,3 ; but ± 0,22 ; hausse nette ± 0,18.
- **Définition de S2 changée après l'essai**, sur retour vers Fred prévu ci-dessus : l'ancienne (tout contrôle ou rotation compté « posé ») donne 34 %, mais presque tous ces joueurs avancent réellement. Seuil de 20 % inchangé, ancien compte affiché à côté.
- 100 matchs = 9 affiches différentes.
- **Contrôle de sonde, second passage : SÉRIE POSSIBLE** (26/12/2026, sha256 `d6ae8e821c4be999`), avec deux réserves de lecture, écrites avant la série :
  - la hausse nette est probablement trop basse : elle retire tout but venu après une sortie, même 36 à 108 s plus tard, sans compter les buts que donnerait le jeu d'après la remise. L'attente se lit donc comme une **fourchette, de la hausse nette aux buts en plus** (essai : 0,39 à 0,89 par match) ;
  - K3 n'avait plus de seuil : fixé avec Fred le même jour, après le comptage et avant le code (voir K3 et K4).
- **Limite connue** : une action encore ouverte à la mi-temps déborde sur la seconde période (aucun cas dans l'essai, au plus quelques sorties mal classées sur 100 matchs) ; laissée telle quelle.

### Résultat du comptage (26/12/2026, 100 matchs, graines 3 600 à 3 699, PC, `L201-comptage.log`)

| Par match, hors suites | Valeur [95 %] |
|---|---|
| **S1** sorties, toutes lignes | 4,54 [4,15 ; 4,93] |
| dans le but adverse | 1,17 [0,98 ; 1,36] : conduite 0,67, contrôle 0,39, rotation 0,11 |
| ligne de but, à côté du but | 1,22 [0,98 ; 1,47] |
| touche | 2,13 [1,86 ; 2,41] |
| **S2** part « posé » | 1,1 % [0,2 ; 2,1], seuil 20 % : **tout en dessous, règle simple** |
| **S3** visé dehors, conduites seules | 48,5 % [43,0 ; 53,9] |
| Buts en plus | 0,94 [0,77 ; 1,11], dont 0,30 [0,21 ; 0,39] pendant un contrôle |
| Buts réels qui disparaîtraient | 0,38 [0,26 ; 0,51] |
| Hausse nette | 0,56 [0,33 ; 0,79] |
| Entrée dans le but, gardien touché dans la seconde | 0,25 (conduite 0,18, contrôle 0,07) |

- **Attente écrite avant la série du correctif** (jeu qui ne réagit pas) : buts, de + 0,56 à + 0,94 par match, pour 5,58 aujourd'hui ; environ + 2 touches (7,33) et + 1,2 corner ou sortie de but (4,17 et 12,86). Affichée, jamais visée.
- **S3** : près d'une conduite sortie sur deux visait dehors : la règle 2 (le porteur voit la ligne) est justifiée.

## Précisions de Fred (26/12/2026, après l'essai)

- **Contrôle ou rotation d'un joueur lancé** : règle du ballon telle quelle (contrôle trop long). **Joueur presque arrêté** : son ballon reste sur la ligne, en jeu ; un corps qui pivote ne déplace pas le ballon. Seuil déjà dans le moteur, aucune constante neuve.
- **Valeur d'une conduite dans le but** : à l'échelle du tir (un but vaut 1), chance de garder le ballon jusqu'à la ligne, moins le coût de la perte ; jamais par `option_value`, dont le poids de contre-attaque la ferait battre le tir à tort. Seulement si le point de franchissement est libre au sens de `free_point` (gardien compris). Premier pas dehors, hors du but : ballon perdu au point de sortie. Toujours cinq options.
- **But pendant un contrôle** (niveau 3, soumis au propriétaire avec le comptage ; 26/12/2026 : « Oui, accepte ces buts pour l'instant ») : `cerveau.py` fait avancer tout receveur vers le centre du but adverse, sans choix. Accepté à l'écran par Fred, inscrit en dette (porteur proposé `L100c`, à confirmer) : cette cible sert à toutes les réceptions du terrain, donc autre comportement et autre série.
- **Entrée après contact avec le gardien** (contrôle et conduite) : comptée, laissée au `L100a1`.

## Après le code (100 matchs appariés, graines neuves, contre `91ae86f3`)

Critères proposés par Fred, chiffres à figer après le comptage et avant la série :
- **Mesure de K1 à K4** : la même sonde sur les deux moteurs, mêmes graines, comparaison appariée ; recontrôlée avant la série, car le correctif touche la fonction qu'elle observe. Le comptage ci-dessus n'est qu'une attente écrite d'avance, jamais une borne d'échec.
- **K1 le mur a disparu** : ballon tenu dont le point non borné reste dehors 0,5 s ou plus : 0, hors joueur presque arrêté (déplacement réel).
- **K2 bon arbitrage** : 100 % des franchissements donnent la bonne reprise ; aucun depuis les mains du gardien ou un coup franc.
- **K3 pas de ruée dans le but** (Fred, niveau 2, 26/12/2026). Trois entrées séparées : contrôle ou rotation ; conduite non choisie (élan, duel) ; **choix d'entrer** (chemin libre).
  - A, volume : entrées en conduite, nouveau moteur moins ancien, bande DEC-155 (celui qui « entrait déjà » s'annule).
  - B, valeur : au premier choix d'entrer de chaque possession où un tir était possible, part où le joueur marque avant la perte ou l'arrêt, moins la chance de but (`goal_chance`) du tir abandonné ; sans tirage de plus.
  - ~~Tenu : A dans la bande, ou B tout l'intervalle à 0 ou plus.~~ **Changé après l'essai de 18 matchs, dans le sens qui durcit** (Fred, niveau 2, 26/12/2026) : B dit que le choix est bon face à un gardien passif, pas qu'il n'y a pas de ruée.
  - C, cause (nouveau) : part des entrées en conduite où le ballon passe à portée debout du gardien (`KEEPER_STANDING_REACH_M`) sans geste de sa part.
  - **Tenu** : pas de hausse de A au-delà de la bande, seulement (« en hausse » = au-delà de la bande, partout ; une baisse au-delà est affichée). **Non tenu, cause gardien passif** : A en hausse, B tout à 0 ou plus, C tout au-dessus de 50 % : propriétaire, dette portée par le `L100a1`, qui devra montrer une baisse établie de C. **Manqué** : A en hausse et B tout sous 0, arrêt. **Autres cas** : incertain, propriétaire.
- **K4 il voit la ligne** (Fred, niveau 2), en taux par temps de jeu où aucune sortie n'a encore eu lieu dans l'action (l'ancien moteur écarte ses suites, le nouveau repart à neuf : sans cela, il compterait plus de sorties sans que personne ne joue autrement) ; compte par match affiché à côté. K3 A se lit au même taux.
  - K4a, sorties visées dehors, hors du but : tenu si tout l'intervalle de la différence est sous 0, sinon manqué ; part restante affichée.
  - K4b, sorties hors du but : tenu sans hausse au-delà de la bande ; manqué si la hausse est confirmée au rejeu ; non confirmée : incertain, propriétaire.
- **Taille** : 200 matchs par moteur, fixés d'avance, une seule lecture (à 100, un écart d'entrées sous ± 0,27 par match serait invisible ; à 200, ± 0,19). Avant : essai de 18 matchs sur graines exclues, pour K1, K2 et le nombre de cas de B. Environ 65 min de machine.
- **K5 il tire encore** : tirs à 16 m ou moins dans la bande DEC-155 ; en sortir ne condamne pas seul, au propriétaire avec le détail.
- **Gardes** : autres buts et D-83 (hors buts entrés balle au pied) dans leur bande, pertes, batterie, gardes des dettes, `ECRAN-01`. Touches, corners, sorties de but : hausse attendue écrite avant, affichée, jamais visée.
- **Buts en plus** : écrits avant la série, comptés à part, **jamais compensés ailleurs** (propriétaire, 26/12/2026).
- **Baisse par construction des « autres buts » et de la D-83** (Fred, niveau 2, 26/12/2026, règle ajoutée après l'essai et avant la série) : au comptage, 0,25 but par match suivait une entrée (il devient « balle au pied ») et 0,38 venait après une sortie (le jeu s'arrête avant), soit 0,63 [0,48 ; 0,78], borne haute, et 1,9 point de D-83. Hausse au-delà de la bande : garde cassée ; entre 0 et la bande : « au-dessus de l'attendu ». Baisse dans la bande : tenue ; jusqu'à la bande plus 0,63 but (1,9 point) : « baisse attendue, compatible », pas « tenue » ; au-delà : non expliquée, propriétaire. Chance de but des tirs abandonnés affichée à côté, sans l'ajouter.
- **Suite et rejeu** (idem) : K1 ou K2 manqué, défaut de code, corrigé puis joué sur graines neuves. K3 manqué, K4b en hausse ou garde cassée : **un seul rejeu en tout**, 200 matchs par moteur, graines 4 400 à 4 599 (4 200 à 4 399 avant la première série, prises depuis par la seconde), lu pour toutes les lignes en alerte ; redonné : arrêt et propriétaire ; non redonné : incertain, propriétaire, les deux séries côte à côte. Sans rejeu, au propriétaire directement : K4a manqué, baisse non expliquée, « non tenu, cause gardien passif ».

## Essai du correctif (26/12/2026, 18 matchs appariés, graines 9 400 à 9 417, exclues ; `L201-essai.log`, sonde `l201_avant_apres.py`, version finale au contrôle)

- K1 4,00 -> 0 par match ; K2 86 reprises justes sur 86 ; K4a 1,52 -> 0,13 ; K4b 3,86 -> 2,82 ; K5 19,8 -> 20,0 ; touches 7,1 -> 9,4 ; autres buts 5,17 -> 4,78 (dans la bande).
- **Buts 5,17 -> 7,17 par match, + 2,00 [+ 0,17 ; + 3,89]**, dont 2,39 entrés balle au pied [1,78 ; 3,06] : **au-dessus de l'attente écrite** (+ 0,56 à + 0,94). Le surplus vient surtout du nouveau choix d'entrer (0,92 par 90 min exposées).
- K3 A 0,69 -> 1,96, au-delà de la bande ; K3 B 14 buts sur 14 choix, contre 29,6 % au tir abandonné.
- **Les 43 buts entrés, relus un par un** (`l201_entrees.py`, `L201-entrees.log`) : 41 par un attaquant ; le ballon passe à 1,5 m ou moins du gardien, debout et sans geste, dans 37 cas, à 1 m ou moins dans 30. C'est le défaut du `L100a1`, que le mur cachait. 2 par un gardien dans son propre but (9 410 à 4 754 s, 9 417 à 2 235 s), balle au pied après un contrôle raté.
- **Suite proposée par Fred** (niveau 3 ; propriétaire, 26/12/2026 : « Oui, garde ces buts jusqu'au plongeon ») : finir le `L201` seul, série de 200 ; `L100a1` aussitôt après, jugé contre lui ; **pas de fusion du `L201` sans le `L100a1`**. Repli : garder la règle du ballon, retirer le choix d'entrer.
- **Dettes proposées** : gardien emmené dans son but pendant un contrôle (le ballon suit la course, même racine que le contrôle vers le but adverse) ; ballon libre qui entre dans le but sans tir en vol : corner ou sortie de but au lieu d'un but (`_step_loose_ball`), environ 1 par match à l'essai, dans les deux moteurs (`l201_libres.py`, `L201-libres.log` : surtout des tirs contrés).
- **K3 C** à l'essai : 76,7 % [60,0 ; 90,9] des entrées en conduite, gardien passif à portée. Verdict annoncé si la série confirme : « non tenu, cause gardien passif ».
- **Suite complète** (PC, `-n 18`, 8 min 10, `L201-suite.txt`) : 5 279 passés, 5 ignorés, 2 échecs : série de référence des dettes périmée (attendu, batterie à rejouer) ; `test_close_shot_facing_goal_still_wins`, scène sans gardien où entrer dans le but vide vaut mieux que tirer (gardien ajouté à la scène, assertion gardée, cas du but vide vérifié à part).

## Série (à venir)

200 matchs par moteur, graines 4 000 à 4 199, PC, 18 processus, une seule lecture ; ancien moteur : copie de `91ae86f3` (`C:\simulafoot-series\L201-base`). Batterie fixe et `ECRAN-01` à part, graines 0 à 99, contre `L101-banc-100.json` et `L101-ecran-100.json`.

- **Contrôle de sonde, premier passage : À CORRIGER** (26/12/2026), relevé des matchs jugé bon, corrections de lecture et de fiche seulement, faites avant la série sans nouveau passage demandé :
  - `--comparer` exige toutes les graines annoncées, une fois chacune (les deux tranches de 100 se lisent ensemble, à la fin) ; K3 C séparé pour les entrées choisies et non choisies ; nombre de tirs abandonnés sans aucune chance affiché.
  - Neutralité : `L201-neutre-2.log` ne contient que le nouveau moteur (9 sur 9) ; pour l'ancien, 9 sur 9 lu à l'écran, et ses 18 empreintes sont égales à celles de `L201-pilote.json`, dont 9 vérifiées sans sonde.
  - K2 recalcule la reprise et l'équipe ; la ligne et le point viennent du moteur (vérifiés à part par le contrôleur, 11 sur 11).
  - K3 C : en pratique, « le ballon est passé à 1 m d'un gardien debout » pendant la possession, contrôle compris ; il décrit les entrées et ne prouve pas seul la cause de la hausse (60 % déjà avec l'ancien moteur, 6 sur 10).
  - K3 B : la chance du tir abandonné ne compte pas le risque de se retourner (un peu trop haute, prudent) ; 7 des 14 valent 0, ce qui gonfle l'écart.
  - 200 matchs = 9 affiches différentes. Moteur testé, non commité, figé pendant les deux tranches : `git diff -- v2engine | sha256sum` = `2942ba5724ae3c3f`.

## Première série : K2 manqué, défaut trouvé et corrigé (26/12/2026)

200 matchs par moteur, graines 4 000 à 4 199, moteur `2942ba5724ae3c3f`, `L201-serie-200.log`.

- **K2 manqué** : 4 reprises fausses (943 justes, 4 retours à la faute). Les 4 : un attaquant extérieur sort par la ligne de but de gauche et le corner va à l'équipe qui défend. **Cause** : `exit_point` rendait x = 1e-16 au lieu de 0, et `restart.award` croyait le ballon sorti à l'autre bout (environ 4 % des points tirés au hasard sur cette ligne, 0 % à droite ; ordonnée des touches du bas aussi arrondie, sans effet sur la reprise). Défaut antérieur au ticket, qui touche aussi le ballon libre : compté par `l201_arrondi.py` (`L201-arrondi.log`) : 24 sorties sur 962 au mauvais camp en 54 matchs de l'ancien moteur, **0,44 par match** ; 0 sur 936 avec le moteur corrigé, mêmes graines. **Correction à la cause** : le point est exactement sur la ligne franchie (`geometry.exit_point`), six tests.
- **Autres lignes**, lues une fois : K1 4,09 -> 0 ; K3 A 0,85 -> 1,34 (+ 0,48 [+ 0,27 ; + 0,70]), B + 48,3 points [+ 40,1 ; + 56,2], C 69,0 % [63,4 ; 74,5] : « non tenu, cause gardien passif » ; K4a 1,37 -> 0,27, tenu ; K4b 4,45 -> 3,43, tenue ; **K5 21,4 -> 19,5, − 1,88 [− 2,70 ; − 1,08], hors bande** ; **tirs 34,6 -> 32,6, − 2,03 [− 2,97 ; − 1,11], hors bande** (affichés, pas une garde de la fiche, donc sans rejeu) ; buts 5,70 -> 6,76, dont 1,82 balle au pied ; autres buts − 0,75 et D-83 − 1,28 point, « baisse attendue, compatible » ; pertes tenues ; gardien dans son but 0,07 -> 0,09.

## Seconde série, celle qui juge

- Règle écrite avant la première : « K2 manqué, défaut de code, corrigé puis joué sur graines neuves ». **200 matchs par moteur, graines 4 200 à 4 399**, mêmes critères, une seule lecture ; elle seule juge, la première reste affichée à côté, jamais additionnée. Ces graines étaient réservées au rejeu d'une alerte, dont aucune ligne n'a eu besoin ; un rejeu éventuel prendrait 4 400 à 4 599.
- **Ajout à la sonde, déclaré** : tirs, tirs à 16 m ou moins et buts venus après une sortie, dans la même action (ancien moteur ; le nouveau arrête le jeu, donc 0 par construction ; limite : une action ouverte à la mi-temps déborde sur la seconde période). Explication de K5 née de la première série, jugée sur d'autres graines.
- **Lecture de K5** (contrôleur de sonde, puis Fred, niveau 2, confiance moyenne, 26/12/2026 ; règle posée **après** avoir vu K5 sortir de sa bande, avant la seconde série). Taux = tirs proches hors tirs d'après une sortie, par 90 min de jeu exposé (par match, l'ancien moteur perdrait ces tirs sans perdre le temps où ils ont eu lieu, ce qui cacherait une baisse). Tolérance : 0,67 choix d'entrer par match à la première série, soit 0,78 par 90 min exposées, figée ; c'est un maximum (chaque choix remplacerait un tir). K5 dans sa bande : tenu, ou « tenu, taux en baisse » (cité au propriétaire) si le taux sort de la sienne. En baisse hors bande : « compatible » si le taux ne baisse pas de plus que sa bande plus 0,78, sinon « non expliquée » ; « compatible » n'est pas « expliquée » : choix d'entrer mesurés affichés à côté, tolérance figée. Troisième cause possible, affichée sans élargir la tolérance : plus de buts, donc plus d'engagements au centre. En hausse hors bande : à expliquer. Hors bande : propriétaire dans tous les cas, avec « tirs », lus de la même façon ; jamais de réglage de volume.
- **Changement de verdict entre les deux séries** : les deux résultats vont au propriétaire, côte à côte.
- **Moteur testé** : `git diff -- v2engine | sha256sum` = `0dc05d0c1e0bd575`, figé pendant les deux tranches.
- **Contrôle de sonde** (second passage, 26/12/2026) : `À CORRIGER`, relevé des matchs jugé bon, cinq corrections de lecture et de fiche faites, série possible ensuite sans nouveau passage. Sonde `2ad02658daf69d95`. Neutralité refaite sur les deux moteurs, 9 sur 9 chacun (`L201-neutre-3.log`) ; les 4 matchs fautifs rejoués (4003, 4038, 4117, 4154) : 19 reprises justes, 0 fausse.
- Batterie et `ECRAN-01` à rejouer sur le moteur corrigé : `L201-banc-100.json` est périmé.

### Résultat (26/12/2026, 200 matchs par moteur, `L201-serie2-200.log`)

| Critère | Avant -> après | Verdict |
|---|---|---|
| K1 | 3,73 -> 0 par match | tenu |
| K2 | 932 justes, 0 fausse, 2 retours à la faute | tenu |
| K3 | A 0,79 -> 1,09 par 90 min exposées (+ 0,31 [+ 0,13 ; + 0,48], bande 0,17) ; B + 54,5 points [+ 45,7 ; + 62,8] (87,0 % marqués contre 32,5 % au tir ; 40 des 108 tirs abandonnés sans aucune chance) ; C 70,4 % [64,2 ; 76,6] | **non tenu, cause gardien passif** : gardé par le propriétaire jusqu'au `L100a1` (« Oui, garde ces buts jusqu'au plongeon ») |
| K4a | 1,44 -> 0,34 [− 1,29 ; − 0,92] | tenu |
| K4b | 4,18 -> 3,76, bande 0,37 | tenu |
| K5 | 21,1 -> 19,6 par match, − 1,56 [− 2,40 ; − 0,73], bande 1,06 ; taux 22,9 -> 23,0 | **baisse compatible**, propriétaire : hors tirs que l'ancien moteur laissait venir après un ballon déjà sorti, le taux ne bouge pas |
| Buts | 5,50 -> 6,38 (+ 0,88 [+ 0,46 ; + 1,30]), dont 1,47 balle au pied ; 0,72 but par match venait après une sortie dans l'ancien moteur | comptés à part, jamais compensés |
| Autres buts, D-83 | − 0,58, « baisse attendue, compatible » ; 16,1 -> 15,0 %, tenue | |
| Pertes, tirs | 172,1 -> 171,9 ; 34,2 -> 32,8 | dans la bande |

Verdicts changés entre les deux séries : K2 (corrigé), « tirs » (hors bande, puis dedans), D-83 (« compatible », puis tenue). Affichés : gardien dans son but 0,08 par match dans les deux moteurs, un but tous les 12 à 13 matchs désormais ; corners 4,28 -> 3,69, sorties de but 13,4 -> 14,4, touches 7,9 -> 9,1.

### Batterie, effet à l'écran, dettes (graines 0 à 99, PC, moteur `0dc05d0c1e0bd575`)

- **Batterie** contre le `L101` (`L201-batterie.log`) : 11 clés sur 12 au vert (tirs par équipe 17,2 -> 16,8, face-à-face 17,2 -> 16,7, tirs dans les 15 s d'une perte 7,5 -> 6,9). **Une alerte : buts 5,65 -> 6,91**. Pas de rejeu sur les graines 100 à 199, déclaré : la hausse est déjà établie sur deux séries appariées de 200 matchs, autres graines, et gardée par le propriétaire (DEC-300).
- **Contre la porte 1**, en information (`L201-batterie-porte1.log`) : pressings récupérateurs − 23 % (D-82), course rapide − 12 %, déjà connus ; buts + 20 %.
- **`ECRAN-01`** (`L201-ecran-comparaison.log`) : course inutile après une passe 1 537 -> 1 532 m, attaquant laissé seul 20,0 -> 20,0 %, dans la bande.
- **Gardes des dettes** : course rapide des DC + 6,8 m [− 2,6 ; + 16,1], des MDC + 6,4 m [− 18,3 ; + 31,0], ballons libres disputés − 1,2 [− 3,8 ; + 1,5].
- **Écarts établis du banc** (`L201-banc-comparaison.log`, refait sur le moteur livré, 3 583 indicateurs testés). **Attendus** : touches 7,2 -> 8,7, engagements + 1,3, temps de jeu effectif 76,5 -> 75,3 %, tirs pris d'un peu plus loin (+ 0,7 m) et chance moyenne du tir plus basse, « occasions franches refusées » 39 -> 63 % (le joueur entre dans le but au lieu de tirer : refus pour une passe 0,22 -> 0,12, puis ballon perdu 0,07 -> 0,11 par match ; indicateur à lire désormais avec les buts balle au pied). **Cause non mesurée**, ni critères ni gardes : crochets par équipe 10,02 -> 9,13 (− 0,90 [− 1,40 ; − 0,39] ; hypothèse non vérifiée : moins de longues possessions collées aux lignes ; nouvelle base pour la phase 4), sprints dans le temps additionnel de la première période 2,85 -> 2,22 par joueur et par 15 min (− 0,63 [− 0,94 ; − 0,33] ; les autres tranches ne montrent pas d'écart établi), largeur sans ballon + 0,29 m [+ 0,16 ; + 0,43], distance du gardien à son but − 0,11 m [− 0,17 ; − 0,05], prises d'information + 0,30 par joueur et par minute [+ 0,17 ; + 0,43] ; liste entière au relevé.

- **« 99 contre 11 »**, contrôle complet (`L201-controle-99.log`) : 32 graines, 11 paires confirmées, les deux tests passent. **Suite complète** (PC, `-n 18`, 8 min 04, `L201-suite.txt`) : 5 289 passés, 5 ignorés sur le moteur précédent (compte final plus bas). **Déterminisme** : 9 matchs joués deux fois par moteur, mêmes empreintes (`L201-neutre-3.log`, moteur précédent `0dc05d0c1e0bd575`) ; moteur livré `fab8b64ac9153dba` : 18 matchs rejoués sans la sonde (graines 4 200 à 4 217), 18 empreintes identiques à la série qui juge (`L201-neutre-final.log`).

**K5, baisse des tirs proches** : propriétaire, 26/12/2026 : « Oui, accepte cette baisse des tirs proches » (DEC-300).

**Gardien qui entre dans son but** (Fred, niveau 3) : propriétaire, 26/12/2026 : « Oui, accepte ces buts pour l'instant » (D-106, DEC-300).

## Revue de l'expert (26/12/2026, premier passage : `APPROVED_WITH_RESERVATIONS`)

- **A1, FOND** : un adversaire qui touche le ballon dans le pas où il franchit la ligne annule le but, mais ne prend jamais le ballon, jugé sorti au pas suivant (défaut antérieur). Vérifiée par la scène prolongée d'un pas et comptée (`l201_interceptes.py`, `L201-interceptes.log` : aucun cas sur 118 matchs). Position de Claude : comme l'expert, dette sans changement du moteur ici. Propriétaire, 26/12/2026 : « Oui, accepte cette réserve et corrige ce défaut plus tard » (D-108).
- **A2, RÉDACTION** : chiffres des séries de 200 ajoutés à D-105. **A3, RÉDACTION** : DEC-299 dit que l'extension aux touches vient de Fred et de la fiche ; signalé au propriétaire dans la même question.
- **A4, facultatif, non fait** : `freinage.py` cite encore `restart.exit_point` ; à corriger au prochain ticket qui touche `v2engine/` (un commentaire changé périmerait la série de référence).

**Contrôle qualité, premier passage : `REFUSÉ`** (26/12/2026). Un porteur de l'équipe extérieure posé exactement en x = 0 voyait une conduite sur le côté comme un but certain (cos(90°) = 6e-17 dans `decision.dribble_options`) : vérifié, corrigé à la cause (direction exactement parallèle à la ligne). Deux tests manquants ajoutés (porteur en course sans touche ni contrôle ; conduite qui sort à côté du but), plus la conduite le long de la ligne : 23 tests dans le fichier à ce passage (24 ensuite), chacun des trois nouveaux échoue sans la ligne qu'il protège.

**Contrôle qualité, second passage : `VALIDÉ`** ; test conseillé ajouté (joueur presque arrêté, ballon au pied sans contrôle).

**Mesures rejouées sur le moteur final** (`fab8b64ac9153dba`), car toute modification périme un relevé. Une comparaison match à match ne suffit pas : sur 4 graines, 2 matchs changent. Premier écart relu sur les deux (4200 et 4201) : le point visé d'une conduite sur le côté, à moins de 2 m de la ligne x = 0, change de 1e-16 m, puis le match prend un autre cours ; pas de changement de comportement. **Écrit avant lecture** : la série « après » (graines 4 200 à 4 399) est rejouée et comparée au même « avant », mêmes critères ; c'est elle qui juge le moteur livré, la précédente reste à côté ; un verdict qui change va au propriétaire. Batterie, `ECRAN-01`, « 99 contre 11 » et suite complète rejoués aussi.

### Résultat du moteur livré (`fab8b64ac9153dba`, 200 matchs par moteur, `L201-serie3-200.log`), celui qui juge

| Critère | Avant -> après | Verdict |
|---|---|---|
| K1 | 3,73 -> 0 par match | tenu |
| K2 | 934 justes, 0 fausse, 2 retours à la faute | tenu |
| K3 | A 0,79 -> 1,21 (+ 0,42 [+ 0,25 ; + 0,60], bande 0,18) ; B + 58,5 points [+ 50,2 ; + 66,2] (89,5 % marqués contre 31,0 %) ; C 73,3 % [68,0 ; 78,9] | non tenu, cause gardien passif, gardé (DEC-300) |
| K4a, K4b | 1,44 -> 0,44 ; 4,18 -> 3,64, bande 0,38 | tenus |
| K5 | 21,1 -> 19,5 par match, bande 1,06 ; taux 22,89 -> 22,88 | baisse compatible, acceptée (DEC-300) |
| Buts | 5,50 -> 6,43 (+ 0,93 [+ 0,52 ; + 1,36]), dont 1,58 balle au pied | comptés à part |
| Autres buts | 5,50 -> 4,86 (− 0,64, bande 0,40) | baisse attendue, compatible |
| **D-83, hors entrées** | 16,07 -> 14,82 % (− 1,26 [− 2,34 ; − 0,15], bande 1,09) | **« tenue » devient « baisse attendue, compatible »**, comme à la première série ; propriétaire, 26/12/2026 : « Oui, accepte cette petite baisse de réussite des tirs » (DEC-300) |
| Pertes, tirs | 172,1 -> 172,1 ; 34,2 -> 32,8 | tenues |

Affichés : gardien dans son but 0,08 -> 0,07 ; corners 4,3 -> 3,7, sorties de but 13,4 -> 14,5, touches 7,9 -> 9,0. Batterie rejouée (`L201-banc3-100.json`) : 11 clés sur 12 au vert, buts 5,65 -> 6,95 en alerte ; tirs par équipe 17,2 -> 16,7, face-à-face 17,2 -> 16,6, tirs dans les 15 s d'une perte 7,5 -> 6,8 ; course rapide des DC + 5,1 m [− 4,8 ; + 15,0], des MDC + 0,1 m [− 25,3 ; + 25,6] ; ballons libres disputés − 2,1 [− 4,7 ; + 0,6]. Suite complète rejouée (PC, `-n 18`, 8 min 02, `L201-suite.txt`) : **5 294 passés, 5 ignorés**, aucun échec ; « 99 contre 11 » rejoué : 32 graines, 11 paires confirmées, les deux tests passent. `ECRAN-01` rejoué (`L201-ecran-comparaison.log`) : course inutile après une passe 1 537,42 -> 1 532,51 m (− 4,91 [− 35,77 ; + 25,95]), attaquant seul 19,97 -> 20,05 % (+ 0,08 [− 0,35 ; + 0,52]), dans la bande. Les chiffres de batterie écrits plus haut viennent du moteur précédent (`L201-banc2-100.json`, non commité).

## Hors périmètre

Plongeon (`L100a1`), choix entre tirer et entrer dans le but (relu au `L100c`), ballon libre et tirs (déjà jugés).

## Estimation

| Poste | Durée |
|---|---|
| Analyse, sonde et comptage | 45 min |
| Développement | 35 min |
| Tests | 35 min |
| Intégration, vérifications, clôture | 50 min |
| **Total** | **2 h 45** |

Confiance moyenne : le choix du porteur près de la ligne peut demander un second avis de Fred. Temps machine à part : comptage 16 min, séries avant et après, « 99 contre 11 », suite complète.

**Temps réel** : environ 3 h 25 (205 min, estimé 2 h 45, + 24 %), déduit de l'horloge ; machine environ 6 h (deux séries de 200 matchs par moteur au lieu d'une, série « après », batterie, écran et suite rejoués après la correction du contrôle qualité). `L201-banc-100.json` (moteur d'avant la correction de l'arrondi) est périmé et n'est pas commité.

## Acceptance criteria

- [x] S1 à S3 lues, hausse attendue des buts écrite avant la série
- [x] Scènes : entrée dans le but, sortie par chaque ligne, contre son camp, adversaire qui touche d'abord, receveur arrêté au bord, gardien ballon en main, coup franc
- [x] Série appariée, batterie, gardes des dettes, `ECRAN-01`, « 99 contre 11 »
- [x] Registre des couches, carte des attributs, indicateurs à jour
- [x] Déterminisme (deux exécutions, PC) ; suite complète passée

## Comments

**27/12/2026, clôture.** Expert, passage 1 : APPROVED_WITH_RESERVATIONS (A1 FOND, A2 et A3 RÉDACTION, A4 facultative) ; passage 2 sur le moteur livré : A2 et A3 levées, A5 et A6 RÉDACTION ; passage 3 : A5 et A6 levées, seule A1 reste ouverte, acceptée par le propriétaire le 26/12/2026 (« Oui, accepte cette réserve et corrige ce défaut plus tard », D-108). Contrôle qualité : REFUSÉ (passage 1), puis VALIDÉ (passages 2 et 3). Clôture : VALIDÉ. Fusion dans `main` : jamais sans le `L100a1` (DEC-300), et après la porte 3.
