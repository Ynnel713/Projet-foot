# L31: Volée et difficulté de passe selon l'arrivée

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** volée et demi-volée ; passe selon l'arrivée du ballon.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L31` ») :

- **`v2-collectif/34d`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Volée et demi-volée. Fichier : `.scratch/v2-collectif/issues/34d-volee-et-demi-volee.md`.
  - What to build : Avec la hauteur du ballon (`v2-hauteur-ballon/02a`), un ballon qui arrive en l'air à hauteur de pied peut être repris de volée (avant le rebond) ou de demi-volée (juste après). Plus difficile qu'un tir au sol (34b), surtout de côté ; Technique amortit. Au-dessus de la hauteur de pied, c'est une tête (`v2-attributs-restants/01`). Un centre au second poteau repris de volée devient possible.
- **`v2-collectif/36a`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Difficulté de passe selon l'arrivée du ballon. Fichier : `.scratch/v2-collectif/issues/36a-difficulte-de-passe-selon-arrivee-du-ballon.md`.
  - What to build : Même idée que le 34b pour les passes jouées sans contrôle (ticket 31) : un ballon qui arrive **fort**, **de côté** ou **de dos** rend la passe à une touche moins juste (direction), moins bien dosée (vitesse) et plus lente à déclencher ; un ballon arrêté ou contrôlé n'a pas cette difficulté. Passe par la fonction de difficulté partagée (`possession`, v2-socle/04). Technique amortit la difficulté de la passe à une touche (déjà son rôle au 31), Passing reste la précision de base.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L27`, `L30` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L49`, `L77`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-collectif/34d` | non estimé (compté 2 h) |
| `v2-collectif/36a` | non estimé (compté 2 h) |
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

Lot rattaché au chantier `v2-modele-de-frappe` (`.scratch/v2-modele-de-frappe/spec.md`), phase 4, après son ticket `01`, décision du propriétaire : « Oui, crée le chantier modèle de frappe en phase 4 ». Lot avancé : il était rangé après la calibration.
