# 05b: Report de la règle et du rôle « attaque de la surface », indicateurs et série (31b1, 31b2)

**Découpé du 05 le 01/12/2026.**

**What to build:** reporter `v2-realisme/31b1` (`dc10ef8` : module `v2engine/attaque_surface.py`, sélection par équipe une fois par pas sans tirage, état sur `BallState`, rôle `ATTAQUE_SURFACE` du cerveau, trace des désignations, scènes) et `31b2` (`b2145f9` : comptes du rôle dans `scripts/v2_indicators.py`, `measure_v2.py` et `mesure_centres.py`), réécrits sur la base (conflits dans `ball_state`, `cerveau`, `match`, `trace` et `tests/test_v2engine_relance_a_la_main.py`). Constantes et précisions du `31b` validées sur la branche (30/11/2026), reprises sans changement. Série de 50 matchs avant / après, relevé de 10 matchs, comparés au § 84 de la branche ; tickets `43b`, `43b1`, `43b2` de la base.

**Blocked by:** `05a`.

**Bloque :** `05c`.

**Estimation** (01/12/2026) : analyse 25 min, report 50 min, tests 30 min, intégration et vérifications 25 min ; total 2 h 10 ; confiance moyenne. Au-delà de 2 h : découpage examiné et écarté, le `31b2` ne fait que compter ce que le `31b1` ajoute, et sa série est celle du `31b1`. Temps machine à part (PC) : série « après » de 50 matchs (environ 10 à 17 min ; « avant » : série d'après le `04c`), relevé de 10 matchs, déterminisme, suite complète.

**Status:** à faire

## Acceptance criteria

- [ ] Scènes du `31b1` reprises et vertes (déclenchement, désignés, durée de tenue, ligne haute, plafond des appelants)
- [ ] Série appariée : attaque de la surface (épisodes, simultanés), coéquipiers dans la surface au départ du centre, centres par équipe, centres réussis, buts, tirs, transitions encaissées, comparés au § 84 de la branche
- [ ] Déterminisme à graine fixée ; suite complète au compte attendu ; tickets `43b`, `43b1`, `43b2` à jour

## Comments
