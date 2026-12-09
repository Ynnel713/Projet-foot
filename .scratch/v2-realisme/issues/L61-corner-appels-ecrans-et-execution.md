# L61: Corner : appels, écrans et exécution

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** appels et écrans ; exécution (Corners).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L61` ») :

- **`v2-realisme/16c`** (P2, 1 h 55 ; change le jeu, série avant/après à part) : Corner : appels et écrans. Fichier : `.scratch/v2-realisme/issues/16c-appels-et-ecrans-sur-corner.md`.
  - What to build : Au signal du tireur, les attaquants font un appel vers leur zone cible ; un joueur peut faire écran à un défenseur individuel (contact du 11b, faute possible).
- **`v2-realisme/16d`** (P2, 1 h 55 ; change le jeu, série avant/après à part) : Corner : exécution (Corners). Fichier : `.scratch/v2-realisme/issues/16d-execution-du-corner.md`.
  - What to build : Le tireur (meilleur Corners de l'équipe) choisit la zone visée et le type de ballon (rentrant, sortant, court) ; Corners règle la précision ; trajectoire avec hauteur (`v2-hauteur-ballon/02a`) et effet (14b).

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L29`, `L39`, `L59`, `L60`, `L103` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L64`, `L75`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/16c` | 1 h 55 |
| `v2-realisme/16d` | 1 h 55 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 30** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

### Visionnage du propriétaire (09/12/2026)

Le `L103` pose un garde-fou (plus de retrait long vers le rond central, cibles limitées à la surface et au corner court) ; ce lot le remplace par le choix complet de la cible.
