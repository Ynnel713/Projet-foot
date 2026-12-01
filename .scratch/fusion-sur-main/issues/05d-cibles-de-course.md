# 05d: Report des cibles de course dans la surface (31c)

**Découpé du 05 le 01/12/2026.**

**What to build:** reporter `v2-realisme/31c` (`ea76421` : chaque attaquant déclenché reçoit une zone distincte selon le côté du ballon, premier poteau, second poteau, point de penalty, lisière ; relevé des zones), réécrit sur la base (conflit dans `cerveau`). Constantes validées par délégation du propriétaire le 01/12/2026, reprises sans changement ; réserve A1 de la branche (buts par match en hausse, suivi au `31f` / `43f`) reprise au ticket. Série de 50 matchs et relevé de 10 matchs, comparés au § 86 de la branche ; ticket `43c` de la base.

**Blocked by:** `05c`.

**Bloque :** `05e`.

**Estimation** (01/12/2026) : analyse 15 min, report 30 min, tests 20 min, intégration et vérifications 20 min ; total 1 h 25 ; confiance moyenne. Temps machine à part (PC) : série de 50 matchs, relevé de 10 matchs, déterminisme, suite complète.

**Status:** livré (01/12/2026), validé expert + QC (réserve A1 acceptée par le propriétaire)

## Acceptance criteria

- [x] Scènes du `31c` reprises et vertes (zones distinctes, une par joueur, côté du ballon)
- [x] Série appariée et relevé : zones occupées au départ du centre, centres réussis, buts, tirs, comparés au § 86 de la branche — `docs/INDICATEURS_V2.md` § 93 : zones occupées 0,42 → 0,94 (branche 0,38 → 0,66) ; centres par équipe 2,48 → 2,99 (significatif) ; centres réussis 23 → 15 % (significatif, dans le bruit sur la branche) ; buts 5,22 → 5,58 (dans le bruit ; + 1,1 significatif sur la branche) ; tirs dans le bruit ; hors-jeu (+ 0,44) et buts en transition (+ 0,64) en hausse significative de peu
- [x] Déterminisme à graine fixée ; suite complète au compte attendu ; ticket `43c` à jour — voir Résultats

## Résultats (01/12/2026)

- Code : `ea76421` appliqué ; un conflit (import de `cerveau` : `guard_place, zone_spot` sur la base, `box_target` retiré) ; aucune adaptation du code.
- Un test adapté : `tests/test_mesure_centres.py::test_probe_leaves_the_match_unchanged` joue 8 min au lieu de 5 (depuis les cibles de course, 5 min du match 0 n'ont plus d'entrée dans la zone ; 8 min en ont 6, comme les autres tests du fichier) ; ce qu'il vérifie est inchangé.
- Série (PC, 50 matchs) : « avant » `05c-apres.json` (banc inchangé par ce ticket) ; comparaison `.scratch/fusion-sur-main/mesures/05d-comparaison.txt`, valeurs absolues `05c-apres-agrege.json` et `05d-apres-agrege.json`. Relevé de 10 matchs `05d-releve.txt` et `.json` (2,0 min) ; relevé « avant » `05d-releve-avant.txt` dans un worktree de `3af1f4f` (script de ce ticket ; noms et points des zones ajoutés au module du worktree pour la mesure seulement, jeu inchangé). § 93.
- Réserve A1 du `05c` re-mesurée : tirs de contre après récupération dans son camp 1,36 → 1,12, dans le bruit.
- Déterminisme (PC) : matchs 0 et 1 (90 min) joués deux fois, empreintes identiques (`11e6f72b801d928e`, `bbbf41a232e729a8`).
- Suite complète (PC, 14 min 10) : 3 816 passés, 0 échec, 5 ignorés (NLG), 14 désélectionnés, soit 3 811 + 5 (4 scènes des zones, 1 relevé).
- Ticket `43c` de la base repris de la branche (note de report) ; `docs/PLAN_V2.md`.
- Durée : estimée 1 h 25 ; réelle environ 1 h 10, non chronométrée (analyse 10, report 10, tests 15, intégration et vérifications 35 dont le relevé « avant ») ; écart − 18 %. Temps machine à part : série 50 matchs, deux relevés de 10 matchs, déterminisme, suite 14,2 min.

## Comments

- 01/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS (empreinte `d8c48c1e…`) ; QC VALIDÉ ; clôture VALIDÉ, réserve acceptée.
  - A1 (réserve) : centres réussis 23,0 → 15,1 % (significatif, sous le repère réel de 20 à 25 %) et buts en transition 1,80 → 2,44 (significatif) ; à re-mesurer au `05e` et au `43f`, sans prendre 15 % comme référence intermédiaire ; hors-jeu à suivre aussi.
  - A2 (facultatif) : les zones suivent le côté du centreur s'il change de côté sans fin du déclenchement ; à observer à l'écran.
  - Réserve acceptée par le propriétaire le 01/12/2026, en début de session : « Je valide toutes tes recommandations et avis dexpert donc enchaine les sans me solliciter ».
