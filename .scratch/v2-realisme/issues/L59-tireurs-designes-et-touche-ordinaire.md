# L59: Tireurs désignés et touche ordinaire

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** table des tireurs (sans effet seul) ; appels, marquage et remise rapide.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L59` ») :

- **`v2-realisme/16j`** (P2, 1 h 30 ; sans effet sur le jeu (mesure, outil ou structure)) : Tireurs désignés : une table par équipe pour penalty, corner, coup franc et touche longue. Fichier : `.scratch/v2-realisme/issues/16j-tireurs-designes.md`.
  - What to build : Au coup d'envoi, chaque équipe désigne ses tireurs par type (penalty, corner à gauche, corner à droite, coup franc direct, coup franc centré, touche longue), selon l'attribut du geste, le pied si `v2-attributs-restants/04a` est livré (ballon rentrant ou sortant), et le geste préféré « Demands to Take Penalties » ; mise à jour après un remplacement, une expulsion ou une blessure (le suivant de la liste). Le preneur d'une remise en jeu est le tireur désigné s'il est sur le terrain, sinon le plus proche comme aujourd'hui. Tracé.
- **`v2-realisme/16k`** (P2, 1 h 45 ; change le jeu, série avant/après à part) : Touche ordinaire : appels, marquage et remise rapide. Fichier : `.scratch/v2-realisme/issues/16k-touche-ordinaire-et-remise-rapide.md`.
  - What to build : Sur une touche, deux ou trois coéquipiers proches viennent proposer (un court, un dans la profondeur), les adversaires proches les marquent ; l'appel suit la logique des appels existants (02g, Off the Ball). Remise rapide : si la défense adverse n'est pas replacée (joueurs en retard sur leur place), le lanceur ou le preneur d'un coup franc peut jouer avant la fin du temps mort (choix du porteur, Decisions). Pas de hors-jeu sur une touche (déjà juste).

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L61`, `L62`, `L64`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/16j` | 1 h 30 |
| `v2-realisme/16k` | 1 h 45 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **2 h 55** |

Confiance : élevée. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

