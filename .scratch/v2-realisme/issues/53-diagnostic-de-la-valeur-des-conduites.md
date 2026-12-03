# 53: Diagnostic de la valeur des conduites

**Chantier :** `v2-realisme` (demande du propriétaire du 03/12/2026 : « Diagnostic des conduites » ; suite de l'essai rejeté du `52b`). **Priorité :** P2. **Catégorie :** mesure (outil de relevé, moteur inchangé).

**Constat (`51`, `52b`) :** pour le moteur, la conduite est le meilleur choix réel dans 55 % des décisions du porteur. Le tirage actuel favorise les passes (`51`, hypothèse C) et masque cette préférence. Quand le tirage ne la masque plus (structure S2, `52b`), le porteur conduit dans 70 % de ses décisions : tirs par équipe 15,8 → 29,2, buts 5,5 → 13,1 par match. La valeur que le moteur donne à une conduite est probablement trop haute par rapport à ce qu'elle rapporte.

**Comment le moteur chiffre une option (`decision.option_value`, monnaie commune du ticket `33`, grille de danger xT) :** valeur = chance de garder × (danger ici + gain vers le danger atteint) − chance de perdre × coût de la perte.
- **Conduite** (`dribble_options`) : chance de garder sur 1,5 s (`keep_ball_probability`, Dribbling et gêne) ; danger au dernier point libre, jusqu'à 10 m dans la direction (`free_point`), perte au point de départ.
- **Passe** (`_pass_option`) : chance de réussite × (1 − 0,5 × gêne du receveur) ; danger chez le receveur, mêlé à sa meilleure passe suivante ; perte à mi-chemin.

**Hypothèses à départager :**
1. **Chance de garder trop haute** : la conduite est réévaluée toutes les 0,5 s et dure souvent plus de 1,5 s, alors que la chance annoncée vaut pour 1,5 s ; elle ignore les adversaires qui arrivent pendant la course.
2. **Danger atteint trop haut** : le point libre est jugé atteignable, mais en match le porteur n'y arrive pas (adversaires qui reviennent, ralentissement), ou y arrive sans en tirer le danger annoncé.
3. **Passe sous-évaluée** : la passe perd de la valeur (réussite, gêne du receveur, perte à mi-chemin) par rapport à ce qu'elle rapporte vraiment.
4. **Écart d'horizon** : la conduite promet un gain à 1,5 s, la passe un gain à la réception plus une part de la suite ; les deux valeurs ne se comparent pas au même horizon.

**What to build :** relevé en lecture seule, sans changer le moteur, branché comme celui du `51` :
1. Pour chaque décision du porteur suivie d'une action jouée (conduite, passe au sol, passe en l'air ; hors coups de pied arrêtés et contacts de la tête), noter la **valeur annoncée** (valeur réelle de l'option choisie) et ses composantes : chance de garder, danger atteint, danger au départ, coût de la perte.
2. **Valeur réalisée** à trois horizons après la décision (1,5 s, 3 s, 5 s) : si l'équipe a toujours le ballon (ou le ballon est en route vers un coéquipier), danger du ballon à cet instant ; si elle l'a perdu, moins le coût de la perte là où il a été perdu. Même grille que le moteur.
3. **Calibration par type d'option** (conduite, passe au sol, passe en l'air) : valeur réalisée moyenne contre valeur annoncée moyenne, par tranche de valeur annoncée. On compare sur la valeur réelle annoncée, pas sur la valeur perçue : le choix sous erreur ne fausse pas la comparaison à valeur réelle égale.
4. **Composantes** : pour les conduites, chance de garder annoncée contre part des conduites où le ballon est encore à l'équipe à 1,5 s ; danger atteint annoncé contre danger réel du porteur à la fin de la conduite (et distance réellement parcourue contre distance au point libre). Pour les passes, chance de réussite annoncée contre passes reçues par un coéquipier.
5. **Conclusion chiffrée** : part de chaque hypothèse ; ticket de correction proposé au propriétaire (sans réglage ici) ; le `52b` reste suspendu jusque-là.

**Attributs :** Dribbling, Pace (conduite), Passing et Vision (passe), lus, pas modifiés.

**Blocked by :** `52b` (suspendu ; constat). **Bloque :** la correction de la valeur des conduites, puis la reprise du `52b`.

**Status:** livré (03/12/2026), validé expert + QC (réserves A1 à A3 acceptées par le propriétaire)

## Seuils de mesure (validés par le propriétaire le 03/12/2026 : « Je valide »)

| Mesure | Seuil proposé |
|---|---|
| Horizons de la valeur réalisée | 1,5 s (horizon de la conduite), 3 s (horizon principal), 5 s |
| Valeur surestimée (par type) | à 3 s, valeur réalisée moyenne inférieure à l'annoncée, intervalle de confiance à 95 % (par match) excluant 0 |
| Conduite trop valorisée par rapport à la passe | écart (annoncé − réalisé) des conduites supérieur à celui des passes au sol d'au moins 10 % de la valeur annoncée moyenne des conduites, et intervalle à 95 % de la différence excluant 0 |
| Chance de garder la conduite | part réelle du ballon encore à l'équipe à 1,5 s à plus de 5 points sous l'annoncée : hypothèse 1 retenue |
| Danger atteint | danger réel à la fin de la conduite inférieur de plus de 20 % au danger annoncé : hypothèse 2 retenue |
| Passe sous-évaluée | valeur réalisée des passes au sol supérieure à l'annoncée (IC 95 % excluant 0) : hypothèse 3 retenue |
| Horizon | si le classement conduite/passe s'inverse entre 1,5 s et 5 s : hypothèse 4 retenue |
| Tranches de valeur annoncée | 5 quantiles par type d'option |
| Échantillon | 100 matchs de Ligue 1, graines d'audit, PC, `--processus 19` |
| Moteur inchangé | mêmes empreintes avec et sans relevé (test sur 8 min de jeu) |

## Estimation

| Poste | Durée |
|---|---|
| Analyse (valeur des options, suivi de la conduite et de la passe dans la trace) | 30 min |
| Développement (relevé : valeur annoncée, composantes, valeur réalisée aux trois horizons) | 1 h |
| Tests (moteur inchangé, valeur réalisée sur une scène construite) | 25 min |
| Intégration et vérifications (relevé, calibration, rapport, ticket de correction) | 35 min |
| **Total (travail effectif)** | **2 h 30** |

Confiance : moyenne (suivre la fin d'une conduite et la réception d'une passe dans la trace demande peut-être un branchement de plus). Découpage examiné (au-delà de 2 h) : non retenu, un seul relevé ; la correction sera un ticket séparé. Temps machine, non compté : relevé de 100 matchs (environ 15 min, PC), suite complète (environ 2 à 3 min).

## Acceptance criteria

- [x] Seuils de mesure validés par le propriétaire avant le code
- [x] Moteur inchangé (mêmes empreintes avec et sans relevé, test sur 8 min de jeu)
- [x] Calibration valeur annoncée / réalisée par type d'option, aux trois horizons
- [x] Composantes de la conduite (garder, danger atteint, distance) et de la passe (réussite) comparées à l'issue réelle
- [x] Part de chaque hypothèse et ticket de correction proposé au propriétaire
- [x] Suite complète au compte attendu : 3 943 passés, 5 ignorés (NLG), 1 min 54, PC = 3 939 + 4 tests du relevé

## Réalisé (03/12/2026, PC)

- Relevé `scripts/mesure_valeur_conduites.py` : enveloppe `match.choose_action` (transition, contact de la tête, coup de pied arrêté) et `match._record_decision` (décision jouée) ; valeur annoncée = `Action.value` (valeur réelle de l'option choisie) et composantes recalculées sans tirage (`keep_ball_probability`, `free_point` dans la direction choisie, `pass_success_probability`) ; valeur réalisée lue après le match dans `trace.ball_track` (un point par pas du moteur) et les buts de la trace.
- Tests : `tests/test_mesure_valeur_conduites.py`, 4 tests (valeur réalisée : gardé, perdu, but, ballon en l'air, non résolu ; conduite et réception ; types ; moteur inchangé).
- Relevé : 100 matchs, 23,4 min à 10 processus (`53-releve.txt`, JSON local). Un premier lancement à 19 processus a manqué de mémoire (15,4 Go sur le PC, environ 0,6 Go par processus en fin de match) ; relancé à 10 processus avec des enregistrements allégés.

## Résultats (`main` `3839c64`, 100 matchs, PC)

Échantillon : 207 129 décisions jouées ; analyse principale sur les 148 201 en transition neutre (71,6 %) : 60 442 conduites, 87 385 passes au sol, 374 passes en l'air. Non résolues : 5 à 7 % selon l'horizon.

**1. Valeur annoncée contre réalisée** (moyennes ; écart annoncée − réalisée, IC à 95 % sur les moyennes par match) :

| Type | Annoncée | Réalisée 1,5 s | 3 s | 5 s | Écart à 3 s |
|---|---|---|---|---|---|
| Conduite | 0,0280 | 0,0274 | 0,0278 | 0,0293 | − 0,0022 [− 0,0037 ; − 0,0007] |
| Passe au sol | 0,0150 | 0,0147 | 0,0148 | 0,0147 | 0,0000 [− 0,0003 ; + 0,0003] |
| Passe en l'air | − 0,0010 | − 0,0111 | − 0,0101 | − 0,0091 | + 0,0097 [+ 0,0044 ; + 0,0151] |

En moyenne, **la conduite n'est pas surestimée** : elle rapporte un peu plus qu'annoncé, à tous les horizons. La passe au sol est juste. La passe en l'air est surestimée, mais il n'y en a que 374.

**2. Calibration à 3 s par quantile de valeur annoncée :**

| Quantile | Conduite annoncée / réalisée | Passe au sol annoncée / réalisée |
|---|---|---|
| Q1 | 0,0083 / 0,0066 | 0,0032 / 0,0071 |
| Q2 | 0,0137 / 0,0105 | 0,0100 / 0,0102 |
| Q3 | 0,0177 / 0,0130 | 0,0131 / 0,0125 |
| Q4 | 0,0221 / 0,0186 | 0,0166 / 0,0150 |
| Q5 | 0,0666 / **0,0901** | 0,0315 / 0,0293 |

Les conduites de valeur faible à moyenne (Q1 à Q4) sont surestimées : elles rapportent 16 à 27 % de moins qu'annoncé. Les conduites de forte valeur (Q5, près du but adverse) sont **sous-estimées de 35 %** : elles rapportent bien plus que la grille de danger ne le dit. Les passes au sol sont justes, sauf Q1 (passes de faible valeur, sous-estimées).

**3. Composantes de la conduite et de la passe :**
- Chance de garder le ballon : 0,893 annoncée, 0,915 réelle à 1,5 s.
- Danger : 0,0282 au départ, 0,0297 annoncé au point libre, 0,0304 réellement atteint.
- Distance : 2,39 m annoncés, 2,54 m parcourus. Trois conduites sur quatre ne durent pas 1,5 s (76,9 % finissent avant, le ballon lâché ou perdu).
- Passes au sol : réussite annoncée 0,859, réelle 0,856.

**Part de chaque hypothèse (seuils validés) :**
- **Conduite trop valorisée par rapport à la passe : non.** L'écart conduite − passe vaut − 0,0022 [− 0,0037 ; − 0,0007] à 3 s, de signe opposé au seuil.
- **1. Chance de garder trop haute : non démontrée par la comparaison brute** (0,915 réelle pour 0,893 annoncée ; réserve A2 : la chance annoncée vaut pour 1,5 s, mais trois conduites sur quatre durent moins ; ramenée à environ 0,7 s, la loi du moteur attendrait environ 0,948, et le 0,915 observé pourrait être plus bas qu'attendu ; à comparer conduite par conduite à `keep^(durée/1,5)` dans un relevé ultérieur).
- **2. Danger atteint trop haut : écartée** (0,0304 atteint pour 0,0297 annoncé).
- **3. Passe au sol sous-évaluée : écartée** (écart nul à 3 s).
- **4. Écart d'horizon : écartée** (même classement à 1,5, 3 et 5 s).

## Conclusion et ticket proposé au propriétaire (aucun réglage ici)

L'hypothèse du `52b` est fausse : en moyenne, le moteur ne surévalue pas la conduite. Ses composantes (garder, avancer, danger atteint) sont justes. Le défaut est ailleurs et localisé. Près du but adverse (Q5), une conduite rapporte 35 % de plus que la grille de danger ne l'annonce : le moteur transforme le ballon porté près de la surface en tirs et en buts bien plus que le football réel, sur lequel la grille est construite. Cela rejoint les 5,5 buts par match actuels, déjà élevés. **Hypothèse, non démontrée (réserve A3)** : avec la structure S2 (`52b`), les porteurs auraient suivi plus souvent la conduite dans ces zones, d'où l'emballement (tirs 15,8 → 29,2, buts 5,5 → 13,1) ; aucune mesure ne répartit encore les conduites ajoutées sous S2 par quantile. Par ailleurs, 80 % des conduites (Q1 à Q4) rapportent environ 20 % de moins qu'annoncé alors que les passes au sol de même rang sont justes : un biais relatif réel en faveur de la conduite dans le jeu courant, à ne pas perdre de vue.

**Ticket proposé : diagnostic de la conduite près de la surface adverse** (ce qui suit une conduite de forte valeur : tirs dans les 3 s, défenseurs qui ferment ou taclent le porteur, buts par tir) et de son lien avec le nombre de buts par match. Il mesure d'abord, sous S2 (`52b-essai-S2.patch`), où se placent les conduites ajoutées (par quantile de valeur), puis traite Q5 ou Q1-Q4 selon le résultat, avant de reprendre le `52b`. Le relevé corrige au passage la réserve A1 (sans point libre : danger au départ et distance nulle, comme le moteur).

Limites : comparaison en transition neutre (poids 1 et 1) ; la valeur réalisée suit l'équipe, pas le seul porteur ; « réalisé » au sens de la même grille de danger, buts comptés 1.

**Durée :** estimée 2 h 30 ; réelle environ 1 h 50 (− 27 %, sous 30 % : la piste du ballon de la trace a évité un branchement par pas du moteur). Temps machine : premier relevé arrêté par manque de mémoire, relevé complet 23,4 min, suite 1 min 54.

## Comments

- 03/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ ; clôture VALIDÉ. Réserves A1, A2 et A3 acceptées par le propriétaire (« J'accepte A1, A2, A3 ») ; résultats et conclusion nuancés après la clôture (texte du ticket, hors code revu).
  - A1 (réserve) : sans point libre, le relevé compte 2 m d'avancée et le danger correspondant, le moteur le danger au départ ; biais dans le sens qui renforce la conclusion ; à corriger au prochain usage du script.
  - A2 (réserve) : hypothèse 1 « non démontrée » et non « écartée » (durée réelle des conduites).
  - A3 (réserve) : lien entre Q5 et l'emballement du `52b` présenté comme hypothèse ; le ticket suivant mesure sous S2 où se placent les conduites ajoutées et garde en vue la surestimation de Q1 à Q4.
  - A4 (facultatif) : réussite annoncée des passes en l'air sans `launch_blocked` ni centre (n = 362).
  - A5 (facultatif) : pas d'intervalle de confiance dans les cellules de calibration.
  - QC, réserves non bloquantes : perte après un ballon lâché estimée par heuristique (3 m) ; déterminisme testé sur un match.
