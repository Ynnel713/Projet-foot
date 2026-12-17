# L87: Mécanique du remplacement et blessures

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** remplacement en V2 ; blessures sur contact (remplacement forcé).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L87` ») :

- **`v2-coach-et-gestion-de-match/05a`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Mécanique du remplacement en V2. Fichier : `.scratch/v2-coach-et-gestion-de-match/issues/05a-mecanique-du-remplacement.md`.
  - What to build : un banc et jusqu'à 5 remplacements en 3 fenêtres (la mi-temps ne compte pas comme fenêtre). Dans ce ticket, le coach remplace **poste pour poste**, sur la fatigue : le joueur le plus épuisé à son poste (réserve d'énergie de `v2-collectif/12`) sort en priorité. - **Exécution physique** : le changement n'a lieu que sur un arrêt de jeu (ballon sorti, faute, but) ou à la mi-temps (ticket 07) ; le sortant quitte le terrain, l'entrant entre par la ligne médiane puis rejoint sa position, sans téléportation. Un entrant hors de son poste naturel subit la pénalité du ticket `v2-attributs-restants/04b`. - **Trace** : minute, sortant, entrant ; le remplacement nourrit le temps additionnel (ticket 03) ; affiché à l'écran.
- **`v2-attributs-restants/09b`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Blessures. Fichier : `.scratch/v2-attributs-restants/issues/09b-blessures.md`.
  - What to build : une blessure rare sur un contact, plus probable pour un joueur qui va au contact dangereux (**Bravery**) et sur un tacle dur ; arrêt de jeu, soins, puis remplacement forcé (`v2-coach-et-gestion-de-match/05a`). La blessure ne change pas la réussite de l'action en cours.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L64`, `L71`, `L82`, `L83`, `L86` (dépendances des tickets fusionnés, ramenées aux lots ; `L79` retiré le 17/12/2026, DEC-098 ; `L82` : la phase « Après la calibration » attend la fin de la calibration).

**Bloque :** `L88`, `L90`, `L91`.

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-coach-et-gestion-de-match/05a` | non estimé (compté 2 h) |
| `v2-attributs-restants/09b` | non estimé (compté 2 h) |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 40** |

Confiance : faible. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

