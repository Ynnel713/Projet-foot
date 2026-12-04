# L44: Pressing et solutions de passe ; contacts entre coéquipiers

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** effet du pressing sur les solutions (mesure puis réglage) ; contacts restants entre coéquipiers (diagnostic d'abord).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L44` ») :

- **`v2-collectif/27`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Effet du pressing sur les solutions de passe. Fichier : `.scratch/v2-collectif/issues/27-pressing-et-solutions-de-passe.md`.
  - What to build : comprendre puis corriger pourquoi le pressing coordonné du ticket 08 laisse au porteur un peu plus de solutions de passe faciles (≥ 80 % de réussite, ≤ 40 m) au lieu d'en fermer. Le bloc doit rester compact pendant le pressing, de façon que suiveurs et presseur ne libèrent pas d'autres receveurs.
- **`v2-realisme/11m`** (P1, 2 h 10 ; sans effet sur le jeu (mesure, outil ou structure)) : Contacts restants entre coéquipiers : près de la cible et cibles mobiles. Fichier : `.scratch/v2-realisme/issues/11m-contacts-restants-entre-coequipiers.md`.
  - What to build : À cadrer avant le code, sur un diagnostic plus fin des 106,5 contacts (vitesse et phase de course de chacun, évitement actif ou non, qui percute qui). Pistes du 11f non tranchées : (a) freinage au-delà de 50 % (jusqu'à l'arrêt) quand la cible elle-même est dans le couloir du coéquipier ; (c) horizon plus long à haute vitesse ; et coupure de l'horizon au temps d'arrivée à la cible (réserve A2 du 11f). Chaque piste à proposer au propriétaire avec ses constantes.

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-collectif/27` | non estimé (compté 2 h) |
| `v2-realisme/11m` | 2 h 10 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 50** |

Confiance : faible. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

