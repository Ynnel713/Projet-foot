# 02a: Report de l'arrêt du gardien (03f, 03b1, 03b2)

**Découpé du 02 le 29/11/2026.**

**What to build:** reporter sur la base, dans l'ordre, `v2-realisme/03f` (élan de la frappe pendant la réaction du gardien, `8d7c18e`), `v2-attributs-restants/03b1` (l'arrêt lit Reflexes et One on Ones, `8dbe679`), `03b2` (Handling : capter ou repousser, boulettes, `2bf4e22`), avec leurs tests ; conflits résolus sur le code de la base, qui a depuis la hauteur des tirs (`v2-hauteur-ballon/02a2`) et les mains du gardien (`v2-hauteur-ballon/03b`) : un seul modèle d'arrêt, la portée des mains de la base gardée, les notes du gardien ajoutées par-dessus. Rôle des attributs repris de la branche (`branche-carte-et-indicateurs.patch`) dans `docs/CARTE_ATTRIBUTS_V2.md` ; mesures de la branche reprises sous de nouveaux numéros d'`INDICATEURS_V2` (82 et suivants).

**Blocked by:** 01a.

**Bloque :** 02b.

**Estimation** (29/11/2026) : analyse 30 min, report et résolution 50 min, tests 35 min, intégration et vérifications 30 min ; total 2 h 25 ; confiance moyenne ; au-delà du seuil de 2 h, non redécoupé (un seul calcul de l'arrêt, une série par sous-lot). Temps machine à part : série de départ sur la base (40 min), série après (40 min), suite complète (17 min).

**Status:** livré (29/11/2026), validé expert + QC (réserves A1 et A2 acceptées par le propriétaire : xG après frappe au `v2-collectif/22c`, vitesse du ballon relâché relevée au `02b`)

## Acceptance criteria

- [x] Tests des trois tickets repris et verts (adaptés au modèle d'arrêt de la base si besoin) ; suite complète au compte attendu, mis à jour dans `CLAUDE.md` : 3 700 passés, 0 ignoré, 14 désélectionnés (3 668 + 32) ; trois tests adaptés, voir Résultats
- [x] Un seul modèle de l'arrêt : notes du gardien (Reflexes, One on Ones, Handling) lues dans le calcul de la base, pas de second chemin
- [x] Série de 50 matchs appariée avant (base `4178d8c`) / après : arrêts, captés / repoussés, buts, tirs cadrés ; écarts comparés aux séries livrées sur la branche et expliqués (`docs/INDICATEURS_V2.md` § 82)
- [x] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions (matchs 0 et 1 : `d43a74bf…`, `d6a29ffc…`)
- [x] Carte des attributs et indicateurs repris pour ces trois tickets ; renvois « § 64 » à « § 81 » concernés mis à jour (carte : lignes Reflexes, One on Ones, Handling et A8 du 03b1 et du 03b2 ; § 82 ; renvois des tickets 03f, 03b1, 03b2)

## Résultats (29/11/2026)

- Report : cherry-pick sans commit de `8d7c18e`, `8dbe679`, `2bf4e22`. Documents des commits d'origine : version de la base (déjà réunis au 01a), sauf la carte (lignes du 03b1 et du 03b2 appliquées sans conflit).
- Conflits résolus : `match._keeper_reaches` lit à la fois l'écart depuis les appuis et l'élan (03f), le profil du gardien (03b1) et le plafond des mains (base) : `if above or gap > keeper_reach_m(elapsed, toward, *profile)` ; `shooting._goal_angles` garde la forme de la base (`sigma`, tirs au-dessus des mains) et reçoit les adversaires (face-à-face du 03b1) ; `_keeper_save` : relâché (`fumble_velocity`) après le `_ground` de la base ; `gardien.py` : face-à-face par `shooting.one_on_one`, import du frottement de la branche retiré (absent de la base).
- Tests adaptés au modèle de la base : (1) `test_v2engine_prise_de_balle` : distance d'arrêt du ballon relâché par `freinage.distance_to_slow` au lieu du frottement exponentiel de la branche (même seuil, 3 m) ; (2) `test_v2engine_arret_notes_gardien` : rapport de l'effet de Reflexes à 12 m et à 20 m ramené de 10 à 5 (8,5 mesuré sur la base, vol plus long avec la loi de freinage ; égalité à 28 m gardée) ; (3) `test_v2engine_garde_attributs` : Jumping Reach, nouvelle scène « relance du gardien » (30 s, 20 graines : divergence à la graine 10 au pas 130), le mini-match de 120 s ne divergeant plus qu'à la graine 33.
- Série et lecture : `docs/INDICATEURS_V2.md` § 82. Captés − 9 pts et repoussés + 6,7 pts (significatifs, sens du 03b2) ; buts, tirs, arrêts, corners dans le bruit ; xG après frappe moins buts − 0,54 par match (indicateur absent de la branche) : gardiens réels sous la référence 75 en moyenne.
- **Décisions à prendre par le propriétaire** (constantes produit, non modifiées) : (a) xG après frappe et gardien moyen : laisser à la calibration `v2-collectif/22c` ou recaler `KEEPER_REFERENCE_NOTE` ; (b) ballon relâché : 0,3 à 1,6 m du gardien avec la loi de freinage de la base au lieu de 1 à 3 m ; `FUMBLE_SPEED_MPS` (1 à 2 m/s) à reproposer.
- Suite complète : 3 700 passés, 0 ignoré, 14 désélectionnés (14 min 49). Déterminisme : matchs 0 et 1 rejoués deux fois, mêmes empreintes de la trace complète (`d43a74bf…`, `d6a29ffc…`).
- Temps machine : série de départ 40 min, série après 34 min, suite 15 min, déterminisme 9 min.

## Comments

**29/11/2026, clôture, passage 1.** Expert : APPROVED_WITH_RESERVATIONS (empreinte `bf334b7c…`). QC : VALIDÉ (réserve : tirs cadrés absents du tableau du § 82, écart − 0,011 non significatif). Clôture : VALIDÉ (réserves acceptées).
- A1 [réserve] xG après frappe moins buts − 0,52 par match [− 0,83 ; − 0,21] (gardiens réels sous la référence 75) ; acceptée par le propriétaire, à la question « que fais-tu ? » : « J'accepte, au 22c » : traité à la calibration `v2-collectif/22c`.
- A2 [réserve] ballon relâché à 0,3-1,6 m au lieu de 1-3 m, commentaire de `shooting.py` (`FUMBLE_SPEED_MPS`) devenu faux ; acceptée par le propriétaire avec correction : « Relever à 1,6-2,7 m/s » : `FUMBLE_SPEED_MPS` (1,6 ; 2,7) m/s au `02b`, borne basse au test, commentaire corrigé.
- A3 [facultatif] § 82 : une part de la baisse des captés vient de la hausse de `flight.chance` après le retrait de A8 de `shot_probability` (environ 5 pts sur 9) : phrase à ajouter au `02b`.
- A4 [facultatif] commentaire du test du rapport 12 m / 20 m : cause « vol plus long » non démontrée, à reformuler en observation au `02b`.
- A5 [facultatif] garde de Jumping Reach : divergence à la graine 10 sur 20, marge à surveiller.
- Durée : estimée 2 h 25 ; réelle environ 2 h 40, + 10 % (registre).
