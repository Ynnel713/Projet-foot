# L68: Faute tactique, obstruction et sévérité de l'arbitre

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** casser une transition ; contact léger toléré ; arbitre du jour.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L68` ») :

- **`v2-realisme/21c6`** (P1, 1 h 50 ; change le jeu, série avant/après à part) : Faute tactique pour casser une transition. Fichier : `.scratch/v2-realisme/issues/21c6-faute-tactique.md`.
  - What to build : Sur une transition adverse dangereuse (danger du 28c), le joueur le plus proche du porteur peut choisir la faute (Decisions) ; jaune selon la gravité du 21b. Presque jamais dans sa surface (prudence du 21c1). Fréquence par Aggression inchangée.
- **`v2-realisme/21c8`** (P2, 1 h 50 ; change le jeu, série avant/après à part) : Obstruction et contact léger toléré. Fichier : `.scratch/v2-realisme/issues/21c8-obstruction-et-contact-leger.md`.
  - What to build : - **Obstruction** : un défenseur sur la trajectoire d'un appel ou d'un adversaire qui va au ballon peut lui couper la route sans jouer le ballon (sa cible devient le point de passage de l'adversaire) ; l'adversaire perd de l'élan (contact du `11a`, `11b`). Le volet aérien reste au `21c7`. - **Contact léger toléré** : un maintien (`21c4`) ou une obstruction a une intensité ; seule une part, croissante avec la durée et l'effet sur l'adversaire (élan cassé, duel perdu), devient une faute ; le reste est un contact toléré, tracé. Ce que l'arbitre voit relève du `21a` (inaperçu) ; la gravité, et l'occasion manifeste annulée par le dernier défenseur, du `21b` ; la répétition, du `v2-attributs-restants/09a`. - Fréquence selon la situation (défenseur en retard ou battu), pas selon une note ; prudence de surface du `21c1`.
- **`v2-realisme/21j`** (P2, 1 h 20 ; change le jeu, série avant/après à part) : Sévérité de l'arbitre du jour. Fichier : `.scratch/v2-realisme/issues/21j-severite-de-l-arbitre-du-jour.md`.
  - What to build : au coup d'envoi, l'arbitre du match reçoit une sévérité tirée dans une distribution validée (sans nom ni réputation : aucun arbitre réel). Elle déplace son seuil d'intervention sur un contact (21a, 21b) et son seuil de carton, dans les deux sens. Elle est constante pendant le match. Les joueurs ne la connaissent pas : aucun effet sur leurs décisions dans ce ticket (pas de lecture de l'arbitre, qui serait du faux réalisme sans donnée).

**Changements de comportement du moteur :** 3. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L18`, `L65`, `L66` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/21c6` | 1 h 50 |
| `v2-realisme/21c8` | 1 h 50 |
| `v2-realisme/21j` | 1 h 20 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **4 h 20** |

Confiance : faible. Lot au-delà de 4 h (seuil de `CLAUDE.md`) : découpage à examiner au lancement, et obligatoire si le diff de code moteur dépasse 400 lignes. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

