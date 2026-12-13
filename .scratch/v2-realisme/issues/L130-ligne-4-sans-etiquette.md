# L130: Ligne 4 de la porte A : la sonde ne lit plus l'étiquette « tenir sa place » (outillage, sans code moteur)

**Origine :** réserve A3 du `L128`, reformulée par le propriétaire le 12/12/2026 (`docs/agents/portes.md`, dette n° 12) ; constat du `L129` (point 1). Décision du propriétaire du 12/12/2026 : « Décision outillage ligne 4 : ticket séparé, pas dans L129 » ; « Court, à faire avant la porte D, en parallèle ou juste après L129 ».

**What to build :** outillage de mesure, **aucune modification de `v2engine/`**. La ligne 4 (cibles à 10 m/s ou plus, camp défense) compte les sauts de cible au-delà du déplacement légitime. `_legit` (`scripts/sonde_trace_sans_ballon.py:558`) prend le déplacement du joueur comme légitime quand l'action affichée est « tenir sa place », et celui de sa place sinon. L'action affichée vient de `holds_place`, qui lit la tolérance de Teamwork (2 à 9 m) : la métrique dépend donc de Teamwork, et ne mesure pas la même chose avant et après le `L128`. Corriger `_legit` pour qu'il se règle sur le rôle et la cible réelle (cible égale à la place, ou à la position du joueur), sans lire l'étiquette. Relire de même les autres filtres sur l'action dans les sondes (`sonde_figes`, `sonde_suivi_place`) et dire s'ils servent une porte.

**Blocked by :** — (peut se faire en parallèle du `L129`, sur un autre chantier de fichiers). **Bloque :** la porte D (`L124`), pour la ligne 4.

**Status:** livré (13/12/2026), validé expert + QC ; phase 0, ordre 3 (`L136`).

## Diagnostic (13/12/2026)

- Depuis le `L119` (`9256208`), la cible des deux étiquettes « tenir sa place » et « se replacer » est la même : la place du bloc (`Bloc.replacement`, `v2engine/bloc.py:876` ; `cerveau.py:508`, `:524`, `:582`), jamais la position du joueur ; `holds_place` (`bloc.py:384`) ne fait que choisir l'étiquette, selon la tolérance de Teamwork (99 -> 2 m, 11 -> 9 m).
- `_legit` prenait pourtant, sous l'étiquette « tenir sa place », le déplacement du joueur comme mouvement légitime, reste du point tenu (`L98`) retiré au `L119`. Effet : à comportement égal, un joueur à 5 m de sa place a sa cible jugée contre son propre déplacement avec Teamwork 11, contre la place due au ballon avec Teamwork 99. La ligne 4 dépend donc de Teamwork, et la part des pas mal jugés change dès que la tolérance ou la loi de retour change (`L128`).
- La sonde n'a pas changé depuis le `L119` : la sonde corrigée se rejoue telle quelle sur `d35176f` et `a8f0f34`.

## Correction (outillage)

`scripts/sonde_trace_sans_ballon.py`, `_legit` : le déplacement du joueur n'est légitime que si sa cible est réellement sa position lue (à `SAME_POINT_M` = 1e-6 m près, seuil numérique de l'outil) ; sinon le rôle décide, comme avant (rôle attribué ou couverture : l'adversaire visé ; rôle de place, `PLACE_ROLES` : la place due au ballon, `Bloc.reference`). L'étiquette « couvrir » reste lue : elle vient de `guard_place` (`attaque_surface.py`), qui ne lit pas Teamwork. Test : `tests/test_sonde_trace_sans_ballon.py::test_legitimate_motion_reads_the_role_and_the_target_not_teamwork` (même joueur, même place, même ballon, Teamwork 11 puis 99 : étiquettes différentes, même mouvement légitime, celui de la place) ; il échoue sur l'ancienne sonde (0,4 m de déplacement du joueur pris pour légitime avec Teamwork 11).
Autres intentions touchées par la condition (A2 de l'expert, facultatif) : celles qui visent vraiment la position du joueur (« se retourner », `cerveau.py:344` ; « attendre le ballon dans les pieds », `:532` ; joueur au sol après un glissé raté, `match.py:2022`, rôle attribué conservé). Ce dernier était jugé contre le déplacement de l'adversaire, ce qui gonflait ses sauts ; il l'est désormais contre son propre déplacement, plus juste.

## Autres filtres sur l'action dans les sondes

| Sonde | Filtre | Dépend de Teamwork ? | Sert une porte ? |
|---|---|---|---|
| `sonde_figes.py:60` (`RETURN_ACTIONS`) | « tenir sa place » **ou** « se replacer » | non : l'union des deux étiquettes ne dépend pas de la tolérance | ligne 5 de la porte A : non touchée |
| `sonde_suivi_place.py:134`, `:147`, `:168` | « se replacer » seul (montées en vitesse, allure de replacement) | oui | non : la ligne 6 lit le coulissement (`coulissement`), qui ne filtre pas sur l'action ; relevés d'information seulement, non corrigés ici |
| `sonde_bascules.py:47` (`EN_ROUTE`, A1 de l'expert, facultatif) | « se replacer » sans « tenir sa place » | oui | non : ni `porte.py` ni `portes.md` ne la citent |
| `sonde_trace_sans_ballon.py` (cause d'arrêt « tenir sa place », `:679`) | étiquette | oui | non : la ligne 3b lit la clé de rôle `possession|tenir sa place`, pas l'étiquette (`L129`) ; la cause d'arrêt est une ventilation d'information |

## Estimation

Annoncée au lancement (13/12/2026) : analyse 25 min, développement 15 min, tests 15 min, mesures et documentation 30 min, clôture allégée 40 min ; **total 2 h 05**, confiance moyenne (hypothèse : pas de surprise dans les relevés). Temps machine à part : trois relevés de 100 matchs (avant le `L128` `d35176f`, après le `L128` `a8f0f34`, `main` actuel pour la référence de la porte D, le `L133` ayant changé le moteur depuis), environ 28 min chacun, et la suite complète. L'ordre de grandeur de la fiche (25 min de machine) sous-estimait la durée d'un relevé (27,5 min au `L128`).

## Acceptance criteria

- **Classification** : local (outillage de mesure) ; aucun fichier de `v2engine/` dans le diff.
- **Critère d'arrêt** : la ligne 4 ne lit plus ni `holds_place` ni la tolérance ; test unitaire qui le fixe (même relevé pour Teamwork 11 et 99 à comportement égal).
- [x] Ligne 4 rejouée avec la sonde corrigée, avant (`d35176f`) et après le `L128`, PC, graines 0 à 99 ; écart rapporté, nouvelle référence de la porte D écrite dans `portes.md`

## Résultats (13/12/2026, PC, 100 matchs, graines 0 à 99)

Ligne 4 (cibles à 10 m/s ou plus, camp défense, par minute sans ballon), même calcul que `scripts.porte` ; comparaison `mesures/L130-ligne4.py`, sortie `mesures/L130-ligne4.log`.

| Comparaison | Référence | Candidat | Écart (IC95) | p |
|---|---|---|---|---|
| Ancienne sonde, `L128` (`d35176f` -> `a8f0f34`), relevés du `L128` | 23,63 | 24,12 | + 2,1 % (+ 1,2 à + 3,0 %) | < 0,001 |
| **Sonde corrigée, `L128`** (`d35176f` -> `a8f0f34`) | 22,79 | 23,11 | **+ 1,4 %** (+ 0,5 à + 2,3 %) | 0,003 |
| Sonde corrigée, `d35176f` -> `main` (`1ba1979`) | 22,79 | 23,15 | + 1,6 % (+ 0,7 à + 2,5 %) | 0,001 |
| Sonde corrigée, `a8f0f34` -> `main` (`L133` compris) | 23,11 | 23,15 | + 0,2 % (− 0,5 à + 1,0 %) | 0,59 |
| Même moteur `d35176f`, ancienne -> corrigée | 23,63 | 22,79 | − 3,6 % | < 0,001 |
| Même moteur `a8f0f34`, ancienne -> corrigée | 24,12 | 23,11 | − 4,2 % | < 0,001 |

- Lecture : l'ancienne sonde surestimait la ligne 4 (pas « tenir sa place » jugés contre le déplacement du joueur au lieu de celui de sa place), d'autant plus après le `L128` (biais 3,6 -> 4,2 %). Le `L128` reste une hausse réelle mais plus petite, + 1,4 % au lieu de + 2,1 %, dans la bande de ± 5 % : **verdict vert du `L128` confirmé**. Le `L133` ne change pas la ligne 4.
- **Nouvelle référence de la porte D** : `L130-main-trace-100.json` (moteur `main` `1ba1979`), 23,15 par minute ; écrite dans `docs/agents/portes.md`, dette n° 12 levée.
- Déterminisme : moteur inchangé ; les 100 matchs des relevés corrigés ont les mêmes empreintes que ceux de l'ancienne sonde sur le même moteur (100/100 sur `d35176f` et sur `a8f0f34`) ; test `test_trace_probe_leaves_the_engine_unchanged` vert.
- Suite complète, PC (13/12/2026, en parallèle, 4 min 58) : **4 465 passés, 5 ignorés** (tests NLG, venv absent), soit 4 464 + le nouveau test.
- Témoins buts, tirs, face-à-face : sans objet (phase 0, aucun code moteur).

## Comments

- 13/12/2026, clôture allégée (passage 1) : expert **APPROVED** (A1 facultatif : filtre `EN_ROUTE` de `sonde_bascules.py` absent de l'inventaire ; A2 facultatif : joueur au sol après un glissé raté, jugé désormais contre son propre déplacement ; les deux ajoutés à la fiche) ; QC **VALIDÉ** ; clôture journalisée VALIDÉ (empreinte `e0ad475e`). Aucune réserve.
- Durée : estimée 2 h 05, réelle environ 1 h 35 de travail effectif (− 24 %), dont clôture 25 min ; temps machine à part, environ 1 h 30 (trois relevés de 100 matchs, 27 à 33 min chacun, et la suite complète, 5 min).
