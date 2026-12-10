# L123: Porte C : physique et allure

**Origine :** roadmap « portes » (décision du propriétaire du 10/12/2026, point 1).

**What to build :** jouer la porte C avec l'outillage du `L121` : tronc commun + métriques du thème C, au plus 5, écrites avant la série dans `docs/agents/portes.md` : joueurs plantés (arrêts brusques), changements d'allure, charge par poste (course au-dessus de 19,8 km/h, km), accélérations et décélérations contre les repères réels, trajectoires de course. 100 matchs, graines 0 à 99, PC, base réelle de `main` ; alerte rejouée sur 100 à 199.

**Blocked by :** `L122` (porte B verte) ; lots du thème C : `L49`, `L50`. **Bloque :** `L124` (porte D).

**Status:** retiré (10/12/2026, décision du propriétaire, avis de l'expert) : fondu dans la porte D (`L124`), qui reprend les métriques du thème C ; la clôture du `L50` lit en plus le tronc commun contre l'instantané de la porte A. Raison : une porte placée juste après le `L50` referait sa mesure de clôture (`12g`, `27c`).

## Estimation

**1 h 50** = travail **30 min** + **1 clôture 80 min** (même détail que `L122`). Règle : travail + **80 min par clôture** (intégration × 1,5 du registre, environ 30 min, plus la clôture expert + QC, environ 50 min). Quasi gratuit en travail, pas en clôture. Temps machine à part : environ 30 min, 30 de plus en cas de rejeu. Confiance : moyenne.

## Acceptance criteria

- **Classification** : local (mesure, aucun code moteur).
- **Critère d'arrêt** : une métrique du thème C impossible à produire sans toucher au moteur : retour au propriétaire.
- [ ] Métriques du thème C écrites dans `docs/agents/portes.md` avant la série
- [ ] Porte jouée (100 matchs, PC, base réelle de `main`), tableau rendu, verdict au propriétaire

## Comments
