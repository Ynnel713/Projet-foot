# 05b: Report de la règle et du rôle « attaque de la surface », indicateurs et série (31b1, 31b2)

**Découpé du 05 le 01/12/2026.**

**What to build:** reporter `v2-realisme/31b1` (`dc10ef8` : module `v2engine/attaque_surface.py`, sélection par équipe une fois par pas sans tirage, état sur `BallState`, rôle `ATTAQUE_SURFACE` du cerveau, trace des désignations, scènes) et `31b2` (`b2145f9` : comptes du rôle dans `scripts/v2_indicators.py`, `measure_v2.py` et `mesure_centres.py`), réécrits sur la base (conflits dans `ball_state`, `cerveau`, `match`, `trace` et `tests/test_v2engine_relance_a_la_main.py`). Constantes et précisions du `31b` validées sur la branche (30/11/2026), reprises sans changement. Série de 50 matchs avant / après, relevé de 10 matchs, comparés au § 84 de la branche ; tickets `43b`, `43b1`, `43b2` de la base.

**Blocked by:** `05a`.

**Bloque :** `05c`.

**Estimation** (01/12/2026) : analyse 25 min, report 50 min, tests 30 min, intégration et vérifications 25 min ; total 2 h 10 ; confiance moyenne. Au-delà de 2 h : découpage examiné et écarté, le `31b2` ne fait que compter ce que le `31b1` ajoute, et sa série est celle du `31b1`. Temps machine à part (PC) : série « après » de 50 matchs (environ 10 à 17 min ; « avant » : série d'après le `04c`), relevé de 10 matchs, déterminisme, suite complète.

**Status:** livré (01/12/2026), validé expert + QC

## Acceptance criteria

- [x] Scènes du `31b1` reprises et vertes (déclenchement, désignés, durée de tenue, ligne haute, plafond des appelants) : `tests/test_v2engine_attaque_surface.py`, 15 tests verts
- [x] Série appariée : attaque de la surface (épisodes, simultanés), coéquipiers dans la surface au départ du centre, centres par équipe, centres réussis, buts, tirs, transitions encaissées, comparés au § 84 de la branche — `docs/INDICATEURS_V2.md` § 91 : centres par équipe 1,26 → 2,41 (significatif ; branche 1,50 → 2,52), coéquipiers dans la surface au départ du centre 1,24 → 1,95 (1,33 → 2,0), rôle 346 épisodes par match, 2,8 s, 21,4 % sous 1,5 s (354 ; 2,8 ; 21,7 %) ; centres réussis 26 % inchangé ; buts 4,60 → 5,14 et hors-jeu, tirs de contre, garde derrière le ballon dans le bruit ; tirs par équipe + 1,3 (significatif)
- [x] Déterminisme à graine fixée ; suite complète au compte attendu ; tickets `43b`, `43b1`, `43b2` à jour — voir Résultats

## Résultats (01/12/2026)

- Code : `v2engine/attaque_surface.py`, `tests/test_v2engine_attaque_surface.py`, `tests/scenes.py`, `GLOSSARY.md` repris de `dc10ef8` ; conflits de `ball_state`, `cerveau`, `match`, `trace` résolus en gardant la base et en n'ajoutant que l'attaque de la surface (champs `box_*`, `BoxAttackRecord`, `_record_box_attack`, sélection à chaque pas après la couverture de la profondeur ; la sélection aérienne à chaque pas de la branche n'est pas reprise, la base sélectionne au lancement). Deux adaptations : `_reception_point` lit `anticipation.receiving_point` (calcul du rôle de receveur sur la base ; `BALL_FRICTION_PER_S` et la signature à 4 arguments de `meeting_point` n'existent pas sur la base) ; `tests/test_v2engine_relance_a_la_main.py` garde la version de la base (trois mi-temps du banc, déjà plus robuste que la correction du `31b1`). Scripts du `b2145f9` (`v2_indicators`, `measure_v2`, `mesure_centres`, `test_v2_indicators`) appliqués sans conflit.
- Réserve A2 de l'expert au `05a` : usage de `scripts/mesure_centres.py` corrigé (commande PC ; docstring brute pour les barres obliques inverses). Deux tests du relevé (`test_line_split_between_ball_and_defence`, `test_paired_retreat_on_the_same_episodes`) jouent 8 min au lieu de 3 : depuis la règle, les 3 premières minutes du match 0 n'ont qu'une entrée dans la zone, sans relevé 1 s après ; 8 min en ont 6 ; ce que les tests vérifient est inchangé.
- Série (PC, 50 matchs, `--processus 19`) : `05b-apres.json` contre `04c-apres.json` ; comparaison `.scratch/fusion-sur-main/mesures/05b-comparaison.txt` ; valeurs absolues archivées : `05b-avant-agrege.json` et `05b-apres-agrege.json` (indicateurs agrégés de chaque série, réserve A1 de l'expert) ; relevé de 10 matchs `05b-releve.txt` et `.json` (2,8 min). § 91.
- Déterminisme (PC) : matchs 0 et 1 (graine `AUDIT_SEED + k`, 90 min) joués deux fois, empreinte sha256 de la trace identique (`b6464b73fbee4432`, `f01f1937cc3751cc` ; 368 et 397 changements de désignés).
- Suite complète (PC, 15 min 37) : 3 803 passés, 0 échec, 5 ignorés (NLG, venv absent du PC), 14 désélectionnés, soit 3 787 + 16 (15 scènes de l'attaque de la surface, 1 indicateur).
- Tickets de la base : `43b` (décisions et découpage repris de la branche), `43b1` et `43b2` créés, `43e` (indicateur des buts encaissés en transition, ajout de la branche) ; `docs/PLAN_V2.md`.
- Durée : estimée 2 h 10 ; réelle environ 1 h 50, non chronométrée (analyse 20, report 40, tests 15, intégration et vérifications 35) ; écart − 15 %. Temps machine à part : série 50 matchs, relevé 2,8 min, déterminisme, suite 15,6 min.

## Comments

- 01/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS (empreinte `fc94a302…`). A1 (réserve) : valeurs absolues de la série non archivées — corrigé (`05b-avant-agrege.json`, `05b-apres-agrege.json`, cités au § 91). A2 (facultatif) : texte du `43b1` sur l'emplacement de la sélection et le test de la relance — corrigé.
- 01/12/2026, passage 2 : expert APPROVED (empreinte `2f5f1dff…`), sans anomalie ; QC VALIDÉ (remarque : ne pas commiter les fichiers non suivis de la racine).
- 01/12/2026, passage 3 : périmètre de l'empreinte corrigé (fichiers revus hors fichiers de tickets, mis à jour à la clôture), contenu inchangé ; expert APPROVED (empreinte `0a463249…`) ; clôture VALIDÉ.
  - À surveiller : buts par match (5,14) et tirs par équipe (+ 1,3, significatif sur la base seulement) au `05c` et au `43f` ; va-et-vient du rôle (21 % sous 1,5 s, `43d` / `05e`) ; relevé au départ du centre sur 56 centres (`43f`).
