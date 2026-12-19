# L88: Remplacements tactiques et blessures sans contact

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** selon score, style, cartons ; sans contact et crampes.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L88` ») :

- **`v2-coach-et-gestion-de-match/05b`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Remplacements tactiques selon le score, le style, les cartons et les blessures. Fichier : `.scratch/v2-coach-et-gestion-de-match/issues/05b-remplacements-tactiques.md`.
  - What to build : le coach choisit **qui** entre selon l'état réel du match, sur la mécanique du 05a : - **Score et style** (dosage du ticket 02) : menée → entrée d'un profil offensif à la place d'un défensif ou d'un récupérateur ; qui mène et protège → entrée d'un défenseur ou d'un milieu défensif, éventuellement passage à 5 derrière (changement de dispositif sans téléportation) ; Offensif qui mène → poste pour poste. - **Cartons et blessures** : réorganisation après une expulsion (`v2-attributs-restants/09a`), remplacement forcé après une blessure (`09b`) ; aucun joueur expulsé n'est remplacé.
- **`v2-realisme/20g`** (P2, 2 h ; change le jeu, série avant/après à part) : Blessures sans contact, coups et crampes selon la charge. Fichier : `.scratch/v2-realisme/issues/20g-blessures-sans-contact-et-crampes.md`.
  - What to build : Risque de blessure musculaire sans contact à chaque sprint, qui croît avec la charge (12f) et la réserve basse sans jamais être nul pour un joueur frais. Après un contact, un « coup » réduit la capacité (vitesse maximale, gestes par la façade) pour un temps ou jusqu'à la sortie. Crampes rares en fin de match, selon la réserve. Le blessé ralentit, ne sprinte plus et sort au prochain arrêt (09b, `v2-coach-et-gestion-de-match/05a`). Fréquences sourcées (études d'incidence en football professionnel) ou « non trouvé ».

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L78`, `L82`, `L86`, `L87` (dépendances des tickets fusionnés, ramenées aux lots ; `L79` retiré le 17/12/2026, DEC-098 ; `L82` : la phase « Après la calibration » attend la fin de la calibration).

**Bloque :** `L90`.

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-coach-et-gestion-de-match/05b` | non estimé (compté 2 h) |
| `v2-realisme/20g` | 2 h |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 40** |

Confiance : faible. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

