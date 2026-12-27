# L32: Puissance de frappe et course du tireur

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** vitesse du tir selon Long Shots et l'élan ; élan et timing.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L32` ») :

- **`v2-collectif/35a`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Puissance de frappe. Fichier : `.scratch/v2-collectif/issues/35a-puissance-de-frappe.md`.
  - What to build : Aujourd'hui tout tir part à 30 m/s, quel que soit le tireur. Ce ticket donne à chaque tir une **vitesse** qui dépend de **Long Shots** (capacité de frappe : un joueur à 18/20 frappe très fort, un joueur à 7-8 ne peut pas frapper très fort ; la carte des attributs définit déjà Long Shots comme « précision et puissance ») et, après 34c, de l'élan. La vitesse compte : moins de temps de réaction pour le gardien (arrêts du 28b, notes au `v2-attributs-restants/03b`) et ballon contré ou repoussé qui part plus loin. **Point à trancher avant le code** (recommandation du porteur) : la puissance vient de Long Shots pour tous les tirs, y compris dans la surface, où Finishing garde la précision ; ce sont deux effets distincts (vitesse et précision), pas un mélange de notes dans un même calcul, donc pas de double comptage. À inscrire dans la carte.
- **`v2-collectif/34c`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Course du tireur : élan et timing. Fichier : `.scratch/v2-collectif/issues/34c-course-du-tireur-elan-et-timing.md`.
  - What to build : Un joueur **lancé** vers le ballon frappe plus fort (l'élan s'ajoute à la puissance du 35a) mais doit ajuster son pas : le timing est plus risqué si le ballon arrive vite ou de côté. Un joueur **arrêté** face au ballon qui vient vers lui frappe moins fort mais plus juste. La vitesse et la direction du tireur au moment de la frappe sont lues dans le moteur (pas de nouvelle donnée). Effets : puissance (35a), difficulté (34b) et part de tirs non cadrés (35b).

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L30` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L62`, `L77`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-collectif/35a` | non estimé (compté 2 h) |
| `v2-collectif/34c` | non estimé (compté 2 h) |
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

Lot rattaché au chantier `v2-modele-de-frappe` (`.scratch/v2-modele-de-frappe/spec.md`), phase 4, après son ticket `01`, décision du propriétaire : « Oui, crée le chantier modèle de frappe en phase 4 ».
