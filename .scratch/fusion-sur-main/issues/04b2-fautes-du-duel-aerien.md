# 04b2: Fautes du duel aérien (15b2 de la branche)

**Découpé du 04b le 30/11/2026** (décision du propriétaire : « 04b1 puis 04b2 »).

**What to build:** reporter `v2-realisme/15b2` (branche, `87c3a01`) sur la base, au-dessus du 04b1 : épaule contre épaule (0,10 × faute d'un tacle, fautif possible : le gagnant du contact), par derrière (0,50, plus de 120° du cap de la victime), bascule (0,80, adversaire collé qui n'atteint pas le ballon) ; prudence de surface ; coup franc ou penalty immédiat, gravité propre (20 % jaune, 1 % rouge). Constantes de la branche validées le 24/11/2026.

**Blocked by:** 04b1.

**Bloque :** 04c.

**Estimation** (30/11/2026) : analyse 10 min, développement 30 min, tests 20 min, intégration et vérifications 25 min ; total 1 h 25 ; confiance moyenne. Temps machine à part : série, suite, déterminisme.

**Status:** à faire

## Acceptance criteria

- [ ] Tests du `15b2` repris et verts (`tests/test_v2engine_fautes_aeriennes.py`) ; suite complète au compte attendu
- [ ] Série appariée : fautes aériennes par match et par situation, comparées à la branche (§ 80 du patch : 0,78 par match) ; buts, tirs, fautes
- [ ] Déterminisme à graine fixée

## Comments
