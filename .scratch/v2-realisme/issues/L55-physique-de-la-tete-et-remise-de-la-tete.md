# L55: Physique de la tête et remise de la tête

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** vitesse et direction après une tête ; passe de la tête.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L55` ») :

- **`v2-realisme/15c2`** (P2, non estimé ; change le jeu, série avant/après à part) : Physique de la tête. Fichier : `.scratch/v2-realisme/issues/15c2-physique-de-la-tete.md`.
  - What to build : vitesse et direction du ballon après une tête : énergie du ballon entrant (restitution) plus poussée du cou ; dispersion d'angle et de dosage selon l'état au contact (au sol ou en l'air, élan, contact perdu ou bousculé, `12c` et `15b1`), l'angle de déviation demandé par rapport au ballon entrant et à l'orientation du corps, la hauteur d'impact et la vitesse du ballon entrant ; départ du ballon à la hauteur de la tête. Heading règle la précision du geste. Fatigue : via les notes (tickets 20).
- **`v2-realisme/15c4`** (P2, non estimé ; change le jeu, série avant/après à part) : Remise et passe de la tête. Fichier : `.scratch/v2-realisme/issues/15c4-remise-et-passe-de-la-tete.md`.
  - What to build : passe de la tête vers un coéquipier : dosage et direction avec la physique du `15c2` (remise en retrait, déviation dans la course, prolongation) ; réussite mesurée.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L56`, `L57`, `L58`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** découpé au lancement (22/12/2026, DEC-228, décision du propriétaire : « 4. a) » ; modèle DEC-229 : « Tout valider ») : `L55a` (loi de sortie de la tête, remise ; `.scratch/v2-realisme/issues/L55a-loi-de-sortie-de-la-tete.md`), `L55b` (état au contact ; `L55b-etat-au-contact-de-la-tete.md`), `L55c` (timing du saut et hauteur de contact, systémique, fin de phase 2 ; `L55c-timing-du-saut-et-hauteur-de-contact.md`) ; statut précédent : à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/15c2` | non estimé (compté 2 h) |
| `v2-realisme/15c4` | non estimé (compté 2 h) |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 40** |

Confiance : faible. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

