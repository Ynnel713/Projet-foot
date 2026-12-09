# L110: Diagnostic des buts en transition

**Origine :** critère T1 du `L109` non tenu (décision du propriétaire du 09/12/2026 : « Clôturer, ticket transitions »). Après `L108a`, `L108b` et `L109`, la part des buts marqués 15 s ou moins après une récupération reste à 35,8 % (2,26 sur 6,31 par match, série `L109-apres-100`), contre environ 30 % sur `main` (1,75 sur 5,80). Repère du propriétaire : sous 30 %. Une fatigue plus juste fait baisser les buts mais pas la part des contres : leur cause n'est probablement pas la fraîcheur des attaquants.

**What to build :** une sonde, sans changement du moteur, qui décompose les buts en transition : lieu de la récupération et du tir, durée et nombre de passes du contre, nombre de défenseurs derrière le ballon à la récupération et au tir, qui manquait (poste, rôle du cerveau, distance à sa place, allure de repli), vitesse des porteurs et des receveurs ; comparée sur les mêmes graines entre `main` et l'état actuel. Conclusion attendue : la part due au bloc qui se reforme mal (`L98`), à la bascule disparate à la perte (`L105`), au repli (`L108b`) ou à autre chose, et les tickets à corriger ou à créer.

**Blocked by :** `L109`.

**Status:** à faire

## Estimation

2 h 30 de travail effectif (analyse 30 min, sonde 1 h, lecture des cas et synthèse 45 min, documentation 15 min). Confiance : moyenne. Temps machine à part : deux sondes de 12 à 30 matchs.

## Acceptance criteria

- [ ] Décomposition chiffrée des buts en transition (au moins 30 matchs par état), `main` contre état actuel
- [ ] Cause principale identifiée avec chiffres, tickets correcteurs désignés ou créés
- [ ] Aucun changement du moteur

## Comments
