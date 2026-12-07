# L17a: Ballon devant le porteur

**Créé le 07/12/2026** au lancement du lot `L17` (découpage, voir `L17-ballon-au-pied-du-porteur.md`). **Chantier :** `v2-realisme`. Ticket d'origine : `04e` (`.scratch/v2-realisme/issues/04e-ballon-devant-le-porteur.md`, reprises A1 et A2 du `04d` comprises).

**Blocked by:** aucun. **Bloque :** `L17b` ; `L21`, `L27`, `L28` (lecture de la distance au pied).

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 45 min |
| Développement | 1 h 30 |
| Tests unitaires et comportementaux | 45 min |
| Intégration et mesures | 45 min |
| **Total (travail effectif)** | **3 h 45** |

Confiance : moyenne. Temps machine, hors total : deux séries de 100 matchs (environ 10 min chacune), suite complète (environ 4 min).


**Status:** livré (07/12/2026), validé expert + QC

### Ce qui change dans le jeu

Le ballon n'est plus recopié sur la position du porteur à chaque pas (`match.py`, `ball.position = holder.position`). Il est placé devant lui, dans le sens de sa course, à une distance suivie touche par touche (`v2engine/conduite.py`, `match._place_at_foot`) : à la touche, il part du pied, s'écarte jusqu'à la longueur de touche, puis le porteur le rejoint et la touche suivante part, vers le point de sa conduite. Le porteur décide (passe, tir, nouvelle conduite) seulement le ballon à portée de pied (`RECEIVER_REACH_M`, 1 m, jambe tendue) : une décision due pendant que le ballon est loin attend la fin de la touche ; le tirage de perte du `04a` porte alors sur tout le temps écoulé depuis sa décision précédente (`carried_s`). La passe et le tir partent du pied, à la position du porteur, là où la passe est calée (`L38b`). Ballon au pied (contact, 0,41 m) pendant le contrôle et la rotation ; à la position du porteur dans les mains du gardien et pour le tireur d'un coup franc (comme avant). Écran : la piste du ballon porte l'écart au porteur (`lx`, `ly`), dessiné devant le joueur affiché.

**Modèle retenu** : la distance au pied est une grandeur suivie (ajout du 24/11/2026), pas une trajectoire libre : la course du porteur et son rythme de décision ne changent pas (aucune modification de `cerveau` ni de `movement`), et le ballon ne peut pas s'échapper sans adversaire (la perte reste celle du `04a`, revue au `L17b`). Écart à un ballon libre réel : le ballon suit le sens de course du porteur entre deux touches (pas de trajectoire propre sur le terrain) ; le `L17b` lira cette position pour l'interception.

### Constantes proposées (07/12/2026), validées par délégation du propriétaire

Citation du propriétaire (03/12/2026) : « Considéré que je valide toujours tes recommandations et les avis d'expert ainsi que les commit et push si les conditions le permettent donc ne me sollicite pas ».

| Constante | Valeur | Rôle | Réel |
|---|---|---|---|
| `TOUCH_BASE_M`, `TOUCH_PER_MPS_S` | 0,3 m ; 0,2 s | longueur de touche (centre du porteur → ballon au plus loin) = 0,3 + 0,2 × vitesse : 0,5 m à 1 m/s, 1,3 m à 5 m/s, 1,7 m à 7 m/s | non trouvé (ordres de grandeur : touche serrée sous 1 m, touche longue en course de 1,5 à 3 m) |
| `_TOUCH_DRIBBLING` | 1,25 à 11 ; 1 à 55 ; 0,75 à 99 | multiplie la longueur : un bon dribbleur garde le ballon plus près | non trouvé |
| `TURN_SHORTEN` | 0,5 | virage préparé (angle entre sa course et le point de conduite) : touche raccourcie au prorata, de moitié à 90° et plus | non trouvé |
| `TOUCH_PUSH_MPS` | 3,5 m/s | vitesse d'éloignement du ballon après la touche (au plus la vitesse du porteur) : touche de 0,65 s à 3 m/s, 1,0 s à 5 m/s, 1,5 s à 7 m/s | non trouvé (rythme observé : une touche par foulée en conduite serrée, toutes les 3 à 5 foulées en course) |
| `TOUCH_MIN_S` | 0,3 s | une touche au plus toutes les 0,3 s (environ une foulée) | non trouvé |

Portée de pied pour décider : `RECEIVER_REACH_M` (1 m, déjà validé au `18i`), aucune constante nouvelle.

### Critères d'acceptation chiffrés (posés avant la série)

- [x] Scène, conduite rectiligne à 6 m/s : ballon devant le porteur, à une distance comprise entre le contact (0,41 m) et la longueur de touche (1,5 m) (`test_carried_ball_has_its_own_position_in_front_of_the_carrier`)
- [x] Scène, slalom entre des plots à 5 m/s : distance moyenne du ballon plus courte qu'en ligne droite, aussi à la même vitesse ; plus courte à Dribbling 99 qu'à 11 (`test_slalom_keeps_the_ball_closer_than_a_straight_carry_and_a_good_dribbler_closer_still`)
- [x] Décision seulement le ballon à portée de pied ; passe et tir partent du pied ; tirage de perte sur le temps de conduite réel (tests de `tests/test_v2engine_ballon_au_pied.py`)
- [x] Écran : ballon tenu dessiné devant le porteur affiché (`ui/src/utils/v2Spline.test.js`)
- [x] Série de 100 matchs avant/après (PC) : passes réussies à ±1 point ; buts par match dans le bruit (±0,5) ; tirs de près par équipe dans la fourchette de `docs/INDICATEURS_V2.md` (reprise A1 du `04d`) ; calibration de la conduite (`04c`) sous 3 points d'écart par tranche (tenu sauf la tranche de gêne ≥ 0,9 : − 3,7 points sur 9 matchs, voir Résultats ; écart accepté par le propriétaire le 07/12/2026, « Oui, j'accepte tout »)
- [x] Reprise A2 du `04d` : part de la vitesse max balle au pied par tranche de Dribbling, relevée avant et après (`conduite au pied, … : part de la vitesse max`) : relevée avant et après (fait) ; « croissante avec Dribbling » non tenu, avant comme après, **reporté au ticket `04d2`** avec l'accord du propriétaire du 07/12/2026 (« Oui, j'accepte tout »)
- [x] Distance moyenne du ballon au pied en conduite entre 0,45 et 1,0 m, décroissante avec Dribbling
- [x] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions (scène complète)
- [x] Suite complète verte, compte relevé (PC) ; diff de code moteur sous 400 lignes

### Résultats (07/12/2026, PC)

Série de 100 matchs, graines du banc, avant (`main` à `d1bce50`, worktree `C:\simulafoot-series\L17a-avant`, scripts de mesure du ticket recopiés) et après : `.scratch/v2-realisme/mesures/L17a-avant-100.json`, `L17a-apres-100.json`, comparaison `L17a-comparaison.log`.

| Indicateur | Avant | Après | Critère |
|---|---|---|---|
| Passes réussies | 84,99 % | 84,86 % | ±1 point : tenu |
| Buts par match | 5,52 | 5,27 (écart − 0,25 ± 0,64) | bruit : tenu |
| Tirs par équipe ; tirs de près (16 m) | 17,03 ; 9,96 | 16,63 ; 9,81 | stables (A1 du `04d` : aucun recalage de `CONTACT_SLOWDOWN` proposé) |
| Distance des tirs au but | 14,71 m | 14,78 m | stable |
| Distance du ballon au pied en conduite | 0 (collé) | 0,55 m ; 0,62 / 0,58 / 0,56 / 0,53 m de Dribbling < 40 à ≥ 70 | 0,45 à 1,0 m, décroissante : tenu |
| Calibration de la conduite (`04c`), écart évalué / tiré | au plus 0,13 point hors gêne ≥ 0,9 | au plus 0,39 point hors gêne ≥ 0,9 ; gêne ≥ 0,9 : − 3,7 points (9 matchs, 1,9 avant, intervalle de ± 20 points) | sous 3 points : tenu sauf la tranche de gêne ≥ 0,9, de trop petit effectif pour conclure |
| Part de la vitesse max balle au pied (A2 du `04d`) | 0,32 dans toutes les tranches | 0,32 dans toutes les tranches | relevée avant et après : fait ; « croissante avec Dribbling » : **non tenu, avant comme après** |

**Constat A2** : en match, le porteur conduit à 0,32 de sa vitesse max en moyenne, quelle que soit sa note de Dribbling ; l'écart voulu par le `04d` (0,80 à 0,90 sans adversaire) ne se voit pas, noyé par les départs arrêtés, la gêne et le freinage d'arrivée au point de conduite. Le L17a n'y change rien (même valeur avant). À traiter hors de ce ticket : ticket de suivi `04d2` (`.scratch/v2-realisme/issues/04d2-vitesse-de-conduite-visible-en-match.md`), inscrit au plan.

Suite complète (PC, en parallèle, 3 min 40) : **4 190 passés, 5 ignorés** (tests NLG, venv absent du PC). Lint de l'UI : 0 erreur, 5 avertissements ; tests `node --test` de `v2Spline` : 12 passés. Diff de code moteur : 51 lignes modifiées dans `v2engine/` et 103 lignes nouvelles (`conduite.py`), sous 400.

Incident de session : le fichier `tests/test_v2engine_conduite.py` (tests du `04a` / `04b`) a été écrasé puis restauré à l'identique (`git checkout`) ; les tests du ticket sont dans `tests/test_v2engine_ballon_au_pied.py`. La suite complète ci-dessus a tourné après la restauration.

### Durée

Estimée : 3 h 45. Réelle : environ 1 h 15 de travail effectif, validation comprise (durée estimée d'après l'horodatage de la session ; séries en machine hors total). Écart au-delà de 30 % : le modèle retenu (distance suivie, sans trajectoire libre) n'a touché ni `cerveau` ni `movement`, que l'estimation supposait à reprendre.
## Comments

- 07/12/2026, passage 1 de /valider-ticket-simulafoot (empreinte 7782a764…). Expert : APPROVED_WITH_RESERVATIONS. A1 : le ballon reste dans le repère du porteur (il pivote avec lui et revient vers un porteur qui freine, jusqu'à − 3,5 m/s au sol) ; trajectoire de touche en coordonnées terrain exigée au `L17b` avant toute interception. A2 : critère « part de la vitesse max croissante avec Dribbling » non tenu (défaut du `04d`, identique avant) ; ticket de suivi `04d2` ouvert et inscrit au plan. Facultatifs : A3 (saut du ballon au geste, au plus 0,59 m), A4 (carte : effet de la touche sur le moment de la décision). QC : REFUSÉ (critère A2 non tenu sans accord du propriétaire ; tranche de gêne ≥ 0,9 à − 3,7 points). Clôture non lancée : décision du propriétaire attendue (réserves A1, A2 ; report du critère A2 au `04d2` ; écart de la tranche de gêne ≥ 0,9).
- 07/12/2026, décision du propriétaire, dans la conversation, après le passage 1 : « Oui, j'accepte tout ». Acceptés : réserves A1 et A2 de l'expert ; report du critère « part de la vitesse max croissante avec Dribbling » au ticket `04d2` ; écart de la tranche de gêne ≥ 0,9 de la calibration `04c` (− 3,7 points sur 9 matchs).
- 07/12/2026, passage 2 : QC VALIDÉ (motifs levés par la décision du propriétaire) ; expert : rapport du passage 1 (code inchangé, empreinte 7782a764…) ; clôture journalisée VALIDÉ (réserves A1, A2 acceptées par le propriétaire : « Oui, j'accepte tout »). Suites : A1 au `L17b` (trajectoire de touche en coordonnées terrain avant l'interception), A2 au `04d2` ; points à surveiller : oscillation de la ligne et des cibles de pressing au rythme des touches, tranche de gêne ≥ 0,9 à remesurer, rendu dans les virages serrés.
