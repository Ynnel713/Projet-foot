# L36: Gardien : contre-pied et tir masqué

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** anticiper le côté, être pris à contre-pied ; voir partir le ballon en retard.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L36` ») :

- **`v2-realisme/03l`** (P1, 2 h ; change le jeu, série avant/après à part) : Gardien : anticiper le côté, être pris à contre-pied, rester figé sur un tir imparable. Fichier : `.scratch/v2-realisme/issues/03l-gardien-reaction-au-tir-et-contre-pied.md`.
  - What to build : Au départ du tir, le gardien peut anticiper un côté en lisant le tireur (orientation du corps 07a, pied, angle) : bonne lecture, portée vers ce côté plus grande ; mauvaise lecture, portée du côté opposé réduite (contre-pied). La tendance à partir tôt vient d'Eccentricity (tendance, jamais une qualité) et la justesse de la lecture d'Anticipation. Le gardien décide sur ce qu'il perçoit au départ du tir, jamais sur le point d'arrivée : il reste figé quand le ballon arrive avant la fin de sa réaction, quand il est pris à contre-pied ou masqué ; sinon il plonge vers le côté lu, même en vain. Sa réaction est tracée (plongeon, pas, figé, contre-pied) pour que l'écran la montre (`v2-mise-en-scene/05`) ; l'issue du tir reste celle de la portée.
- **`v2-realisme/05k`** (P1, 2 h 15 ; change le jeu, série avant/après à part) : Tir masqué : le gardien voit partir le ballon en retard. Fichier : `.scratch/v2-realisme/issues/05k-tir-masque.md`.
  - What to build : Un tir est masqué quand un joueur (coéquipier ou adversaire du gardien) se trouve près de la ligne ballon-gardien au départ du tir et assez près du gardien pour couvrir le ballon à ses yeux. Le gardien voit alors le ballon plus tard : son temps de réaction part de l'instant où le ballon sort du masque (ou d'un retard fixe à proposer). Même loi pour l'évaluation du tir par le tireur (chance de but) et pour la résolution (principe du 18g). Tracé (tir masqué ou non, retard).

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L25`, `L29`, `L34` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L80`, `L82`, `L84`, `E06` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/03l` | 2 h |
| `v2-realisme/05k` | 2 h 15 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 55** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

