# L166: Diagnostic des demi-tours du gardien en sortie

**Status:** à faire (17/12/2026) ; **rangé après la calibration** (DEC-082, aligné sur le tableau le 18/12/2026, DEC-147) ; placé à l'origine en phase 1, ajouté à la fin, avant la porte 1 (`L142`) (règle 2) ; réserve A1 de l'expert au `L163`, acceptée par le propriétaire : « GO, j'accepte la réserve A1, clôture le L163 » ; **reporté après la calibration** — décision du propriétaire du 17/12/2026 (DEC-082)

**Origine :** depuis le temps d'arrivée commun (`L163`, `movement.time_to_reach_s`), les demi-tours du gardien en sortie passent de 0,22 à 0,58 par match (3,3 % -> 8,9 % des sorties ; 100 matchs appariés, PC, `L163-avant-100.log` et `L163-apres2-100.log`, lignes 73-74) ; sorties par match et face-à-face inchangés. À l'écran : un gardien qui sort à la rencontre d'un adversaire puis rebrousse chemin, environ une fois tous les deux matchs.

**What to build :** diagnostic sans code moteur d'abord (méthode du 10/12/2026) : à chaque demi-tour, qui gagne la course selon `gardien` (lignes 310-354, `contact`, `race`, `ABANDON_LEAD_S`) au départ et à l'abandon ; cause : rival déjà lancé (son élan est désormais compté et son estimation baisse pendant la sortie), gardien déjà engagé, ou décision de sortir prise sur une course déjà perdue. Correction à la cause seulement, dans un ticket rangé selon sa phase ; jamais de marge ni de retouche d'`ABANDON_LEAD_S` comme rustine.

**Classification :** diagnostic (mesure seule) ; la correction éventuelle sera classée au lancement. **Critère d'arrêt :** cause établie sur un échantillon de demi-tours (au moins 30), ou retour au propriétaire.

**Blocked by :** `L163` (livré), `L82` et `VIS-07` (phase « Après la calibration »). **Bloque :** aucun lot (ne bloque plus la porte 1 depuis son report, DEC-082).

## Estimation

≈ 1 h 30 (sonde 45 min, lecture 30 min, rapport 15 min), confiance moyenne. Temps machine à part : une sonde de 100 matchs.

## Acceptance criteria

- [ ] Sonde en lecture seule ; demi-tours classés par cause, chiffres par cause
- [ ] Proposition de correction à la cause (ticket rangé), ou conclusion « comportement voulu » soumise au propriétaire
- [ ] Durée réelle relevée

## Comments

- 17/12/2026, Claude : créé à la clôture du `L163` (réserve A1 de l'expert).
