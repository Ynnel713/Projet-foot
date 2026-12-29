# L190a: L'espace du receveur se perd-il avant ou pendant la passe ? (avant tout code du `L190`)

**Status:** livré (29/12/2026), validé expert + QC ; suite : `L190b` (DEC-333, propriétaire, 29/12/2026 : « A »)

**Origine :** décision du propriétaire du 29/12/2026, « A », en réponse à la question posée à la clôture du `L45a` (DEC-332) : fermer le `L45` sans code et commencer le `L190` par une mesure. Question de D-59 : celui qui reçoit est trop serré ; choix de passe, ou défenseurs qui convergent pendant le vol ?

**En quoi il consiste :** rien ne change dans le jeu. Pour chaque passe au sol reçue par un coéquipier, on relève l'adversaire le plus proche du receveur quand la passe part, puis quand elle arrive, avec le même lecteur dans le moteur et sur les 20 matchs réels SkillCorner.

**Classification :** mesure seule (aucun fichier de `v2engine/`). **Critère d'arrêt :** une série, une extension au plus ; aucun code du `L190` avant la réponse du propriétaire sur ce résultat (DEC-332).

**Blocked by :** rien. **Bloque :** `L190` (son diagnostic en cinq points et son code).

**Effet attendu à l'écran, et indicateur qui le mesure (DEC-187) :** le receveur a, ou non, le temps de contrôler avant d'être pris ; indicateur direct : distance de l'adversaire de champ le plus proche quand il prend le ballon.

## Contrat, écrit avant toute mesure

Plan de Fred (DEC-332). Seuils d'instrument ; aucun n'est une constante du moteur.

**Déjà vu, à déclarer :** à la réception, moteur d'avant le `L195` : adversaire à 3 m ou moins 27,2 % contre 14,6 % au réel ; médiane 4,23 m contre 7,61 m pour les réceptions suivies d'un contrôle et d'une passe (`L194-analyse-100.log`). Appelants servis, moteur seul : 6,7 m au départ de la passe, 4,2 m à la réception (`L45a`). Au départ de la passe, **aucun chiffre réel n'a été lu**.

**Unité :** passe au pied, au sol, du jeu courant, reçue par un coéquipier de champ autre que le passeur, sans possession d'un autre joueur entre les deux.
- Moteur : hors centres, passes levées, têtes, relances à la main, ballons perdus, remises en jeu. Départ : juste avant l'exécution de la passe. Réception : premier pas où le receveur tient le ballon.
- Réel : possession finie par une passe, suivie d'une `pass_reception` de la même équipe dans la même période ; hors têtes, relances à la main et possessions au début inconnu (engagements) ; ballon sous 1 m pendant la première seconde du vol (filtre du `L193`), receveur vu par la caméra aux deux instants. Départ : `frame_end` du passeur ; réception : `frame_start` du receveur. Les remises en jeu elles-mêmes n'y sont pas des possessions.

**Mesures :** D0 et D1, distance du receveur à l'adversaire de champ le plus proche, au départ et à la réception, plafonnée à 15 m. T, durée du vol. L, distance du passeur au départ au receveur à la réception.

**À passe égale :** écarts réel − moteur dans chaque case (L : 10, 15, 20, 30 m ; T : 0,7, 1,1, 1,6 s ; tiers du terrain du receveur au départ), puis moyenne pondérée par nos passes. Seules comptent les cases d'au moins 20 passes de chaque côté ; elles doivent couvrir 80 % de nos passes, sinon aucun verdict.
- **E** = écart à la réception (D1 réel − D1 moteur) ; **E0** = le même au départ (D0) ; **V = (E − E0) / E**, part de l'écart née pendant le vol.
- Intervalles à 95 %, rééchantillonnage des matchs des deux côtés, cases fixées sur l'échantillon entier.

**Règle de lecture**

| Résultat | Verdict | Suite (DEC-108) |
|---|---|---|
| E sous 1 m en borne haute | pas de défaut | question close, D-59 aussi ; propriétaire informé |
| E au-dessus de 1 m en borne basse, V à 50 % ou plus et borne basse au-dessus de 30 %, dans tous les cas qui votent | **pendant la passe** | propriétaire avant tout code : le correctif toucherait la défense, la course du receveur ou la vitesse du ballon, hors du `L190` écrit |
| E au-dessus de 1 m en borne basse, V sous 30 % en borne haute, dans tous les cas qui votent | **déjà là au départ** | `L190` comme écrit, son diagnostic d'abord ; propriétaire |
| moins de 80 % de nos passes dans les cases retenues, cas de base | aucun verdict | dette, propriétaire, aucun autre diagnostic sur cette question |
| tout le reste | ambigu | une extension (graines 12 300 à 12 335, réunie à la série) seulement si l'intervalle de V est plus large que ± 10 points ou si celui de E contient 1 m ; sinon, ou encore ambigu après elle : dette, propriétaire, aucun autre diagnostic sur cette question (DEC-256) |

**Cas qui votent :** base ; réel décalé de − 2 et + 2 images au départ, puis à la réception ; adversaire le plus proche vraiment vu par la caméra aux deux instants ; réel sans les suites d'arrêt de jeu ni les phases de coup de pied arrêté ; bruit de 1 m par axe sur les positions du moteur (tirage à part, hors du match) ; pondération par les passes réelles au lieu des nôtres ; **longueur et tiers égaux, sans la durée** (la base compare à durée de vol égale et retire donc de V l'espace perdu parce que notre ballon voyagerait plus lentement ; ce cas le garde) ; toutes passes confondues, sans égaliser. « Pas de défaut » et « aucun verdict » se lisent sur la base seule ; un autre cas sous 80 % de couverture rend la lecture ambiguë.

**La zone ambiguë est large, dit d'avance** (ordres de grandeur du contrôleur, sans lecture des vraies moyennes) : les cas qui votent exigent en pratique V d'environ 0,60 à 0,65 ou plus à la base pour « pendant la passe », et d'environ 0,12 à 0,17 ou moins pour « déjà là au départ ». Entre les deux : ambigu, quel que soit le nombre de matchs, donc dette et propriétaire. Ces cas gardent leur vote : les instants exacts de SkillCorner ne sont pas documentés. E0, E et V sont rapportés dans tous les cas, sans désigner de moment s'ils ne le permettent pas.

**Sans vote :** décalages de ± 5 images ; part à 3 m et à 5 m ou moins, médianes ; perte du vol à D0 égal aussi (D0 : 2, 4, 6, 9 m) ; partage de la perte entre l'adversaire qui s'approche et le receveur qui va vers lui (adversaire le plus proche à la réception, suivi depuis le départ) ; **ce qui se joue au départ** : distance moyenne de l'adversaire à tous les coéquipiers de champ du passeur, et avance du receveur choisi sur cette moyenne (coéquipiers tous plus serrés, ou passeur qui choisit moins bien) ; vitesse du ballon ; zone de D-59 (réception entre 16,5 et 30 m de la ligne de but, tiers central) : libre à 5 m, départ et réception ; receveur visé des passes au sol manquées, au départ.

**Dit d'avance :** la mesure porte sur les passes réussies ; une passe où l'adversaire arrive le premier n'y est pas, d'aucun côté. L'écart à la réception existe déjà au `L194` ; E au-dessus de 1 m est donc attendu. « Pendant la passe » ne dira pas pourquoi : c'est un moment, pas une cause dans le code. Au réel, exiger un receveur vu par la caméra écarte environ 13 % des passes, plutôt plus libres (9,1 m contre 6,8 à la réception, 6 matchs) : E est plutôt sous-estimé, V bouge de 0,03 au plus.

**Série :** 36 matchs, vraies notes, graines 12 200 à 12 235, GitHub ; 20 matchs réels. **Puissance :** demi-largeur de V visée, 10 points au plus ; calcul du contrôleur, part du réel seule : 3 à 5 points si E vaut 2 m, 4 à 6,5 si E vaut 1,5 m. Une extension n'ajoute que des matchs du moteur.

**Contrôles avant la série :** empreintes identiques avec et sans la sonde ; relecture indépendante de passes, moteur et réel, depuis les positions brutes ; fautes plantées vues par les tests ; chaque verdict atteignable ; chiffres du `L194` retrouvés à la réception, à l'ordre de grandeur près (moteur changé depuis, population voisine).

## Validation de la sonde (29/12/2026, avant la série)

`scripts/sonde_espace_receveur.py`, `tests/test_sonde_espace_receveur.py` (67 tests, dont 6 ajoutés à la revue de clôture). Un champ ajouté à `scripts/suivi_reel.py` : le numéro d'image de la source.

- **Elle ne change pas le match** : empreintes identiques avec et sans elle (graines 3 et 5, 12 min ; graine 4 dans les tests).
- **Relecture indépendante, moteur** : 308 passes reprises depuis les seules positions relevées à chaque pas (graines 3 et 5). Départ, réception, durée et premier porteur retrouvés 308 fois sur 308 ; distances à 0,005 m près (arrondi du relevé).
- **Relecture indépendante, réel** : 24 passes de deux matchs reprises depuis les images brutes, sans les outils de la sonde : longueur, durée, distances au départ et à la réception identiques.
- **Chiffre du `L194` retrouvé au réel** : adversaire à 3 m ou moins à la réception 14,5 % (9 130 passes), contre 14,6 %.
- **Chaque verdict est atteignable** (tests).
- **45 fautes plantées** dans une copie de la sonde (gardien compté, photo prise au mauvais instant, camp inversé, seuils décalés, tirage dans le hasard du match, etc.) : 41 vues au premier essai, 4 après l'ajout de tests ; 45 sur 45. À la revue de clôture, 13 de plus sur le branchement des cas qui votent, les seuils exacts et le numéro d'image : 13 sur 13 avec les tests ajoutés.

**Chiffres vus avant la série** : les 24 passes réelles ci-dessus, une par une, départ compris ; aucune moyenne réelle au départ. Moteur, deux fois 10 min : à la réception, 36 % à 3 m ou moins, médiane 4,2 m. Aucune règle changée depuis, sauf les corrections du contrôleur ci-dessous, écrites avant la série.

**Contrôleur de sonde, passage 1 (29/12/2026) : `À CORRIGER`**, enregistrement des matchs sans reproche, défauts dans la règle de lecture : (1) à durée de vol égale, l'effet d'un ballon trop lent disparaissait de V (à l'essai, 9,4 m/s contre 11,0 au réel) : un cas qui vote ajouté ; (2) zone ambiguë large, non dite : écrite ; (3) « aucun verdict » sans suite : ajoutée ; (4) sélection par la caméra et (5) puissance : écrites. Il a retrouvé la neutralité, le `L194` et un match réel de son côté.

**Passage 2 : `SÉRIE POSSIBLE`** (enregistrement identique au passage 1 ; les quatre fautes survivantes, rejouées par lui, sont vues). Remarque : si la base disait « pas de défaut » alors que le cas sans la durée montre E au-dessus de 1 m, le signaler au propriétaire.

## Résultats (29/12/2026, GitHub, moteur `217221a2`, `mesures/L190a-serie.log`)

36 matchs du moteur (38 387 passes reçues), 20 réels (9 130). Neuf lots joués d'un coup, empreintes des fichiers vérifiées.

**Verdict déclaré : ambigu, sans extension.** L'espace se perd avant **et** pendant la passe.

| | Au départ (E0) | À la réception (E) | Part née pendant le vol (V) |
|---|---|---|---|
| Base, écart réel − moteur | + 0,82 m [+ 0,66 ; + 0,95] | + 1,87 m [+ 1,69 ; + 2,03] | 0,56 [0,51 ; 0,62] |

- Huit cas sur onze disent « pendant la passe ». Trois sont ambigus, tous des décalages d'images du réel : départ + 2 (V 0,42), réception + 2 (borne basse de E à 0,80 m, donc sous 1 m), réception − 2 (V 0,50, juste sous la moitié avant arrondi). La zone ambiguë large, annoncée avant la série, a joué.
- Pas d'extension : demi-largeur de V de 5,5 points (10 au plus), intervalle de E loin de 1 m. La condition se lit sur la base seule (`extend`, codé avant la série ; le contrat ne le disait pas) ; prise sur chaque cas, elle serait remplie par réception + 2 et départ − 2. Une extension n'aurait de toute façon pas levé l'ambiguïté : elle n'ajoute que des matchs du moteur, et « départ + 2 » a une borne haute de 0,47 pour V. Le doute vient des instants exacts du réel, pas du nombre de matchs.
- Comme prévu au contrat : dette (D-137), propriétaire, aucun autre diagnostic sur le **moment**.

**Sans vote : ce qui se passe à chaque moment**

- **Au départ, le passeur sert un joueur moins libre.** L'ensemble des coéquipiers n'est pas plus serré qu'au réel (adversaire à 7,32 m en moyenne contre 7,13). Mais le receveur choisi n'est plus libre que cette moyenne que de 0,46 m, contre 1,63 : + 1,04 m [+ 0,92 ; + 1,17] à passe égale.
- **Pendant le vol, ce qui nous distingue du réel, c'est le receveur, pas le défenseur.** En brut, l'adversaire se rapproche de 2,72 m chez nous et de 3,11 m au réel ; notre receveur se rapproche de 1,86 m, le vrai s'éloigne de 0,68 m. Nos défenseurs convergent donc aussi, mais pas plus que les vrais. À passe égale, le rapprochement dû à l'adversaire est un peu plus grand au réel (+ 0,31 m) ; celui dû au receveur est bien plus grand chez nous (réel − moteur − 2,53 m [− 2,62 ; − 2,45]).
- **L'espace perdu en trop pendant le vol est d'environ 1 m**, pas 2,5 : 1,05 m (E − E0), 1,33 m à espace de départ égal aussi. Les 2,53 m suivent un seul adversaire, celui qui sera le plus proche à la réception.
- À 3 m ou moins à la réception : 30 contre 15 %. Au départ : 9 contre 7 %.
- Ballon plus lent (9,9 contre 11,4 m/s), sans effet notable : la perte en trop reste de 1,09 m sans égaliser la durée.
- **Devant la surface (D-59)**, libre à 5 m : 37 contre 46 % au départ, 15 contre 24 % à la réception (221 passes réelles, sans égaliser). La même part se perd pendant le vol des deux côtés ; l'écart semble déjà là au départ, simple indication : les intervalles se touchent (37 [34 ; 39] contre 46 [39 ; 54]). **La référence réelle dépend de la définition** : le `L54b1` lisait 54,2 % de receveurs libres au réel (107 réceptions tenues au moins 3 images, d'après le porteur du suivi) pour 17,2 % au moteur, soit 37 points d'écart ; ici 24 % [19 ; 29] pour 15 %, soit 9 points (passes au sol, d'après les événements). Le moteur ne bouge presque pas. La différence de population est l'explication probable, non démontrée. L'ampleur de D-59 n'est donc pas établie : sa définition se fixe avant toute lecture au `L190`, et aucune cible ni priorité ne se prend sur 54,2 %. D-59 reste ouverte.
- Passes manquées : le receveur visé est à 6,81 m de l'adversaire au départ chez nous, 4,33 au réel. Les vrais passeurs manquent surtout des passes vers des joueurs serrés.

**Solidité, lecture après coup, sans valeur de verdict** (`mesures/L190a-apres-coup.log`) : l'écart dû au receveur tient dans tous les cas, ± 5 images comprises (valeurs centrales de − 2,45 à − 2,84 ; intervalles de − 2,34 à − 3,00), et dans les trois tiers du terrain (− 2,33, − 2,73, − 1,76). L'écart de choix tient à ± 2 images (+ 0,48 à + 1,53) mais **change de signe** à départ − 5 et réception + 5 : plus fragile. De même, à ces deux décalages, E0 s'inverse.

**Ce que la mesure ne dit pas :** « le receveur se rapproche » n'est pas encore « à cause de sa façon d'aller au ballon ». Lu dans le code, il court vers le premier point où il peut toucher le ballon (`anticipation.receiving_point`, `cerveau.py`, rôle `RECEVEUR`) sans lire l'adversaire ; mais il pouvait aussi courir déjà dans cette direction au départ. Hypothèse, pas une cause.

**Limites :** un seul championnat réel (20 matchs) ; joueurs réels hors caméra estimés, dans la moyenne des coéquipiers ; passes réussies seulement ; longueur mesurée jusqu'au point de réception, que la course du receveur change lui-même.

### Suite, soumise au propriétaire (avis de Fred, niveau 3, DEC-333 proposée)

Rien n'est appliqué. Fred conseille de garder le `L190` à son rang et de commencer par la course du receveur : une dernière mesure sans code (`L190b`), qui sépare l'élan qu'il avait au départ de ce qu'il change pendant que le ballon voyage ; règle proposée au propriétaire si elle est en cause ; puis le choix du passeur. Ce serait le troisième ticket de suite sans code gardé (`L45a`, `L190a`, `L190b`) : ensuite, cause nommée ou dette (DEC-256) ; le diagnostic du choix ne doit pas devenir un quatrième sur la même question. À dire au propriétaire : le contrat excluait un autre diagnostic « sur cette question » ; le `L190b` porte sur une question voisine (pourquoi le receveur se rapproche, et non quand l'espace se perd), tirée de lectures sans vote. C'est à lui d'accepter cette frontière. Deux points ajoutés au diagnostic du choix, lus dans le code : la gêne d'un receveur est nulle au-delà de 5 m (`possession.pressure`), et elle se juge là où il est, pas là où il recevra (`decision.py`, `keep`).

## Points à vérifier à l'écran

Aucun, le jeu ne change pas.

## Décisions de Fred

DEC-332 (plan de la mesure, validé par le propriétaire) ; DEC-333 (niveau 3, proposée).

## Estimation

| Poste | Durée |
|---|---|
| Analyse et contrat | 25 min |
| Sonde (moteur, réel, lecture) | 45 min |
| Tests et contrôles | 30 min |
| Lecture, documentation, clôture | 35 min |
| **Total** | **2 h 15** |

Confiance : moyenne. Hypothèses : fonctions de lecture du réel et de la sonde du `L45a` réutilisées. Machine à part : série de 36 matchs sur GitHub (environ 25 min), suite complète (environ 28 min).

Durée réelle : environ 1 h 50, clôture et second passage compris, contre 2 h 15 (− 19 %, approchée, déduite de l'horloge). Écart : outils du `L45a` et du `L194` repris, plan de Fred déjà écrit. Machine : série 10 min environ, suite 28 min 43, en recouvrement.

## Acceptance criteria

- [x] Règles écrites avant la série ; contrôleur de sonde `SÉRIE POSSIBLE` (DEC-260)
- [x] Sonde neutre, relectures indépendantes, fautes plantées prises
- [x] Série lue selon la règle : ambigu, extension non justifiée
- [x] Témoins de la phase : aucun, moteur inchangé
- [x] Suite complète passée : cloud, 29/12/2026, code figé : 5 843 passés, 0 ignoré, 28 min 43 ; attendu 5 782 + 61 = 5 843 ; puis 6 tests ajoutés à la revue de clôture, sonde et moteur inchangés, fichiers touchés rejoués (76 passés) : 5 849
- [x] `L45` clos sans code et ses sujets rangés (DEC-332)
- [x] Aucun code du `L190` ; suite présentée au propriétaire à la clôture (DEC-333)

## Comments

- 29/12/2026, Claude : moteur inchangé. Chiffres du moteur lus avec la révision `217221a2`, inchangée depuis le `L205` pour `v2engine/`.
- 29/12/2026, passage 1 (empreinte `28c1b8cd`) : contrôle qualité **`REFUSÉ`** : branchement des onze cas qui votent non testé (tests ajoutés, 13 fautes sur 13 prises ; sonde et série inchangées). Expert `APPROVED_WITH_RESERVATIONS` : une réserve `FOND` (référence réelle de D-59, 54,2 ou 24 % selon la définition, non signalée), quatre `RÉDACTION` (rôle du défenseur, cas lu pour l'extension, fourchette du receveur, renvois périmés) ; toutes corrigées, à revoir au passage 2.
- 29/12/2026, passage 2 (empreinte `e1a35037`) : expert `APPROVED`, sans réserve ; contrôle qualité `VALIDÉ` ; clôture `VALIDÉ`. Contrôle de forme : cinq nombres sans équivalent direct dans les relevés cités (seuils, essai avant la série, soustractions écrites dans le texte).
