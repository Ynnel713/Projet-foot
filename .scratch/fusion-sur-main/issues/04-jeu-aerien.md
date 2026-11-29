# 04: Report du jeu aérien

**What to build:** reporter sur la base `v2-realisme/15a` (qui attaque un ballon aérien), `15a4` (maintien du premier désigné, livré sous le numéro `15a2`), `15a3` (sélection transitive), `15b1` (duel aérien loyal et retombée), `15b2` (fautes du duel aérien), `15c1` (choix du geste de la tête), réécrits sur le modèle de la base et conciliés avec `15a1` de main (point d'attaque, le receveur va sous le ballon). Les tickets `15a`, `15a2` de main (découpage différent) et de la branche sont réunis en une seule numérotation, décision du propriétaire avant le code.

**Blocked by:** 01a, 02, 03.

**Bloque :** `v2-realisme/15e` et la suite de la chaîne aérienne.

**Estimation** (29/11/2026, découpage à faire au lancement : 04a sélection 15a à 15a3 conciliée avec 15a1, 04b duel et fautes 15b1 et 15b2, 04c geste de la tête 15c1) : analyse 1 h, report 2 h 30, tests 1 h, intégration et vérifications 40 min ; total 5 h 10 ; confiance faible. Temps machine à part : une série après et une suite complète par sous-lot.

**Status:** à faire

## Acceptance criteria

- [ ] Une seule sélection des joueurs sur ballon aérien (pas deux mécanismes concurrents 15a et 15a1)
- [ ] Tests des six tickets repris et verts ; suite complète au compte attendu
- [ ] Série de 50 matchs avant / après par sous-lot : duels aériens, têtes, fautes aériennes, comparés aux séries livrées sur la branche

## Comments
