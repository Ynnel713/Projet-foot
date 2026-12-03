# 54: Diagnostic de la conduite près de la surface adverse

**Chantier :** `v2-realisme` (demande du propriétaire du 03/12/2026 : « Lance-le » ; suite du `53`, réserve A3). **Priorité :** P2. **Catégorie :** mesure (outil de relevé, moteur inchangé).

**Constat (`53`, `52b`) :**
- En moyenne, la valeur des conduites est juste. Les conduites de forte valeur annoncée (Q5, surtout près du but) rapportent 1,35 fois l'annoncé (0,0901 contre 0,0666 à 3 s). À l'inverse, celles de Q1 à Q4 sont surestimées de 16 à 27 %, alors que les passes au sol de même rang sont justes.
- Les buts sont trop nombreux : 5,46 par match (repère 2 à 3,5). Tirs : 15,8 par équipe (repère 8 à 15). Conversion : 17 % des tirs. xG neutre moyen par tir : 0,158 (repère environ 0,10 à 0,11). Les tirs sont donc à la fois trop nombreux et de trop bonne qualité ; la finition, elle, est conforme à l'xG du moteur.
- Avec la structure S2 (`52b`), le porteur conduit plus souvent et les buts passent à 13,1 par match. Le lien entre Q5 et cet emballement n'est pas démontré (réserve A3 du `53`).

**Hypothèses à départager :**
1. **Conduites ajoutées sous S2** : elles se concentrent en Q5, près du but. Sinon, elles se répartissent sur Q1 à Q4, et c'est la surestimation de ces tranches qu'il faut corriger d'abord (A3).
2. **Conduite qui mène trop vite au tir** : après une conduite près du but, le tir arrive trop souvent dans les 3 s, et sur une occasion trop bonne.
3. **Porteur peu défendu près de la surface** : les défenseurs ferment ou taclent le porteur moins près de leur but qu'au milieu (distance du plus proche adversaire, dépossessions pendant la conduite).
4. **Tirs trop proches et trop libres** : trop peu de tirs hors de la surface, et trop de tirs sans défenseur proche.
5. **Part des buts** : une grande part des buts suit une conduite dans les 5 s avant le tir, ce qui relierait l'anomalie Q5 à l'excès de buts.

**What to build :** extension en lecture seule du relevé du `53` (`scripts/mesure_valeur_conduites.py`), sans changer le moteur :
1. **Réserve A1 du `53`** : sans point libre, prendre le danger au porteur (`danger(holder.position)`) et une distance annoncée nulle, comme le moteur.
2. **Répartition par tranche** : tranches de valeur annoncée des conduites fixées sur le moteur actuel, puis conduites par match dans chaque tranche, pour le moteur actuel et sous S2 (`52b-essai-S2.patch` appliqué dans un worktree séparé, jamais dans `main`). Conduites ajoutées = S2 − actuel, par tranche.
3. **Après une conduite**, par tranche et par zone de départ (30 derniers mètres, reste du terrain) : tir de l'équipe dans les 3 s, but dans les 5 s, qualité moyenne (xG neutre) du tir. Même mesure pour les passes au sol de même tranche, en comparaison.
4. **Défense du porteur pendant la conduite** : distance du plus proche adversaire au départ et à la fin de la conduite, part des conduites où le porteur est dépossédé, selon la zone (30 derniers mètres, milieu).
5. **Tirs** : répartition par distance au but (moins de 11 m, 11 à 18 m, 18 à 25 m, 25 m et plus), part hors de la surface, distance du plus proche défenseur au moment du tir, xG neutre moyen selon l'origine (dribble, passe, autre).
6. **Buts** : part des buts dont le tir suit une conduite de l'équipe dans les 5 s, et part qui suit une conduite de Q5.
7. **Conclusion chiffrée** : hypothèses retenues, ticket de correction proposé au propriétaire (sans réglage ici). Le `52b` reste suspendu.

**Attributs :** Dribbling, Pace (conduite), Tackling, Positioning, Marking (défense du porteur), Finishing, Long Shots (tir), lus, pas modifiés.

**Blocked by :** `53` (livré). **Bloque :** la correction de la conduite près de la surface ou de la surestimation de Q1 à Q4, puis la reprise du `52b`.

**Status:** livré (03/12/2026), validé expert + QC

## Seuils de mesure (validés par le propriétaire le 03/12/2026 : « Je valide »)

| Mesure | Seuil proposé |
|---|---|
| Tranches de valeur annoncée | 5 quantiles des conduites du moteur actuel ; mêmes bornes pour S2 |
| Conduites ajoutées concentrées en Q5 (hypothèse 1) | Q5 porte au moins 40 % des conduites ajoutées par match (20 % si elles étaient réparties au hasard) |
| Conduites ajoutées réparties | Q5 porte au plus 30 % des conduites ajoutées : la surestimation de Q1 à Q4 passe en premier ; entre 30 et 40 % : les deux |
| Conduite qui mène au tir (hypothèse 2) | après une conduite dans les 30 derniers mètres, tir dans les 3 s au moins 1,5 fois plus fréquent qu'après une passe au sol de même tranche, IC 95 % (par match) du rapport au-dessus de 1 |
| Porteur peu défendu (hypothèse 3) | dans les 30 derniers mètres, part des conduites dépossédées inférieure ou égale à celle du milieu, ou plus proche adversaire en fin de conduite plus loin qu'au milieu (IC 95 % excluant 0) |
| Tirs trop proches (hypothèse 4) | part des tirs hors de la surface sous 25 % (repère R1 : 31,7 %, Opta, Premier League 2024-25) |
| Tirs trop libres (hypothèse 4) | plus de 30 % des tirs sans défenseur à 2 m ou moins du tireur (seuil de travail, sans repère réel : à lire avec prudence) |
| Part des buts (hypothèse 5) | au moins 50 % des buts suivent une conduite de l'équipe dans les 5 s avant le tir |
| Échantillon | moteur actuel : 100 matchs de Ligue 1, graines d'audit, PC, `--processus 10` (mémoire) ; S2 : 50 matchs, mêmes graines, worktree séparé |
| Moteur inchangé | mêmes empreintes avec et sans relevé (test sur 8 min de jeu) ; `v2engine/` de `main` jamais modifié |

## Estimation

| Poste | Durée |
|---|---|
| Analyse (suivi après la conduite, tirs et défense dans la trace) | 25 min |
| Développement (A1, tranches, suite de la conduite, défense, tirs, buts, worktree S2) | 1 h 15 |
| Tests (A1 sur une scène construite, tir après conduite, défenseur le plus proche, moteur inchangé) | 25 min |
| Intégration et vérifications (deux relevés, rapport, ticket de correction) | 40 min |
| **Total (travail effectif)** | **2 h 45** |

Confiance : moyenne (le relevé sous S2 doit tourner dans un worktree séparé ; la défense du porteur se lit dans les positions des joueurs, à recouper avec les dépossessions). Découpage examiné (au-delà de 2 h) : non retenu. Les deux relevés partagent le même script, et la répartition sous S2 seule (A3) ne suffit pas à choisir la correction. Temps machine, non compté : relevé moteur actuel de 100 matchs (environ 25 min, PC, 10 processus), relevé S2 de 50 matchs (environ 15 à 20 min, plus de tirs), suite complète (environ 2 min).

## Acceptance criteria

- [x] Seuils de mesure validés par le propriétaire avant le code
- [x] Réserve A1 du `53` corrigée et testée (`test_announced_danger_without_free_point`)
- [x] Moteur inchangé (mêmes empreintes avec et sans relevé, test sur 8 min de jeu) ; `main` jamais modifié par l'essai S2 (worktree détaché, supprimé après le relevé)
- [x] Répartition par tranche des conduites, moteur actuel et S2, conduites ajoutées par tranche
- [x] Suite d'une conduite (tir, but, qualité), défense du porteur, tirs et buts relevés avec IC 95 % par match
- [x] Conclusion chiffrée par hypothèse et ticket de correction proposé
- [x] Suite complète passée, compte comparé à l'attendu : 3 949 passés, 5 ignorés (NLG), PC, 2 min 08 (3 943 + 6)

## Réalisation

- `scripts/mesure_conduite_surface.py` (nouveau) : reprend les branchements du relevé du `53` (`ValueProbe`) et ajoute un journal de chaque décision du porteur (instant, type, plus proche adversaire de champ, gardien exclu). Lignes compactes par match : conduites, passes au sol, tirs. Analyse hors match (`--analyse référence.json --essai essai.json`). Intervalles par rééchantillonnage des matchs (2 000 tirages, graine sha256 fixe) pour les rapports et les différences.
- `scripts/mesure_valeur_conduites.py` : réserve A1 du `53` corrigée (sans point libre : danger au porteur, distance nulle).
- Tests : `tests/test_mesure_conduite_surface.py` (5 tests : profondeur et distance au but, lignes d'une trace construite, tranches et conduites ajoutées, analyse sur deux matchs courts, moteur inchangé) ; `tests/test_mesure_valeur_conduites.py` (+1 test, A1).
- Relevés (PC, 10 processus, graines d'audit) : moteur actuel 100 matchs (20,7 min, `mesures/54-actuel.txt`) ; essai S2 50 matchs dans un worktree détaché avec `52b-essai-S2.patch` (8,9 min, `mesures/54-s2.txt`) ; comparaison `mesures/54-comparaison.txt`. Les JSON restent locaux.

## Résultats (PC)

**Tranches.** Bornes des conduites du moteur actuel : 0,0107 / 0,0145 / 0,0181 / 0,0241. Les conduites des 30 derniers mètres sont presque toutes en Q5 (15 594 sur 20 679) ou Q4 : Q5 est, en pratique, la conduite près du but.

**Hypothèse 1, conduites ajoutées sous S2 : retenue.** Buts 5,46 → 13,24 par match. Conduites par match (50 matchs appariés par graine) : 793 → 2 163 ; décisions du porteur dans les 30 derniers mètres : environ 361 → 1 132 par match.

| Tranche | Actuel | S2 | Ajoutées (IC 95 %) | Part des ajoutées |
|---|---|---|---|---|
| Q1 | 158,8 | 260,1 | 101,4 ± 13,5 | 7,4 % |
| Q2 | 159,3 | 280,7 | 121,4 ± 13,8 | 8,9 % |
| Q3 | 157,3 | 332,9 | 175,5 ± 13,2 | 12,8 % |
| Q4 | 159,4 | 410,7 | 251,3 ± 14,2 | 18,3 % |
| Q5 | 158,3 | 878,8 | 720,6 ± 61,8 | **52,6 %** |

Q5 porte 52,6 % des conduites ajoutées (IC 95 % par match : 50,1 à 55,2 % ; seuil 40 %). C'est une association : sous S2, le jeu passe environ trois fois plus de temps près du but, ce qui peut être la conséquence de l'emballement autant que sa cause. Q1 à Q4 en portent tout de même 47 % (Q4 seule 18 %) : la surestimation de ces tranches (`53`) reste à traiter, après.

**Hypothèse 2, la conduite mène trop vite au tir : retenue.** Dans les 30 derniers mètres (moteur actuel) :

| Après… | n | Tir dans les 3 s | But dans les 5 s | xG neutre du tir |
|---|---|---|---|---|
| Conduite | 20 679 | 20,3 % [19,3 ; 21,3] | 3,65 % [3,1 ; 4,2] | 0,138 |
| Passe au sol | 15 429 | 4,3 % [4,0 ; 4,6] | 1,33 % [1,1 ; 1,5] | 0,144 |

À tranche égale, une conduite donne 3,08 fois plus de tirs dans les 3 s qu'une passe au sol (IC 95 % par match : 2,81 à 3,41 ; seuil 1,5). En Q5 : 26,2 % contre 8,1 %. Au milieu (35 à 70 m), ni l'une ni l'autre ne mène au tir (0,0 %). Sous S2, le rapport tombe à 1,45 [1,31 ; 1,62], parce que les passes restantes sont celles des meilleures situations ; le taux de but après conduite près du but monte à 4,81 %. Intervalles entre crochets : IC 95 % par rééchantillonnage des matchs. Le taux est compté par décision : une conduite se redécide toutes les 0,5 s et le tireur tient presque toujours le ballon par une conduite, alors qu'une passe doit encore être reçue. Le rapport 3,08 est donc en partie structurel et n'a pas de repère réel ; ce qui est trop élevé face au réel, ce sont les tirs eux-mêmes (nombre et distance, hypothèse 4).

**Hypothèse 3, porteur peu défendu près de la surface : écartée.** Plus proche adversaire à la décision suivante : 1,53 m contre 1,59 m (−0,06 m [−0,10 ; −0,02]) : le porteur n'est pas moins serré près du but. Dépossession pendant la conduite : 9,6 % dans les 30 derniers mètres contre 7,9 % au milieu (+1,64 point [+0,99 ; +2,30]) ; ce taux compte comme perte un tir contré juste après la conduite (`Track.carry`). Sans les conduites suivies d'un tir dans les 3 s : 11,6 % contre 7,9 % (+3,68 points [+2,87 ; +4,47]). Le porteur est donc autant serré, et plus souvent dépossédé, près du but qu'au milieu. Cette mesure ne dit pas si les défenseurs sont placés entre lui et le but ; elle dit seulement qu'ils sont près de lui.

**Hypothèse 4, tirs trop proches : retenue ; tirs trop libres : écartée.**
- Tirs : 15,98 par équipe et par match. Hors de la surface : **23,0 %** [21,0 ; 24,9] (seuil 25 %, repère R1 31,7 %).
- Par distance au but : moins de 11 m 28,5 % (conversion 25,7 %) ; 11 à 18 m 50,8 % (15,4 %) ; 18 à 25 m 17,1 % (10,6 %) ; 25 m et plus 3,7 % (4,3 %).
- Défenseur le plus proche au tir (2 978 tirs sur 3 196 appariés à leur décision) : moyenne 1,60 m, médiane 1,19 m. Tirs sans défenseur à 2 m : 18,7 % [17,3 ; 20,2] (seuil 30 %).
- Sous S2 : 14,8 % [11,9 ; 17,7] hors de la surface, 37,6 % à moins de 11 m.

**Hypothèse 5, part des buts : retenue.** 546 buts sur tir : **55,9 %** [51,4 ; 60,2] suivent une conduite de l'équipe dans les 5 s (seuil 50 %), 51,8 % une conduite de Q5. La conduite du tireur lui-même compte, et aucun repère réel ne dit quel taux serait normal : c'est une association, pas la preuve d'un excès. Sous S2 : 78,2 % et 76,6 %. Origine des tirs (moteur actuel) : dribble 52,6 % (xG 0,145, conversion 15,3 %), passe ou centre 34,5 % (0,167 ; 18,0 %), autre 12,9 % (0,192 ; 22,0 %).

## Conclusion

Établi face au réel : les tirs sont trop nombreux (15,98 par équipe) et partent trop près du but (23,0 % [21,0 ; 24,9] hors de la surface, repère 31,7 % ; 28,5 % à moins de 11 m).

Associé, sans preuve de cause : dans les 30 derniers mètres, une décision de conduite précède un tir trois fois plus souvent qu'une passe de même valeur (en partie par construction) ; plus de la moitié des buts suivent une conduite ; sous S2, la moitié des conduites ajoutées sont près du but, où le jeu passe trois fois plus de temps, et les buts doublent.

Le porteur n'est ni moins serré ni moins dépossédé près du but qu'au milieu : la faute n'est pas un défenseur absent. Les tirs ne sont pas non plus trop libres. Le porteur parvient à se rapprocher du but avec un défenseur à 1,5 m, puis tire de près. Le relevé ne départage pas encore deux causes :
- (a) **les défenseurs proches ne barrent pas le chemin du but** : ils sont à côté ou derrière le porteur plutôt qu'entre lui et le but ; ou leur tacle et leur contre échouent trop souvent ;
- (b) **la grille de danger ou la décision de tirer** pousse le porteur à conduire puis tirer plutôt qu'à jouer : les conduites Q5 rapportent 1,35 fois l'annoncé (`53`).

La surestimation de Q1 à Q4 (`53`) ne porte que 47 % des conduites ajoutées, sans effet direct sur le tir (0,0 % de tir après une conduite au milieu). Elle reste à traiter avant la reprise du `52b`, mais après la conduite près du but.

**Ticket suivant proposé (`55`, diagnostic court avant correction)** : pour les conduites des 30 derniers mètres, mesurer la progression vers le but pendant la conduite, la place des défenseurs (entre le porteur et le but ou non), les tacles tentés et réussis, les tirs contrés, et comparer la valeur annoncée Q5 au danger réalisé. Compter par épisode de conduite ou par tir (le tireur a-t-il conduit, sur quelle distance, avant de tirer), avec un repère réel si possible ; exclure de la dépossession les conduites terminées par un tir ; xG par origine en signalant les tirs contrés (sans xG) ; part de Q5 à temps égal près du but sous S2. Le but est de choisir entre la défense de la surface (a) et la valeur du tir (b). Le `52b` reste suspendu.

## Durée

Estimée 2 h 45 ; réelle environ 2 h 15 (−18 %), dont 25 min de corrections après la première revue (chiffre faux, intervalles, dépossession sans les tirs, conclusions en associations). Le relevé du `53` (branchements, piste du ballon, conduite) a été réutilisé tel quel ; le worktree S2 n'a demandé qu'une copie du script. Temps machine, non compté : 20,7 min (moteur actuel), 8,9 min (S2), analyse avec intervalles (3,3 min), suites complètes.

## Comments

- **03/12/2026, passage 1.** Expert : APPROVED_WITH_RESERVATIONS (A1 dépossession gonflée par les tirs contrés ; A2 conclusions des hypothèses 1, 2 et 5 présentées comme causales ; A3 chiffre faux « 799 → 1 463 » ; A4 facultatif : jointure par nom, xG sans les tirs contrés). QC : REFUSÉ (chiffre faux ; IC 95 % par match manquants sur les taux qui portent un verdict). Corrigé : chiffre (793 → 2 163), intervalles par rééchantillonnage des matchs sur les taux de tir et de but, la part hors de la surface, les tirs libres, la part des buts et la part de Q5 ; dépossession sans les conduites suivies d'un tir ; conclusions reformulées en associations ; consignes reportées au `55`.
- **03/12/2026, passage 2.** Expert : APPROVED (facultatif : l'écart de dépossession sans les tirs, +3,68 points, est gonflé par la sélection, l'écart non biaisé est d'environ +1,3 point, à mesurer au `55` en retirant du numérateur les seuls tirs contrés ; `54-actuel.txt` sans les intervalles ajoutés, `54-comparaison.txt` fait référence). QC : VALIDÉ (refus du passage 1 levé). Clôture : VALIDÉ.
- **03/12/2026, passage 3.** Empreinte du passage 2 calculée par erreur sur le suivi documentaire (ticket, plan, mesures), modifié ensuite par le passage du ticket en « livré » : verrou bloqué. Empreinte refaite sur les quatre fichiers de code, inchangés. Expert : APPROVED (mêmes points facultatifs). QC : VALIDÉ (passage 2). Clôture : VALIDÉ.
