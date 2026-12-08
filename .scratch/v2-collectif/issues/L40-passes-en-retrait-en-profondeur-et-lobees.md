# L40: Passes en retrait, en profondeur et lobées

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** passes en retrait et en profondeur ; passe lobée.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L40` ») :

- **`v2-collectif/32a`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Passes en retrait et en profondeur. Fichier : `.scratch/v2-collectif/issues/32a-passes-en-retrait-et-en-profondeur.md`.
  - What to build : 1. **Passe en retrait** : vers un défenseur ou le gardien, pour relâcher la pression ou changer de côté. Elle existe comme simple passe vers un partenaire plus proche de son but (`defense.py:102`), reconnue seulement comme déclencheur de pressing ; elle devient un choix reconnu, avec son risque. 2. **Passe en profondeur** : visée vers l'espace derrière la ligne adverse pour un joueur qui appelle (ticket 16), distincte d'une passe au sol ordinaire. Le hors-jeu la rend risquée.
- **`v2-collectif/32b`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Passe lobée. Fichier : `.scratch/v2-collectif/issues/32b-passe-lobee.md`.
  - What to build : une passe par-dessus la défense vers un joueur lancé ou un espace. Elle passe au-dessus des joueurs selon la vraie hauteur du ballon (`v2-hauteur-ballon/03`) : un joueur ne l'intercepte que là où elle est dans sa portée, en pratique près du point de chute. Plus difficile qu'une passe au sol sur la même distance. C'est une option de plus dans la décision du porteur (ticket 33), à côté des passes du 32a.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L38` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L41`, `L43`, `L63`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** découpé (08/12/2026, décision du propriétaire du 08/12/2026) en `L40a` (passe en profondeur, timing selon Vision, Passing et Decisions, hors-jeu d'une passe trop tardive, retrait reconnu), `L40b` (passe d'anticipation, entente passeur-receveur, mésententes ; demande du propriétaire) et `L40c` (passe lobée) ; statut précédent : à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-collectif/32a` | non estimé (compté 2 h) |
| `v2-collectif/32b` | non estimé (compté 2 h) |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 40** |

Confiance : faible. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

