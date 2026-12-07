# 04d2: Vitesse de conduite selon Dribbling, visible en match

**Créé le 07/12/2026** à la clôture du `L17a` (réserve A2 de l'expert, ticket de suivi demandé). **Chantier :** `v2-realisme`. **Priorité :** P2. **Catégorie :** physique.

**Constat mesuré :** sur 100 matchs (PC, 07/12/2026, `.scratch/v2-realisme/mesures/L17a-avant-100.json` et `L17a-apres-100.json`), le porteur en conduite court à 0,32 de sa vitesse max en moyenne, dans toutes les tranches de Dribbling (< 40, 40-55, 55-70, ≥ 70), avant comme après le `L17a`. Le `04d` voulait 0,80 (Dribbling 11) à 0,90 (99) sans adversaire à 5 m (`decision.dribble_speed_factor`) : l'écart entre dribbleurs ne se voit pas en match, noyé par les départs arrêtés après la réception, la gêne et le freinage d'arrivée au point de conduite (`DRIBBLE_STEP_M` à `DRIBBLE_REACH_M`).

**What to build:** analyser d'où vient la vitesse moyenne de 0,32 (part du temps de conduite en montée en vitesse, en freinage d'arrivée, sous gêne), puis proposer au propriétaire de quoi rendre visible l'écart voulu par le `04d` (par exemple, un point de conduite au-delà de l'espace libre pour ne pas freiner avant la décision suivante), sans changer la vitesse max (Pace).

**Blocked by:** aucun. **Bloque :** rien.

**Status:** à faire

## Acceptance criteria

- [ ] Décomposition mesurée du temps de conduite (accélération, croisière, freinage, gêne)
- [ ] Constantes proposées au propriétaire avant le code
- [ ] Indicateur `conduite au pied, … : part de la vitesse max` croissant avec Dribbling sur 100 matchs (PC)
- [ ] Série avant/après ; suite complète ; déterminisme

## Comments
