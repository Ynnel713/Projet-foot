# L77: Passe en course et validation de la technique

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** passe en course ; joueurs techniques reconnaissables (mesure).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L77` ») :

- **`v2-collectif/36b`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Passe en course. Fichier : `.scratch/v2-collectif/issues/36b-passe-en-course.md`.
  - What to build : Comme au 34c pour les tirs : un passeur **lancé** donne plus de vitesse à sa passe mais la dose moins finement ; un passeur **arrêté** dose mieux. Affecte le dosage (`possession.dosage_quality`, Passing) et la justesse, sans nouvel attribut.
- **`v2-realisme/39`** (P2, 1 h 50 ; sans effet sur le jeu (mesure, outil ou structure)) : Validation de la technique : des joueurs techniques reconnaissables, sans autoroute. Fichier : `.scratch/v2-realisme/issues/39-validation-de-la-technique.md`.
  - What to build : une validation par profils, sans réglage : deux joueurs au même poste, l'un haut et l'autre bas en First Touch, Dribbling, Technique (puis Agility, Balance, Composure, chacune seule), en scènes fixes et en série : - **petits espaces et pressing** : réception avec au moins deux adversaires à moins de 5 m : part des ballons gardés 3 s plus tard, part des sorties par un contrôle orienté (`36`) ou un geste court, part des dégagements longs ou en retrait forcés ; - **un contre un** : duels tentés et gagnés, défenseurs déséquilibrés (`04r`), fautes subies, et ce qui suit (action dans les 5 s : passe au joueur libéré, tir, perte) ; - **conduite en transition** : pertes par 100 m conduits, vitesse balle au pied (`04d`, A2), touches trop longues (`04f`) ; - **dernier tiers** : temps entre la réception et la passe ou le tir, part des réceptions qui ouvrent un angle de tir ou de passe ; - […]

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L18`, `L27`, `L28`, `L31`, `L32`, `L76` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire ; **reporté après la calibration** — décision du propriétaire du 17/12/2026 (DEC-082)

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-collectif/36b` | non estimé (compté 2 h) |
| `v2-realisme/39` | 1 h 50 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 30** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

