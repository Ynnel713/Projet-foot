# E01: Séquences d'occasion et taxonomie des moments

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** séquences fiables ; score d'intérêt.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `E01` ») :

- **`v2-mise-en-scene/01a`** (priorité non renseignée, 1 h 30 ; sans effet sur le jeu (mesure, outil ou structure)) : Séquences d'occasion fiables (réserves A1 et A2 du `v2-collectif/28c`). Fichier : `.scratch/v2-mise-en-scene/issues/01a-sequences-d-occasion-fiables.md`.
  - What to build : 1. **A1** : une séquence se ferme après une durée continue sous le plancher (proposée entre 0,5 et 1 s, recommandation du 28c), et tout de suite si la possession change d'équipe ou si le ballon meurt. Aujourd'hui ces deux cas ramènent le danger à 0 et ferment la séquence au pas suivant (`occasion.py`, `situation_danger`) : avec le délai, ils sont détectés explicitement. `ChanceEvent.end` reste l'instant où le danger passe sous le plancher, pas l'instant de la fermeture (lu par `01c`). 2. **A2** : « récupération » est séparée en deux valeurs selon le dernier toucheur, adversaire ou coéquipier (noms à proposer), dans `ShotEvent.origin`, `ChanceEvent.origin` et `ReceptionEvent.origin`. Les lecteurs de l'origine (`scripts/v2_indicators.py` vers les lignes 1358 et 1453, `scripts/measure_v2.py` vers les lignes 912 à 916) comptent par nom d'origine : les deux nouvelles valeurs y apparaissent […]
- **`v2-mise-en-scene/01b`** (priorité non renseignée, 1 h 45 ; sans effet sur le jeu (mesure, outil ou structure)) : Taxonomie des moments et score d'intérêt. Fichier : `.scratch/v2-mise-en-scene/issues/01b-taxonomie-et-score-d-interet.md`.
  - What to build : un module Python hors de `v2engine/` (proposé : `api/moments.py`, fonctions publiques, importable par l'API et les scripts de mesure) qui lit une `MatchTrace` finie et produit des **candidats** : ancre (instant de l'événement principal), type, tier, score d'intérêt, équipe, joueur, issue.

**Changements de comportement du moteur :** 0. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L03`, `L49`, `L86`, `L89` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `E02`.

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-mise-en-scene/01a` | 1 h 30 |
| `v2-mise-en-scene/01b` | 1 h 45 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **2 h 55** |

Confiance : élevée. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

