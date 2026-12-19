# L09: Styles défensif et offensif

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** styles Défensif et Offensif.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L09` ») :

- **`v2-realisme/13c`** (P1, 2 h 05 ; change le jeu, série avant/après à part) : Style Défensif. Fichier : `.scratch/v2-realisme/issues/13c-style-defensif.md`.
  - What to build : La consigne défensive abaisse la hauteur du bloc, réduit les joueurs projetés (02g) et renforce la défense préventive (09g) ; contrepartie : moins de tirs.
- **`v2-realisme/13d`** (P1, 2 h ; change le jeu, série avant/après à part) : Style Offensif. Fichier : `.scratch/v2-realisme/issues/13d-style-offensif.md`.
  - What to build : La consigne offensive augmente le nombre maximal d'appels simultanés (02g) et la projection des latéraux (02d), réduit la défense préventive au minimum validé ; contrepartie : exposition en transition.

**Couverture des styles (audit de la feuille de route du 18/12/2026, lot 4, DEC-147)** : le bloc bas est couvert par `L09` (styles défensif et offensif : le style Défensif abaisse la hauteur du bloc, `13c`) ; l'absent est le style Pressing, déclaré dans `v2engine/consignes.py` mais sans effet visible (`STYLE_LEVERS` vide, dette D-37), rendu visible par `L174` (conditionnel, DEC-140).

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L01`, `L06`, `L07` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L12`, `L13`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/13c` | 2 h 05 |
| `v2-realisme/13d` | 2 h |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 45** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

