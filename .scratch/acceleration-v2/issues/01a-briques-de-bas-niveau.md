# 01a: Accélérer les briques de bas niveau du moteur V2, résultat identique

**Chantier :** `acceleration-v2` (`spec.md`). **Catégorie :** mesure (outillage, performance).

**Constat vérifié (30/11/2026) :** voir `spec.md`. Un `Vec2` (dataclass gelée) coûte 0,32 µs par opération contre 0,21 µs pour une classe à `__slots__` restée immuable (micro-mesure du 30/11/2026) ; plusieurs dizaines de millions de `Vec2` par match. `_s_curve` (1 M d'appels pour 15 min), `effective_rating` (2,5 M), `_lerp` (cache `lru_cache` à clés flottantes, fuite mémoire relevée au `v2-realisme/27d`) et `dataclasses.replace` (250 000) sont appelés à chaque pas.

**What to build :** réécrire, sans changer aucun résultat, `Vec2` (classe à `__slots__`, immuable, même `repr`, même égalité, même hachage), le chemin rapide de `effective_rating`, et les appels de bas niveau de `movement.step` et `match._step_player`, là où la mesure montre un gain. Un essai sans gain mesurable est retiré.

**Hors de ce ticket :** algorithmes des modules de jeu (`01b`), suite pytest (`01c`), parallélisme (déjà fait au `bench_series`).

**Attributs :** aucun.

**Status:** livré (30/11/2026), validé expert + QC

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 15 min |
| Développement | 35 min |
| Tests unitaires et comportementaux | 25 min |
| Intégration et vérifications | 45 min |
| **Total (travail effectif)** | **2 h** |

Confiance : moyenne. Hypothèses : les gains se cumulent sans changer l'ordre des opérations flottantes ; `Vec2` n'est jamais introspecté comme dataclass par la V2 (vérifié : `dataclass_codec` ne sert qu'à la V1).
Temps machine, non compté : chrono et empreintes de 4 matchs avant / après (environ 2 × 6 min), suite complète (environ 15 min).

## Acceptance criteria

- [x] Empreintes identiques avant / après sur les matchs `k = 0, 1, 2, 3` (graine d'audit, 90 min, `mesures/chrono-empreinte.py`) : `181ef2b67a8056b6`, `4b5a9fe9b6213ea5`, `fe333e502e7a7caf`, `5cede36108a72bfb` des deux côtés (`mesures/01a-chrono.txt`) ; matchs de 10 min `k = 0, 1` aussi identiques, deux exécutions
- [x] Rapport `measure_v2` de 2 matchs identique avant / après, hors « secondes par match » : 1 148 indicateurs, seul « temps de calcul par match (s) » diffère
- [x] Temps moyen d'un match de 90 min (mêmes 4 matchs, mesures avant / après sur le même conteneur, sans autre charge) réduit d'au moins 10 % : 127,9 s → 109,0 s, **− 14,8 %** (chaque match entre − 13,5 % et − 16,5 % ; avant et après lancés côte à côte, même charge)
- [x] `Vec2` reste immuable (affectation refusée), garde son `repr`, son égalité et son hachage : tests ajoutés (`tests/test_v2engine_geometry.py`, plus copie, pickle et filtrage par motif)
- [x] Aucune constante, aucune règle de jeu, aucun tirage modifié ; aucun fichier protégé touché (fichiers : `v2engine/geometry.py`, `attributes.py`, `movement.py`, `match.py`)
- [x] Suite complète : 3 668 passés plus les tests ajoutés, 0 échec, 0 ignoré : 3 972 passés, 14 désélectionnés (13 min 57 s), dont 289 cas paramétrés du recadrage regroupés ensuite en un seul test (fichiers relancés : 63 passés) ; compte final 3 684 collectés (+ 16 : 8 `test_v2engine_geometry`, 6 `test_v2engine_courbe_attributs`, 2 `test_v2engine_evitement`)
- [x] Durée réelle relevée et comparée à l'estimation (rapport de clôture et `docs/agents/suivi-estimations.md`) : 55 min pour 2 h estimées (− 54 %, voir Comments)

## Comments

**30/11/2026, lancement.** Demande du propriétaire : « crée et lance un ticket d'accélération pour accélérer les tests matchs afin qu'ils soient moins longs ». Estimation annoncée : 2 h, confiance moyenne.

**30/11/2026, réalisation.** Quatre changements, chacun à résultat identique :
1. `Vec2` : dataclass gelée remplacée par une classe à `__slots__` dont le constructeur écrit les slots par leurs descripteurs ; `__setattr__` et `__delattr__` lèvent `FrozenInstanceError` comme avant ; `repr`, `==` (même classe seulement), `hash((x, y))`, `__match_args__` et `__reduce__` (copie, pickle des processus de `bench_series`) reproduits. Construction 0,146 µs contre 0,252 µs (micro-mesure). Dix millions de `Vec2` par quart d'heure de jeu.
2. `attributes._s_curve` (1 M d'appels par quart d'heure) et `geometry.clamp_to_pitch` (0,9 M) : `min`/`max` réécrits en comparaisons qui choisissent le même opérande que les fonctions natives (NaN et zéro signé compris, vérifié par des tests sur grille contre l'ancienne écriture) ; `tanh(pente)` en cache ; le point déjà dans le terrain est rendu tel quel.
3. `movement.step` : normes des vitesses (`velocity.length()`, `new_velocity.length()`, `delta.length()`) calculées une fois au lieu de deux à quatre.
4. `match._step_player` : côté d'évitement posé sur l'état neuf rendu par `step` au lieu d'un `dataclasses.replace` (250 000 copies complètes par quart d'heure) ; copie gardée si `step` rend l'état reçu (test).

Écarté : chemin rapide de `effective_rating`, parce que le mode `--profil` de `measure_v2` remplace `condition.player_attribute` et que l'appel doit rester ; le gain attendu était faible (environ 1 %).
Profil après le 01a (cProfile, 15 min) : `Vec2.__init__` 2,3 s propres sur 63 s ; restent pour le `01b` `freinage` (`_air_steps`, 4,2 M d'appels), `bloc.reference`, `defense.update`, `occasion`, et `min`/`max` dispersés.

**30/11/2026, clôture (passage 1).** Expert : APPROVED. QC : VALIDÉ. Décision de clôture : VALIDÉ (`cloture.py decision`). Anomalie bloquante : aucune. Remarques facultatives de l'expert : A1, cache `_TANH_SLOPE` sans borne, sans risque avec deux pentes constantes, à remplacer par deux constantes précalculées si des pentes calculées apparaissent ; A2, durée réelle à relever (fait ci-dessous). À surveiller selon l'expert : toute future introspection de `Vec2` comme dataclass (`asdict`, `fields`). Il faudrait alors sérialiser `x` et `y` explicitement.

**Durée réelle.** Environ 55 min de travail effectif (analyse 15, développement 15, tests 10, intégration 15) pour 2 h estimées, soit − 54 %. Cause de l'écart : le profil a montré dès le début que le parallélisme existait déjà (`bench_series`), et les quatre changements retenus sont mécaniques ; les mesures (chrono, empreintes, suites) ont tourné pendant la rédaction. Durée à l'horloge de la session hors attentes machine, non chronométrée. Temps machine hors total : deux suites complètes (16 min 12 s avant ; 14 min 03 s sur l'état final), une suite intermédiaire (13 min 57 s), 2 × 4 matchs de 90 min chronométrés (environ 8 min), deux profils de 15 min, `measure_v2` sur 2 matchs. 16 tests ajoutés (suite : 3 684 passés).
