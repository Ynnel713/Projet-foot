# L08: Style pressing et bloc selon l'énergie

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** style Pressing ; le bloc et le pressing suivent la capacité restante.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L08` ») :

- **`v2-realisme/13b`** (P1, 2 h ; change le jeu, série avant/après à part) : Style Pressing. Fichier : `.scratch/v2-realisme/issues/13b-style-pressing.md`.
  - What to build : La consigne de pressing avance la hauteur du bloc, abaisse le seuil des déclencheurs et allonge le contre-pressing ; contrepartie : intensité plus élevée (réserve d'énergie 12e) et espace dans le dos.
- **`v2-realisme/20e`** (P1, 2 h ; change le jeu, série avant/après à part) : Le bloc et le pressing suivent ce que les joueurs peuvent encore donner. Fichier : `.scratch/v2-realisme/issues/20e-bloc-et-pressing-selon-la-capacite-restante.md`.
  - What to build : Aucun seuil : la ligne et le presseur lisent la capacité restante (vitesse atteignable, réserve) dans les calculs qu'ils font déjà (temps d'arrivée du presseur, couverture de la profondeur). Le bloc recule et le pressing se raréfie quand les joueurs n'arrivent plus à temps. Le style Pressing (13b) peut demander de maintenir l'intensité : l'équipe s'use plus vite (12e) et ouvre des espaces en fin de match.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L01`, `L07` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L12`, `L13`, `L80`, `L81` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** découpé (09/12/2026, décision du propriétaire « Oui, lance le L08a ») en `L08a` (énergie : vitesse atteignable dans le temps d'arrivée et la ligne, ex-`20e`), `L08b` (style Pressing sur les comparaisons existantes, test anti-buff), `L08c` (sortie du contre-pressing par condition), `L08d` (suiveurs par décision individuelle). Cadrage du propriétaire : le style pèse sur les décisions des joueurs, jamais sur des valeurs cibles ; chaque attribut dans sa dimension. Diagnostic : le temps d'arrivée du presseur ignorait l'énergie (`defense.arrival_time_s`), d'où le `L08a` en premier ; il n'existe pas de fonction d'utilité du pressing à repondérer, d'où le découpage (≈ 8 h 30 au total).

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/13b` | 2 h |
| `v2-realisme/20e` | 2 h |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 40** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

