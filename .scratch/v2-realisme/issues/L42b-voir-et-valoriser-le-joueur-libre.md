# L42b: Joueur libre : voir et valoriser le joueur libre

**Découpé du lot `L42` le 08/12/2026.** Détail d'origine : `30b-voir-et-valoriser-le-joueur-libre.md`. Change le jeu : une série avant/après par changement de comportement, chacun figé avant le suivant.

**What to build :** voir le ticket `30b`, dans l'ordre recommandé par le `L42a` (rapport du 08/12/2026) : 1) valeur de l'espace devant le receveur libre (cause n° 1 des options ignorées, 42 %) ; 2) repérage d'un coéquipier libre au-delà de la portée, chance croissante avec Vision (cause n° 2, 35 %) ; 3) zone saturée relue, saturation partagée avec `v2-collectif/15d` (recommandation : 3 adversaires perçus ou plus à 9 m, `bloc.FREE_M`).

**Constantes à proposer avant le code :** poids de l'espace devant le receveur, chance de repérage hors portée selon Vision, saturation (rayon, nombre). Cibles proposées par le `L42a` : option évidente jouée de 20 à au moins 30 % ; passes de plus de 30 m de la tranche Vision 46 à 64 de 0,8 à au moins 4 % des passes ; options ignorées par décision au moins 0,15 plus bas à Vision 75 qu'à 40 ; pertes dans les 5 s pas plus élevées.

**Blocked by :** `L42a`.

**Bloque :** `L43`, `L80`, `v2-collectif/15d`.

**Status:** à faire

## Estimation

`30b` : 2 h 15 (confiance faible), à reprendre au lancement.

## Acceptance criteria

Ceux du ticket `30b`, chiffrés au lancement avec les cibles ci-dessus.

## Comments
