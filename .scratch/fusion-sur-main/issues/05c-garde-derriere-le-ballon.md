# 05c: Report de la garde derrière le ballon pendant l'attaque de la surface (31e)

**Découpé du 05 le 01/12/2026.**

**What to build:** reporter `v2-realisme/31e` (`24bf12a` : pendant l'attaque de la surface, joueurs de champ gardés derrière le ballon, qui ne montent pas dans la surface et couvrent les attaquants adverses restés haut ; indicateurs), réécrit sur la base (conflits dans `ball_state`, `cerveau`, `match`). Constantes validées par délégation du propriétaire le 30/11/2026, reprises sans changement ; réserves A1 à A3 acceptées sur la branche, reprises au ticket. Série de 50 matchs avant / après, comparée au § 85 de la branche ; ticket `43e` de la base.

**Blocked by:** `05b`.

**Bloque :** `05d`.

**Estimation** (01/12/2026) : analyse 20 min, report 35 min, tests 20 min, intégration et vérifications 20 min ; total 1 h 35 ; confiance moyenne. Temps machine à part (PC) : série de 50 matchs, déterminisme, suite complète.

**Status:** livré (01/12/2026), validé expert + QC (réserves A1 et A2 acceptées par le propriétaire)

## Acceptance criteria

- [x] Tests du `31e` repris et verts (`tests/test_v2engine_garde_surface.py`, indicateurs)
- [x] Série appariée : gardés derrière le ballon, transitions et buts encaissés après une attaque de la surface, buts, tirs, comparés au § 85 de la branche — `docs/INDICATEURS_V2.md` § 92 : joueurs côté but de l'adversaire le plus avancé 1,60 → 2,14 (branche 1,64 → 2,16), instants sous deux couvrants 54,7 → 30,2 % (53,9 → 29,6) ; buts en transition 1,80 → 1,80 ; buts et tirs encaissés après un centre : 0 ; buts, centres, tirs dans le bruit ; tirs de contre après récupération dans son camp 0,76 → 1,36 (significatif, petits nombres, à surveiller)
- [x] Déterminisme à graine fixée ; suite complète au compte attendu ; ticket `43e` à jour — voir Résultats

## Résultats (01/12/2026)

- Code : `24bf12a` appliqué ; conflits (imports de `ball_state`, `cerveau`, `match`, ligne Teamwork de `docs/CARTE_ATTRIBUTS_V2.md`) résolus en gardant la base et en ajoutant la garde (`BoxGuard`, `guard_place`, `select_box_guard`, rôle `GARDE`, ajout à la ligne Teamwork). Scripts et tests (`v2_indicators`, `measure_v2`, `test_v2_indicators`, `test_v2engine_garde_surface`, `scenes`) appliqués sans conflit ; aucune adaptation du code.
- Un test adapté : `tests/test_mesure_centres.py::test_probe_leaves_the_match_unchanged` joue 5 min au lieu de 3 (depuis la garde, les 3 premières minutes du match 0 n'ont plus d'entrée dans la zone ; 5 min en ont 3) ; ce qu'il vérifie est inchangé.
- Série (PC, 50 matchs) : « avant » rejouée dans un worktree de `30433c6` avec le banc de ce ticket (indicateurs de la garde), elle retrouve le § 91 (centres 2,41, buts 5,14) ; « après » sur l'état du ticket ; comparaison `.scratch/fusion-sur-main/mesures/05c-comparaison.txt`, valeurs absolues `05c-avant-agrege.json` et `05c-apres-agrege.json`. § 92.
- Déterminisme (PC) : matchs 0 et 1 (90 min) joués deux fois, empreintes identiques (`7ec492fe2b94c335`, `f98ac30fdc6257a3`).
- Suite complète (PC, 14 min 47) : 3 810 passés, 1 échec (`test_probe_leaves_the_match_unchanged`, ci-dessus), 5 ignorés (NLG), 14 désélectionnés ; après la correction (fichier de test seul), `tests/test_mesure_centres.py` : 6 passés ; état final 3 811 passés, soit 3 803 + 8 (7 tests de la garde, 1 indicateur).
- Ticket `43e` de la base repris de la branche (note de report) ; `docs/PLAN_V2.md`.
- Durée : estimée 1 h 35 ; réelle environ 1 h 15, non chronométrée (analyse 15, report 15, tests 15, intégration et vérifications 30) ; écart − 21 %. Temps machine à part : deux séries de 50 matchs (la série « avant » rejouée pour les indicateurs nouveaux), déterminisme, suite 14,8 min.

## Comments

- 01/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS (empreinte `ca116b3f…`) ; QC VALIDÉ ; clôture VALIDÉ, réserves acceptées.
  - A1 (réserve) : tirs de contre après récupération dans son camp 0,76 → 1,36 (significatif, propre à la base, petits nombres) ; à re-mesurer au `05d` et au `43f`, ventilé par équipe et par origine de la récupération si l'écart persiste.
  - A2 (réserve, reprise de la branche) : « tirs et buts encaissés après un centre » nuls, non expliqués ; diagnostic dû avant le `43f` (avec la scène « contre après un dégagement »).
  - A3 (facultatif) : `guard_place` lit la position réelle de l'adversaire, pas la position perçue ; au `09g`. A4 (facultatif) : docstring de `guard_place`, « chaque » défenseur de la garde ; au prochain passage sur le module.
  - Réserves acceptées par le propriétaire le 01/12/2026, en début de session : « Je valide toutes tes recommandations et avis dexpert donc enchaine les sans me solliciter ».
  - QC, non bloquant : suite non relancée entièrement après la correction du seul fichier de test (rejoué : 6 passés).
