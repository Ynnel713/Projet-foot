# L43a: Renversement et passe verticale quand la zone du ballon est saturée

**Découpé du `L43` le 09/12/2026** (découpage proposé au lancement dans le `L43`, validé par délégation du propriétaire : « Considère que je valide automatiquement toutes tes recommandations et les avis d'expert. Cherche un réalisme optimal », 09/12/2026). Remarque du propriétaire au visionnage (08/12/2026) : « Favoriser davantage les renversements de jeu ou passes verticales cassant une ligne lorsque la zone directe est saturée, plutôt que d'insister dans l'entonnoir. »

**What to build :**

1. **Diagnostic (jeu inchangé)** : part des décisions en zone saturée (3 adversaires de champ ou plus à 9 m, définition du `L42b`), choix du porteur selon la saturation, passes vers une zone saturée et leur perte dans les 5 s, renversements (40 yards en largeur, définition Opta) et passes qui cassent une ligne par match. Repère réel : renversements par équipe et par match.
2. **Valeur de la passe selon la zone visée** : la passe vers un receveur en zone saturée compte le risque d'y reperdre le ballon ; le renversement vers un coéquipier de l'autre côté compte l'espace libre devant lui (`receiver_space_danger`, aujourd'hui réservé aux passes vers l'avant). Constantes : proposées après le diagnostic, si possible tirées de mesures du moteur ou réelles.
3. **Le recyclage reste juste** : passe en retrait sous pression conservée (`L95`).

**Blocked by :** aucun lot ouvert. **Lien :** `L43b`, `L95`, `L96`. **Bloque :** `L80`.

**Status:** livré (09/12/2026), validé expert + QC (réserves A1 à A3 acceptées)

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 30 min |
| Diagnostic (mesure) | 30 min |
| Développement | 1 h |
| Tests | 30 min |
| Intégration et vérifications | 45 min |
| **Total** | **3 h 15** |

Confiance : moyenne. Temps machine à part : diagnostic de 100 matchs, une série avant/après de 100 matchs par changement de comportement (environ 14 min chacune, PC), suite complète.

## Acceptance criteria

- [x] Diagnostic rapporté (100 matchs, PC), repère réel sourcé
- [x] Scène : zone du ballon saturée, coéquipier libre de l'autre côté à portée : le porteur renverse plus souvent qu'avant ; zone non saturée : pas de renversement forcé
- [x] (en partie, voir Comments) En match (100 matchs, PC) : choix du porteur en zone saturée déplacé (conduites 39,5 → 36,2 %, passes + 22 par match, significatif) ; passes vers une zone saturée 16,3 → 15,7 % et pertes dans les 5 s du porteur en zone saturée 28,9 → 28,6 % : **dans le bruit, baisse non démontrée** ; renversements 9,16 → 8,75, dans le bruit, déjà au-dessus du repère réel ; buts, pertes et possession dans le bruit
- [x] Une série avant/après par changement de comportement ; déterminisme (deux exécutions, PC) ; suite complète passée

## Comments

**09/12/2026 — diagnostic (100 matchs, PC, jeu inchangé ; `scripts/diagnostic_entonnoir.py`, `.scratch/v2-collectif/mesures/L43a-diagnostic-100.log` et `-100b.log`) :**

- Porteur (joueur de champ) en zone saturée (3 adversaires de champ ou plus à 9 m, définition du `L42b`) : 61,8 % des décisions. Il y conduit bien plus qu'ailleurs (39,5 % contre 26,7 %) : c'est l'entonnoir vu à l'écran. 16,3 % de ses passes vont vers une autre zone saturée, ballon perdu dans les 5 s 34,0 % du temps.
- Ballon perdu dans les 5 s après une passe au sol reçue : 17,7 % (receveur en zone saturée) contre 12,0 % ; après une conduite ou un geste : 31,2 % (point atteint en zone saturée) contre 26,9 %. La grille de danger (xT) ne voit pas la foule : la valeur d'une option qui finit dans la foule est surestimée.
- Renversements (40 yards en largeur, définition Opta) : 9,16 ± 0,63 par match (deux équipes), soit 4,6 par équipe. Repère réel : Opta Analyst, saison 2024-25 de Premier League, Liverpool 120 renversements et Chelsea 91 sur la saison (environ 3,2 et 2,4 par match), https://theanalyst.com/2025/04/analysing-premier-league-playing-styles-2024-25 . Le moteur en fait déjà plus : en gonfler la valeur ne serait pas réaliste. Passes qui cassent une ligne (au moins 10 m gagnés, 3 adversaires de champ dépassés) : 165 par match ; passes en retrait : 39,3 % (au `L95`).

**Décision (09/12/2026, par délégation du propriétaire : « Considère que je valide automatiquement toutes tes recommandations et les avis d'expert. Cherche un réalisme optimal ») :** un seul changement, la valeur selon la zone atteinte. Une passe (hors centre), une conduite ou un geste du duel qui finit en zone saturée compte `SATURATED_EXTRA_LOSS = 0.05` de reperte en plus, comme une perte en ce point (`decision.zone_adjusted`) : 5,7 points mesurés après une passe reçue, 4,3 après une conduite. Première valeur envisagée, 0,07 (34,0 contre 26,7 %), écartée avant la série : elle comptait l'interception, déjà dans la chance de réussite. La valeur du renversement n'est pas majorée (repère réel déjà dépassé) ; il gagne seulement contre les options dans la foule.

**09/12/2026 — implémenté :** `decision.saturated`, `decision.zone_adjusted`, appliqués dans `dribble_options`, `_duel_gesture_value` (adversaires réels ou perçus) et `_pass_option` (hors centres). Tests : `tests/test_v2engine_zone_saturee.py` (4 cas : définition, formule, valeur d'une passe vers la foule, scène de l'entonnoir sur 1 500 tirages : passe dans la foule 613 → 540, renversement 191 → 211), `tests/test_diagnostic_entonnoir.py` (2 cas, relevé sans effet sur le jeu).

**09/12/2026 — mesures (100 matchs, PC ; avant : série finale du `L94`, même code de base `54ce4cc`) :**

| | avant | après |
|---|---|---|
| conduites du porteur en zone saturée | 39,5 % | 36,6 % |
| passes du porteur en zone saturée | 56,7 % | 59,8 % |
| passes depuis une zone saturée vers une zone saturée | 16,3 % | 14,4 % |
| ballon perdu dans les 5 s, toutes décisions | 26,7 % | 26,0 % |
| ballon perdu dans les 5 s, porteur en zone saturée | 28,9 % | 28,1 % |
| renversements par match | 9,16 ± 0,63 | 9,62 ± 0,68 |
| renversements perdus dans les 5 s | 32,5 % | 29,4 % |

Série générale (`L43a-comparaison.log`) : choix conduite − 1,8 point, passe + 1,8 point, conduite − 48,7 intervalles par match, possession + 0,42 ± 0,41 s (significatif), pertes − 4,1 ± 4,2 par match, buts − 0,24 ± 0,64, xG neutre − 0,24 ± 0,34 : dans le bruit. 383 indicateurs signalés sur environ 3 900.

Déterminisme (PC) : deux exécutions de 8 matchs de 30 min, mêmes empreintes. Suite complète (PC, en parallèle) : 4 337 passés, 5 ignorés (NLG), 4 min 12.

Durée réelle : environ 2 h 45 (analyse 30, diagnostic 45, développement 30, tests 30, intégration et vérifications 30) contre 3 h 15 estimées (− 15 %). Temps machine hors total : deux diagnostics avant (≈ 13 min), une série et un diagnostic après (≈ 13 min chacun), suite complète (≈ 4 min), déterminisme.

**09/12/2026 — revue experte, 1er passage : `DEMANDE DE VÉRIFICATIONS`.** V1 : les 5 points des passes comptent-ils deux fois la gêne du receveur, déjà dans la valeur (`PRESSURE_KEEP_SHARE`), ou les tirs suivis d'un arrêt ? V2 : même question pour les conduites. Signalés aussi : surcroît pondéré comme un gain (l'inverse de l'intention selon la transition) ; appliqué aux relances en l'air, hors mesure.

**Vérifications (100 matchs, PC, code 54ce4cc, script hors dépôt, dépôt inchangé : empreinte identique avant et après) :** passes au sol reçues, sans tir de l'équipe dans les 5 s, receveur saturé contre non saturé : gêne nulle + 3,1 ± 1,1 points (14,6 contre 11,5 %) ; gêne de 0 à 0,5 : + 5,2 ± 1,2 ; gêne au-delà de 0,5 : + 5,5 ± 2,5 ; en tout + 6,0, quand la gêne déjà comptée en prévoit + 7,9 : résidu − 1,9 point. Conclusion : sur les passes, la constante comptait deux fois la gêne. Conduites et gestes, sans tir : + 4,7 ± 0,7 points (32,6 contre 27,9 %), le surcroît tient.

**Correction (même délégation du propriétaire) :** deux constantes, `SATURATED_EXTRA_LOSS_CARRY = 0.05` (conduites, gestes du duel) et `SATURATED_EXTRA_LOSS_PASS = 0.03` (passe au sol vers un receveur en zone saturée **sans adversaire à 5 m** seulement : là où la gêne ne compte rien). Le surcroît est retranché comme une perte au point atteint (`decision.zone_penalty`) : il retire la valeur gardée et paie la perte avec le poids de perte de la transition (plus cher en conservation, moins en contre-attaque). Passes en l'air et centres exclus. Scène (1 500 tirages, receveur cerné entre 6 et 8 m, gêne nulle) : passe dans la foule 844 → 772, renversement 210 → 229. Test de mi-temps : graine 20260930 → 20260931 (la pause tombait sur un coup de pied arrêté en attente, 1,57 ; même cause que les changements de graine précédents, notés dans le test).

**Mesures après correction (100 matchs, PC ; avant : série finale du `L94`, code 54ce4cc ; `L43a-diagnostic-apres2-100.log`, `L43a-comparaison2.log`) :**

| | avant | après |
|---|---|---|
| conduites du porteur en zone saturée | 39,5 % | 36,2 % |
| passes du porteur en zone saturée | 56,7 % | 60,2 % |
| passes depuis une zone saturée vers une zone saturée | 16,3 % | 15,7 % |
| passes qui cassent une ligne par match | 165,0 | 169,8 |
| ballon perdu dans les 5 s, toutes décisions | 26,7 % | 26,5 % |
| renversements par match | 9,16 ± 0,63 | 8,75 ± 0,70 (dans le bruit ; au-dessus du repère réel) |
| renversements perdus dans les 5 s | 32,5 % | 28,3 % |

Série générale : choix conduite − 2,0 points, passe + 2,1, passes + 22 ± 12 par match (significatif), conduite − 45 intervalles par match ; buts − 0,15 ± 0,71, xG neutre − 0,11 ± 0,39, pertes + 0,1 ± 4,2, possession + 0,03 ± 0,42 s : dans le bruit. 280 indicateurs signalés sur environ 3 900. La première version (0,05 partout) est remplacée ; ses mesures (`L43a-apres-100`, `L43a-diagnostic-apres-100`, `L43a-comparaison.log`) restent pour mémoire.

Déterminisme (PC) : deux exécutions de 8 matchs de 30 min, mêmes empreintes. Suite complète (PC) : 4 337 passés, 5 ignorés (NLG), 4 min 15.

Durée réelle révisée : environ 3 h 30 (vérifications et correction : + 45 min) contre 3 h 15 estimées (+ 8 %).

**09/12/2026 — revue experte, 2e passage (empreinte `655ebaac…`, avant mise en forme) : `APPROVED_WITH_RESERVATIONS`.** A1 (réserve) : critère 3 coché sans preuve, la baisse des pertes en zone saturée (− 0,3 point) est dans le bruit ; formulation corrigée ci-dessus. A2 (réserve) : présence des attaquants dans la surface en baisse significative dans le dernier tiers (− 1,1 ± 0,8 point) ; à suivre au `L43b` et au `L80`, et exclure la surface adverse de la pénalité des conduites si cela se confirme. A3 (facultatif) : `PRESSURE_KEEP_SHARE = 0,5` surestime la perte après réception (pertes mesurées 11,5 / 14,2 / 16,6 % selon la gêne) ; calibration hors périmètre, à prendre au `L80`. A4 (facultatif) : trois continuations de ligne écrasées ; corrigé (mise en forme seule, suite complète repassée : 4 337 passés, 5 ignorés).

**09/12/2026 — clôture.** Expert, 3e passage (empreinte `5545dc90…`, mise en forme seule depuis le 2e) : `APPROVED_WITH_RESERVATIONS`, A1 et A4 résolues, A2 maintenue (suivi au `L43b` et au `L80`), A3 facultative (au `L80`). Contrôle qualité : `VALIDÉ` (journal `dd8912cd…` ; réserve : tests et mesures non relancés par le QC). Réserves acceptées par délégation du propriétaire : « Considère que je valide automatiquement toutes tes recommandations et les avis d'expert. Cherche un réalisme optimal » (09/12/2026). Décision de clôture : `VALIDÉ`.
