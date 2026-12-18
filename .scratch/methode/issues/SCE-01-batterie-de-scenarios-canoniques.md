# SCE-01: Batterie de huit scénarios canoniques

**Status:** livré (18/12/2026), validé expert + QC ; section « Outillage et méthode » ; créé par la revue de la feuille de route, partie 2 (DEC-092).

**Document :** `docs/SCE_01_SCENARIOS.md`.

**What to build :** Runner d'état initial (score, minute, personnel, fatigue) écrit en outillage (`scripts/`), huit scénarios × 10 matchs (graines 201 à 210) ; baseline S1 au premier lancement.

**Classification :** mesure seule (aucun code moteur). **Critère d'arrêt :** au moins 5 équipes « mène » et 5 équipes « égalité » à la 85e ; sinon référence non lisible, série étendue aux indices 211 à 260 sans interprétation avant (DEC-117).

**Blocked by :** aucun.

## Estimation

**5 h** (décision du propriétaire du 17/12/2026). Confiance : moyenne. Temps machine à part.

**Révisée le 18/12/2026 (périmètre changé par DEC-117) : 4 h 30.** Analyse et arrêt (avis de Fred, décision) 0 h 45 ; runner `scripts/scenarios.py` et tests 1 h 30 ; critères, série et rapport S1 1 h ; S2 à S8 préparés (définitions, dépendances) 0 h 30 ; clôture 0 h 45. Confiance : moyenne. Hypothèses : la trace contient tout ce qu'il faut pour la fenêtre (piste du ballon, images des joueurs, fautes, buts). Temps machine : série S1 10 matchs (environ 3 min à 10 processus), rejouée une fois pour le déterminisme ; suite complète environ 7 min.

## Acceptance criteria

- [x] Runner écrit hors moteur, testé ; arrêt et question au propriétaire si l'injection demande du code moteur — arrêt le 18/12/2026, DEC-117 ; `scripts/scenarios.py` en fenêtre observée, `tests/test_scenarios.py` (5 tests)
- [x] Baseline S1 mesurée (10 rejeux) et rapportée — 10 matchs non lisibles (critère d'arrêt), extension à 60 matchs ; rapport `.scratch/v2-realisme/mesures/sce-01-S1-20261218.md` ; déterminisme : même empreinte sur deux passages
- [x] S2 à S8 prêts à lancer ; dépendances non livrées notées — S2 relevé avec S1 ; S3, S4 en dette D-30 ; S5 à S8 : sources de la trace notées dans `docs/SCE_01_SCENARIOS.md`, définitions à écrire avant chaque série

## Décision du 18/12/2026 (DEC-117)

Injection d'état initial impossible sans code moteur (`simulate_match`, `v2engine/match.py:2131`, part toujours du coup d'envoi ; le score n'est lu nulle part pour le jeu ; aucun carton rouge). Avis de Fred, niveau 3, option A. Réponse du propriétaire du 18/12/2026 : « Option A comme Fred, mesure S1 sur matchs entiers ». S1 se mesure en fenêtre observée (« S1 observé ») ; dettes D-29 (runner d'injection, `L78`) et D-30 (S3, S4, `L91`).

## Critères de la série S1, déclarés avant la série (18/12/2026)

- **Série** : 10 matchs entiers, indices 201 à 210 (graine `AUDIT_SEED + k`, affiches du banc), PC, 10 processus.
- **Fenêtre** : de la 85e minute jouée (`played_minute`) au coup de sifflet final, temps additionnel compris.
- **Groupes** : chaque équipe classée par son score à la 85e minute jouée : mène, égalité, mené.
- **Mesures par équipe dans la fenêtre** : M1 part de possession (ballon vivant et tenu) ; M2 nombre moyen de joueurs de champ à 30 m ou moins de sa ligne de but ; M3 fautes commises par 10 min ; M4 part de temps de jeu effectif (ballon vivant), commune aux deux équipes du match ; pour S2, relevés au passage : M5 joueurs de champ à plus de 40 m de sa ligne de but ; M6 part du temps où son gardien est hors de sa surface. « Fautes tactiques » : aucune classification dans le moteur, toutes les fautes sont comptées.
- **Comparaison** : « mène » contre « égalité » (S1) et « mené » contre « égalité » (S2) : écart des moyennes et son IC à 95 % (approximation normale, indicatif à cet effectif).
- **Hypothèse écrite avant** : le moteur ne lit pas le score, écart nul attendu. Négatif (IC contenant 0) : référence enregistrée, rien à corriger. Positif (IC excluant 0) : l'écart ne vient pas du score ; diagnostic de sa cause (force des équipes, fatigue) en dette, aucun correctif dans ce lot. Ambigu (moins de 5 équipes dans un groupe comparé) : série étendue aux indices 211 à 260, sans interprétation avant.
- **Déterminisme** : série jouée deux fois, mêmes empreintes.

## Comments

- 17/12/2026, Claude : créé à la revue de la feuille de route, partie 2 (DEC-092).
- 18/12/2026, Claude : lancement ; arrêt avant le code (injection impossible sans code moteur), avis de Fred niveau 3, décision du propriétaire (DEC-117) ; estimation révisée à 4 h 30 ; critères S1 posés avant la série.
- 18/12/2026, Claude : série S1 (indices 201 à 210, PC) non lisible, 4 équipes à égalité ; extension 211 à 260 prévue par le critère d'arrêt ; lecture sur 60 matchs : S1 positif sur M2 et M5 (inverse d'un bloc bas, cause hors score, dette D-31), S2 négatif ; aucun code moteur.
- 18/12/2026, clôture (passage 1) : expert APPROVED ; QC VALIDÉ ; clôture VALIDÉ. Améliorations facultatives de l'expert reprises dans le rapport de mesure (A1 : fusion des deux séries décrite ; A2 : douze IC sans correction, D-31 signal faible à confirmer, force des équipes à contrôler à sa reprise). Durée réelle : 2 h de travail effectif pour 4 h 30 estimées (− 56 %, voir `docs/agents/suivi-estimations.md`) ; machine : 10 min de séries, 6 min de suite complète.
- 18/12/2026, réserves du propriétaire après la clôture : (1) « 2 scénarios sur 8, pas 8 » : tableau de statut ajouté en tête de `docs/SCE_01_SCENARIOS.md` (S1, S2 mesurés ; S3, S4 D-30 ; S5 à S8 non définis, dette D-32, repris à `L60`, `L52`, `L148`, `L150`) ; (2) 6,5 buts par match contre 5,1 : même build que la baseline staging (aucun changement moteur depuis `928393f`, indices 1 à 20 rejoués à l'identique), mêmes affiches du banc ; variation d'échantillon à 2,3 erreurs types, documentée. Aucun fichier revu modifié.
- 18/12/2026, série de contrôle demandée par le propriétaire (« Lance la série ») : build staging, 100 matchs, indices 21 à 120, 6,02 buts, IC [5,54 ; 6,50], baseline à 20 matchs basse ; décision du propriétaire DEC-118 (moyenne du build 6,02, 5,1 référence appariée de CAL-01, SCE-01 non réuni, dette D-33). Aucun fichier revu modifié.
