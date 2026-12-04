# L14: Attributs en contexte : normes et Flair

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** mise aux normes documentaire ; Flair, goût du risque du porteur.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L14` ») :

- **`v2-attributs-contextes/07`** (P2, 1 h 30 ; sans effet sur le jeu (mesure, outil ou structure)) : Mise aux normes des tickets à venir : contexte et poids dans chaque ligne « Attributs ». Fichier : `.scratch/v2-attributs-contextes/issues/07-mise-aux-normes-des-tickets-a-venir.md`.
  - What to build : reprendre la ligne « Attributs » des tickets ouverts pour y indiquer le contexte et les poids proposés (à valider à l'ouverture de chaque ticket), selon l'audit du 17/11/2026 : - défense, `v2-realisme/10a` à `10j` (aujourd'hui « aucun » sur neuf tickets) : Positioning, Anticipation, Marking, Concentration, Decisions, Teamwork ; - occupation et styles, `v2-realisme/09a` à `09f`, `13a` à `13i` : Work Rate (attaquant qui reste haut), Teamwork (adhésion à la consigne), Flair (dézoner) ; - jeu aérien, `v2-realisme/15b` à `15d` : Jumping Reach dans tout le jeu aérien (duel, tête offensive, dégagement, contre), Anticipation (moment du saut), Bravery ; - sans ballon, `v2-realisme/25c` à `25e` : Work Rate (volume des courses de soutien), Decisions (moment) ; - dribbles et duels, `v2-realisme/04e` à `04j` : Balance, Agility, Acceleration (porteur), Anticipation, Positioning (défenseur), Flair […]
- **`v2-attributs-contextes/05`** (P2, 1 h 55 ; change le jeu, série avant/après à part) : Flair : goût du risque dans la décision du porteur. Fichier : `.scratch/v2-attributs-contextes/issues/05-flair-gout-du-risque.md`.
  - What to build : contexte « goût du risque » : Flair majore la valeur perçue des options risquées à fort gain (passe clé, dribble tenté face à un adversaire, frappe lointaine) dans la perception du porteur, sans toucher la valeur factuelle ni l'erreur de perception de Decisions (temps du cerveau distincts, ADR 0001). À articuler avec `v2-collectif/19` (profils et tendances) et `v2-realisme/25f` (dézonage).

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L16`, `L76`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-attributs-contextes/07` | 1 h 30 |
| `v2-attributs-contextes/05` | 1 h 55 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 05** |

Confiance : élevée. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

