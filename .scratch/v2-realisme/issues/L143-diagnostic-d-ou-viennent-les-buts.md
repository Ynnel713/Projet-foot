# L143: D'où viennent les buts : diagnostic (mesure seule)

**Status:** retiré (17/12/2026) — décision du propriétaire du 17/12/2026, remplacé par le checkpoint de calibration par porte (CAL-01, partie 2) (DEC-080) ; statut précédent : à faire (13/12/2026) ; phase 2, ordre 1 (`L136`).

**Origine :** `L136` : 6,44 buts par match (`L133-apres-100`, PC) pour environ 2,7 au réel ; 19,6 tirs par équipe ; 61 face-à-face par match ; stables du `L98` au `L133`. Décision du propriétaire du 13/12/2026 : défendre avant d'attaquer. Leçon du `52b` : le symptôme (buts) venait d'une autre couche ; diagnostic avant tout correctif.

**Classification :** systémique ; mesure seule, aucun fichier de `v2engine/` (clôture allégée). **Critère d'arrêt :** aucun réglage de volume (règle d'or) ; tout correctif devient un ticket de la phase 2.

**What to build :** pour chaque but et chaque tir de 100 matchs (graines 0 à 99, PC) : origine (contre après récupération, perte dans son tiers, attaque placée, second ballon, centre, coup de pied arrêté, face-à-face), ce que faisait la défense 5 s avant (lignes, distance du défenseur le plus proche, rôle des défenseurs dépassés), et qualité du tir (distance, pression) ; comparaison aux repères réels publiés ; classement des causes par poids, rapprochées des lots de la phase 2 (`L20`, `L23`, `L52`, `L99`, `L93`, `L57`) et de la définition du face-à-face de la sonde (61 par match : à vérifier avant d'en tirer une conclusion). Les lots de la phase 2 sont rangés par poids après ce diagnostic.

**Blocked by :** porte 1 (`L142`). **Bloque :** les autres lots de la phase 2.

## Estimation

Sonde 1 h 30 ; lecture 1 h ; rapport 45 min ; clôture allégée 40 min. **Total 3 h 55**, confiance moyenne. Temps machine : une série de 100 matchs (environ 10 min).

## Comments
