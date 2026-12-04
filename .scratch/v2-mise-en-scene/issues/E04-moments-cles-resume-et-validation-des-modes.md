# E04: Moments clés, résumé et validation des modes

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** mode court ; résumé de 10 à 15 min ; validation.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `E04` ») :

- **`v2-mise-en-scene/02`** (priorité non renseignée, 1 h ; sans effet sur le jeu (mesure, outil ou structure)) : Moments clés (mode court, Tier 1). Fichier : `.scratch/v2-mise-en-scene/issues/02-moments-cles.md`.
  - What to build : le mode court : **tous les moments Tier 1 et seulement eux** (01b) : buts, penalties, grosses occasions quelle que soit leur issue (but, arrêt, tir à côté ou contré, tacle ou interception salvateur, centre non repris, dégagement). Fenêtres, fusion et absorption du `01c` ; sélection du `01d` sans Tier 2.
- **`v2-mise-en-scene/03`** (priorité non renseignée, 1 h 45 ; sans effet sur le jeu (mesure, outil ou structure)) : Résumé du match (« Temps forts », 10 à 15 minutes). Fichier : `.scratch/v2-mise-en-scene/issues/03-resume.md`.
  - What to build : le mode long, affiché « Temps forts » dans le sélecteur (EM-19) : **tout le Tier 1, puis le Tier 2 par score d'intérêt** jusqu'au budget, dans l'ordre chronologique, avec les constructions montrées (fenêtres du `01c`).
- **`v2-mise-en-scene/07a`** (priorité non renseignée, 1 h 30 ; sans effet sur le jeu (mesure, outil ou structure)) : Validation des modes de visionnage (premier passage). Fichier : `.scratch/v2-mise-en-scene/issues/07a-validation-des-modes.md`.
  - What to build : `scripts/measure_moments.py`, sur 50 matchs (graine d'audit), lit les moments servis par l'API publique et rapporte, par mode : 1. **Durée** à ×1 par match (médiane, 10e et 90e centiles) : Moments clés autour de 5 à 7 minutes, Résumé entre 10 et 15 minutes. 2. **Couverture du Tier 1** : chaque but, penalty et grosse occasion de la trace figure dans Moments clés et dans Résumé (100 %). 3. **Pas de doublon** : 0 chevauchement, 0 paire d'ancres à moins de 5 s, 0 action comptée deux fois (but et son tir, occasion et son tir, faute et son penalty). 4. **Pas de magie** : chaque ancre est un événement réel de la trace (identifiant du journal ou entrée de `shots`, `chances`, `goals`) ; chaque début de moment est un changement de possession, une remise en jeu, la borne de construction ou une coupure entre deux moments (règle du point 4 du `01c`) ; aucune fenêtre hors de la trace ni à cheval sur […]

**Changements de comportement du moteur :** 0. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `E02`, `E03` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `E09`.

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-mise-en-scene/02` | 1 h |
| `v2-mise-en-scene/03` | 1 h 45 |
| `v2-mise-en-scene/07a` | 1 h 30 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 35** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

