# SCE-01 — Batterie de scénarios canoniques

Créé le 17/12/2026 (DEC-092), lot `methode/SCE-01` (5 h), section « Outillage et méthode ». **Statut (18/12/2026) : runner en fenêtre observée écrit (`scripts/scenarios.py`, DEC-117) ; S1 observé mesuré (60 matchs, indices 201 à 260, rapport `.scratch/v2-realisme/mesures/sce-01-S1-20261218.md`) ; S2 relevé au passage ; S3, S4 en dette (D-30) ; S5 à S8 à définir avant leur série.**

**Pourquoi :** le propriétaire a posé comme cible des matchs à scénarios réalistes (fin de match, score, fatigue, infériorité numérique, coups de pied arrêtés). `L73` (limites connues et adaptation au score) et `L78` (gestion du score) en dépendent sans la spécifier. La batterie rend « fin de match réaliste » mesurable.

## Statut de la batterie (18/12/2026) : livraison partielle, 2 scénarios sur 8

Réserve du propriétaire du 18/12/2026 : « Acceptable comme livraison partielle à condition de le dire dans le document ». **La batterie complète n'existe pas.** `SCE-01` a livré le runner en fenêtre observée et deux scénarios mesurés ; les six autres restent à faire, repris au lot indiqué (juste-à-temps, DEC-108 : aucun ticket créé maintenant, dettes D-30 et D-32).

| | Scénario | Statut | Repris au lot | Dette |
|---|---|---|---|---|
| S1 | Mène à la 85e | **mesuré** (fenêtre observée, 60 matchs, indices 201 à 260) | rejoué à `L78` (gestion du score) | D-29, D-31 |
| S2 | Mené à la 85e | **mesuré** (même série ; centres par minute non relevés) | rejoué à `L78` | D-29 |
| S3 | Supériorité numérique | **bloqué** : aucune exclusion dans V2 | `L91` (après la calibration) | D-30 |
| S4 | Infériorité numérique | **bloqué** : idem | `L91` | D-30 |
| S5 | Corner à la 90e | **non défini, non mesuré** ; source de trace notée, non vérifiée | `L60` (phase 5) | D-32 |
| S6 | Centre en retrait | **non défini, non mesuré** ; idem | `L52` (phase 2) | D-32 |
| S7 | Gardien qui relance sous pressing | **non défini, non mesuré** ; idem | `L102` (après la calibration ; `L148` clos le 22/12/2026) | D-32 |
| S8 | Contre après une perte au milieu | **non défini, non mesuré** ; idem | `L150` (après la calibration) | D-32 |

Chaque scène S5 à S8 est définie (rayons, distances, fenêtres de temps), sa source vérifiée dans la trace et sa baseline mesurée **au lancement du lot repris**, avant son code moteur, avec `scripts/scenarios.py` étendu.

## Matchs joués par SCE-01 (réserve du propriétaire du 18/12/2026 sur les 6,5 buts par match)

- **Build** : `claude/v2-realisme-staging` à `7876dc1` ; aucun fichier de `v2engine/`, `ligue1sim/` ni `data/` n'a changé depuis `928393f`, build de la baseline staging 20 matchs (`git log 928393f..7876dc1`, vide sur ces dossiers). Contrôle : `scripts/scenarios.py` rejoué sur les indices 1 à 20 redonne **exactement**, match par match, les buts de la baseline staging (5,1 ; `.scratch/v2-realisme/mesures/sce-01-controle-indices-1-20-20261218.json`). Hypothèse (a), build différent : écartée.
- **Équipes** : celles du banc, sans sélection : indice `k`, Ligue 1, `clubs[2k mod 18]` contre `clubs[2k+1 mod 18]`, les mêmes 9 affiches que la baseline staging. Hypothèse (b), équipes plus contrastées choisies pour SCE-01 : écartée ; ce n'est pas un choix de configuration.
- **Cause (c), variation d'échantillon** : 6,52 buts sur 60 matchs (écart-type 2,49, erreur type 0,32) contre 5,10 sur 20 matchs (écart-type 2,29, erreur type 0,51) : écart 1,42 pour une erreur type de l'écart de 0,61, **2,3 erreurs types** (l'erreur type de la baseline à 20 matchs compte aussi). Contre la référence main 5,7 (100 matchs, build post-`L43b`, autre build) : environ 2 erreurs types. Tranché le 18/12/2026 par une série de 100 matchs du build staging (indices 21 à 120) : 6,02 buts, IC [5,54 ; 6,50] ; la baseline à 20 matchs était basse ; moyenne du build portée à 6,02, 5,1 gardé comme référence appariée de CAL-01, SCE-01 non réuni à la moyenne (DEC-118, dette D-33). Les écarts de 2 buts ou plus (38 matchs sur 60) suivent le volume de buts du moteur (D-01), pas une configuration.

## Protocole commun

- **État initial figé** : score, minute, personnel, fatigue (réserve d'énergie de chaque joueur), possession et position du ballon quand le scénario le précise.
- **Série** : 10 matchs (ou 10 rejeux de la scène) par scénario, **graines 201 à 210**, PC, machine seule ; jeu jusqu'à la fin du temps réglementaire et du temps additionnel.
- **Référence** : le même scénario joué sans l'élément déclencheur quand il existe (S3 et S4 contre 11 contre 11 à la même minute ; S1 et S2 contre 0-0 à la 85e).
- **Sortie** : `.scratch/v2-realisme/mesures/sce-01-S<n>-<date>.md` (mesures, référence, écart) et ce qui doit se voir à l'œil, relu au visionnage suivant (`docs/GRILLE_VISIONNAGE.md`, item f).

## Runner

**Décision du 18/12/2026 (DEC-117, avis de Fred niveau 3, option A du propriétaire « Option A comme Fred, mesure S1 sur matchs entiers ») :** l'injection d'un état initial demande du code moteur (`simulate_match`, `v2engine/match.py:2131`, part toujours du coup d'envoi ; le score n'est lu nulle part pour le jeu ; aucun carton rouge). Le lot s'est arrêté avant le code. `scripts/scenarios.py` joue donc les matchs **en entier** (graines et affiches du banc, indice `k` : `AUDIT_SEED + k`) et lit la fin de match dans la trace : fenêtre de la minute jouée `--de` (85 par défaut) au coup de sifflet final, chaque équipe classée par son score réel à cette minute (mène, égalité, mené). On parle de « S1 observé », jamais de « S1 injecté ». Mesures M1 à M6 : docstring du script et critères du ticket. Le runner d'injection reste une dette (D-29, lot porteur `L78`). Critère d'arrêt : au moins 5 équipes par groupe comparé, sinon extension aux indices 211 à 260.

Usage : `.venv\Scripts\python.exe -m scripts.scenarios --debut 201 --matchs 10 --processus 10 --json sortie.json`.

Texte d'origine (17/12/2026) : aucun runner d'état initial n'existe au 17/12/2026 : `scripts/bench_series.py` part toujours du coup d'envoi à 0-0, 11 contre 11 ; aucun script de `scripts/` n'injecte score, minute ou personnel (vérifié le 17/12/2026). Le lot écrit `scripts/scenarios.py` (outillage, hors moteur) : construction du match par l'API publique de `v2engine`, état initial appliqué avant la première action, mêmes indicateurs que `bench_series`. **Si une injection demande un changement de `v2engine/`** (par exemple démarrer à la 85e avec un score, ou retirer un joueur), le lot s'arrête et la question part au propriétaire : ce serait du code moteur, hors de ce lot.

## Les huit scénarios

| | Scénario | État initial | Mesures | À l'œil | Dépend de |
|---|---|---|---|---|---|
| S1 | **Mène 1-0 à la 85e** (vu du côté de l'équipe qui mène) | 1-0, 85e, 11 contre 11, fatigue de fin de match | temps de possession de l'équipe qui mène ; joueurs dans ses 30 m ; fautes tactiques ; temps de jeu effectif | bloc bas, gardien dans sa surface, gestion du temps additionnel | rien (baseline possible dès le runner) |
| S2 | **Mené 0-1 à la 85e** | 0-1, 85e | pressing haut (joueurs à plus de 40 m de leur but) ; centres par minute ; gardien hors de sa surface (fréquence, durée) | pressing haut, gardien qui monte au corner | `L78` (gardien qui monte : absent avant lui, mesuré à 0) |
| S3 | **Supériorité numérique 20 min** | 0-0, 70e, adversaire à dix | largeur du bloc ; surnombre dans le dernier tiers ; tirs par minute (contre 11 contre 11) | domination, largeur | jeu à dix : `L91` (après la calibration) ; à vérifier : le moteur joue-t-il un match à dix sans code nouveau ? |
| S4 | **Infériorité numérique 20 min** | miroir de S3 | compacité ; hauteur de ligne ; temps de possession subie | bloc resserré, axe protégé | idem S3 |
| S5 | **Corner à la 90e** | corner pour l'équipe menée, 90e, temps additionnel | placement offensif ; placement défensif ; issue (tir, dégagement, faute) | surface chargée, marquage | `L60`, `L61` (corners travaillés) |
| S6 | **Centre en retrait** | attaque sur un côté, ballon en retrait à 10 m du but | position du milieu axial et du central du côté faible ; issue | défense du centre en retrait | `L52` |
| S7 | **Gardien qui relance sous pressing** | gardien ballon en main ou au pied, deux attaquants pressent | type de relance ; issue (perte, dégagement, passe réussie) ; temps de décision | relance sûre, pas de « gardien kamikaze » | `L102` |
| S8 | **Contre après une perte au milieu** | perte au rond central, transition adverse | joueurs qui reviennent derrière le ballon ; délai du premier sprint ; issue (tir, faute, dégagement) | repli, faute tactique | `L150` (après la calibration) |

Les scénarios dont la dépendance n'est pas livrée se mesurent quand même : la valeur nulle ou fausse est la baseline, pas un échec.

**Mode de mesure depuis DEC-117 :**
- S1, S2 : fenêtre observée de fin de match (fait : S1 observé et S2 relevés le 18/12/2026, 60 matchs ; S1 : l'équipe qui mène joue plus haut qu'à égalité, M2 −0,38 joueur dans ses 30 m, M5 +0,44 joueur à plus de 40 m, IC excluant 0 ; inverse d'un bloc bas, cause probable la force des équipes, dette D-31 ; S2 : aucun écart). Les centres par minute de S2 ne sont pas encore relevés (à ajouter au runner à la reprise, `L78`).
- S3, S4 : non mesurables (aucune exclusion dans V2), dette D-30, lot porteur `L91`.
- S5 à S8 : scènes repérées dans les traces de matchs entiers, pas injectées ; définitions (rayons, distances, fenêtres de temps) écrites avant chaque série ; effectif non fixé d'avance. Sources de la trace repérées, à vérifier au lancement de chaque scène : S5 corners (`RestartEvent`, `kind` corner ; sous-population « fin de match, équipe menée » à part, rare) ; S6 centre en retrait (`DecisionRecord` passe et piste du ballon `ball_track`, zone de réception à définir) ; S7 relance du gardien sous pressing (`RestartEvent` sortie de but, ballon tenu par le gardien dans `ball_track`, adversaires proches dans `ticks`) ; S8 contre après une perte au milieu (`TraceEvent` de perte, lieu lu dans `ball_track`, joueurs derrière le ballon dans `ticks`).

## Calendrier

- S1 : baseline au premier lancement du runner (10 rejeux, environ 15 min). Fait le 18/12/2026 en fenêtre observée : 10 matchs non lisibles (4 équipes à égalité), extension à 60 matchs (8 min de machine au total, PC).
- S2 à S8 : à la fin de la partie 3 ou au prochain CAL-01, sur décision du propriétaire.
