# 04c: Report du choix du geste de la tête (15c1)

**Découpé du 04 le 29/11/2026.**

**What to build:** reporter `v2-realisme/15c1` (choix du geste de la tête, `6a3bea6`) sur la base après le 04b ; tests et constantes de la branche repris.

**Blocked by:** 04b.

**Bloque :** `v2-realisme/15e` et la suite de la chaîne aérienne.

**Estimation** (29/11/2026) : analyse 20 min, report 40 min, tests 25 min, intégration 20 min ; total 1 h 45 ; confiance moyenne. Temps machine à part : série, suite, déterminisme.

**Estimation révisée au lancement** (01/12/2026, après lecture du 15c1 et de la base : conflits dans 6 fichiers sur 7) : analyse 25 min, report 55 min, tests 40 min, intégration et vérifications 20 min, documentation 15 min ; total 2 h 35 ; confiance moyenne. Au-delà de 2 h : découpage examiné et écarté (code, tests et mesure forment un tout). Temps machine à part : série « après » de 50 matchs (environ 10 min, PC), déterminisme (environ 5 min), suite complète (environ 17 min). Série « avant » : celle d'après le 04b3 (`04b3-apres.json`, PC), même code moteur que `51b8ace`.

**Décision du propriétaire** (01/12/2026, « Go ») : un seul ticket ; le dégagement de la tête est un ballon aérien dont les joueurs qui l'attaquent sont retenus au départ, comme tout ballon aérien sur la base (règle du 15a2 de main), sans receveur visé, origine « dégagement de la tête ». Constantes de la branche validées le 24/11/2026 (« Je valide »), reprises sans changement ; aucune constante nouvelle.

**Status:** livré (01/12/2026), validé expert + QC

## Acceptance criteria

- [x] Tests du ticket repris et verts ; suite complète au compte attendu — `tests/test_v2engine_geste_tete.py`, 13 cas de la branche, verts sans changement de scène ; le cas du dégagement vérifie en plus la sélection au départ (`ball.aerial_from`, `aerial_kind` = « dégagement de la tête », pas de receveur) ; suite PC : 3 781 passés, 0 échec, 5 ignorés (NLG), 14 désélectionnés
- [x] Série appariée : têtes (passe, tir, dégagement), comparées à la série de la branche (§ 81 du patch) — PC, 50 matchs : 14,08 têtes par match ; parts globales : amorti 71,2 %, remise 23,0 %, dégagement 4,3 %, tir 1,6 % (branche : 15,7 ; 76,6 / 19,3 / 3,1 / 1,0 %) ; dégagements de la tête : 0,60 ballon aérien par match, disputés à 80 % ; buts, tirs, fautes, passes dans le bruit ; `docs/INDICATEURS_V2.md` § 89
- [x] Déterminisme à graine fixée — PC, graine AUDIT_SEED + k, empreinte sha256 de la trace complète : matchs 0 et 1 joués deux fois (deux exécutions), empreintes identiques (`b7455078c073eb7f`, `585a0411fb666611` ; 10 et 15 têtes)

## Résultats (01/12/2026)

- Code : `v2engine/decision.py` (constantes, `header_twin`, `clearance_point`, `in_own_half`, `header_options`, `header_cushion`, `header_gesture` ; `choose_action(header=..., ball_velocity=...)`, conduites perçues pondérées par l'amorti, réserve A1 de la branche), repris tel quel ; `v2engine/possession.py` (`control_probability`, `launch_speed_mps`), repris tel quel ; `v2engine/trace.py` (`HeaderRecord`, `MatchTrace.headers`, `DEGAGEMENT`, gestes `TETE_*`) ; `v2engine/match.py` réécrit sur la base : au contact dans la tranche `portee.TETE` d'un joueur de champ (après le duel aérien et sa faute éventuelle, avant la retombée `_land`), `_header_choice` puis `_head` ; dégagement par `_launch_aerial` et `_select_aerial(…, None, DEGAGEMENT_TETE)` au lieu de `_loft` (absent de la base) ; `_execute` sans pas de temps (signature de la base) ; perte « dégagement » au journal. Banc : `Collector.on_headers`, lignes « têtes » de `measure_v2`. `docs/CARTE_ATTRIBUTS_V2.md` (Decisions, First Touch).
- Machines : tout sur le PC (série, déterminisme, suite).
- Série (PC ; temps machine 17,4 min au lieu d'environ 10 annoncés, sans cause visible dans la sortie, 9,7 min pour la même série au 04b3) : voir critères et § 89. Penaltys 0,02 → 0,16 par match (significatif) : retour au niveau d'avant le 04b3 (0,16), la série d'après le 04b3 était probablement basse par hasard ; à surveiller. Contrôles à hauteur de tête 13,66 → 9,58 par match, par définition.
- Correction en passant : la ligne du `04b3` au registre `docs/agents/suivi-estimations.md` (durée réelle « — ») faisait échouer `tests/test_analyse_estimations.py::test_registre_reel_lu_sans_rejet_et_sortie_deterministe` (le tableau exige deux durées chiffrées) ; défaut introduit à la clôture du 04b3, dont la suite avait tourné avant l'ajout de la ligne. Ligne déplacée en note hors tableau, mots du propriétaire gardés.
- Suite complète (PC) : première passe 3 780 passés, 1 échec (registre ci-dessus), 5 ignorés (NLG), 14 désélectionnés (13 min 12) ; après la correction, état final : 3 781 passés, 0 échec, 5 ignorés (NLG, venv absent du PC), 14 désélectionnés (11 min 17), soit 3 768 + 13.
- Durée : estimée 2 h 35 ; réelle environ 2 h 20, non chronométrée (analyse 30, développement 45, tests 15, intégration et vérifications 50 dont la correction du registre et la documentation) ; écart − 10 %. Temps machine à part : deux matchs d'essai, série 17,4 min, déterminisme 2 × 2 matchs, deux suites complètes.

## Comments

- 01/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS (empreinte `c9aec566…`) ; QC REFUSÉ. A1 (expert) et défaut du QC : caractères de contrôle dans la note du registre `docs/agents/suivi-estimations.md` (accents graves interprétés par PowerShell) ; A2 (expert) : § 89, dégagements de la tête 1,25 par match au lieu de 0,60 et parts de gestes moyennées par match au lieu de globales (matchs sans valeur ignorés par le script de comparaison). Corrigés tous deux, réserves non acceptées mais levées.
- 01/12/2026, passage 2 : QC VALIDÉ (note du registre propre, § 89 recoupé) ; après la correction du § 89, QC VALIDÉ et expert APPROVED (empreinte `433e5e02…`, code identique au passage 1) ; clôture VALIDÉ.
  - Facultatif (expert) : le dégagement de la tête ne déclenche pas l'hésitation des défenseurs qui voient le drapeau et ne remet pas `ball.plan` à zéro, comme sur la branche ; à aligner au `15d`.
  - À surveiller : penaltys (0,16 par match) sur les prochaines séries ; amorti dominant (71 %) et têtes au but rares (0,22 par match), objet des `15c2` à `15c4` ; dégagement qui roule au-delà du point visé (`15d`).
