# 03d: Ballons en l'air : passes lobées, ballon piqué, hauteur visible

**Status:** livré (01/01/2027), validé expert + QC

**Origine :** propriétaire, 31/12/2026, après un match vu à l'écran : « Peu de sensation de hauteur… » (D-165) ; « certaines passes sont faites… adversaires sur la trajectoire… » (D-167). Propriétaire, 01/01/2027 : « Finis le 03d ».

**Ce que voit le spectateur :** quand un adversaire ferme la ligne, le passeur lève souvent le ballon par-dessus lui, partout sur le terrain ; un appel dans le dos peut, rarement encore, être servi d'un ballon piqué ; un ballon en l'air se voit : il grossit, son ombre reste nette au sol, un trait les relie. Moins de dégagements au hasard.

**Classification :** systémique. **Critère d'arrêt :** buts hors de 2,3 à 3,5 ; tirs cadrés arrêtés sous 60 % ; ballon dans un couloir sous 28 % ; grappes au-dessus de 14 % ; milieux ou buteurs reconnus moins de 85 % sur un match ; attribut à l'envers.

**Critères :** passes en l'air (ballon au-dessus de 1,8 m) de 3,6 à 8 % au moins (réel 18,7) ; réussite jugée par le passeur et réussite obtenue à 10 points près pour les lobées ; un défenseur que personne ne gêne joue au sol (au plus 5 % de ballons levés, testé).

**Périmètre ramené** à ce lot (méthode DEC-374, lots de 2 à 4 h). Reportés au lot `03k` : dédoublement (`L48`), centres variés (`L39`), jeu vers l'avant (D-166), D-03, D-09, D-16, D-39, D-140, D-142, place du gardien ballon à 30-45 m (D-169), D-172.

**Dettes portées :** D-165, D-167, D-121 (seconde partie), D-61, D-171 (recul jugé comme joué). **Créées :** D-173 (ballon piqué), D-174 (courses des attaquants), D-175 (ballon levé trop facile à garder).

## Test de légitimité

(a) Types : `AERIAL_WON`, `AERIAL_MISSED`, `CHIP_KEPT`, `CLEARANCE_KEEP_SHARE`, mesurées sur le moteur ; `LOB_MIN_M`, `LOB_ERROR_FACTOR` (validées par le propriétaire au `L40c`, 08/12/2026), paramètres de loi. (b) Aucune séquence écrite, aucun seuil : la valeur de la passe décide, aucune part de lobées n'est codée. (c) Attributs : Passing pour la précision, Vision pour voir le partenaire et l'appel, Decisions et Composure pour choisir, comme toute passe ; aucune lecture nouvelle. (d) Suppression : essais ci-dessous.

## Causes

- Un ballon ne se levait que dans trois cas : relance longue du gardien ou d'un défenseur, centre, dégagement. Ailleurs, face à une ligne fermée, le joueur passait à travers ou en retrait.
- La durée du vol était calculée comme celle d'une passe au sol, 10 à 15 % trop longue : le receveur arrivait en retard.
- L'ombre du ballon pâlissait et rapetissait en montant : on perdait la hauteur au moment où elle compte.
- Un dégagement était supposé gardé à 40 % ; il l'est à 21 % (mesuré au `03h` ; 35 % sur le moteur livré).

## Ce que disent les vrais matchs (20 matchs SkillCorner ; `mesures/03d-passes-hautes.log`)

18,7 % des passes montent au-dessus de 1,8 m ; 47 % d'entre elles arrivent, 93 % au sol.

## Contenu

1. `decision.evaluate_options` : passe lobée vers tout partenaire vu à 15 m ou plus, pesée face aux autres options, sans condition sur la passe au sol ; ballon piqué vers un appel dans le dos (`through_spot(lofted=True)`), qui retombe devant le coureur à la vitesse d'une passe.
2. Un ballon levé, centres exclus, est 1,3 fois moins précis (`possession.LOB_ERROR_FACTOR`), à l'exécution comme au jugement ; longues relances comprises (propriétaire, 01/01/2027 : « Oui, garde la règle aussi pour les longues relances »). Sa valeur dépend de sa précision et de la gêne du receveur à la retombée (`AERIAL_WON`, `AERIAL_MISSED`), mesurées 3 s après la réception : la gêne n'est comptée qu'une fois. Les centres gardent `LONG_BALL_WON`.
3. `possession.pass_travel_s(lofted=True)` : vraie durée du vol, au jugement, à la visée et aux centres.
4. `CLEARANCE_KEEP_SHARE` 0,4 → 0,21.
5. `shooting._goal_angles` : le gardien ne recule, aux yeux du tireur, que sur un ballon plus haut que ses mains, comme dans le match (D-171, première piste ; sans effet mesuré à 23 m).
6. Écran : `v2BallHeight.js`, `V2Pitch.jsx`. Journal : « passe lobée », « ballon piqué ».

## Essais (48 à 96 matchs, GitHub ; `mesures/03d-essais.log`)

- Premier essai, avec un seuil sur la passe au sol (70 à 93 % de chances) : 6,5 à 10,2 % de passes en l'air ; sans seuil : 14 à 22 %, mais un défenseur libre levait 31 % de ses passes. **Seuil retiré** (relecture du 01/01/2027, A1) : il cachait un jugement trop optimiste, une passe imprécise était comptée gardée à 97 % quel que soit le passeur.
- Ajustement sans seuil, quatre mesures de 96 matchs (`lo1`, `lo3`, `lo4`, `lo5` ; `lo2` perdue, erreur d'affichage) : `03d-loi.log`. `AERIAL_WON` 0,95 et `AERIAL_MISSED` 0,82, gardés au premier contact : 9,2 % chez un défenseur libre ; mesurés 3 s après, comme une passe au sol (97 % jugés, 97 obtenus) : retenus.
- Ballon piqué (`lo4`, 144 matchs, `03d-piques.log`) : 38 % atteignent le coureur, 30 % finissent par un arrêt de jeu. Reporté au lot 1.14 (propriétaire, 01/01/2027 : « Ok pour traiter le ballon piqué plus tard »).
- Passeurs plus audacieux (gain compté 1,2 fois) : passes vers l'avant 36 → 39 %, mais pertes et grappes en hausse (48,8 et 11,2 %) : écarté.
- Retombée d'un receveur libre supposée gagnée à coup sûr : 99 % jugés, 88 % obtenus ; recalé.

## Séries

`fd1` annulée avant lecture (une ligne du moteur avait changé), `fd2` : moteur du premier passage, avec le seuil ; `fd3` : relevés perdus (le lanceur refusait les sous-dossiers du relevé groupé) et 11 tests rouges le même jour ; `fd4` : moteur livré. Attendus d'origine : buts 2,95 ± 0,18, tirs 19 à 20, arrêts 62 % ± 2,7, couloirs 30 % ± 1, grappes 10 % ± 1,2, pertes 45, milieux 92, buteurs 91, ailiers 71 %, ± 6 points ; passes en l'air 9 à 10 % (écrit pour la version à seuil).

## Résultat (série `fd4`, GitHub ; `mesures/FC3d-serie.log`, `03d-buts.log`, `03d-passes-hautes.log`, `03d-loi.log`, `fd4-*.log`)

| | Avant (`03j`) | Livré | Réel |
|---|---|---|---|
| Passes en l'air (192) | 3,6 % | 18,3 % | 18,7 % |
| … réussies | 41 % | 79 % | 47 % |
| Passes réussies, toutes (100) | 93 % | 90 % | 84 % |
| Passes vers l'avant de plus de 5 m | 36 % | 38 % | 43 % |
| Buts par match (296, mêmes graines) | 3,04 ± 0,23 | 3,05 ± 0,20 | objectif 2,7 à 3 |
| Tirs cadrés arrêtés (192) | 62 % | 60,4 % | |
| Milieux, buteurs, ailiers reconnus sur un match (36 par joueur) | 94, 92, 70 % | 95, 97, 69 % | |
| Variété des tirs, des buts (sortes également fréquentes) | 31,8 ; 25,6 | 33,7 ; 26,8 | |
| Cinq joueurs ou plus à 8 m (96) | 9,6 % | 10,0 % | 7,5 % |
| Ballon dans un couloir (96) | 31,2 % | 30,3 % | 44,9 % |
| Pertes de balle par match (96) | 40 | 46 | |
| Hors-jeu par match (100) | 1,2 | 1,2 | |

**Réussite jugée et obtenue** (7 071 ballons levés, 3 s après la réception) : 83 et 82 % ; receveur libre 89 et 91, gêné 85 et 83, serré 57 et 52 ; selon la précision du passeur, 2 points d'écart au plus.

**Ballons levés selon le poste et la pression** (lobées et piqués ; réel : 20 matchs, `03d-levees-reelles.log`) : défenseur libre 9,1 % (réel 4 sans pression, 9 sous pression faible), gêné 11,5 (réel 20 à 40) ; gardien libre 25,8 % (réel 5 sans pression, 22 sous pression faible).

**Critère non tenu** : « un défenseur libre joue au sol, au plus 5 % de ballons levés » : 9,1 %. Le passeur juge juste ; c'est le moteur qui garde trop facilement un ballon levé (91 % vers un receveur libre ; réel, toutes passes en l'air : 47). Corriger la réception, pas le choix : D-175, lots 1.04 et 1.16.

**Critères d'arrêt** : tous tenus ; les arrêts (60,4 %) sont près de leur plancher (60), écart avec l'avant dans la marge (± 2,6).

**Ce qui se dégrade ou reste imparfait**
- Courses rapides + 9 à 20 % selon le poste : centraux 132 → 144 m (réel 156), milieux défensifs 201 → 231 (239) ; attaquants au-delà du réel, déjà avant : ailiers 426 → 501 (292), buteurs 743 → 777 (265) : D-174.
- Pertes de balle 40 → 46 ; couloirs et grappes inchangés dans leur marge.
- Ballon piqué presque absent (6 en 96 matchs) : D-173.

## Contrôles

- `tests/test_v2engine_ballons_en_lair.py` (22 tests). Vingt-sept erreurs plantées dans le code, toutes vues, recul du gardien compris ; déterminisme : deux exécutions, même empreinte.
- Tests recalés, aucun retiré : partenaire lancé à moins de 15 m dans deux scènes de suite de passe ; dégagement comparé aux passes dans l'axe et en retrait ; relances longues comptées à part des passes lobées ; précision d'un ballon levé (26, 39 et 54 % à 50 m) ; conduite mesurée 1 s au lieu de 1,5 ; autre graine pour deux scènes rares. **Une scène modifiée** : un défenseur pressé dont le gardien est libre lui redonne maintenant le ballon ; un adversaire est ajouté sur le gardien, et le défenseur allonge alors (93 % de ses passes).
- Défauts trouvés par la suite et corrigés : gêne comptée deux fois pour un ballon levé ; passe lobée prise pour une relance longue dans le journal des décisions (`short_long`).
- Écran : 151 tests, compilation, contrôle à l'œil sur quatre hauteurs.
- Contrôle complet « 99 contre 11 » : à la fin de la priorité 1 (feuille de route).

## Relecture, premier passage (01/01/2027) : expert `REJECTED`, contrôle qualité `REFUSÉ`

- Expert A1 (seuil rustine), A2 (constante non mesurée), A3 (ballon piqué jugé sans son écart propre) : corrigés ci-dessus. A4 : D-121 rouverte, réduite. A5 : D-173, D-174, D-175. A6 : textes repris. A7 (facultatif, part de la tête dans 0,21) : inchangé.
- Contrôle qualité : recul du gardien rogné à chaque tour de boucle (`shooting._goal_angles`), ballon piqué compté comme anticipation (`scripts/v2_indicators.py`), gêne comptée deux fois, seuil de 15 m du ballon piqué et effet de la retombée non testés : corrigés et testés.

## Relecture, second passage (01/01/2027) : expert `APPROVED_WITH_RESERVATIONS`, contrôle qualité `VALIDÉ`

- **B1 (fond), acceptée par le propriétaire le 01/01/2027 : « Oui, j'accepte, à corriger au 1.04 ».** Un défenseur libre lève trop le ballon, un défenseur pressé trop peu ; cause : réception et passe au sol sous pression trop faciles. Relances longues et centres compris, comme au réel : défenseur libre 10,4 % (réel environ 6), gêné 14,0 (20 à 40), gardien libre 28,0 (environ 11). Objectifs du 1.04 : 6 % au plus, 20 % au moins, 11 % au plus, avec le test de la part levée des joueurs libres (D-175).
- **B2 (fond), dégagements annoncés sans relevé** : sur le moteur livré (96 matchs, 750 dégagements, `03d-degagements.log`), 7,8 par match court (réel 5,5), repris 35 % du temps (de première 33 %, de la tête 37 %) : la valeur 0,21, mesurée au `03h`, est maintenant trop prudente ; à remesurer au 1.04, direction et cible au 1.10.
- B3, B4 (rédaction) : origine des valeurs, renvois des dettes et commentaires repris. Contrôle qualité : tests du compteur du ballon piqué et de la gêne au carré ajoutés, assertion vide retirée.

## Relecture, troisième passage (01/01/2027) : expert `APPROVED_WITH_RESERVATIONS`, contrôle qualité `VALIDÉ`

- B1, B3, B4, B5 soldées.
- **C1 (fond), acceptée par le propriétaire le 01/01/2027, le 35 % sous les yeux : « Oui, j'accepte, à remesurer au 1.04 ».** `CLEARANCE_KEEP_SHARE` vaut 0,21, le moteur livré donne 35 %. Mesure dépassée, jamais un réglage du nombre de dégagements. Au 1.04 : définition écrite (qui reprend, en combien de temps, sorties comprises ou non), pied et tête séparément ; s'il y a trop de dégagements, corriger leur direction (D-80, lot 1.10) ou le contrôle sous pression, pas cette part.
- C2 (rédaction) : feuille de route et « Causes » alignées.

## Estimation

Prévu 2 à 4 h. Réel : environ 5 h de travail au premier passage, puis environ 5 h de reprise, séries comprises (méthode changée à partir du 1.02, DEC-390), plus les attentes de séries ; périmètre réduit en route (dédoublement, centres et jeu vers l'avant au `03k`).
