# ATT-02e: Throwing seul en match, 85 contre 60 (D-94)

**Status:** livré (25/12/2026), validé expert + QC

**Origine :** dette D-94, contrôle décrit à DEC-279 (point 1). Lancé par le propriétaire le 25/12/2026 : « Oui, rejoue » (à la question : « Je rejoue 216 matchs où seul Throwing change ? »).

**En quoi il consiste :** rien ne change dans le jeu. Au contrôle d'`ATT-02b`, le gardien noté 85 gardait moins souvent le ballon après une relance à la main que celui noté 60, mais ses sept notes changeaient ensemble. On rejoue des matchs où seule sa note de Throwing change.

**Classification :** mesure seule. **Critère d'arrêt :** une seule série de 216 matchs, jugée une fois ; pas de troisième série (DEC-279). Relance du match différente avec la sonde : arrêt.

**Blocked by :** aucun. **Bloque :** la phase 3 (DEC-280).

## Contrat, écrit avant la série

**Mesure** : celle du contrôle d'`ATT-02b`, inchangée. Part des relances à la main encore à l'équipe 5 s après. Relance à la main : ballon en main, au sol, partenaire à portée de bras à 85 (hors de portée à 60, il la joue au pied ; comptée dans le total, comme à l'`ATT-02b`, et aussi relevée à part ; formulation précisée à la clôture, réserve A1). Écart relatif 85 contre 60, intervalle à 95 % par rééchantillonnage des graines (4 000 tirages).

**Série** : un gardien à Throwing 85, l'autre à 60, toutes leurs autres notes vraies, joueurs de champ intacts ; 108 graines jouées dans les deux sens. Graines 3220 à 3327, sans série antérieure trouvée ; un essai de code (30 minutes de la graine 3220, aucun chiffre affiché) a été déplacé sur la graine 3400.

**Règle de lecture (DEC-279), dans cet ordre :**

| Intervalle de l'écart | Verdict | Ce qu'on fera (DEC-108) |
|---|---|---|
| entier sous 0 | inverse confirmé | propriétaire, avec l'avis de Fred ; aucun correctif ici |
| sinon, borne basse au-dessus de - 4,4 % | suspension levée | le verdict du rejeu revient : « établi, peu visible » (détour - 6,8 %), D-94 soldée |
| tout le reste | reste suspendu | propriétaire, qui dit si la phase 3 s'ouvre sans réponse (D-94) ; question reposée à la porte 3 ; pas de troisième série |

- 4,4 % est l'écart vu au contrôle d'`ATT-02b`, pas une constante du moteur.

**Puissance**, calculée avant la série sur la dispersion du contrôle d'`ATT-02b` (environ 420 relances par note, 94,5 % gardées ; 400 séries simulées par ligne) :

| Vrai écart | Inverse confirmé | Suspension levée | Reste suspendu |
|---|---|---|---|
| + 1 % | 1 % | 90 % | 9 % |
| 0 | 2 % | 78 % | 20 % |
| - 2,2 % | 28 % | 28 % | 44 % |
| - 4,4 % | 80 % | 2 % | 18 % |

**Limites.** « Suspension levée » ne prouve pas que Throwing aide en match : la loi n'annonce que 0,5 à 0,9 ballon perdu de moins pour 100 lancers, hors de portée de cette série. Une petite baisse, autour de 2 %, peut passer dans les trois cases. Les données d'`ATT-02b` ne sont pas ajoutées à celles-ci.

**Sans vote** : relances et pertes par note, distance du partenaire choisi, adversaire le plus proche de lui (hypothèse : à 85, il choisit un partenaire plus risqué, le choix lisant la même note que le geste), relances jouées au pied, buts (témoin, jamais une cible).

- La note agit aussi sur le choix du geste et du partenaire : les deux gardiens ne jouent pas les mêmes relances. L'écart mesure l'effet total, pas la seule précision du lancer.

## Validation de la sonde

- Contrôleur de sonde, 25/12/2026 : `SÉRIE POSSIBLE`, aucun point bloquant ; ses deux remarques (graine 3220 dans un test, qui tranche « reste suspendu ») sont corrigées avant la série.
- Neutralité, graine 3400, 90 min, deux sens : empreintes égales avec et sans sonde (`7e8cd504`, `62173600`) ; 27 relances sur 27 identiques au moteur ; les 8 relances à la main retrouvées par une lecture indépendante du ballon.
- Mesure inchangée : deux matchs du contrôle d'`ATT-02b` rejoués, identiques à l'archive ; 197 sur 213 et 199 sur 206 retrouvés.
- Puissance recalculée par lui : même lecture ; ligne - 2,2 % : 29, 21 et 50 %.

## Commandes (PC, `PYTHONHASHSEED=0`)

- `-m scripts.sonde_gardien lancer 108 --debut 3220 --processus 18 --json .scratch/methode/mesures/ATT-02e-serie.json` (environ 30 min)
- `-m scripts.sonde_gardien lire-lancer .scratch/methode/mesures/ATT-02e-serie.json`
- après le verdict, sans vote : `.scratch/methode/mesures/ATT-02e-robustesse.py .scratch/methode/mesures/ATT-02e-serie.json`

## Résultat de la série (25/12/2026, PC, 216 matchs, 27,5 min, `mesures/ATT-02e-lecture.log`)

Sonde inchangée pendant la série (`b15495a5`). 3 696 relances, même ballon que le match partout.

| | À 85 | À 60 |
|---|---|---|
| Relances à la main | 418 | 428 |
| Perdues dans les 5 s | 22 | 16 |
| Gardées | 94,7 % | 96,3 % |

**Écart - 1,6 % [- 4,29 ; + 1,14] : suspension levée.** L'intervalle contient 0, la borne basse est au-dessus de - 4,4 %. Verdict de Throwing : « établi, peu visible » sur la même relance (détour - 6,8 %), non retrouvé en match. D-94 soldée.

**De justesse, et sans preuve que Throwing aide** (lu après le verdict, sans vote, `mesures/ATT-02e-robustesse.txt`) : la borne basse est à 0,1 point du seuil ; en refaisant le calcul avec 200 autres tirages, elle passe 156 fois. Le point estimé reste négatif, comme à l'`ATT-02b`. Les deux séries additionnées, que le contrat exclut : 38 pertes sur 631 à 85, 23 sur 634 à 60, p d'environ 0,05, lancers comptés comme indépendants ; cumul biaisé, la première série changeait sept notes et a déclenché la seconde. Une petite baisse n'est donc pas exclue.

**Le verdict tient à un ballon** (contrôle qualité et expert, réserve A1, `mesures/ATT-02e-robustesse.py`). Les 428 relances à 60 en comptent 3 jouées au pied, partenaire trop loin pour son bras (graines 3236, 3272 et 3276) ; une est perdue. Sans elles : 22 sur 418 contre 15 sur 425, - 1,8 % [- 4,55 ; + 0,86], et la règle dirait « reste suspendu ». Elles restent comptées : c'est la définition fixée avant la série, et les retirer trierait les gestes selon la note testée. À lire : le match ne tranche pas ; seul le rejeu établit le bon sens.

**Sans vote** : partenaire à 12,6 m contre 12,7, son adversaire le plus proche à 10,0 m contre 9,7 : l'hypothèse du partenaire plus risqué n'est pas appuyée (les adversaires sur la ligne du lancer n'ont pas été mesurés). 3 relances jouées au pied à 60, 0 à 85. Buts, témoin : 2,80 et 2,69.

**Pourquoi l'effet est faible** : l'erreur du lancer seule baisse de 47 % entre 60 et 85, mais l'avance donnée dans la course du partenaire lit Passing, même à la main (`possession.py`, `dosage_quality`) ; mal dosée, elle laisse 2,93 m d'écart aux deux notes. Dette D-97, porteur proposé `L77`.

## Décisions de Fred

- 25/12/2026, niveau 3, non bloquant (DEC-282) : il a écrit la règle et ne conclut pas dessus (DEC-260), la session l'applique ; garder la suspension pour marge étroite serait une condition ajoutée après lecture. Suite proposée au propriétaire à la porte 3 (`L106`) : D-97, porteur `L77`, contrôle en match refait seulement si la phase 3 touche la relance à la main ou le choix du partenaire.

## Estimation

1 h : sonde et tests 20 min, contrôle 10 min, lecture, documentation et clôture 30 min. Confiance élevée. Machine : 30 min de matchs, suite complète 7 min.

**Réel : environ 45 min** (- 25 %), attentes déduites de l'horloge. Machine : série 27,5 min, suite complète, tests de la sonde 5 min.

## Acceptance criteria

- [x] Aucun fichier de `v2engine/` dans le diff
- [x] Seule la note de Throwing des deux gardiens change ; empreinte inchangée avec et sans sonde
- [x] Contrôleur de sonde avant la série (DEC-260)
- [x] Verdict rendu par la règle écrite, une seule fois
- [x] Suite complète passée, compte comparé à l'attendu : 5 192 passés, 5 ignorés (PC, `-n 18`, 6 min 43) ; 5 187 avant, 5 tests ajoutés

## Comments

**25/12/2026, clôture, passage 1** (empreinte `e839c598`) : expert `APPROVED_WITH_RESERVATIONS`, contrôle qualité `VALIDÉ`. Réserve de rédaction A1 (relances jouées au pied comptées, non dit) corrigée ; facultatif A2 fait. Tests renforcés à la demande du contrôle qualité : buts rattachés à leur note, relance non jugée ni gardée ni perdue. Sonde, mesure et verdict inchangés.

**25/12/2026, clôture, passage 2** (empreinte `5620e854`) : expert `APPROVED` sans réserve, contrôle qualité `VALIDÉ` ; clôture `VALIDÉ`. Suite complète relancée : 5 192 passés, 5 ignorés (PC, `-n 18`). Facultatif A4 fait (`L106`), A3 non fait (description d'une fonction de test : deux relances jugées, plus une non jugée).
