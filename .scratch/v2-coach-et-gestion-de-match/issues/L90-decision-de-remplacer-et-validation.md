# L90: Décision de remplacer et validation

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** qui sort et quand ; validation (mesure).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L90` ») :

- **`v2-coach-et-gestion-de-match/05c`** (priorité non renseignée, 2 h 10 ; change le jeu, série avant/après à part) : Décision de remplacer : qui sort, selon la fatigue, le carton, la performance et la consigne. Fichier : `.scratch/v2-coach-et-gestion-de-match/issues/05c-decision-de-remplacer-multicritere.md`.
  - What to build : 1. **Indice de performance du match, vu par le coach.** Par joueur, sur une fenêtre glissante (durée à proposer), à partir de la trace : pertes de balle, passes perdues et contrôles ratés (journal `v2-realisme/19b`), duels perdus (`DUEL_EPAULE`, `other` le perdant ; pertes au tacle, `PERTE` avec son `detail`), fautes (`FAUTE` du journal, `MatchTrace.fouls`, `v2-collectif/30`), rapportés à ce qu'on attend de ses notes à ce poste (attendu mesuré sur une série, jamais la Moyenne FM, D-V07). Lu par la décision seulement : il ne change aucun geste du joueur. 2. **Score de sortie par joueur de champ** (et gardien sur blessure seulement), somme pondérée de quatre termes normalisés : - fatigue : réserve d'énergie (`12e`) et lucidité (`v2-realisme/20b` quand il est livré) ; - carton : averti, plus fort pour un défenseur et quand il reste beaucoup de temps (`v2-attributs-restants/09a`) ; - […]
- **`v2-coach-et-gestion-de-match/05d`** (priorité non renseignée, 1 h 40 ; sans effet sur le jeu (mesure, outil ou structure)) : Validation des remplacements : volume, minute, raisons, effet et cohérence avec le score. Fichier : `.scratch/v2-coach-et-gestion-de-match/issues/05d-validation-des-remplacements.md`.
  - What to build : banc seulement, moteur inchangé. Mesures définies dans `docs/INDICATEURS_V2.md`, ajoutées à `scripts/v2_indicators.py` : 1. **volume** : remplacements et fenêtres par équipe et par match, distribution ; 2. **minute** : premier remplacement, minute moyenne et distribution, part à la mi-temps ; 3. **raisons** : fatigue, carton, performance, consigne, blessure (05c, `v2-attributs-restants/09b`) ; 4. **cohérence avec le score** : profil de l'entrant (offensif, poste pour poste, défensif) selon le score au moment du changement et le style du coach ; 5. **effet** : buts et xG neutre (`v2-realisme/06c`) pour et contre dans les 15 minutes qui suivent une fenêtre, comparés aux 15 minutes qui précèdent et à une série sans remplacement aux mêmes graines ; buts, xG et actions par 90 minutes des entrants contre ceux des sortants sur la même tranche de match.

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L70`, `L78`, `L82`, `L86`, `L87`, `L88` (dépendances des tickets fusionnés, ramenées aux lots ; `L82` : la phase « Après la calibration » attend la fin de la calibration).

**Bloque :** aucun lot.

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-coach-et-gestion-de-match/05c` | 2 h 10 |
| `v2-coach-et-gestion-de-match/05d` | 1 h 40 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 30** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

