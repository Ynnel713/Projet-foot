# L04: Couloirs et largeur en possession

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** couloirs et demi-espaces (module partagé, mesure) ; occupation de la largeur.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L04` ») :

- **`v2-realisme/09a`** (P1, 1 h 35 ; sans effet sur le jeu (mesure, outil ou structure)) : Couloirs et demi-espaces : définition et mesure. Fichier : `.scratch/v2-realisme/issues/09a-couloirs-et-demi-espaces.md`.
  - What to build : Définir cinq couloirs (deux extérieurs, deux demi-espaces, l'axe) dans un module partagé, et ajouter au banc l'occupation de chaque couloir par équipe et par phase (joueurs présents, part du temps avec au moins un joueur dans chaque couloir extérieur).
- **`v2-realisme/09b`** (P1, 1 h 55 ; change le jeu, série avant/après à part) : Occuper la largeur en possession. Fichier : `.scratch/v2-realisme/issues/09b-occupation-des-couloirs-en-possession.md`.
  - What to build : En possession installée, chaque couloir extérieur a au moins un joueur et aucun couloir n'en a plus que la limite validée ; la règle s'applique au choix de l'espace et à la place de référence (02d).

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L05`, `L06`, `L10`, `L43`, `L45`, `L46`, `L48`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/09a` | 1 h 35 |
| `v2-realisme/09b` | 1 h 55 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 10** |

Confiance : élevée. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

