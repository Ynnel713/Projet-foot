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

**Status:** à faire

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

