# 56: Chance de but face au réel et effet d'un défenseur proche : diagnostic avant correction

**Chantier :** `v2-realisme` (demande du propriétaire du 03/12/2026 : « Crée le 56 et finalise le puis enchaine automatiquement sur le suivant », réserves A1 et A2 du `55`). **Priorité :** P2. **Catégorie :** mesure (outil de relevé, moteur inchangé).

**Constat (`54`, `55`, moteur actuel, 100 matchs, PC) :** 5,46 buts par match (repère 2 à 3,5) ; 15,98 tirs par équipe (repère 8 à 15) ; conversion 17,1 % ; 23,0 % des tirs hors de la surface (repère 31,7 %). Les buts suivent la chance que le moteur annonce (0,96), mais c'est une cohérence interne (réserve A1 du `55`) : rien ne dit que cette chance soit réaliste. Près du but, le porteur avance à 96 % de sa vitesse du milieu ; l'effet d'un défenseur proche placé devant lui n'est pas mesuré (réserve A2 du `55`).

**Repère réel sourcé (R-conv) :** Premier League 2024-25, Opta : les tirs dans la surface sont convertis à 14,7 %, ceux de hors de la surface à 4,2 % (coups francs directs compris) ; 31,7 % des tirs hors de la surface (Opta Analyst, « Premier League 2024-25 shot data », mars 2025, https://theanalyst.com/articles/premier-league-2024-25-shot-data ; même source que le repère R1). Ordre de grandeur cohérent : 15,2 % dans la surface et 3,5 % hors de la surface sur dix ans (Sky Sports), conversion moyenne de la Premier League 10,9 % depuis 2003 (Opta).

**Hypothèses :**
- **(c) Chance de but trop généreuse** : à zone égale (dans ou hors de la surface), le moteur convertit nettement plus que le réel.
- **(a') Défenseur proche sans effet** : un défenseur placé dans le couloir du but à 5 m au plus du porteur ne ralentit pas sa progression vers le but.

**What to build :**
1. **Conversion par zone** (relue dans le relevé du `54`, `mesures/54-actuel.json`, 100 matchs, tirs penaltys compris comme chez Opta) : dans la surface, hors de la surface, au total, avec IC 95 % par match, face à R-conv.
2. **Décomposition de l'excès de buts** : buts par match qu'auraient donnés les tirs du moteur (nombre et zone) convertis aux taux réels par zone ; part de l'excès due au nombre de tirs, à leur zone, et à la conversion par zone.
3. **Défenseur proche** (nouveau relevé, 100 matchs) : à chaque décision de conduite, défenseur de champ dans le couloir du but à 5 m au plus (distance retenue, proposée à la réserve A2 du `55`) ; progression vers le but jusqu'à la décision suivante du même porteur (au plus 0,6 s plus tard), en m/s, selon la zone (30 derniers mètres, milieu), avec et sans défenseur proche.
4. **Lecture du code** : comment `shooting.occasion_quality` (et `neutral_xg`) fixe la chance de but selon la distance, l'angle, la pression et le gardien ; ce qui peut la rendre trop haute.
5. **Conclusion chiffrée** et ticket de correction (`57`) proposé, avec ses constantes.

**Attributs :** Finishing, Long Shots, Composure (tir), Reflexes, Handling (gardien), Dribbling, Pace (conduite), Positioning, Tackling (défense), lus, pas modifiés.

**Blocked by :** `55` (livré). **Bloque :** la correction (`57`), puis la reprise du `52b`.

**Status:** livré (03/12/2026), validé expert + QC

## Seuils de mesure (validés par le propriétaire le 03/12/2026, consigne permanente : « Considéré que je valide toujours tes recommandations et les avis d'expert »)

| Mesure | Seuil |
|---|---|
| (c) chance de but trop généreuse | conversion dans la surface au moins 1,25 fois R-conv (18,4 %) avec IC 95 % par match au-dessus de 14,7 %, ou hors de la surface au moins 1,25 fois (5,25 %) avec IC au-dessus de 4,2 % |
| Décomposition | buts attendus aux taux réels par zone, appliqués aux tirs du moteur ; informatif, sans seuil |
| (a') défenseur proche sans effet | dans les 30 derniers mètres, vitesse de progression avec un défenseur barrant à 5 m au plus d'au moins 80 % de celle sans défenseur barrant à 5 m (IC 95 % du rapport) |
| Intervalles | rééchantillonnage des matchs (2 000 tirages, graine sha256 fixe) |
| Échantillon | conversion : relevé du `54` (100 matchs) ; défenseur proche : 100 matchs de Ligue 1, graines d'audit, PC, `--processus 10` |
| Moteur inchangé | mêmes empreintes avec et sans relevé (test sur 8 min de jeu) |

## Estimation

| Poste | Durée |
|---|---|
| Analyse (repère réel, lecture de `occasion_quality`) | 25 min |
| Développement (conversion par zone, décomposition, défenseur proche) | 45 min |
| Tests (scène construite, moteur inchangé) | 20 min |
| Intégration et vérifications (relevé, rapport, ticket de correction) | 30 min |
| **Total (travail effectif)** | **2 h** |

Confiance : moyenne. Découpage : non nécessaire (2 h). Temps machine, non compté : relevé de 100 matchs (environ 21 min, PC, 10 processus), suite complète (environ 2 min 30).

## Résultats (PC, 03/12/2026)

### 1. Conversion par zone (relevé du `54`, `mesures/54-actuel.json`, 100 matchs ; `mesures/56-conversion.txt`)

| Mesure | Moteur (IC 95 % par match) | Repère R-conv | Rapport |
|---|---|---|---|
| Conversion dans la surface | 19,3 % [17,8 ; 20,8] | 14,7 % | 1,31 |
| Conversion hors de la surface | 9,7 % [7,4 ; 12,1] | 4,2 % | 2,30 |
| Conversion totale | 17,1 % [15,8 ; 18,4] | 10,9 % (moyenne PL) | 1,57 |
| Part des tirs hors de la surface | 23,0 % | 31,7 % | — |
| Tirs par équipe et par match | 15,98 | 8 à 15 | — |

**(c) retenue** : dans la surface, 1,31 fois le repère, IC entièrement au-dessus de 14,7 % ; hors de la surface, 2,30 fois, IC au-dessus de 4,2 %. Les deux zones dépassent le seuil, l'écart relatif est le plus fort hors de la surface.

### 2. Décomposition de l'excès de buts (buts sur tir par match)

| Étape | Buts par match |
|---|---|
| Moteur | 5,46 |
| Mêmes tirs (nombre, zone), taux réels par zone | 3,93 |
| Même nombre de tirs, taux réels et répartition réelle des zones | 3,63 |

Sur l'excès de 5,46 − 3,63 = 1,83 but par match par rapport à des tirs aussi nombreux mais convertis comme au réel : **1,53 vient de la conversion à zone égale**, 0,29 de la répartition des zones (le moteur tire plus près du but, ce qui convertit mieux). Le reste de l'écart au repère de 2 à 3,5 buts vient du nombre de tirs (16 par équipe, au-dessus de la borne de 15) : même convertis au réel, ces tirs donneraient 3,6 buts par match.

**Conversion par distance au centre du but** (même relevé, lecture complémentaire, sans IC) :

| Distance | Part des tirs | Conversion | xG neutre moyen |
|---|---|---|---|
| 0 à 8 m | 14,8 % | 28,1 % | 0,311 |
| 8 à 12 m | 21,0 % | 22,8 % | 0,213 |
| 12 à 16 m | 31,1 % | 15,4 % | 0,143 |
| 16 à 20 m | 21,6 % | 11,3 % | 0,078 |
| 20 à 25 m | 7,9 % | 9,5 % | 0,056 |
| 25 à 30 m | 3,6 % | 4,3 % | 0,061 |

Les tirs hors de la surface du moteur sont proches (distance médiane 19,8 m) : peu de frappes lointaines. Au-delà de 16 m, la conversion dépasse nettement l'xG neutre (11,3 % contre 7,8 % d'xG neutre moyen, 9,5 % contre 5,6 %) : les tireurs réels y font mieux que le tireur neutre, ou les gardiens réels moins bien que le gardien neutre. Le `57` devra le vérifier avant de toucher aux constantes communes.

### 3. Défenseur proche (nouveau relevé, 100 matchs, graines d'audit, `--processus 10`, 29,4 min ; `mesures/56-defenseur.txt`, `mesures/56-releve.json`)

Vitesse de progression vers le but entre deux décisions du même porteur (m/s, IC 95 % par match) :

| Zone | Avec défenseur barrant à 5 m | Sans | Rapport | Part des pas avec défenseur |
|---|---|---|---|---|
| 30 derniers mètres | 1,93 [1,89 ; 1,96] (n = 13 796) | 2,66 [2,59 ; 2,74] (n = 5 895) | **0,72 [0,70 ; 0,74]** | 70,1 % |
| Surface | 1,69 [1,63 ; 1,75] (n = 4 158) | 1,87 [1,65 ; 2,10] (n = 705) | 0,90 (calculé, sans IC) | 85,5 % |
| Milieu (35-70 m) | 2,00 [1,98 ; 2,02] (n = 27 172) | 2,36 [2,34 ; 2,39] (n = 14 813) | 0,85 [0,84 ; 0,86] | 64,7 % |

**(a') écartée** : dans les 30 derniers mètres, un défenseur barrant à 5 m ralentit le porteur à 72 % de sa vitesse sans défenseur, IC entièrement sous le seuil de 80 %. Le défenseur proche a donc un effet, plus fort qu'au milieu (0,85). Dans la surface, l'effet paraît plus faible (0,90) mais l'échantillon sans défenseur est petit (705 pas, IC large) : à ne pas conclure. Le constat du `55` (96 % de la vitesse du milieu près du but) s'explique par le mélange : près du but, le porteur avance plus vite quand il est libre (2,66 contre 2,36 m/s au milieu).

### 4. Lecture de `shooting.occasion_quality`

Depuis le `05e`, la chance de but est calculée par les lois physiques de la résolution du tir (`_aimed`, `_flight_shares`), pas par une table :
- le tireur vise à 2,5 m d'un poteau (`AIM_INSIDE_POST_M`), côté tiré à pile ou face ; le ballon s'écarte de la visée selon une loi normale d'écart angulaire `SHOT_ERROR_SIGMA_RAD` = 0,18 rad (10°) pour un tireur moyen, agrandi par la pression (gain 1,0) et réduit par la note ;
- il marque s'il passe entre les poteaux et sous la barre (visée à 1 m), hors de la portée du gardien au moment où il passe à sa hauteur : portée debout 1 m, puis plongeon à 6 m/s après 0,30 s de réaction, jusqu'à 2,8 m ;
- chaque défenseur de champ placé devant contre le tir à 60 % (`BLOCK_CHANCE`) s'il passe à sa portée et sous son plafond ;
- `neutral_xg` applique la même loi avec des notes neutres.

Ce qui peut rendre la chance trop haute :
- **Hors de la surface** (rapport 2,30) : l'écart du ballon est un angle fixe, donc l'erreur en mètres croît avec la distance, mais rien d'autre ne pénalise la frappe lointaine (puissance ou précision moindres d'une frappe de 25 m). Le gardien gagne du temps de vol, plafonné par sa portée maximale de 2,8 m : visée à 2,5 m du poteau, soit environ 1,2 m du centre, le gardien doit couvrir peu. Les recalages du `05h` et du `05l` visaient la part des cadrés arrêtés (81 % hors de la surface, repère 85 %), pas la conversion. La part de tirs cadrés (32 %, `35b`) a été calée sur l'ensemble des tirs, à une époque où la répartition des distances était différente.
- **Dans la surface** (rapport 1,31) : la part des cadrés arrêtés y a été calée à 58,5 % (repère environ 60 %), donc l'excès vient plutôt du cadrage (trop de tirs cadrés de près) ou de tirs pris dans des situations trop favorables (peu de pression, défenseurs absents de la ligne de tir).
- La décision de tirer n'est pas en cause ici : les buts suivent la chance annoncée (0,96, `55`) ; c'est la chance elle-même qui est trop haute.
- Le tireur neutre de l'xG a 60 en Finishing et Long Shots (`attributes.player_attribute`, défaut 60) ; les tireurs réels du moteur sont souvent mieux notés, ce qui peut expliquer la conversion au-dessus de l'xG neutre au-delà de 16 m (exposant de note `SHOOTER_SKILL_EXPONENT` = 0,5).

## Conclusion

- **(c) retenue** : le moteur convertit 1,31 fois le réel dans la surface et 2,30 fois hors de la surface. À nombre de tirs égal, cette conversion explique 1,53 des 1,83 but par match d'excès sur un match converti au réel ; la répartition des zones 0,29.
- **(a') écartée** : un défenseur proche ralentit le porteur (0,72 dans les 30 derniers mètres). La défense de la surface n'est pas la cause principale.
- Le reste de l'excès vient du nombre de tirs (16 par équipe) : à reprendre après la conversion, puisque la décision de tirer lit la chance de but (une chance plus basse fera tirer moins souvent).
- Incertain : la part de l'excès qui vient des notes des tireurs (conversion au-dessus de l'xG neutre au-delà de 16 m) et celle qui vient de la loi physique commune (écart, visée, gardien). Repère réel par distance non relevé ici.

**Ticket suivant proposé : `57`, chance de but par distance face au réel, correction.**
1. Diagnostic court : conversion par tranche de distance avec le tireur réel et le tireur neutre (même tir rejoué), pour séparer notes et loi commune ; repère réel par distance sourcé.
2. Correction de la loi commune, grille hors ligne sur des tirs du banc : leviers candidats, dans l'ordre, l'écart du tir qui croît avec la distance (`SHOT_ERROR_SIGMA_RAD` ou un terme de distance), la visée (`AIM_INSIDE_POST_M`), le plongeon du gardien (`KEEPER_DIVE_MPS`). Constantes chiffrées proposées au début du `57`, avant le code.
3. Critères proposés : conversion dans la surface 14,7 % ± 2 points, hors de la surface 4,2 % ± 1,5 point (IC 95 % par match recoupant ces bornes), part des cadrés arrêtés gardée près de 60 % et 85 %, buts par match en baisse mesurée sur 100 matchs.

## Acceptance criteria

- [x] Seuils de mesure validés avant le code
- [x] Moteur inchangé (mêmes empreintes avec et sans relevé, `test_engine_unchanged_and_defender`)
- [x] Conversion par zone face au repère réel sourcé, avec IC 95 % par match
- [x] Décomposition de l'excès de buts
- [x] Vitesse de progression avec et sans défenseur proche, avec IC 95 % du rapport
- [x] Lecture de `occasion_quality` résumée
- [x] Conclusion chiffrée et ticket de correction proposé
- [x] Suite complète passée, compte comparé à l'attendu (PC, en parallèle, 3 min 25 : 3 958 passés, 5 ignorés, soit 3 954 + 4 tests ajoutés)

## Durée

Estimé 2 h ; réel environ 2 h 05 (+ 4 %), non chronométré, estimé après coup. Temps machine hors total : relevé de 100 matchs (29,4 min), suite complète (3 min 25).

## Comments

- **03/12/2026, passage 1** : expert APPROVED_WITH_RESERVATIONS, QC VALIDÉ, clôture VALIDÉ (base `576ebb5`, fichiers `scripts/mesure_chance_de_but.py`, `tests/test_mesure_chance_de_but.py`).
  - Réserve A1 : la table de conversion par distance et la distance médiane (19,8 m) ne sont produites par aucun outil livré ; condition reportée sur le `57` : les produire par un outil versionné et testé (conversion, xG neutre, tireur réel contre tireur neutre) avant de choisir un levier.
  - Facultatifs : A2, le défenseur proche est une association sous biais de survie (pas avec perte exclus) et de confusion, qui tire le rapport vers le haut, la conclusion tient ; A3, regroupement des pas par nom seul, conversion totale comparée à 10,9 % plutôt qu'à 11,4 % (R-conv à la répartition réelle), sans effet sur la conclusion.
  - QC, mineurs : pourcentage et fraction mélangés dans la table par distance (corrigé) ; PLAN_V2 écrit « livré » avant la clôture (commité seulement après).
  - Réserve A1 acceptée par la consigne permanente du propriétaire du 03/12/2026 : « Considéré que je valide toujours tes recommandations et les avis d'expert ainsi que les commit et push si les conditions le permettent donc ne me sollicite pas ».