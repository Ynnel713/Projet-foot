# 47: Recalibrer le risque de coupe près du passeur

**Chantier :** `v2-realisme` (demande du propriétaire du 03/12/2026 : « lance le recalibrage du risque de coupe près du passeur » ; ticket proposé n° 2 du `45`). **Priorité :** P2. **Catégorie :** calibration (constante produit).

**Constat :** `45` puis `46` (100 matchs, PC) : il reste 5,1 % de passes au sol contrées au départ (62 par match) ; 29 % d'entre elles (18 par match, 0,18 but encaissé par match) touchées par un adversaire que la chance réelle ne comptait presque pas (« chiffrage »). La table `possession._CUT_NEAR_PASSER` (adversaire à 3 m au plus le long de la passe) a trois tranches d'écart à la trajectoire : 0,82 sous 0,5 m, 0,21 sous 1 m, **0,02 de 1 à 6 m d'un seul bloc** (ajustée au `18j`, 12/11/2026, sur 3 tranches seulement).

**Mesure au lancement (03/12/2026, PC, `main` après le `46`, 100 matchs, 120 706 passes au sol, `scripts.mesure_passes_contrees`, méthode du `18j` : part des adversaires premiers à toucher le ballon, par tranche d'écart à la frappe ; réserve A3 du `45` : comparé à la table elle-même, pas au coût marginal) :**

| Écart à la trajectoire | n | Premier au contact (toute la passe) | dans les 0,3 s | Table actuelle |
|---|---|---|---|---|
| 0-0,5 m | 964 | **0,716** | 0,715 | 0,82 |
| 0,5-1 m | 15 795 | **0,226** | 0,222 | 0,21 |
| 1-1,25 m | 9 277 | **0,083** | 0,078 | 0,02 |
| 1,25-1,5 m | 7 116 | **0,054** | 0,047 | 0,02 |
| 1,5-2 m | 9 494 | **0,027** | 0,020 | 0,02 |
| 2-3 m | 12 004 | **0,007** | 0,002 | 0,02 |
| 3-6 m | 23 032 | **0,003** | 0,000 | 0,02 |

Sur 1 à 6 m pris ensemble, 0,026 : la table est juste en moyenne mais mal répartie. Elle sous-estime d'un facteur 3 à 4 l'adversaire à 1-1,5 m de la trajectoire, juste hors de portée « évidente », et surestime d'un facteur 3 à 7 celui à plus de 2 m, que le ballon dépasse sans qu'il puisse réagir. Sous 0,5 m, 0,72 au lieu de 0,82 (n = 964, écart-type 1,5 point : significatif ; le `18j` n'avait que 115 cas). Données réelles : non trouvé (la table décrit le moteur).

**What to build (constante produit, à valider par le propriétaire) :**
- **C1** : `_CUT_NEAR_PASSER` passe de trois à cinq tranches, valeurs mesurées arrondies :

| Écart à la trajectoire (m) | Actuel | Proposé |
|---|---|---|
| < 0,5 | 0,82 | **0,72** |
| < 1,0 | 0,21 | **0,23** |
| < 1,5 | 0,02 | **0,07** |
| < 2,0 | 0,02 | **0,03** |
| < 6,0 | 0,02 | **0,005** |

- Inchangés : `_NEAR_PASSER_M` (3 m), `_CUT_ON_PATH`, `UNFORESEEN_CUT`, la physique du contact (seule la chance que la décision annonce change).
- Effet attendu dans le jeu : le porteur évite davantage la passe qui frôle un adversaire tout proche (1 à 1,5 m de la ligne), et ne s'interdit plus celle qui passe à 2 m ou plus d'un adversaire près de lui. Le renoncement après la rotation (`46`) se sert de la même chance.
- Réserve A3 du `46` : le troisième test de `tests/test_v2engine_rotation_perception.py` compare des chances absolues ; il est rendu robuste (écart à comparer à `LANE_CLOSED_DROP`).

**Attributs :** aucun.

**Blocked by :** `46` (livré). **Bloque :** rien.

**Status:** livré (03/12/2026), validé expert + QC (critère « passes contrées ≤ 4,5 % » manqué et réserves A1 à A3 acceptés par le propriétaire)

## Critères chiffrés (validés par le propriétaire le 03/12/2026 : « Je valide », table C1 comprise)

| Mesure | Avant (`main` après le `46`, 100 matchs, PC) | Critère |
|---|---|---|
| Table près du passeur, remesurée après (premier au contact par tranche) | voir ci-dessus | chaque tranche à ± 2 points de la valeur proposée, ou valeur ajustée et signalée |
| Passes au sol contrées au départ | 5,1 % | ≤ 4,5 % |
| Part « chiffrage » des passes contrées | 29 % | ≤ 15 % |
| Calibration de la chance réelle à la décision (gardées par tranche) | relevé `45` | pas dégradée (écart moyen aux tranches non accru) |
| Buts par match (`bench_series`, 100 matchs appariés) | 6,01 | pas de hausse significative |
| Pertes au contact par match (réserve A1 du `46`) | 28,9 | pas de hausse significative |
| Passes abandonnées après la rotation par match | 80,3 | relevé et signalé |
| Déterminisme, suite, V1 | — | mêmes empreintes sur deux exécutions ; suite au compte attendu ; V1 inchangée |

## Estimation

| Poste | Durée |
|---|---|
| Analyse (table, usages de la chance, mesure) | 15 min, déjà faite au lancement |
| Développement (C1 ; commentaire de la constante ; mesure fine ajoutée au relevé `45`, déjà faite) | 15 min |
| Tests (relevé ; test A3 du `46` ; tests de possession inchangés) | 25 min |
| Intégration et vérifications (série après, relevé après, rapport) | 45 min |
| **Total (travail effectif)** | **1 h 40** |

Confiance : moyenne. Hypothèses : la série « après » du `46` (`.scratch/v2-realisme/mesures/46-apres-100.json`, code identique à `main` `0805b01`) sert de série « avant » ; une seule série et un relevé à faire. Limite de la mesure : passes précises et imprécises confondues (le `18j` ne retenait que les précises) ; près du passeur, l'erreur de direction joue peu. Temps machine, non compté : `bench_series` après (environ 10 min), relevé après (environ 13 min), suite (environ 2 min), PC.

## Réalisé (03/12/2026, PC)

- C1 dans `v2engine/possession.py` : `_CUT_NEAR_PASSER` = ((0,5 ; 0,72), (1,0 ; 0,23), (1,5 ; 0,07), (2,0 ; 0,03), (6,0 ; 0,005)), commentaire de la constante mis à jour.
- Relevé `scripts/mesure_passes_contrees.py` : mesure par tranche fine (`near_passer_fit`, premier au contact, toute la passe et dans les 0,3 s) et son test.
- Réserve A3 du `46` : le troisième test de `tests/test_v2engine_rotation_perception.py` compare l'écart des chances à `LANE_CLOSED_DROP`, plus des valeurs absolues.
- Tests adaptés à la nouvelle table (un test qui échoue se corrige) : `tests/test_v2engine_difficulte.py` (deux tests écrits sur 0,82 : valeur 0,72 et rapport des coupes à la place du seuil 0,3) ; `tests/test_mesure_centres.py` (deux tests attendaient un relevé « 1 s après l'entrée » dans les 8 premières minutes du match 0 ; le jeu ayant changé, 8 min n'ont plus qu'une entrée dans la zone ; 12 min en ont 6).
- Séries : série « avant » = série « après » du `46` (`46-apres-100.json`, même code que `main` `0805b01`) ; `bench_series` après, `.scratch/v2-realisme/mesures/47-apres-100.txt`, comparaison `47-comparaison.txt` ; relevés avant et après `47-avant-releve.txt`, `47-apres-releve.txt`. JSON locaux.

## Résultats (100 matchs appariés, PC)

| Mesure | Avant | Après | Critère |
|---|---|---|---|
| Table remesurée : 0-0,5 m / 0,5-1 / 1-1,5 / 1,5-2 / 2-6 m | 0,716 / 0,226 / 0,070 / 0,027 / 0,004 | 0,748 / 0,228 / 0,071 / 0,024 / 0,005 | ± 2 points de 0,72 / 0,23 / 0,07 / 0,03 / 0,005 : tenu sauf 0-0,5 m (+ 2,8 points, n = 1 272 ; les deux mesures réunies : 0,734, + 1,4) |
| Passes au sol contrées au départ | 5,1 % (61,7 par match) | 5,0 % (60,9 par match) | ≤ 4,5 % : **manqué** |
| Part « chiffrage » des passes contrées | 29,1 % | **8,4 %** | ≤ 15 % : tenu |
| Calibration de la chance réelle (écart moyen pondéré aux tranches, gardées) | 4,6 points | 4,3 points | pas dégradée : tenu |
| Buts par match | 6,01 | 5,73 ; écart − 0,28 [− 0,92 ; + 0,36] | pas de hausse significative : tenu |
| Pertes au contact par match | 28,9 | 29,3 ; écart + 0,4 [− 1,0 ; + 1,8] | pas de hausse significative : tenu |
| Passes abandonnées après la rotation par match | 80,3 | 80,1 | relevé |
| Déterminisme, suite, V1 | — | mêmes empreintes sur deux exécutions (match 3, 20 min) ; 3 917 passés, 5 ignorés (NLG), 2 min 19, PC = 3 916 + 1 ; V1 inchangée | tenu |

Buts encaissés après une passe contrée : 0,47 → 0,39 par match ; après une passe au sol perdue sans contre : 0,96 → 0,81. Pertes de balle, passes réussies et passes jouées : sans écart significatif.

**Lecture.** La table décrit maintenant le moteur : la part des passes contrées que la chance réelle ne comptait pas tombe de 29 % à 8 %. Mais le nombre de passes contrées ne baisse presque pas (5,1 → 5,0 %) : les mêmes passes sont encore jouées, et passent dans les catégories « perception » (2 491 → 3 150) et « bruit de décision » (1 485 → 1 854). Le moteur connaît désormais le risque ; le porteur, lui, ne voit pas l'adversaire ou choisit l'option sous le bruit de sa décision. La baisse attendue des passes contrées supposait que la chance réelle guide le choix ; c'est la chance perçue qui le guide (`08d`). Un prochain gain passerait par la perception de l'adversaire tout proche du porteur (même dans son dos, un joueur sent un adversaire à 1 m), pas par la table.

**Durée :** estimée 1 h 40 ; réelle environ 1 h 35 de travail effectif (− 5 %), dont la correction de quatre tests. Temps machine : relevés avant et après (12,8 et 13,1 min), série après (environ 10 min), deux suites (2 min 22 et 2 min 19).

## Comments

- 03/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ ; clôture VALIDÉ. Critère manqué accepté par le propriétaire (« J'accepte, clôture ») ; réserves A1 à A3 acceptées (« J'accepte A1 à A3 »).
  - A1 (réserve) : passes contrées 5,1 → 5,0 % (critère 4,5 %) ; les passes sont reclassées en « perception » et « bruit de décision ». Ne pas réajuster la table pour ce critère ; traiter la perception de l'adversaire tout proche du porteur dans un ticket suivant.
  - A2 (réserve) : tranche 0-0,5 m remesurée à 0,748 pour 0,72 codé (+ 2,8 points, environ 2,3 écarts-types), signalée mais non ajustée ; la moyenne des deux mesures n'est pas un estimateur propre (population changée par la table). À réévaluer à la prochaine remesure, constante modifiée seulement sur validation du propriétaire.
  - A3 (réserve) : l'indicateur « chiffrage » se calcule avec la table elle-même (en partie circulaire) ; la preuve indépendante est la remesure par premier contact.
  - Facultatif (expert) : dans `near_passer_fit`, exclure aussi l'avancée au-delà de la longueur de la passe, comme `_cut_chance` (passes de moins de 3 m seulement).
  - À surveiller (expert) : passes à moins de 0,5 m d'un adversaire près du passeur (+ 32 %).
  - QC, réserves non bloquantes : fins de ligne et fichiers de mesure non relus.
