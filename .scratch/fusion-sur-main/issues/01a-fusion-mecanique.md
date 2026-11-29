# 01a: Fusion git mécanique : code de la base, documents réunis, numéros uniques

**Découpé le 29/11/2026** (décision du propriétaire : « 01a puis 01b ») : la feuille de route a aussi été écrite deux fois après le 22/11 (6 lots « éléments du propriétaire » sur la branche le 24/11, 7 « audits de la roadmap V2 » sur `main` le 26/11), avec des numéros de tickets en double ; 01a fait la fusion sans jugement sur le fond, 01b réconcilie les sujets.

**What to build:** fusionner `claude/festive-bohr-1khrhb` dans `claude/fusion-sur-main` par `git merge`, avec le code de la base (`v2engine/`, `tests/`, `api/`, `ui/`, `scripts/` : version de `main`, octet pour octet) et les documents réunis :
- tickets et mesures ajoutés par la branche : gardés ;
- tickets modifiés des deux côtés : réunis à la main ;
- versions de la branche des tickets `v2-hauteur-ballon` 02a1 à 03b et `v2-ecran-match/22` (modèle abandonné) : archivées sous `.scratch/abandons/hauteur-ballon-branche/` avec leurs mesures, et une ligne au README des abandons ;
- tickets livrés seulement sur la branche (liste dans `spec.md`) : statut gardé, avec une mention « code à reporter sur la base : `fusion-sur-main/0N` » ;
- numéros de tickets en double (créés des deux côtés après le 22/11) : `main` garde les siens, ceux de la branche sont renumérotés au premier numéro libre, références mises à jour dans le seul texte venu de la branche : `v2-realisme/04o` → `04r`, `04p` → `04s`, `04q` → `04t`, `10l` → `10o`, `10m` → `10p`, `11t` → `11v`, `11u` → `11w`, `15a2` (livré) → `15a4`, famille `31` à `31f` (attaquer la surface sur centre) → `43` à `43f` ; les `31a` à `31c` nus qui visent `v2-collectif/31a` à `31c` (première touche) restent tels quels ;
- journal QC : les deux journaux réunis sans perte (entrées de la base, puis celles de la branche absentes de la base, octets repris tels quels) ;
- `CLAUDE.md`, `docs/PLAN_V2.md`, `docs/CARTE_ATTRIBUTS_V2.md`, `docs/agents/suivi-estimations.md` : réunis ; ce qui décrit du code non encore reporté (rôle d'un attribut, compte de tests) reste celui de la base, la version de la branche étant reprise par le ticket qui reporte ce code.

**Blocked by:** aucun.

**Bloque :** 01b, 02, 03, 04.

**Estimation** (29/11/2026, révisée au découpage) : analyse 25 min, résolution des documents et renumérotation 40 min, vérifications 20 min, intégration et clôture 20 min ; total 1 h 45 ; confiance moyenne. Temps machine à part : suite complète (17 min).

**Status:** livré (29/11/2026), validé expert + QC

## Acceptance criteria

- [x] `git diff claude/22d-couches-terrain -- v2engine tests api ui scripts` vide sur le résultat
- [x] Aucun marqueur de conflit ; journal QC : toutes les lignes valides (JSON), aucune entrée perdue ni modifiée, comptes vérifiés : 675 de la base + 68 de la branche = 743, ids uniques, base commune (580) préfixe des deux
- [x] Renumérotation : aucun faux positif (références à d'autres chantiers intactes) : quatre trouvés et corrigés (`31a` à `31c` visant `v2-collectif`, dans 04s, 36, 38, PLAN_V2)
- [x] Un seul fichier par identifiant de ticket dans chaque chantier (`.scratch/<chantier>/issues/<id>-*.md`)
- [x] Les 14 tickets livrés sur la branche seulement (plus `15a`, livré sur la branche, découpé sur `main`) portent la mention du ticket de report
- [x] Suite complète au compte de la base (3 668 passés, 0 ignoré, 14 désélectionnés) : 3 668 passés, 14 désélectionnés

## Comments

**29/11/2026, clôture, passage 1.** Expert : APPROVED_WITH_RESERVATIONS (empreinte `228d1e7e…`). Réserves : A1 le ticket `v2-realisme/15a` mêlait la version de la base et celle de la branche (cases cochées, constantes du 23/11) ; A2 20 renvois vers des § 64 à 81 d'`INDICATEURS_V2` absents du résultat. Facultatifs : A3 ligne « . » au 22a ; A4 `31a` à `31c` nus ambigus (04s, 36, 38) ; A5 spec citant `15a2` ; A6 registre des estimations sans marque des lignes de la branche, textes de la branche des tickets 02, 02a, 02b, 03 non archivés. Tous corrigés avant le passage 2 (pas de réserve soumise au propriétaire).

**29/11/2026, clôture, passage 2.** Expert : APPROVED (empreinte `e8fe1367…`). QC : VALIDÉ. Clôture : VALIDÉ.
- Facultatifs : A1 le dossier disait à tort qu'aucun test ne lit les documents corrigés (`tests/test_analyse_estimations.py` lit le registre ; relancé seul : 8 passés) ; A2 dans la note du 15a, `15a2` cité dans le statut de la branche désigne l'actuel `15a4`.
- À surveiller (tickets 02 à 04) : reprendre les sections du patch `branche-carte-et-indicateurs.patch` sous les numéros 82 et suivants de `docs/INDICATEURS_V2.md`, et mettre à jour les renvois « § 64 » à « § 81 » des tickets reportés.
- Durée : estimée 1 h 45 (révisée au découpage) ; réelle environ 2 h 05 (analyse 30, résolution et renumérotation 45, vérifications 25, intégration et clôture 25), + 19 % ; temps machine : suite complète (17 min). Ligne du registre des estimations ajoutée au `01b` (le registre fait partie des fichiers revus ici).
