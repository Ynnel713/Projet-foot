# 55: Défense de la surface ou décision de tirer : diagnostic avant correction

**Chantier :** `v2-realisme` (demande du propriétaire du 03/12/2026 : « Lance le 55 » ; suite du `54`). **Priorité :** P2. **Catégorie :** mesure (outil de relevé, moteur inchangé).

**Constat (`54`, moteur actuel, 100 matchs, PC) :**
- Les tirs sont trop nombreux (15,98 par équipe, repère 8 à 15) et trop proches du but : 23,0 % [21,0 ; 24,9] hors de la surface (repère 31,7 %), 28,5 % à moins de 11 m. Buts : 5,46 par match (repère 2 à 3,5).
- Le porteur n'est pas moins serré près du but (adversaire à 1,5 m) et les tirs ne sont pas trop libres (18,7 % sans défenseur à 2 m). Tirs contrés : 25,8 %.
- Les conduites près du but (Q5) rapportent 1,35 fois l'annoncé (`53`) : le moteur ne les surévalue pas, il les sous-évalue plutôt.
- Dans le moteur, un défenseur dans sa propre surface tente moins de tacles : prudence de surface, facteur de 0,75 à 0,35 selon Decisions (`duel.tackle_attempt_factor`, `TACKLE_BOX_FACTOR_BY_DECISIONS`, ticket `21c1`).

**Hypothèses à départager :**
- **(a) Défense de la surface** : les défenseurs proches du porteur ne lui barrent pas le chemin du but. Le porteur avance vers le but près de la surface aussi vite qu'au milieu, avec rarement un défenseur entre lui et le but, et il est moins taclé dans la surface qu'aux abords.
- **(b) Décision de tirer** : le porteur tire trop facilement. Le tir rapporte moins que la valeur que le moteur lui annonce, ou trop de tirs sont pris sur de faibles occasions.

**What to build :** extension en lecture seule du relevé du `54` (`scripts/mesure_conduite_surface.py`), moteur inchangé :
1. **Épisodes de conduite** (décisions de conduite successives du même porteur, sans lâcher le ballon), selon la zone de départ (30 derniers mètres, milieu de 35 à 70 m) : mètres gagnés vers le but, durée, vitesse de progression vers le but, issue (tir, perte, passe). Compter par épisode, pas par décision (réserve A2 du `54`).
2. **Chemin du but barré** : à chaque décision de conduite, nombre de défenseurs de champ dans le couloir entre le porteur et le centre du but (à 2 m au plus de la ligne porteur-but, plus près du but que le porteur). Part des décisions avec au moins un défenseur barrant, selon la zone.
3. **Tacles** : tentatives (enveloppe de `resolve_tackle`, sans tirage ajouté) par seconde de conduite adverse et réussite, selon la zone du porteur : surface du tacleur, reste des 30 derniers mètres, milieu.
4. **Dépossession sans biais** (réserve A1 du passage 2 du `54`) : on retire du numérateur les seules pertes qui sont des tirs contrés, pas les conduites suivies d'un tir.
5. **Tir du tireur** : part des tirs précédés d'une conduite du tireur lui-même dans les 3 s, et distance conduite avant le tir.
6. **Valeur du tir** : valeur annoncée de l'option de tir (`Action.value`) contre buts réellement marqués, par tranche de valeur annoncée ; répartition de l'xG neutre des tirs (moins de 0,05 ; 0,05 à 0,10 ; 0,10 à 0,30 ; 0,30 et plus).
7. **Conclusion chiffrée** : (a), (b), ou les deux ; correction proposée au propriétaire (sans réglage ici). Le `52b` reste suspendu.

**Attributs :** Dribbling, Pace (conduite), Tackling, Aggression, Decisions, Positioning (défense), Finishing, Long Shots (tir), lus, pas modifiés.

**Blocked by :** `54` (livré). **Bloque :** la correction de la conduite près de la surface, puis la reprise du `52b`.

**Status:** livré (03/12/2026), validé expert + QC (réserves A1 et A2 acceptées par le propriétaire)

## Seuils de mesure (validés par le propriétaire le 03/12/2026 : « Je valide »)

| Mesure | Seuil proposé |
|---|---|
| Progression non freinée (a) | vitesse de progression vers le but par épisode dans les 30 derniers mètres au moins égale à 80 % de celle du milieu |
| Chemin rarement barré (a) | moins de 50 % des décisions de conduite dans les 30 derniers mètres avec un défenseur barrant (seuil de travail, sans repère réel) |
| Prudence de surface (a) | tentatives de tacle par seconde de conduite dans la surface du tacleur au plus égales à la moitié de celles du reste des 30 derniers mètres |
| Tir surévalué (b) | buts par tir inférieurs de plus de 20 % à la valeur annoncée du tir (IC 95 % par match excluant 0) |
| Tirs sur faibles occasions (b) | plus de 40 % des tirs à moins de 0,05 d'xG neutre (seuil de travail ; repère réel à confirmer) |
| Intervalles | IC 95 % par rééchantillonnage des matchs (2 000 tirages, graine sha256 fixe) sur chaque mesure qui porte un verdict |
| Échantillon | 100 matchs de Ligue 1, graines d'audit, PC, `--processus 10` |
| Moteur inchangé | mêmes empreintes avec et sans relevé (test sur 8 min de jeu) |

## Estimation

| Poste | Durée |
|---|---|
| Analyse (épisodes, couloir du but, tacles par zone, valeur du tir) | 25 min |
| Développement (épisodes, couloir, enveloppe du tacle, dépossession sans biais, valeur du tir) | 1 h 15 |
| Tests (épisode et couloir sur une scène construite, enveloppe du tacle sans tirage, moteur inchangé) | 25 min |
| Intégration et vérifications (relevé, rapport, correction proposée) | 35 min |
| **Total (travail effectif)** | **2 h 40** |

Confiance : moyenne (l'enveloppe de `resolve_tackle` doit ne rien changer aux tirages ; un épisode de conduite se reconstruit à partir des décisions). Découpage examiné (au-delà de 2 h) : non retenu, un seul relevé ; la correction sera un ticket séparé. Temps machine, non compté : relevé de 100 matchs (environ 21 min, PC, 10 processus), analyse (environ 5 min), suite complète (environ 2 min).

## Acceptance criteria

- [x] Seuils de mesure validés par le propriétaire avant le code
- [x] Moteur inchangé (mêmes empreintes avec et sans relevé, test sur 8 min de jeu, enveloppe du tacle comprise)
- [x] Épisodes de conduite, couloir du but, tacles par zone, dépossession sans biais, tir du tireur, valeur du tir relevés, avec IC 95 % par match sur les mesures qui portent un verdict
- [x] Conclusion chiffrée par hypothèse et correction proposée
- [x] Suite complète passée, compte comparé à l'attendu : 3 954 passés, 5 ignorés (NLG), PC, 2 min 21 (3 949 + 5)

## Réalisation

- `scripts/mesure_defense_surface.py` (nouveau) : reprend le relevé du `54` (`SurfaceProbe`, lignes des conduites) et ajoute, à chaque décision du porteur, sa position et les défenseurs de champ dans le couloir porteur - centre du but (2 m au plus de la ligne). Une enveloppe de `match.resolve_tackle` appelle le vrai tacle une fois et note la zone du porteur et l'issue. Elle n'ajoute aucun tirage : les empreintes sont identiques avec et sans relevé. Le relevé reconstruit aussi les épisodes de conduite à partir des décisions, compte les secondes de possession en jeu par zone (piste du ballon) et décrit chaque tir (qualité annoncée, but, xG, conduite du tireur). Analyse hors match : `--analyse f.json`. Intervalles par rééchantillonnage des matchs (fonction du `54`).
- Tests : `tests/test_mesure_defense_surface.py` (5 tests : zones, couloir, épisodes sur des décisions construites, tir du tireur, moteur inchangé et analyse).
- Relevé : 100 matchs, PC, 10 processus, 21,4 min (`mesures/55-releve.txt`) ; analyse corrigée (libellé de l'xG) `mesures/55-analyse.txt`. Le JSON reste local.

## Résultats (PC, moteur actuel, 100 matchs, 5,46 buts par match)

**(a) Progression non freinée : retenue.** Épisodes de conduite :

| Zone de départ | Épisodes par match | Gain moyen | Durée | Vitesse vers le but (IC 95 %) | Issue tir / passe / perte |
|---|---|---|---|---|---|
| 30 derniers mètres | 76,4 | 2,32 m | 1,25 s | 1,85 m/s [1,82 ; 1,89] | 19,5 % / 72,8 % / 5,6 % |
| Milieu (35-70 m) | 254,6 | 1,94 m | 1,01 s | 1,92 m/s [1,90 ; 1,94] | 0,1 % / 92,4 % / 4,4 % |

Près du but, le porteur avance vers le but à 0,96 fois sa vitesse du milieu [0,94 ; 0,98] (seuil 0,80) : la défense ne le freine presque pas.

**(a) Chemin rarement barré : écartée.** Décisions de conduite avec au moins un défenseur de champ dans le couloir du but : 90,7 % [88,8 ; 92,4] dans la surface, 73,7 % [72,3 ; 74,9] aux abords, 77,9 % [76,7 ; 79,0] sur les 30 derniers mètres (seuil 50 %), 79,1 % au milieu. Les défenseurs sont bien entre le porteur et le but.

**(a) Prudence de surface : écartée.** Tentatives de tacle par minute de possession adverse : 0,95 [0,79 ; 1,10] dans la surface, 1,25 [1,16 ; 1,33] aux abords, 0,86 [0,83 ; 0,89] au milieu. Rapport surface / abords : 0,76 [0,62 ; 0,89] (seuil 0,50). Réussite du tacle : 21,5 % dans la surface, 22,2 % aux abords, 22,1 % au milieu. Tentatives par match : 1,21 dans la surface, 6,21 aux abords, 26,11 au milieu.

**Dépossession sans biais** (pertes suivies d'un tir retirées du numérateur seulement, réserve du `54`) : 9,3 % [8,6 ; 9,9] sur les 30 derniers mètres contre 7,9 % [7,6 ; 8,3] au milieu, écart +1,32 point [+0,62 ; +2,00]. C'est l'écart non biaisé qu'estimait l'expert (+1,3).

**(b) Tir surévalué : écartée.** Buts par tir 0,171 pour une qualité annoncée moyenne de 0,178 : rapport 0,96 [0,90 ; 1,02] (seuil 0,80). Le tir est calibré par tranche de qualité annoncée (Q1 0,037 / 0,034 ; Q3 0,137 / 0,147 ; Q5 0,419 / 0,398).

**(b) Tirs sur faibles occasions : écartée.** Tirs à moins de 0,05 d'xG neutre : 19,9 % [17,6 ; 22,3] (seuil 40 %). Répartition (3 168 tirs dont l'xG est défini, penaltys exclus) : moins de 0,05 : 19,9 % ; 0,05 à 0,10 : 21,0 % ; 0,10 à 0,30 : 47,3 % ; 0,30 et plus : 11,8 %.

**Tir du tireur.** 50,4 % [48,6 ; 52,2] des tirs suivent une conduite du tireur dans les 3 s, sur 4,04 m en moyenne (médiane 2,94 m).

## Conclusion

La piste (b), au sens des seuils validés, est écartée : les buts suivent la chance que le moteur annonce (0,96 but par point de qualité annoncée), et le porteur ne tire pas sur de faibles occasions selon l'xG du moteur (20 % sous 0,05). C'est une cohérence interne, pas une comparaison au réel. La qualité annoncée (`ShotEvent.quality`, utilisée ici à la place de `Action.value`, qui mêle le coût d'un tir manqué) est calculée avec les mêmes lois que la résolution du tir : le rapport de 0,96 est attendu par construction. Une troisième piste reste ouverte : **(c) un modèle de chance de but trop généreux**. Au `54`, la conversion par distance est de 15,4 % à 11-18 m, 10,6 % à 18-25 m et 4,3 % à 25 m et plus. L'expert les situe à environ 1,5 à 2 fois les ordres de grandeur réels (environ 9-12 %, 4-6 %, 2-3 %), repères encore à sourcer. La faible part de tirs sous 0,05 d'xG (20 %, contre 40 % ou plus d'ordinaire selon l'expert, à sourcer) peut venir de (a) comme de (c).

La piste (a) est retenue sous une forme précise. Les défenseurs sont bien placés : un défenseur est dans le couloir du but dans 78 % des conduites près du but, et 91 % dans la surface. Ils tentent presque autant de tacles dans la surface qu'aux abords. Pourtant, le porteur progresse vers le but près de la surface à 96 % de sa vitesse du milieu, et un épisode de conduite sur cinq près du but finit par un tir. **La défense de la surface ne freine pas le porteur plus que celle du milieu.** Ce relevé ne mesure pas directement l'effet d'un défenseur proche dans le couloir : la vitesse est comparée par zone, et le couloir, sans distance maximale, est « barré » à 79 % même au milieu. Le relevé ne mesure pas non plus la déviation du porteur. Le tacle, lui, réussit dans 22 % des cas partout, sans être plus efficace près du but.

Ce relevé ne dit pas comment le moteur traite un défenseur placé devant le porteur. Deux mécanismes sont à examiner dans le code avant tout réglage :
- le **point libre de la conduite** (`decision.free_point`) : le porteur cherche un point qu'il atteint avant tout adversaire, jusqu'à 10 m, et choisit sa direction. Un défenseur dans le couloir peut être contourné en diagonale sans coût ;
- le **comportement du défenseur** face au porteur : temporiser (reculer en restant entre le porteur et le but) contre attaquer le ballon, et sa réussite au tacle (22 %, à comparer à un repère réel à sourcer).

**Ticket suivant proposé (`56`, analyse de code puis proposition de correction)** : d'abord, avant tout réglage de la défense (réserve A1 du `55`), comparer la conversion et l'xG neutre par distance et par angle à un repère réel sourcé, pour départager (a) et (c). Ensuite, mesurer la vitesse de progression selon qu'un défenseur barre le couloir à moins d'une distance à proposer au propriétaire, par exemple 5 m (réserve A2). Puis lire comment `free_point`, la défense individuelle (`defense.py`) et le tacle traitent un défenseur placé dans le couloir du but. Relever la direction prise par le porteur quand un défenseur barre le couloir (contournement, angle, mètres gagnés). Proposer au propriétaire une correction chiffrée : défenseur qui temporise et freine, ou coût de contournement pour le porteur, mesurée ensuite sur 100 matchs (buts, tirs, part hors de la surface). Ne pas ramener les buts entre 2 et 3,5 par match en réglant la seule défense si le modèle de chance reste au-dessus du réel à distance égale : le total serait juste pour une mauvaise raison. Le `52b` reste suspendu.

## Durée

Estimée 2 h 40 ; réelle environ 1 h 35 (−41 %). Cause de l'écart : le relevé du `54` (branchements, lignes des conduites, intervalles) a été réutilisé tel quel, et l'enveloppe du tacle n'a demandé qu'un remplacement de nom dans `match`. Le développement a pris 45 min au lieu de 1 h 15, l'analyse 10 min au lieu de 25. Temps machine, non compté : relevé de 100 matchs (21,4 min), analyse (environ 3 min), suite complète.

## Comments

- **03/12/2026, passage 1.** Expert : APPROVED_WITH_RESERVATIONS. A1 : piste (b) écartée par une cohérence interne (qualité annoncée et résolution du tir suivent les mêmes lois) ; piste (c), chance de but trop généreuse, ouverte et à comparer au réel au `56`. A2 : freinage par un défenseur proche dans le couloir non mesuré directement. A3 et A4 facultatifs : couloir sans distance maximale ; libellés « par seconde de conduite » et `Action.value`. QC : VALIDÉ (réserves mineures de libellé). Réserves A1 et A2 acceptées par le propriétaire : « J'accepte ». Conclusion et ticket `56` reformulés en conséquence. Clôture : VALIDÉ.
