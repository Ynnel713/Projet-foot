# L83: Pied fort et postes naturels

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** pied fort, pied faible ; postes naturels.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L83` ») :

- **`v2-attributs-restants/04a`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Pied fort et pied faible. Fichier : `.scratch/v2-attributs-restants/issues/04a-pied-fort-pied-faible.md`.
  - What to build : **Pieds** et **Weak foot (/5)** : une passe, un tir, un centre ou un dribble joué du côté faible est plus difficile (fonction de difficulté partagée, v2-socle/04) et moins souvent choisi. Le côté est déduit de la position du porteur, de sa direction et du but.
- **`v2-attributs-restants/04b`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Postes naturels. Fichier : `.scratch/v2-attributs-restants/issues/04b-postes-naturels.md`.
  - What to build : **Postes FM naturels** : un joueur aligné hors de ses postes naturels subit une pénalité sur Positioning, Decisions et Marking (carte des attributs), graduée selon la distance entre le poste joué et le poste naturel.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L72`, `L82` (dépendances des tickets fusionnés, ramenées aux lots ; `L82` : la phase « Après la calibration » attend la fin de la calibration).

**Bloque :** `L84`, `L85`, `L87`.

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-attributs-restants/04a` | non estimé (compté 2 h) |
| `v2-attributs-restants/04b` | non estimé (compté 2 h) |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 40** |

Confiance : faible. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

### Modèle de frappe (27/12/2026, DEC-309)

Lot rattaché au chantier `v2-modele-de-frappe` (`.scratch/v2-modele-de-frappe/spec.md`), phase 4, après son ticket `01`, décision du propriétaire : « Oui, crée le chantier modèle de frappe en phase 4 ». Seule la partie pied (`04a`) est avancée, sa dépendance au `L82` est levée ; les postes naturels (`04b`) restent après la calibration.
