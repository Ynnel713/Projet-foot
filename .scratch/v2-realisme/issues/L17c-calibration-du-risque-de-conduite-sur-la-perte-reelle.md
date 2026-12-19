# L17c: Calibration du risque de conduite sur la perte réelle

**Créé le 07/12/2026** à la clôture du `L17b` (réserve A1 de l'expert, acceptée par le propriétaire avec ce ticket de suivi). **Chantier :** `v2-realisme`. Lot : `L17` (`L17-ballon-au-pied-du-porteur.md`).

**Constat (L17b, 100 matchs, PC) :** les ballons pris entre deux touches (8,45 par match) ne remplacent que 60 % des touches trop longues tirées du `04a` (13,95 par match). Pertes de conduite réelles : 36,2 → 31,4 par match (− 13 %). Tirs par équipe : 16,6 → 17,8 (significatif, déjà au-dessus de la fourchette réelle de 8 à 15, `docs/INDICATEURS_V2.md`). Sous gêne moyenne, la perte réelle ne vaut plus qu'un tiers à la moitié du risque évalué (gêne [0,5 ; 0,7[ : réelle 0,74 %, évaluée ≈ 2,25 %). Tranche gêne ≥ 0,9 : − 4,38 point (accepté au `L17b`, effectif faible).

**What to build:** après `L27` et `L28` (défenseur actif sur la ligne du ballon), remesurer les pertes de conduite réelles par match et l'écart évalué / réelle par tranche de gêne ; si les pertes réelles ne reviennent pas vers 36 par match, recalibrer la part « dépossession » de l'évaluation du risque de conduite (`decision`) sur la perte réelle (option locale, sans toucher à la physique de la touche).

**Blocked by:** `L17b`, `L27`, `L28`.

**Status:** à faire ; **reporté après la calibration** — décision du propriétaire du 17/12/2026 (DEC-082)

## Acceptance criteria

- [ ] Série de 100 matchs (PC) : « conduite : pertes réelles par match » comparée à 36,2 (référence `L17a-apres-100.json`)
- [ ] Écart évalué / réelle par tranche de gêne et de Dribbling sous 3 points, et en valeur relative (réelle / évaluée) entre 0,7 et 1,3 dans les tranches d'effectif suffisant
- [ ] Tirs par équipe ramenés au moins au niveau d'avant le `L17b` (16,6), sans dégrader les passes réussies au-delà du bruit
- [ ] Série avant / après ; suite complète ; déterminisme

## Comments
