# L16: Solde de la liste de transition, partie 1

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** AC/08 (6 h 30) découpé en deux moitiés au lancement ; première moitié.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L16` ») :

- **`v2-attributs-contextes/08`** (P2, 6 h 30 ; change le jeu, série avant/après à part) : Solde de la liste de transition : deux contextes pour chaque attribut encore cloisonné. Fichier : `.scratch/v2-attributs-contextes/issues/08-solde-de-la-liste-de-transition.md`.
  - What to build : faire entrer dans au moins deux contextes du registre chaque attribut que la liste de transition rattache à ce ticket, et l'en retirer : Pace, Acceleration, Stamina, Agility, Strength, Aggression, Tackling, Marking, Teamwork, Off the Ball, Composure, Passing, Dribbling, First Touch ; Vision pour son second contexte (le premier, « lecture du pressing », vient du ticket `v2-collectif/15b1` ; Anticipation a reçu le sien, « choix défensif », au ticket 04a) ; Work Rate pour son second contexte, sans effet sur les buts (le premier, « repli après la perte », vient du ticket 03 réduit ; décision du propriétaire du 17/11/2026, ticket `03m`). Pour chacun : choisir les situations de jeu (en priorité celles déjà prévues par les tickets que le ticket 07 met aux normes, pour ne pas les compter deux fois), proposer contextes et poids au propriétaire, migrer ou brancher, mesurer.

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L14` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** retiré (17/12/2026) — décision du propriétaire du 17/12/2026, remplacé par CAL-01 / VIS-01 / SCE-01 / ATT-01 (aucun instrument : lot vague, sans hypothèse actionnable ; DEC-098) ; statut précédent : à faire ; **reporté après la calibration** — décision du propriétaire du 17/12/2026 (DEC-082)

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-attributs-contextes/08` | 6 h 30 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **6 h 30** |

Confiance : faible. Lot au-delà de 4 h (seuil de `CLAUDE.md`) : découpage à examiner au lancement, et obligatoire si le diff de code moteur dépasse 400 lignes. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

