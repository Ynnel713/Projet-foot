# 50: Diagnostic du bruit de décision dans les passes contrées

**Chantier :** `v2-realisme` (demande du propriétaire du 03/12/2026 : « lance le diagnostic du bruit de décision » ; suite du `49`). **Priorité :** P2. **Catégorie :** mesure.

**Constat (`49`, 100 matchs, PC, `main` `7855878`) :** 4,3 % des passes au sol sont contrées au départ (52 par match, 0,23 but encaissé par match dans les 15 s). **62 % d'entre elles (3 234)** relèvent du bruit de décision : le porteur percevait l'adversaire à son coût, la passe choisie n'était pas la meilleure option réelle (perte de plus de 10 % de la valeur du meilleur choix, `BEST_CHOICE_TOLERANCE`). 13 % relèvent de la valorisation, 11 % du chiffrage, 14 % de la perception.

**Vérifié au lancement (03/12/2026, relevé du `49`, JSON local) :**
- Sensibilité demandée par l'expert au `49` : la part du bruit vaut **64 / 62 / 60 %** avec un seuil de perception de 0,3 / 0,5 / 0,7. Elle ne dépend pas du seuil.
- Profil des 3 234 cas : sous pression de 2 adversaires ou plus 70 %, d'un seul 30 % ; une passe sûre (≥ 85 %, 25 m au plus) existait dans 61 % des cas ; options envisagées : 12 en médiane ; écart de valeur au meilleur choix 0,59 en médiane (59 % de la valeur du meilleur, très loin de la tolérance de 10 %) ; chance réelle de la passe choisie 0,68 en médiane, perçue 0,69 ; 13 buts encaissés en 100 matchs.
- Modèle (`decision.choose_action`, ticket `33`) : chaque option reçoit une erreur gaussienne fraîche, d'écart-type `perception_error` × |valeur du meilleur choix| (Decisions : 1,1 à 11, 0,36 à 55, 0,08 à 99 ; multipliée par 1 + gêne × k(Composure) sous pression) ; le porteur prend le maximum perçu. La courbe du meilleur choix suivi (95 / 70 / 45 % selon Decisions) a été réglée le 04/11/2026 ; le recalage prévu après la perception (`08d`) n'a pas été fait (`docs/INDICATEURS_V2.md`).

**Hypothèses à départager :**
1. **Dérive de la courbe** : le taux de meilleur choix suivi en match n'est plus sur la courbe validée (options plus nombreuses depuis les tickets `15`, `43`, perception, pression).
2. **Nombre d'options** : avec une erreur fraîche par option, le maximum de 12 tirages choisit d'autant plus souvent une option moyenne que les options sont nombreuses (« malédiction du gagnant »).
3. **Pression et Composure** : l'erreur gonfle sous pression (70 % des cas à 2 adversaires ou plus).
4. **Échelle de l'erreur** : l'erreur est proportionnelle à la valeur du meilleur choix, la même pour une passe sûre et une passe risquée ; une option risquée à forte valeur potentielle profite plus du tirage.
5. **Joueurs faibles** : les passes contrées par bruit viennent surtout de porteurs à Decisions basse (comportement voulu).

**What to build :** relevé en lecture seule, sans changer le moteur :
1. **Courbe du meilleur choix en match** : part des décisions qui prennent le meilleur choix factuel, par tranche de Decisions, comparée à la courbe validée (`scripts.measure_v2_meilleur_choix`, même graine d'audit), sur le `main` actuel.
2. **Profil du bruit** (relevé `45` étendu : `scripts/mesure_passes_contrees.py`) : pour chaque passe au sol, Decisions et Composure du porteur, gêne, écart-type de l'erreur, nombre d'options, type du meilleur choix réel (passe, conduite, tir) ; pour les passes contrées par bruit, leur répartition selon ces grandeurs.
3. **Nombre d'options** : part des choix qui ne sont pas les meilleurs, par tranche de nombre d'options, pour toutes les décisions de passe au sol.
4. **Conclusion chiffrée** : part de chaque hypothèse ; ticket de correction proposé au propriétaire (ou « comportement voulu »), sans réglage ici.

**Attributs :** Decisions, Composure (lus, pas modifiés).

**Blocked by :** `49` (livré). **Bloque :** le ticket de correction qui en sortira.

**Status:** livré (03/12/2026), validé expert + QC (réserves A1 et A2 acceptées par le propriétaire)

## Seuils de mesure (validés par le propriétaire le 03/12/2026 : « Je valide »)

| Mesure | Seuil proposé |
|---|---|
| Choix « pas le meilleur » | perd au moins 10 % de la valeur du meilleur choix réel (`BEST_CHOICE_TOLERANCE`, comme le moteur) |
| Tranches de Decisions | 0-40, 40-55, 55-65, 65-75, 75-100 (celles de `measure_v2_meilleur_choix`) |
| Courbe validée | `best_choice_probability`, écart toléré ± 5 points par tranche avant de parler de dérive |
| Nombre d'options | 1-5, 6-10, 11-15, 16 et plus |
| Pression | adversaires à 5 m ou moins : 0, 1, 2 ou plus (comme au `45`) |
| Composure | tranches 0-40, 40-60, 60-75, 75-100 |
| Échantillon | relevé : 100 matchs de Ligue 1, graines d'audit, PC ; courbe du meilleur choix : 20 matchs (script à un processus) |

## Estimation

| Poste | Durée |
|---|---|
| Analyse (choix sous bruit, erreur, options) | 20 min, en partie faite au lancement |
| Développement (relevé étendu) | 40 min |
| Tests (nouvelles colonnes ; moteur inchangé) | 20 min |
| Intégration et vérifications (courbe, relevé, rapport, ticket de correction) | 40 min |
| **Total (travail effectif)** | **2 h** |

Confiance : moyenne. Temps machine, non compté : relevé de 100 matchs (environ 13 min), courbe du meilleur choix sur 20 matchs à un processus (environ 25 min), suite (environ 2 min), PC ; un seul travail lourd à la fois.

## Acceptance criteria

- [x] Seuils de mesure validés par le propriétaire avant le code
- [x] Moteur inchangé (mêmes empreintes avec et sans relevé, test sur 8 min de jeu)
- [x] Courbe du meilleur choix en match par tranche de Decisions, comparée à la courbe validée
- [x] Profil du bruit (Decisions, Composure, pression, nombre d'options, meilleur choix réel) sur 100 matchs
- [x] Part de chaque hypothèse et ticket de correction proposé au propriétaire
- [x] Suite complète au compte attendu : 3 922 passés, 5 ignorés (NLG), 1 min 49, PC = 3 921 + 1 test du relevé

## Réalisé (03/12/2026, PC)

- Relevé `scripts/mesure_passes_contrees.py` étendu (`noise_profile`) : Decisions et Composure du porteur (`condition.effective_rating`), gêne (`possession.pressure`), écart-type relatif de l'erreur (`decision.perception_error`), meilleur choix réel (`best_kind` de l'action) ; appels sans tirage. Test ajouté dans `tests/test_mesure_passes_contrees.py`.
- Courbe du meilleur choix : `scripts.measure_v2_meilleur_choix 20` (`.scratch/v2-realisme/mesures/50-meilleur-choix.txt`, 66 s par match, un processus). Relevé : 100 matchs, `50-releve.txt` (JSON local), 12,6 min.

## Résultats (`main` `7855878`, PC)

**1. Dérive de la courbe : confirmée, forte.** Meilleur choix suivi en match (toutes décisions du porteur, 20 matchs) contre la courbe validée :

| Decisions | Décisions | Mesuré | Courbe validée | Écart |
|---|---|---|---|---|
| 0-40 | 521 | 53,7 % | 49,2 % | + 4,5 |
| 40-55 | 3 891 | 55,6 % | 58,7 % | − 3,1 |
| 55-65 | 9 109 | 58,4 % | 67,8 % | **− 9,4** |
| 65-75 | 20 998 | 58,8 % | 79,0 % | **− 20,2** |
| 75-100 | 8 611 | 65,4 % | 88,1 % | **− 22,7** |

Le meilleur choix ne dépend presque plus de Decisions (54 à 65 % au lieu de 49 à 88 %). Choix faits : conduite 37,5 %, passe 61,2 %, tir 1,4 %.

**2. Nombre d'options : écartée.** Passes au sol qui ne sont pas le meilleur choix : 51,3 % (6-10 options), 53,5 % (11-15), 50,0 % (16 et plus).

**3. Pression : effet partiel.** Pas le meilleur choix : 43,7 % sans adversaire à 5 m, 49,0 % avec un, 57,6 % avec deux ou plus. Passes contrées par bruit : 70 % à deux adversaires ou plus. Composure : peu d'effet (47,6 à 55,2 % selon la tranche).

**4. Échelle de l'erreur : probablement pas la cause principale, à confirmer (réserve A1 de l'expert).** Erreur relative moyenne 0,40 pour toutes les passes, 0,41 pour les choix qui ne sont pas les meilleurs, 0,45 pour les passes contrées par bruit ; c'est la chance réelle qui diffère (0,93 meilleur choix, 0,82 pas le meilleur, 0,59 contrées par bruit). Hypothèse principale, non démontrée : entre deux options dont la valeur diffère de 15 %, l'erreur seule d'un bon joueur fait déjà choisir la moins bonne environ une fois sur quatre (calcul de l'expert) ; tout dépend de la répartition des valeurs entre options, non mesurée ici. Indice en faveur : l'écart médian des erreurs (0,30 à Decisions 75-100, 0,59 pour les passes contrées par bruit) demande un tirage de plus de deux écarts-types pour un bon joueur peu pressé.

**5. Joueurs faibles : effet présent, minoritaire (réserve A2 de l'expert).** Passes contrées par bruit par Decisions : 2,8 / 12,9 / 26,6 / 43,7 / 14,0 %, contre 1,4 / 9,1 / 19,8 / 51,6 / 18,1 % des passes : les Decisions 0-55 pèsent 1,5 fois leur part (0-40 : 2 fois), et 66 % de leurs passes ne sont pas le meilleur choix à 0-40 (51 à 56 % ailleurs). Effet voulu, mais pas la cause principale.

**Indice nouveau : la conduite sous-évaluée.** Dans 69 % des passes contrées par bruit (2 243 sur 3 234), le meilleur choix réel était une **conduite** ; une passe dans 29 %, un tir dans 2 %. Le porteur passe dans les pieds d'un adversaire alors que garder le ballon valait mieux. Or la conduite est jugée autrement que la passe : direction avec une erreur gardée pendant la possession (`felt`), espace jugé avec Anticipation (part de l'élan des adversaires prolongée, 30 à 100 %) sur les adversaires perçus. Un écart systématique entre la valeur perçue et la valeur réelle des conduites expliquerait un mauvais choix fréquent et presque indépendant de Decisions.

## Conclusion et ticket de correction proposé au propriétaire (aucun réglage ici)

Le « bruit de décision » des passes contrées n'est pas, pour l'essentiel, du bruit : 53 % des passes au sol ne sont pas le meilleur choix réel, à peu près quelle que soit la note de Decisions, alors que l'erreur gaussienne des bons joueurs est faible. La courbe validée du ticket `33` n'est plus tenue depuis la perception (`08d`) et ses suites ; le recalage prévu n'a jamais été fait.

1. **Ticket proposé (diagnostic, prioritaire) : décomposer l'écart au meilleur choix**. Pour chaque décision, comparer le meilleur choix réel, le meilleur choix sur les valeurs perçues sans erreur gaussienne, et le choix fait ; séparer ce qui vient des adversaires perçus (`08d`), de l'Anticipation sur les conduites (`seen_as`), de l'erreur gardée sur les directions (`felt`) et du tirage. Hypothèse principale à tester : les conduites perçues sont sous-évaluées par rapport aux réelles. Difficulté : mesurer sans consommer de tirage (calcul des valeurs perçues à côté du choix).
2. **Ensuite, recaler la courbe du meilleur choix** (constante `_ERROR_POINTS` ou correction de la cause trouvée au point 1), avec la mesure `measure_v2_meilleur_choix` comme critère.
3. Pression : effet secondaire (+ 14 points de mauvais choix à deux adversaires), à revoir après le point 1.

Limites : la courbe porte sur 20 matchs (toutes décisions), le relevé sur les passes au sol jouées (pas sur les conduites ni les tirs) ; « meilleur choix réel » et « valeur » sont ceux du moteur (`best`, `gap`), pas une vérité externe.

**Durée :** estimée 2 h ; réelle environ 1 h 50 (− 8 %). Temps machine : courbe 20 matchs (environ 22 min), relevé 12,6 min, suite 1 min 49.

## Comments

- 03/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ ; clôture VALIDÉ. Réserves A1 et A2 acceptées par le propriétaire (« J'accepte A1 et A2 ») ; points 4 et 5 des résultats nuancés après la clôture (texte du ticket, hors code revu).
  - A1 (réserve) : hypothèse 4 tranchée sans calcul ; reformulée en hypothèse principale ; le ticket suivant mesure la part de mauvais choix qui reste sans le tirage gaussien.
  - A2 (réserve) : hypothèse 5 écartée trop vite ; reformulée en « effet présent, minoritaire ».
  - A3 (facultatif) : pas de part chiffrée par hypothèse.
  - Pour le ticket suivant (expert) : calculer les valeurs perçues sans tirage à côté de `choose_action`, sans consommer `PERCEPTION` ; mesurer par tranche de Decisions cinq taux de meilleur choix (réel, perçu sans gaussienne, `felt` seul, `seen_as` seul, choix final) ; vérifier d'abord que la gaussienne seule, sur les valeurs réelles, reproduit la courbe validée.
  - QC, réserves non bloquantes : ligne d'import longue dans le test ; parts des hypothèses en partie qualitatives.
