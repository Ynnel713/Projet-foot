# L38b: Remesure des tables de la passe et calibration de la chance évaluée

**Créé le 06/12/2026** au lancement du lot `L38` (découpage, voir `L38a`). **Chantier :** `v2-realisme`. Ticket d'origine : `23a`.

**What to build:** sur le moteur du `L38a`, remesurer (méthode du `47`, 100 matchs) les tables de coupe (`_CUT_NEAR_PASSER`, `_CUT_ON_PATH`), `UNFORESEEN_CUT`, `_MISS_NOT_LOST` (indexé sur l'écart hors zone plutôt que sur la seule longueur) et la part de rattrapage du receveur ; ajouter une tranche « près du receveur » si le marquage, retiré de l'écart au `L38a`, est sous-compté ; calibrer la chance évaluée sur 7 tranches (méthode du `05e`).

**Acceptance criteria:**
- [x] Tables remesurées sur 100 matchs, contrôle sur une autre série
- [x] Chance évaluée calibrée sur 7 tranches : au plus une tranche hors de l'intervalle de confiance à 95 % (passes au sol ; périmètre accepté par le propriétaire le 07/12/2026, voir Comments : les ballons en l'air sont évalués sans la retombée disputée, comptée à part par `LONG_BALL_WON`)
- [x] Série avant / après ; suite complète ; déterminisme

**Blocked by:** `L38a`. **Bloque :** `L39`, `L40`, `L70`, `L80`.

**Status:** livré (07/12/2026), validé expert + QC (réserves A1, A2 acceptées) ; statut précédent : implémenté (07/12/2026)

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 20 min |
| Mesures et ajustement | 50 min |
| Développement et tests | 40 min |
| Intégration et documentation | 30 min |
| **Total (travail effectif)** | **2 h 20** |

Confiance : moyenne. Temps machine hors total : séries de 100 matchs (≈ 19 min chacune), suite complète.

**Estimation reprise au lancement (07/12/2026) :** 3 h (réserves de l'expert du `L38a` ajoutées : passes longues, jeu de première, longs ballons du gardien, commentaire périmé, test de chute du ballon aérien), confiance moyenne. Temps machine à part : deux sondes de 100 matchs (≈ 10 min chacune), une série de 100 matchs (≈ 10 min), la suite complète (≈ 4 min). Branche `claude/v2-realisme-L38b`, partie du `L29` (fusionné dans `main` le 07/12/2026, `c85cddb`).

**Critères chiffrés posés avant le code :** calibration sur 7 tranches de chance évaluée ([0 ; 0,5[, [0,5 ; 0,7[, [0,7 ; 0,8[, [0,8 ; 0,85[, [0,85 ; 0,9[, [0,9 ; 0,95[, [0,95 ; 1]), intervalle de Wilson à 95 % de la part non perdue, au plus une tranche hors, sur une série de contrôle distincte ; écart chance évaluée / non perdue de l'indicateur sous 0,5 point (réserve A1) ; passes réussies à ± 1 point.

## Réalisation (07/12/2026, PC)

**Sonde** (`mesures/L38b-sonde.py`, branchements sans tirage) : chaque passe de jeu avec son écart tiré, sa zone, les adversaires proches de la ligne et du receveur, la chance du code et l'issue comptée comme l'indicateur de calibration (`18g`, `18h`). Ajustement : indices 0 à 99 (130 661 passes, `L38b-sonde-ajustement.json`) ; contrôle : indices 200 à 299 avec le code modifié (131 818 passes, `L38b-sonde-controle.json`).

**Analyse** (`L38b-analyse.py`, `L38b-ajustement.txt` ; `L38b-mv.py`) :
- avant : chance du code sous la part non perdue dans les 7 tranches, les 7 hors de l'intervalle ;
- méthode du `18j` (part des cas où l'adversaire de la tranche touche le premier) : 4 tranches hors ; elle suppose les adversaires indépendants, d'où une chance trop basse avec trois adversaires ou plus (− 1,7 à − 3,4 points) et trop haute avec un seul ;
- ajustement par maximum de vraisemblance sur l'issue de la passe, avec une **ombre** (seul le premier adversaire touche : le k-ième, par coupe décroissante, pèse 0,8^k) : 0 tranche hors sur l'ajustement (ombre 1,0 : 2 ; 0,9 : 0 ; 0,8 : 0, meilleure vraisemblance ; 0,7 : 1) ;
- part de rattrapage du receveur : l'erreur quadratique ne la sépare pas (0,09134 à 0,09138 de 0,4 à 1,2 m/s) : 0,8 gardé ; la précision pèse peu sur la perte (passe hors zone non perdue 0,92 au-delà de 10 m, contre 0,99 précise) ;
- `_MISS_NOT_LOST` indexé sur l'écart attendu hors zone : moins bon que la longueur, gardée ; selon l'écart tiré au-delà de la zone, la part non perdue baisse peu (0,85 sous 0,5 m, 0,77 au-delà de 4 m, de 10 à 25 m), ce que l'évaluation ne peut connaître avant le tirage ;
- tranche « près du receveur » (adversaire dans son dos, au-delà de lui sur l'axe) : 4,8 % sous 1 m, 3,1 % de 1 à 2 m, comptée.

**Constantes retenues** (délégation du propriétaire du 03/12/2026, « Considéré que je valide toujours tes recommandations et les avis d'expert ainsi que les commit et push si les conditions le permettent donc ne me sollicite pas ») :

| Constante | Avant | Après |
|---|---|---|
| `_CUT_NEAR_PASSER` (0,5 / 1 / 1,5 / 2 / 6 m) | 0,72 / 0,23 / 0,07 / 0,03 / 0,005 | 0,77 / 0,24 / 0,077 / 0,028 / 0,004 |
| `_CUT_ON_PATH` (1 à 6 m) | 0,43 / 0,25 / 0,12 / 0,07 / 0,03 / 0,02 | 0,42 / 0,28 / 0,16 / 0,088 / 0,060 / 0,038 |
| `_CUT_NEAR_RECEIVER` (1 / 2 m), nouvelle | — | 0,048 / 0,031 |
| `CUT_SHADOW`, nouvelle | — (1) | 0,8 |
| `UNFORESEEN_CUT` | 0,01 | 0,0085 |
| `_MISS_NOT_LOST` (< 10 m / au-delà) | 0,85 / 0,69 | 0,69 / 0,92 |
| `RECEIVER_CATCH_MPS` | 0,8 | 0,8 (remesurée, non discriminante) |

**Code** (`v2engine/possession.py`) : tables et constantes ci-dessus ; `_cut_chance` compte l'adversaire au-delà du receveur, près de lui ; `pass_success_probability` trie les coupes et applique l'ombre ; commentaire périmé (`pass_difficulty`) corrigé.

**Contrôle** (indices 200 à 299, chance du code relevée, `L38b-controle.txt`), passes au sol (130 314) : **1 tranche sur 7 hors** de l'intervalle ([0 ; 0,5[ : 0,350 évaluée, 0,387 non perdue, 2 545 passes) ; écart global − 0,18 point. Avec les 1 504 passes en l'air : 2 tranches hors, les ballons en l'air étant évalués sans la retombée disputée (`decision.LONG_BALL_WON`, voulu : centres évalués 0,975, gardés 0,574).

**Série appariée de 100 matchs** (avant : `L29-apres-100.json`, même moteur que `main` `c85cddb`, même machine ; après : `L38b-apres-100.json` ; `L38b-comparaison.txt`) : passes réussies 84,88 → 84,99 % ; écart évaluée / non perdue de l'indicateur − 1,21 → **− 0,39 point** (A1 : sous 0,5) ; passes longues réussies 66,3 → 66,2 % ; part de passes longues 3,9 → 4,5 % ; passes de première 195 → 189 par match ; longs ballons du gardien en jeu 2,1 → 3,6 par match, gardés 39,0 → 43,1 % (A3) ; buts 5,17 → 5,52 (± 0,62, bruit).

**Tests** : `test_v2engine_difficulte.py` (valeurs des tables, ombre, tranche près du receveur) ; `test_v2engine_possession.py` (référence bit à bit de `_cut_chance` avec la tranche près du receveur) ; `test_v2engine_relance_longue.py` : chute d'une relance longue sur le point tiré au niveau de `match` (facultatif de l'expert au `L38a`), part de longs ballons du défenseur sous pressing 0,25 → 0,10 (12,8 % mesurés : sa passe longue au sol vers l'avant-centre, ratée moins souvent perdue, vaut mieux que le ballon en l'air) ; `test_v2engine_garde_probabiliste.py` : exception (passe, 99, facile) à 0,008 (0,85 % de perte, la coupe imprévue mesurée) ; `test_v2engine_troisieme_homme.py` : A0 déplacé de (18, 28) à (19, 30), à 5,6 m de la ligne vers B (à 4,1 m, sa coupe remesurée 0,06 faisait tomber la passe vers B sous la conduite : la scène ne mesurait plus la lecture). Suite complète (PC, parallèle) : **4 178 passés, 5 ignorés** (NLG), 3 min 29. Déterminisme : empreintes identiques sur deux exécutions de trois matchs (`L38b-empreintes.txt`).

**Réserves du `L38a` :** A1 écart de calibration résolu (− 0,39) ; passes longues réussies 66,2 %, au-dessus du repère réel (50 à 60 %) : c'est l'exécution qui les réussit, la chance évaluée les décrit juste (longues au sol : 0,829 évaluée, 0,833 non perdue) ; à reprendre par la physique de la passe longue, hors de ce ticket. A2 jeu de première − 6 par match (évaluée 0,893, non perdue 0,885). A3 longs ballons du gardien plus nombreux et mieux gardés. Écart restant : passes très risquées (sous 0,5) sous-évaluées de 3,7 points ; ballons en l'air hors du périmètre (retombée disputée).

**Durée :** estimée 3 h (180 min), réelle environ 2 h (120 min, non chronométrée, estimée après coup) : − 33 %. Cause : sonde et analyse reprises du `L38a` et du `18j` ; l'ajustement par vraisemblance a convergé du premier coup ; série « avant » reprise du `L29` (même moteur).

## Comments

- 07/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS ; QC REFUSÉ (critère 2 tenu sur les passes au sol seulement : 2 tranches hors avec les 1 504 ballons en l'air, périmètre non accepté).
  - A1 (réserve) : `_MISS_NOT_LOST`, ajusté au sol, s'applique aussi aux ballons en l'air (0,69 → 0,92 sans mesure) : part non perdue propre aux ballons en l'air, au `L39` ou au `15b`.
  - A2 (réserve) : longs ballons du défenseur sous pressing 45,5 → 31,4 → 12,8 %, seuil du test 0,25 → 0,10 : indicateur du jeu long des centraux sous pressing, confronté à un repère réel, avant tout nouvel abaissement.
  - A3, A4 (facultatifs) : scène du troisième homme adaptée ; tranche [0 ; 0,5[ sous-évaluée de 3,7 points.
  - Propriétaire, 07/12/2026, réponse à la question « Acceptes-tu que le critère porte sur les passes au sol, ainsi que ces 2 réserves ? » : « Oui, sol + réserves (Recommandé) ».
- 07/12/2026, passage 2 : QC VALIDÉ (périmètre accepté) ; expert APPROVED_WITH_RESERVATIONS, rapport repris sous l'empreinte correcte des 10 fichiers (15c4e192… ; la première, 7ea90b22…, ne couvrait par erreur de commande que `L38b-empreintes.py`, diff revu identique) ; clôture VALIDÉ, réserves A1 et A2 acceptées par le propriétaire (mots ci-dessus).

- 06/12/2026, à la clôture du `L38a` (réserves de l'expert, à reprendre ici) : passes longues réussies 66,0 % (58,7 avant) à confronter au repère réel (50 à 60 %) ; écart chance évaluée / non perdue à ramener sous 0,5 point (1,2 après le `L38a`) ; part du jeu de première (14,7 % des passes) et passes par match (+ 4 %) ; longs ballons du gardien gardés (36,4 %) ; pouvoir discriminant de la zone du receveur (0,8 m/s mal déterminé) ; commentaire périmé `possession.py:129` (`pass_difficulty`) ; test de chute d'un ballon aérien sur le point tiré au niveau de `match`.
