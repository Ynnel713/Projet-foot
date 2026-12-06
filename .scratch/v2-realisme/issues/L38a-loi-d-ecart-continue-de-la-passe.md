# L38a: Loi d'écart continue de la passe (exécution et chance évaluée)

**Créé le 06/12/2026** au lancement du lot `L38` (découpage recommandé par l'architecte : lot estimé 5 à 6 h, au-delà du seuil de 4 h ; décision prise par délégation du propriétaire du 03/12/2026). **Chantier :** `v2-realisme`. Ticket d'origine : `23a`.

**What to build:**
- Une seule loi d'écart pour toutes les passes (sol, en l'air, centre, long ballon et relance à la main du gardien, talonnade, première, remises en jeu), tirée dans `possession.pass_launch` sur le flux `PASSE` : le point visé idéal (lecture du jeu, `dosage_quality`, inchangée) est tourné d'un angle θ ~ N(0, σ_dir) et sa distance multipliée par (1 + ε), ε ~ N(0, σ_len), borné à ± 3 σ ; la vitesse découle de la distance du point tiré (bornée). Supprime `_MISS_SHARE`, le tirage tout ou rien et l'erreur uniforme `_DOSAGE_ERROR`.
- σ selon la note de l'exécution (sélecteur unique : Technique pour la talonnade, Kicking pour le long ballon du gardien, Throwing pour sa relance à la main, Crossing pour le centre, Passing sinon), la pression sur le passeur atténuée par Composure (forme de `shot_error_sigma`), un facteur de geste (talonnade ; première : `/ one_touch_precision`) et un facteur en l'air. Ni la distance (un angle fixe fait déjà croître l'écart latéral) ni le receveur marqué (réserve A2 : il agit par la coupe physique) n'élargissent l'écart.
- Une passe en l'air, une relance longue et une remise aérienne retombent sur le point tiré (`match.py` : relance longue et remises).
- Chance évaluée avec la même loi : la part « dans la zone du receveur » de `pass_success_probability` devient analytique (normales, comme `shooting._inside`), zone = portée du receveur plus ce qu'il rattrape pendant le vol ; tables de coupe et `_MISS_NOT_LOST` gardées, provisoires jusqu'au `L38b`.

**Constantes** (à caler avant le code sur le moteur, chiffres réels non trouvés) : σ_dir à Passing 11 / 55 / 99 (indicatif 8 / 4 / 2°) et σ_len (indicatif 0,17 / 0,10 / 0,03), σ(55) calé pour garder la part actuelle de passes précises en match ; gain de pression 1,0 (comme le tir) ; facteur talonnade (≈ 1,8, équivalent des + 20 de difficulté) ; facteur en l'air calé pour garder l'esprit des 47 / 69 / 87 % à 50 m du `15a` ; part de rattrapage du receveur mesurée.

**Acceptance criteria:**
- [x] Constantes calées et proposées avant le code (délégation du 03/12/2026)
- [x] Une seule loi d'écart, lue par l'exécution et par la chance évaluée ; `_MISS_SHARE` et `_DOSAGE_ERROR` supprimés
- [x] Scènes (5 000 tirages) : écart au point idéal croissant quand la note baisse et quand la pression monte ; identique avec et sans adversaire dans la ligne ou marqueur ; chaque note du sélecteur règle σ ; vitesse dans les bornes ; passe en l'air sur le point tiré ; part dans la zone analytique et tirée à 2 points près
- [x] Garde du `19c` tenue ; test d'écart connu remplacé
- [x] Série de 100 matchs avant / après : passes réussies à ± 3 points de l'avant, sinon cause expliquée (aucun recalage compensatoire)
- [x] Déterminisme (deux exécutions) ; suite complète ; diff moteur sous 400 lignes

**Blocked by:** aucun. **Bloque :** `L38b`.

**Status:** livré (06/12/2026), validé expert + QC

## Estimation

| Poste | Durée |
|---|---|
| Analyse et calage des constantes (sonde des passes) | 50 min |
| Développement | 1 h 20 |
| Tests (scènes, tests existants à adapter) | 50 min |
| Intégration, mesures et documentation | 40 min |
| **Total (travail effectif)** | **3 h 40** |

Confiance : moyenne. Temps machine hors total : sonde des passes (≈ 5 min), séries de 100 matchs (≈ 19 min chacune), suite complète (≈ 4 min).

## Réalisation (06/12/2026, PC)

**Constantes retenues** (calées par la sonde de 38 matchs `L38a-sonde-passes.py`, 49 541 passes, analyse `L38a-analyse-1.txt` ; délégation du 03/12/2026) :
- écart-type de direction 6° / 3° / 1,5° à 11 / 55 / 99, de longueur 13 % / 7,5 % / 2,25 % (les valeurs indicatives × 0,75 : facteur qui rend la part analytique dans la zone égale à la précision de l'ancien modèle, 0,899) ; bornes à 3 écarts-types ;
- gain de pression 1,0 (× 1 + pression × Composure, comme le tir) ; talonnade × 1,8 ; première ÷ `one_touch_precision` ; pas de facteur en l'air séparé (la passe en l'air garde 47 / 64 / 80 % à 50 m contre 47 / 69 / 87 % au `15a` : l'esprit tenu, haut de l'échelle un peu plus bas) ;
- zone du receveur 1 m plus 0,8 m par seconde de trajet (`RECEIVER_ZONE_REACH_M`, `RECEIVER_CATCH_MPS`) : la valeur qui sépare le mieux les passes gardées dans la zone (0,869) de celles hors zone (0,816).

**Code** (`v2engine/possession.py`, `match.py`, commentaires de `decision.py`) :
- `pass_error_sigmas` (sélecteur `execution_note` : Technique, Kicking, Throwing, Crossing, Passing) ; `pass_aim` tourne et étire le point idéal sur le flux `PASSE` ; `pass_launch` rend vitesse et point tiré, la vitesse découlant de la distance tirée ; `pass_accuracy_probability` analytique (deux fonctions d'erreur) ; `pass_success_probability` garde sa structure ;
- supprimés : `_MISS_SHARE`, `_DOSAGE_ERROR`, `pass_difficulty` et ses constantes de distance, de marquage et de talonnade ;
- `match.py` : relance longue, sortie de but et remises en l'air retombent sur le point tiré (`_launch_aerial` à la distance de ce point).

**Tests** : `test_v2engine_difficulte.py` réécrit (σ selon la note et non la distance, ni ligne ni marqueur, écart croissant quand la note baisse et quand la pression monte sur 5 000 tirages, part tirée et analytique à 2 points près) ; adaptés : `cerveau`, `one_touch`, `relance_au_pied`, `relance_longue` (seuil de la part de longs ballons sous pressing 0,35 → 0,25, raison écrite au test), `garde_probabiliste` (écart connu remplacé par `test_pass_error_size_follows_the_note`). Deux tests cassés, causes trouvées : `test_scenes` (le A/B dit « identique » ne l'était pas : cinq joueurs sans Decisions à 60 en A, 70 en B ; Decisions 70 posé sur tous avant le A/B) ; `test_v2_tranches` (A passe désormais à B, libre à 30 m, à 1,6 s ; B ne peut s'écarter davantage, mesure de la conduite raccourcie à 1,5 s, 4,48 m frais contre 3,14 m fatigué). Suite complète (PC) : 4 165 passés, 5 ignorés (NLG), 4 min 11.

**Mesures** (série appariée de 100 matchs, PC ; `L38a-comparaison.txt`, `docs/INDICATEURS_V2.md` §106) : passes réussies 84,1 → 84,9 % (critère ± 3 points tenu) ; buts 5,44 → 5,41 ; passes longues réussies 58,7 → 66,0 % ; passes par match + 4 % (première + 21) ; chance évaluée 86,0 % contre 87,2 % non perdues (écart 1,2 point, 0,1 avant). Déterminisme : empreintes identiques sur deux exécutions de trois matchs (`L38a-empreintes.txt`). Diff moteur sous 400 lignes.

**Reporté au `L38b`** : remesure des tables de coupe et de `_MISS_NOT_LOST` ; réussite des passes longues (+ 7,3 points) et du receveur marqué (évalué 0,938 contre 0,863 avant) ; calibration par tranche.

## Comments

- 06/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ ; clôture VALIDÉ.
  - A1 (réserve) : passes longues réussies 58,7 → 66,0 %, chance évaluée sous les passes non perdues de 1,2 point : au `L38b`.
  - A2 (réserve) : jeu de première peu pénalisé à courte distance (+ 21 passes de première par match) : au `L38b` ou au `36a`.
  - A3 (réserve) : longs ballons moins nombreux et moins gardés (44,1 → 36,4 %), documenté au §106 d'`INDICATEURS_V2` : au `L38b`.
  - Facultatifs non faits (rouvriraient la revue) : commentaire périmé `possession.py:129` (`pass_difficulty`), test de chute d'un ballon aérien sur le point tiré au niveau de `match` ; repris au `L38b`.
  - Réserves acceptées par la délégation du propriétaire : « Considéré que je valide toujours tes recommandations et les avis d'expert ainsi que les commit et push si les conditions le permettent donc ne me sollicite pas ».
