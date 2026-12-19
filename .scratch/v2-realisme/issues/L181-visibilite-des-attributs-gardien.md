# L181: Visibilité des attributs, famille gardien : sigmoïde sur le percentile (conditionnel)

**Status:** retiré (19/12/2026), sans avoir démarré : `L177` ne classe aucun attribut « courbe plate » (toutes les familles en « transformation inadéquate ») ; décision du propriétaire du 19/12/2026 (« A : clore, retirer L178-L181 (Recommandé) »), DEC-152. Ancien statut : à faire, **conditionnel** (19/12/2026) : ne démarre que si le diagnostic `L177` (SCURVE-01-DIAG) classe au moins un attribut de la famille gardien « courbe plate » ; retiré sans ligne orpheline si aucun ne l'est (cause « visible », « branchement faible » ou « mauvais sens » : pas de sigmoïde) ; phase 2 (défense), avant `L175` et avant la porte 2 (`L54`), avant `L124` dans tous les cas ; créé par l'audit de la feuille de route du 19/12/2026, lot 6 (visibilité des attributs), sur décision écrite du propriétaire du 19/12/2026 (« Créer 4 lots conditionnels par famille […] Tous conditionnels au verdict de SCURVE-01-DIAG (retirés sans orpheline si le diagnostic montre que la courbe n'est pas la cause) […] avant L175 […] avant L124 dans tous les cas » ; « Recommandation : les ranger en phase 2 pour qu'ils soient dans L54 et avant L175 ») : dérogation à DEC-108 points 1 et 2 (quatre lots conditionnels portés par un même diagnostic, au lieu de deux au plus) et rang avant `L175` plutôt qu'à la fin de la phase (règle 2), par la règle 3 du `L136`, valables pour les seuls `L178` à `L181` (DEC-150). Lots frères : `L178`, `L179`, `L180`.

**Origine :** DEC-150 (visibilité des attributs) ; dettes D-25 à D-28 (`docs/DETTES.md`) ; `L177`.

**Attributs de la famille :** Reflexes, Handling, One on Ones, Rushing Out (Tendency), Kicking, Throwing, Eccentricity, et l'usage gardien d'Agility et de Positioning (lus par la transformation de leur famille, pas une seconde fois). Périmètre réel : les seuls attributs que `L177` classe « courbe plate ».

**What to build (si activé) :**
1. **Transformation d'entrée par attribut** : sigmoïde sur le **percentile** de l'attribut dans la base (table de `L177`, tirée de `DIST-01`, **figée et versionnée** dans le dépôt, jamais recalculée sur la base vivante : ajouter des joueurs ne change pas les matchs), pas sur la note brute ; appliquée **une seule fois**, à l'entrée, là où la note est lue pour le jeu ; monotone. Le premier des quatre lots à démarrer crée la transformation commune (une couche) ; les suivants y ajoutent leurs attributs, sans seconde transformation.
2. **Centre `c` et `k` résolus par la cible observable** de `L177` (écart 65 → 80), sous la garde du haut, sur la ligne de faisabilité de `L177` ; `c`, `k` et la forme sont des constantes produit, **proposées au propriétaire avant d'être codées** ; rang calculé sur tous les joueurs de champ (gardiens seuls pour les attributs de gardien), jamais par poste.
3. **Retrait des courbes locales existantes** de ces attributs (saturations, plateaux, paliers sur la note) : la transformation d'entrée les remplace ; aucune courbe locale ne reste en plus (pas de double comptage, `docs/CARTE_ATTRIBUTS_V2.md`). Rangé en phase 2 et non en phase 3 (gardien) sur la demande du propriétaire du 19/12/2026 : les quatre lots se mesurent ensemble avant la base du pressing ; les lots de la phase 3 (`L101`, `L100a1`, `L100b`, `L100c`, `L56`) et la porte 3 (`L106`) se jouent ensuite sur la carte transformée.
4. **Une couche par attribut** au registre (`docs/REGISTRE_COUCHES_V2.md`, test `tests/test_registre_couches_v2.py`).
5. **Test automatique « 65 contre 80 »** ajouté à la suite (pour chaque attribut transformé, sur la grandeur élémentaire, déterministe, sans IC : l'écart 65 → 80 va dans le bon sens et atteint la cible ; **garde du haut** : écart 80 → 95 transformé ≥ r × écart actuel, r = 0,95, réserve A2 acceptée le 19/12/2026) ; test « attribut 99 contre 11 » (`L138`) inchangé et vert.
6. **Mesure avant/après**, au moins 100 matchs appariés, nombre fixé par le calcul de puissance de `L177` (PC, 18 processus), `bench_series --comparer` avec `--criteres` déclarés avant la série.

**Critères (binding) :** cibles observables de `L177` atteintes pour chaque attribut transformé (écart 65 → 80 : écart estimé ≥ cible et borne basse de l'IC 95 % > 0 dans le bon sens, dénominateur déclaré avant la série ; réserve A3 acceptée le 19/12/2026) ; garde du haut tenue (écart 80 → 95 ≥ 0,95 × écart actuel) ; aucun attribut transformé ne change de sens ; 99 contre 11 vert ; registre des couches à jour.

**Test de légitimité au contrat, avant le code** (`docs/AUTHORED_RULES.md`, section 2 ; DEC-113, DEC-148) : le centre `c`, `k`, la forme de la courbe et le rapport de garde `r` sont classés (type attendu : `loi`, paramètre de loi), avec ablation (l'écart 65 → 80 sans la transformation) et contradiction (l'effet à l'extrême inchangé, 99 contre 11) ; une constante de réglage sans attribut ni repère réel fait refuser le lot (DEC-113) ; toute constante retenue est inscrite au registre `CON-01` (`docs/REGISTRE_CONSTANTES.md`).

**Interdits :** aucun buff, aucun seuil, aucune exception par poste ; aucune constante sans attribut ; pas de transformation sur la note brute ; pas de seconde transformation dans un autre lot de famille.

**Témoins (règle 4 du `L136`, jamais critères avant `L80`) :** buts, tirs et face-à-face ; métriques de la porte 1 (`L142` : compacité, alignement, coulissement, pressing suivi) relues avant/après, décalage documenté. Les portes 2 à 4 (`L54`, `L106`, `L144`) ne sont pas encore jouées : elles se jouent sur la carte transformée, aucune n'est rouverte.

**Classification :** systémique (cause : la loi attribut → effet, lue par tous les comportements de la famille). Attend la porte 2 (`L54`) pour fusionner dans `main`. **Critère d'arrêt :** critères atteints, gardes et témoins relevés ; sinon retrait de la transformation pour l'attribut fautif, dette nommée, retour au propriétaire.

**Blocked by :** `L177` (verdict « courbe plate » sur la famille), `L142` (porte 1). **Bloque :** `L175` (la base du pressing se mesure sur la carte transformée), porte 2 (`L54`), `L124` (tous les lots ouverts du moteur avant la calibration).

## Estimation

**Conditionnelle :** 4 h de travail effectif (demande du propriétaire) : transformation ou ajout à la transformation commune 1 h 15 ; retrait des courbes locales et registre 1 h ; test 65 contre 80 45 min ; série et lecture 30 min ; clôture 30 min. Confiance : faible (périmètre fixé par `L177`). Hypothèse : la transformation commune existe déjà si un lot frère est passé avant ; sinon + 30 min pour la créer. Machine à part : au moins 100 matchs avant et 100 après (selon la puissance de `L177`), environ 20 min pour 100.

## Comments

- 19/12/2026, Claude : créé par l'audit de la feuille de route, lot 6 (DEC-150). Dettes rattachées : D-25 à D-28. Attributs de la famille non mesurés à ATT-01 (D-25) : Rushing Out, Kicking, Throwing, Eccentricity ; leur cause n'est connue qu'après `L177`.
- 19/12/2026, Claude : retiré (DEC-152) ; aucun attribut de la famille classé « courbe plate » par `L177` ; dettes D-25 à D-28 rendues à la porte 1 (`L142`, point 6).
