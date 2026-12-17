# L64: Coup franc centré, penalty et validation des coups de pied arrêtés

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** placement des deux équipes ; penalty ; validation (mesure).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L64` ») :

- **`v2-realisme/16i`** (P2, 2 h ; change le jeu, série avant/après à part) : Coup franc centré : placement des deux équipes, ligne défensive et hors-jeu. Fichier : `.scratch/v2-realisme/issues/16i-coup-franc-centre-placement.md`.
  - What to build : Sur un coup franc qui sera centré (distance, angle, choix du preneur), l'équipe qui attaque reprend le placement du corner (16a) en ligne, à la limite du hors-jeu ; l'équipe qui défend place sa ligne (hauteur selon la distance du ballon, piège possible au départ du centre) et ses marquages (16b). Les attaquants règlent leur départ sur la ligne (Off the Ball, rayon existant). Coup franc direct à portée : joueurs autour du mur pour le second ballon.
- **`v2-attributs-restants/02a`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Penalty. Fichier : `.scratch/v2-attributs-restants/issues/02a-penalty.md`.
  - What to build : une faute sifflée dans la surface (ticket `v2-collectif/30`) donne un penalty : ballon au point de penalty, joueurs hors de la surface, tireur choisi par l'attribut (Penalty Taking, geste « Demands to Take Penalties »), tir résolu par le calcul de tir (qualité du 28a, issue du 28b) avec la pression propre au penalty, puis jeu repris sur le ballon repoussé éventuel. Gardien neutre jusqu'au ticket 03.
- **`v2-realisme/16g`** (P2, 1 h 15 ; sans effet sur le jeu (mesure, outil ou structure)) : Validation des coups de pied arrêtés. Fichier : `.scratch/v2-realisme/issues/16g-validation-des-coups-de-pied-arretes.md`.
  - What to build : Indicateurs : buts sur coup de pied arrêté, tirs après corner, issues des coups francs directs, part par organisation défensive. Rapport sur 50 matchs.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L59`, `L60`, `L61`, `L62`, `L63` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L75`, `L80`, `L86`, `L87` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire ; avancé de « Après la calibration » à la phase 5, avant `L124` et `L80`, décision du propriétaire du 17/12/2026 (DEC-099) ; il attend la fin des autres coups de pied arrêtés (`L59` à `L63`), pas la calibration ; validation croisée (mesure) avec le groupe.

**Test de légitimité :** à écrire au contrat, avant le code (`docs/AUTHORED_RULES.md`, section 2 : type, signature d'état, borne, attributs qui branchent l'issue, ablation, contradiction) ; message de commit avec la DEC et la section 2 (DEC-100).

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/16i` | 2 h |
| `v2-attributs-restants/02a` | non estimé (compté 2 h) |
| `v2-realisme/16g` | 1 h 15 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **4 h 35** |

Confiance : faible. Lot au-delà de 4 h (seuil de `CLAUDE.md`) : découpage à examiner au lancement, et obligatoire si le diff de code moteur dépasse 400 lignes. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

