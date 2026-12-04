# L81: Calibration, lot 2 : tactique collective

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** inchangé.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L81` ») :

- **`v2-collectif/22b`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Calibration, lot 2 : tactique collective. Fichier : `.scratch/v2-collectif/issues/22b-calibration-tactique.md`.
  - What to build : régler les constantes tactiques (bloc, pressing, transitions, combinaisons, hors-jeu) sur le moteur dont les volumes sont calés par le 22a. Chaque levier est proposé avant d'être appliqué.

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L02`, `L03`, `L08`, `L43`, `L49`, `L50`, `L80` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L82`.

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-collectif/22b` | non estimé (compté 2 h) |
| **Lot** (somme, moins 20 min par ticket fusionné) | **2 h** |

Confiance : faible. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

