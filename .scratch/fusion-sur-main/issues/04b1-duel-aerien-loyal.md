# 04b1: Duel aérien loyal et retombée (15b1 de la branche), mesures reportées du 04a2

**Découpé du 04b le 30/11/2026** (décision du propriétaire : « 04b1 puis 04b2 »).

**What to build:** reporter `v2-realisme/15b1` (branche, `eb4e7ab`) sur la base : `v2engine/duel_aerien.py` réécrit sur `portee` (taille `player_height_m`, détente `player_jump_m`, plafond `player_ceiling_m`, mains `uses_hands`) au lieu d'`atteinte`. Quand le ballon en vol arrive à la tête d'un joueur et qu'un adversaire de champ à moins de 1 m l'atteint aussi, les deux se le disputent : hauteur effective = taille + détente (85 % sans élan, moins de 3 m/s) ± 6 cm de placement au contact (Strength, part du contact du `11b`), gagnant tiré sur une courbe en S (échelle 0,18 m, de 10 à 90 %) ; retombée de 0,2 s pour le perdant et tout sauteur ; contact perdu (`12c`, Balance) pour le perdant du contact. Constantes de la branche validées le 24/11/2026, reprises telles quelles. Règle de comptage (décision du propriétaire du 30/11/2026 : « Règle de la branche ») : la même détente entre dans la hauteur effective du duel, sans bonus en plus ; `portee` et `docs/CARTE_ATTRIBUTS_V2.md` mis à jour. Échelle de détente de la base (0,35 à 0,75 m, contre 0,65 m sur la branche) : repère « 1,70 m (Jumping Reach 99) contre 1,95 m (50) » à environ 43 % au lieu de 36 %.
Mesures reportées du 04a2 (réserves A2 du passage 1 et A1 du passage 3) : tranche touchée par origine du ballon aérien, interceptions des ballons aériens (premier contact par l'équipe qui défend), taux de sortie en touche des passes au sol après une phase aérienne.

**Blocked by:** 04a2.

**Bloque :** 04b2.

**Estimation** (30/11/2026) : analyse 15 min, développement 40 min, tests 25 min, mesures reportées 20 min, intégration et vérifications 30 min ; total 2 h 10 ; confiance moyenne (code de la branche connu, branchement sur le contact de la base à refaire). Temps machine à part : série après (environ 35 min), suite (17 min), déterminisme (9 min).

**Status:** livré (30/11/2026), validé expert + QC

## Acceptance criteria

- [x] Tests du `15b1` repris et verts (`tests/test_v2engine_duel_aerien.py`), repères adaptés à la détente de la base ; suite complète au compte attendu : 8 tests (repère du petit à grande détente 43 % au lieu de 36 %, sur 400 tirages 57 % pour le grand) ; `test_v2engine_rayon_attributs` : Jumping Reach passe de la liste « `v2-realisme/15b` » à `_REST` (capacité physique, second contexte à trouver), comme sur la branche ; suite : 3 760 passés, 0 ignoré, 14 désélectionnés (3 752 + 8)
- [x] Série appariée (après le 04a2 contre après le 04b1) : duels aériens par match et part gagnée par le plus grand, comparées à la branche (§ 79 du patch : 7,6 duels par match, 68 %) ; buts, tirs, fautes, touches, corners : deux séries (matchs 0 à 49, puis 50 à 99 à la demande du propriétaire, « ok vas y ») ; duels 2,28 puis 2,94 par match (branche 7,56) ; gagnés par le plus grand 67 % et 68 % (branche 68 %) ; buts + 0,74 [+ 0,07 ; + 1,41] puis + 0,10 [− 0,47 ; + 0,67], regroupé + 0,42 [− 0,02 ; + 0,86], limite ; tirs, fautes, touches, corners dans le bruit ; `docs/INDICATEURS_V2.md` § 86
- [x] Mesures reportées : tranche touchée par origine du ballon aérien ; interceptions des ballons aériens ; taux de sortie en touche des passes au sol dans les 10 s après un ballon aérien et hors de ces fenêtres : script `.scratch/fusion-sur-main/mesures/04b1-mesures.py` (12 matchs, à `826ffd3`, `0235fd5` et après) ; § 86 ; la baisse des touches du 04a2 ne se loge pas après les passes en l'air du journal (fenêtres sans les remises en jeu aériennes)
- [x] Déterminisme à graine fixée : matchs 0 et 1 rejoués deux fois, empreintes identiques (57967dcacdc6f0fe, f18c9ad4a49771f7)

## Résultats (30/11/2026)

- Code : `v2engine/duel_aerien.py` (nouveau sur la base, 15b1 de la branche réécrit sur `portee` : `player_height_m`, `player_jump_m`, `player_ceiling_m`, `uses_hands`) ; `match._step_loose_ball` : tranche touchée calculée avant le contact, duel si tête en vol et rival à moins de 1 m qui atteint le ballon (`_cannot_contest` : passeur, hors-jeu à la passe, écarté, contrôle raté, déséquilibré), le gagnant joue le ballon, `_land` (retombée, contact perdu du 12c) ; `trace.AerialDuelRecord` (avec l'origine du ballon aérien, `kind`), `MatchTrace.aerial_duels` ; indicateurs (`Collector.on_aerial_duels`, lignes « duels aériens » de `measure_v2`). Constantes de la branche reprises sans changement ; documentation : `portee` et `docs/CARTE_ATTRIBUTS_V2.md` (Jumping Reach, Strength, Balance), règle « de la branche » du propriétaire.
- Lecture (§ 86) : le duel fonctionne (le plus grand gagne environ 68 %, comme sur la branche) mais il est trois fois plus rare que sur la branche (2,6 contre 7,6 par match ; le premier au ballon ne gagne qu'environ 35 %) ; il fait passer des ballons aériens à l'équipe qui défend ; buts en hausse limite regroupée (+ 0,42 [− 0,02 ; + 0,86]), mécanisme non identifié, à suivre au `04b2` ; centres réussis en baisse limite (− 6,6 points).
- Durée : estimée 130 min, réelle environ 150 min (+ 15 %) ; temps machine à part : quatre séries de 50 à 53 min (machine plus lente depuis le redémarrage du 30/11 au matin : un match ≈ 3 min 17 s sur un processus au lieu de 75 s), suite 26 min, mesures 3 × 12 matchs, déterminisme.

## Comments

- 30/11/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ (mineur : ligne 04a2 du registre des durées corrigée au passage) ; clôture VALIDÉ.
  - Réserve A1 (buts + 0,42 [− 0,02 ; + 0,86] sur 100 matchs, limite, mécanisme non identifié) acceptée par le propriétaire : « J'accepte, mesure au 04b2 ». Suivi : au 04b2, buts marqués dans les 10 s après un duel aérien et après une interception aérienne.
  - Réserve A2 (duel trois fois plus rare que sur la branche : l'adversaire est jugé à la hauteur du contact du premier joueur) acceptée par le propriétaire : « J'accepte, ticket à part ». Suivi : `04b3-declenchement-du-duel-aerien.md`.
  - Facultatifs : A3 (gagnant plus grand enregistré en tranche « corps »), A4 (assertion lâche de `test_offside_flagged_opponent_does_not_contest`).
