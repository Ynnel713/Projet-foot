# 46: Renoncer à la passe après la rotation quand l'adversaire apparaît

**Chantier :** `v2-realisme` (demande du propriétaire du 03/12/2026 : « lance le ticket de correction des passes après rotation » ; ticket proposé n° 1 du `45`). **Priorité :** P1. **Catégorie :** décision.

**Constat (`45`, 100 matchs, PC) :** 7,4 % des passes au sol sont contrées dans les 0,3 s (92 par match, 0,57 but encaissé par match dans les 15 s). 65 % partent après une rotation du porteur (10,4 % de ces passes sont contrées, 4,8 % sans rotation). Dans 93 % de ces cas, l'adversaire qui contre était hors du champ de vision du passeur à la décision. Le porteur décide dos ou de côté, se tourne vers sa passe (0,1 s environ), se retrouve face à l'adversaire et frappe quand même.

**Cause dans le code :** à la décision, `match` garde dans `ball.pending` la chance de la passe calculée **aux vraies positions**. Après la rotation, `decision.lane_closed_during_turn` ne fait renoncer que si la chance réelle est passée sous `OPEN_LANE_PROBABILITY` (0,7) en perdant au moins `LANE_CLOSED_DROP` (0,3) depuis cette chance. Un adversaire déjà placé, que le porteur ne voyait pas, ne fait rien chuter : la passe part. Or le porteur, lui, a choisi sur ce qu'il percevait (`seen_opponents`, ticket `08d`).

**Vérifié au lancement (03/12/2026, PC, relevé du `45`, JSON local) :**
- **Réserve A2 du `45`** : sur les 5 556 passes contrées classées « perception », 89 % (4 925) sont mal perçues (adversaire hors du champ, absent de la mémoire ou en mémoire à une position fausse ou ancienne : coût perçu sous la moitié du coût réel) ; 11 % (631) étaient hors du champ mais bien en mémoire, donc choisies en connaissance du risque. La correction vise bien les premières ; les secondes continueront de partir (référence perçue proche de la réelle).
- **Réserve A4 du `45`, marge** : sur les 4 659 passes contrées « perception » après rotation, la chance perçue à la décision moins la chance réelle à la frappe vaut 0,58 en médiane, et la chance réelle à la frappe 0,17 en médiane. Avec les seuils actuels (0,3 et 0,7), le porteur renoncerait à **67 %** de ces passes (3 117, 31 par match) ; avec 0,2, 71 % ; avec 0,1, 76 %. Baisser le seuil n'apporte presque rien : **les constantes actuelles sont gardées**.

**What to build (règle à valider par le propriétaire) :**
- **R1** : la chance gardée à la décision pour juger la ligne après la rotation est **celle que le porteur croyait** : `pass_success_probability` sur les adversaires qu'il perçoit (`seen_opponents`), et non plus sur leurs vraies positions. Sans mémoire de perception (scènes de test), elle reste calculée aux vraies positions, comme aujourd'hui.
- Inchangés : `lane_closed_during_turn` et ses deux seuils (`OPEN_LANE_PROBABILITY` 0,7, `LANE_CLOSED_DROP` 0,3) ; la chance « après la rotation » reste aux vraies positions (la ligne de passe est alors devant lui, dans son champ de vision) ; s'il renonce, il redécide déjà tourné, comme aujourd'hui ; relance longue en l'air : pas de ligne à fermer, elle part.
- Effet attendu : une passe jugée sûre sur ce qu'il voyait, et qu'il découvre coupée en se retournant, est abandonnée ; une passe risquée choisie en connaissance de cause part toujours.

**Attributs :** aucun nouveau. La perception (Vision, Anticipation, mémoire du `08b`) décide déjà de ce qu'il croit ; la correction la rend cohérente avec le renoncement.

**Blocked by :** `45` (livré). **Bloque :** rien. **À articuler avec :** recalibrage de `_CUT_NEAR_PASSER` entre 1 et 1,5 m (ticket proposé n° 2 du `45`, à faire après celui-ci, réserve A3 : comparer à `_cut_chance`).

**Status:** livré (03/12/2026), validé expert + QC (critère « pertes au contact » manqué et réserves A1 et A2 acceptés par le propriétaire)

## Critères chiffrés (validés par le propriétaire le 03/12/2026 : « Je valide », règle R1 comprise)

| Mesure | Avant (PC) | Critère |
|---|---|---|
| Scène : adversaire dans l'axe, hors du champ et absent de la mémoire à la décision | — | après la rotation, la passe est abandonnée |
| Scène : adversaire dans l'axe, vu à la décision (risque connu) | — | la passe part (inchangé) |
| Passes au sol contrées au départ (relevé `45`, 100 matchs) | 7,4 % | ≤ 5,5 % |
| Passes au sol contrées après une rotation | 10,4 % | ≤ 6 % |
| Passes au sol perdues | 20,0 % | en baisse |
| Passes abandonnées après la rotation, par match (`bench_series`) | à relever (environ 16 au `07e`) | relevé et signalé, pas de critère |
| Buts par match (`bench_series`, 100 matchs appariés) | 5,57 | pas de hausse significative (intervalle) |
| Pertes en conduite et pendant la rotation | à relever | pas de hausse significative |
| Déterminisme, suite, V1 | — | mêmes empreintes sur deux exécutions à graine fixée ; suite au compte attendu ; V1 inchangée |

## Estimation

| Poste | Durée |
|---|---|
| Analyse (chance gardée à la décision, perception, redécision après la rotation) | 20 min |
| Développement (R1 dans `match`) | 20 min |
| Tests (deux scènes ; test existant de `test_v2engine_reorientation.py` gardé) | 30 min |
| Intégration et vérifications (séries avant/après, relevé `45` après, rapport) | 50 min |
| **Total (travail effectif)** | **2 h** |

Confiance : moyenne. Hypothèses : changement limité à la chance gardée dans `ball.pending` (`match`) ; « avant » du relevé `45` repris tel quel (même révision `0faebd0`). Temps machine, non compté : `bench_series` avant (worktree de `0faebd0`) et après, 100 matchs chacune, environ 10 min ; relevé `45` après, environ 12 min ; suite complète, environ 2 min ; PC.

## Réalisé (03/12/2026, PC)

- R1 dans `v2engine/match.py` (pas du porteur, rotation) : la chance gardée dans `ball.pending` est calculée sur `seen_opponents` (adversaires perçus) ; sans mémoire de perception, aux vraies positions comme avant. `lane_closed_during_turn` et ses seuils inchangés.
- Tests `tests/test_v2engine_rotation_perception.py` (3) : adversaire caché découvert après la rotation, la passe est abandonnée ; adversaire vu à la décision, la passe risquée part ; chance gardée haute ou basse selon ce qu'il perçoit. Sans R1, les deux scènes visées échouent (vérifié en retirant la modification). Tests existants de `test_v2engine_reorientation.py` inchangés et verts.
- Séries : `bench_series` 100 matchs avant (worktree de `0faebd0`) et après, `.scratch/v2-realisme/mesures/46-avant-100.txt`, `46-apres-100.txt`, comparaison `46-comparaison.txt` ; relevé `45` après, `46-passes-contrees-apres.txt` (avant : `45-passes-contrees.txt`, même révision de base). JSON locaux.

## Résultats (100 matchs appariés, PC)

| Mesure | Avant | Après | Critère |
|---|---|---|---|
| Scènes (caché : abandonnée ; vu : part) | — | conformes | tenu |
| Passes au sol contrées au départ (relevé `45`) | 7,4 % (92 par match) | **5,1 %** (62 par match) | ≤ 5,5 % : tenu |
| Passes au sol contrées après une rotation | 10,4 % | **5,4 %** | ≤ 6 % : tenu |
| Passes au sol perdues | 20,0 % | **17,5 %** | en baisse : tenu |
| Passes abandonnées après la rotation, par match | 17,3 | **80,3** (13 % des passes jugées après la rotation) | relevé |
| Buts par match | 5,57 | 6,01 ; écart + 0,44 [− 0,23 ; + 1,11] | pas de hausse significative : tenu (tendance à la hausse) |
| Pertes de balle au contact (tacle, conduite, rotation), par match | 26,5 | 28,9 ; écart + 2,35 [+ 0,90 ; + 3,80] | pas de hausse significative : **manqué** |
| Déterminisme, suite, V1 | — | mêmes empreintes sur deux exécutions (match 3, 20 min) ; 3 916 passés, 5 ignorés (NLG), 1 min 44, PC = 3 913 + 3 ; V1 inchangée | tenu |

Autres écarts significatifs : pertes de balle 282 → 247 par match (− 36) ; passes réussies 81,2 → 83,6 % ; passes 1 325 → 1 288 par match ; conduite choisie 37,9 → 38,6 % des décisions ; tirs par équipe 15,1 → 16,8 (+ 1,7 [+ 0,9 ; + 2,4]), surtout après une conduite ; buts encaissés après un renoncement 0,49 → 0,64 (non significatif). Buts après une passe contrée 0,57 → 0,47 par match. Passes contrées restantes : perception 40 %, chiffrage 29 % (sujet du recalibrage de `_CUT_NEAR_PASSER`), bruit de décision 24 %.

**Lecture.** La correction fait ce qui était visé : le porteur qui découvre l'adversaire en se retournant renonce, les passes contrées baissent d'un tiers et l'équipe perd 36 ballons de moins par match. Elle renonce plus souvent que prévu (63 abandons de plus pour 31 contres évités) : une partie des passes abandonnées auraient été interceptées plus loin ou réussies. Le porteur redécide déjà tourné et conduit plus souvent, d'où 2,4 pertes au contact de plus par match (+ 9 %) et davantage de tirs après une conduite. Les buts ne montent pas de façon significative.

**Durée :** estimée 2 h ; réelle environ 1 h 50 de travail effectif (− 8 %). Temps machine : séries de 100 matchs avant et après (environ 10 min chacune), relevé `45` après 12,2 min, suite 1 min 44.

## Comments

- 03/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ ; clôture VALIDÉ. Critère « pertes au contact » manqué accepté par le propriétaire (« J'accepte, clôture ») ; réserves A1 et A2 acceptées (« J'accepte A1 et A2 »).
  - A1 (réserve) : pertes au contact + 2,35 par match [+ 0,90 ; + 3,80] (+ 9 %), conduites plus fréquentes après un renoncement ; à suivre au recalibrage de `_CUT_NEAR_PASSER` et dans tout travail sur la décision après renoncement.
  - A2 (réserve) : renoncements au-delà du gain (+ 63 abandons par match pour environ 31 contres évités) ; tirs + 1,7 par équipe, buts + 0,44 non significatif. Correctif possible si la hausse des buts se confirme : n'abandonner que sous une chance réelle donnée (par exemple 0,5), constante produit à soumettre au propriétaire.
  - A3 (facultatif) : le troisième test compare des chances absolues (> 0,9), fragile après le recalibrage de `_CUT_NEAR_PASSER` ; le comparer à `LANE_CLOSED_DROP`.
  - À surveiller (expert) : buts et tirs après conduite aux prochaines séries ; part des passes abandonnées après la rotation (13 %).
  - QC, réserves non bloquantes : mêmes points de suivi ; fins de ligne non vérifiées.
