# L84: Finitions et lob du gardien

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** placée, puissante, enroulée ; piqué. Depuis le 09/12/2026 : le lob par-dessus le gardien est porté par le `L100d`, le dribble du gardien et l'intervention dans les pieds par le `L100a1` (voir Comments).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L84` ») :

- **`v2-attributs-restants/10a`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Finitions : placée, puissante, enroulée, première intention. Fichier : `.scratch/v2-attributs-restants/issues/10a-finitions-du-tireur.md`.
  - What to build : le tireur choisit **comment** finir selon la situation (distance, angle, gardien avancé ou sur sa ligne, pression, ballon reçu en mouvement ou arrêté) : frappe placée ou puissante (précision contre temps de réaction du gardien), enroulée (Technique), première intention ou volée (Technique), côté ouvert ou côté fermé selon la position du gardien (et le pied fort quand 04a est livré). Decisions choisit, Flair ajoute les options risquées, les gestes préférés biaisent seulement la fréquence.
- **`v2-attributs-restants/10b`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Lob et dribble du gardien. Fichier : `.scratch/v2-attributs-restants/issues/10b-lob-et-dribble-du-gardien.md`.
  - What to build : deux finitions de plus, ouvertes quand le gardien sort (Rushing Out, ticket 03b) : le **lob** (par-dessus le gardien avancé) et le **dribble du gardien**, résolu par Dribbling contre One on Ones dans le duel un contre un du ticket 07a (pas de second duel en double). Gestes « Likes To Lob Keeper » et « Likes To Round Keeper » en penchants.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L35`, `L36`, `L65`, `L72`, `L82`, `L83`, `L100` (dépendances des tickets fusionnés, ramenées aux lots ; `L82` : la phase « Après la calibration » attend la fin de la calibration).

**Bloque :** aucun lot.

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-attributs-restants/10a` | non estimé (compté 2 h) |
| `v2-attributs-restants/10b` | non estimé (compté 2 h) |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 40** |

Confiance : faible. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

### Visionnage du propriétaire (09/12/2026)

L'intervention du gardien dans les pieds du porteur et le dribble du gardien (points 1 à 3 du complément du `10b`) sont avancés au `L100` (avant la calibration, jugés rédhibitoires). Restent ici : le lob, le piqué et les finitions placée, puissante, enroulée.

### Découpage du `L100` (09/12/2026)

Réserve A1 de l'expert à la clôture `projet/decoupage-L100` (lob prévu à la fois ici et au `L100d`), acceptée par le propriétaire : « Oui, et retirer le lob du L84 ». **Le lob par-dessus le gardien quitte ce lot pour le `L100d`** (avec le penchant « Likes To Lob Keeper ») ; le dribble du gardien et l'intervention dans les pieds sont au `L100a1` (avec « Likes To Round Keeper »). **Restent ici : le piqué et les finitions placée, puissante, enroulée.** Le point 10 du `10b` ci-dessus (lob, dribble du gardien) est donc entièrement reporté ailleurs.

### Modèle de frappe (27/12/2026, DEC-309)

Lot rattaché au chantier `v2-modele-de-frappe` (`.scratch/v2-modele-de-frappe/spec.md`), phase 4, après son ticket `01`, décision du propriétaire : « Oui, crée le chantier modèle de frappe en phase 4 ». Lot avancé : sa dépendance au `L82` est levée ; le lob reste au `L100d`.
