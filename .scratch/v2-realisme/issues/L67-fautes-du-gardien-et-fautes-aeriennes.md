# L67: Fautes du gardien et fautes aériennes

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** sorties sur ballon libre ; charge au saut, sortie aérienne.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L67` ») :

- **`v2-realisme/21c2`** (P1, 1 h 30 ; change le jeu, série avant/après à part) : Faute du gardien dans ses sorties sur un ballon libre. Fichier : `.scratch/v2-realisme/issues/21c2-faute-du-gardien-en-sortie.md`.
  - What to build : Quand le gardien et un attaquant arrivent ensemble sur un ballon libre, contact possible ; si le gardien arrive en retard, faute (penalty dans sa surface, coup franc hors de la surface). Prudence de surface du 21c1. Le volet aérien (poing qui percute) va au 21c7 ; le face-à-face (gardien qui fauche le dribbleur) reste au `v2-attributs-restants/10b`.
- **`v2-realisme/21c7`** (P1, 1 h 25 ; change le jeu, série avant/après à part) : Fautes aériennes : charge dans le dos au saut, sortie aérienne du gardien. Fichier : `.scratch/v2-realisme/issues/21c7-fautes-aeriennes.md`.
  - What to build : Sauter dans le dos de l'adversaire au duel aérien (15b) ; gardien qui percute l'attaquant en sortie aérienne (poing ou sortie). Penalty dans la surface ; prudence de surface du 21c1.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** retiré (17/12/2026) — décision du propriétaire du 17/12/2026, remplacé par CAL-01 / VIS-01 / SCE-01 / ATT-01 (après la calibration, faible visibilité ; DEC-098) ; statut précédent : à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/21c2` | 1 h 30 |
| `v2-realisme/21c7` | 1 h 25 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **2 h 35** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

