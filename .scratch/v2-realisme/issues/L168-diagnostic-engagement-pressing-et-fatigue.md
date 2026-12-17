# L168: Diagnostic : l'engagement dans le pressing baisse-t-il avec la fatigue ?

**Status:** à faire (17/12/2026) ; phase 1, ajouté à la fin, avant la porte 1 (`L142`) (règle 2) ; créé par la décision du propriétaire du 17/12/2026 au `L08c` : « GO B, fatigue en témoin, seuil 5 % validé » (DEC-078) ; **reporté après la calibration** — décision du propriétaire du 17/12/2026 (DEC-089)

**Origine :** au `L08c`, la sonde des courses du pressing (100 matchs, PC, `.scratch/v2-realisme/mesures/L163-sonde-apres2-100.*`) ne montre aucun gradient de fatigue sur les courses gagnées : à distance égale, un attaquant fatigué gagne autant de courses qu'un frais (2 à 12 % de vitesse en moins font 0,1 à 0,25 s). En vrai, une équipe presse moins en fin de match surtout parce que ses joueurs s'engagent moins souvent (efforts intenses consentis), pas parce qu'ils perdent leurs courses. À l'écran : un attaquant à bout de forces en fin de match se lance dans le pressing aussi souvent qu'à la première minute.

**What to build :** diagnostic sans code moteur (méthode du 10/12/2026) : par tranche de 15 min, chez les attaquants et milieux, nombre d'engagements dans le pressing et le contre-pressing (suiveurs engagés, presseurs), distance et efforts à haute intensité sans ballon, comparés à un repère réel sourcé ; part de la baisse déjà produite par le moteur (énergie dans le temps d'arrivée depuis le `L08a`, `movement.time_to_reach_s` depuis le `L163`). Si un écart est établi : proposition de mécanisme à la cause (décision de s'engager), avec le contrôle de double comptage Work Rate / Stamina / Teamwork (`docs/CARTE_ATTRIBUTS_V2.md`, R1 ; `docs/REGISTRE_COUCHES_V2.md`), rangée dans un ticket de sa phase ; toute courbe ou constante proposée au propriétaire.

**Classification :** diagnostic (mesure seule) ; la correction éventuelle sera classée au lancement. **Critère d'arrêt :** écart au repère réel établi ou écarté, avec intervalles de confiance, ou retour au propriétaire.

**Blocked by :** aucun (`L08c` clos sans correction, DEC-079 ; la sonde du `L08c` donne la base des courses). **Bloque :** porte 1 (`L142`).

## Estimation

≈ 2 h (repère réel 30 min, sonde 45 min, lecture 30 min, rapport 15 min), confiance moyenne. Temps machine à part : une sonde de 100 matchs.

## Acceptance criteria

- [ ] Repère réel sourcé (baisse des efforts intenses en fin de match)
- [ ] Sonde en lecture seule ; engagements par tranche de 15 min, attaquants et milieux, défenseurs en témoins, avec IC
- [ ] Conclusion : écart établi (proposition à la cause, ticket rangé) ou comportement voulu, soumise au propriétaire
- [ ] Durée réelle relevée

## Comments

- 17/12/2026, Claude : créé au `L08c` (DEC-078), sur l'avis de Fred (niveau 3).
