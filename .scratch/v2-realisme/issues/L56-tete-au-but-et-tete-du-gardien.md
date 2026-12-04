# L56: Tête au but et tête du gardien

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** tir de la tête ; gardien hors de sa surface.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L56` ») :

- **`v2-realisme/15c3`** (P2, non estimé ; change le jeu, série avant/après à part) : Tête au but. Fichier : `.scratch/v2-realisme/issues/15c3-tete-au-but.md`.
  - What to build : le tir de la tête passe par la résolution physique du tir (`05a`) avec la physique du `15c2` : frappe plus lente qu'au pied, visée vers le bas, gardien ; têtes cadrées et buts de la tête mesurés (profils Heading 99 contre 11).
- **`v2-realisme/15c1b`** (P2, 45 min ; change le jeu, série avant/après à part) : Tête du gardien hors de sa surface. Fichier : `.scratch/v2-realisme/issues/15c1b-tete-du-gardien-hors-de-sa-surface.md`.
  - What to build : un gardien hors de sa surface (il ne joue pas à la main) passe par le même choix du geste de la tête que les joueurs de champ (`15c1` : en pratique surtout le dégagement, dans sa moitié). À trancher avec le propriétaire avant le code : inclure ou non le gardien hors de sa surface comme adversaire du duel aérien (`15b1`) et de la bascule (`15b2`).

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L55` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L58`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/15c3` | non estimé (compté 2 h) |
| `v2-realisme/15c1b` | 45 min |
| **Lot** (somme, moins 20 min par ticket fusionné) | **2 h 25** |

Confiance : faible. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

