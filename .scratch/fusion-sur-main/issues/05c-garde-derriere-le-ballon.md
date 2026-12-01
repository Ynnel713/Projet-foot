# 05c: Report de la garde derrière le ballon pendant l'attaque de la surface (31e)

**Découpé du 05 le 01/12/2026.**

**What to build:** reporter `v2-realisme/31e` (`24bf12a` : pendant l'attaque de la surface, joueurs de champ gardés derrière le ballon, qui ne montent pas dans la surface et couvrent les attaquants adverses restés haut ; indicateurs), réécrit sur la base (conflits dans `ball_state`, `cerveau`, `match`). Constantes validées par délégation du propriétaire le 30/11/2026, reprises sans changement ; réserves A1 à A3 acceptées sur la branche, reprises au ticket. Série de 50 matchs avant / après, comparée au § 85 de la branche ; ticket `43e` de la base.

**Blocked by:** `05b`.

**Bloque :** `05d`.

**Estimation** (01/12/2026) : analyse 20 min, report 35 min, tests 20 min, intégration et vérifications 20 min ; total 1 h 35 ; confiance moyenne. Temps machine à part (PC) : série de 50 matchs, déterminisme, suite complète.

**Status:** à faire

## Acceptance criteria

- [ ] Tests du `31e` repris et verts (`tests/test_v2engine_garde_surface.py`, indicateurs)
- [ ] Série appariée : gardés derrière le ballon, transitions et buts encaissés après une attaque de la surface, buts, tirs, comparés au § 85 de la branche
- [ ] Déterminisme à graine fixée ; suite complète au compte attendu ; ticket `43e` à jour

## Comments
