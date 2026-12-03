# 15e2b: Correction des relances longues du gardien : relance à la main protégée, contre pris en compte au choix

**Découpé le 03/12/2026** du `15e2` (décision du propriétaire : « Je valide »). **Chantier :** `v2-collectif`. **Priorité :** P1. **Catégorie :** décision.

**Constat :** voir `15e2a` (relevé) et `15e1` (indicateur, essai retiré). Relevé du `15e2a` (100 matchs, PC) : 48 % des relances longues du gardien en jeu sont contrées au pied par un adversaire au contact, avant de prendre de la hauteur (0,42 but par match sur 0,44 après une relance longue du gardien perdue) ; 42 des 68 relances ballon en main sont contrées, contre la Loi 12 ; centraux : 32 % contrées.

**Vérifié au lancement (03/12/2026, PC).** Scène (gardien qui relance long vers un avant-centre à 40 m, un adversaire placé autour du ballon) : un adversaire à 0,4 m touche le ballon quel que soit l'angle (rayon de contact `CONTROL_RADIUS_M` = 0,41 m) ; à 0,6 m, seulement devant ou de biais ; de 0,8 à 1,5 m, seulement dans l'axe de la frappe (le ballon n'a pas encore pris de hauteur) ; même chose ballon en main. Mesure exploratoire sur 20 matchs (hors dépôt, branchement sans tirage sur `match._execute`) : relances longues en l'air contrées dans les 0,3 s, 41 % (gardien 59 %, ballon en main 53 %) ; adversaire le plus proche à moins de 2 m devant la frappe (moins de 30°) : contrées 83 à 92 % ; de côté ou derrière : 12 à 17 %. Cause : la décision juge qu'une relance longue en l'air « personne ne la coupe en vol » (`decision`, ticket 15a) et frappe droit dans l'adversaire placé devant ; la physique du contre est réaliste. En passant : 6,5 % des passes au sol sont contrées dans les 0,3 s (environ 83 par match), surtout dans un adversaire à 1 ou 2 m devant : hors de ce ticket (suite possible du `v2-realisme/44`).

**What to build (règles et constantes validées par le propriétaire le 03/12/2026, « Je valide ») :**
- **R1, relance à la main protégée (Loi 12).** Ballon lâché des mains par le gardien (relance à la main ou au pied depuis les mains) : aucun adversaire ne le touche tant qu'il est à moins de `HANDS_RELEASE_PROTECTED_M` = 2 m de son point de départ.
- **R2, contre au départ compté au choix.** Relance longue en l'air au pied (hors centre, hors ballon en main) : si un adversaire est à `LAUNCH_BLOCK_M` = 2 m ou moins du porteur, à `LAUNCH_BLOCK_CONE_DEG` = 30° ou moins de l'axe de la frappe, sa réussite est multipliée par (1 − `LAUNCH_BLOCK_PROBABILITY`), avec `LAUNCH_BLOCK_PROBABILITY` = 0,9 (taux mesuré dans le moteur). La physique du contre ne change pas.
- Le critère « part longue des sorties de but entre 35 et 55 % » laissé par le `15e1` est déplacé au `15e2c` (décision du propriétaire du 03/12/2026) : il dépend de `LONG_BALL_WON`, pas du contre.

**Attributs :** aucun nouveau.

**Blocked by :** `15e2a` (livré). **Bloque :** rien.

**Status:** livré (03/12/2026), validé expert + QC (réserves A1 et A2 acceptées par le propriétaire)

## Critères chiffrés (validés par le propriétaire le 03/12/2026)

| Mesure | Avant (100 matchs, PC) | Critère |
|---|---|---|
| Scène R1 | — | adversaire à 0,5 m devant un gardien ballon en main : ne touche pas sa relance ; au pied : le contre reste possible |
| Scène R2 | — | adversaire à 1 m dans l'axe : valeur de la relance longue × 0,1 ; adversaire derrière : inchangée |
| Relances longues du gardien en jeu contrées au départ | 48 % | ≤ 10 % |
| Relances longues du gardien en jeu gardées | 23 % | ≥ 35 % |
| Buts encaissés après une relance longue du gardien perdue | 0,44 par match | ≤ 0,15 par match |
| Buts par match | 6,22 | en baisse, avec intervalle |
| Déterminisme, suite, V1 | — | mêmes empreintes sur deux exécutions ; suite au compte attendu ; V1 inchangée |

Séries : « avant » déjà mesurées sur le même moteur et la même machine (`15e1-avant-100`, relevé du `15e2a`) ; « après » : `bench_series` 100 matchs et `mesure_relances_gardien` 100 matchs.

## Estimation

| Poste | Durée |
|---|---|
| Analyse (scène, mesure exploratoire, en partie faite) | 20 min |
| Développement (R1, R2) | 40 min |
| Tests (scènes) | 30 min |
| Intégration et vérifications (séries, rapport) | 40 min |
| **Total (travail effectif)** | **2 h 10** |

Confiance : moyenne. Un seul ticket (recommandation de Claude, validée) : séparer R1 et R2 coûterait deux séries de plus. Temps machine, non compté : série de 100 matchs (environ 18 min), relevé de 100 matchs (environ 13 min), suite complète (environ 2 min), PC.

## Réalisé (03/12/2026, PC)

- **R1** : `match.HANDS_RELEASE_PROTECTED_M` = 2,0 ; `BallState.hands_release` (équipe du gardien, point de lâcher) posé à la passe d'un gardien ballon en main (`match._execute`), vidé au premier contact, au tir, à la remise en jeu, au ballon tenu et au dégagement de la tête ; `match._ball_contacts` écarte les adversaires tant que le ballon part à moins de 2 m de ce point.
- **R2** : `decision.LAUNCH_BLOCK_M` = 2,0, `LAUNCH_BLOCK_CONE_DEG` = 30, `LAUNCH_BLOCK_PROBABILITY` = 0,9 ; `decision.launch_blocked` (adversaire à 2 m ou moins, à 30° ou moins de l'axe ; jamais ballon en main) ; dans `_pass_option`, réussite d'une relance longue en l'air (hors centre) × 0,1 quand elle est contrée. Sans effet sur l'exécution : la physique du contre est inchangée.
- Tests `tests/test_v2engine_contre_relance.py` (6) : constantes ; relance lâchée des mains non touchée par un adversaire à 0,5 m (au pied et à la main) ; frappe au pied contrée à 0,5 et 1 m ; protection limitée à 2 m du point de lâcher ; `launch_blocked` selon distance, angle et ballon en main ; valeur de la relance en baisse avec un adversaire devant, inchangée derrière. Critère de scène R2 précisé : c'est la réussite qui est multipliée par 0,1 ; la valeur, qui compte aussi le danger du ballon perdu, baisse sans être divisée par 10.

## Résultats (100 matchs de Ligue 1, graines d'audit, PC)

Avant : série `15e1-avant-100` et relevé du `15e2a` (même moteur, même machine). Après : `15e2b-apres-100` (16,5 min) et `15e2b-relances` (12,5 min) ; comparaison `15e2b-comparaison-100.txt` ; JSON locaux.

| Mesure | Avant | Après | Critère |
|---|---|---|---|
| Relances longues du gardien en jeu contrées au départ | 48 % (121 / 253) | **11,4 %** (25 / 220) | ≤ 10 % : **non atteint** (accepté par le propriétaire) |
| Relances longues du gardien en jeu gardées | 23 % | **40 %** (indicateur de la série : + 10,8 points [+ 2,1 ; + 19,6]) | ≥ 35 % : atteint |
| Buts encaissés après une relance longue du gardien perdue | 0,44 par match | **0,07** | ≤ 0,15 : atteint |
| Buts par match | 6,22 | **5,57** (− 0,65 [− 1,17 ; − 0,13]) | en baisse : atteint |
| Tirs par équipe | | − 0,67 [− 1,31 ; − 0,02] | |
| Relances longues des centraux contrées ; buts après leur perte | 32 % ; 0,07 | 12 % ; 0,03 | |
| Sorties de but jouées long ; gardées | 60 % ; 64 % | 60 % ; 63 % (non significatif) | (`15e2c`) |
| Relances longues du gardien en jeu par match | 2,53 | 2,20 | |

Les 25 contres restants sont tous des frappes au pied (aucun ballon en main : R1 tient), touchés à 0,9 m (médiane) de la position du gardien à sa décision, avec 1 à 3 adversaires à 5 m. Cause probable : le gardien décide quand l'axe est libre, se tourne, et l'adversaire qui le presse entre dans l'axe avant la frappe (R2 ne lit l'axe qu'à la décision). Ils donnent 6 des 7 buts encaissés après une relance longue du gardien perdue (0,06 par match). Décision du propriétaire du 03/12/2026 : « Accepter 11,4 % » ; piste non retenue ici : relire l'axe au moment de la frappe.

Déterminisme : mêmes empreintes sur deux exécutions (matchs 0 et 1, 30 min de jeu, PC).

## Acceptance criteria

- [x] Correction et constantes validées par le propriétaire avant le code
- [x] Scènes R1 et R2
- [~] Relances longues du gardien contrées au départ ≤ 10 % : 11,4 %, accepté par le propriétaire ; gardées ≥ 35 % : 40 % ; buts après une relance longue du gardien perdue ≤ 0,15 par match : 0,07
- [x] Buts par match en baisse, avec intervalle : − 0,65 [− 1,17 ; − 0,13]
- [x] Déterminisme ; suite complète : 3 909 passés, 5 ignorés (NLG), 0 échec, 2 min 21 en parallèle (PC, 03/12/2026) = 3 903 du `15e2a` + 6 ; V1 inchangée (aucun fichier V1 touché)

**Durée :** estimée 2 h 10 ; réelle environ 2 h 20 de travail effectif (+ 8 %) : test de valeur de R2 réécrit (valeur non proportionnelle à la réussite) et analyse des contres restants. Temps machine : mesure exploratoire 3,7 min, série 16,5 min, relevé 12,5 min, deux suites (2 min 21 chacune environ).

## Comments

- 03/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ ; clôture VALIDÉ. Réserves A1 et A2 acceptées par le propriétaire : « J'accepte A1 et A2 ».
  - A1 (réserve) : relances longues du gardien contrées au départ 11,4 % (25 / 220) pour un critère de 10 % ; écart non significatif (intervalle de Wilson à 95 % environ 7,8 à 16,3 %) ; 6 des 7 buts encaissés après une relance longue du gardien perdue (0,06 par match). Suite possible : relire l'axe au moment de la frappe (ou la position anticipée du presseur).
  - A2 (réserve) : la protection de R1 se juge au début du pas (`start.distance_to(point) < HANDS_RELEASE_PROTECTED_M`, `match._ball_contacts`) puis vaut pour tout le pas de 0,1 s : zone protégée effective de 2,4 à 4 m selon la vitesse de la relance, au lieu de 2 m. Effet tactique faible. Acceptée et documentée ici (le commentaire de la constante n'est pas modifié pour ne pas rouvrir la revue) ; correctif possible : couper la protection au point où le ballon sort du disque de 2 m.
  - A3 (facultatif) : R2 vise la position du coéquipier, l'exécution le point calculé par `pass_launch` ; écart angulaire négligeable sur 35 à 40 m.
  - À surveiller (expert) : baisse des tirs par équipe (− 0,67 [− 1,31 ; − 0,02]) et des buts en transition (− 0,5 [− 0,80 ; − 0,20]) au prochain bilan des indicateurs.
  - QC, réserve non bloquante : R2 lit l'axe à la décision, pas à la frappe ; fins de ligne non vérifiées directement.
