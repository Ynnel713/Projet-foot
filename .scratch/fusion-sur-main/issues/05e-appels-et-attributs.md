# 05e: Report des appels dans la surface nourris par les attributs (31d)

**Découpé du 05 le 01/12/2026.**

**What to build:** reporter `v2-realisme/31d` (`bfeaf7d` : les appels du `31b` et du `31c` pilotés par les attributs, chacun dans son rôle existant, sans double comptage ; lecture du centre probable : Anticipation ; moment, zone et intensité de l'appel : Off the Ball ; reprise après un effort : Work Rate ; courbes au registre `scripts/attribute_curves.py` ; `docs/CARTE_ATTRIBUTS_V2.md`), réécrit sur la base (conflits dans `ball_state`, `cerveau`). Constantes et courbes validées par délégation du propriétaire le 01/12/2026, reprises sans changement ; réserve A1 du passage 2 (volume de centres en baisse, suite : `31g`, gelé) reprise au ticket. Série de 50 matchs et relevé de 10 matchs, comparés au § 87 de la branche ; ticket `43d` de la base.

**Blocked by:** `05d`.

**Bloque :** lot 06.

**Estimation** (01/12/2026) : analyse 20 min, report 40 min, tests 25 min, intégration et vérifications 25 min ; total 1 h 50 ; confiance moyenne. Temps machine à part (PC) : série de 50 matchs, relevé de 10 matchs, déterminisme, suite complète.

**Status:** livré (01/12/2026), validé expert + QC

## Acceptance criteria

- [x] Tests du `31d` repris et verts (`tests/test_v2engine_appels_surface.py`, 11 tests, attaque de la surface, relevé) ; rayon des attributs conforme à la carte (`docs/CARTE_ATTRIBUTS_V2.md` : Work Rate, Off the Ball, Anticipation), `tests/test_v2engine_rayon_attributs.py` passé (23), courbes au registre `scripts/attribute_curves.py`
- [x] Série appariée et relevé : appels, timing, zones, centres par équipe, centres réussis, buts, tirs, comparés au § 87 de la branche — `docs/INDICATEURS_V2.md` § 94 : vitesse au départ du centre 2,34 → 3,67 m/s (branche 3,56 → 3,81) ; centres réussis 15,1 → 21,8 % (significatif ; branche 22,6 → 21,0) ; centres par équipe 2,99 → 3,57 (significatif ; en baisse sur la branche, 3,89 → 3,34) ; zones occupées au départ du centre 0,94 → 0,77 ; buts, tirs, têtes dans le bruit ; hors-jeu et buts en transition revenus au niveau d'avant le `05d`
- [x] Déterminisme à graine fixée ; suite complète au compte attendu ; ticket `43d` à jour — voir Résultats

## Résultats (01/12/2026)

- Code : `bfeaf7d` appliqué ; conflits d'imports dans `attaque_surface` (`receiving_point` de la base gardé, `success_probability` et `effective_rating` ajoutés) et `cerveau` (`reaction_delay_s`, `cross_coming`, `staging_spot` ajoutés aux imports de la base) ; trois lignes de `docs/CARTE_ATTRIBUTS_V2.md` (Work Rate, Off the Ball ; Anticipation appliquée sans conflit) : ajouts de la branche reportés mot pour mot sur le texte de la base, numéro `43d`. Aucune adaptation du code ; aucun test adapté.
- Série (PC, 50 matchs) : « avant » `05d-apres.json` (banc inchangé par ce ticket) ; comparaison `.scratch/fusion-sur-main/mesures/05e-comparaison.txt`, valeurs absolues `05d-apres-agrege.json` et `05e-apres-agrege.json`. Relevés de 10 matchs : `05e-releve.txt` et `.json` ; « avant » `05e-releve-avant.txt` (script de ce ticket dans un worktree de `c11a3fa`, moteur d'avant ; il retrouve le relevé du `05d` : 2,65 centres par équipe, zones 0,94). § 94.
- Réserve A1 du `05d` re-mesurée : centres réussis 15,1 → 21,8 %, buts en transition 2,44 → 1,96, hors-jeu 2,13 → 1,72.
- Ticket `43g` (valeur du centre pour les coureurs qui arrivent, créé sur la branche au `31d`) repris sur la base, à faire, gelé jusqu'à la fin de la fusion.
- Déterminisme (PC) : matchs 0 et 1 (90 min) joués deux fois, empreintes identiques (`c83754a9407f7b38`, `b4f81c2a6d852d69`).
- Suite complète (PC, 13 min 34) : 3 828 passés, 0 échec, 5 ignorés (NLG), 14 désélectionnés, soit 3 816 + 12 (11 appels dans la surface, 1 relevé).
- Durée : estimée 1 h 50 ; réelle environ 1 h 20, non chronométrée (analyse 15, report 25, tests 10, intégration et vérifications 30) ; écart − 27 %. Temps machine à part : série 50 matchs, deux relevés, déterminisme, suite 13,6 min.

## Comments

- 01/12/2026, passage 1 : expert APPROVED (empreinte `74cbe143…`), sans anomalie bloquante ; QC VALIDÉ ; clôture VALIDÉ.
  - Facultatif (expert) : A1, zones occupées à l'arrivée du centre 0,72 → 0,62 (dans le bruit, 52 centres), à reprendre au `43f` ; A2, colonne « Ne pilote pas » de Work Rate dans la carte des attributs à nuancer (« sauf la reprise après un effort, `43d` ») ; A3, `self_team` public, `cross_coming` ne filtre pas `box_restart_taker` (sans effet mesurable).
  - À surveiller (`43f`, `43g`) : volume de centres en hausse sur la base, en baisse sur la branche ; coureurs en attente hors de la surface comme cibles du centreur.
