# L15: Attributs en contexte : Positioning et Balance

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** Positioning en défense ; Balance après contact.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L15` ») :

- **`v2-attributs-contextes/04b`** (P2, 2 h 20 ; change le jeu, série avant/après à part) : Positioning en défense : couverture de la profondeur et placement sur les lignes de passe. Fichier : `.scratch/v2-attributs-contextes/issues/04b-positioning-en-defense.md`.
  - What to build : Positioning entre dans les contextes « couverture de la profondeur » (le dernier défenseur se place à la bonne distance derrière sa ligne) et « placement sur une ligne de passe » (défenseur sans ballon qui se met entre le porteur et un receveur), avec Anticipation pour la lecture de la passe (rayon existant, sans double comptage avec `anticipation.pass_readers`). À articuler avec `v2-realisme/10c` (couverture de la profondeur) et `10b`.
- **`v2-attributs-contextes/06`** (P2, 2 h 05 ; change le jeu, série avant/après à part) : Balance après contact : conduite, contrôle et frappe en déséquilibre. Fichier : `.scratch/v2-attributs-contextes/issues/06-balance-apres-contact.md`.
  - What to build : Balance entre dans les contextes « garder le ballon après un contact » (risque de perte en conduite juste après un duel d'épaule ou une charge, avec Dribbling) et « geste en déséquilibre » (contrôle et frappe pendant ou juste après un contact, avec Technique). Le contact perdu du ticket `12c` reste l'effet de Balance sur le déplacement (pas de double comptage).

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-attributs-contextes/04b` | 2 h 20 |
| `v2-attributs-contextes/06` | 2 h 05 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **4 h 05** |

Confiance : moyenne. Lot au-delà de 4 h (seuil de `CLAUDE.md`) : découpage à examiner au lancement, et obligatoire si le diff de code moteur dépasse 400 lignes. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

