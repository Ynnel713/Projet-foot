# 52b: Recaler le tirage du choix du porteur

**Chantier :** `v2-realisme` (demande du propriétaire du 03/12/2026 : « Lance le 52 » ; deuxième partie du ticket `52`, après le banc `52a`). **Priorité :** P2. **Catégorie :** calibration (moteur).

**Constat :** voir `51` et `52a`. Le tirage du choix fait passer trop souvent (structure) et aplatit la courbe du meilleur choix chez les bons joueurs (amplitude).

**What to build :** appliquer dans `decision.choose_action` la structure de tirage et les valeurs de `_ERROR_POINTS` validées par le propriétaire à l'issue du `52a` ; adapter les tests ; vérifier en match.

**Ce qui changera dans le jeu (attendu) :** le porteur garde plus souvent le ballon quand la conduite est la meilleure option, passe moins dans les pieds d'un adversaire ; les meilleurs joueurs (Decisions élevée) se trompent nettement moins que les faibles.

**Attributs :** Decisions (amplitude) ; Composure et Anticipation inchangées.

**Blocked by :** `52a`. **Bloque :** —

**Status:** à faire — critères chiffrés et estimation posés à l'issue du `52a`

## Proposition issue du `52a` (à accepter par le propriétaire avant le code, réserve A3)

- Structure S2 : une erreur par option ; chaque direction de conduite garde son erreur `felt` pendant la possession, sans second tirage ; exception à la tranche Decisions 0-40 (conduites − 13 à − 15 points).
- `_ERROR_POINTS` : (11 : 3,0), (40 : 0,66), (55 : 0,33), (75 : 0,11), (99 : 0,06). La valeur 3,0 est la borne haute de la recherche (réserve A1).
- **Règle de regroupement des conduites (réserve A2)** : dans l'ordre des directions (`DRIBBLE_DIRECTIONS_DEG`), une direction est écartée si sa valeur **perçue** (`seen_as`) diffère de moins de 0,01 × |meilleure valeur réelle| de celle d'une direction déjà gardée ; même règle que `banc_tirage_choix.distinct_dribbles`. Test : directions à valeurs perçues égales contre six passes égales, part des conduites environ 1/7 (comme `test_equal_options_dribble_share[S2]`).
- À surveiller (réserve facultative A5) : tranche 65-75 (marge de 2,4 points au banc) ; repère 75 à 0,10 si la série le confirme.

## Critères pressentis (à confirmer à l'issue du `52a`)

- Meilleur choix suivi en match (`scripts.measure_v2_meilleur_choix` et relevé du `51`) à ± 5 points de la courbe validée par tranche de Decisions.
- Part des conduites choisies à ± 5 points de la part des conduites meilleur choix réel.
- Série de 100 matchs appariés avant/après (`bench_series`) : passes au sol contrées, pertes de balle, conduites et passes par match, tirs et buts ; aucun indicateur hors de ses bornes (`docs/INDICATEURS_V2.md`) sans accord du propriétaire.

## Comments
