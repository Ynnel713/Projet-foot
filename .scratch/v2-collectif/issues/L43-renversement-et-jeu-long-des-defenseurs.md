# L43: Renversement et jeu long des défenseurs

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** renverser quand un côté est saturé ; jeu long après une récupération.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L43` ») :

- **`v2-collectif/15d`** (P1, 2 h 15 ; change le jeu, série avant/après à part) : Renversement du jeu quand un côté est saturé. Fichier : `.scratch/v2-collectif/issues/15d-renversement-du-jeu.md`.
  - What to build : 1. Lecture du côté saturé : sur le monde perçu du porteur (08d), adversaires et coéquipiers dans le couloir et le demi-espace du ballon (`09a`) contre ceux du côté opposé. 2. Valeur de la passe vers le côté opposé : quand le côté du ballon est saturé, la passe longue en diagonale (ou le relais en deux passes par l'axe, `v2-collectif/14`) vers un coéquipier libre du côté opposé prend la valeur de l'espace qu'il trouve (valeur future de la passe, `v2-collectif/13`) ; le risque reste celui du calcul de passe existant (passe longue, lobée au `32b`). 3. Côté opposé disponible : le joueur du côté faible (ailier ou latéral) tient la largeur (`09b`) pour être une solution. 4. Mesure : renversements par match (passe qui change de côté de plus de 30 m en largeur, ou deux passes en moins de 4 s), part réussie, gain de terrain après.
- **`v2-collectif/15c`** (P2, 2 h 50 ; change le jeu, série avant/après à part) : Jeu long des défenseurs en match : après une récupération, et face à un pressing mesuré par les solutions couvertes. Fichier : `.scratch/v2-collectif/issues/15c-jeu-long-des-defenseurs-en-match.md`.
  - What to build : à préciser avec le propriétaire avant le code : 1. une mesure du pressing par les solutions courtes réellement couvertes (et non par le nombre d'adversaires dans les 35 m), pour juger le critère du 15a en match ; 2. le jeu long en contre-attaque après une récupération dans son tiers (la valeur de la relance longue en mode contre-attaque, ticket 11) ; 3. si nécessaire, la place de la relance longue en mode conservation.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L04`, `L40`, `L42` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L80`, `L81` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** découpé (09/12/2026) en `L43a` (renversement et passe verticale quand la zone est saturée) et `L43b` (jeu long des défenseurs)

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-collectif/15d` | 2 h 15 |
| `v2-collectif/15c` | 2 h 50 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **4 h 45** |

Confiance : moyenne. Lot au-delà de 4 h (seuil de `CLAUDE.md`) : découpage à examiner au lancement, et obligatoire si le diff de code moteur dépasse 400 lignes. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments


### Reporté du `v2-realisme/L42b` (08/12/2026, décision du propriétaire : « Oui, livre-le »)

- **Saturation de la zone visée** (point 3 du `30b`) : 3 adversaires perçus ou plus à 9 m du point visé (`bloc.FREE_M`) ; diagnostic du `L42a` : 35,8 % des actions perdues dans les 5 s contre 27,9 % des autres.
- **Cibles non atteintes par le `L42b`** : option évidente jouée de 21,5 % (après le `L42b`, 20,5 % avant) vers au moins 30 % ; passes de plus de 30 m de la tranche Vision 46 à 64 de 3,1 % vers au moins 4 % ; options évidentes ignorées par décision au moins 0,15 plus bas à Vision 75 qu'à 40 (aujourd'hui + 0,07, Vision 75 en ignore un peu plus : il en voit davantage). Cause restante : l'option vue est moins bien notée que le choix fait (47 % des ignorées).
- **Définition de l'option évidente à corriger d'abord** (remarque A3 de l'expert sur le `L42a`) : un coéquipier libre d'un couloir extérieur derrière le porteur compte comme évident, ce qui fausse la cible de 30 %.

### Remarque du propriétaire au visionnage (08/12/2026), lot jugé urgent

« Favoriser davantage les renversements de jeu ou passes verticales cassant une ligne lorsque la zone directe est saturée, plutôt que d'insister dans l'entonnoir. » Ce lot est classé parmi les plus urgents. Périmètre précisé :

- **Passe verticale qui casse une ligne**, à côté du renversement : quand la zone du ballon est saturée (définition du `L42b` : 3 adversaires perçus ou plus à 9 m du point visé), la passe au sol qui franchit une ligne adverse (receveur derrière la première ligne de pressing ou entre milieux et défenseurs) prend la valeur de l'espace qu'elle ouvre. Le bonus du troisième homme (`THIRD_MAN_BONUS`, ticket 15b1) ne vaut aujourd'hui que pour la suite, sous pressing en construction : à étendre, ou à remplacer, sans double comptage.
- **Mesure ajoutée** : passes qui cassent une ligne par match, part jouée quand la zone du ballon est saturée, et pertes dans les 5 s après une action dans une zone saturée (35,8 % au `L42a`).
- **Découpage proposé au lancement** (lot de 4 h 45) : `L43a` renversement et passe verticale quand l'axe est saturé (urgent) ; `L43b` jeu long des défenseurs (`15c`), à coordonner avec le `L94` (gardien et défenseurs centraux prudents).
- **À lire avec** le `L95` (passes en retrait à contre-sens) et le `L96` (côté faible en défense) : le renversement n'est réaliste que si l'attaque garde un joueur large et si la défense peut répondre.
