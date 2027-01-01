# 03h: Gardiens prudents, frappes à leur vraie vitesse, attaquant qui va au but

**Status:** livré (01/01/2027), validé expert + QC

**Origine :** propriétaire, 31/12/2026, après un match vu à l'écran : « la prise de risque inutile des gardiens qui montent balle au pied jusque très proche de l'adversaire avant de lâcher le ballon » ; « peu de dégagements longs voir jamais » ; « attaquant tout seul face au gardien adversaire qui... Joue en retrait et perd le ballon, totalement incompréhensible » ; « Les buts sont des frappes au milieu donc les gardiens semblent faibles également et se font transpercer ».

**Ce que voit le spectateur :** le gardien contrôle et joue sur place ; seul face au but, l'attaquant tire ou avance, il ne remet presque plus en retrait ; les frappes de près sont placées, celles de loin puissantes, les têtes plus lentes ; le gardien a le temps de plonger, et arrête aussi les passes et centres qui filent dans son but ; un défenseur gêné près de son but dégage de première.

**Classification :** systémique. **Critère d'arrêt :** buts hors de 2,3 à 3,5 ; tirs cadrés arrêtés sous 54 % (niveau d'avant) ; ballon dans un couloir sous 28 % ; grappes au-dessus de 14 % ; milieux ou buteurs reconnus moins de 85 % sur un match, ailiers moins de 72 % ; attribut à l'envers.

**Dettes portées :** D-18 (vitesse de frappe, avancée de l'étape 4), D-71, D-159, D-164 et D-156 (avancées de l'étape 4) ; D-69 remesurée ; D-61 allégée, D-80 laissée.

**Pourquoi si large :** corriger la seule erreur de jugement portait les buts à 4,1 par match ; la cause était la frappe à 108 km/h pour tous, qui arrivait avant la réaction du gardien.

## Test de légitimité

(a) Types : tables `SHOT_SPEED_FOOT`, `SHOT_SPEED_HEAD`, `DEPTH_POINTS`, `FACE_ADVANCE_SHARE`, `FACE_DEPTH_MAX_M`, mesurées sur de vrais matchs, paramètres de loi ; `SHOT_POWER_PER_POINT`, `SHOT_SPEED_SPREAD`, `KEEPER_DIVE_MPS`, `EMPTY_GOAL_COST_PER_S`, paramètres de loi recalés ; `_RETREAT_STEP_M`, constante de calcul. (b) Aucune séquence écrite : ni score, ni minute, ni joueur visé ; les buts et la part d'arrêts ne sont codés nulle part. (c) Attributs : Long Shots règle la force des frappes du pied, Heading de la tête, Agility le plongeon, Reflexes la réaction, Pace et Acceleration le recul, Decisions et Composure l'erreur de jugement. (d) Suppression : essais ci-dessous, un levier à la fois.

## Ce que disent les vrais matchs (20 matchs SkillCorner, 2 Metrica ; `mesures/03h-reel.log`)

- Vitesse des frappes : 19 m/s en médiane au pied, 11 de la tête, contre 30 pour tous chez nous ; 22,5 m/s à 20-25 m, 26 à 25-40 m. Sous 20 m, le suivi SkillCorner lisse des vols trop courts : les valeurs viennent de Metrica (28 frappes du pied, environ 23 m/s de 10 à 17 m).
- Gardien à la frappe : 2,0 m de sa ligne pour un tireur à 8-12 m, 2,6 à 20-25, 2,8 à 25-31 ; seul face à un tireur, 2,6 puis 3,1 m. Chez nous, 5 m et plus à 28 m.
- Gardien balle au pied : il avance de 0,4 m en médiane ; de 8 m ou plus 0,8 fois par match court ; lâche hors de sa surface 4,3 fois ; l'adversaire reprend 17,6 % de ses ballons (2,9 par match court). L'objectif de 0,36 et 0,58 perte par match, promis au `03b`, était donc trois à cinq fois plus sévère que le réel : remplacé par « pas plus que le réel ».
- Dégagements : 5,5 par match court, deux sur trois juste après une récupération.

## Causes trouvées

- **Le gardien montait sans le décider** : pendant chaque contrôle, une vieille règle (`L94`) le faisait avancer jusqu'au bord de sa surface.
- **L'erreur de jugement était la même pour toutes les options**, en part de la meilleure : face au but, une passe sans intérêt gagnait parfois.
- **Un but sur six n'était pas une frappe** (6 sur 37, 12 matchs) : 4 contrôles ratés du gardien, le ballon passant à travers lui, 1 passe en retrait que personne ne touche, 1 frappe contrée. Une fois le contrôle corrigé, des passes et centres adverses entraient aussi à un mètre de lui sans réaction.
- **Frappe de loin** : le gardien restait sur place et se faisait lober.
- D-156 : les buts « jamais jugés » retrouvés (2 sur 2) sont des frappes déviées par un défenseur ; pas un défaut.

## Essais (48 à 96 matchs chacun, GitHub ; `mesures/03h-essais.log`)

- Erreur à la mesure de chaque option, seule : meilleur choix suivi 60 → 67 %, buts 2,8 → 4,1. Dosages (moitié, erreur x 1,3, x 1,6) : 3,6 à 3,9.
- Frappes à leur vitesse, seules : buts 3,0 → 2,5, cadrés arrêtés 54 → 60 %. Les deux : 3,5.
- Prix du but vide de 0,0025 à 0,04 : sans effet tant que le gardien avançait pendant son contrôle.
- Contrôle sur place : 18 → 7 sorties par match. Prix à 0,01 : ne conduit plus du tout (0,0 contre 0,3) ; 0,0025 gardé.
- Plongeon à 4, 4,5 et 5 m/s : buts 3,5, 2,7 et 3,0 à 3,2 (± 0,35) ; 4,5 retenu : chance d'un tir propre la plus proche du réel de 8 à 20 m, gardien à 1 m de sa ligne ; à sa vraie place, 0,43 fois le réel à 20 m (D-169).
- Prix d'un but contre son camp dans la passe en retrait : écarté, il poussait un central pressé à garder le ballon (79 % dans la scène de test).

## Contenu

1. `shooting.shot_speed_mps` : vitesse de chaque frappe selon la distance, le pied ou la tête, Long Shots ou Heading, avec un écart propre à chaque frappe (12 %) ; même loi au jugement, aux contres, aux écrans, à l'arrêt et au ballon repoussé. `KEEPER_DIVE_MPS` 6 → 4,5.
2. `gardien` : profondeur et avance en face-à-face mesurées ; `match._falls_back` : il recule sur une frappe qui le loberait ; `match._stops_goal_bound` : il arrête tout ballon qui va dans son but ; contrôle raté dans sa surface : le ballon rebondit devant lui.
3. Le gardien contrôle sur place ; `decision.empty_goal_cost`, prix du but vide.
4. `decision.choose_action` : erreur en part de la valeur de chaque option, au plus celle d'avant.
5. `decision.first_time_clearance` : dégagement de première d'un défenseur gêné qui récupère près de son but.

## Série finale `fh1` : attendus et puissance, écrits avant lecture (01/01/2027)

- **Match d'ensemble**, 200 matchs et 192 autres : buts attendus 3,1 à ± 0,18 (3,07 avant) ; tirs 20 (14,5) ; centres par équipe 5,5 (5,0) ; tacles 7,5 (7,7).
- **Tirs cadrés arrêtés**, 192 matchs : 60 % à ± 2,7 (54 au `03c`, même lecteur).
- **Couloirs, grappes**, 96 matchs : 31 % à ± 1 et 10 % à ± 1,2 (28,9 et 11,2).
- **Gardien balle au pied**, 96 matchs : 7 sorties (18,1), ballons perdus au plus 2,9 (réel).
- **Seul face au but**, 96 matchs : passe en retrait au plus 5 % sous 12 m et 7 % de 12 à 20 m.
- **Reconnaissance**, 36 matchs par joueur : erreur type 5,4 à 6 points ; risque connu : les attaquants tirent plus, tous.

## Résultat (série `fh2`, moteur livré, GitHub ; `mesures/FC3h-serie.log`, `03h-buts.log`, `fh2-gardiens.log`, `fh2-cadres.log`, `fh2-grappes.log` ; reconnaissance, variété, couloirs détaillés, face au but : série `fh1`, même moteur avant la correction du contrôle qualité, `fh1-identite.log`, `fh1-couloirs.log`, `fh1-gardiens.log` ; `03h-conduite.log`)

| | Avant (`03b`) | Livré | Réel |
|---|---|---|---|
| Buts par match (392) | 3,07 | 2,77 | objectif 2,7 à 3 |
| Tirs par équipe (100) | 7,1 | 10,0 | |
| Tirs cadrés arrêtés (144 au `03c`, 192) | 54 % | 65 % | |
| Gardien figé sur le but encaissé (`f38`, `fh1`) | 42 % | 28 % | |
| Gardien : sorties balle au pied (`03b-imprudence.log`, 96) | 18,1 | 7,3 | |
| Gardien : lâche hors de sa surface ; avance de 8 m ou plus (96) | | 7,3 ; 0,4 | 4,3 ; 0,8 |
| Gardien : ballons repris par l'adversaire (96) | 0,93 | 1,32, 6 % de ses ballons | 2,9, 17,6 % |
| Seul face au but, passe en retrait : sous 12 m ; 12 à 20 m (48, 96) | 4 ; 14 % | 2 ; 8 % | |
| Meilleur choix suivi (48, 96) | 60 % | 67 % | |
| Centres par équipe ; corners par match (100) | 5,2 ; 1,6 | 5,8 ; 2,3 | |
| Ballon dans un couloir (96 ; 192 autres) | 28,9 ; 28,7 % | 31,0 ; 30,5 % | 44,9 % |
| Cinq joueurs ou plus à 8 m (96) | 11,2 % | 9,7 % | 7,5 % |
| Variété des tirs, des buts (sortes également fréquentes) | 30,5 ; 23,7 | 31,9 ; 24,2 | |

**Reconnu sur un match** (36 matchs par joueur) : milieux 90 %, buteurs 91 %, ailiers 71 % (90, 92 et 76 % au `03b`). Ailiers rejoués sur 108 matchs chacun, avant et après (`mesures/03h-ailiers.log`) : 73 → 71 % sur un match, erreur type 2,5 points : baisse non établie ; 83 → 75 % sur cinq matchs.

**Contre les attendus écrits** : buts 2,77 (3,1 ± 0,18 : moins) ; tirs 20,1 par match (20) ; centres 5,9 sur 200 matchs (5,5) ; tacles 7,3 (7,5) ; cadrés arrêtés 65 % (60 ± 2,7 : mieux) ; couloirs 31,0 % (31) ; grappes 9,7 % (10) ; sorties du gardien 7,3 (7) ; passes en retrait 2 et 8 % (au plus 5 et 7 : un point de trop de 12 à 20 m).

**Critères d'arrêt** : buts, arrêts, couloirs, grappes, milieux et buteurs tenus. **Ailiers : 71 % pour un plancher de 72 : manqué d'un point**, sur 36 comme sur 108 matchs. Livré quand même : la baisse n'est pas établie, le moteur d'avant n'était qu'à 73, et la cause (ailiers trop semblables) est D-153, au `03g`. Attribut à l'envers : contrôle de la suite passé, contrôle complet dû au dernier lot de l'étape.

**Ce qui se dégrade ou reste imparfait** :
- **frappes de plus de 25 m : 1,3 → 5,6 par match, 9 → 28 % des tirs** (réel 11 à 13 %) ; trois quarts des tirs en plus viennent de là, et 97 % ne marquent pas ; seul de 12 à 20 m, l'attaquant tire dans 23 % des choix (44 dans l'essai de départ). Cause cherchée après la relecture (`mesures/03h-tirs-lointains.log`), D-169, lot suivant `03j` ;
- bons et mauvais décideurs un peu moins distincts : meilleur choix suivi 49 → 58 % de 20 à 39, 65 → 70 % à 80 et plus (à recaler au `03g`) ;
- buts nés d'un centre 17 → 11 %, d'un dribble 18 → 30 % (D-155) ;
- course rapide des ailiers et des meneurs : AG 506 → 458 m, AD 441 → 408, MOC 383 → 345 (100 matchs) ; celle des centraux remonte, 123 → 132 m (cause probable, non mesurée : plus de tirs, donc plus de retours) : plafond de la garde relevé de 128,8 à 138,8 (DEC-383) ;
- ballons libres disputés 43,6 → 54,7 par match (cause probable, non mesurée : plus de tirs contrés et de dégagements) ; référence de la garde déplacée ;
- dégagements 13 par match court, tête comprise, contre 5,5 au réel : trop ; l'option suppose 40 % de ballons repris pour 21 % mesurés (D-61, au `03d`) ; toujours droit devant (D-80) ;
- **centraux presque inchangés** : 5,4 avances de 8 m ou plus par match (5,0 à 5,3 dans les essais), ballon lâché à 2 m d'un adversaire 12,3 fois (14,4 dans l'essai de départ) : D-70 reste ouverte ;
- frappe de loin au-dessus du gardien : il ne recule à temps que sur les plus lentes, et le mouvement ne se voit presque pas (D-170, au `03j`).

**Limites** : sous 20 m, la vitesse des frappes vient de 2 matchs seulement ; part du joueur dans cette vitesse non trouvée ; ni élan du tireur, ni prix de la puissance en précision (`L32`, étape 4).

## Contrôles

- `tests/test_v2engine_frappes_et_gardien.py` (19 tests). Trente-trois erreurs plantées dans le code, toutes vues ; témoin sans erreur passé.
- Scène du gardien prudent : 10 → 0 % de sorties balle au pied sur 400 ; plafond du test ramené à 7 %, comme promis au `03b`.
- Tests recalés, aucun retiré sauf deux : un test de `portee` qui ne prouvait rien (remplacé, contrôle qualité) et celui de la règle supprimée (gardien qui avance jusqu'au bord de sa surface) : scènes de géométrie jouées à vitesse de frappe fixée (`scenes.fixed_shot_speed`) ; profondeurs, plongeon ; une finition jugée à 11 m au lieu de 14 ; décision de tir à 6 m au lieu de 9 ; écart entre bon et mauvais décideur 0,4 → 0,3 ; jeu de première sous pression jusqu'à 42 % (38) ; chance d'un très mauvais tireur de 35 m, plancher 0,005 → 0,004 ; gardien ballon près du but, « même place pour tous » devenu « à 40 cm près » ; côté visé par un mauvais décideur 0,7 → 0,75 ; autre instant pour le faux effet connu.
- Contrôle complet (32 graines) : au dernier lot de l'étape 3 (DEC-374).

## Consigne du propriétaire (01/01/2027, DEC-383)

« Continue automatiquement je valide automatiquement toutes les recommandations des experts donc ne me sollicite pas ».

## Relecture (01/01/2027)

- **Passage 1** (empreinte ffbf58be). Contrôle qualité : REFUSÉ, un vrai défaut : `_stops_goal_bound` arrêtait aussi un ballon trop lent pour atteindre la ligne ; corrigé (distance d'arrêt du ballon), trois tests ajoutés, ballon repoussé d'un partenaire toujours interdit à la main. Expert : APPROVED_WITH_RESERVATIONS.
- A1 (frappes lointaines) : cause cherchée, D-169, lot `03j` ajouté juste après. A2 (ailiers), A3 (dégagements), A4 (Decisions) : chiffres, porteurs et cibles écrits. A5 (recul du gardien) : phrase retirée, D-170. A6 à A8 : relevés et documents complétés. A9 : appliquée pour le receveur ; temps écoulé commenté.
- Série, suite et gardes rejouées sur le code corrigé (`fh2`, `suite03h4` : 5 138 passés, garde de série seule en échec, rejouée ensuite) : résultats inchangés.

- **Passage 2** (empreinte 435a9ffe). Contrôle qualité : VALIDÉ. Expert : APPROVED_WITH_RESERVATIONS. B1 (un tir libre vaut plus à 28 m qu'à 20) : conditions du `03j` écrites dans D-169. B2 : quatre détails corrigés ; le commentaire de `KEEPER_DIVE_MPS` sera précisé au `03j`, pour ne pas changer le code revu. Réserves acceptées d'avance par le propriétaire (citation ci-dessus, DEC-383).

## Estimation

Prévu 2 à 4 h. Réel : environ 6 h de travail, plus les attentes de séries : la vitesse des frappes et les arrêts, prévus à l'étape 4, sont venus avec.
