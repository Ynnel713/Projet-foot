# 05e: Report des appels dans la surface nourris par les attributs (31d)

**Découpé du 05 le 01/12/2026.**

**What to build:** reporter `v2-realisme/31d` (`bfeaf7d` : les appels du `31b` et du `31c` pilotés par les attributs, chacun dans son rôle existant, sans double comptage ; lecture du centre probable : Anticipation ; moment, zone et intensité de l'appel : Off the Ball ; reprise après un effort : Work Rate ; courbes au registre `scripts/attribute_curves.py` ; `docs/CARTE_ATTRIBUTS_V2.md`), réécrit sur la base (conflits dans `ball_state`, `cerveau`). Constantes et courbes validées par délégation du propriétaire le 01/12/2026, reprises sans changement ; réserve A1 du passage 2 (volume de centres en baisse, suite : `31g`, gelé) reprise au ticket. Série de 50 matchs et relevé de 10 matchs, comparés au § 87 de la branche ; ticket `43d` de la base.

**Blocked by:** `05d`.

**Bloque :** lot 06.

**Estimation** (01/12/2026) : analyse 20 min, report 40 min, tests 25 min, intégration et vérifications 25 min ; total 1 h 50 ; confiance moyenne. Temps machine à part (PC) : série de 50 matchs, relevé de 10 matchs, déterminisme, suite complète.

**Status:** à faire

## Acceptance criteria

- [ ] Tests du `31d` repris et verts (`tests/test_v2engine_appels_surface.py`, attaque de la surface, relevé) ; rayon des attributs conforme à la carte, test de rayon passé, courbes au registre
- [ ] Série appariée et relevé : appels, timing, zones, centres par équipe, centres réussis, buts, tirs, comparés au § 87 de la branche
- [ ] Déterminisme à graine fixée ; suite complète au compte attendu ; ticket `43d` à jour

## Comments
