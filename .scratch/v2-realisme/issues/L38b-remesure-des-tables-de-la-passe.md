# L38b: Remesure des tables de la passe et calibration de la chance évaluée

**Créé le 06/12/2026** au lancement du lot `L38` (découpage, voir `L38a`). **Chantier :** `v2-realisme`. Ticket d'origine : `23a`.

**What to build:** sur le moteur du `L38a`, remesurer (méthode du `47`, 100 matchs) les tables de coupe (`_CUT_NEAR_PASSER`, `_CUT_ON_PATH`), `UNFORESEEN_CUT`, `_MISS_NOT_LOST` (indexé sur l'écart hors zone plutôt que sur la seule longueur) et la part de rattrapage du receveur ; ajouter une tranche « près du receveur » si le marquage, retiré de l'écart au `L38a`, est sous-compté ; calibrer la chance évaluée sur 7 tranches (méthode du `05e`).

**Acceptance criteria:**
- [ ] Tables remesurées sur 100 matchs, contrôle sur une autre série
- [ ] Chance évaluée calibrée sur 7 tranches : au plus une tranche hors de l'intervalle de confiance à 95 %
- [ ] Série avant / après ; suite complète ; déterminisme

**Blocked by:** `L38a`. **Bloque :** `L39`, `L40`, `L70`, `L80`.

**Status:** à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 20 min |
| Mesures et ajustement | 50 min |
| Développement et tests | 40 min |
| Intégration et documentation | 30 min |
| **Total (travail effectif)** | **2 h 20** |

Confiance : moyenne. Temps machine hors total : séries de 100 matchs (≈ 19 min chacune), suite complète.

## Comments

- 06/12/2026, à la clôture du `L38a` (réserves de l'expert, à reprendre ici) : passes longues réussies 66,0 % (58,7 avant) à confronter au repère réel (50 à 60 %) ; écart chance évaluée / non perdue à ramener sous 0,5 point (1,2 après le `L38a`) ; part du jeu de première (14,7 % des passes) et passes par match (+ 4 %) ; longs ballons du gardien gardés (36,4 %) ; pouvoir discriminant de la zone du receveur (0,8 m/s mal déterminé) ; commentaire périmé `possession.py:129` (`pass_difficulty`) ; test de chute d'un ballon aérien sur le point tiré au niveau de `match`.
