# 57a: Tirs par distance : part des notes des tireurs et part de la loi commune du tir, diagnostic avant correction

**Chantier :** `v2-realisme` (suite du `56`, demande du propriétaire du 03/12/2026 : « Crée le 56 et finalise le puis enchaine automatiquement sur le suivant » ; condition de la réserve A1 du `56`). **Priorité :** P2. **Catégorie :** mesure (outil d'analyse, moteur inchangé). Le `57` est découpé : `57a` diagnostic, `57b` correction chiffrée.

**Constat (`56`, PC, 100 matchs) :** conversion 19,3 % dans la surface (1,31 fois le repère Opta) et 9,7 % hors de la surface (2,30 fois). Une lecture non outillée (réserve A1 du `56`) laisse penser qu'au-delà de 16 m, la conversion dépasse nettement l'xG neutre (tireur et gardien moyens). Si c'est vrai, une partie de l'excès vient des notes des tireurs, et pas de la loi commune du tir (écart, visée, gardien). Le `57b` ne doit pas choisir de levier avant de le savoir.

**Repères réels :**
- R-conv : Opta Analyst, Premier League 2024-25, mars 2025, https://theanalyst.com/articles/premier-league-2024-25-shot-data :
  - conversion : 14,7 % dans la surface, 4,2 % hors de la surface (penaltys compris) ;
  - 31,7 % des tirs hors de la surface ;
  - distance moyenne de tir par équipe : 13,6 m (Brentford, la plus courte) à 16,07 m (Wolves, la plus longue).
- Conversion par tranche de distance : **repère sourcé non trouvé**. Ordres de grandeur rencontrés sans source primaire vérifiée (environ 7 % à 20 yards, 2 à 3 % à 30-40 yards) : non retenus comme seuil.
- Part des tirs cadrés arrêtés : environ 60 % dans la surface et 85 % hors de la surface (repère soccerment, déjà utilisé au `05l`).

**Hypothèses :**
- **(n) Notes des tireurs** : au-delà de 16 m, les tireurs du moteur marquent nettement plus que le tireur neutre placé au même endroit.
- **(l) Loi commune trop généreuse** : à tireur neutre, la chance de but annoncée (xG neutre) dépasse déjà le repère réel par zone.

**What to build :**
1. **Analyse versionnée** (`scripts/mesure_tirs_par_distance.py`, sur un relevé de `scripts.shot_calibration relever`, penaltys exclus), par tranche de distance (0-8, 8-12, 12-16, 16-20, 20-25, 25-30 m) et par zone (dans et hors de la surface), avec IC 95 % par match. Pour chaque tranche ou zone :
   - part des tirs et conversion ;
   - xG neutre moyen et chance annoncée moyenne (tireur réel) ;
   - buts sur xG neutre ;
   - part contrée, part cadrée parmi les tirs non contrés, part arrêtée parmi les tirs cadrés ;
   - note de tir moyenne.
2. **Distance moyenne de tir** face au repère Opta, et conversion hors penaltys face à R-conv.
3. **Conclusion** : part de l'excès venant des notes (buts sur xG neutre) et part venant de la loi commune (xG neutre face à R-conv) ; étape de la loi en cause (cadrage, arrêt ou contre), par zone ; constantes chiffrées proposées pour le `57b`.

**Attributs :** Finishing, Long Shots, Composure (tir), Reflexes, One on Ones (gardien) : lus, pas modifiés.

**Blocked by :** `56` (livré). **Bloque :** `57b` (correction), puis la reprise du `52b`.

**Status:** livré (04/12/2026), validé expert + QC

## Seuils de mesure (validés par la consigne permanente du propriétaire du 03/12/2026 : « Considéré que je valide toujours tes recommandations et les avis d'expert »)

| Mesure | Seuil |
|---|---|
| (n) notes des tireurs | au-delà de 16 m, buts sur xG neutre d'au moins 1,25 avec IC 95 % par match au-dessus de 1 |
| (l) loi commune trop généreuse | xG neutre moyen dans la surface d'au moins 1,25 fois 14,7 % (hors penaltys, comparaison indicative) ou hors de la surface d'au moins 1,25 fois 4,2 % |
| Cohérence | buts sur chance annoncée (tireur réel) entre 0,9 et 1,1 par zone ; sinon, signalé avant toute conclusion |
| Étape en cause | informative : part cadrée, part arrêtée (repères 60 et 85 %), part contrée, par zone |
| Intervalles | rééchantillonnage des matchs (2 000 tirages, graine sha256 fixe) |
| Échantillon | 100 matchs de Ligue 1, graines d'audit (début 0), PC, `--processus 10` |
| Moteur inchangé | aucun fichier de `v2engine/` modifié ; l'analyse lit un relevé JSON |

## Estimation

| Poste | Durée |
|---|---|
| Analyse (repère, lecture de `shot_calibration`) | 20 min |
| Développement (analyse par tranche, IC par match) | 40 min |
| Tests (lignes construites) | 20 min |
| Intégration et vérifications (relevé, rapport, constantes du `57b`) | 30 min |
| **Total (travail effectif)** | **1 h 50** |

Confiance : moyenne. Découpage : `57` découpé en `57a` et `57b`. Temps machine, non compté : relevé de 100 matchs (environ 30 min, PC, 10 processus), suite complète (environ 3 min 30).

## Résultats (PC, 04/12/2026)

Relevé `scripts.shot_calibration relever 100 --debut 0 --processus 10` (3 168 tirs hors penaltys, 26,0 min ; `mesures/57a-tirs.json`), analyse `scripts.mesure_tirs_par_distance` (`mesures/57a-analyse.txt`), rejeu des arrêts (`--rejeu`, `mesures/57a-rejeu.txt`). Mêmes matchs que le relevé du `54` (graines d'audit 0 à 99) : la conversion par zone est la même (dans la surface 18,7 % hors penaltys, 19,3 % penaltys compris au `56` ; hors de la surface 9,7 %).

**Vue d'ensemble :** 31,68 tirs par match hors penaltys ; distance moyenne de tir 13,85 m, dans la fourchette réelle par équipe (13,6 à 16,07 m) : le moteur ne tire pas de trop près.

### Par tranche de distance (IC 95 % par match)

| Distance | Tirs | Conversion | xG neutre | Chance annoncée | Buts / xG neutre | Contrés | Cadrés (non contrés) | Arrêtés (cadrés) | Note |
|---|---|---|---|---|---|---|---|---|---|
| 0-8 m | 473 | 28,1 % [24,0 ; 32,5] | 31,1 % | 31,9 % | 0,90 [0,79 ; 1,01] | 37,4 % | 79,4 % | 43,4 % | 67,1 |
| 8-12 m | 642 | 20,7 % [17,9 ; 23,7] | 21,3 % | 21,9 % | 0,97 [0,84 ; 1,11] | 31,8 % | 56,4 % | 46,2 % | 66,8 |
| 12-16 m | 994 | 15,4 % [13,3 ; 17,7] | 14,3 % | 15,6 % | 1,08 [0,94 ; 1,23] | 28,9 % | 47,4 % | 54,3 % | 67,8 |
| 16-20 m | 690 | 11,3 % [8,9 ; 13,5] | 7,8 % | 10,5 % | 1,45 [1,14 ; 1,74] | 17,2 % | 39,6 % | 65,5 % | 64,9 |
| 20-25 m | 252 | 9,5 % [6,0 ; 13,6] | 5,6 % | 8,2 % | 1,70 [1,14 ; 2,37] | 9,5 % | 29,4 % | 64,2 % | 62,8 |
| 25-30 m | 116 | 4,3 % [0,9 ; 8,5] | 6,1 % | 6,0 % | 0,71 [0,17 ; 1,32] | 10,3 % | 27,9 % | 82,8 % | 61,0 |

### Par zone

| Zone | Conversion | xG neutre (/ repère) | Buts / xG neutre | Buts / chance annoncée | Contrés | Cadrés (non contrés) | Arrêtés (cadrés), repère |
|---|---|---|---|---|---|---|---|
| Dans la surface | 18,7 % [17,2 ; 20,2] | 18,6 % (1,26) | 1,01 [0,94 ; 1,08] | 0,94 [0,88 ; 1,01] | 30,2 % | 54,3 % | **50,7 % [47,3 ; 53,7]**, repère 60 % |
| Hors de la surface | 9,7 % [7,4 ; 12,1] | 6,7 % (1,61) | 1,43 [1,12 ; 1,79] | 1,10 [0,86 ; 1,34] | 12,3 % | 33,5 % | **67,1 % [59,9 ; 73,9]**, repère 85 % |

### Verdicts

- **(n) retenue** : au-delà de 16 m, buts sur xG neutre 1,42 [1,17 ; 1,68] ; en deçà, 0,98 [0,91 ; 1,06]. Loin du but, les vrais tireurs face aux vrais gardiens marquent 1,4 fois plus que le tireur neutre face au gardien neutre. Ce n'est pas la note de tir seule : hors de la surface, la note moyenne (Long Shots) n'est que de 61,9, contre 60 au neutre. La chance annoncée (vrais joueurs) y vaut déjà 8,8 % contre 6,7 % d'xG neutre. L'écart vient donc des autres notes que la copie neutre ramène à 60 (Composure du tireur, notes du gardien) ; le relevé ne les sépare pas (hypothèse, non vérifiée).
- **(l) retenue** : xG neutre 1,26 fois R-conv dans la surface (comparaison indicative, penaltys exclus ici, compris dans le repère : l'écart réel est donc plus grand) et 1,61 fois hors de la surface.
- **Cohérence** : buts sur chance annoncée entre 0,9 et 1,1 dans les deux zones (0,94 et 1,10) : la résolution suit ce que la décision annonce.
- **Étape en cause : l'arrêt du gardien.** Il arrête 50,7 % des cadrés dans la surface (repère 60 %) et 67,1 % hors de la surface (repère 85 %), IC entièrement sous les repères. Au `05l`, le rejeu sur 596 tirs donnait 58,5 % et 81 % : les tickets suivants (élan du gardien `03f`, notes du gardien `03b1`, ballons au-dessus des mains `03b`, puissance de frappe) ont fait baisser la part arrêtée en match sans recalage (cause exacte non isolée). Avec les cadrages actuels et les parts arrêtées réelles, la conversion vaudrait environ 37,9 % × 40 % = 15,2 % dans la surface et 29,4 % × 15 % = 4,4 % hors de la surface, soit les repères.

### Rejeu hors ligne des arrêts (`--rejeu`, 1 139 tirs cadrés jugés)

Un tir cadré est compté arrêté si son écart au gardien est dans la portée au temps de vol jusqu'à lui (sans élan ni notes du gardien, sans ballons au-dessus de ses mains). Avec les constantes actuelles, le rejeu donne 52,3 % dans la surface (observé 50,7 %) et 73,1 % hors de la surface (observé 67,1 %) : c'est une approximation qui surestime l'arrêt de 1,6 et 6 points.

| Plongeon, réaction, portée max | Dans la surface | Hors de la surface |
|---|---|---|
| 6 m/s, 0,30 s, 2,8 m (actuel) | 52,3 % | 73,1 % |
| 6 m/s, 0,25 s, 2,8 m | 57,0 % | 81,9 % |
| 8 m/s, 0,30 s, 2,8 m | 54,7 % | 81,5 % |
| **8 m/s, 0,25 s, 2,8 m** | **60,9 %** | **86,1 %** |
| 10 m/s, 0,25 s, 2,8 m | 64,4 % | 86,6 % |
| 6 m/s, 0,20 s, 2,8 m | 63,7 % | 84,7 % |

La portée maximale ne joue presque pas (2,8 ou 3,2 m : au plus 2 points). Une fois retiré le biais du rejeu, plongeon 8 m/s et réaction 0,25 s visent environ 59 % et 80 % en match.

## Conclusion

- L'excès de buts sur tir vient d'abord de la **loi commune** (xG neutre 1,26 et 1,61 fois le réel), et dans cette loi de **l'arrêt du gardien**, trop faible dans les deux zones. Le cadrage n'est pas mis en cause par une mesure (pas de repère réel de part cadrée par zone trouvé).
- Loin du but, s'y ajoute un effet des **notes** (1,42 fois l'xG neutre au-delà de 16 m), qui ne vient pas de Long Shots ; à isoler seulement s'il reste un écart après le `57b`.
- Le nombre de tirs (31,7 par match hors penaltys) reste au-dessus du repère ; une chance de but plus basse devrait le faire baisser, puisque la décision de tirer la lit.

**Ticket suivant : `57b`, recalage du gardien sur la part arrêtée réelle.** Constantes proposées : `KEEPER_DIVE_MPS` 6,0 → 8,0 m/s et `KEEPER_REACTION_S` 0,30 → 0,25 s (gardien de référence ; Reflexes garde son effet autour, bornes de `KEEPER_REACTION_BOUNDS_S` inchangées), `KEEPER_DIVE_REACH_M` inchangée. Au `05h`, la réaction était passée de 0,25 à 0,30 s, quand les tirs partaient surtout de 25 à 30 m, ce qui n'est plus le cas (13,85 m en moyenne). Critères proposés pour le `57b` (100 matchs avant/après, PC) :
- part arrêtée des cadrés dans la surface d'au moins 56 %, hors de la surface d'au moins 78 % ;
- conversion dans la surface de 16 % au plus et hors de la surface de 6,5 % au plus ;
- buts par match en baisse, IC de la différence sous 0 ;
- `shot_calibration scenes` : chance évaluée dans l'IC du taux observé sur la grille ;
- aucune régression des autres indicateurs du `bench_series`.

## Acceptance criteria

- [x] Seuils de mesure validés avant le code
- [x] Moteur inchangé (aucun fichier `v2engine/` modifié)
- [x] Analyse par tranche de distance et par zone, versionnée et testée sur des lignes construites (condition de la réserve A1 du `56`)
- [x] Buts sur xG neutre au-delà de 16 m avec IC 95 % par match : verdict (n)
- [x] xG neutre face à R-conv par zone : verdict (l)
- [x] Étape de la loi en cause par zone (cadrage, arrêt, contre)
- [x] Conclusion chiffrée et constantes proposées pour le `57b`
- [x] Suite complète passée, compte comparé à l'attendu (PC, en parallèle, 3 min 56 : 3 961 passés, 5 ignorés, soit 3 958 + 3 tests ajoutés)

## Durée

Estimé 1 h 50 ; réel environ 1 h 40 (− 9 %), non chronométré, estimé après coup. Temps machine hors total : relevé de 100 matchs (26,0 min), suite complète (3 min 56).

## Comments

- **04/12/2026, passage 1** : expert APPROVED, QC VALIDÉ, clôture VALIDÉ (base `eb54014`, fichiers `scripts/mesure_tirs_par_distance.py`, `tests/test_mesure_tirs_par_distance.py`). Aucune réserve.
  - Facultatifs de l'expert : A1, PLAN_V2 écrit « livré » avant la clôture (commité seulement après) ; A2, verdict (l) à la limite dans la surface (1,265, IC [1,22 ; 1,31] fois le repère), critère du `57b` à poser sur la conversion hors penaltys ; A3, part de Composure et des notes du gardien dans l'écart au-delà de 16 m à trancher par neutralisation séparée si un écart subsiste après le `57b`.
  - À surveiller au `57b` (expert) : rejeu à confirmer en match sur 100 matchs appariés ; effet de Reflexes dans `KEEPER_REACTION_BOUNDS_S` (0,18 à 0,45 s) après baisse de la réaction de référence ; baisse du nombre de tirs à mesurer.
  - QC, non bloquants : cause de l'écart au-delà de 16 m présentée comme hypothèse ; repère d'arrêts de source secondaire (soccerment).