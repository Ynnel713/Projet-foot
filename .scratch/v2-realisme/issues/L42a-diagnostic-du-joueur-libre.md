# L42a: Joueur libre : diagnostic (options évidentes ignorées, signature de Vision)

**Découpé du lot `L42` le 08/12/2026** (estimation du lot au-delà de 4 h ; accord du propriétaire : « Oui, lance L42a », 08/12/2026). Détail d'origine : `30a-options-offensives-ignorees-diagnostic.md`.

**What to build :** voir le ticket `30a` (points 1 à 6) : options offensives évidentes, cause de celles qui sont ignorées, ce qui est joué à la place et perdu dans les 5 s, saturation de la zone visée, signature de Vision (match normal et banc de profils 75 / 40), recommandation chiffrée pour le `L42b`. Aucune modification du jeu.

**Blocked by :** aucun.

**Bloque :** `L42b`.

**Status:** livré (08/12/2026), validé expert + QC

## Estimation et définition

**Estimation au lancement :** analyse 30 min, développement 1 h, tests 30 min, intégration et vérifications 40 min, **2 h 40**, confiance moyenne. Temps machine, hors total : deux séries de 50 matchs (`main` et branche, ≈ 10 min chacune), banc de profils Vision 75 / 40 sur 50 matchs (≈ 10 min), suite complète (≈ 4 min), empreintes (≈ 2 min).

**Définition retenue** (proposée par Claude, validée par délégation du propriétaire : « Considéré que je valide automatiquement tes recommandations », 07/12/2026). Une **option offensive évidente** se lit sur le monde réel du pas : coéquipier de champ libre au sens du bloc (aucun adversaire à moins de `bloc.FREE_M`, 9 m, sans seconde constante), plus près du but adverse que le porteur ou dans un couloir extérieur (`couloirs.EXTERIEURS`, 09a), passe au sol réussie au moins à `off_ball.OPEN_LANE_PROBABILITY`, pas en position de hors-jeu (tolérance de l'arbitre). Causes d'une option non jouée, dans l'ordre où la décision l'écarte : hors portée de Vision ; passe clé non repérée au tirage ; hors-jeu perçu ; écartée en contre-attaque ; envisagée en relance longue seulement (15a) ; écartée par le geste ; envisagée, moins bien notée (écart de valeur réelle) ; mieux notée mais perdue à la perception des adversaires (08d) ; mieux notée mais perdue à l'erreur de perception (Decisions, Composure, goût du risque). Le champ de vision (08a) ne filtre que les adversaires : un coéquipier n'est jamais « oublié » dans le moteur actuel. Perte dans les 5 s : une perte (`PERTE`) de l'équipe du porteur dans les 5 s qui suivent sa décision. Saturation : adversaires de champ perçus à 6, 9, 12 et 15 m du point visé. Signature de Vision, par décision de passe : passe de plus de 30 m, progressive (au moins 10 m gagnés vers le but), changement de côté (receveur de l'autre côté de l'axe, plus de 25 m en largeur), entre les lignes (receveur plus avancé que la hauteur moyenne des milieux adverses, moins que leur avant-dernier joueur, dans la largeur de leurs défenseurs) ; par tranche de Vision (45 et moins, 46 à 64, 65 et plus), découpée par tiers du terrain, par ligne du porteur et par tranche de Flair.

## Acceptance criteria

- [x] Scène fixe : ailier seul à 34,7 m, porteur à Vision 55 (portée 24,4 m) : option détectée évidente, cause « hors portée de Vision » (`test_lone_winger_at_35_m_is_obvious_and_out_of_vision_range_at_vision_55`)
- [x] Scène en zone de construction : ailier hors de portée de Vision envisagé en relance longue : cause « envisagée en relance longue seulement », jamais « hors portée de Vision » (`test_winger_out_of_vision_range_offered_as_a_long_ball_in_build_up_is_not_called_out_of_range`)
- [x] Aucun tirage de plus : flux `PERCEPTION` et `DECISION` dans le même état avec ou sans le relevé (`test_the_audit_draws_nothing_the_options_and_the_streams_are_unchanged`) ; empreintes de 3 matchs de 30 min identiques à `main` (PC : `cecdb54ea8f9`, `dc90d1152ecd`, `b060ceb3f0b7`, deux exécutions de la branche)
- [x] Série de 50 matchs (PC) : les 3 722 indicateurs existants identiques à `main`, match par match ; rapport ci-dessous
- [x] Banc de profils Vision 75 / 40 sur 50 matchs (PC) : écarts avec intervalle ; croisement Vision × Flair rapporté
- [x] Recommandation chiffrée pour le `L42b` (ci-dessous)
- [x] Suite complète (PC, en parallèle) : 4 306 passés, 5 ignorés (tests NLG, venv absent), contre 4 299 après le `L22` : 7 cas ajoutés ; durée réelle relevée

## Comments

### Clôture (08/12/2026, passage 1)

- Expert : `APPROVED`, sans réserve. Remarques facultatives : A1, deux tests de scène conditionnels sur la cause ; A2, les causes sont comptées aussi dans les décisions où une autre option évidente est jouée ; A3, un coéquipier libre d'un couloir extérieur derrière le porteur compte comme évident ; A4, coût en calcul non mesuré. A2 et A3 sont à prendre en compte dans les cibles du `L42b`, et l'écart de 0,15 sur les options ignorées demandera plus de 50 matchs.
- Contrôle qualité : `VALIDÉ` (remarques de style non bloquantes).
- Décision de clôture : `VALIDÉ` (expert APPROVED, QC VALIDÉ).

### Rapport d'implémentation (08/12/2026, PC)

**Fait.** Module `v2engine/joueur_libre.py` (mesure seule) : options évidentes sur le monde réel, cause de chaque option non jouée, ce qui est joué à la place, saturation perçue du point visé, nature de la passe décidée. `decision.choose_action` transmet ce qu'elle a déjà calculé (`Action.audit` : coéquipiers vus, non jugés hors-jeu, candidats ; options évaluées ; valeur perçue sans erreur du choix), sans tirage ; `match._audit_free_player` complète l'entrée du journal (`DecisionRecord.free_player`), à part de `_record_decision`, que sept sondes de mesure enveloppent avec sa signature. Relevé : `Collector.on_free_player`, `measure_v2.free_player_report` ; `bench_series --niveaux` (banc de profils à notes réalistes). Diff de code moteur : environ 240 lignes (dont 200 dans le nouveau module).

**Jeu inchangé.** Empreintes identiques à `main` (3 matchs de 30 min) ; série de 50 matchs : les 3 722 indicateurs existants identiques, match par match (`L42a-avant-50.json`, `L42a-apres-50.json`, `L42a-comparaison-50.log`).

**Diagnostic (50 matchs, `L42a-apres-50.json`, chiffres détaillés : `docs/INDICATEURS_V2.md` § 109).** Une décision sur deux a une option évidente ; elle n'est jouée que 20 % du temps. Causes des options ignorées : moins bien notée par la valeur (42 %, écart moyen 0,36 de la valeur du choix), hors portée de Vision (35 %), mieux notée mais perdue à l'erreur de perception (18 %) ; le reste est marginal (perception des adversaires 2,6 %, relance longue 1,2 %, passe clé non repérée 1,0 %, hors-jeu perçu 0). À la place : conduite (36 %), passe en retrait (22 %), latérale (19 %), vers l'avant (19 %). Les décisions qui ignorent l'option perdent le ballon dans les 5 s à 25,8 %, contre 16,7 % quand elle est jouée. Saturation : à 9 m du point visé, 3 adversaires perçus ou plus dans 35,8 % des actions perdues dans les 5 s, contre 27,9 % des autres (à 12 m : 58 contre 48 %).

**Signature de Vision.** En match normal, la tranche 46 à 64 (la majorité des joueurs) ne joue presque jamais long : 0,8 % de passes de plus de 30 m, 1,2 % de changements de côté, contre 10,4 et 8,1 % à 65 et plus (marche due à la portée de Vision, 30 m à 62). Banc 75 / 40 : écart net sur les passes longues (+ 12,9 points), les changements de côté (+ 9,2) et les passes progressives (+ 10,1) ; Vision 75 joue moins entre les lignes (− 9,4 points) ; **aucune différence sur les options évidentes ignorées** (+ 0,05 par décision, IC [− 0,02 ; 0,11]) : bien voir ne fait pas jouer le joueur libre, la valeur le classe derrière. Flair ne change pas la signature (à Vision 75, passes longues de 13,9 à 15,3 % selon Flair).

**Recommandation pour le `L42b` (à proposer avant le code).**
1. Valeur de l'espace devant le receveur libre (cause n° 1, 42 %) : en premier, série à part. Cible : option évidente jouée de 20 à au moins 30 % des décisions qui en ont une, sans hausse des pertes dans les 5 s.
2. Repérage au-delà de la portée (cause n° 2, 35 %) : chance de repérer un coéquipier libre hors portée, croissante avec Vision, plutôt qu'une portée allongée pour tous (la marche entre 46-64 et 65+ est déjà brutale). Cible : passes de plus de 30 m de la tranche 46 à 64 de 0,8 à au moins 4 % des passes, Vision 65+ inchangée à ± 2 points ; repère réel (part des passes longues par match) à sourcer.
3. Écart cible Vision 75 − 40 : options évidentes ignorées par décision au moins 0,15 plus bas à Vision 75 (aujourd'hui + 0,05, non significatif) ; passes longues et changements de côté : garder un écart d'au moins 8 points (aujourd'hui 12,9 et 9,2).
4. Saturation (partagée avec `v2-collectif/15d`) : rayon 9 m (`bloc.FREE_M`, une seule distance), 3 adversaires perçus ou plus.

**Points incertains.** « Entre les lignes » : définition de mesure (hauteur moyenne des milieux adverses, avant-dernier adversaire, largeur des défenseurs), plus large qu'une lecture vidéo (24 à 33 % des passes). Une option reste comptée à chaque décision où elle demeure évidente (deux décisions par seconde balle au pied) : les volumes par match surcomptent les situations, les parts restent comparables. Tranche Vision 45 et moins en match normal : surtout des gardiens (dégagements longs).

**Durée.** Estimée 2 h 40 ; réelle environ 2 h 20 (analyse 35 min, développement 55 min, tests et correction des sondes 25 min, mesures et rapport 25 min ; non chronométrée, estimée d'après l'horodatage), − 12 %. Temps machine hors total : trois séries de 50 matchs (≈ 10 min chacune), deux suites complètes (2 min 16, 3 min 45), empreintes (≈ 3 min).
