# L80: Calibration, lot 1 : volumes, passes, rythme

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** inchangé.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L80` ») :

- **`v2-collectif/22a`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Calibration, lot 1 : volumes physiques, passes et rythme. Fichier : `.scratch/v2-collectif/issues/22a-calibration-volumes-et-passes.md`.
  - What to build : régler, dans leurs fourchettes validées, les constantes de course, de passe et de duel, sur au moins 50 matchs. Chaque levier est proposé avant d'être appliqué.

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** tous les lots de la phase « Moteur avant la calibration » (`L01` à `L79`), règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration.

**Bloque :** `L81`.

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-collectif/22a` | non estimé (compté 2 h) |
| **Lot** (somme, moins 20 min par ticket fusionné) | **2 h** |

Confiance : faible. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

**Note du 08/12/2026 (réserves A1 et A2 de l'expert au `L15`, acceptées par le propriétaire) :** l'effet de Balance après contact (touche lâchée x 2 dans la seconde, contrôle et frappe en déséquilibre pendant 1 s) est invisible sur les indicateurs de fin de match (profils Balance 99 / 11 : pertes en conduite 12,8 / 11,8, contrôles ratés égaux). Recalage à faire : allongement `conduite.LOOSE_TOUCH_STRETCH`, fenêtre `duel.OFF_BALANCE_S`, éventuellement une déviation de direction de la touche lâchée ; indicateur ciblé à ajouter au banc : pertes dans la seconde qui suit un contact perdu, par équipe. Critère chiffré à tenir : à profils Balance 11 / 99, cet indicateur plus élevé à 11, IC 95 % excluant 0 (100 matchs appariés). Buts par match en variable de contrôle.

**Note du 07/12/2026 (réserve A1 de l'expert au `L18b`, acceptée par le propriétaire) :** réussite des contournements 73 % (repère 37 à 56 %) avec 8,3 tentatives par équipe et par match ; le gain du geste ne compte que le point visé, pas l'espace derrière le défenseur. Critère chiffré à tenir : réussite entre 37 et 56 % et au moins 10 tentatives par équipe et par match (100 matchs).

**Note du 07/12/2026 (lot `v2-realisme/L19`, écarts gardés par le propriétaire) :** crochet 10,3 par équipe et par match, 69 % réussis (dribbles au total 18,1 par équipe, repère environ 18 ; réussite à ramener avec celle des contournements, 37 à 56 %) ; tacle glissé 7,9 % des tacles tentés, 67 % en faute ; tacles tentés 46,2 par match (42,6 avant le lot, repère environ 33) ; fautes 24,8 par match (repère 21 à 26).

**Note du 14/12/2026 (P7 et P8 du `v2-realisme/L139a`, décisions du propriétaire) :** P7, « renvoi à la calibration L80–L82, conformément à la règle L115 » : trois calibrations précoces sur des volumes, à reprendre ici : `_BACKHEEL_IDEA` (calée sur 1 à 4 talonnades par match ; 6,05 au `L133`), `_ONE_TOUCH_IDEA_POINTS` et `ANTICIPATION_LINE_M` (`decision.py`). P8, « NO GO sur retrait » : la règle « frappe de loin » (`LONG_SHOT_MARGIN` = 0) n'a plus d'effet ; dette n° 14 de `docs/agents/portes.md` ; comprendre pourquoi elle est morte avant de décider (garder, rebrancher ou retirer), à la calibration.

**Note du 14/12/2026 (Q5 du `v2-realisme/L139b`, décision du propriétaire : « GO pour Q5 ») :** calibrations précoces sur des volumes, à reprendre ici et pas avant : `_ATTEMPT_BASELINE` (fréquence des tacles, 30 à 40 par match), `SHOT_ERROR_SIGMA_RAD` (30 à 35 % de cadrés), `BLOCK_REACTION_S` (22,5 % de contrés), `KEEPER_REACTION_S` et `KEEPER_DIVE_MPS` (70 %, puis 60 à 85 % d'arrêts), `AIM_INSIDE_POST_M` (part d'arrêts), `TAKE_ON_BASELINE` (déjà renvoyé), et `SAVE_DIFFICULTY_REF` si le Q4 est appliqué. Ordre (avis de Fred) : la fréquence des tacles et le taux de faute (`_FOUL_BASELINE`) se calibrent après les diagnostics `L145` et `L146`.

**Note du 15/12/2026 (réserve A1 de l'expert au `v2-realisme/L154`, acceptée par le propriétaire : « oui, j'accepte A1 ») :** à la reprise de `conduite.LOOSE_TOUCH_STRETCH`, remesurer à titre d'information la course à la touche lâchée avec la sonde `.scratch/v2-realisme/mesures/L154-sonde-course.py` : C1 recalculé sans `reaction_delay_s` et depuis la vitesse courante de l'adversaire, distribution des durées de fenêtre, écart à 3,6 % (graines 0 à 99) rapporté ; et la part des touches lâchées prises selon la vitesse.
