# L24: Se retourner au contact et jeu dos au but

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** retournement seulement si angle et espace ; remise, conservation ou jeu vers l'avant.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L24` ») :

- **`v2-realisme/04o`** (P1, 2 h 10 ; change le jeu, série avant/après à part) : Se retourner au contact : seulement quand l'angle, l'espace et le défenseur le permettent. Fichier : `.scratch/v2-realisme/issues/04o-retournement-au-contact.md`.
  - What to build : au contact d'un défenseur dans son dos, le risque du retournement dépend : - du **côté** : tourner du côté opposé au défenseur est jouable, tourner vers lui ne l'est presque pas ; - de l'**engagement perçu du défenseur** (08b) : un défenseur lancé pour passer devant ou en déséquilibre (contact perdu du 12c, rotation en cours) laisse un retournement dans son dos ; un défenseur collé et stable le ferme ; - du **rapport de force au contact** (Strength, part du `duel.contact_share` du 11b), pour garder le ballon pendant la rotation. La valeur de l'option (décision) lit ce même risque : un joueur collé à un défenseur solide choisit la remise (31a), la protection (04i) ou l'ouverture, et ne se retourne que si l'occasion se présente. Retournement réussi : il fait face au jeu avec le défenseur battu derrière lui pendant un court temps (comme le crochet du 04h).
- **`v2-realisme/04s`** (P1, 2 h 10 ; change le jeu, série avant/après à part) : Dos au but : remise, retournement, conservation ou jeu vers un côté. Fichier : `.scratch/v2-realisme/issues/04s-dos-au-but-remise-retournement-conservation.md`.
  - What to build : - **Retournement** (pivot sur appui, ballon protégé) : geste du porteur dos au jeu avec un adversaire au contact ; réussite selon l'espace de chaque côté, l'angle du défenseur (il pousse dans l'axe ou il est décalé, il anticipe ou il est lancé : état du `04r`) et l'équilibre du porteur (contact perdu récent, `12c`) ; raté, ballon perdu ou contré (`11u`). Sans adversaire au contact, la rotation simple reste comme aujourd'hui. - **Choix** : remise ou déviation (`v2-collectif/31a`), retournement, conservation (`04i`, en attendant un soutien ou un appel, tempo `34`), jeu vers un côté (passe hors cône après rotation, `07e`, renversement `v2-collectif/15d`), dans la monnaie commune (`decision.py`, `04n`) et sur ce que le porteur perçoit (scans `08c` : soutien court, appel lancé, d'où vient la pression). Le retournement collé à un défenseur solide vaut peu : la remise doit l'emporter le plus […]

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Dettes portées (porte 2, 24/12/2026, DEC-265) :** D-56 (sortir plus fort sur un receveur dos au jeu) ; D-66 (passe au pied en déséquilibre), à confirmer au lancement.

**Blocked by :** `L18`, `L20`, `L21`, `L22` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L26`, `L76`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/04o` | 2 h 10 |
| `v2-realisme/04s` | 2 h 10 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **4 h** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

- 29/12/2026 (DEC-332, propriétaire : « A ») : reçoit du `25c`, retiré, la demande du propriétaire du 24/11/2026 : le receveur ouvre son corps **avant** la passe. Non mesurée au `L45a`.
