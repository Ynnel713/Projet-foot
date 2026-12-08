# L42b: Joueur libre : voir et valoriser le joueur libre

**Découpé du lot `L42` le 08/12/2026.** Détail d'origine : `30b-voir-et-valoriser-le-joueur-libre.md`. Change le jeu : une série avant/après par changement de comportement, chacun figé avant le suivant.

**What to build :** voir le ticket `30b`, dans l'ordre recommandé par le `L42a` (rapport du 08/12/2026) : 1) valeur de l'espace devant le receveur libre (cause n° 1 des options ignorées, 42 %) ; 2) repérage d'un coéquipier libre au-delà de la portée, chance croissante avec Vision (cause n° 2, 35 %) ; 3) zone saturée relue, saturation partagée avec `v2-collectif/15d` (recommandation : 3 adversaires perçus ou plus à 9 m, `bloc.FREE_M`).

**Constantes à proposer avant le code :** poids de l'espace devant le receveur, chance de repérage hors portée selon Vision, saturation (rayon, nombre). Cibles proposées par le `L42a` : option évidente jouée de 20 à au moins 30 % ; passes de plus de 30 m de la tranche Vision 46 à 64 de 0,8 à au moins 4 % des passes ; options ignorées par décision au moins 0,15 plus bas à Vision 75 qu'à 40 ; pertes dans les 5 s pas plus élevées.

**Blocked by :** `L42a`.

**Bloque :** `L43`, `L80`, `v2-collectif/15d`.

**Status:** livré (08/12/2026), validé expert + QC

## Estimation

`30b` : 2 h 15 (confiance faible). **Au lancement (08/12/2026) :** analyse 20 min, développement 50 min, tests 30 min, intégration et vérifications 50 min, **2 h 30**, confiance moyenne. Temps machine, hors total : une série de 100 matchs par changement plus la série « avant » (≈ 10 à 20 min chacune), banc de profils Vision 75 / 40 sur 50 matchs (≈ 10 min), suite complète (≈ 4 min), empreintes (≈ 3 min).

## Constantes (proposées par Claude, validées par délégation du propriétaire : « Considéré que je valide automatiquement tes recommandations », 07/12/2026)

- **`decision.SPACE_SHARE = 0,5`** : la passe au sol vers un receveur **plus avancé que le porteur** vaut le danger de sa case plus la moitié du gain jusqu'au dernier point libre devant lui, droit vers le but (`free_point`, même règle et même portée de 10 m que la conduite du porteur). Il ne part qu'à l'arrivée du ballon : les adversaires ont l'avance du trajet de la passe (`possession.pass_travel_s`, ajouté au passage 2, remarque A3 de l'expert). Pas pour une passe en profondeur, dont le point visé est déjà dans l'espace (A4). Marqué, il n'a pas d'espace : rien ne change. La moitié parce qu'il doit d'abord contrôler. Chiffre réel non trouvé.
- **`decision._FREE_SPOT = (0,25 ; 0,25 ; 0,05 ; 0,5)`** : un coéquipier de champ libre (aucun adversaire à moins de `bloc.FREE_M`, 9 m) au-delà de la portée de Vision, mais à portée de passe (`max_pass_reach_m`), est repéré à la décision avec la chance 11 → 5 %, 40 → 7 %, 55 → 18 %, 62 → 25 %, 75 → 41 %, 99 → 50 % (courbe commune `success_probability`, un tirage du flux `PERCEPTION` par coéquipier). Chiffre réel non trouvé.
- **Saturation (point 3) : reportée** au `v2-collectif/15d` (lot `L43`), qui la partage. Le diagnostic montre un écart réel (35,8 contre 27,9 % d'actions perdues dans les 5 s au-delà de 3 adversaires à 9 m), mais il n'y a pas, dans ce ticket, de geste qui la lise sans pénalité arbitraire ; le `15d` (renversement) est le premier à en avoir besoin.

## Décision du propriétaire sur les cibles (08/12/2026)

Après le passage 1 (expert `REJECTED` : cibles manquées, gardes de non-régression franchies), le coût a été levé (temps de vol du ballon). Les cibles restent manquées ; proposition de Claude : livrer le `L42b` comme une étape, reporter au `L43` (lot de `v2-collectif/15d`) la cible de 30 %, celle de 4 % de passes longues à Vision 46 à 64, l'écart de Vision sur les options ignorées et la saturation, avec la correction de la définition de l'option évidente (A3 du `L42a`). Réponse du propriétaire : « Oui, livre-le » (08/12/2026). Report inscrit dans `L43-renversement-et-jeu-long-des-defenseurs.md`.

## Acceptance criteria

- [x] Scène : l'ailier seul vaut plus que le même ailier marqué, à Vision 99 (`test_lone_winger_pass_is_worth_more_than_the_same_winger_marked`)
- [x] Scène : un ailier libre à 47,7 m (au-delà de la portée à Vision 40 et 75) est repéré environ 7 % du temps à Vision 40, 41 % à Vision 75 ; jamais s'il est marqué ; sans adversaires transmis, comme avant (`test_a_free_player_beyond_vision_range_is_spotted_more_often_with_better_vision`)
- [x] Le milieu qui a le champ libre devant lui conduit plutôt que de repasser en retrait (`test_midfielder_with_open_field_ahead_drives_rather_than_plays_back`, inchangé : l'espace ne compte que pour un receveur devant)
- [x] Scène : l'espace devant le receveur se réduit avec le trajet du ballon ; une passe en profondeur ne le compte pas (`test_the_receiver_space_shrinks_with_the_ball_flight_and_is_ignored_for_a_through_ball`)
- [x] Une série avant/après par changement, sur le PC, chacun figé avant le suivant (100 matchs appariés), et une série finale après la correction du passage 2
- [x] Pas de régression (`30b`) : passes réussies 84,8 → 84,6 % [− 0,5 ; + 0,1], pertes de balle 240 → 242 par match [− 2,4 ; + 6,3], perdues dans les 5 s (option jouée, ignorée, sans option) : intervalles contenant 0 (série finale `L42b-3-apres-100`)
- [ ] Option évidente jouée de 20 à au moins 30 % : **21,5 %** (20,5 avant, + 1,0 point [0,6 ; 1,4]) — non atteint, **reporté au `L43`** (décision du propriétaire)
- [ ] Passes de plus de 30 m, Vision 46 à 64, au moins 4 % : **3,1 %** (0,8 avant) — non atteint, **reporté au `L43`**
- [ ] Options évidentes ignorées par décision au moins 0,15 plus bas à Vision 75 qu'à 40 : **+ 0,07 [0,01 ; 0,13]** — non atteint, **reporté au `L43`**
- [x] Vision 65 et plus inchangée à ± 2 points sur les passes de plus de 30 m : 10,2 → 10,5 %
- [x] Diff de code moteur : environ 50 lignes (`v2engine/decision.py`)
- [x] Déterminisme : mêmes empreintes sur deux exécutions (PC, 3 matchs de 30 min : `35da5785f969`, `63aecf02940f`, `246178d99507`)
- [x] Suite complète (PC, en parallèle) : 4 309 passés, 5 ignorés (tests NLG, venv absent), contre 4 306 après le `L42a` : 3 cas ajoutés

## Comments

### Clôture, passage 2 (08/12/2026)

- Expert : `APPROVED`. A3 (trajet du ballon) et A4 (profondeur) corrigés, gardes de non-régression dans le bruit, report des cibles décidé par le propriétaire et tracé dans le `L43`. Remarques facultatives : A1, repérage retiré au sort à chaque décision (stabilité du choix à surveiller au `L43`) ; A2, journal de comparaison à archiver (fait : `L42b-3-comparaison.log`) ; A3, marquage jugé sur les adversaires réels (cohérent avec `visible_teammates`).
- Contrôle qualité : `VALIDÉ` (réserve non bloquante : constantes sans chiffre réel).
- Décision de clôture : `VALIDÉ` (expert APPROVED, QC VALIDÉ).

### Clôture, passage 1 (08/12/2026)

- Expert : `REJECTED`. A1 [bloquant] cibles manquées (22,2 % contre au moins 30 % ; écart de Vision + 0,06 contre 0,15) ; A2 [bloquant] gardes franchies (passes réussies − 0,7 point, pertes + 8 par match, perdues dans les 5 s + 0,8 point) ; A3 [réserve] espace évalué sans le temps de vol du ballon ; A4 [facultatif] double compte en profondeur ; A5 [facultatif] repérage jugé sur les adversaires réels (cohérent avec le reste de `visible_teammates`, gardé). Argument « 50 matchs ne peuvent pas montrer 0,15 » contesté par l'expert (IC ± 0,07) : retiré.
- Contrôle qualité et décision de clôture : non lancés (corrections d'abord).
- Corrections : A3 et A4 corrigés (série finale `L42b-3-apres-100`, banc `L42b-3-profil-vision-75-40-50`), A2 levé ; A1 tranché par le propriétaire (« Oui, livre-le »).

### Rapport d'implémentation (08/12/2026, PC)

**Fait.** `v2engine/decision.py` : `receiver_space_danger` (changement 1, appelé dans `_pass_option` pour une passe au sol vers un receveur devant le porteur) ; `free_spot_probability` et l'argument `opponents` de `visible_teammates`, transmis par `evaluate_options` (changement 2 ; import local de `bloc.FREE_M`, `bloc` important `restart` qui importe `decision`). Tests adaptés : trois doublures de `visible_teammates` acceptent le nouvel argument (`*_`) ; `test_no_follow_up_in_a_counter_attack` neutralise `SPACE_SHARE` (le marqueur de T réduisait aussi l'espace de F, qui n'est pas ce que le test isole) ; deux scènes complètes changent de graine (le repérage tire dans `PERCEPTION` : à l'ancienne graine, le centre ne volait plus, ou la garde de surface n'atteignait pas 40 pas ; les nouvelles graines sont choisies parmi plusieurs qui passent, listées en commentaire).

**Changement 1 seul, espace devant le receveur (100 matchs, `L42b-avant-100` contre `L42b-1c-apres-100`).** Option évidente jouée 20,7 → 21,0 % (non significatif) ; passes en retrait 41,4 → 39,1 % (− 2,3 points) ; passes progressives + 0,7 à + 1,2 point selon la tranche de Vision ; passes réussies 84,8 → 84,1 % (− 0,7) ; pertes de balle + 8,5 par match ; perdues dans les 5 s, option jouée 16,8 → 18,0 %. Première version (espace aussi pour un receveur derrière, `L42b-1-apres-100`) rejetée : elle faisait revenir la passe en retrait d'un milieu qui a le champ libre devant lui (test du 04/11/2026, 0,7 → 10,8 % à Decisions 95). Essai à 1,0 (`L42b-1-essai-1.0-100`) rejeté : option jouée 22,1 %, mais pertes dans les 5 s + 1,4 point et passes réussies − 0,9.

**Changement 2, repérage hors portée (100 matchs, contre le changement 1 : `L42b-2c-apres-100`).** Option évidente jouée 21,0 → 22,2 % (+ 1,2 [0,8 ; 1,5]) ; cause « hors portée de Vision » 34,5 → 28,6 % des ignorées ; passes de plus de 30 m, Vision 46 à 64 : 0,72 → 3,20 % ; changements de côté, 46 à 64 : 1,2 → 3,2 % ; Vision 65 et plus : passes de plus de 30 m 10,3 → 11,1 % (dans les ± 2 points visés) ; passes réussies, pertes dans les 5 s, buts : écarts dans le bruit. Ce changement porte l'essentiel du gain, sans coût mesurable.

**Ensemble, première version, contre l'avant (100 matchs, `L42b-2c-apres-100`).** Option évidente jouée 20,7 → 22,2 % ; passes réussies 84,8 → 84,1 % ; pertes de balle + 8,2 par match ; passes en retrait 41,4 → 39,6 % : rejeté au passage 1 (coût du changement 1).

**Version finale, temps de vol du ballon compté et passe en profondeur exclue (100 matchs, `L42b-3-apres-100` contre `L42b-avant-100`, parts agrégées).** Option évidente jouée 20,5 → 21,5 % [+ 0,6 ; + 1,4] ; cause « hors portée de Vision » 34,4 → 28,4 % des ignorées, « moins bien notée » 42,3 → 46,6 % ; passes de plus de 30 m, Vision 46 à 64 : 0,8 → 3,1 % ; Vision 65 et plus : 10,2 → 10,5 % ; changements de côté, 46 à 64 : 1,2 → 3,1 % ; passes longues 5,1 → 6,0 % des passes ; passes en retrait 41,4 → 41,7 % (bruit) ; conduite 37,5 → 37,0 % ; passes réussies 84,8 → 84,6 % (bruit) ; pertes de balle 240 → 242 (bruit) ; perdues dans les 5 s : bruit ; buts 6,1 → 5,9 et grosses occasions 170 → 175 (bruit). Contre la première version : passes réussies + 0,5 point, pertes − 6 par match, passes en retrait revenues au niveau d'avant ; le gain du changement 1 sur les options jouées disparaît presque, celui du repérage reste. Détail : `docs/INDICATEURS_V2.md` § 110.

**Banc de profils Vision 75 / 40, version finale (50 matchs, `L42b-3-profil-vision-75-40-50`).** Écart haut − bas : passes de plus de 30 m + 12,3 points [11,6 ; 13,0] (L42a : + 12,9) ; changements de côté + 8,5 [8,0 ; 9,0] ; passes progressives + 10,0 [9,3 ; 10,7] ; entre les lignes − 9,3 ; options évidentes ignorées par décision + 0,07 [0,01 ; 0,13] (Vision 75 en ignore un peu plus : il en voit davantage). La signature de Vision reste nette ; bien voir ne fait pas jouer davantage le joueur libre. (Le banc `L42b-profil-vision-75-40-50` mesure la première version.)

**Bilan.** Le repérage hors portée fait jouer long et renverser la Vision moyenne, sans coût ; l'espace devant le receveur, compté avec le trajet du ballon, ne coûte plus rien mais rapporte peu. La cause restante des options ignorées est la valeur (47 % des ignorées). Cibles reportées au `L43` (décision du propriétaire ci-dessus).

**Points incertains.** Les deux constantes n'ont pas de chiffre réel. À voir à l'écran : un milieu de Vision moyenne qui renverse vers un ailier seul hors de sa portée habituelle.

**Durée.** Estimée 2 h 30 ; réelle environ 2 h 50 (analyse 20 min, développement 50 min, tests et graines 30 min, mesures et lectures 40 min, documentation et clôture 30 min ; non chronométrée, estimée d'après l'horodatage), + 13 %. Temps machine hors total : sept séries de 100 matchs (≈ 15 à 20 min chacune, dont trois obsolètes), trois bancs de profils de 50 matchs (≈ 10 min), deux suites complètes (3 min 41, 4 min 27), empreintes deux fois (≈ 3 min).
