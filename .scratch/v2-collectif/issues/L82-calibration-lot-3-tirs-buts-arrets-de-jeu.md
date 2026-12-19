# L82: Calibration, lot 3 : tirs, buts, arrêts de jeu

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** inchangé.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L82` ») :

- **`v2-collectif/22c`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Calibration, lot 3 : tirs, buts et arrêts de jeu. Fichier : `.scratch/v2-collectif/issues/22c-calibration-tirs-buts-arrets-de-jeu.md`.
  - What to build : régler les constantes de tir, d'issue et d'arrêts de jeu sur le moteur calé par 22a et 22b. Chaque levier est proposé avant d'être appliqué. Clôt aussi le ticket 18 (critères de mesure en match reportés) et les critères reportés des tickets `v2-cerveau-joueurs/01` et `03`.

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L33`, `L36`, `L81` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L83`, `L84`, `L85`, `L86`, `L87`, `L88`, `L89`, `L90`, `L91`, `E09` (`L92` retiré le 17/12/2026, DEC-098).

**Status:** à faire ; **clôture conditionnée à VIS-07** (porte dure, décision du propriétaire du 17/12/2026, DEC-110) : deux matchs complets du moteur calibré regardés et grille signée par le propriétaire avant de déclarer la calibration verte ; un volume encore hors bande lit l'annexe des leviers de `docs/CAL_01_PROTOCOLE.md` (section 7, DEC-109).

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-collectif/22c` | non estimé (compté 2 h) |
| **Lot** (somme, moins 20 min par ticket fusionné) | **2 h** |

Confiance : faible. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

