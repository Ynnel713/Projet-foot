# Bande de sanity — Simulafoot V2
Créé le 17/12/2026. Garde-fou de volume, pas critère de porte.
Témoin à chaque CAL-01 et à chaque mesure de branche.

| Indicateur              | Bande acceptable | Réel (réf.) | Mesure actuelle main (post-L43b) |
|-------------------------|------------------|-------------|----------------------------------|
| Buts par match          | 2,3 – 3,2        | ≈ 2,7       | 5,7                              |
| Tirs par équipe         | 11 – 14          | ≈ 12–13     | 18,6                             |
| Tirs cadrés             | 30 – 38 %        | ≈ 33–35 %   | 35 %                             |
| Passes (2 équipes)      | 850 – 1 050      | ≈ 900–1 000 | 1 274                            |
| Passes réussies         | 78 – 87 %        | ≈ 80–85 %   | 84 %                             |
| Centres par équipe      | 10 – 16          | ≈ 12–15     | 4,8                              |
| Corners par match       | 8 – 11           | ≈ 9–10      | 4,6                              |
| Fautes par match        | 20 – 28          | ≈ 22–26     | 23,7                             |
| Hors-jeu par match      | 3 – 5            | ≈ 3–4       | 4,2                              |
| Tacles par match        | 35 – 48          | ≈ 35–45     | 42,8                             |

Règle : un volume hors bande est un témoin, pas un critère de porte.
Il est nommé en dette au tableau des dettes et rappelé au prochain CAL-01.

Cible de calibration retenue le 17/12/2026 : main 5,7 (100 matchs, post-L43b) ; staging 6,02 (100 matchs, DEC-118) → cible 2,7 (écriture corrigée le 18/12/2026, DEC-137). Le 6,44 de L143 est écarté comme artefact.

Il ne bloque ni L142, ni L54, ni L106, ni L144, ni L124 (décision du propriétaire du 17/12/2026, DEC-088).

Baseline staging 17/12/2026, 20 matchs, graines 1–20 (référence de CAL-01, `docs/CAL_01_PROTOCOLE.md`, DEC-090 ; PC, `claude/v2-realisme-staging` 928393f, `.scratch/v2-realisme/mesures/staging-staging-20.json` ; moyenne des 20 matchs de la liste `par match`, tirs cadrés agrégés : 36,5 %) :

| Buts | Tirs / équipe | Tirs cadrés | Passes (2 équipes) | Passes réussies | Centres / équipe | Corners | Fautes | Hors-jeu | Tacles |
|------|---------------|-------------|--------------------|-----------------|------------------|---------|--------|----------|--------|
| 5,1  | 17,4          | 36,3 %      | 1 299              | 83,3 %          | 4,4              | 4,0     | 24,0   | 5,2      | 44,6   |

**Moyenne du build staging (18/12/2026, DEC-118) : 6,02 buts par match** (100 matchs, indices 21 à 120, IC à 95 % [5,54 ; 6,50], PC, `claude/v2-realisme-staging` 8673e2e, même moteur que 928393f ; `.scratch/v2-realisme/mesures/staging-staging-100-indices-21-120-20261218.json`). Autres volumes de cette série : tirs 17,7 par équipe, tirs cadrés 39,1 %, passes 1 290, passes réussies 83,2 %, centres 4,2 par équipe, corners 3,9, fautes 25,1, hors-jeu 4,5, tacles 46,9. Le 5,1 des graines 1 à 20 était un échantillon bas (IC de la série à 100 matchs excluant 5,1) ; il **reste la référence appariée de CAL-01** : une porte rejoue les graines 1 à 20 et se compare graine par graine, pas à la moyenne du build. Les 60 matchs de `SCE-01` (indices 201 à 260) ne sont pas réunis à cette moyenne (décision du propriétaire du 18/12/2026).

CAL-01 est le seul consommateur prévu de cette bande. La bande ne bloque aucune porte.
