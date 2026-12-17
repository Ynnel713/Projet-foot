# L58: Gardien dans les airs et validation du jeu aérien

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** sorties sur centres, capter ou boxer ; validation (mesure).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L58` ») :

- **`v2-attributs-restants/03a`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Gardien dans les airs : sorties sur centres, capter ou boxer. Fichier : `.scratch/v2-attributs-restants/issues/03a-gardien-dans-les-airs.md`.
  - What to build : sorties sur centres (Command of Area décide, Aerial Reach + Taille règlent la portée, dans la tranche « mains » de `v2-hauteur-ballon/03`), capter ou boxer (Punching, tendance), effet sur le placement des défenseurs (Communication).
- **`v2-realisme/15f`** (P2, 1 h 15 ; sans effet sur le jeu (mesure, outil ou structure)) : Validation du jeu aérien. Fichier : `.scratch/v2-realisme/issues/15f-validation-du-jeu-aerien.md`.
  - What to build : Indicateurs : duels aériens par match et par poste, gagnés selon l'écart de taille et de Jumping Reach, têtes cadrées, seconds ballons. Rapport sur 50 matchs.

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L37`, `L39`, `L55`, `L56`, `L57` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L78`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire ; **reporté après la calibration** — décision du propriétaire du 17/12/2026 (DEC-082)

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-attributs-restants/03a` | non estimé (compté 2 h) |
| `v2-realisme/15f` | 1 h 15 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **2 h 55** |

Confiance : faible. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

