# L115a: Comparateur du banc assaini (ticket zéro du `L115`)

**Origine :** `L115` (10/12/2026), arbitrage de l'expert, proposition manquante n° 1, retenue par le propriétaire comme condition (a) du GO : « Ticket zéro AVANT clôture de L115 : assainir le comparateur (~45 min). Aucune porte n'a de sens sans comparator fiable. Le ticket zéro passe avant la Porte A. »

**Constat :** `scripts.bench_series --comparer` déclare « écart significatif » tout intervalle à 95 % qui exclut 0, indicateur par indicateur. Sur la seconde série du `L114` (`L114b-comparaison.log`, 3 929 lignes) : 223 écarts « significatifs » (5,7 %, le taux du hasard), dont 36 sur des effectifs de 1 à 9 matchs (par exemple n = 1, écart-type nul, `L114b-comparaison.log:82`), et des indicateurs en double exact (« maximum de la série » et « maximum du match », lignes 13 et 17). Conséquence : des réserves de bruit (`L114`, réserve A2, seconde série de 100 matchs pour la lever).

**What to build (outillage seul, moteur inchangé) :**
1. Effectif minimal : un écart calculé sur moins de 10 matchs appariés n'est pas testé (`non testé`).
2. Doublons : deux indicateurs aux valeurs par match identiques, avant et après, ne comptent qu'une fois ; le second est signalé « doublon de » le premier (ordre alphabétique).
3. Contrôle des fausses découvertes (Benjamini-Hochberg, 5 %) sur les indicateurs testés : « écart significatif » seulement s'il y résiste ; un écart qui ne passe que le test brut est signalé « significatif brut » ; probabilité par l'approximation normale, comme l'intervalle actuel.
4. Bilan en fin de sortie : indicateurs, doublons, non testés, testés, significatifs bruts, significatifs après contrôle.

Constantes d'outil (ni produit, ni moteur), reprises de la proposition de l'expert acceptée par le propriétaire : effectif minimal 10, taux de fausses découvertes 5 %. Le tronc commun des portes (liste figée) viendra avec l'outillage des portes ; ce ticket l'applique à tous les indicateurs.

**Blocked by :** aucun. **Bloque :** clôture du `L115`, porte A.

**Status:** livré (10/12/2026), validé expert + QC

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 10 min |
| Développement | 30 min |
| Tests | 20 min |
| Mesure sur `L114b` et intégration | 25 min |
| **Total** | **1 h 25** |

Confiance : moyenne. Temps machine à part : suite complète (environ 5 min, PC) ; aucune série de matchs.

## Acceptance criteria

Posés avant le code (10/12/2026) :
- **Classification** : local (un outil, une fonction de lecture des écarts).
- **Critère d'arrêt** : si, sur `L114b-avant-100.json` contre `L114b-apres-100.json`, un écart que le propriétaire a jugé réel au `L114` disparaissait sans raison statistique (effectif ou doublon), revoir le seuil avant de livrer.
- [x] Aucun écart sur moins de 10 matchs n'est déclaré significatif ; doublons exacts signalés et comptés une fois ; Benjamini-Hochberg à 5 % appliqué aux testés (hors critères déclarés, voir le rapport)
- [x] Mesure sur `L114b` : significatifs bruts et après contrôle rapportés ; les 36 écarts à faible effectif n'y figurent plus
- [x] `compare` inchangé (même sortie pour ses autres usages) ; sortie ligne par ligne inchangée hors des drapeaux ; tests de la nouvelle lecture
- [x] Suite complète passée (PC, en parallèle : 4 403 passés, 5 ignorés NLG, 4 min 38) ; moteur inchangé

## Comments

### Rapport (10/12/2026)

**Code** (`scripts/bench_series.py`, outil seul ; `v2engine/` inchangé) : `p_value` (approximation normale, la même que l'intervalle) ; `screen` (doublons, effectif minimal `MIN_PAIRS` = 10, Benjamini-Hochberg au taux `FALSE_DISCOVERY_RATE` = 5 %) ; option `--criteres` (préfixes d'indicateurs déclarés avant la série, séparés par « ; ») ; drapeaux par ligne et bilan en fin de sortie. `compare` et `summary` inchangés (`scripts/decomposition_tirs.py` importe `summary`). Tests (`tests/test_bench_series.py`) : effectif minimal et doublons ; écart brut qui ne résiste pas au contrôle sur 41 tests ; probabilité cohérente avec l'intervalle à 95 % ; critère déclaré testé seul.

**Critère d'arrêt déclenché, puis résolu dans le périmètre.** Premier passage, contrôle appliqué à tous les indicateurs : sur le `L113` première version (`L113-avant-100` contre `L113-apres-100`), la hausse de charge que le propriétaire a refusée (course au-dessus de 19,8 km/h : AD + 46 m, AG + 50 m, LB + 21 m, MDC + 33 m ; km par poste + 0,11 à + 0,12) n'était plus que « significatif brut » : perte de sensibilité sur un critère bloquant. Correction, conforme à la proposition de l'expert au `L115` (contrôle « sur les indicateurs hors tronc commun ») : les **critères déclarés** avant la série sont testés seuls, à 95 %. Estimation revue en cours de ticket : 1 h 25 → 1 h 45.

**Mesures** (lecture seule des séries existantes, PC ; `--criteres "distance au-dessus de 19,8 km/h par joueur;km par joueur de champ, par poste"`) :

| Comparaison | Indicateurs | Doublons | Non testés (n < 10) | Critères déclarés significatifs | Autres : bruts → après contrôle |
|---|---|---|---|---|---|
| `L114b` (seconde série, jugée « bruit » par le propriétaire) ; `L115a-L114b-comparaison.log` | 3 929 | 162 | 171 | 0 sur 19 | 186 → **0** |
| `L114` (première série, réserve A2) ; `L115a-L114-comparaison.log` | 3 922 | 159 | 164 | 2 sur 19 (AG + 45 m, MOC + 60 m : la réserve A2, inchangée) | 186 → **0** |
| `L113` première version (effets réels, refusée) ; `L115a-L113-comparaison.log` | 3 905 | 160 | 140 | 8 sur 19 (charge AD, AG, LB, MDC ; km AD, AG, LB, RB) | 258 → **24** (ballons libres disputés − 31,5, désignations de chasseur − 37,9, marquage, engagement autour du ballon…) |

Ancienne lecture du `L114b` : 223 « significatifs », dont 36 sur 1 à 9 matchs. Lecture : le bruit disparaît (0 hors critères sur deux séries jugées dans le bruit), les effets réels du `L113` restent (24 hors critères, dont la texture des ballons libres relevée à l'époque, et la charge par les critères déclarés).

**Durée** : environ 1 h 40 de travail effectif pour 1 h 45 (révisée ; 1 h 25 annoncée d'abord, + 18 % sur l'estimation initiale, cause : contrôle positif et option `--criteres`). Temps machine : suite complète 4 min 38.

*Clôture (10/12/2026, passage 1, empreinte `e50f9fca…`, base `03448b8`)* : expert APPROVED ; QC VALIDÉ ; décision de clôture VALIDÉ. Facultatifs (expert) : A1, critères déclarés testés un par un à 95 % sans correction dans leur famille (environ un faux positif par comparaison sur 19 critères) : à lire de façon conjointe à l'outillage des portes (`L121`), par exemple cohérence de signe entre postes ou Holm dans la famille ; A2, mise en forme du fichier de tests. Remarques non bloquantes (QC) : un critère déclaré n'est jamais marqué doublon ; « significatifs bruts » du bilan inclut ceux qui passent le contrôle.
