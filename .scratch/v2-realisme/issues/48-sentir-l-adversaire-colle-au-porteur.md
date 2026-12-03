# 48: Sentir l'adversaire collé au porteur

**Chantier :** `v2-realisme` (demande du propriétaire du 03/12/2026 : « lance le ticket de perception de l'adversaire collé au porteur » ; suite proposée au `47`, réserve A1 de l'expert : seul levier restant sur les passes contrées). **Priorité :** P1. **Catégorie :** perception (constante produit).

**Constat (`47`, 100 matchs, PC) :** 5,0 % des passes au sol sont contrées au départ (61 par match, 0,39 but encaissé par match dans les 15 s). 52 % d'entre elles (3 150) relèvent de la perception : le porteur décide sur les adversaires qu'il perçoit (`perception_memory.perceived_opponents`, ticket `08d`), et celui qui contre est hors de son champ de vision (cône de ± 100°, `vision`, `08a`), perçu à une position ancienne ou extrapolée (`08b`). Le reste : bruit de décision 30 %, valorisation 9 %, chiffrage 8 %.

**Vérifié au lancement (03/12/2026, PC, relevé du `47`, JSON local) :** les 3 150 cas « perception » sont **tous** hors du champ de vision (aucun dans le champ mais mal perçu). L'adversaire qui contre est tout près du porteur à la décision : distance médiane **1,6 m** ; 19 % à 1 m ou moins, 44 % à 1,5 m, **68 % à 2 m** (16 des 21 buts encaissés), 88 % à 3 m. Dans le moteur, un adversaire collé dans le dos du porteur n'existe pour lui qu'à l'endroit où il l'a vu pour la dernière fois. Un vrai joueur sent l'adversaire au contact ou à un pas de lui (contact du corps, bruit des appuis, voix), même sans le voir.

**What to build (règle et constante à valider par le propriétaire) :**
- **R1, adversaire senti** : au moment de décider, le porteur perçoit à sa **vraie place** tout adversaire à `SENSED_RADIUS_M` ou moins de lui, même hors de son champ de vision (dans `perceived_opponents`, appelé par la décision du porteur et le choix de la tête).
- **C1** : `SENSED_RADIUS_M` = **2,0 m** (68 % des cas « perception », environ un pas et un bras tendu). Variantes : 1,5 m (44 %), 3 m (88 %). Chiffre réel : non trouvé (choix de modèle). Sans attribut : la détection au contact ne dépend pas d'une note (aucun attribut de la carte ne la couvre ; règle anti double comptage respectée).
- Portée limitée au porteur : la mémoire elle-même (`update`) n'est pas changée ; marquage, ligne défensive et autres lecteurs de la mémoire (`08e`) restent sur la vue. Variante écartée sauf avis contraire : rafraîchir la mémoire de tous les joueurs dans ce rayon (plus large, change aussi le marquage, non ciblé).
- Effet attendu : le porteur dos au jeu sait qu'un adversaire le colle ; il évite la passe dans ses pieds dès la décision, au lieu de la découvrir en se retournant (`46`). Les passes abandonnées après la rotation devraient baisser.

**Attributs :** aucun nouveau.

**Blocked by :** `47` (livré). **Bloque :** rien. **À articuler avec :** `46` (renoncement après la rotation : il compare à la chance perçue, qui comptera désormais l'adversaire senti).

**Status:** livré (03/12/2026), validé expert + QC (deux critères manqués et réserves A1, A2 acceptés par le propriétaire)

## Critères chiffrés (validés par le propriétaire le 03/12/2026 : « Je valide », R1 et C1 = 2 m compris)

| Mesure | Avant (`main` après le `47`, 100 matchs, PC) | Critère |
|---|---|---|
| Scène : adversaire à 1,5 m dans le dos du porteur, mémorisé loin | — | perçu à sa vraie place |
| Scène : adversaire à 3 m dans le dos, mémorisé loin | — | perçu à sa place mémorisée (inchangé) |
| Passes au sol contrées au départ (relevé `45`) | 5,0 % | ≤ 4,2 % |
| Part « perception » des passes contrées | 52 % | ≤ 35 % |
| Passes abandonnées après la rotation, par match | 80,1 | en baisse |
| Buts par match (`bench_series`, 100 matchs appariés) | 5,73 | pas de hausse significative |
| Pertes au contact par match | 29,3 | pas de hausse significative |
| Déterminisme, suite, V1 | — | mêmes empreintes sur deux exécutions ; suite au compte attendu ; V1 inchangée |

## Estimation

| Poste | Durée |
|---|---|
| Analyse (perception du porteur, appels de `perceived_opponents`) | 15 min, en partie faite au lancement |
| Développement (R1, C1 dans `perception_memory`) | 20 min |
| Tests (deux scènes ; tests de la mémoire et du `46` gardés) | 30 min |
| Intégration et vérifications (série après, relevé après, rapport) | 45 min |
| **Total (travail effectif)** | **1 h 50** |

Confiance : moyenne. Hypothèses : changement limité à `perceived_opponents` ; série « avant » = série « après » du `47` (`47-apres-100.json`, même code que `main` `c82f4b5`) ; relevé « avant » = `47-apres-releve.txt`. Temps machine, non compté : `bench_series` après (environ 10 min), relevé après (environ 13 min), suite (environ 2 min 30), PC.

## Réalisé (03/12/2026, PC)

- R1 et C1 dans `v2engine/perception_memory.py` : `SENSED_RADIUS_M` = 2,0 ; dans `perceived_opponents`, un adversaire à 2 m ou moins de l'observateur est rendu à sa vraie place. `update`, `perceived_position` et la mémoire inchangés.
- Tests `tests/test_v2engine_adversaire_senti.py` (4) : constante ; adversaire à 1,5 m dans le dos, non vu, senti à sa vraie place ; à 3 m, position mémorisée ; mémoire inchangée. Tests du `46` (`test_v2engine_rotation_perception.py`) verts.
- Séries : « avant » = `47-apres-100.json` et `47-apres-releve.txt` (même code que `main` `c82f4b5`) ; après : `.scratch/v2-realisme/mesures/48-apres-100.txt`, comparaison `48-comparaison.txt`, relevé `48-apres-releve.txt`. JSON locaux.

## Résultats (100 matchs appariés, PC)

| Mesure | Avant | Après | Critère |
|---|---|---|---|
| Scènes (1,5 m : vraie place ; 3 m : mémoire) | — | conformes | tenu |
| Passes au sol contrées au départ | 5,0 % (60,9 par match) | **4,3 %** (52,5 par match) | ≤ 4,2 % : **manqué de 0,1 point** |
| Part « perception » (définition du `45` : adversaire hors du champ de vision, ou perçu à moins de la moitié de son coût) | 51,7 % | 45,3 % | ≤ 35 % : **manqué** |
| Même part, adversaires vraiment mal perçus (coût perçu sous la moitié du coût réel ; un adversaire senti est perçu à son coût) | 37,7 % | **14,0 %** | (lecture complémentaire, réserve A2 du `45`) |
| Passes abandonnées après la rotation, par match | 80,1 | **46,0** (− 34,1 [− 36,6 ; − 31,6]) | en baisse : tenu |
| Buts par match | 5,73 | 5,46 ; écart − 0,27 [− 0,91 ; + 0,37] | pas de hausse significative : tenu |
| Pertes au contact par match | 29,3 | 29,8 ; écart + 0,52 [− 1,0 ; + 2,1] | pas de hausse significative : tenu |
| Déterminisme, suite, V1 | — | mêmes empreintes sur deux exécutions (match 3, 20 min) ; 3 921 passés, 5 ignorés (NLG), 1 min 48, PC = 3 917 + 4 ; V1 inchangée | tenu |

Autres écarts significatifs : pertes de balle 248 → 241 par match (− 7,1) ; passes réussies 83,5 → 84,1 % ; conduite choisie 38,9 → 39,9 % des décisions ; tirs par équipe 16,6 → 15,8 (− 0,8). Buts encaissés dans les 15 s après une passe contrée 0,39 → 0,23 par match ; après une passe au sol perdue sans contre 0,81 → 0,79.

**Lecture.** Le porteur sent l'adversaire collé à lui : les passes dans ses pieds baissent d'un septième, les buts qui suivent une passe contrée presque de moitié, et il découvre beaucoup moins souvent la ligne fermée en se retournant (34 abandons de moins par match, ce qui répond en partie à la réserve A2 du `46`). Le critère des passes contrées est manqué de 0,1 point. Celui de la part « perception » est manqué au sens du `45`, qui range en « perception » tout adversaire hors du champ de vision même quand il est désormais senti à sa vraie place ; les passes contrées par un adversaire vraiment mal perçu tombent de 38 % à 14 %. Ce qui reste se répartit entre le bruit de décision (33 %), la perception au-delà de 2 m et la valorisation (10 %).

**Durée :** estimée 1 h 50 ; réelle environ 1 h 40 de travail effectif (− 9 %). Temps machine : série après (environ 10 min), relevé après 12,7 min, suite 1 min 48.

## Comments

- 03/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ ; clôture VALIDÉ. Critères manqués acceptés par le propriétaire (« J'accepte, clôture ») ; réserves A1 et A2 acceptées (« J'accepte A1 et A2 »).
  - A1 (réserve) : passes contrées 4,3 % pour ≤ 4,2 % (4,32 % ± 0,07, écart réel mais très faible) ; part « perception » 45,3 % pour ≤ 35 %, critère mal posé par rapport à la mesure (le relevé classe sur la vue). Ne pas présenter le `48` comme ayant atteint ≤ 4,2 %.
  - A2 (réserve) : la classification du relevé du `45` ne connaît pas l'adversaire senti ; corriger `scripts/mesure_passes_contrees.py` (adversaire à `SENSED_RADIUS_M` ou moins classé perçu, ou sous-catégorie « vraiment mal perçu ») avant tout nouveau diagnostic des passes contrées ; attendu : part « perception » proche de 14 %.
  - A3 (facultatif) : test de la borne exacte (2,0 m senti, 2,05 m non). A4 (facultatif) : détection graduée selon la distance, non justifiée aujourd'hui.
  - À surveiller (expert) : tirs par équipe − 0,8 et conduite + 1 point aux prochaines séries.
  - QC, réserves non bloquantes : fins de ligne des lignes ajoutées non vérifiées octet par octet (vérifiées en session : 147 CRLF pour 147 lignes).
