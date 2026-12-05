# L07: Arbitrage des styles et rôles cohérents

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** budget tactique et arbitrage par phase (sans effet seul) ; rôles cohérents avec la formation.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L07` ») :

- **`v2-realisme/13j`** (P1, 2 h ; sans effet sur le jeu (mesure, outil ou structure)) : Arbitrage des styles par phase de jeu, budget tactique et couples contradictoires. Fichier : `.scratch/v2-realisme/issues/13j-arbitrage-des-styles-par-phase.md`.
  - What to build : Une table « phase × style » et une règle d'arbitrage, produites par la structure de consignes de 13a et tracées par équipe, sans effet de jeu dans ce ticket (les effets arrivent en 13b à 13f, qui lisent cette table).
- **`v2-realisme/13h`** (P1, 1 h 40 ; change le jeu, série avant/après à part) : Rôles cohérents avec la formation. Fichier : `.scratch/v2-realisme/issues/13h-roles-coherents-avec-la-formation.md`.
  - What to build : Table des rôles par défaut selon la formation (par exemple pistons offensifs dans une défense à trois, ailiers de couloir dans un 4-4-2) et règle de cohérence : au moins un rôle de couverture par côté.

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L01` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L08`, `L09`, `L10`, `L12`, `L13`, `L80`, `L91` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** livré (05/12/2026), validé expert + QC (réserve A1 du passage 2 acceptée par le propriétaire, reportée au `L07b`)

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/13j` | 2 h |
| `v2-realisme/13h` | 1 h 40 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 20** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

### Lancement (05/12/2026, PC)

**Estimation reprise au lancement** : analyse 35 min, développement 1 h 30 (13j 1 h, 13h 30 min), tests 1 h (13j 40 min, 13h 20 min), intégration et vérifications 35 min (documentation, comparaison des séries) : **3 h 40**, confiance moyenne. Hypothèses : `STYLE_LEVERS` reste vide (les écarts arrivent en 13b à 13f), le 13j est donc une structure tracée sans effet ; les formations de la base se lisent dans `Lineup.formation` (préfixe à tirets). Temps machine, hors total : série 100 matchs avant et après le 13h (≈ 10 min chacune à `--processus 19`), suite complète (≈ 2 min 30 en parallèle).

**Constat chiffré** (Ligue 1, compositions de `pick_best_formation`, PC) : 18 clubs, 13 en défense à quatre (`4-2-3-1` × 10, `4-3-3 Attacking` × 3) et 5 en défense à trois (`3-4-2-1` × 3, `3-1-4-2`, `3-4-3`). En défense à trois, 8 des 10 latéraux titulaires gardent le rôle « latéral » du poste (le 02c ne connaît que le poste) : ils jouent comme des latéraux d'une ligne de quatre, alors qu'ils sont les pistons du système. En défense à quatre, le PSG aligne deux latéraux « piston » (catégorie de la base) : aucun latéral ne couvre ses côtés.

**Constantes proposées par Claude, retenues par délégation du propriétaire** (« Considéré que je valide toujours tes recommandations », 03/12/2026). Chiffres réels : non trouvés (choix tactiques).

*13j : arbitrage des styles par phase (structure tracée, sans effet sur le jeu)*

1. Quatre phases : possession (possession installée et dernier tiers), transition offensive, défense placée, transition défensive.
2. Table phase × style (leviers actifs, dose = multiplicateur de l'écart du style) :

| Style | Possession | Transition offensive | Défense placée | Transition défensive |
|---|---|---|---|---|
| Possession | largeur, tempo, jeu direct, projetés | tempo, jeu direct, projetés | — | pressing × 0,5 (contre-pressing réduit, hauteur du bloc intacte) |
| Offensif | largeur, tempo, jeu direct, projetés | — | — | — |
| Contre-attaque | largeur, tempo, jeu direct, projetés | tempo, jeu direct, projetés | — | — |
| Défensif | jeu direct, projetés (les deux leviers du 13c) | — | hauteur du bloc, pressing | hauteur du bloc, pressing |
| Pressing | — | — | hauteur du bloc, pressing | hauteur du bloc, pressing |

3. Budget : dans chaque phase et pour chaque levier, l'écart retenu est la **moyenne** des écarts des styles qui agissent sur ce levier (normalisation par le nombre de styles actifs), bornée à **± 0,15** (le plafond de la V1, `STYLE_BOUNDS`, reste la borne d'amplitude). Un coach à 4 croix n'est jamais plus extrême que le plus extrême de ses styles.
4. Couples contradictoires (sur un levier où leurs écarts sont de signes opposés, dans une phase où les deux agissent) : **moitié de l'écart du style retenu par défaut**, et moitié de l'écart de l'autre sous sa condition. Jamais zéro, jamais une addition.
   - Défensif + Pressing (défense placée, transition défensive) : par défaut Défensif (bloc médian-bas) ; Pressing sous condition « zone déclencheur » : ballon dans la moitié de terrain de l'équipe qui défend, ballon dans un couloir (à moins de 12 m de la touche), ou passe en retrait adverse.
   - Contre-attaque + Possession (possession, transition offensive) : par défaut Possession ; Contre-attaque sous condition « espace devant le porteur » (choix de la transition selon l'espace, ticket `v2-collectif/11`).
   - Défensif + Offensif (possession) : par défaut Offensif (projection conservée à moitié) ; latéraux projetés en même temps plafonnés à 1, côté ballon.
5. Latéraux projetés en même temps (donnée lue par le 13c) : sans style, 2 (aucun plafond, le jeu d'aujourd'hui) ; Défensif seul, 0 ; Offensif seul, 2 ; Défensif + Offensif, 1 côté ballon.
6. Tracé : chaque fiche porte ses quatre phases (styles actifs, leviers, leviers sous condition, plafond des latéraux, zone déclencheur).

*13h : rôles cohérents avec la formation (change le jeu)*

1. Le rôle de la catégorie de la base prime toujours ; la formation ne change que le **rôle par défaut** (joueur sans catégorie prévue pour son poste).
2. Défense à trois (premier nombre de la formation = 3) : latéraux (LB, RB) par défaut **piston** (ils tiennent tout le couloir, montent très haut, redescendent dans une ligne de cinq) ; ailiers (AG, AD) par défaut **ailier intérieur** (le couloir est au piston, l'ailier rentre dans le demi-espace).
3. Défense à quatre : rôles par défaut du poste inchangés (latéral, ailier de couloir).
4. Cohérence, au moins un rôle de couverture par côté : en défense à trois, les défenseurs centraux excentrés couvrent les côtés ; en défense à quatre, au plus un latéral « piston » (l'autre latéral couvre, la ligne passe à trois avec ballon). S'il y en a deux, redevient « latéral » celui dont le côté a un ailier qui tient le couloir (ailier de couloir ou piston) ; à égalité, le second dans l'ordre de la composition.

**Critères d'acceptation chiffrés (posés avant le code)**

- 13j : sur les 268 coachs de la base (+ table d'écarts de test au maximum, 0,15 par levier), aucun levier d'aucune phase au-delà de ± 0,15 ; coach à 4 styles jamais plus extrême que le plus extrême de ses styles ; Défensif + Pressing : hauteur du bloc strictement entre Défensif seul et Pressing seul, non neutre, zone déclencheur tracée ; Défensif + Offensif : latéraux projetés 0 < 1 < 2 ; Possession seul : contre-pressing non nul et inférieur à Pressing seul ; sans coach : neutre ; empreintes de match identiques avant/après le 13j (aucun effet sur le jeu).
- 13h : chaque formation de la base (6 de l'onglet « Dispositifs tactiques » + formations préférentielles des coachs) donne au moins un rôle de couverture par côté ; défense à trois avec trois centraux : 0 latéral « latéral » sans catégorie ; série 100 matchs avant/après (même machine) : buts, tirs, passes réussies et possession dans l'intervalle de bruit de la série, sauf écart expliqué par les pistons ; position moyenne des latéraux des équipes à trois plus haute avec ballon et plus basse sans ballon qu'avant.
### Réalisation (05/12/2026, PC)

**Code.** `v2engine/consignes.py` : quatre phases (`PHASES`), table phase × style avec doses (`STYLE_PHASES`), budget à la moyenne borné à `PHASE_BUDGET` = 0,15, couples contradictoires (`ARBITRATIONS`, moitié de l'écart du style retenu par défaut, `ConditionalLever` pour l'autre sous sa condition, le couple compté pour ses deux styles dans la moyenne), zone déclencheur (`PRESS_TRIGGERS`, couloir à 12 m), latéraux projetés (`fullbacks_projected` : 2, 0 en Défensif, 1 côté ballon en Défensif + Offensif). `TeamInstructions` porte ses quatre `PhaseInstructions` (les six leviers globaux du 13a disparaissent : aucun lecteur). `v2engine/roles.py` : `team_roles(formation, joueurs)`, `defenders_in` ; `v2engine/match.py` : `_build_players` lit `team_roles`. Code moteur : environ 190 lignes ajoutées (sous le plafond de 400).

**Écart au plan, tranché pendant le code (délégation du propriétaire).** Une défense à trois ne passe en pistons que si la composition compte trois défenseurs centraux : Le Mans (3-1-4-2, dispositif absent de l'onglet, composition par quotas) aligne LB-DC-RB en ligne de trois ; ses latéraux y sont les défenseurs excentrés et gardent leur rôle.

**Correctif après le passage 1 de l'expert (REJECTED, voir plus bas).** Le rôle par défaut « ailier intérieur » des ailiers d'une défense à trois est retiré du lot (correctif A1(a) de l'expert) et reporté au ticket `L07b` ; le `13h` livre les pistons et la règle de cohérence. Réserve A2 corrigée : le couple contradictoire compte pour ses deux styles, un troisième style ne l'annule plus à lui seul (test du trio Défensif + Pressing + Possession).

**Rôles changés en Ligue 1.** Auxerre, Nice, Lens, Rennes (défense à trois, trois centraux) : latéraux sans catégorie → piston (Rennes garde son latéral défensif). PSG (4-3-3, deux latéraux « piston ») : le latéral droit (couloir tenu par un ailier de couloir) redevient latéral. Le Mans et les 12 autres clubs : inchangés.

**Tests (critères posés avant le code).**
- 13j : 13 tests (`tests/test_v2engine_consignes.py`), dont les 268 coachs de la base × 4 phases sous la table de test au maximum : aucun levier hors de ± 0,15, aucun coach plus extrême que son style le plus marqué ; Défensif + Pressing : bloc 0,925 entre 0,85 et 1,15, zone déclencheur tracée ; latéraux projetés 0 < 1 < 2 ; contre-pressing de la Possession 1,05 < 1,15 ; trio Défensif + Pressing + Possession non neutre ; sans coach neutre. Empreintes de 6 matchs de 10 min identiques avant/après le 13j (aucun effet sur le jeu).
- 13h : 7 tests (`tests/test_v2engine_roles.py`) : défense à trois, défense à quatre, un seul piston gardé, défense à trois sans trois centraux, lecture de la formation, toutes les formations de la base (onglet + formations des coachs + `FORMATIONS`, avec et sans catégories « piston ») couvertes des deux côtés, toutes les compositions de Ligue 1 couvertes ; test de trace adapté à `team_roles`.
- `test_v2engine_garde_attributs` (Jumping Reach) : en échec avec les ailiers intérieurs (scène partant d'Auxerre), recalé puis rendu à son état de `main` après le correctif (première divergence à la graine 7, pas 277, en 30 s) : fichier hors du lot.
- Suite complète (PC, en parallèle, 2 min 46) : **4 078 passés, 5 ignorés** (NLG), 4 063 au `L06b` + 15 cas.
- Déterminisme : deux exécutions, mêmes empreintes ; les matchs sans équipe touchée gardent les empreintes de `main`.

**Série 100 matchs, état livré (PC, graines 0 à 99 ; `mesures/L07-13h-avant-100.json`, `-apres2-100.json`, comparaison `L07-13h-comparaison2.txt`).** Buts par match 5,07 → 5,27 (+ 0,20 ± 0,40, bruit) ; tirs par équipe − 0,18 ± 0,44 ; xG neutre + 0,01 ± 0,22 ; xG après frappe + 0,30 ± 0,40 ; conversion + 0,9 pt ± 1,4 ; hors-jeu + 0,08 ± 0,44 ; passes réussies − 0,11 pt ± 0,19 ; fautes − 0,19 ± 0,67 : dans le bruit. Durée moyenne d'une possession 23,8 → 23,4 s (− 0,39 ± 0,32, significatif, − 1,6 %). Les 44 matchs sans équipe touchée sont identiques au bit près ; les 56 touchés : + 0,36 but. Rejeu des 56 matchs touchés à l'état livré (essai « pistons seuls », `L07-13h-scores-pistons-seuls.json`) : équipes touchées + 0,21 ± 0,62 but marqué, + 0,14 ± 0,46 encaissé.

**Placement (30 demi-matchs de 45 min, 5 équipes à domicile × 6 adversaires, mêmes graines ; `L07-13h-lateraux-avant.json`, `-apres2.json`).** Latéraux des équipes touchées, sans ballon : 46,1 → 42,7 m de leur but (Nice − 4,9, Auxerre − 4,5, Rennes − 3,7, Lens − 2,4 : ligne de cinq) ; avec ballon : 53,7 → 53,7 m (Auxerre + 2,8, Lens + 0,8, Nice + 0,1, Rennes − 0,4 ; PSG − 3,2, un latéral redevenu prudent), écart à l'axe 19,1 → 19,5 m. Critère « plus bas sans ballon » tenu ; « plus haut avec ballon » tenu faiblement (la hauteur est bornée par la ligne du bloc : réserve A3, reportée au `L07b`).

**Durée réelle** : environ 4 h 45 (analyse 40 min, développement 1 h 20, tests 55 min, intégration et diagnostics 1 h 30, vérifications 20 min), estimée après coup ; + 30 % sur 3 h 40. Cause : passage 1 de l'expert (correctif A1(a), A2, recalage du test d'attributs, nouvelle série) et attribution de l'écart de buts (rejeux, essai A/B). Temps machine hors total : trois séries de 100 matchs (environ 19 min chacune), trois rejeux de 56 matchs (environ 11 min), trois mesures de placement (environ 5 min), quatre suites complètes (environ 3 min).

### Passage 1 de l'expert (05/12/2026)

- Verdict expert : **REJECTED** (empreinte `4b6d502e…`). QC : non lancé (l'expert d'abord). Clôture : non validée.
- A1 [BLOQUANT] : critère des buts du 13h non tenu (+ 0,52 ± 0,36 ; équipes touchées + 0,95) ; l'explication « occasions mieux placées » est contredite par l'xG neutre inchangé (le gain vient de l'exécution de la frappe). Correctif A1(a) appliqué : ailier intérieur par défaut retiré, reporté au `L07b`.
- A2 [RÉSERVE] : un troisième style pouvait annuler un couple contradictoire à zéro ; corrigé (couple compté pour ses deux styles, test du trio).
- A3 [RÉSERVE] : piston à peine plus haut que le latéral avec ballon ; reportée au `L07b`.
- A4 [FACULTATIF] : latéral défensif de Rennes, part du temps dans son demi-espace − 0,56 avec les ailiers intérieurs ; à l'état livré, − 0,02 ± 0,04 (bruit, `L07-13h-comparaison2.txt`, ligne 1260) : l'écart venait des ailiers intérieurs.
### Passage 2 de l'expert et contrôle qualité (05/12/2026)

- Verdict expert : **APPROVED_WITH_RESERVATIONS** (empreinte `db5341c5…`). QC : **VALIDÉ** (journal, entrée `3b078e78`). Clôture : **VALIDÉ** (réserve A1 acceptée par le propriétaire : « J'accepte A1 », 05/12/2026).
- A1 [RÉSERVE] : avec ballon, le piston ne monte presque pas plus haut qu'avant (ensemble 53,65 → 53,74 m ; écart de décalage des rôles 7 m) ; condition : `L07b`, point 3, ou calibration.
- A2 [FACULTATIF] : annulation exacte à zéro encore possible pour certaines valeurs de table ; test sur la table réelle à ajouter au 13b.
- À surveiller (expert) : durée des possessions (− 1,6 %) ; équilibre entre clubs selon la formation quand le `L07b` réintroduira l'ailier intérieur.
