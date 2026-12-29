# L47: Fixer un défenseur et contre-appel

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** appel leurre ; se défaire du marqueur.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L47` ») :

- **`v2-realisme/25e`** (P1, 2 h ; change le jeu, série avant/après à part) : Fixer un défenseur pour libérer un coéquipier (appel leurre). Fichier : `.scratch/v2-realisme/issues/25e-fixer-un-defenseur.md`.
  - What to build : un appel peut viser à attirer un défenseur perçu (son marqueur, ou le défenseur qui couvre la zone d'un coéquipier) : sa valeur est le gain de solution ou d'espace pour le coéquipier libéré, estimé sur la réaction probable du défenseur (il suit son homme ou tient sa zone, selon ce que le coureur perçoit de son rôle). Le coureur ne demande pas le ballon ; s'il est libre quand même, il reste une solution. Aucun script : le défenseur décide avec ses propres règles (`defense.py`), le leurre peut échouer.
- **`v2-realisme/25g`** (P1, 1 h 45 ; change le jeu, série avant/après à part) : Contre-appel : se défaire de son marqueur. Fichier : `.scratch/v2-realisme/issues/25g-contre-appel-pour-se-defaire-du-marqueur.md`.
  - What to build : un joueur marqué de près (marqueur perçu à moins de la distance validée) qui veut recevoir fait d'abord quelques mètres dans la direction opposée à l'espace visé, puis repart vers l'espace. Le gain vient de la physique déjà modélisée : temps de réaction du marqueur, freinage (12a), virage (12b), orientation (07b). Le marqueur perçoit la feinte avec sa mémoire de perception (08b), donc il peut la suivre ou non.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L06` (dépendances des tickets fusionnés, ramenées aux lots) ; `L108a`, `L108b` (décision du propriétaire du 09/12/2026 : la vitesse d'exécution des appels passe avant la décision de les faire).

**Bloque :** `L49`, `L72`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/25e` | 2 h |
| `v2-realisme/25g` | 1 h 45 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 25** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

- 29/12/2026 (DEC-332, propriétaire : « A ») : `L45` clos sans code, ce lot ne l'attend plus et part de la grille d'espaces actuelle ; porte aussi D-136 (appels trop courts et trop lents) : charge de course à remesurer avant tout code (`mesures/L08a-sonde-charge.py`).

**09/12/2026, critère repris du `L108b` (réserve A1 acceptée par le propriétaire) :** charge de course des attaquants (AD, AG, BU, MOC) au-dessus de 14,4 km/h, sonde de 12 matchs `mesures/L08a-sonde-charge.py` : au plus 1,6 fois le repère de Bradley 2009 (attaquants 2 341 m, excentrés 3 138 m, milieux centraux 2 825 m pour le MOC), contre 1,9 à 2,6 fois au `L108b` ; distance totale vers 10 à 12 km (14,4 à 15 km au `L108b`).
