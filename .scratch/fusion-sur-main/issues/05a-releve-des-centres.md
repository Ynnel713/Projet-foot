# 05a: Report du relevé des centres et de la mesure par attaquant (31a, 31b0)

**Découpé du 05 le 01/12/2026.**

**What to build:** reporter `v2-realisme/31a` (`7425901`, relevé de départ : entrées dans la zone de centre, coéquipiers dans la surface, ce que fait le porteur, centres et tirs qui suivent) et `31b0` (`c0d3fae`, écart de chaque attaquant à la ligne du hors-jeu, ligne relevée 1, 2 et 3 s après l'entrée et au départ du centre, médiane et quartiles) : `scripts/mesure_centres.py` et `tests/test_mesure_centres.py`, moteur inchangé. Relevé de 10 matchs sur la base, comparé aux § 82 et § 83 de la branche ; mise à jour des tickets `43a` et création de `43b0` sur la base.

**Blocked by:** 04.

**Bloque :** `05b`.

**Estimation** (01/12/2026) : analyse 10 min, report 15 min (s'applique sans conflit), tests 10 min, intégration et vérifications 20 min (relevé, écarts à la branche, tickets `43a`, `43b0`, documentation) ; total 55 min ; confiance moyenne (le script lit la base, dont le jeu aérien a changé depuis la branche). Temps machine à part (PC) : relevé de 10 matchs (quelques minutes), suite complète (environ 12 min).

**Status:** livré (01/12/2026), validé expert + QC

## Acceptance criteria

- [x] Moteur inchangé : aucun fichier de `v2engine/` modifié ; empreintes identiques avec et sans relevé (`tests/test_mesure_centres.py`, 6 tests verts)
- [x] Relevé de 10 matchs sur la base (PC), rapporté et comparé aux § 82 et § 83 de la branche (cloud) : écarts expliqués ou signalés — `docs/INDICATEURS_V2.md` § 90 : même diagnostic (0,26 coéquipier dans la surface à l'entrée contre 0,23 ; ligne du hors-jeu 20,8 → 10,8 m en 3 s contre 21,5 → 10,9) ; écarts sur les centres (1,25 par équipe contre 1,50, réussis 40 % contre 23 %) dans le bruit de 25 centres sur 10 matchs
- [x] Tickets `43a` et `43b0` de la base à jour ; suite complète au compte attendu — voir Résultats

## Résultats (01/12/2026)

- Code : `scripts/mesure_centres.py` et `tests/test_mesure_centres.py` des commits `7425901` (`31a`) et `c0d3fae` (`31b0`), appliqués sans conflit. Une adaptation : `test_per_attacker_line_measure_is_recorded` joue 8 min au lieu de 3 (sur la base, les 3 premières minutes du match 0 ne donnent que 2 écarts à la ligne, sous les 4 qu'exigent les quartiles ; 8 min en donnent 9 ; 5 min, aucune entrée dans la zone) ; ce que le test vérifie est inchangé.
- Relevé (PC, 10 matchs, 2,7 min) : `.scratch/fusion-sur-main/mesures/05a-releve.txt` et `.json` ; § 90.
- Tickets de la base : `43a` mis à jour, `43b0` créé (texte de la branche, numéros 31 → 43, note de report). `docs/PLAN_V2.md` : lot `05` et avancement du `43`. Lot `05` créé dans le même commit (`05`, `05a` à `05e`).
- Suite complète (PC, 16 min 16) : 3 787 passés, 0 échec, 5 ignorés (NLG, venv absent du PC), 14 désélectionnés, soit 3 781 + 6 (tests du relevé).
- Durée : estimée 55 min ; réelle environ 50 min, non chronométrée (analyse 10, report 5, tests 10, intégration et vérifications 25) ; écart − 9 %. Temps machine à part : relevé 2,7 min, sondes du test (3 durées), suite complète.

## Comments

- 01/12/2026, passage 1 : expert APPROVED (empreinte `34c31af0…`) ; QC VALIDÉ ; clôture VALIDÉ.
  - Facultatif (expert A1, QC) : statut « livré par report » des tickets `43a` et `43b0` posé avant la clôture du `05a` ; cohérent une fois la clôture faite.
  - Facultatif (expert A2) : l'usage en tête de `scripts/mesure_centres.py` cite `uv run` ; à corriger au prochain passage sur le script (`05b`, qui le modifie) : `.venv\Scripts\python.exe -m scripts.mesure_centres` sur le PC.
  - À surveiller pour le `05b` : comparer à la série « avant » et au relevé de la base, pas à la branche (centres réussis 40 % contre 23 % sur 25 centres) ; plus de 10 matchs si la part de centres réussis devient un critère.
