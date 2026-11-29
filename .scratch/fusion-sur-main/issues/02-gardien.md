# 02: Report des tickets du gardien

**What to build:** reporter sur la base le code de `v2-realisme/03f` (élan de la frappe pendant la réaction du gardien), `v2-attributs-restants/03b1` (Reflexes, One on Ones), `03b2` (Handling, capter ou repousser), `03b3a` (Rushing Out), `03b3b` (Eccentricity), `03c1` (Kicking), `03c2` (Throwing), dans cet ordre, avec leurs tests. Là où le code de la branche lit `vol.py` ou `atteinte.py`, il est réécrit sur `hauteur.py` et `portee.py` (mains du gardien du `v2-hauteur-ballon/03b` de main), sans second modèle. Rôle des attributs (`docs/CARTE_ATTRIBUTS_V2.md`) repris de la branche.

**Blocked by:** 01a.

**Bloque :** 04.

**Estimation** (29/11/2026, à affiner au lancement, découpage probable en 02a (03f, 03b1, 03b2 : arrêt) et 02b (03b3a, 03b3b, 03c1, 03c2 : sorties et relances)) : analyse 40 min, report 1 h 45, tests 40 min, intégration et vérifications 35 min ; total 3 h 40 ; confiance faible. Temps machine à part : série de départ sur la base (40 min), série après (40 min), suite complète (17 min) par sous-lot.

**Status:** découpé (29/11/2026, à l'ouverture) en `02a` (arrêt : 03f, 03b1, 03b2) et `02b` (sorties et relances : 03b3a, 03b3b, 03c1, 03c2). Ticket chapeau : ne pas l'implémenter tel quel.

**Analyse d'ouverture (29/11/2026)** : les sept tickets ont été codés sur la branche les 22 et 23/11, **avant** son modèle de hauteur (`2e12b9e`) : ils ne lisent ni `vol.py` ni `atteinte.py`. Report par cherry-pick des commits de la branche (`8d7c18e`, `8dbe679`, `2bf4e22`, `e924fb1`, `b90ea8c`, `1659620`, `21837aa`), conflits résolus sur le code de la base. Essai à blanc : conflits dans `match.py` (4), `shooting.py` (1), `gardien.py` (1), `trace.py` (1), deux tests de garde (1 chacun) pour l'arrêt ; `decision.py` (1), `possession.py` (2), `movement.py` (2) pour les relances ; les sorties passent sans conflit de code.

## Acceptance criteria

- [ ] Tests des 7 tickets repris (adaptés au modèle de la base si besoin), verts ; suite complète au compte attendu, mis à jour
- [ ] Série de 50 matchs avant / après : indicateurs du gardien (arrêts, captés / repoussés, sorties, relances courtes / longues) comparés aux séries livrées sur la branche ; écarts expliqués
- [ ] Aucun import de `vol.py` ni d'`atteinte.py` (modèles abandonnés)

## Comments
