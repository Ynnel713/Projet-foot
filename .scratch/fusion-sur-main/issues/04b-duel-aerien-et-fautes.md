# 04b: Report du duel aérien et de ses fautes (15b1, 15b2)

**Découpé du 04 le 29/11/2026.**

**What to build:** reporter `v2-realisme/15b1` (duel aérien loyal et retombée, `eb4e7ab`) et `15b2` (fautes du duel aérien, `87c3a01`) : `duel_aerien.py` de la branche réécrit sur `portee` (détente, plafonds, mains) au lieu d'`atteinte`, branché sur la sélection du 04a2. Tests et constantes de la branche repris.

**Blocked by:** 04a2.

**Bloque :** 04c.

**Estimation** (29/11/2026) : analyse 25 min, report 50 min, tests 30 min, intégration 25 min ; total 2 h 10 ; confiance faible. Temps machine à part : série, suite, déterminisme.

**Status:** découpé (30/11/2026, décision du propriétaire : « 04b1 puis 04b2 ») en `04b1` (duel loyal et retombée, mesures reportées du 04a2) et `04b2` (fautes du duel). Règle du duel (30/11/2026) : « Règle de la branche » (la détente entre dans la hauteur effective, sans bonus). Ticket chapeau.

## Acceptance criteria

- [ ] Tests des deux tickets repris et verts ; suite complète au compte attendu
- [ ] Série appariée : duels aériens, issues, fautes aériennes ; comparées aux séries de la branche (§ 79, 80 du patch)
- [ ] Déterminisme à graine fixée

## Comments
