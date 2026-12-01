# 05d: Report des cibles de course dans la surface (31c)

**Découpé du 05 le 01/12/2026.**

**What to build:** reporter `v2-realisme/31c` (`ea76421` : chaque attaquant déclenché reçoit une zone distincte selon le côté du ballon, premier poteau, second poteau, point de penalty, lisière ; relevé des zones), réécrit sur la base (conflit dans `cerveau`). Constantes validées par délégation du propriétaire le 01/12/2026, reprises sans changement ; réserve A1 de la branche (buts par match en hausse, suivi au `31f` / `43f`) reprise au ticket. Série de 50 matchs et relevé de 10 matchs, comparés au § 86 de la branche ; ticket `43c` de la base.

**Blocked by:** `05c`.

**Bloque :** `05e`.

**Estimation** (01/12/2026) : analyse 15 min, report 30 min, tests 20 min, intégration et vérifications 20 min ; total 1 h 25 ; confiance moyenne. Temps machine à part (PC) : série de 50 matchs, relevé de 10 matchs, déterminisme, suite complète.

**Status:** à faire

## Acceptance criteria

- [ ] Scènes du `31c` reprises et vertes (zones distinctes, une par joueur, côté du ballon)
- [ ] Série appariée et relevé : zones occupées au départ du centre, centres réussis, buts, tirs, comparés au § 86 de la branche
- [ ] Déterminisme à graine fixée ; suite complète au compte attendu ; ticket `43c` à jour

## Comments
