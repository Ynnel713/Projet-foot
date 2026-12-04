# L05: Demi-espaces et formations asymétriques

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** demi-espaces selon le rôle ; formations asymétriques.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L05` ») :

- **`v2-realisme/09c`** (P1, 1 h 40 ; change le jeu, série avant/après à part) : Occuper les demi-espaces selon le rôle. Fichier : `.scratch/v2-realisme/issues/09c-demi-espaces-par-role.md`.
  - What to build : Les rôles « relayeur », « meneur » et « ailier intérieur » (02c) cherchent leur espace d'abord dans leur demi-espace ; les autres rôles gardent leur logique.
- **`v2-realisme/09d`** (P1, 1 h 30 ; change le jeu, série avant/après à part) : Formations asymétriques. Fichier : `.scratch/v2-realisme/issues/09d-asymetrie-des-roles.md`.
  - What to build : Permettre deux rôles différents au même poste de part et d'autre (par exemple latéral gauche offensif, droit défensif), lus depuis la composition (repli : rôle par défaut). Positions moyennes asymétriques en conséquence.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L04` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L06`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** livré (05/12/2026), validé expert + QC

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/09c` | 1 h 40 |
| `v2-realisme/09d` | 1 h 30 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **2 h 50** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [x] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [x] Une série avant/après par changement de comportement du moteur, sur la même machine
- [x] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [x] Suite complète passée, compte comparé à l'attendu
- [x] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Lancement (04/12/2026)

Lancé sur demande du propriétaire (« Lance l05 », 04/12/2026). Branche `claude/v2-realisme-L05`, partie de `main` à jour (`7a34889`, `L04` livré). Seuils, définitions et recommandations retenus par la consigne permanente du propriétaire du 03/12/2026 (« Considéré que je valide toujours tes recommandations et les avis d'expert »).

**Constat de lancement du `09d`** (compositions de `pick_best_formation`, 18 clubs de Ligue 1, script `C:/…/scratchpad/asym.py`, PC) : le constat du ticket (« aucune donnée ne permet un côté différent de l'autre ») est dépassé. Le rôle vient de la catégorie de chaque joueur dans la base (`roles.role_of`, 02c), et les places avec et sans ballon suivent déjà le rôle (02d, 02e). **12 compositions sur 18 sont asymétriques** : latéraux 6 sur 17 (piston d'un côté, latéral de l'autre : Lorient, Lille, Lens, Strasbourg, Lyon ; latéral défensif à gauche : Rennes), ailiers 6 sur 14 (ailier intérieur d'un côté, ailier de couloir de l'autre : Toulouse, Nice, Marseille, Paris FC, PSG ; second attaquant et ailier intérieur : Monaco). **Recommandation retenue : pas de code moteur pour le `09d`.** L'asymétrie est mesurée au banc (place moyenne par poste et par rôle) et verrouillée par une scène. Choisir un rôle par côté indépendamment du joueur relève des rôles par formation (`13h`, lot `L07`, « au moins un rôle de couverture par côté »), qui écrira ces rôles dans la composition.

**Constantes du `09c`** (proposées par Claude, retenues par délégation ; chiffres réels non trouvés) :
- rôles concernés : milieu relayeur, mezzala, meneur, ailier intérieur (les trois du ticket, plus la mezzala, dont l'intention, `roles.ROLES`, est le demi-espace) ;
- situations : possession installée et dernier tiers (le demi-espace sert entre les lignes, jusque devant la surface) ;
- demi-espace visé : celui du côté de sa place de départ ; parti dans l'axe (1 m ou moins), celui du côté du ballon ;
- mécanisme : biais de choix et non obligation, comme la largeur du `09b` : à l'appel, les espaces hors de son demi-espace sont écartés s'il en reste un dedans ; la largeur tenue du `09b` prime (un joueur de largeur reste dans son couloir extérieur) ; la place de référence ne change pas.

**Critères d'acceptation chiffrés** (posés avant le code ; série appariée de 100 matchs, mêmes graines, même machine) :
1. `09c` : part du temps dans son demi-espace en possession installée, moyenne des quatre rôles : + 5 points au moins, écart significatif ; chaque rôle rapporté.
2. `09c` : passes reçues dans les deux demi-espaces (part des passes reçues) : en hausse, écart significatif.
3. `09c` : garde-fous : deux couloirs extérieurs occupés en possession installée reste à 75 % au moins (83,0 % au `L04`) ; buts, tirs par équipe, passes réussies : écart signalé s'il dépasse 10 % ou sort du bruit.
4. `09c` : scènes : un ailier intérieur et un relayeur choisissent leur espace dans leur demi-espace quand il en existe un ; un joueur de largeur garde son couloir extérieur ; les autres rôles ne changent pas ; hors possession installée et dernier tiers, rien ne change.
5. `09d` : scène, latéral gauche piston et droit latéral défensif : hauteurs de référence différentes, avec et sans ballon ; série de référence : place moyenne avec ballon du piston plus haute que celle du latéral, écart rapporté.
6. Déterminisme : mêmes empreintes sur deux exécutions ; suite complète verte, compte comparé (4 019 au `L04`).

**Estimation revue** : 2 h 20 (`09c` 1 h 40 ; `09d` 40 min : constat, mesure au banc, scène, documentation). Confiance moyenne. Temps machine hors total : deux séries de 100 matchs (19 min chacune), suite complète.

## Rapport (04/12/2026)

- **Code** :
  - `v2engine/couloirs.py` (`09c`) : `DEMI_ESPACES`, `half_space` (demi-espace du côté de la place de départ ; parti dans l'axe, 1 m ou moins, celui du côté du ballon) et `into_lane` (point ramené dans un couloir, à 1 m au moins de ses bords).
  - `v2engine/off_ball.py` (`09c`) : `HALF_SPACE_ROLES` (milieu relayeur, mezzala, meneur, ailier intérieur).
  - `v2engine/cerveau.py` (`09c`) : à l'appel, en possession installée et au dernier tiers, un joueur de ces rôles qui ne tient pas la largeur (`09b`, prioritaire) cherche son espace depuis son demi-espace (point de recherche ramené dans le demi-espace par `into_lane`) et écarte les espaces hors de son demi-espace s'il en reste un dedans (filtre souple `hold_lane` du `09b`). La place de référence du bloc ne change pas.
  - `scripts/v2_indicators.py` et `scripts/measure_v2.py` (banc) : `in_own_half_space`, part du temps dans son demi-espace en possession installée par rôle, place moyenne avec et sans ballon par poste et par rôle, passes reçues par couloir.
  - `09d` : **aucun code moteur** (constat de lancement : 12 compositions sur 18 déjà asymétriques par les rôles des joueurs).
  - Diff de code moteur : environ 30 lignes, sous le plafond de 400.
- **Première version écartée** (filtre seul, sans ramener le point de recherche, série `mesures/L05-09c-apres-100.json`, comparaison `L05-09c-comparaison.log`) : moyenne des quatre rôles + 4,6 points (ailier intérieur + 11,3, meneur + 3,5, mezzala + 2,6 dans le bruit, relayeur + 1,1), sous le critère 1. Cause, vue dans les scènes : les espaces candidats sont tirés à ± 7,5 m de la place du joueur ; un relayeur ou un meneur placé dans l'axe n'en a souvent aucun dans son demi-espace, ou ils sont écartés par l'écart aux coéquipiers, et le filtre ne joue pas. Correction : le point de recherche est ramené dans le demi-espace. Estimation revue de 2 h 20 à 3 h 00 à ce moment.
- **Tests** : `tests/test_v2_demi_espaces.py`, 18 cas (banc ; `half_space`, `into_lane` ; scènes du critère 4 : quatre rôles en possession installée, dernier tiers, autres rôles et transition offensive inchangés, joueur de largeur prioritaire ; scène du `09d`). Adapté : `tests/test_mesure_centres.py` (4 tests de relevé sur 12 min du match 0 portés à 16 min : la trajectoire change et ces 12 minutes n'ont plus d'entrée dans la zone de centre ; 14 min en ont 4, 16 min en ont 10 ; précédent du `L04`).
- **Série avant/après** (100 matchs, graines 0 à 99, PC ; avant `mesures/L05-avant-100.json`, après `L05-09c-apres-ancre-100.json`, comparaison appariée `L05-09c-ancre-comparaison.log`) : section 97 de `docs/INDICATEURS_V2.md`.

### Critères

| Critère | Résultat |
|---|---|
| 1. Temps dans son demi-espace | atteint : moyenne des quatre rôles **+ 6,9 points** (ailier intérieur 64,4 → 76,4 %, + 12,0 ± 1,2 ; meneur 17,8 → 25,9 %, + 8,1 ± 1,6 ; mezzala 61,2 → 67,1 %, + 5,9 ± 2,7 ; relayeur 40,2 → 42,0 %, + 1,8 ± 0,8), chacun significatif |
| 2. Passes reçues dans les demi-espaces | atteint : 38,2 → 38,9 %, **+ 0,73 point ± 0,37** (écart apparié de la somme des deux demi-espaces ; gauche + 0,44 ± 0,36, droit + 0,29 ± 0,38) |
| 3. Garde-fous | atteint : deux couloirs extérieurs occupés 83,0 → 82,5 % (au-dessus de 75 %) ; buts 4,98 → 5,36 (+ 0,38 ± 0,65), tirs par équipe 14,5 → 15,0 (+ 0,5 ± 0,75), passes réussies 83,9 → 84,1 % : bruit. Hors garde-fous : centres par équipe 6,21 → 5,73 (− 0,48 ± 0,46, − 7,7 %, significatif ; réserve A1 de l'expert, voir ci-dessous) |
| 4. Scènes | atteint : 7 cas (quatre rôles en possession installée, dernier tiers, autres rôles et transition offensive, joueur de largeur) |
| 5. `09d` | atteint : scène (piston à gauche plus haut que le latéral défensif à droite avec ballon, plus bas sans ballon, amplitude plus grande de 10 m au moins) ; série de référence : latéral gauche piston 51,6 m avec ballon, latéral gauche « latéral » 45,7 m, + 5,8 m ; latéral droit « latéral » 47,9 m |
| 6. Déterminisme et suite | atteint : deux exécutions de 2 matchs identiques hors `secondes par match` ; **4 037 passés, 5 ignorés** (tests NLG, venv absent du PC), 0 échec, 3 min 15 ; 4 019 au `L04`, + 18 tests |

- **Point à surveiller, centres** (réserve A1 de l'expert, passage 1) : les centres baissent de 7,7 % (6,21 → 5,73 par équipe ; première version 5,96), dans le sens du « jeu axial » signalé par le propriétaire. Cause d'abord supposée : au dernier tiers, la largeur tenue du `09b` ne s'applique pas à l'appel. Essai de correction après le passage 2 de l'expert (largeur tenue étendue à l'appel au dernier tiers, série `L05-09c-apres-largeur-100.json`, comparaison `L05-09c-largeur-comparaison.log`) : centres 5,76 (− 0,45 ± 0,45), deux couloirs extérieurs occupés au dernier tiers inchangés (+ 0,2 pt ± 1,2) ; sans effet, retiré (le code revu est celui de la série retenue). La baisse tient donc aux rôles eux-mêmes plutôt qu'à un couloir laissé vide : l'ailier intérieur, qui centrait depuis son couloir, joue davantage dans le demi-espace. Le centre revient au latéral. À reprendre avec la largeur au dernier tiers (`L48` dédoublement, `13h` rôles par formation) ; un correctif moteur serait un ticket à part, avec sa série. Section 97 de `INDICATEURS_V2.md`.
- **Point à surveiller** (hors périmètre) : le latéral gauche « latéral défensif » (un club, n = 11 matchs) a une place moyenne plus haute que le piston, avec ballon (54,2 m) comme sans ballon (47,6 m) ; c'est l'inverse de son intention (`roles.ROLES`). Échantillon d'une seule équipe, dont le bloc peut être haut : à relire au `13h` (lot `L07`, rôles par formation), où la hauteur relative des rôles sera revue.
- **Non exécuté** : contrôle à l'écran (ailier intérieur et meneur qui se placent entre les lignes, dans leur demi-espace, en possession installée).
- **Durée** : estimée 2 h 50 au lot, revue à 2 h 20 au lancement puis à 3 h 00 après la première série. Réelle, environ 3 h 05 (185 min, non chronométrée, estimée après coup) jusqu'au passage 1 de l'expert, puis 45 min pour la réserve A1 (documentation, essai de correction et retrait), soit 3 h 50 (230 min) : analyse et constat du `09d` 40 min, `09c` code 25 min, scènes 35 min (géométrie des scènes, voir ci-dessus), diagnostic et correction après la première série 20 min, intégration et vérifications 25 min (tests de relevé, déterminisme), documentation 40 min. Écart + 28 % sur l'estimation revue (180 min), + 35 % sur celle du lot (170 min) : la réserve A1 de l'expert (45 min) explique le dépassement de 30 % sur l'estimation du lot. Temps machine hors total : quatre séries de 100 matchs (dont l'essai de correction de la réserve A1) (environ 19 min chacune), deux exécutions de 2 matchs, deux suites complètes (environ 3 min chacune), sondes du relevé des centres.

## Comments

- **04/12/2026, passage 1** : expert APPROVED_WITH_RESERVATIONS ; QC non lancé (corrections d'abord). Réserve A1 : baisse significative des centres (6,21 → 5,73 par équipe, − 7,7 %) non rapportée. Facultatif A2 : deux lignes vides avant `into_lane`. Corrections : A1 documentée (rapport, section 97, ligne du plan), A2 corrigée.
- **04/12/2026, passage 2** : expert APPROVED_WITH_RESERVATIONS ; réserve A1 maintenue (défaut réel, sens du « jeu axial », acceptation du propriétaire ou correctif). Facultatif A2 : docstring de `into_lane` imprécise à moins de 1 m d'un bord (non retenu : sans effet sur le jeu). Essai de correctif (largeur tenue étendue à l'appel au dernier tiers) : sans effet sur les centres (5,76), retiré ; le code revu est revenu à l'empreinte du passage 2 (`eb79d24b…`).
- **05/12/2026, clôture** : QC VALIDÉ (réserve de forme : le test « autres rôles » vérifie l'absence de cantonnement, l'identité repose sur la garde du code ; mineur : ordre des imports de `cerveau.py`). Réserve A1 acceptée par le propriétaire (« J'accepte », 05/12/2026), à reprendre au `L48` (dédoublement) ou au `13h` (rôles par formation). Décision de clôture : VALIDÉ.

