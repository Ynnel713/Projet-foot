# 52b: Recaler le tirage du choix du porteur

**Chantier :** `v2-realisme` (demande du propriétaire du 03/12/2026 : « Lance le 52 » ; deuxième partie du ticket `52`, après le banc `52a`). **Priorité :** P2. **Catégorie :** calibration (moteur).

**Constat :** voir `51` et `52a`. Le tirage du choix fait passer trop souvent (structure) et aplatit la courbe du meilleur choix chez les bons joueurs (amplitude).

**What to build :** appliquer dans `decision.choose_action` la structure de tirage et les valeurs de `_ERROR_POINTS` validées par le propriétaire à l'issue du `52a` ; adapter les tests ; vérifier en match.

**Ce qui changera dans le jeu (attendu) :** le porteur garde plus souvent le ballon quand la conduite est la meilleure option, passe moins dans les pieds d'un adversaire ; les meilleurs joueurs (Decisions élevée) se trompent nettement moins que les faibles.

**Attributs :** Decisions (amplitude) ; Composure et Anticipation inchangées.

**Blocked by :** `52a` ; depuis l'essai rejeté, le diagnostic `53` (valeur des conduites, choisi par le propriétaire le 03/12/2026 : « Diagnostic des conduites ») et sa correction. **Bloque :** —

**Status:** abandonné (04/12/2026) — décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`) : essai S2 rejeté (buts 5,5 → 13,1) ; la série `53` à `57e` a montré que l'excès de buts vient des pertes de balle dans son propre tiers, pas du tirage du choix ; statut précédent : suspendu (03/12/2026) — essai en match rejeté, moteur laissé inchangé ; décision du propriétaire attendue (voir « Essai en match »)

## Proposition issue du `52a` (acceptée par le propriétaire le 03/12/2026 : « J'accepte, lance le 52b » ; réserve A3 levée)

- Structure S2 : une erreur par option ; chaque direction de conduite garde son erreur `felt` pendant la possession, sans second tirage ; exception à la tranche Decisions 0-40 (conduites − 13 à − 15 points).
- `_ERROR_POINTS` : (11 : 3,0), (40 : 0,66), (55 : 0,33), (75 : 0,11), (99 : 0,06). La valeur 3,0 est la borne haute de la recherche (réserve A1).
- **Règle de regroupement des conduites (réserve A2)** : dans l'ordre des directions (`DRIBBLE_DIRECTIONS_DEG`), une direction est écartée si sa valeur **perçue** (`seen_as`) diffère de moins de 0,01 × |meilleure valeur réelle| de celle d'une direction déjà gardée ; même règle que `banc_tirage_choix.distinct_dribbles`. Test : directions à valeurs perçues égales contre six passes égales, part des conduites environ 1/7 (comme `test_equal_options_dribble_share[S2]`).
- À surveiller (réserve facultative A5) : tranche 65-75 (marge de 2,4 points au banc) ; repère 75 à 0,10 si la série le confirme.

## Critères d'acceptation (posés le 03/12/2026, avant le code)

- [ ] Meilleur choix suivi en match (relevé du `51`, 100 matchs, PC), choix final (c), à ± 5 points de la courbe validée dans chaque tranche de Decisions.
- [ ] Part des conduites choisies (c) à ± 5 points de la part des conduites meilleur choix réel, au total et dans chaque tranche sauf 0-40 (exception acceptée).
- [ ] Moteur : structure S2 et `_ERROR_POINTS` proposés, règle de regroupement sur les valeurs perçues (A2), testés ; aucune autre constante changée.
- [ ] Série de 100 matchs appariés avant/après (`bench_series`, PC) : écarts rapportés pour passes, conduites, pertes de balle, passes réussies, tirs, buts ; tout indicateur sorti de ses bornes (`docs/INDICATEURS_V2.md`) signalé au propriétaire (pas de réglage ici).
- [ ] Passes au sol contrées (relevé du `45`, 100 matchs) : rapportées avant/après (attendu : en baisse ; pas de seuil).
- [ ] Déterminisme : deux exécutions à graine fixée, mêmes empreintes (PC).
- [ ] Suite complète passée (3 939 passés, 5 ignorés NLG, PC, plus les tests ajoutés ; tests adaptés justifiés).

## Estimation

| Poste | Durée |
|---|---|
| Analyse (choix actuel, tests dépendant du tirage) | 15 min |
| Développement (structure S2, regroupement, repères) | 30 min |
| Tests (nouveaux tests, adaptation des tests réglés sur l'ancien tirage) | 40 min |
| Intégration et vérifications (séries, relevés, rapport) | 50 min |
| **Total (travail effectif)** | **2 h 15** |

Confiance : moyenne (nombre de tests à adapter inconnu ; le jeu change beaucoup, des indicateurs peuvent sortir de leurs bornes). Découpage : déjà découpé (`52a`, `52b`) ; un seul changement moteur, pas de découpage de plus. Temps machine, non compté : séries avant et après (environ 10 min chacune), relevé du `51` (environ 13 min), relevé du `45` après (environ 13 min ; l'avant existe : `49-releve`, même moteur que `main`), suite (environ 2 à 3 min), PC ; un travail lourd à la fois.

## Essai en match (03/12/2026, PC, `main` `3839c64`)

Structure S2 et repères proposés codés dans `decision.choose_action` (correctif conservé : `.scratch/v2-realisme/mesures/52b-essai-S2.patch`, applicable par `git apply`), puis série de 100 matchs appariés (`52b-avant-100`, `52b-apres-100`, `52b-comparaison.txt`) :

| Par match | Avant | Après | Écart (IC 95 %) |
|---|---|---|---|
| Buts | 5,46 | **13,12** | + 7,66 [+ 6,76 ; + 8,56] |
| Tirs par équipe | 15,8 | **29,2** | significatif |
| Passes | 1 295 | 893 | − 402 [− 415 ; − 389] |
| Choix « conduite » (part des décisions) | 40,0 % | **70,4 %** | + 30,3 points |
| Choix « passe » | 58,2 % | 27,2 % | − 30,9 points |
| Passes réussies (part) | 84,1 % | 84,2 % | — |
| Pertes de balle | 241 | 204 | significatif |
| Passes de première | — | − 100 | significatif |
| Centres par équipe | — | + 4,9 | significatif |

**Rejeté.** Le banc du `52a` prévoyait 56 % de conduites ; le match en donne 70 %, et les buts font plus que doubler. Limite annoncée du banc (situations figées) avérée : en match, plus de conduites mènent à des situations où la conduite paraît encore la meilleure (le porteur avance vers le but, les défenses reculent), d'où l'emballement.

Tests de scènes également en échec avec S2 (8 au total), dont trois de comportement :
- défenseur central sous pressing haut : 3 % de passes parmi ses décisions (22 % avant) ;
- jeu de première : 1,3 / 12 / 21,5 % (notes 11 / 55 / 99), contre 8,6 / 22,5 / 40,6 % ;
- troisième homme à 99 : + 1,3 point au lieu de + 8.

Les cinq autres (comptage de tirages, scènes à graine fixe) auraient été adaptés si l'essai avait été retenu.

**Lecture :** le biais du tirage actuel vers les passes (`51`, hypothèse C) compense une **valeur des conduites trop haute** dans le moteur : la conduite est le « meilleur choix réel » dans 55 % des décisions, et la suivre fidèlement fait exploser les tirs et les buts. Corriger le tirage avant la valeur de la conduite dégrade le jeu.

Moteur restauré à l'état de `main` (aucun changement de `v2engine/` dans ce ticket). Suite complète non relancée sur l'état restauré : identique à `main` (3 939 passés, 5 ignorés, PC, au `52a`).

**Suites possibles (au choix du propriétaire) :**
1. **Recommandé** : ticket de diagnostic de la valeur des conduites, pour comprendre pourquoi garder le ballon vaut si souvent plus qu'une passe (chance de le garder, danger du point atteint, espace libre), en comparant la valeur annoncée et l'issue réelle des conduites en match ; puis revenir au tirage.
2. Essai de l'amplitude seule (structure actuelle S0, repères calés au `52a` : 1,425 / 0,541 / 0,287 / 0,099 / 0,099 ; le banc y prévoit 48 % de conduites), une série de 100 matchs (environ 10 min). Risque : même emballement, en plus faible.
3. Clore le `52` sans changement du moteur.

## Comments
