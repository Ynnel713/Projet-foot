# L17: Ballon au pied du porteur

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** le ballon n'est plus collé au porteur ; jouable par un adversaire entre deux touches.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L17` ») :

- **`v2-realisme/04e`** (P1, 2 h 15 ; change le jeu, série avant/après à part) : Le ballon n'est plus collé au porteur. Fichier : `.scratch/v2-realisme/issues/04e-ballon-devant-le-porteur.md`.
  - What to build : Pendant une conduite, le ballon avance devant le porteur par touches : à chaque touche il part à une distance qui dépend de la vitesse et de Dribbling (touche plus courte pour un bon dribbleur), puis le porteur le rejoint. Le ballon a une position propre, visible à l'écran.
- **`v2-realisme/04f`** (P1, 2 h 05 ; change le jeu, série avant/après à part) : Ballon jouable par un adversaire entre deux touches. Fichier : `.scratch/v2-realisme/issues/04f-ballon-jouable-entre-deux-touches.md`.
  - What to build : Entre deux touches, le ballon peut être touché par un adversaire qui l'atteint avant le porteur (même détection de contact que les passes, `match._contacts`) ; la perte de conduite du 04a est alors en partie remplacée par ce mécanisme physique, sans double comptage (le tirage du 04a ne vaut plus que pour la dépossession au contact).

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L21`, `L27`, `L28`, `L76`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/04e` | 2 h 15 |
| `v2-realisme/04f` | 2 h 05 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **4 h** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

