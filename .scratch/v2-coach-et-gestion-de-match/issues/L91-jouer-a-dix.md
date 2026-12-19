# L91: Jouer à dix

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** resserrer, protéger l'axe.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L91` ») :

- **`v2-coach-et-gestion-de-match/08`** (priorité non renseignée, 2 h 05 ; change le jeu, série avant/après à part) : Jouer à dix : resserrer, protéger l'axe, couvrir avant d'attaquer. Fichier : `.scratch/v2-coach-et-gestion-de-match/issues/08-jouer-a-dix.md`.
  - What to build : dès que l'équipe a un joueur de champ de moins que l'adversaire (expulsion, ou blessure sans remplaçant disponible : `v2-attributs-restants/09b`), la structure de consignes d'équipe (`v2-realisme/13a`) reçoit un décalage « infériorité numérique », par les leviers existants seulement : 1. **Resserrer** : bloc moins large et lignes plus proches (leviers de `v2-realisme/13c` et `10m2`), sans changer la formule du bloc. 2. **Moins attaquer** : moins de joueurs projetés et moins d'appelants (`CALLER_CAP`, `02g`), pressing déclenché moins haut (`13b`). 3. **Protéger l'axe** : la couverture de l'axe passe avant le couloir dans l'attribution des rôles défensifs (`v2-collectif/07`). 4. **Rôles de couverture prioritaires** : quand la formation perd un joueur, les rôles de couverture (`13h` : au moins un par côté) sont pourvus en premier, avant les rôles de projection. Le poste du joueur expulsé […]

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L01`, `L07`, `L78`, `L82`, `L86`, `L87` (dépendances des tickets fusionnés, ramenées aux lots ; `L82` : la phase « Après la calibration » attend la fin de la calibration).

**Bloque :** aucun lot.

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-coach-et-gestion-de-match/08` | 2 h 05 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **2 h 05** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)
- [ ] **Critère de clôture (dette D-40, `docs/DETTES.md` ; audit du 18/12/2026, DEC-143 et DEC-146)** : contrôle CAL-01 buts/tirs fait et lu (même définition et même bascule qu'à `L124`) ; D-40 close (dans la bande) ou lot correctif créé et placé immédiatement après `L91` dans « Après la calibration » (hors bande, règle 2 du `L136`). La réouverture de la phase 5 demande une décision écrite et datée du propriétaire (règle 3).

## Comments

