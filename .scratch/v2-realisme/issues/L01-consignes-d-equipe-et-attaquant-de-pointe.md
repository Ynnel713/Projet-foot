# L01: Consignes d'équipe et attaquant de pointe

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** structure neutre des consignes (tracée, sans effet), avant-centre qui reste haut sans ballon.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L01` ») :

- **`v2-realisme/13a`** (P1, 1 h 55 ; sans effet sur le jeu (mesure, outil ou structure)) : Consignes d'équipe : lecture des styles et structure neutre. Fichier : `.scratch/v2-realisme/issues/13a-consignes-d-equipe-fondation.md`.
  - What to build : Lire les styles du coach (`coaches.coach_styles`, lecture seule, D-V02) et produire une structure de consignes d'équipe (hauteur de bloc, intensité de pressing, largeur, tempo, part de jeu direct, joueurs projetés) avec des valeurs neutres par défaut et le plafond de cumul de la V1 (`_STYLE_MODIFIER_BOUNDS`). Aucun effet dans ce ticket : les consignes sont tracées.
- **`v2-realisme/09f`** (P1, 1 h 30 ; change le jeu, série avant/après à part) : Un attaquant reste haut quand l'équipe défend. Fichier : `.scratch/v2-realisme/issues/09f-attaquant-qui-reste-haut.md`.
  - What to build : Le rôle « avant-centre de profondeur » (et tout rôle marqué « reste haut ») garde, sans ballon, une hauteur minimale près de la ligne médiane, hors du bloc, sans jamais se placer hors-jeu au moment d'une passe.

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L02`, `L06`, `L07`, `L08`, `L09`, `L10`, `L12`, `L60`, `L79`, `L80`, `L91` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/13a` | 1 h 55 |
| `v2-realisme/09f` | 1 h 30 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 05** |

Confiance : élevée. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

