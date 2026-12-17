# L63: Coup franc indirect et passe en retrait au gardien

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** loi 13 ; loi 12.2.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L63` ») :

- **`v2-realisme/16h`** (P2, 2 h 10 ; change le jeu, série avant/après à part) : Coup franc indirect : distinguer direct et indirect (loi 13). Fichier : `.scratch/v2-realisme/issues/16h-coup-franc-indirect.md`.
  - What to build : Le type du coup franc (direct ou indirect) est porté par la remise en jeu, selon la faute : hors-jeu, passe en retrait prise à la main (21e), jeu dangereux sans contact, obstruction : indirect ; fautes de contact : direct. Le hors-jeu devient une vraie remise en jeu (`restart.FREE_KICK` indirect au lieu de la faute : ballon mort, placement, 9,15 m), avec une mesure avant/après du temps de jeu effectif et des hors-jeu par match (le temps mort d'un coup franc est de 33 s, `restart.DEAD_S`). Sur un indirect, le preneur ne tire pas directement : il passe ; un tir après la touche d'un coéquipier reste permis (loi 13). Un indirect dans la surface : mur sur la ligne de but si le ballon est à moins de 9,15 m d'elle. Un but marqué directement sur un indirect est impossible par construction.
- **`v2-realisme/21e`** (P1, 1 h 30 ; change le jeu, série avant/après à part) : Passe en retrait au gardien (loi 12.2). Fichier : `.scratch/v2-realisme/issues/21e-passe-en-retrait-au-gardien.md`.
  - What to build : Une passe volontaire du pied d'un coéquipier ne peut pas être prise à la main : le gardien la contrôle au pied (First Touch du gardien, pression du presseur adverse), avec la vraie possibilité d'un contrôle raté devant son but. Prise à la main fautive : coup franc indirect (rare).

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L40`, `L61` (dépendances des tickets fusionnés, ramenées aux lots ; aucun prérequis moteur de plus, `L61` ajouté le 17/12/2026 pour passer après le groupe des coups de pied arrêtés, DEC-099).

**Bloque :** `L64`, `L69`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire ; avancé de « Après la calibration » à la phase 5, avant `L124` et `L80`, décision du propriétaire du 17/12/2026 (DEC-099).

**Test de légitimité :** à écrire au contrat, avant le code (`docs/AUTHORED_RULES.md`, section 2 : type, signature d'état, borne, attributs qui branchent l'issue, ablation, contradiction) ; message de commit avec la DEC et la section 2 (DEC-100).

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/16h` | 2 h 10 |
| `v2-realisme/21e` | 1 h 30 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 20** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

