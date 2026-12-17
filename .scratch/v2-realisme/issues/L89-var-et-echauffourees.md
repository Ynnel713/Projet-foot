# L89: VAR et échauffourées

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** VAR buts, penalties, rouge et identité ; échauffourées.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L89` ») :

- **`v2-realisme/21g`** (P2, 2 h 10 ; change le jeu, série avant/après à part) : VAR : buts et penalties. Fichier : `.scratch/v2-realisme/issues/21g-var-buts-et-penalties.md`.
  - What to build : Après chaque but, et chaque penalty sifflé ou non, la VAR remonte la phase d'attaque (chaîne 19b) : hors-jeu, faute, main de l'attaquant, ballon sorti. Elle n'intervient que si le fait réel diffère de la décision : directement pour un fait objectif (hors-jeu), après consultation de l'écran pour un fait d'appréciation (seuil « clair et évident » à proposer). Séquence tracée : vérification silencieuse, interruption, consultation, décision, reprise ; temps perdu compté dans le temps additionnel ; événements lisibles par l'écran.
- **`v2-realisme/21h`** (P2, 1 h 30 ; change le jeu, série avant/après à part) : VAR : rouge direct et erreur d'identité. Fichier : `.scratch/v2-realisme/issues/21h-var-rouge-direct-et-identite.md`.
  - What to build : La VAR examine un rouge direct non sifflé ou sifflé à tort (gravité 21b), jamais un second jaune ; elle corrige une erreur d'identité. Même séquence tracée que 21g.
- **`v2-attributs-restants/09c`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Échauffourées. Fichier : `.scratch/v2-attributs-restants/issues/09c-echauffourees.md`.
  - What to build : après un tacle dur ou une faute, une échauffourée peut se déclencher : probabilité croissante avec l'Aggression des joueurs en présence, avec « Winds Up Opponents » de celui qui provoque (environ 1 % des joueurs, effet rare), avec l'enjeu du score et la minute. Conséquences : arrêt de jeu (ballon mort du ticket `v2-collectif/29`), attroupement visible (intentions de joueurs affichées par le rendu), carton éventuel (09a).

**Changements de comportement du moteur :** 3. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L65`, `L69`, `L82`, `L86` (dépendances des tickets fusionnés, ramenées aux lots ; `L79` retiré le 17/12/2026, DEC-098 ; `L82` : la phase « Après la calibration » attend la fin de la calibration).

**Bloque :** `E01`.

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/21g` | 2 h 10 |
| `v2-realisme/21h` | 1 h 30 |
| `v2-attributs-restants/09c` | non estimé (compté 2 h) |
| **Lot** (somme, moins 20 min par ticket fusionné) | **5 h** |

Confiance : faible. Lot au-delà de 4 h (seuil de `CLAUDE.md`) : découpage à examiner au lancement, et obligatoire si le diff de code moteur dépasse 400 lignes. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

