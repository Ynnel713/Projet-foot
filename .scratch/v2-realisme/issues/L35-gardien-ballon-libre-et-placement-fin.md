# L35: Gardien : ballon libre et placement fin

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** course au point d'interception ; placement avant la frappe.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L35` ») :

- **`v2-realisme/03m`** (P1, 1 h 40 ; change le jeu, série avant/après à part) : Gardien : course au ballon libre jugée sur le point d'interception de l'adversaire. Fichier : `.scratch/v2-realisme/issues/03m-gardien-course-sur-le-point-d-interception-adverse.md`.
  - What to build : dans `gardien.race`, le temps de l'adversaire est pris à son propre point d'interception (`loose_ball_target` pour lui), et le gardien ne sort que s'il arrive avant l'adversaire à l'endroit où celui-ci toucherait le ballon (ou que ce point est derrière le sien sur la trajectoire). Mesurer : part des sorties disputées gagnées, buts encaissés après une sortie, sorties par match.
- **`v2-realisme/03n`** (P2, 2 h 15 ; change le jeu, série avant/après à part) : Gardien : placement fin avant la frappe. Fichier : `.scratch/v2-realisme/issues/03n-gardien-placement-fin.md`.
  - What to build : - **Angle fermé** : sur un tir depuis un côté, le gardien se décale légèrement vers le premier poteau (ne jamais se faire battre au premier poteau), sans ouvrir grand le second. - **Passe d'approche** : quand une passe part vers un receveur en position de tirer, le gardien se replace déjà vers la bissectrice du point de réception (anticipation), au lieu de suivre seulement le ballon. - **Se poser avant la frappe** : quand un tireur arme (porteur à portée de tir, orienté vers le but), le gardien ralentit pour être sur ses appuis au départ du tir ; sinon il garde son élan (`03f`), ce qui l'expose au contre-pied. - **Justesse selon le gardien (Positioning)** : un gardien bien placé tient la bissectrice et la bonne profondeur ; un gardien moins bon s'en écarte un peu (écart tiré, gardé un instant, jamais absurde), ce qui ouvre un côté ou l'expose au lob (`v2-attributs-restants/10b`). […]

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L80`, `L84` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/03m` | 1 h 40 |
| `v2-realisme/03n` | 2 h 15 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 35** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

