# 02: Report des tickets du gardien

**What to build:** reporter sur la base le code de `v2-realisme/03f` (élan de la frappe pendant la réaction du gardien), `v2-attributs-restants/03b1` (Reflexes, One on Ones), `03b2` (Handling, capter ou repousser), `03b3a` (Rushing Out), `03b3b` (Eccentricity), `03c1` (Kicking), `03c2` (Throwing), dans cet ordre, avec leurs tests. Là où le code de la branche lit `vol.py` ou `atteinte.py`, il est réécrit sur `hauteur.py` et `portee.py` (mains du gardien du `v2-hauteur-ballon/03b` de main), sans second modèle. Rôle des attributs (`docs/CARTE_ATTRIBUTS_V2.md`) repris de la branche.

**Blocked by:** 01a.

**Bloque :** 04.

**Estimation** (29/11/2026, à affiner au lancement, découpage probable en 02a (03f, 03b1, 03b2 : arrêt) et 02b (03b3a, 03b3b, 03c1, 03c2 : sorties et relances)) : analyse 40 min, report 1 h 45, tests 40 min, intégration et vérifications 35 min ; total 3 h 40 ; confiance faible. Temps machine à part : série de départ sur la base (40 min), série après (40 min), suite complète (17 min) par sous-lot.

**Status:** à faire

## Acceptance criteria

- [ ] Tests des 7 tickets repris (adaptés au modèle de la base si besoin), verts ; suite complète au compte attendu, mis à jour
- [ ] Série de 50 matchs avant / après : indicateurs du gardien (arrêts, captés / repoussés, sorties, relances courtes / longues) comparés aux séries livrées sur la branche ; écarts expliqués
- [ ] Aucun import de `vol.py` ni d'`atteinte.py` (modèles abandonnés)

## Comments
