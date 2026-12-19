# L182: Diagnostic de la couverture du presseur dans le pressing haut, sans prélever un marqueur

**Status:** livré (19/12/2026), validé expert + QC ; verdict « négatif », lecture « effectif saturé » démentie, D-36 reste ouverte et requalifiée (décision du propriétaire du 19/12/2026, DEC-161). Ancien statut : à faire ; phase 2 (défense), **avant `L175`** sur décision écrite du propriétaire du 19/12/2026 (« C : diagnostic dédié », statut de D-36 après le retrait du couvreur du `L173`, DEC-158) : dérogation à la règle 2 du `L136` (ticket ajouté devant un lot de sa phase) et à DEC-108 point 1 (ticket créé à la clôture d'un ticket sans correction), valables pour ce seul ticket (règle 3) ; **lie `L175`**, enchaîné avec lui avant tout autre lot de la phase 2 (décision du propriétaire du 19/12/2026, DEC-159) ; mesure seule (aucun fichier de `v2engine/`). Créé à la clôture du `L173`.

**Origine :** D-36 (`docs/DETTES.md`) ; `L172` (DEC-151) ; `L173` (DEC-156, DEC-157) : un rôle de couvreur attribué avant les suiveurs, pendant le pressing d'équipe en moitié adverse, porte la couverture de 41,0 à 62,7 % mais retire un marqueur à chaque fois (receveurs proches marqués − 8,7 % et − 9,2 %, réussite des passes vers eux dans la bande) ; retiré par le propriétaire. Quatre essais sur D-36 retirés (`L08c`, `L170`, `L08d`, `L173`) : un rôle ajouté au pressing haut se prend sur un autre, à effectif fixe.

**Question actionnable :** pendant un pressing d'équipe en moitié adverse, quand le presseur n'est pas couvert, existe-t-il un coéquipier qui pourrait couvrir **sans** quitter un receveur proche qu'il marque, et lequel (sans rôle, dans le bloc, indiscipliné, suiveur d'un receveur hors d'atteinte) ? Autrement dit : la couverture manque-t-elle par **manque de joueurs disponibles** (effectif engagé sur les receveurs) ou par **joueurs disponibles mal placés** (bloc trop bas ou trop loin du point de couverture) ?

**Mesure (sonde existante, `l173_sonde_couvreur.py`, à étendre ; moteur `236986c`, graines 0 à 99, PC, 18 processus, environ 12 min) :** à chaque échantillon pressé non couvert, en moitié adverse pendant le pressing : pour chaque défenseur de champ autre que le presseur, son rôle (catégories du `L172`), son temps d'arrivée au point de couverture (`defense.arrival_time_s`, 6 m derrière le porteur), et s'il marque un receveur à `FOLLOW_M` ou moins ; part des échantillons où un joueur **sans marquage d'un receveur proche** arrive au point en moins de 1,5 s (durée indicative d'une passe courte, à confirmer au lancement), et sa catégorie.

**Hypothèse écrite avant le lancement (DEC-108 point 3) :** la couverture manque surtout parce que les joueurs disponibles (bloc, suiveurs de receveurs hors d'atteinte) sont trop loin du point de couverture, pas parce que tout l'effectif est pris sur des receveurs proches.

**Règle de décision (déclarée avant la série) :**
- **positif, joueurs disponibles mais mal placés** (un joueur sans marquage d'un receveur proche arrive à temps dans au moins la moitié des échantillons non couverts) : la couverture peut naître d'une répartition de l'engagement : `L175` porte D-36, avec la couverture en « garde dure : ne baisse pas » (intervalle à 95 % de l'écart apparié pas entièrement sous 0, même lecture que le PPDA ; jamais un objectif) (option A du 19/12/2026, DEC-159) ; si les disponibles sont surtout des suiveurs de receveurs hors d'atteinte, `L175` le lit dans son contrat ;
- **négatif, effectif saturé** (moins d'un quart des échantillons non couverts ont un disponible à temps) : la couverture ne peut naître qu'en prenant sur un autre rôle, ce que le propriétaire a refusé au `L173` : D-36 devient une dette acceptée, avec D-34 et D-38 ; `L175` continue avec la couverture en garde « ne baisse pas » (son ticket relu avant le code pour l'inscrire) ; D-35 reste portée par `L175` (durée des épisodes en témoin, décision à la porte 2) (décision du propriétaire du 19/12/2026, DEC-159, qui remplace l'option B du même jour) ;
- **ambigu** (entre un quart et la moitié) : regroupé avec le palier d'entrée de `L175` (même sonde, base de `L175`), sans ticket de plus.
Les seuils d'un quart et de la moitié sont des critères de lecture déclarés, pas des constantes du moteur.

**Classification :** mesure seule (diagnostic). **Critère d'arrêt :** règle de décision appliquée et D-36 statuée ou rattachée.

**Blocked by :** `L173` (clos). **Bloque :** `L175` (D-36 portée ou non) ; porte 2 (`L54`).

## Lancement (19/12/2026, déclaré avant la série de 100 matchs)

Définitions fixées sur l'avis de Fred, **niveau 1** (19/12/2026, DEC-160), appliqué sans solliciter le propriétaire. Elles remplacent le seuil fixe « 1,5 s, à confirmer au lancement », qui n'avait pas d'origine ; la règle 25 / 50 % et l'hypothèse ne changent pas.

- **Base :** moteur `236986c` (dernier commit touchant `v2engine/`, inchangé sur `main` `cf3618a`), graines 0 à 99, PC, 18 processus. Sonde `.scratch/v2-realisme/mesures/l182_sonde_disponibles.py` (étend `l173_sonde_couvreur.py`), lecture seule ; neutralité : empreintes identiques à `L173-sonde2-avant-100.json`.
- **Unité :** l'échantillon pressé **non couvert** (échantillon au premier pas de chaque seconde, presseur = défenseur de champ le plus proche à moins de `PRESS_RADIUS_M`, couvert = un autre défenseur dans l'ellipse `in_cover_zone`, comme au `L172`), porteur dans la moitié adverse, pressing d'équipe actif. On lit la part des échantillons avec **au moins un disponible à temps** (intervalle à 95 % par grappes, match).
- **Point de couverture P :** `_goal_side(porteur, but, COVER_DEPTH_M)`, 6 m côté but (`defense.py:683`), calculé aussi en moitié adverse, où le moteur ne le calcule pas.
- **À temps (ligne principale) :** `arrival_time_s(d, P) + reaction_delay_s(d) <= arrival_time_s(porteur, P)`. C'est la règle de comblement d'un trou du moteur (`defense.py:914` à `924`, `deadline = arrival_time_s(attacker, place)`). L'échéance ignore le presseur et la conduite de balle : c'est une échéance basse, donc une lecture stricte.
- **Disponible (définition effective, celle de la règle) :** défenseur de champ autre que le presseur, sans `MARQUAGE` d'un adversaire de champ à `FOLLOW_M` ou moins du porteur ; les suiveurs d'un receveur hors d'atteinte sont comptés disponibles (hypothèse écrite, ligne 11). Le presseur désigné et la zone de surface sont exclus (rôles tenus) et comptés à part. **Définition stricte**, rapportée à côté : suiveurs hors d'atteinte exclus ; c'est la part que `L175` lit dans son contrat.
- **Lignes de sensibilité**, sans effet sur le verdict : sans délai de réaction ; arrivée au premier point de l'ellipse sur la droite qui mène à P ; vol de la passe vers le receveur proche le plus proche (`pass_travel_s`) ; seuils fixes 1,0, 1,5 et 2,0 s (sans délai, comme le seuil écrit à la création). Une ligne qui tombe dans une autre classe de la règle est écrite « verdict sensible à la définition », sans second verdict.
- **Rapporté aussi :** catégorie du disponible à temps le plus rapide ; par catégorie, nombre par échantillon, part qui marque un receveur proche, part à temps ; quartiles de l'échéance.
- **Contrôle de la sonde (2 matchs, PC) :** deux exécutions, JSON identiques ; empreintes identiques à la référence du `L173` (2 sur 2).

## Résultats (19/12/2026, 100 matchs, PC, 18 processus, 12,2 min)

Fichiers : `.scratch/v2-realisme/mesures/L182-sonde-100.json` et `.log`. Sonde neutre : empreintes identiques à `L173-sonde2-avant-100.json`, 100 sur 100. Moitié adverse, pressing d'équipe : 66 697 échantillons pressés, couverts 41,0 % (comme au `L173`), 39 319 non couverts. Échéance T (porteur en P) : quartiles 1,17 / 1,26 / 1,39 s.

| Ligne de lecture | Définition effective | Définition stricte |
|---|---|---|
| **principale** (arrivée + délai de réaction ≤ T) | **1,1 % [1,0 ; 1,3]** | 0,2 % [0,2 ; 0,3] |
| sans délai de réaction | 15,9 % [15,4 ; 16,3] | 5,6 % |
| ellipse (premier point sur la droite vers P) | 25,8 % [25,0 ; 26,6] | 9,5 % |
| vol de la passe vers le receveur proche | 0,2 % | 0,2 % |
| seuil fixe 1,0 s | 4,3 % | 1,2 % |
| seuil fixe 1,5 s (écrit à la création) | 28,7 % [28,1 ; 29,3] | 12,2 % |
| seuil fixe 2,0 s | 66,0 % [65,2 ; 66,8] | 38,3 % |
| aucun disponible, à tout temps | **0,0 %** | 0,0 % |

- Défenseurs d'un échantillon non couvert (moyenne) : bloc 6,45 (aucun ne marque un receveur proche, 0,0 % à temps), suiveurs d'un receveur hors d'atteinte 1,25 (0,7 % à temps), suiveurs d'un receveur atteignable 0,89, attitré 0,23, presseur désigné 0,11, indiscipliné 0,06.
- Disponible du bloc le plus rapide, temps vers P + délai de réaction : quartiles 2,40 / 2,81 / 3,25 s, retard sur l'échéance T 1,12 / 1,53 / 1,97 s, soit environ 1,5 s en médiane (sans délai de réaction : 0,57 / 0,97 / 1,40 s ; délai de réaction médian des défenseurs relevés 0,53 s). Ces quartiles sont dans `L182-sonde-100-analyse.log` (analyse rejouée sur le même JSON, `--analyse`, réserve A2 de l'expert). Retard des suiveurs hors d'atteinte sur T : 0,99 / 1,50 / 2,08 s.
- Disponible à temps le plus rapide (440 échantillons, ligne principale) : suiveur hors d'atteinte 80,5 %, bloc 13,4 %, indiscipliné 4,8 %, attitré 1,4 %. Rôles exclus seuls à temps : presseur désigné 0,2 %, zone de surface 0,0 %.

**Règle appliquée (ligne principale, définition effective) : négatif** (1,1 % < 25 %). **Verdict sensible à la définition** : seuils fixes 1,5 s et ellipse en classe « ambigu », seuil fixe 2,0 s en classe « positif », et en définition stricte le seuil fixe 2,0 s en classe « ambigu » (sans second verdict, section « Lancement »). Les logs impriment le libellé déclaré de la branche négative (« effectif saturé, D-36 dette acceptée ») : libellé démenti, voir ci-dessous et DEC-161. La lecture écrite de la branche négative (« effectif saturé : la couverture ne peut naître qu'en prenant sur un autre rôle ») est **démentie** : il y a toujours un disponible (6,45 joueurs du bloc libres), mais trop loin. **L'hypothèse écrite est confirmée** : la couverture manque parce que les disponibles sont trop loin du point de couverture (la direction, profondeur ou largeur, n'est pas mesurée : réserve A1), pas parce que l'effectif est pris sur les receveurs proches.

**Décision (Fred niveau 3, puis propriétaire, 19/12/2026, DEC-161)** : la condition de DEC-159 (« si `L182` ne trouve aucun joueur disponible ») n'étant pas remplie, la question est remontée au propriétaire (option 1, recommandée par Fred) : « L182 : 1. D-36 reste ouverte, reformulée « le bloc ne monte pas assez derrière le pressing », rendez-vous à la porte 2 (L54) ; correctif de phase 2 créé à la reprise, tiré de la vitesse et de l'anticipation, jamais d'une distance fixe. D-36 a un porteur nommé dans DETTES.md. L175 démarre immédiatement avec la garde « la couverture ne baisse pas ». Le critère « joueur libre à temps » de L182 reste une mesure, pas une règle. » D-36 (`docs/DETTES.md`) : porteur nommé, lot de phase 2 « bloc trop loin derrière le pressing d'équipe », qui commence, avant tout code, par décomposer le retard du disponible du bloc le plus rapide en profondeur et en largeur (sonde du `L182` étendue aux positions, part en profondeur avec son intervalle par grappes au contrat) et choisit son levier sur ce résultat, créé à la reprise (DEC-108). Aucun ticket créé.

**Décisions de Fred :** niveau 1, définitions de lecture (DEC-160), appliquées sans solliciter le propriétaire ; niveau 3, statut de D-36 (DEC-161), soumis au propriétaire.

**Critère d'arrêt atteint :** règle appliquée, D-36 statuée (ouverte, requalifiée, porteur nommé).

**Tests :** suite PC (19/12/2026, en parallèle, 18 processus, 5 min 56) : 4 536 passés, 5 ignorés (tests NLG), comme au `L173`. Aucun fichier de `v2engine/` dans le diff.

**Temps réel :** environ 1 h 25 (contrat et Fred 25 min, sonde 25 min, lecture et seconde question à Fred 20 min, documentation 15 min), contre 1 h 30 estimées : dans la marge. Machine : sonde 12,2 min (annoncé environ 12), contrôle 3 min, suite de tests.

## Estimation

1 h 30 de travail effectif (avis de Fred, 19/12/2026) : contrat 20 min, extension de la sonde 30 min, lecture et règle 20 min, clôture allégée 20 min. Confiance : moyenne. Machine à part : sonde de 100 matchs, environ 12 min.

## Comments

- 19/12/2026, Claude : créé à la clôture du `L173` sur décision du propriétaire (« C : diagnostic dédié », DEC-158) ; hypothèse et règle écrites à la création, à confirmer au lancement (durée de passe courte de 1,5 s).
- 19/12/2026, Claude (DEC-159, décision du propriétaire) : `L182` puis `L175` immédiatement ; issue « effectif saturé » réécrite (D-36 acceptée, `L175` continue avec la garde « ne baisse pas »).
- 19/12/2026, Claude : lancé ; définitions de lecture fixées par Fred au niveau 1 (DEC-160) ; série de 100 matchs ; verdict « négatif » avec lecture démentie ; D-36 ouverte et requalifiée sur décision du propriétaire (DEC-161) ; `L175` peut démarrer.
- 19/12/2026, clôture, passage 1 : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ. A1 (FOND, libellé « trop bas » au-delà de la mesure, direction du retard non mesurée) : soumise au propriétaire, réponse du 19/12/2026 « Reformuler et conditionner (Recommandé) » : D-36 reformulée « le bloc est trop loin derrière le pressing (profondeur ou largeur à établir) », lot porteur conditionné à la décomposition profondeur / largeur avant tout code (DEC-161). A2 (RÉDACTION, chiffres sans trace dans le log) : calcul ajouté à `analyse()`, analyse rejouée sur le même JSON dans `L182-sonde-100-analyse.log` ; deux chiffres corrigés (délai de réaction médian 0,53 s au lieu de 0,62 s, pris sur le contrôle de 2 matchs ; retard sans délai 0,97 s au lieu de 0,9 s). A3 (facultatif) : leçon ajoutée en section 9 de `docs/agents/revision-feuille-de-route.md`.
- 19/12/2026, clôture, passage 2 : expert APPROVED (aucune action obligatoire ; deux remarques facultatives reprises dans les Résultats : libellé démenti imprimé par les logs, ligne stricte 2,0 s) ; QC VALIDÉ ; clôture VALIDÉ.
