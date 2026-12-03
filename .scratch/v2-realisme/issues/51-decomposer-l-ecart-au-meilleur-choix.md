# 51: Décomposer l'écart au meilleur choix

**Chantier :** `v2-realisme` (demande du propriétaire du 03/12/2026 : « lance le prochain ticket gameplay dans un ordre logique » ; ticket proposé à la conclusion du `50`, point 1, et réserve A1 de l'expert). **Priorité :** P2. **Catégorie :** mesure (outil de relevé, moteur inchangé).

**Constat (`50`, PC, `main` `7855878`) :** le meilleur choix suivi en match ne dépend presque plus de Decisions (54 / 56 / 58 / 59 / 65 % par tranche, pour une courbe validée de 49 / 59 / 68 / 79 / 88 %) ; 53 % des passes au sol ne sont pas le meilleur choix réel ; dans 69 % des passes contrées par bruit, le meilleur choix réel était une conduite. Cause non identifiée : le tirage gaussien des bons joueurs est faible (0,08 à 0,26 fois la meilleure valeur).

**Ce que fait le porteur aujourd'hui (`decision.choose_action`) :** il juge chaque option sur ce qu'il perçoit, en trois couches successives, puis ajoute le tirage :
1. **Adversaires perçus** (`08d`) : passes et tirs chiffrés sur les positions perçues (`seen_value`) ; les conduites aussi.
2. **Anticipation sur les conduites** (`seen_as`) : l'espace devant lui est jugé en ne prolongeant qu'une part (30 à 100 %) de l'élan des adversaires.
3. **Erreur gardée sur les directions** (`felt`) : une erreur par direction de conduite, tirée une fois par possession ; la meilleure direction à ses yeux est retenue.
4. **Tirage frais** : la conduite retenue (une seule) et chaque passe et le tir reçoivent chacun une erreur gaussienne ; il prend le maximum.

**Hypothèses à départager :**
- **A. Couches perçues** : sans aucun tirage, la valeur perçue désigne déjà souvent une autre option que la valeur réelle (adversaires perçus, Anticipation) ; en particulier, les conduites perçues sont sous-évaluées par rapport aux réelles.
- **B. Erreur gardée `felt`** : tirée une fois par possession, elle peut fausser durablement la conduite retenue.
- **C. Structure du tirage** : une seule conduite (déjà la meilleure de cinq à ses yeux) face à une dizaine de passes qui reçoivent chacune leur tirage ; le maximum de nombreux tirages favorise les passes, quelle que soit la note.
- **D. Tirage seul** : la gaussienne, sur les valeurs réelles, ne reproduit déjà plus la courbe validée (répartition des valeurs entre options changée depuis le `33`).

**What to build :** relevé en lecture seule, sans changer le moteur, branché sur `match.choose_action` comme celui du `45` (`scripts/mesure_passes_contrees.py`, ou un script frère s'il devient trop gros) :
1. Pour chaque décision du porteur (toutes, pas seulement les passes au sol) : recalcul à côté du vrai choix, **état de tous les flux de hasard sauvegardé puis restauré** (`flux.STREAMS`, `getstate`/`setstate`), de cinq choix :
   - (r) meilleur choix réel (`best` du moteur) ;
   - (p) meilleur choix perçu sans erreur : adversaires perçus et Anticipation, `felt` et tirage nuls ;
   - (p+f) le même avec l'erreur gardée `felt` du porteur ;
   - (g) tirage seul sur les valeurs réelles : simulation à part (générateur dédié, semé par une clé stable), 200 tirages par décision, structure du moteur (une conduite contre les passes et le tir) ;
   - (g1) variante de (g) où chaque conduite reçoit son propre tirage (structure « une erreur par option ») ;
   - (c) choix final du moteur.
2. Par tranche de Decisions : taux de meilleur choix pour (p), (p+f), (g), (g1) et (c), comparés à la courbe validée.
3. Écart perçu − réel par type d'option (conduite, passe, tir), en part de la meilleure valeur réelle.
4. Pour les décisions qui ne sont pas le meilleur choix : première couche qui fait quitter le meilleur choix (A, B, tirage), et part de chaque hypothèse.
5. Conclusion chiffrée et ticket de correction proposé au propriétaire (recalage de `_ERROR_POINTS`, correction d'une couche, ou structure du tirage), sans réglage ici.

**Attributs :** Decisions, Composure, Anticipation (lus, pas modifiés).

**Blocked by :** `50` (livré). **Bloque :** le recalage de la courbe du meilleur choix (point 2 de la conclusion du `50`).

**Status:** livré (03/12/2026), validé expert + QC

## Seuils de mesure (validés par le propriétaire le 03/12/2026 : « Je valide »)

| Mesure | Seuil proposé |
|---|---|
| Choix « pas le meilleur » | perd au moins 10 % de la valeur du meilleur choix réel (`BEST_CHOICE_TOLERANCE`, comme le moteur et le `50`) |
| Tranches de Decisions | 0-40, 40-55, 55-65, 65-75, 75-100 (comme au `50`) |
| (g) reproduit la courbe validée | écart de 5 points au plus par tranche ; au-delà, hypothèse D retenue |
| Couche « cause principale » | fait quitter le meilleur choix dans au moins 40 % des mauvais choix |
| Conduites sous-évaluées (A) | écart médian perçu − réel des conduites inférieur d'au moins 0,10 (en part de la meilleure valeur) à celui des passes |
| Structure du tirage (C) | (g) et (g1) diffèrent d'au moins 5 points de part de conduites choisies |
| Échantillon | 100 matchs de Ligue 1, graines d'audit, PC, relevé parallèle (`--processus 19`) |
| Moteur inchangé | mêmes empreintes avec et sans relevé (test sur 8 min de jeu, comme au `50`) |

## Estimation

| Poste | Durée |
|---|---|
| Analyse (couches du choix, flux de hasard consommés pendant l'évaluation des options) | 20 min |
| Développement (recalcul à côté du choix, état des flux restauré, simulation du tirage) | 1 h |
| Tests (moteur inchangé, cinq choix sur une situation construite) | 25 min |
| Intégration et vérifications (relevé, rapport, part des hypothèses, ticket de correction) | 35 min |
| **Total (travail effectif)** | **2 h 20** |

Confiance : moyenne (l'évaluation des options consomme des tirages, ligne `PERCEPTION.random()` des passes clés : la restauration des flux doit être exacte). Temps machine, non compté : relevé de 100 matchs (environ 20 min, recalcul compris, PC), suite complète (environ 2 min). Découpage examiné (seuil indicatif de 2 h) : non retenu, un seul relevé ; la correction est déjà un ticket séparé.

## Acceptance criteria

- [x] Seuils de mesure validés par le propriétaire avant le code
- [x] Moteur inchangé (mêmes empreintes avec et sans relevé, test sur 8 min de jeu ; recalcul contrôlé : 0 incohérence avec le meilleur choix et l'écart du moteur sur 250 043 décisions)
- [x] Taux de meilleur choix (p), (p+f), (g), (g1), (c) par tranche de Decisions, comparés à la courbe validée (et (a), Anticipation seule)
- [x] Écart perçu − réel par type d'option
- [x] Part de chaque hypothèse (A à D) et ticket de correction proposé au propriétaire
- [x] Suite complète au compte attendu : 3 928 passés, 5 ignorés (NLG), 1 min 52, PC = 3 922 + 6 tests du relevé

## Réalisé (03/12/2026, PC)

- Relevé `scripts/mesure_ecart_meilleur_choix.py` (script frère de celui du `45`) : enveloppe `match.choose_action` et `decision.evaluate_options` (les options du vrai choix sont reprises telles quelles, aucun nouvel appel) ; conduites recalculées par `dribble_options` (sans tirage) ; état des flux de hasard (`flux.STREAMS`, module `random`) sauvegardé puis restauré autour du recalcul ; tirages simulés (g), (g1) par un générateur numpy à part, semé par sha256 du match et du rang de la décision. Contrôle intégré : meilleur choix et écart recalculés identiques à ceux du moteur (0 incohérence).
- Tests : `tests/test_mesure_ecart_meilleur_choix.py` (6 tests : écart et tolérance, couches sur une situation construite, structure du choix, première couche, tirage simulé, moteur inchangé).
- Relevé : 100 matchs, `--processus 19`, 13,3 min, `.scratch/v2-realisme/mesures/51-releve.txt` (JSON local `51-releve.json`).

## Résultats (`main` `42b1540`, 100 matchs, PC)

Échantillon : 250 043 décisions du porteur avec au moins deux options, hors contact de la tête (2 500 par match : tout appel de `choose_action`, dont les idées de jeu à une touche non suivies ; le `50` comptait les décisions enregistrées). Le choix final (c) retrouve la mesure du `50` à 1 point près.

**1. Taux de meilleur choix par couche :**

| Decisions | n | Courbe validée | (a) | (p) | (p+f) | (g) | (g1) | (c) |
|---|---|---|---|---|---|---|---|---|
| 0-40 | 3 511 | 49,1 % | 100,0 % | 95,8 % | 93,0 % | 55,2 % | 67,3 % | 52,7 % |
| 40-55 | 20 455 | 58,7 % | 99,9 % | 97,1 % | 95,3 % | 57,5 % | 61,8 % | 55,6 % |
| 55-65 | 50 638 | 67,8 % | 99,9 % | 97,3 % | 94,0 % | 60,3 % | 69,2 % | 58,7 % |
| 65-75 | 122 072 | 79,0 % | 99,9 % | 97,4 % | 95,0 % | 60,3 % | 67,4 % | 58,7 % |
| 75-100 | 53 367 | 88,1 % | 99,9 % | 98,1 % | 94,2 % | 66,3 % | 76,2 % | 65,0 % |

Sans tirage frais, le porteur prend le meilleur choix dans 93 à 98 % des cas ; avec le tirage seul sur les valeurs réelles (g), il retombe presque exactement sur le choix final (c) (1,3 à 2,5 points d'écart).

**2. Première couche qui fait quitter le meilleur choix (100 722 mauvais choix, 40,3 %) :** tirage frais **88,6 %**, erreur gardée sur les directions 7,1 %, adversaires perçus 4,1 %, Anticipation 0,2 %. Même ordre dans chaque tranche de Decisions (tirage 85 à 92 %) et de pression (80 à 90 % ; sans adversaire à 5 m, l'erreur gardée monte à 19 %).

**3. Écart perçu − réel par type d'option** (en part de la meilleure valeur réelle) : conduites médiane 0,000, moyenne + 0,002 ; passes médiane 0,000, moyenne + 0,028 ; tirs 0,000. Les conduites ne sont pas sous-évaluées ; les passes sont un peu surévaluées en moyenne (adversaires perçus), sans effet notable sur le choix.

**4. Types choisis :** meilleur choix réel : conduite 55,4 %, passe 43,0 %, tir 1,5 %. Sans tirage, les choix le suivent (conduite 55,6 % en (a), 52,1 % en (p+f)). Avec le tirage : conduite **40,2 %** en (c) et 41,3 % en (g) ; 71,2 % en (g1).

**Part de chaque hypothèse (seuils validés) :**
- **A. Couches perçues : écartée.** Adversaires perçus et Anticipation : 4,3 % des mauvais choix ; conduites non sous-évaluées (écart médian 0,000 contre 0,000 pour les passes, seuil 0,10).
- **B. Erreur gardée `felt` : secondaire**, 7,1 % des mauvais choix (19 % sans pression).
- **C. Structure du tirage : retenue.** Conduites choisies 41,3 % (g) contre 71,2 % (g1), 30 points d'écart (seuil 5). Une seule conduite, retenue parmi cinq, reçoit un tirage frais contre une dizaine de passes qui reçoivent chacune le leur : le maximum des passes profite du nombre (la « malédiction du gagnant »), et le porteur passe trop (40 % de conduites pour 55 % de meilleurs choix réels). C'est le lien avec les passes contrées par bruit du `50` (meilleur choix réel : une conduite dans 69 % des cas). L'autre structure (g1) biaise dans l'autre sens (cinq conduites souvent de même valeur, cinq tickets).
- **D. Tirage seul hors courbe : retenue, cause principale.** (g) − courbe : + 6,0 / − 1,1 / − 7,6 / **− 18,7** / **− 21,8** points ; le tirage frais porte 88,6 % des mauvais choix (seuil 40 %). L'amplitude de l'erreur (`_ERROR_POINTS`, réglée le 04/11/2026) ne donne plus la courbe : les options sont aujourd'hui plus nombreuses et plus proches en valeur qu'au réglage.

## Conclusion et ticket de correction proposé au propriétaire (aucun réglage ici)

Le porteur perçoit bien le jeu : sans tirage, il trouve le meilleur choix 19 fois sur 20, quelle que soit sa note. Tout l'écart à la courbe vient du tirage : son amplitude, trop forte pour les bons joueurs depuis que les options se sont multipliées (D), et sa structure, qui avantage les passes (C).

**Ticket proposé : « Recaler le tirage du choix du porteur »** (calibration, constantes à proposer au propriétaire) :
1. Structure : un tirage qui ne favorise ni les passes ni les conduites par leur nombre (par exemple une erreur par option, les directions de conduite de même valeur regroupées, ou une erreur commune par famille d'options) ; critère : sous tirage, part des conduites choisies à ± 5 points de la part des conduites meilleur choix réel.
2. Amplitude : recaler `_ERROR_POINTS` pour que le taux simulé (g) tienne la courbe validée à ± 5 points par tranche ; calcul hors match sur des situations relevées ici, puis vérifié en match (`measure_v2_meilleur_choix`, série de 100 matchs appariés).
3. Suivi : passes au sol contrées, pertes de balle, conduites et passes par match, buts (le porteur gardera plus le ballon).

Limites : « meilleur choix réel » et « valeur » sont ceux du moteur (`best`, `gap`) ; (g) et (g1) sont simulés (200 tirages par décision) sur les valeurs réelles ; l'échantillon compte toutes les décisions envisagées, y compris les idées de jeu à une touche non suivies.

**Durée :** estimée 2 h 20 ; réelle environ 1 h 45 (− 25 %, sous 30 % : options du vrai choix reprises par enveloppe au lieu d'être recalculées, restauration des flux sans difficulté). Temps machine : relevé de 100 matchs 13,3 min, suite 1 min 52.

## Comments

- 03/12/2026, passage 1 : expert APPROVED ; QC VALIDÉ ; clôture VALIDÉ (une première décision BLOQUÉ, rapport enregistré avec un BOM UTF-8 illisible par `cloture.py`, réenregistré sans BOM, contenu inchangé).
  - A1 (facultatif) : critère de l'hypothèse A (médiane) peu informatif, la plupart des écarts valent 0 ; conclusion confirmée par les taux (a) et (p).
  - A2 (facultatif) : échantillon incluant les idées de jeu à une touche non suivies ; effet négligeable ((c) concorde avec le `50`).
  - Pour le ticket de correction (expert) : traiter la structure (C) avant l'amplitude (D) ; reprendre ce relevé comme banc hors match ; suivre passes contrées, pertes et buts ; proposer toute valeur de `_ERROR_POINTS` avant de la coder.
  - QC : tests et relevé non relancés par le QC (lecture des sorties fournies).
