# L43b: Jeu long des défenseurs après une récupération

**Découpé du `L43` le 09/12/2026** (même décision que le `L43a`). Reprend le ticket fusionné `v2-collectif/15c` (`.scratch/v2-collectif/issues/15c-jeu-long-des-defenseurs-en-match.md`) : 1. mesure du pressing par les solutions courtes réellement couvertes ; 2. jeu long en contre-attaque après une récupération dans son tiers (valeur de la relance longue en mode contre-attaque, ticket 11) ; 3. si nécessaire, place de la relance longue en mode conservation. À coordonner avec le `L94` (gardien prudent : relances longues + 2,3 par match) et le `L97` (centraux).

**Blocked by :** `L43a`. **Bloque :** `L80`, `L81`.

**Status:** livré (09/12/2026), validé expert + QC (réserves A1 et A3 acceptées, reportées au `L97`)

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 30 min |
| Développement | 1 h |
| Tests | 30 min |
| Intégration et vérifications | 50 min |
| **Total** | **2 h 50** |

Confiance : moyenne (estimation du `15c`). Temps machine à part : série avant/après de 100 matchs, suite complète.

## Acceptance criteria

- [x] Critères du `15c` repris et chiffrés au lancement : (1) part longue des défenseurs plus forte quand les solutions courtes sûres manquent (mesure par les solutions couvertes) ; (2) en contre-attaque après récupération, même chose ; (3) volet du 24/11/2026 : un dégagement au pied existe et l'emporte sur toute passe quand le défenseur est pressé devant sa surface, axe et solutions courtes couverts, sans être systématique en match
- [x] (1) et (2) : déjà vrais avant le code (voir diagnostic) et conservés après ; (3) : scène et match (voir Comments) ; la conduite d'un pas l'emporte encore sur le dégagement dans la scène (myopie de la conduite : au `L97`)
- [x] Série avant/après (100 matchs, PC) ; déterminisme ; suite complète passée

## Comments

**09/12/2026 — lancement ; diagnostic (100 matchs, PC, jeu inchangé, code `c5eb27c` ; `scripts/diagnostic_jeu_long.py`, `.scratch/v2-collectif/mesures/L43b-diagnostic-100.log`) :** décisions d'un défenseur de champ dans ses 35 m, 113 par match.

- Choix : relance longue 2,4 %, passe courte 75,7 %, conduite 20,8 %. Repère réel : environ 13 à 14 % de passes longues pour un défenseur central (Stats Perform, données Opta jusqu'à 2018-19, https://www.statsperform.com/?p=12240) ; 11,5 % de passes longues (32 m et plus) sur toute la Premier League 2025-26 (Opta Analyst, https://theanalyst.com/articles/premier-league-2025-26-more-direct-football).
- Pressing mesuré par les solutions couvertes (critère 1 du `15c`) : solutions courtes sûres (coéquipier à 25 m au plus, passe au sol réussie à 75 % ou plus) 0 / 1 / 2 et plus : relance longue 5,0 / 4,3 / 1,5 % (aucun mode), 10,7 / 6,4 / 1,9 % (contre-attaque), 1,0 / 1,4 / 0,3 % (conservation). **La part longue monte déjà avec le pressing ainsi mesuré** (le constat inverse du `15a` venait de la mesure par le nombre d'adversaires).
- Sans solution courte sûre, le défenseur conduit : 51,8 % (aucun mode), 60,4 % (conservation) ; perdu dans les 5 s 28,9 %.
- Relance longue des défenseurs : reçue 35 % (repère réel, complétion des longs ballons : 47,3 %, Premier League 2018-19, données Opta, https://www.si.com/soccer/2018/11/23/surprising-statistics-reveal-chelsea-and-manchester-city-best-long-ball-premier-league-sides) ; perdue dans les 5 s 45 %. Suite des 44 relances longues de défenseurs sur 19 matchs : 46 % interceptées à la retombée sans duel aérien (journal des événements).

**Analyse (valeurs des options, 19 matchs, scripts hors dépôt) :** la relance longue vaut moins que zéro dans presque tous les cas, même sans solution courte (médiane − 0,003) : elle ne gagne que 1 à 2 % des décisions où elle est envisagée. Deux leviers essayés et écartés :

- compter l'espace devant l'attaquant qui gagne la retombée (règle du `L42b`, sans constante) : aucun cas sur 1 910 relances envisagées ; pendant le vol, les défenseurs referment l'espace. Retiré.
- ballon long dans le dos vers un appel lancé (L40a en l'air) : au mieux 1,7 point de chute trouvé par match. Non codé.

Le manque de jeu long tient à la retombée (interceptée sans duel, ticket du jeu aérien `v2-realisme/15b`), au style d'équipe non branché (le levier `direct_play` des consignes n'est lu nulle part dans le moteur) et à la conduite qui reste sûre trop longtemps (`L97`). **Décision (09/12/2026, par délégation du propriétaire : « Considère que je valide automatiquement toutes tes recommandations et les avis d'expert. Cherche un réalisme optimal ») :** une seule modification de comportement dans ce lot, le **dégagement au pied** (volet du 24/11/2026 du `15c`) ; les autres leviers vont à leurs tickets (voir Suites).

**Nouvelle estimation (09/12/2026) :** 4 h (diagnostic et analyse plus longs, 1 h 30 ; dégagement au pied 1 h ; tests 30 min ; intégration et vérifications 1 h), contre 2 h 50.

**09/12/2026 — implémenté :** `decision.foot_clearance_options` (option « clearance » au pied, offerte dans `choose_action` hors tête, hors coup de pied arrêté et hors jeu de première, à un joueur de champ pressé dans ses 35 m ; point et valeur du dégagement de la tête, `clearance_point`, `CLEARANCE_KEEP_SHARE` : aucune constante nouvelle) ; `match._launch_clearance` (vol du dégagement, commun à la tête et au pied ; origine aérienne « dégagement au pied », journal « dégagement / pied »). Tests : `tests/test_v2engine_degagement_au_pied.py` (4 cas : conditions, scène du `15c` en valeur, ni sur coup de pied arrêté ni de première, exécution : ballon en l'air, tracé « dégagement / pied »), `tests/test_diagnostic_jeu_long.py` (2 cas, relevé sans effet sur le jeu).

**Scène (défenseur central à 18 m de son but, cerné, axe et solutions courtes marqués) :** le dégagement (− 0,0042) vaut plus que toute passe (latérale − 0,008, axe − 0,014, retrait − 0,035) ; la conduite d'un pas vaut encore − 0,0006 et l'emporte (400 tirages sur 400) : un pas de conduite ne compte pas le risque des suivants. Écart consigné pour le `L97` (centraux qui portent trop le ballon).

**09/12/2026 — mesures (100 matchs, PC ; avant : `L43a-apres2-100.json`, code du `L43a` ; diagnostics `L43b-diagnostic-100.log` et `L43b-diagnostic-apres-100.log`, série `L43b-comparaison.log`) :**

| décisions d'un défenseur dans ses 35 m | avant | après |
|---|---|---|
| dégagement au pied | — | 1,3 % (environ 1,4 par match) |
| dégagement, contre-attaque sans solution courte sûre | — | 9,3 % |
| conduite sans solution courte sûre (aucun mode) | 51,8 % | 51,9 % |
| relance longue | 2,4 % | 1,9 % |
| relance longue reçue | 35,0 % | 38,5 % |
| dégagement perdu dans les 5 s | — | 55 à 68 % (valeur : 60 %, `CLEARANCE_KEEP_SHARE` = 0,4) |

Le dégagement remplace surtout des passes risquées et quelques relances longues ; la conduite sous pression ne baisse pas (au `L97`). Série générale : buts − 0,28 ± 0,59, xG + 0,02 ± 0,34, pertes + 0,3 ± 4,7, possession − 0,01 ± 0,45 s, passes longues + 0,09 ± 0,18 point : dans le bruit ; choix « clearance » + 0,08 point (significatif, attendu) ; 190 indicateurs signalés sur environ 3 900.

Déterminisme (PC) : deux exécutions de 8 matchs de 30 min, mêmes empreintes. Suite complète (PC) : 4 343 passés, 5 ignorés (NLG), 4 min 24.

**Suites (hors de ce lot) :** retombée des relances longues interceptée sans duel (46 %, reçue 35 à 38 % contre 47 % réel) : jeu aérien (`v2-realisme/15b`, au `L80`) ; levier `direct_play` des consignes non lu par le moteur : style d'équipe, à ouvrir ; conduite d'un pas qui l'emporte sous pression : `L97`.

Durée réelle : environ 3 h 45 (analyse et diagnostic 1 h 30, développement 50 min, tests 40 min, intégration et vérifications 45 min) contre 4 h réestimées (2 h 50 au départ : + 32 %, cause : diagnostic des valeurs et deux leviers essayés puis écartés).

**09/12/2026 — revue experte, 1er passage (empreinte `c5cf62d8…`) : `APPROVED_WITH_RESERVATIONS` ; contrôle qualité : `VALIDÉ` (journal `e6afcf07…`, réserves : scène réécrite en valeurs, part des passes dans l'axe perdues et critère des attributs du `15c` non repris, mise en forme).** A1 (réserve) : le dégagement au pied part sans rotation ni risque d'être contré ; à reprendre au `15d` (dégagement vers l'extérieur) ou au `L97` (rotation `rotation_delay_s`), avec une scène défenseur dos au jeu. A2 (réserve) : test en match fragile (environ 40 % de chances de ne voir aucun dégagement en 45 min) : **corrigé**, remplacé par un test d'exécution (`match._execute` sur la scène). A3 (réserve) : la scène du `15c` doit aboutir au dégagement (jamais à 100 %) dans le `L97`. A4 (facultatif) : ligne écrasée dans `foot_clearance_options` : **corrigée**. A5 (facultatif) : aucun attribut dans l'exécution du dégagement (comme la tête, tickets 15c2 à 15c4). Suite complète repassée après ces deux corrections (mise en forme et test seuls) : 4 343 passés, 5 ignorés (NLG).

**09/12/2026 — clôture.** Expert, 2e passage (empreinte `80de6b45…`) : `APPROVED_WITH_RESERVATIONS`, A2 et A4 corrigées, A1 et A3 maintenues et reportées au `L97` (consigné dans ce ticket), A5 facultative. Contrôle qualité : `VALIDÉ` (journal `63646363…`). Réserves acceptées par délégation du propriétaire : « Considère que je valide automatiquement toutes tes recommandations et les avis d'expert. Cherche un réalisme optimal » (09/12/2026). Décision de clôture : `VALIDÉ`. Le propriétaire a demandé de s'arrêter après ce ticket (« arrete toi après ce ticket », 09/12/2026) : `L95` et `L96` non enchaînés.
