# ATT-02a: Fidélité aux attributs, les sept attributs de défense entre 60 et 85

**Status:** livré (25/12/2026), validé expert + QC

**Origine :** premier des quatre sous-lots d'`ATT-02` (DEC-278). Délégation du propriétaire du 25/12/2026 : « Go l54c puis enchaine automatiquement sur les suivants. Considére que je valide automatiquement toutes les recommandations d'experts donc ne me sollicite pas tant que tu n'auras pas d'infos contraire. »

**En quoi il consiste :** rien ne change dans le jeu. Pour chacune des sept qualités de défense, on fait jouer dix joueurs notés 85 contre dix joueurs notés 60, dans le même match, et on regarde si la différence se voit.

**Classification :** mesure seule. **Critère d'arrêt :** au plus 1 200 matchs de série et 600 d'extension ; une extension au plus par attribut ; Tackling ou Aggression non visible (témoins) : forçage suspect, arrêt, aucun verdict ; sens inverse ou cause inconnue : retour au propriétaire. Aucun ticket pour un attribut non tranché (DEC-108).

**Blocked by :** `L54c`. **Bloque :** `ATT-02b`, porte 3 (`L106`).

## Contrat figé avant toute série (DEC-278, Fred, niveau 3)

**Qui est réglé** : les dix joueurs de champ d'une équipe à 85, les dix de l'autre à 60, sur un seul attribut ; toutes les autres notes, la place, le rôle et l'intensité de style restent. Le gardien garde ses vraies notes (il lit aussi Positioning et Anticipation). Affiche rejouée rôles inversés, même graine. Notes posées après la composition : la fiche du club ne bouge pas. Limite : l'effet d'un attribut par le style n'est pas vu.

**Affiches** : domicile `clubs[i % 18]`, extérieur `clubs[(i + 1 + (i // 18) % 17) % 18]` ; 54 graines de suite, 54 affiches distinctes.

**Une seule mesure vote par attribut.**

| Attribut | Mesure qui vote | Sens | Effet attendu à l'écran | Formule du moteur, 60 puis 85 |
|---|---|---|---|---|
| Tackling | part des duels disputés gagnés (définition du `L54c`) | + | il prend le ballon au lieu d'être passé | tacle gagné 0,435 → 0,743 face à Strength 65 |
| Marking | distance à l'attaquant marqué (m), attaquant à 25 m ou moins du but | − | il colle à son attaquant | 2,62 → 1,18 m |
| Positioning | distance à la place demandée (m), défense placée ; **proxy**, indicateur direct : retard du défenseur le plus reculé sur la médiane (m), ballon à plus de 25 m du but | − | il ne traîne pas derrière la ligne | erreur 2,16 → 0,50 m |
| Anticipation | passes adverses coupées, pour 100 ; **indicateur direct** : passes coupées par un joueur qui les a lues, pour 100 | + | il part avant l'attaquant et coupe | lecture 0,368 → 0,751 |
| Work Rate | vitesse du presseur désigné, à plus de 3 m du porteur (m/s) | + | il court presser au lieu de trotter | 0,780 → 1,000 de sa vitesse maximale |
| Teamwork | départs du bloc sans rôle vers le ballon, par 30 min de ballon adverse | − | il garde sa place au lieu de courir au ballon | 0,166 → 0,000 par tirage de 5 s |
| Aggression (tendance) | fautes, par 30 min de ballon adverse | libre | il va au contact et fait faute | faute 0,280 → 0,519 par tacle |

**Deux limites écrites avant la série.** (1) Les dix joueurs à 85 en Anticipation lisent mieux aussi quand leur équipe a le ballon (`decision.anticipation_share`, contexte `LIRE_L_INTENTION`) : l'équipe à 60 peut couper moins parce que l'adversaire passe mieux. « Visible » demande donc que les passes coupées **lues**, surtout défensives (un bon passeur évite aussi quelques lecteurs), soient établies dans le même sens. (2) Le retard de la dernière ligne est un proxy à la porte 2 (alignement) ; ici, il est l'effet annoncé lui-même (« il ne traîne pas derrière la ligne »).

**Compteurs, sans vote** : ce que la formule règle, relevé en match sur les mêmes gestes. Tackling : tacles gagnés par tacle tenté. Marking : distance à l'attaquant demandée au marqueur. Positioning : erreur de placement portée. Anticipation : passes adverses lues par un joueur de champ au moins, pour 100. Work Rate : allure demandée au presseur. Aggression : fautes par tacle. Teamwork : aucun, la mesure qui vote est déjà le tirage de la formule.

**Définitions.** *Marquage* : intention « marquer » dont la cible est du côté du but ; les suiveurs du pressing d'équipe, qui se placent du côté du ballon, sont écartés. *Presseur désigné* : intention « presser » (celui qui quitte le bloc n'en est pas un). *Départ* : intention dont le motif est « quitte le bloc » ; deux départs du même joueur séparés d'une seconde ou moins n'en font qu'un. *Fautes* : sifflées ou laissées à l'avantage. *Ballon adverse* : tenu par un joueur de champ adverse, jeu en cours. Relevés de position toutes les 0,5 s ; départs à chaque pas. 25 m, 3 m, 0,5 s, 1 s : réglages d'instrument.

**Écart relatif** = (85 − 60) / moyenne des deux. Intervalle à 95 % par rééchantillonnage des graines, les deux sens d'une affiche ensemble.

**Puissance** : pilote de 36 matchs, vraies notes, aucun attribut réglé. Taille par attribut : la plus petite de 36, 54 ou 108 graines dont l'écart détectable (8 fois sur 10) est de 13 % ou moins, pour la mesure qui vote et pour son indicateur direct ; sinon 108, et « absence non démontrable » écrit avant la série. Le 13 % vient du seuil de 15 % : pour que l'intervalle tienne dans ± 15 % 8 fois sur 10 quand l'effet est nul, l'erreur-type doit être de 4,6 % au plus, soit 2,8 × 4,6. Estimation prudente : elle contient l'écart de niveau des clubs, qui s'annule en série.

| Verdict | Condition |
|---|---|
| visible | intervalle hors de 0 dans le bon sens et écart d'au moins 15 % (tendance : sens libre) |
| établi, peu visible | intervalle hors de 0 dans le bon sens et écart sous 15 % ; ou écart d'au moins 15 % dont l'indicateur direct va en sens inverse, ou n'a pas d'effet (absence démontrée deux fois, comme ci-dessous) |
| établi, indicateur direct non tranché | écart d'au moins 15 %, mais indicateur direct trop imprécis : extension, puis « trop peu de matchs » |
| inverse | intervalle hors de 0 dans le mauvais sens |
| absence démontrée | 13 % ou moins prévu au pilote ; intervalle contenant 0 et entier dans ± 15 % ; même résultat sur une seconde série de même taille, graines neuves, jugée seule |
| non tranché | tout le reste |

« Absence démontrée » veut dire « aucun effet d'au moins 15 % », jamais « effet nul ». Une précision obtenue meilleure que prévu ne rouvre pas le droit de la prononcer. Prix de la règle : une absence réelle n'est démontrée deux fois de suite qu'environ 6 fois sur 10.

**Extension** (une au plus, même taille, graines neuves, jugée seule) : absence à confirmer, non tranché, indicateur direct non tranché, ou résultat fragile, « inverse » compris. *Fragile* : ne résiste pas à Holm sur la famille des sept ; Holm ne vote pas, et toute lecture de moins de sept attributs est provisoire.

**Plafonds, règle écrite avant le plan.** Série : si les tailles dépassent 1 200 matchs, les attributs dont l'écart détectable à 108 graines est le plus grand descendent d'un cran (54, puis 36), un par un, jusqu'à tenir ; leur droit de conclure à une absence est relu à la taille gardée. Extension : 600 matchs ; si la demande dépasse, ordre : absence à confirmer, puis fragile, puis indicateur direct, puis non tranché, la plus petite taille d'abord ; ce qui ne tient pas revient au propriétaire.

**Cause unique**, seulement pour ce qui n'est pas visible, première ligne vraie : (1) aucun geste mesurable : mesure absente ; (2) non tranché après l'extension : trop peu de matchs ; (3) la formule bouge de moins de 15 % entre 60 et 85 : saturation ; (4) la formule bouge d'au moins 15 %, le compteur aussi (établi), pas l'écran : **effet dilué** (l'attribut agit bien, mais autre chose domine ce qu'on voit) ; (5) la formule bouge, pas le compteur (intervalle contenant 0 et entier dans ± 15 %), ou pas de compteur distinct : mauvais branchement ; compteur trop imprécis : trop peu de matchs ; (6) sens inverse, à l'écran ou au compteur : inconnue, propriétaire. « Effet dilué » est ajouté à la liste d'`ATT-02` avant toute série (contrôleur de sonde) : sans lui, un marqueur encore en course ou un presseur qui démarre passerait pour un mauvais branchement. La cause est une adresse pour le lot correcteur, pas un diagnostic.

**D-90, lectures sans vote** (Anticipation seule, puis Positioning seul) : passes coupées par un joueur qui les a lues, au sol sans les avoir lues, en l'air ; équipe entière puis centraux seuls ; ballon à 40-70 m. Anticipation + et Positioning − : les deux notes s'annulent. Lues +, non lues stables : effet dilué. Sinon : cause inconnue, propriétaire. La mesure qui vote ne change pas, même si les passes lues seules sont plus flatteuses.

**D-91, lecture sans vote** (Marking) : part des réceptions du couloir, à 35 m ou moins de la ligne, où l'attaquant est à 25 m ou moins du but, et où le latéral le marquait **au départ de la passe** (pendant le vol, le moteur tient le receveur pour le porteur et ne le fait marquer par personne). La première part est de la géométrie : au-delà de 20,16 m de l'axe, seule une bande de 14,8 m de profondeur est à 25 m du but. Hypothèse écrite avant la série : au-delà de 25 m, le moteur ne fait pas marquer, donc Marking n'y est pas lu. **Démentie en partie à la clôture (réserve A1 de l'expert)** : vrai du marquage côté but seulement ; les suiveurs du pressing marquent côté ballon, sans limite de 25 m.

**Témoins (règle 4)** : buts ; jamais une cible. Témoins du forçage : Tackling visible, et Aggression visible avec **plus** de fautes.

**Autres limites** : un départ qui tient tout entier dans le vol d'une passe n'est pas compté (environ un sur dix, sur un match) ; un presseur rapide reste moins longtemps à plus de 3 m, ce qui réduit un peu l'écart de Work Rate.

**Ce qu'on fera (DEC-108)** : non visible avec cause « saturation » ou « mauvais branchement » : lot correcteur nommé à la clôture, d'après les chiffres (candidats : `L27` pour Marking, `L27` ou « largeur de la forme sans ballon » pour Positioning) ; absence démontrée : rouge de la porte 3 si rien n'est corrigé d'ici là ; non tranché : propriétaire (DEC-257), sans ticket.

**Graines** : pilote 2600 à 2635 ; série à partir de 2640 (2747 au plus) ; extension à partir de 2760 (2867 au plus). Aucune trace d'emploi antérieur dans `.scratch` et `docs`.

## Décisions de Fred

- Niveau 3, DEC-278 : découpage, contrat, règle d'absence (appliquée sous la délégation ci-dessus ; il proposait de poser la question au propriétaire).
- Niveau 3, lecture du 25/12/2026 : « effet dilué » en dette avec porteur existant ; D-90 cause inconnue, une seule question au propriétaire avant la fin d'`ATT-02`, sans arrêter `ATT-02b` ; D-91 gardée ; D-92 et D-93 créées. Dettes et porteurs appliqués sous la délégation du 25/12/2026, rapportés au propriétaire ; D-90 tranchée par lui le même jour.
- Niveau 1 : lignes de D-25, D-27 et D-28 fermées par cette lecture.
- Niveau 1 : affiches plus variées que dans les sondes précédentes (9 affiches distinctes seulement).

## Estimation

1 h 45 : analyse 20 min, sonde 30 min, tests 25 min, lecture, documentation et clôture 30 min. Confiance moyenne. Machine : pilote environ 5 min, série environ 1 h 40 en tranches, extension selon les résultats, suite complète environ 7 min.

**Réel (25/12/2026)** : environ **1 h 15 pour 1 h 45 estimées (- 29 %)** ; machine environ 2 h 10 (pilote 5 min, série 1 h 55, suite 7 min). Lu sur l'horloge, attentes déduites.

## Acceptance criteria

- [x] Aucun fichier de `v2engine/` dans le diff
- [x] Sonde validée sur de vrais matchs (DEC-185) : empreinte inchangée, cas relus sur la trace, chiffres de la sonde précédente retrouvés
- [x] Contrôleur de sonde avant le pilote et avant la série (DEC-260)
- [x] Taille et droit de conclure à une absence écrits par attribut avant la série
- [x] Témoins Tackling et Aggression visibles
- [x] Sept attributs classés ; cause unique et lot correcteur pour chaque attribut non visible
- [x] D-90 : partage des passes lues et non lues chiffré, cause nommée ou retour au propriétaire ; D-91 : part de Marking chiffrée
- [x] Note où la formule plafonne écrite par attribut
- [x] Suite complète passée, compte comparé à l'attendu

## Validation de la sonde

`mesures/ATT-02a-validation.py`, `mesures/ATT-02a-validation.txt` : trois matchs entiers (graines 3, 11 et 12).

- Empreinte identique à celle de `sonde_profils` ; compteurs communs des centraux et des latéraux identiques, sans exception (graine 3, vraies notes).
- Marqueurs écartés : exactement les suiveurs du pressing (73 328 sur 73 328, 75 325 sur 75 325, 72 210 sur 72 210 joueurs × pas).
- Relu sur la trace du match, relevée une fois par seconde : distance de marquage à 1,5 m près dans 94 à 96 % des cas ; attaquant marqué à 27 m du but au plus dans tous les cas sauf un ; vitesse du presseur à 2,5 m/s près dans 91 à 92 % des cas ; joueur parti du bloc plus près du porteur une seconde après dans 88 à 91 % des cas.
- Fautes : 24, 19 et 20, égales au journal du match. Passes coupées lues, non lues et en l'air : leur somme fait le total.
- Chaque mesure et chaque compteur sont atteints dans les trois matchs.

**Contrôleur de sonde, passage 1 (25/12/2026) : `À CORRIGER`**, le pilote pouvait partir. Cinq corrections, toutes faites avant le pilote ; aucune mesure qui vote n'a changé :
- B1, marquage du couloir lu à la réception, donc nul par construction : lu au départ de la passe, avec un test.
- B2, indicateur direct imprécis pris pour une absence d'effet : catégorie propre, extension, puis « trop peu de matchs ».
- B3, « mauvais branchement » sans compteur : un compteur par attribut, et la cause « effet dilué ».
- B4, Anticipation agit aussi en attaque : limite écrite, passes lues exigées pour « visible ».
- B5, extension sur les mêmes graines, Holm sur une famille incomplète, plafond dépassé : refusés ou signalés par la sonde.
- Facultatif : repris (6 fois sur 10 ; sens d'Aggression comme témoin ; « inverse » fragile à l'extension ; deux limites).

**Contrôleur de sonde, passage 2 (25/12/2026) : `SÉRIE POSSIBLE`**. Corrections tenues ; compteurs vérifiés sous réglage (10 min, relevé du contrôleur non conservé : erreur portée 0,52 m à 85 contre 2,18 à 60 ; distance demandée 1,23 contre 2,56 m ; allure 0,97 contre 0,76). Trois points de lecture réglés avant la série, sans toucher à ce qui est compté : cause d'un compteur imprécis ou faible (L1), témoins du forçage affichés (L2), ordre d'extension au-delà de 600 matchs appliqué à la main (L3).

## Pilote et plan (25/12/2026, PC, 36 matchs, graines 2600 à 2635, vraies notes, 4,8 min)

Relevés : `mesures/ATT-02a-pilote.log`, `mesures/ATT-02a-plan.json`. Écrit avant la série.

| Attribut | Niveau moyen | Gestes ou relevés par équipe et par match | Écart détectable | Graines | Absence démontrable |
|---|---|---|---|---|---|
| Tackling | 30,8 % des duels gagnés | 41 duels | 12,0 % | 54 | oui |
| Marking | 4,16 m | 823 | 5,5 % | 36 | oui |
| Positioning | 5,00 m (retard : 2,90 m) | 11 103 (retard : 2 674) | 4,6 % (retard : 10,1 %) | 36 | oui (retard : oui) |
| Anticipation | 10,6 pour 100 (lues : 5,0) | 66 passes coupées (lues : 31) | 4,8 % (lues : 12,8 %) | 54 | oui (lues : oui) |
| Work Rate | 4,53 m/s | 963 | 1,6 % | 36 | oui |
| Teamwork | 153 départs par 30 min | 112 départs | 18,2 % | 108 | **non** |
| Aggression | 17,4 fautes par 30 min | 13 fautes | 9,9 % | 108 | oui |

Anticipation : 36 graines suffisaient à la mesure qui vote (5,9 %) mais pas aux passes lues (15,6 %) ; portée à 54 sur avis du contrôleur de sonde, avant la série.

D-91 au pilote (72 équipes-matchs) : 1 081 réceptions du couloir à 35 m ou moins de la ligne, 22 à 25 m ou moins du but (2,0 %), 6 marquées par le latéral au départ de la passe (0,6 %). Trop rare pour comparer 85 à 60 : lecture descriptive.

Série : 864 matchs, graines à partir de 2640, environ 1 h 55 à 18 processus, en trois tranches de moins d'une heure. Le plafond de 1 200 n'a pas joué.

## Résultat (25/12/2026, PC)

864 matchs, graines 2640 à 2747, trois tranches lues ensemble une seule fois (`mesures/ATT-02a-lecture.log`), sonde inchangée d'une tranche à l'autre (même empreinte de fichier). Aucune extension demandée. Témoins du forçage tenus. Aucune absence démontrée, aucun sens inverse sur une mesure qui vote.

| Attribut | À 85 | À 60 | Écart [IC 95 %] | Compteur, ou indicateur direct | Verdict | Plafonne dès |
|---|---|---|---|---|---|---|
| Tackling | 53,6 % des duels | 36,7 % | + 37,4 % [32,2 ; 42,6] | tacles gagnés + 40,0 % | **visible** | 98 |
| Marking | 3,77 m | 4,40 m | - 15,4 % [- 17,7 ; - 13,2] | distance demandée - 68,6 % | **visible**, au ras du seuil | 98 |
| Positioning | 4,22 m | 4,99 m | - 16,6 % [- 17,6 ; - 15,5] | retard - 25,1 % [- 26,9 ; - 23,3] (direct) ; erreur portée - 124,8 % | **visible** | 79 |
| Teamwork | 0 départ | 329 départs | - 200 % | aucun | **visible** | 79 |
| Aggression | 34,3 fautes par 30 min | 13,4 | + 87,8 % [83,0 ; 92,4] | fautes par tacle + 49,5 % | **visible** (tendance) | 95 |
| Anticipation | 11,2 passes coupées pour 100 | 10,4 | + 7,3 % [4,6 ; 10,1] | coupes lues + 65,5 % (direct) ; passes lues + 57,0 % | **établi, peu visible** ; effet dilué | 95 |
| Work Rate | 4,71 m/s | 4,27 m/s | + 9,8 % [9,4 ; 10,3] | allure demandée + 22,8 % | **établi, peu visible** ; effet dilué | 80 |

**Porte 3** : les sept ont un effet établi dans le bon sens, donc aucun rouge prévisible par absence d'effet. Marking est au ras du seuil : « déjà visible, ne l'est plus » peut y devenir rouge par simple bruit ; à traiter dans le contrat de la porte, avant sa série.

**Porteurs.** Le contrat ne prévoyait pas la suite d'un « effet dilué » ; Fred (niveau 3) : dette avec porteur existant, aucun ticket (DEC-108).
- Anticipation : D-90, `L27` (phase 4), témoin au `L164c`.
- Work Rate : D-92, lot « aller au bout de sa course » (phase 4).
- Exigés par DEC-257 bien que visibles : Marking, « aller au bout de sa course » (l'attaquant est serré de plus près) ; Positioning, « largeur de la forme sans ballon tirée du réel » (il est à la bonne place).
- Saturation à 79 et 80 : D-93, `L80`.

**D-90, cause inconnue, propriétaire.** Décision : « Clôture, puis gardien » (25/12/2026 ; option proposée : clôturer `ATT-02a`, lancer le gardien, reprendre le défaut des passes coupées en phase 4). Porteur : `L27`. Ni « les deux notes s'annulent », ni « lues +, non lues stables ». Ce qui est mesuré (sans vote, sans correction de famille) :
- Anticipation, équipe : pour 100 passes adverses, + 3,34 coupes lues et - 2,49 coupes au sol non lues. Environ trois quarts des coupes lues en plus en remplacent de non lues, au niveau de l'équipe ; même joueur ou coéquipier, la sonde ne le dit pas. Le + 7,3 % comprend aussi l'effet de l'attribut sur les passes de l'équipe à 85.
- Anticipation, équipe, ballon à 40-70 m : + 13,5 % [+ 9,0 ; + 18,1].
- Anticipation, centraux : coupes - 7,6 % [- 16,5 ; + 1,0], non établi ; lues + 53,7 % [+ 39,5 ; + 66,7], au sol non lues - 56,8 % [- 69,0 ; - 44,0]. Chez eux, le remplacement est total : + 0,37 lue et - 0,49 non lue pour 100 passes.
- Positioning : équipe - 2,7 % [- 5,5 ; + 0,2], non établi ; centraux - 14,3 % [- 24,6 ; - 4,5], coupes lues - 17,2 % [- 32,9 ; - 1,2] ; ballon à 40-70 m, **- 30,4 % [- 47,3 ; - 13,0]** : la baisse est la plus forte dans une zone où les joueurs se tiennent aussi trop haut (D-86).
- La lecture n'est pas une simple étiquette : le lecteur court au point de coupe (`cerveau.py:296`) et touche le ballon à 1,0 m au lieu de 0,41 m (`match.py:2075`).
- Hypothèses non testées : passe plus tentée ; coéquipiers qui coupent avant ; ligne trop haute (D-86) ; un meilleur lecteur voit plus souvent le drapeau du hors-jeu et lève la main (`offside.py:87`), ce qui le freine à 0,4 de sa vitesse pendant 1,5 s.

**D-91** : 2 115 réceptions du couloir à 35 m ou moins de la ligne ; receveur à 25 m ou moins du but 1,9 %, marqué par le latéral au départ de la passe 0,3 %. Pour le marquage **côté but** (être entre l'attaquant et son but), le moteur ne désigne un marqueur qu'à un attaquant à 25 m ou moins du but (`defense.py:709`) : cette part de Marking n'agit presque pas dans le couloir. Les suiveurs du pressing d'équipe lisent aussi Marking, côté ballon et sans limite de 25 m (`defense.py:747-777`) ; la sonde les écarte, et leur part dans le couloir n'est pas mesurée. Dette gardée.

**Compteur de Work Rate** : l'allure demandée vaut 0,928 et 0,738, et non 1,000 et 0,780, parce qu'environ un instant sur neuf (12 % à 85, 11 % à 60, calcul de l'expert) le presseur a vu le drapeau du hors-jeu et lève la main, à 0,4 de sa vitesse (`cerveau.py:758`). Quatrième cause ajoutée à D-92 ; l'effet sur le verdict est faible.

**Témoins (jamais une cible)** : buts par match, équipe à 85 puis à 60 : Tackling 3,19 et 2,67 ; Marking 2,94 et 2,81 ; Positioning 3,04 et 2,54 ; Anticipation 2,93 et 2,83 ; Work Rate 2,97 et 2,33 ; Teamwork 2,82 et 2,70 ; Aggression 2,72 et 2,44.

**Portée** : dix joueurs contre dix, contraste plus fort qu'entre deux joueurs isolés ; place, rôle et style gardés.

## Comments

- 25/12/2026, Claude : créé au lancement (DEC-278).

**25/12/2026, clôture, passage 1** (empreinte `a1b94842`) : expert `APPROVED_WITH_RESERVATIONS`, contrôle qualité `VALIDÉ`. Réserves de fond, acceptées sous la délégation du propriétaire du 25/12/2026 citée en tête (« Considére que je valide automatiquement toutes les recommandations d'experts »), preuves vérifiées dans le code : (A1) D-91, conclusion limitée au marquage côté but ; (A2) D-90, cinq lectures du journal ajoutées ; (A3) D-92, quatrième cause, la main levée au hors-jeu. Facultatif, fait : (A4) hypothèse du drapeau ajoutée à D-90 ; (A5) chiffres du contrôleur signalés sans relevé. Aucun classement ne change.

Tests renforcés après ce passage (contrôle qualité, facultatif, avant le rejeu à la porte 3) : 9 cas de plus, 52 en tout ; défauts plantés un par un dans la sonde, tous détectés (`mesures/ATT-02a-defauts-plantes.log`). La table des causes suit l'ordre exact du contrat (« mesure absente » comprise, indicateur direct en sens inverse compris) ; ce qui est compté n'a pas changé, et la relecture de la série est identique au caractère près.

**25/12/2026, clôture, passage 2** (empreinte `ad55d650`) : expert `APPROVED` sans réserve, contrôle qualité `VALIDÉ` ; clôture `VALIDÉ`. À faire avant le rejeu de la porte 3 (facultatif) : libellé d'une mesure absente ; sens inverse avec formule saturée à renvoyer au propriétaire ; règle contre un rouge de Marking par simple bruit.
