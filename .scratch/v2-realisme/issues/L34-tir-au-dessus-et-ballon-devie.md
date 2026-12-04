# L34: Tir au-dessus et ballon dévié

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** tir au-dessus par la vraie hauteur ; but sur ballon dévié, contre son camp.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L34` ») :

- **`v2-realisme/05f`** (P1, 2 h ; change le jeu, série avant/après à part) : Tir au-dessus de la barre par la vraie hauteur. Fichier : `.scratch/v2-realisme/issues/05f-tir-au-dessus-par-la-hauteur.md`.
  - What to build : Le tir reçoit une hauteur de départ et un angle d'élévation issus de l'exécution (35b) ; avec la gravité de 02a, il passe sous ou au-dessus de la barre ; l'arrêt du 05b tient compte de la hauteur atteignable par le gardien.
- **`v2-realisme/05i`** (P1, 2 h 00 ; change le jeu, série avant/après à part) : But sur ballon dévié, but contre son camp. Fichier : `.scratch/v2-realisme/issues/05i-but-sur-ballon-devie.md`.
  - What to build : Un ballon libre (dévié, repoussé, dégagé) qui franchit la ligne de but entre les poteaux et sous la barre compte comme but de l'équipe qui attaque ce but. Il faut une hauteur pour le ballon dévié (`v2-hauteur-ballon/02a` si livré, sinon règle provisoire à proposer). Le buteur est le dernier toucheur ; si son équipe n'est pas celle qui marque, c'est un but contre son camp (`GoalEvent.own_goal`, champ créé au 19b).

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L36`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/05f` | 2 h |
| `v2-realisme/05i` | 2 h 00 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 40** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

