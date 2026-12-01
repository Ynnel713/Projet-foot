# 01b: Accélérer les calculs des modules de jeu V2, résultat identique

**Chantier :** `acceleration-v2` (`spec.md`). **Catégorie :** mesure (outillage, performance).

**Constat vérifié (30/11/2026) :** profil d'un match de 15 min : `freinage` (`_air_steps`, `_air_time` : 4 M d'appels), `bloc.reference`, `defense.update` et `_leaves_uncovered`, `occasion.situation_danger` et `shooting._flight_shares`, `min`/`max` avec fonction de clé.

**What to build :** sur le profil refait après le `01a`, réduire les calculs redondants des modules de jeu (calculs refaits dans un même pas, boucles de vol recalculées) sans changer aucun résultat.

**Blocked by:** 01a.

**Status:** livré (30/11/2026), validé expert + QC (réserve A1 du passage 2 acceptée par le propriétaire : critère de 15 % non atteint, suite au `01b2`)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 20 min |
| Développement | 40 min |
| Tests unitaires et comportementaux | 25 min |
| Intégration et vérifications | 45 min |
| **Total (travail effectif)** | **2 h 10** |

Confiance : moyenne. Hypothèses : les calculs ciblés sont purs (mêmes entrées, même sortie) ou leur mémoire est vidée quand leur état change ; si `bloc.reference` ou `defense` demandent une invalidation difficile à prouver, ils partent dans un ticket `01b2`, annoncé.
Temps machine, non compté : profils de 15 min, chrono et empreintes de 4 matchs avant / après (environ 8 min), suite complète (environ 15 min).

Profil d'ouverture (30/11/2026, après le `01a`, cProfile, 15 min de jeu) : `freinage` en vol (`_air_steps` 4,2 M d'appels de générateur, `stepped_travel_time_s` 3,7 s cumulées sur 63 s) ; `occasion.update` 7,2 s cumulées (`shooting._height_at_s` 4,9 s) ; `defense.update` 9,0 s ; `bloc.reference` 3,9 s ; recherche du gardien sorti dans `_step_player` (4,7 M d'itérations). Diagnostic : sur 291 330 tables de vol demandées en 10 min de jeu, 291 328 portent sur la même vitesse (30 m/s, pas de 0,1 s), recalculée pas à pas à chaque appel.

## Acceptance criteria

- [x] Empreintes identiques avant / après (`k = 0, 1, 2, 3`) : `181ef2b67a8056b6`, `4b5a9fe9b6213ea5`, `fe333e502e7a7caf`, `5cede36108a72bfb` des deux côtés, trois chronos dont un après le correctif A1 (`mesures/01b-chrono.txt`) ; matchs de 10 min `k = 0, 1` identiques après chaque changement
- [~] Temps moyen d'un match de 90 min réduit d'au moins 15 % de plus par rapport à l'état après le `01a` : **non atteint**, − 14,8 % (115,8 s → 98,7 s, chrono 1, avant le verrou de A1) ; chrono 2 avec une série de retouches de `movement.py` depuis retirée : − 13,1 % (113,3 s → 98,5 s) ; chrono 3 sur le code final, verrou compris, suite complète en parallèle : − 12,8 % (112,0 s → 97,7 s) : gain réel de 13 à 15 %. Clôture à ce niveau décidée par le propriétaire (« Clôturer + ouvrir 01b2 »), suite au ticket `01b2`
- [x] Rapport `measure_v2` de 2 matchs identique avant / après, hors temps de calcul : 1 148 indicateurs ; en mode `--profil Pace` (qui remplace `player_attribute`) : 1 202 indicateurs ; seul « temps de calcul par match (s) » diffère
- [x] Aucune constante, règle ni tirage modifié ; suite complète verte (3 684 passés plus les tests ajoutés) : 3 694 passés, 14 désélectionnés, 0 échec, 0 ignoré (13 min 03 s, après le correctif A1 ; + 10 : 8 `test_v2engine_freinage`, 1 `test_v2engine_possession`, 1 `test_v2engine_condition`)
- [x] Durée réelle relevée et comparée à l'estimation : 55 min pour 2 h 10 estimées (− 58 %, voir Comments)

## Comments

**30/11/2026, lancement.** Demande du propriétaire : « oui lance le 01b ». Estimation annoncée : 2 h 10, confiance moyenne.

**30/11/2026, réalisation.** Changements retenus, chacun à résultat identique :
1. `freinage` : tables de vol mémorisées par (vitesse, pas), prolongées à la demande, bornées à 64 tables ; `stepped_travel_time_s` en vol cherche le pas par dichotomie dans les fins de pas (mêmes valeurs, même premier pas que la boucle ; NaN rend `None` comme la boucle). `stepped_travel_time_s` : 3,65 s → environ 1 s cumulées par quart d'heure (profil).
2. `match._step_player` : la recherche du gardien sorti (sans effet de bord) n'est évaluée que pour le désigné sur ballon libre, son seul lecteur (4,7 M d'itérations par quart d'heure supprimées).
3. `possession._cut_chance` : en flottants, sans `Vec2` intermédiaires, mêmes opérations dans le même ordre (570 000 appels par quart d'heure).
4. `perception_memory.update` : observation construite sur place (même tuple).
5. `condition.effective_rating` : une seule lecture du champ dédié (`getattr` avec sentinelle, même résultat que `hasattr` puis `getattr`) ; l'appel à `player_attribute` reste (mode `--profil`).

Essayé puis retiré : retouches de `movement.step` et de ses aides (normes calculées une fois, bornes en comparaisons), sans gain mesurable au chrono (− 13,1 % avec, − 14,8 % sans : bruit d'environ 2 %).
Écarté, renvoyé au `01b2` : cache de `bloc.reference` (3,9 s cumulées par quart d'heure, calculée 2 à 3 fois par joueur et par pas) ; les joueurs sont modifiés en place (`match.py` : collisions, gardien, tireur) et l'état du bloc est écrit à plusieurs endroits, la preuve d'identité demande un examen dédié. `defense._leaves_uncovered` tire au sort (`cover_draws`) : non touché.

**30/11/2026, décision du propriétaire** sur le critère de 15 % non atteint : « Clôturer + ouvrir 01b2 ».

**30/11/2026, validation, passage 1.** Expert : APPROVED_WITH_RESERVATIONS. A1 [réserve] : le cache global des tables de vol pouvait recevoir un pas en double si deux fils d'exécution (matchs simultanés de l'API, `api/routers/v2.py`) prolongeaient la même table, décalant ensuite toutes les estimations de vol de 0,1 s. A2 [réserve] : critère de 15 % non atteint (décision du propriétaire déjà prise). A3 [facultatif] : durée réelle à relever. QC non lancé (code repris).
**Correction de A1 (même jour)** : prolongement sous `threading.Lock` (`_AIR_LOCK`), avec revérification sous verrou du nombre de pas vus par l'appelant ; lectures sans verrou. Test ajouté : quatre fils prolongent ensemble une table vidée, 30 tours, changements de fil forcés (`sys.setswitchinterval(1e-6)`), égalité stricte avec la boucle de référence. Contrôle : le test échoue avec l'écriture d'avant le correctif (vérifié par un script hors dépôt).

**30/11/2026, validation, passage 2.** Expert : APPROVED_WITH_RESERVATIONS. A1 [réserve] : critère de 15 % non atteint (12,8 à 14,8 %). A2 [facultatif] : durée réelle (relevée ci-dessous). A3 [facultatif] : les lectures sans verrou des tables de vol supposent le GIL de CPython ; à revoir pour un Python sans GIL. QC : VALIDÉ. Réserve A1 acceptée par le propriétaire : « J'accepte la réserve A1 ». Décision de clôture : VALIDÉ (`cloture.py decision --reserves-acceptees`).

**Durée réelle.** Environ 55 min de travail effectif (analyse 15, développement 15, tests 10, intégration 15) pour 2 h 10 estimées, soit − 58 %. Cause de l'écart : le diagnostic de la table de vol (une seule vitesse demandée) a donné d'emblée le changement principal ; les candidats risqués (`bloc.reference`, `defense`) ont été sortis vers le `01b2` au lieu d'être traités ; le correctif A1 a été court. Durée à l'horloge de la session hors attentes machine, non chronométrée. Temps machine hors total : quatre profils de 15 min, trois chronos appariés de 4 matchs de 90 min, deux suites complètes (13 min 25 s, 13 min 03 s), trois `measure_v2` appariés de 2 matchs. 10 tests ajoutés (suite : 3 694 passés).
