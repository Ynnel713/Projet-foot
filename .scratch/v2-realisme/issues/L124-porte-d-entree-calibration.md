# L124: Porte D : entrée en calibration (instantané de référence figé)

**Origine :** roadmap « portes » (décision du propriétaire du 10/12/2026, point 1) : dernière porte, juste avant le `L80` (calibration, lot 1).

**What to build :** jouer la porte D avec l'outillage du `L121` : tronc commun + **métriques du thème C** (physique et allure, ex-`L123`, retiré le 10/12/2026 : joueurs plantés, changements d'allure, charge par poste, accélérations et décélérations contre les repères réels), au plus 5, écrites avant la série + rappel des métriques des portes A et B (aucune ne doit avoir glissé depuis sa porte), sur la base réelle de `main`, 100 matchs, graines 0 à 99, PC ; puis **figer un instantané de référence** : révision de `main`, empreinte de déterminisme, sorties brutes du banc et de la sonde, tableau de la porte, versions des données ; rangé à un endroit stable et cité dans `docs/agents/portes.md`. Les lots de calibration (`L80` à `L82`) se comparent à cet instantané. Avant cette porte, la règle d'or tient : buts, tirs, centres, corners et distances ne sont la cible d'aucun ticket.

**Blocked by :** `L144` (porte 4 verte ; remplace `L122`, porte B, le 13/12/2026, `L136`), `L50` (`L49` reporté après la calibration le 17/12/2026, DEC-082) et tous les lots des phases 0 à 5 placés avant lui (`L136`, section 2). **Bloque :** `L80`.

**Dettes à relire (tableau des dettes de `docs/agents/portes.md`, décision du propriétaire du 12/12/2026)** : lignes 1 à 8, chacune contre sa référence et son seuil (figés DC ; coulissement 0,30 ou plus ; sauts de ligne ; course rapide MDC/MC et DC séparément, base de surveillance `eeded09` ; Teamwork, d'après le `L126` ; compensation ; écarts du `L105`). Arrêts défense replacement au plafond (6,01 pour 6,0) à surveiller. Si le `L126` confirme un double comptage non encore corrigé : réserve écrite dans le contrat de la porte D.

**Status:** à faire ; **porte 5** de l'ordre unique (`L136`, 13/12/2026) : attend la porte 4 (`L144`) au lieu de la porte B (`L122`, remplacée).

## Estimation

**1 h 40** = travail **60 min** (métriques du thème C dans `portes.md` 10 min, lecture des portes A et B et du tableau 20, instantané figé et documenté 20, rapport 10) + **1 clôture allégée 40 min** (ticket de mesure seule, décision du propriétaire du 10/12/2026 ; 2 h 20 avec une clôture complète). Règle : travail + **80 min par clôture** (intégration × 1,5 du registre, environ 30 min, plus la clôture expert + QC, environ 50 min). Confiance : moyenne. Temps machine à part : environ 30 min, 30 de plus en cas de rejeu.

## Acceptance criteria

- **Classification** : local (mesure et référence, aucun code moteur).
- **Critère d'arrêt** : une métrique du thème C rouge, ou une métrique d'une porte précédente redevenue rouge : retour au propriétaire avant tout lot de calibration.
- [ ] Porte jouée (100 matchs, PC, base réelle de `main`), tableau rendu, verdict au propriétaire
- [ ] Instantané de référence figé (révision, empreinte, sorties brutes, tableau), cité dans `docs/agents/portes.md`

## Comments
