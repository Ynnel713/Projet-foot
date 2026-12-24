# L65: Arbitre : ce qu'il voit et gravité de la faute

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** décision sur ce qu'il voit ; gravité selon l'action.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L65` ») :

- **`v2-realisme/21a`** (P1, 2 h 20 ; change le jeu, série avant/après à part) : L'arbitre décide sur ce qu'il voit : fait réel et décision séparés. Fichier : `.scratch/v2-realisme/issues/21a-arbitre-decision-sur-ce-qu-il-voit.md`.
  - What to build : Un arbitre et deux assistants placés sur le terrain (l'arbitre suit l'action en diagonale, les assistants restent à hauteur de l'avant-dernier défenseur). Chaque fait arbitrable (faute, hors-jeu, sortie) devient une décision : vu ou non, jugé juste ou non, selon la distance, l'angle et les joueurs qui masquent la vue. La trace garde le fait réel et la décision ; c'est la décision qui s'applique au jeu, comme dans un vrai match.
- **`v2-realisme/21b`** (P1, 2 h ; change le jeu, série avant/après à part) : Gravité de la faute selon l'action (loi 12). Fichier : `.scratch/v2-realisme/issues/21b-gravite-de-la-faute-selon-l-action.md`.
  - What to build : Gravité déduite de l'action réelle : angle d'approche (11d), vitesse relative, tacle glissé (04j), ballon jouable ou non, contact par derrière. Sanctions disciplinaires de la loi 12 : occasion de but manifeste annulée (danger du 28c, distance au but, défenseurs restants) : rouge hors de la surface, jaune dans la surface s'il y a tentative de jouer le ballon ; attaque prometteuse arrêtée : jaune ; faute tactique : jaune. Aggression garde la fréquence (pas de double comptage).

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L19` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L68`, `L69`, `L80`, `L84`, `L86`, `L89`, `E06` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** soldé en dette (22/12/2026) : `L65a` clos en mesure seule (DEC-227), dettes D-62 à D-65 ; découpé au lancement (22/12/2026, DEC-225, décision du propriétaire : « Oui, lance L65a ») : `L65a` (arbitre qui décide sur ce qu'il voit, ancien `21a`, `.scratch/v2-realisme/issues/L65a-arbitre-ce-qu-il-voit.md`) ; gravité selon l'action (ancien `21b`) en dette D-62, porteur `L86` ; statut précédent : à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/21a` | 2 h 20 |
| `v2-realisme/21b` | 2 h |
| **Lot** (somme, moins 20 min par ticket fusionné) | **4 h** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

