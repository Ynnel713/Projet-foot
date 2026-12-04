# E02: Fenêtres, sélection et API des moments

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** fenêtres ; budget et modes ; moments dans l'API.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `E02` ») :

- **`v2-mise-en-scene/01c`** (priorité non renseignée, 1 h 45 ; sans effet sur le jeu (mesure, outil ou structure)) : Fenêtres des moments : construction, ancre, suite, fusion. Fichier : `.scratch/v2-mise-en-scene/issues/01c-fenetres-des-moments.md`.
  - What to build : dans le module du `01b`, transformer chaque candidat en **moment** `[début, fin]` autour de son ancre : 1. **Construction** (contre la construction molle) : le début est le dernier changement de possession ou la dernière remise en jeu avant l'ancre, lus dans la chaîne causale. Il est ramené dans un intervalle `[minimum, maximum]` avant l'ancre : une action trop longue commence au maximum, une action très courte (contre éclair, corner) garde au moins le minimum pour donner le contexte. 2. **Suite** : après l'ancre, jusqu'à l'issue (ballon mort, remise, changement de possession) dans une limite ; après un but, jusqu'à la célébration et l'engagement, dans une limite plus longue. 3. **Absorption (pas de double comptage)** : un seul moment par action. Ordre de priorité du type retenu : but > penalty > grosse occasion > Tier 2. Cas obligatoires : but issu d'une grosse occasion ; tir repoussé […]
- **`v2-mise-en-scene/01d`** (priorité non renseignée, 1 h 15 ; sans effet sur le jeu (mesure, outil ou structure)) : Sélection sous budget et modes côté serveur. Fichier : `.scratch/v2-mise-en-scene/issues/01d-selection-sous-budget.md`.
  - What to build : dans le module du `01b`, une fonction par mode qui choisit les moments (01c) à montrer, dans l'ordre chronologique : 1. **Tier 1 toujours** : tous les moments Tier 1 sont gardés, même si leur durée dépasse le budget du mode (un match à huit buts dépasse le budget, il n'est jamais amputé d'un but). 2. **Tier 2 ensuite**, par score d'intérêt décroissant, tant que la durée cumulée (fenêtres + carton de contexte du `01f`) reste sous le budget du mode. 3. **Plafond par type** : au plus N moments d'un même type et d'une même issue dans le mode (évite dix arrêts identiques). 4. **Modes** : Buts (moments de type but), Moments clés (Tier 1 seulement, `02`), Résumé (Tier 1 + Tier 2 sous budget, `03`). Les budgets et règles propres à chaque mode sont fixés dans `02` et `03` ; ce ticket fournit le mécanisme et le mode Buts.
- **`v2-mise-en-scene/01e`** (priorité non renseignée, 1 h ; sans effet sur le jeu (mesure, outil ou structure)) : Moments dans l'API. Fichier : `.scratch/v2-mise-en-scene/issues/01e-moments-dans-l-api.md`.
  - What to build : 1. Champ `moments` dans la réponse de `POST /api/v2/matches` et dans la **dernière** réponse de `match_progress` (`done` vrai) : pour chaque mode, la liste des moments (début, fin, ancre, type, tier, score d'intérêt, issue, équipe, joueur, passeur, xG neutre et après frappe de l'ancre si c'est un tir, score avant le moment). Aucun moment n'est envoyé pendant le calcul : les modes ne s'ouvrent qu'une fois le match fini (01f). 2. **Passeur** déduit du journal (dernière passe d'un coéquipier reçue par le buteur dans la chaîne causale du but), sans modification du moteur ; `None` si le but ne suit pas une passe (récupération, rebond, csc). Sert aussi `v2-ecran-match/08c`, `10c`, `17` et `04`. 3. xG et lieu sur les tirs du journal servis à l'écran (surimpressions du `01g`).

**Changements de comportement du moteur :** 0. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `E01` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `E03`, `E04`, `E05`.

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-mise-en-scene/01c` | 1 h 45 |
| `v2-mise-en-scene/01d` | 1 h 15 |
| `v2-mise-en-scene/01e` | 1 h |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 20** |

Confiance : élevée. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

