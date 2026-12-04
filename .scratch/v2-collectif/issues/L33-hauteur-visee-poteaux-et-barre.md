# L33: Hauteur visée, poteaux et barre

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** hauteur visée du tir ; poteaux et barre.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L33` ») :

- **`v2-collectif/35d`** (priorité non renseignée, 2 h ; change le jeu, série avant/après à part) : Hauteur visée du tir. Fichier : `.scratch/v2-collectif/issues/35d-hauteur-visee-du-tir.md`.
  - What to build : revoir la loi de hauteur du tir pour que la part des tirs rasants corresponde à un repère réel (à sourcer, sinon le noter « non trouvé ») sans changer la répartition des issues (cadré, à côté, au-dessus, dévissé) fixée par le `35b`. Pistes à proposer au propriétaire avant le code : hauteur visée, écart vertical distinct de l'écart horizontal, troncature basse de la visée. Toute constante nouvelle ou modifiée est proposée avant d'être codée.
- **`v2-collectif/35c`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Poteaux et barre. Fichier : `.scratch/v2-collectif/issues/35c-poteaux-et-barre.md`.
  - What to build : Un tir dont le point d'arrivée touche le cadre (poteau ou barre, rayon du montant plus rayon du ballon) **heurte le montant**. Trois suites, selon l'angle d'arrivée et le côté touché : **rentrant** (but), **renvoyé dans le terrain** (ballon libre, seconds ballons), **sortant** (sortie de but ou corner selon le dernier toucheur). Les poteaux se calculent à plat dès 35b ; la barre demande la hauteur (`v2-hauteur-ballon/02a`). Tracé et rejoué à l'écran.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L80`, `L82` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-collectif/35d` | 2 h |
| `v2-collectif/35c` | non estimé (compté 2 h) |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 40** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

