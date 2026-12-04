# L04: Couloirs et largeur en possession

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** couloirs et demi-espaces (module partagé, mesure) ; occupation de la largeur.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L04` ») :

- **`v2-realisme/09a`** (P1, 1 h 35 ; sans effet sur le jeu (mesure, outil ou structure)) : Couloirs et demi-espaces : définition et mesure. Fichier : `.scratch/v2-realisme/issues/09a-couloirs-et-demi-espaces.md`.
  - What to build : Définir cinq couloirs (deux extérieurs, deux demi-espaces, l'axe) dans un module partagé, et ajouter au banc l'occupation de chaque couloir par équipe et par phase (joueurs présents, part du temps avec au moins un joueur dans chaque couloir extérieur).
- **`v2-realisme/09b`** (P1, 1 h 55 ; change le jeu, série avant/après à part) : Occuper la largeur en possession. Fichier : `.scratch/v2-realisme/issues/09b-occupation-des-couloirs-en-possession.md`.
  - What to build : En possession installée, chaque couloir extérieur a au moins un joueur et aucun couloir n'en a plus que la limite validée ; la règle s'applique au choix de l'espace et à la place de référence (02d).

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L05`, `L06`, `L10`, `L43`, `L45`, `L46`, `L48`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** livré (04/12/2026), validé expert + QC

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/09a` | 1 h 35 |
| `v2-realisme/09b` | 1 h 55 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 10** |

Confiance : élevée. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Lancement (04/12/2026)

Lancé sur demande du propriétaire (« l04 », 04/12/2026). Branche `claude/v2-realisme-L04`, partie de `main` à jour (`a989c3d`). Seuils, définitions et recommandations retenus par la consigne permanente du propriétaire du 03/12/2026 (« Considéré que je valide toujours tes recommandations et les avis d'expert »).

**Estimation revue** : 3 h 20 (`09a` 1 h 20 : module, banc, scènes, référence ; `09b` 2 h : règle, scènes, deux séries, documentation). Confiance moyenne. Temps machine hors total : une série de 100 matchs de référence (sert aussi de série « avant » du `09b`, le `09a` ne changeant pas le jeu), une série « après » de 100 matchs, suite complète.

**Constantes du `09a`** (proposées par Claude, retenues par délégation) : cinq couloirs limités par les lignes de la surface de réparation (13,84 m de chaque touche) et de la surface de but (24,84 m), prolongées sur tout le terrain (convention courante du jeu de position ; chiffre réel : sans objet, c'est une convention). Couloirs extérieurs 13,84 m, demi-espaces 11 m, axe 18,32 m. Gauche et droite vus depuis le but de l'équipe, comme au banc (`_place`).

**Critères d'acceptation chiffrés du `09a`** (posés avant le code) :
1. Module `v2engine/couloirs.py` : un joueur en y donné tombe dans le couloir attendu (scènes aux limites, deux équipes en miroir).
2. Banc : par équipe et par situation de jeu, joueurs de champ dans chaque couloir, part du temps avec chaque couloir extérieur occupé, avec les deux, joueurs du couloir le plus chargé (scène vérifiée).
3. Référence publiée (`docs/INDICATEURS_V2.md`) sur 100 matchs (nombre fixé avant la mesure ; le ticket en demandait 20).
4. Moteur inchangé : aucune ligne de jeu touchée ; suite complète verte.

**Constantes du `09b`** (proposées par Claude, retenues par délégation, posées avant la série « après ») : le joueur de champ le plus large de la forme avec ballon, de chaque côté (`Bloc.wide`, ordre des noms à égalité), tient le couloir extérieur en possession installée : place de référence à `WIDTH_HOLD_M` = 23 m au moins de l'axe (11 m de la touche) ; quand il appelle, il choisit un espace de son couloir s'il en trouve un. 25 m proposés d'abord, ramenés à 23 m (demi-largeur de la forme avec ballon de 46 m) avant toute mesure : à 25 m, ballon au centre, la forme calibrée passait à 50 m de large (1 m de bloc ≈ 1,4 tir par équipe, ticket 04). Limite par couloir `LANE_LIMIT` = 4 coéquipiers de champ (positions, porteur compris) : un appelant écarte les espaces d'un couloir plein, sauf s'il n'en reste aucun. Chiffres réels : non trouvés. Après le passage 1 de l'expert (réserve A1) : `WIDTH_FADE_M` = 10 m, la correction est entière jusqu'à 70 m de progression du ballon et s'efface linéairement jusqu'à 80 m, en possession installée comme au dernier tiers (proposé par Claude, retenu par délégation).

**Critères d'acceptation chiffrés du `09b`** (posés avant le code ; série appariée de 100 matchs, mêmes graines, même machine) :
1. Possession installée, deux couloirs extérieurs occupés : de 49,9 % à 65 % au moins.
2. Couloir le plus chargé en possession installée : pas en hausse significative.
3. Buts, tirs par équipe, passes réussies : écart signalé s'il dépasse 10 % ou sort du bruit.
4. Scènes : possession installée, ballon près d'une touche, un joueur dans chaque couloir extérieur (deux équipes) ; règle inactive hors possession installée ; un joueur déjà plus large n'est pas ramené ; le joueur de largeur cherche son espace dans son couloir ; un appelant évite un couloir plein et n'est pas bloqué sans autre espace.
5. Déterminisme : mêmes empreintes sur deux exécutions ; suite complète verte, compte comparé.

## Rapport (04/12/2026)

- **Code** :
  - `v2engine/couloirs.py` (nouveau, `09a`) : limites, `lane`, `lane_counts`, `lateral`, `outside_lanes_held`.
  - `v2engine/bloc.py` (`09b`) : `WIDTH_HOLD_M`, `WIDTH_FADE_M`, `Bloc.wide` (jamais le même joueur des deux côtés), `Bloc.width_lane`, `Bloc._held_width` appliqué dans `reference` en possession installée et au dernier tiers, entier jusqu'à 70 m de progression du ballon, effacé linéairement jusqu'à 80 m.
  - `v2engine/off_ball.py` (`09b`) : `LANE_LIMIT`, `full_lanes` ; `choose_space` reçoit `hold_lane` et `crowded_lanes` (filtres souples, comme l'écart aux coéquipiers ; une liste réduite à un seul espace supprime le tirage parmi les autres, sans effet sur le déterminisme à graine fixée).
  - `v2engine/cerveau.py` (`09b`) : l'appel en possession installée passe le couloir tenu et les couloirs pleins.
  - `scripts/v2_indicators.py` (`09a`) : `Collector._lanes`, échantillonné avec la géométrie.
  - Diff de code moteur : environ 75 lignes, sous le plafond de 400.
- **Tests** : `tests/test_v2engine_couloirs.py`, 23 cas (limites aux bords, miroir des deux équipes, comptes, banc par situation ; scènes du `09b` du critère 4, fondu et franchissement des 70 m). Adaptés : `tests/test_v2engine_bloc.py` (2 tests de la forme avec ballon des rôles et du glissement, portés sur la transition offensive, avec ballon et sans la règle de largeur ; leur intention est inchangée), `tests/test_mesure_centres.py` (2 tests de relevé sur 8 min du match 0, portés à 12 min : la trajectoire change et ces 8 minutes n'ont plus d'entrée dans la zone de centre ; 12 min en ont 7, précédent des reports 05a, 05c et 05d) et `tests/test_mesure_defense_surface.py` (même cause, 8 min portées à 12 min : à 8 et 10 min, une famille d'épisodes manque à `analyse`).
- **Référence (`09a`) et série avant/après (`09b`, version corrigée après la réserve A1)** : section 96 de `docs/INDICATEURS_V2.md`. Possession installée, deux couloirs extérieurs occupés **49,9 → 83,0 %** (+ 33,1 pts ± 0,9) ; dernier tiers 29,3 → 42,6 % ; couloir le plus chargé 4,38 → 4,34 ; largeur avec ballon 42,9 → 44,6 m ; buts 5,18 → 4,98, tirs par équipe 15,0 → 14,5, passes réussies 83,7 → 83,9 % (bruit). Autres écarts significatifs, faibles : contacts francs − 13 par match, appels des AD − 2,3 par match, contre-pressings − 4,2 par match. Première version (sans fondu, possession installée seule) : 82,1 %, buts 5,10.

### Critères

| Critère | Résultat |
|---|---|
| `09a` 1. Module | atteint : 15 cas (limites, miroir, comptes, banc) |
| `09a` 2. Banc | atteint : scène vérifiée par situation |
| `09a` 3. Référence | atteint : 100 matchs, section 96 |
| `09a` 4. Moteur inchangé | atteint : le `09a` ne touche aucune ligne de jeu (la série de référence tourne sur le moteur de `main`, banc seul ajouté) |
| `09b` 1. Deux couloirs extérieurs | atteint : 83,0 %, au-dessus de 65 % |
| `09b` 2. Couloir le plus chargé | atteint : − 0,05 ± 0,02 (en baisse) |
| `09b` 3. Garde-fous | atteint : buts, tirs, passes réussies dans le bruit |
| `09b` 4. Scènes | atteint : 8 cas (dont le franchissement des 70 m sans saut) |
| `09b` 5. Déterminisme et suite | atteint : deux exécutions de 2 matchs identiques hors temps de calcul (version corrigée : `3b3e9a43…` et `57a885a4…`, seul `secondes par match` diffère ; de même pour la première version) ; **4 019 passés, 5 ignorés** (tests NLG, venv absent du PC), 0 échec, 3 min 05 ; 3 996 au L03, + 23 tests |

- **Non exécuté** : contrôle à l'écran (ailier du côté opposé qui reste large en possession installée : à regarder dans un match rejoué).
- **Durée** : estimée 3 h 10 au lot, revue à 3 h 20 au lancement (200 min). Réelle, environ 3 h 05 (185 min, non chronométrée, estimée après coup) : analyse 30 min, `09a` 25 min, `09b` 45 min, intégration et vérifications 25 min (tests adaptés, fins de ligne, déterminisme), documentation 25 min, correction de la réserve A1 et des facultatifs du passage 1 de l'expert 35 min (fondu, scènes, tests de relevé, documentation). Écart − 8 % : sous 30 %. Temps machine hors total : trois séries de 100 matchs (19 min chacune, comme l'outil l'estimait ; 10 min annoncées d'abord, corrigé au lancement), quatre exécutions de 2 matchs, quatre suites complètes (environ 3 min chacune).

## Comments

- 04/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS. A1 (place de l'ailier opposé qui saute d'environ 10 m au passage au dernier tiers, seuil des 70 m sans hystérésis) corrigée plutôt qu'acceptée : fondu de la règle entre 70 et 80 m de progression du ballon, appliqué aussi au dernier tiers, scène du franchissement des 70 m ; série de 100 matchs relancée (83,0 %). Facultatifs corrigés : A2 (assertion qui vérifie le repli sur l'axe plein), A3 (commentaire « 25 m »), A4 (tirages aléatoires, rapport), A5 (jamais le même joueur des deux côtés). Pas de QC sur la première version.
- 04/12/2026, passage 2 : expert APPROVED (A1 du passage 1 levée) ; facultatifs laissés : A1 (bascule de la place de l'ailier opposé à la fin de la transition offensive, temps réel du jeu ; fondu temporel à envisager si l'écran montre un écart brusque), A2 (choix de l'espace selon le couloir en possession installée seulement, pas au dernier tiers), A3 (assertion sur deux lignes peu lisible). QC VALIDÉ (mêmes remarques non bloquantes : contrôle à l'écran non fait, assertion peu lisible). Clôture VALIDÉ.

