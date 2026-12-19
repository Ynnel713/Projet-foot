# 11: Expression des styles selon les consignes du coach et le score

**Chantier :** `v2-styles-joueurs`. **Priorité :** P1 (c'est ce qui fait la richesse voulue par le propriétaire). **Catégorie :** comportement.

**Status:** ouvert (05/12/2026, chantier validé par le propriétaire) ; **reporté après la calibration** — décision du propriétaire du 17/12/2026 (DEC-082)

**Catalogue redéfini par le propriétaire le 05/12/2026** (19 styles, qui est le joueur et non une consigne d'équipe, `spec.md`) : ce ticket est mis à jour en conséquence.

**En clair :** un même style ne joue pas pareil dans toutes les situations. Avec un coach défensif, le piston monte moins haut ; avec un coach offensif, le box to box arrive plus souvent dans la surface. Mené au score en fin de match, les styles offensifs se projettent davantage ; quand l'équipe mène, le latéral défensif et la sentinelle restent encore plus bas. Le style donne la direction, le contexte en règle l'ampleur. Un Pivot reste un Pivot, qu'il soit dans une équipe qui presse ou qui défend bas (propriétaire, 05/12/2026) : le contexte module, il ne change pas le style.

**What to build :**
- Un **coefficient d'expression** par joueur (1 = neutre), multiplié par l'intensité propre du style (ticket 01), appliqué aux décalages de place et aux préférences du style : produit des leviers des consignes de la phase (`consignes.py`, `13j`) et de l'état du match (score, minute), borné (bornes **à proposer**, idée : 0,6 à 1,4).
- Table style × levier : quels styles suivent quel levier (un levier « projection » pousse piston, box to box, mezzala ; un levier « prudence » retient latéral défensif, sentinelle, défenseur de zone). Constantes **à proposer** avant le code.
- Le score : brancher sur la gestion du score du coach (`v2-coach-et-gestion-de-match/L78`) plutôt que d'en créer une seconde ; Determination reste l'attribut de l'effort quand l'équipe est menée (R3, pas de double comptage).

## Acceptance criteria
- [ ] Série appariée, même équipe, coach défensif contre coach offensif : hauteur moyenne du piston et entrées dans la surface du box to box différentes dans le sens attendu (seuils posés au lancement)
- [ ] Série scénarisée : équipe menée de deux buts à la 70e, projection des styles offensifs supérieure au début de match
- [ ] Série avant/après 100 matchs sur l'effet global ; déterminisme ; suite complète

## Estimation
Analyse 1 h, développement 1 h 30, tests 45 min, vérifications 30 min. **Total 3 h 45.** Confiance faible (dépend des lots du coach). Temps machine : trois séries de 100 matchs.

**Blocked by :** 02, 05 à 10 ; `v2-realisme/L08` à `L12` (leviers des styles du coach) ; `v2-coach-et-gestion-de-match/L78` pour le score.

## Comments
