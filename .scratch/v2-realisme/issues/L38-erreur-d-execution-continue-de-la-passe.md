# L38: Erreur d'exécution continue de la passe

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** erreur continue au lieu du tout ou rien (3 h 30).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L38` ») :

- **`v2-realisme/23a`** (P1, 3 h 30 ; change le jeu, série avant/après à part) : Erreur d'exécution continue de la passe. Fichier : `.scratch/v2-realisme/issues/23a-erreur-d-execution-continue-de-la-passe.md`.
  - What to build : Remplacer le tout ou rien par une erreur d'exécution continue, sur le modèle du tir depuis le 35b : la direction et la vitesse de départ sont tirées autour de la passe idéale (écarts gaussiens), avec un écart d'autant plus large que Passing est bas et que le passeur est sous pression (pression et Composure) ; la longueur n'élargit l'écart angulaire que si une difficulté technique propre aux passes longues est justifiée, puisqu'un écart angulaire fixe fait déjà croître l'erreur latérale avec la distance. L'adversaire dans la ligne de passe et le receveur marqué **n'élargissent pas l'écart** : ils agissent par la physique (interception, receveur devancé), et la chance de décision les intègre par l'alignement (réserve A2 de l'expert, 10/11/2026). La passe réussit ou non par la physique : le ballon arrive, ou non, dans la portée du receveur avant un adversaire. L'anticipation de la course […]

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L39`, `L40`, `L70`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** découpé en `L38a` (loi d'écart continue, exécution et chance évaluée) et `L38b` (remesure des tables et calibration), 06/12/2026 ; statut précédent : à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/23a` | 3 h 30 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 30** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

- 06/12/2026, lancement : plan de l'architecte (`simulafoot-architect`) : lot estimé 5 à 6 h (le `05e` a pris 220 min à lui seul ; tables de coupe à remesurer sur le nouveau modèle ; neuf lecteurs, centres, relances du gardien, talonnades, remises en jeu). Découpage recommandé en `L38a` et `L38b`, retenu par délégation du propriétaire (03/12/2026). Choix pris par délégation : difficulté propre au long ballon gardée par un facteur d'écart « en l'air » ; tranche « près du receveur » examinée au `L38b` ; σ à Passing 55 calé sur la part actuelle de passes précises en match.
