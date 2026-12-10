# L70: Fatigue : exécution et lucidité

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** la fatigue dégrade le geste et la décision.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L70` ») :

- **`v2-realisme/20a`** (P1, 2 h ; change le jeu, série avant/après à part) : La fatigue dégrade l'exécution technique. Fichier : `.scratch/v2-realisme/issues/20a-fatigue-et-execution-technique.md`.
  - What to build : Par la façade (19a), la réserve d'énergie (12e) baisse la note **exprimée** des gestes techniques, d'autant plus que le geste demande de la puissance ou de l'équilibre (frappe de loin, centre long, passe longue, tacle) et peu pour un geste simple (passe courte, contrôle facile). L'effet élargit la dispersion de l'exécution (écart d'angle du 35b, erreur de dosage) au lieu de plafonner la réussite : la frappe exceptionnelle reste possible, la frappe ratée devient plus fréquente. Stamina n'agit pas ici (elle règle la réserve, 12e).
- **`v2-realisme/20b`** (P1, 2 h ; change le jeu, série avant/après à part) : La fatigue dégrade la lucidité : décisions et réaction. Fichier : `.scratch/v2-realisme/issues/20b-fatigue-et-lucidite.md`.
  - What to build : Quand la réserve baisse, le délai de réaction s'allonge et l'erreur de perception du meilleur choix grandit, selon une pente continue, sans seuil. Concentration amortit cet effet (règle R3 de la carte : un modulateur n'agit que dans sa condition, ici la fatigue). Effet sur l'erreur et le délai, jamais sur l'option envisagée.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L38` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L71`, `L73`, `L80`, `L90` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/20a` | 2 h |
| `v2-realisme/20b` | 2 h |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 40** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Bascule du `L105` relue (`L70` n'en est plus prérequis, décision du 10/12/2026, `L115`) : dispersion du délai de bascule par tranche de 15 min, avant/après `20b` ; la fatigue n'entre que par `anticipation.reaction_delay_s`
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

