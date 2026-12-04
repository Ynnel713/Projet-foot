# E06: Gestes visibles et réactions des joueurs

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** chute, tacle glissé, plongeon ; protestations, fair-play.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `E06` ») :

- **`v2-mise-en-scene/05`** (P3, 2 h ; sans effet sur le jeu (mesure, outil ou structure)) : Gestes visibles à l'écran : chute, tacle glissé, plongeon, filet. Fichier : `.scratch/v2-mise-en-scene/issues/05-gestes-visibles-a-l-ecran.md`.
  - What to build : Postures tirées des seuls événements de la trace (19b) : tacle glissé et joueur au sol (04j, 12c), réaction du gardien tracée au 03l (plongeon vers le point d'arrêt, contre-pied, gardien figé qui regarde passer le ballon), joueur à terre après une faute, filet qui se creuse au point d'entrée du ballon, d'autant plus que le ballon va vite. Aucune posture sans l'événement correspondant.
- **`v2-mise-en-scene/06`** (P3, 2 h ; sans effet sur le jeu (mesure, outil ou structure)) : Réactions des joueurs : protestations, frustration, fair-play. Fichier : `.scratch/v2-mise-en-scene/issues/06-reactions-des-joueurs.md`.
  - What to build : Après un but, une occasion manquée, une erreur ou une décision arbitrale : protestations autour de l'arbitre (21a), mains sur la tête, applaudissements, joueur qui aide un adversaire à se relever, capitaine qui rassemble. Déclenchées par la chaîne d'événements (19b), choisies par la situation, jamais par un tirage libre ; aucun effet sur le jeu (la contestation sanctionnée reste au `v2-attributs-restants/09a`, « Argues With Officials »).

**Changements de comportement du moteur :** 0. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L19`, `L36`, `L65`, `E05` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** aucun lot.

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-mise-en-scene/05` | 2 h |
| `v2-mise-en-scene/06` | 2 h |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 40** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

