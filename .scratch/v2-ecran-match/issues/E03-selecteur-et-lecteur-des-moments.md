# E03: Sélecteur et lecteur des moments

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** match complet ou temps forts ; lecteur, barre et surimpressions.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `E03` ») :

- **`v2-ecran-match/19`** (priorité non renseignée, non estimé ; sans effet sur le jeu (mesure, outil ou structure)) : 19-selecteur-match-complet-temps-forts. Fichier : `.scratch/v2-ecran-match/issues/19-selecteur-match-complet-temps-forts.md`.
  - What to build : 
- **`v2-mise-en-scene/01f`** (priorité non renseignée, 2 h ; sans effet sur le jeu (mesure, outil ou structure)) : Lecteur : modes, enchaînement des moments, carton de contexte. Fichier : `.scratch/v2-mise-en-scene/issues/01f-lecteur-modes-et-contexte.md`.
  - What to build : 1. **Modes** branchés sur le sélecteur d'EM-19 : Match complet (existant), Buts, Moments clés, Résumé. Modes autres que Match complet grisés tant que le calcul n'est pas fini (01e). 2. **Enchaînement** : le lecteur joue la fenêtre de chaque moment puis saute au suivant ; boutons précédent et suivant ; la vitesse choisie est conservée ; **aucun compteur « moment n sur N »**, et le bouton suivant garde le même aspect jusqu'au dernier moment, qui enchaîne sur la carte de fin (suspense, décision du propriétaire du 26/11/2026 : la durée du mode et le nombre de moments ne se devinent pas) ; changer de mode en cours de lecture reprend au premier moment qui suit la minute lue (ou à la minute lue en Match complet). 3. **Carton de contexte** avant chaque moment (contre « contexte manquant ») : minute, score avant le moment, équipe qui attaque, durée courte ; jamais d'information future (issue, […]
- **`v2-mise-en-scene/01g`** (priorité non renseignée, 1 h 45 ; sans effet sur le jeu (mesure, outil ou structure)) : Lecteur : barre de progression et surimpressions. Fichier : `.scratch/v2-mise-en-scene/issues/01g-lecteur-barre-et-surimpressions.md`.
  - What to build : 1. **Barre de progression du mode, sans durée totale** (décision du propriétaire, 26/11/2026, cruciale : la durée du mode reste inconnue pendant le visionnage) : ni durée totale, ni temps restant, ni nombre de moments, ni segments à venir. La barre ne montre que les moments déjà joués, un repère par moment vu (clic pour y revenir), et s'allonge au fil de la lecture. Seule la minute de match (HUD) situe le spectateur. 2. **Surimpressions pendant un moment** : score et minute (existants, inchangés) ; possession au temps lu (`matchStats`) ; xG neutre du tir quand l'ancre est un tir, affiché après le départ du tir seulement. 3. **Tier 3** (fautes, corners, hors-jeu, dès qu'ils tombent dans la fenêtre lue) : courte étiquette en surimpression, jamais un moment à part.

**Changements de comportement du moteur :** 0. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `E02` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `E04`.

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-ecran-match/19` | non estimé (compté 2 h) |
| `v2-mise-en-scene/01f` | 2 h |
| `v2-mise-en-scene/01g` | 1 h 45 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **5 h 05** |

Confiance : moyenne. Lot au-delà de 4 h (seuil de `CLAUDE.md`) : découpage à examiner au lancement, et obligatoire si le diff de code moteur dépasse 400 lignes. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

