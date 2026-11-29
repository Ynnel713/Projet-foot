# 03: Report du centre (Crossing)

**What to build:** reporter sur la base le code de `v2-attributs-restants/01` (le centre, Crossing), avec ses tests, réécrit sur le vol et la réception de centre de la base (`hauteur.py`, `v2-hauteur-ballon/02c`).

**Blocked by:** 01a, 02b.

**Repris de la clôture du 02b (29/11/2026, réserve A3 acceptée par le propriétaire)** : au début de ce ticket, reporter au § 83 de `docs/INDICATEURS_V2.md` les mesures V1 (sorties inattendues) et V2 (relances) du `02b` et l'écart des longs ballons du gardien (réserve A2) ; chiffres dans les Comments du `02b`.

**Bloque :** 04.

**Estimation** (29/11/2026) : analyse 20 min, report 40 min, tests 20 min, intégration et vérifications 25 min ; total 1 h 45 ; confiance faible. Temps machine à part : série après (40 min), suite complète (17 min).

**Status:** livré (29/11/2026), validé expert + QC (réserve A1 acceptée par le propriétaire : le receveur visé d'un centre du jeu garde sa tête, correction au début du `04`)

## Acceptance criteria

- [x] Tests du ticket 01 repris et verts ; suite complète au compte attendu : 3 743 passés, 0 ignoré, 14 désélectionnés (3 734 + 9) ; tests du centre repris sans adaptation
- [x] Série de 50 matchs avant / après : centres par match, réussite, effet de Crossing, comparés à la série livrée sur la branche (`docs/INDICATEURS_V2.md` § 84 : 1,50 centre par équipe, 51,3 % réussis, tirs nés d'un centre 1,0 → 2,2 % ; branche 1,54, 46,8 %, 1,3 → 2,0 %) ; effet de Crossing par note : scènes de `tests/test_v2engine_centre.py` et garde des attributs (scène « centre »)

## Résultats (29/11/2026)

- Reprise de la clôture du `02b` (réserve A3 acceptée) : mesures V1 (sorties inattendues) et V2 (relances) et écart des longs ballons du gardien reportés au § 83.
- Report : cherry-pick sans commit de `994d996` ; documents du commit d'origine : version de la base (déjà réunis au 01a), sauf la carte (ligne Crossing appliquée sans conflit) ; le ticket `v2-realisme/15a` rendu à la base (la ligne ajoutée par le commit d'origine est déjà dans sa section « Version de la branche »).
- Conflits résolus : `possession.pass_aim` (loi de freinage de la base, dosage et précision du centre selon Crossing) ; `possession.pass_launch` (vitesse et point visé, avec le plafond de Kicking du `02b`), `pass_velocity` en est la vitesse ; `match._execute` : la passe du jeu part par `pass_launch` ; une passe en l'air (`lofted`) part par `_launch_aerial` de la base, le centre retombe sur le point visé (où Crossing l'a placé), la relance longue vers son receveur comme avant ; les remises en jeu restent sur `pass_velocity` (base) ; `scripts/measure_v2.py` compte les passes des deux chemins, chacune une fois ; gardes et rayons des attributs : Crossing ajouté (scène « centre » de la branche), Jumping Reach et Taille gardent leurs scènes de la base.
- Série et lecture : § 84. Même fréquence et même réussite du centre que sur la branche ; buts + 0,72 dans le bruit (après − 0,70 au `02b`).
- Suite complète : 3 743 passés, 0 ignoré, 14 désélectionnés (17 min 10). Déterminisme : matchs 0 et 1 rejoués deux fois, mêmes empreintes (`1ad92876…`, `46391044…`).
- Temps machine : série après 35 min, suite 17 min, déterminisme 9 min.

## Comments

**29/11/2026, clôture, passage 1.** Expert : APPROVED_WITH_RESERVATIONS (empreinte `b047a127…`). QC : VALIDÉ (réserve de présentation : 51,3 % sur l'ensemble des centres, 42,4 % en moyenne par match). Clôture : VALIDÉ (réserve acceptée).
- A1 [réserve] centre du jeu reçu à la poitrine : `ball.set_piece_cross` faux hors coup de pied arrêté, le receveur visé prend son plafond « poitrine » sur le premier vol (option A du `v2-realisme/15a1`), alors que pour un centre de coup de pied arrêté le propriétaire a décidé le 28/11/2026 qu'il garde sa tête (option 2). Acceptée par le propriétaire, à la question « que fais-tu ? » : « Corriger au ticket 04 » : `ball.set_piece_cross = (set_piece or cross) and in_penalty_area(...)` (ou équivalent), scène de test du receveur visé qui touche de la tête, série appariée, au début du `04`.
- A2 [facultatif] avance dans la course du centre calculée avec la loi au sol (2,7 s contre 2,0 s en vol sur 30 m) ; héritée de la branche.
- A3 [facultatif] `v2_indicators.on_pass` juge la réussite des passes en l'air comme au sol ; antérieur.
- À surveiller au `22c` : centre rare (1,5 contre 15 à 20) et trop réussi (51 % contre 20 à 25 %) ; buts − 0,70 au `02b` puis + 0,72 ici.
- Durée : estimée 1 h 45 ; réelle environ 1 h 35 (registre).
