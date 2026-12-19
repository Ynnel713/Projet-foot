# RESERVE-CAL: Réserve : calibration conditionnelle

**Status:** à faire, **conditionnel** (18/12/2026) ; section « Outillage et méthode » ; créé par l'audit de la feuille de route du 18/12/2026, lot 3, sur décision du propriétaire (« Créer RESERVE-CAL (réserve de calibration, 10 h conditionnelles, activable sur GO seulement, comme RESERVE-VIS) ») (DEC-143).

**What to build :** Ligne budgétaire nommée, non allouée, sur le modèle de `RESERVE-VIS` (DEC-111). Elle finance, si elle est activée, un diagnostic de levier manquant, son correctif et la remesure. Rien n'est dépensé sans GO du propriétaire ; chaque ticket financé est noté ici avec sa durée, et la réserve baisse d'autant. Sans activation : 0 h consommée.

**Conditions d'activation (une seule suffit, puis GO du propriétaire) :**
- go/no-go négatif à la porte 5 (`L124`) : buts au-dessus de 4,5 par match au CAL-01 du jour de la porte, qui montre un levier manquant (`docs/CAL_01_PROTOCOLE.md`, section 7, DEC-109 ; DEC-142) ;
- calibration qui échoue à la bande de sanity (`docs/SANITY_BAND.md`) après `L80` à `L82`.

**Contenu si activée :** diagnostic de levier (question actionnable et règle de décision écrites d'avance, DEC-108 point 3) ; correctif à la cause (ticket de comportement, pas de calibration, DEC-109) ; remesure CAL-01.

**Classification :** ligne budgétaire (pas un ticket de travail). **Critère d'arrêt :** réserve épuisée, ou calibration close dans la bande sans activation.

**Blocked by :** aucun ; activation sur GO du propriétaire seulement, après l'une des deux conditions.

## Estimation

**10 h** conditionnelles (décision du propriétaire du 18/12/2026), non consommées tant que la réserve n'est pas activée.

## Acceptance criteria

- [ ] Chaque activation citée (date, condition remplie, GO du propriétaire, ticket, heures)
- [ ] Solde de la réserve tenu à jour au tableau

## Comments

- 18/12/2026, Claude : créé par l'audit de la feuille de route, lot 3 (DEC-143).
