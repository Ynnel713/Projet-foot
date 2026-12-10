# L124: Porte D : entrée en calibration (instantané de référence figé)

**Origine :** roadmap « portes » (décision du propriétaire du 10/12/2026, point 1) : dernière porte, juste avant le `L80` (calibration, lot 1).

**What to build :** jouer la porte D avec l'outillage du `L121` : tronc commun + rappel des métriques des portes A, B et C (aucune ne doit avoir glissé depuis sa porte), sur la base réelle de `main`, 100 matchs, graines 0 à 99, PC ; puis **figer un instantané de référence** : révision de `main`, empreinte de déterminisme, sorties brutes du banc et de la sonde, tableau de la porte, versions des données ; rangé à un endroit stable et cité dans `docs/agents/portes.md`. Les lots de calibration (`L80` à `L82`) se comparent à cet instantané. Avant cette porte, la règle d'or tient : buts, tirs, centres, corners et distances ne sont la cible d'aucun ticket.

**Blocked by :** `L123` (porte C verte) et tous les lots ouverts du moteur avant la calibration. **Bloque :** `L80`.

**Status:** à faire

## Estimation

**2 h 10** = travail **50 min** (lecture des portes A à C et du tableau 20 min, instantané figé et documenté 20, rapport 10) + **1 clôture 80 min**. Règle : travail + **80 min par clôture** (intégration × 1,5 du registre, environ 30 min, plus la clôture expert + QC, environ 50 min). Confiance : moyenne. Temps machine à part : environ 30 min, 30 de plus en cas de rejeu.

## Acceptance criteria

- **Classification** : local (mesure et référence, aucun code moteur).
- **Critère d'arrêt** : une métrique d'une porte précédente redevenue rouge : retour au propriétaire avant tout lot de calibration.
- [ ] Porte jouée (100 matchs, PC, base réelle de `main`), tableau rendu, verdict au propriétaire
- [ ] Instantané de référence figé (révision, empreinte, sorties brutes, tableau), cité dans `docs/agents/portes.md`

## Comments
