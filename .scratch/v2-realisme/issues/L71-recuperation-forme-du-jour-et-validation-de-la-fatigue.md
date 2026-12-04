# L71: Récupération, forme du jour et validation de la fatigue

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** récupération aux arrêts et à la mi-temps ; forme du jour ; validation (mesure).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L71` ») :

- **`v2-realisme/20c`** (P1, 1 h 30 ; change le jeu, série avant/après à part) : Récupération pendant les arrêts de jeu et à la mi-temps. Fichier : `.scratch/v2-realisme/issues/20c-recuperation-arrets-et-mi-temps.md`.
  - What to build : Recharge de la réserve pendant le ballon mort, selon la durée réelle de l'arrêt (blessure, VAR, remplacement, célébration, remise en jeu), et pendant la mi-temps (part proposée, sourcée ou « non trouvé »). La recharge plafonne sous un niveau qui baisse avec l'effort cumulé : la fatigue accumulée ne s'efface pas.
- **`v2-realisme/20f`** (P1, 1 h 45 ; change le jeu, série avant/après à part) : Forme du jour : un bon joueur peut passer à côté de son match. Fichier : `.scratch/v2-realisme/issues/20f-forme-du-jour.md`.
  - What to build : Au coup d'envoi, chaque joueur tire une forme du jour (petite, centrée sur zéro, flux nommé « forme »), appliquée par la façade (19a) aux gestes techniques et aux décisions, jamais à la vitesse. Même amplitude pour tous (la base n'a pas d'attribut de régularité) ; tracée. Aucune forme ne rend un geste impossible ni garanti (garde 19c).
- **`v2-realisme/20d`** (P1, 1 h 30 ; sans effet sur le jeu (mesure, outil ou structure)) : Validation de la fatigue et des remplacements : profils comparés. Fichier : `.scratch/v2-realisme/issues/20d-validation-fatigue-et-remplacements.md`.
  - What to build : Rapport et tests A/B, sans réglage : (1) même joueur frais et très fatigué ; (2) deux niveaux, même fraîcheur ; (3) titulaire fatigué à la 75e contre joueur frais moins bien noté placé en scène (fabrique 01f), sans attendre la mécanique du remplacement (`v2-coach-et-gestion-de-match/05a`, qui reprendra la mesure en match) : duel de vitesse, course en profondeur, geste technique ; (4) même Stamina, joueur très sollicité contre joueur économe ; (5) équipe qui presse contre bloc bas, si 13b est livré. Physique, technique et décisions séparées. Chaînes d'événements (19b) d'au moins un but « fatigue défensive → retard → appel → occasion ».

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L70` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L80`, `L87` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/20c` | 1 h 30 |
| `v2-realisme/20f` | 1 h 45 |
| `v2-realisme/20d` | 1 h 30 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **4 h 05** |

Confiance : moyenne. Lot au-delà de 4 h (seuil de `CLAUDE.md`) : découpage à examiner au lancement, et obligatoire si le diff de code moteur dépasse 400 lignes. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

