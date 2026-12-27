# L30: Tir de première intention et arrivée du ballon

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** reprise sans contrôle ; difficulté de frappe selon l'arrivée.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L30` ») :

- **`v2-collectif/34a`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Tir de première intention. Fichier : `.scratch/v2-collectif/issues/34a-tir-de-premiere-intention.md`.
  - What to build : Aujourd'hui tout tir part d'un ballon contrôlé (réception de 1,7 à 2,9 s) : il n'existe ni reprise, ni tir sans contrôle. Ce ticket ouvre le **tir sans contrôle** d'un ballon qui arrive au sol, sur le mécanisme de jeu à une touche du ticket 31 : le receveur peut tirer de première quand la qualité de l'occasion (28a) le justifie. Decisions choisit entre tirer de première et contrôler (le contrôle laisse revenir un défenseur, la première intention est plus difficile). Exécution : la chance du 28a, avec une difficulté de première intention amortie par Technique (Finishing ou Long Shots restent l'exécution de base). La difficulté selon l'arrivée du ballon vient au 34b.
- **`v2-collectif/34b`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Difficulté de frappe selon l'arrivée du ballon. Fichier : `.scratch/v2-collectif/issues/34b-difficulte-de-frappe-selon-arrivee-du-ballon.md`.
  - What to build : Sur un tir de première intention (34a), la difficulté dépend de **l'angle entre la direction d'arrivée du ballon et la direction du tir** (ballon de face : facile ; de côté : moyen ; de dos, ballon qui file vers le but : le plus dur) et de **la vitesse du ballon** (un ballon fort est plus dur à cadrer, mais part plus vite). Un ballon arrêté ou contrôlé n'a pas cette difficulté. La difficulté baisse la chance du tir (28a) et augmente le risque de tir non cadré (35b). Technique l'amortit, comme au 34a, sans recouvrir Finishing.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L31`, `L32`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-collectif/34a` | non estimé (compté 2 h) |
| `v2-collectif/34b` | non estimé (compté 2 h) |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 40** |

Confiance : faible. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

### Modèle de frappe (27/12/2026, DEC-309)

Lot rattaché au chantier `v2-modele-de-frappe` (`.scratch/v2-modele-de-frappe/spec.md`), phase 4, après son ticket `01`, décision du propriétaire : « Oui, crée le chantier modèle de frappe en phase 4 ».
