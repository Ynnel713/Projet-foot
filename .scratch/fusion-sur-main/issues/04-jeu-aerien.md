# 04: Report du jeu aérien

**What to build:** reporter sur la base `v2-realisme/15a` (qui attaque un ballon aérien), `15a4` (maintien du premier désigné, livré sous le numéro `15a2`), `15a3` (sélection transitive), `15b1` (duel aérien loyal et retombée), `15b2` (fautes du duel aérien), `15c1` (choix du geste de la tête), réécrits sur le modèle de la base et conciliés avec `15a1` de main (point d'attaque, le receveur va sous le ballon). Les tickets `15a`, `15a2` de main (découpage différent) et de la branche sont réunis en une seule numérotation, décision du propriétaire avant le code.

**Blocked by:** 01a, 02, 03.

**Repris de la clôture du 03 (29/11/2026, réserve A1 acceptée par le propriétaire : « Corriger au ticket 04 »)** : au début de ce ticket, le receveur visé d'un centre du jeu dans la surface garde sa tête comme sur un centre de coup de pied arrêté (option 2 du `v2-realisme/15a1`, décision du 28/11/2026) : `ball.set_piece_cross` vrai aussi pour un centre du jeu (`match._execute`), scène de test, série appariée.

**Bloque :** `v2-realisme/15e` et la suite de la chaîne aérienne.

**Estimation** (29/11/2026, découpage à faire au lancement : 04a sélection 15a à 15a3 conciliée avec 15a1, 04b duel et fautes 15b1 et 15b2, 04c geste de la tête 15c1) : analyse 1 h, report 2 h 30, tests 1 h, intégration et vérifications 40 min ; total 5 h 10 ; confiance faible. Temps machine à part : une série après et une suite complète par sous-lot.

**Status:** découpé (29/11/2026, décisions du propriétaire : « Règle de main », « Oui, 04a puis 04b, 04c », « 04a1 puis 04a2 ») en `04a1` (préalables du 15a2 de main), `04a2` (sélection), `04b` (duel aérien et fautes), `04c` (geste de la tête). Ticket chapeau.

**Analyse d'ouverture (29/11/2026)** : le point de contact par joueur existe déjà sur la base (`anticipation.aerial_attack_point`, `v2-realisme/15a1`). Sélection : deux jeux de règles validés par le propriétaire, branche (15a, 15a4, 15a3 : recalcul à chaque instant, maintien 0,3 s, second à 1 s au plus du premier) et main (15a, 15a2 : sélection au départ du ballon, stable jusqu'au premier contact, second = mieux placé à temps) ; **décision du 29/11/2026 : « Règle de main »** ; 15a4 et 15a3 de la branche sans objet (ils corrigeaient l'instabilité du recalcul). Duel aérien, fautes et geste de la tête (15b1, 15b2, 15c1) : réécriture de `atteinte.py` (branche) sur `portee.py` (base).

## Acceptance criteria

- [ ] Une seule sélection des joueurs sur ballon aérien (pas deux mécanismes concurrents 15a et 15a1)
- [ ] Tests des six tickets repris et verts ; suite complète au compte attendu
- [ ] Série de 50 matchs avant / après par sous-lot : duels aériens, têtes, fautes aériennes, comparés aux séries livrées sur la branche

## Comments
