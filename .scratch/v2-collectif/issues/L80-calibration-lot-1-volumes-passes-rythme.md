# L80: Calibration, lot 1 : volumes, passes, rythme

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** inchangé.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L80` ») :

- **`v2-collectif/22a`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Calibration, lot 1 : volumes physiques, passes et rythme. Fichier : `.scratch/v2-collectif/issues/22a-calibration-volumes-et-passes.md`.
  - What to build : régler, dans leurs fourchettes validées, les constantes de course, de passe et de duel, sur au moins 50 matchs. Chaque levier est proposé avant d'être appliqué.

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** tous les lots de la phase « Moteur avant la calibration » (`L01` à `L79`), règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration.

**Bloque :** `L81`.

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-collectif/22a` | non estimé (compté 2 h) |
| **Lot** (somme, moins 20 min par ticket fusionné) | **2 h** |

Confiance : faible. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

**Note du 07/12/2026 (réserve A1 de l'expert au `L18b`, acceptée par le propriétaire) :** réussite des contournements 73 % (repère 37 à 56 %) avec 8,3 tentatives par équipe et par match ; le gain du geste ne compte que le point visé, pas l'espace derrière le défenseur. Critère chiffré à tenir : réussite entre 37 et 56 % et au moins 10 tentatives par équipe et par match (100 matchs).

**Note du 07/12/2026 (lot `v2-realisme/L19`, écarts gardés par le propriétaire) :** crochet 10,3 par équipe et par match, 69 % réussis (dribbles au total 18,1 par équipe, repère environ 18 ; réussite à ramener avec celle des contournements, 37 à 56 %) ; tacle glissé 7,9 % des tacles tentés, 67 % en faute ; tacles tentés 46,2 par match (42,6 avant le lot, repère environ 33) ; fautes 24,8 par match (repère 21 à 26).
