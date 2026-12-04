# L02: Repli à la perte et coulissement

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** le bloc recule à la perte jusqu'au ballon contenu (1,5 s à confirmer) ; coulissement côté ballon.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L02` ») :

- **`v2-realisme/10m1`** (P1, 2 h 05 ; change le jeu, série avant/après à part) : Repli en hauteur à la perte, et remontée de la ligne dès que le ballon est contenu. Fichier : `.scratch/v2-realisme/issues/10m1-hauteur-de-repli-et-remontee-de-la-ligne.md`.
  - What to build : 1. **Cible de repli en hauteur.** À la perte, la place de référence du bloc vise une hauteur en retrait du ballon, d'une profondeur à proposer, au lieu de suivre le ballon vers l'avant. 2. **Ballon contenu** (définition validée par le propriétaire le 26/11/2026), lue sur le monde perçu. Le porteur est le porteur adverse, celui qui a récupéré le ballon. Le ballon est contenu quand l'adversaire cède du terrain ou ne progresse pas : - un des déclencheurs du pressing d'équipe de `v2engine/defense.py`, réutilisés tels quels (une seule définition partagée) : passe de l'adversaire vers son propre but, receveur au moins 3 m plus près de son but (`BACKWARD_PASS_M`), ou porteur adverse qui reçoit en reculant vers son but (`BACKWARD_MPS`) ; - ou porteur adverse pressé (presseur à `PRESSED_M` = 3 m ou moins) depuis au moins `MAX_REACTION_S` = 1,0 s sans avoir progressé ni passé.
- **`v2-realisme/10e`** (P1, 1 h 45 ; change le jeu, série avant/après à part) : Coulissement : côté ballon serré, côté opposé resserré vers l'axe. Fichier : `.scratch/v2-realisme/issues/10e-coulissement-cote-ballon.md`.
  - What to build : Sans ballon, les joueurs côté ballon suivent davantage le ballon en largeur et ceux du côté opposé rentrent vers l'axe (deux parts validées), ce qui compresse le bloc côté ballon.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L01` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L03`, `L54`, `L80`, `L81` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/10m1` | 2 h 05 |
| `v2-realisme/10e` | 1 h 45 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 30** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

