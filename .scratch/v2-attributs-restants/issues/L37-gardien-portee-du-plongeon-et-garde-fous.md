# L37: Gardien : portée du plongeon et garde-fous

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** portée selon taille et détente ; garde-fous de la frappe et du gardien (mesures).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L37` ») :

- **`v2-attributs-restants/03d`** (priorité non renseignée, 1 h 55 ; change le jeu, série avant/après à part) : Gardien : portée du plongeon selon la taille et la détente (Agility). Fichier : `.scratch/v2-attributs-restants/issues/03d-gardien-portee-du-plongeon-taille-et-detente.md`.
  - What to build : - **Taille** : la portée maximale du plongeon (`KEEPER_DIVE_REACH_M`) suit l'envergure, proche de la taille : un grand gardien couvre plus de largeur au bout de son plongeon. **Avant le code**, mesurer sur les traces de tirs (`ShotEvent.keeper_gap_m`, `keeper_time_s`, comme au `05h`/`05l`) la part des tirs cadrés qui passent entre 2,72 et 2,95 m du gardien avec un temps de vol suffisant pour finir le plongeon ; si elle est négligeable, soumettre au propriétaire : (a) effet de la taille limité aux scènes, assumé et documenté ; (b) taille qui module aussi la portée debout hors face-à-face (ordre d'application explicite avec One on Ones, qui la module en face-à-face) ; (c) report de l'effet de la taille au ticket de la hauteur du tir (lucarne), où il comptera vraiment. - **Détente** : Agility règle la vitesse du plongeon (`KEEPER_DIVE_MPS`) : un gardien explosif atteint plus vite sa […]
- **`v2-realisme/32`** (P1, 1 h 45 ; sans effet sur le jeu (mesure, outil ou structure)) : Garde-fous de la frappe et du gardien en match. Fichier : `.scratch/v2-realisme/issues/32-garde-fous-de-la-frappe-en-match.md`.
  - What to build : des indicateurs et des scènes de garde que chaque ticket du chantier de la frappe (`v2-collectif/34a` à `35a`, `v2-realisme/05f`, `05i`, `05k`, `03l`, `v2-attributs-restants/10a`, `04a`) rapporte avant et après, sans réglage ici (le niveau se règle au `v2-collectif/22c`) : - **Volumes et répartition** : tirs par match et par équipe, part cadrée, tirs dans la surface et hors de la surface (et au-delà de 25 m), conversion par zone, buts par rapport à l'xG des occasions créées, part des buts par origine (jeu placé, contre, centre, coup de pied arrêté, ballon dévié). - **Qualité des situations** : - « tir-passe » : tirs au-delà de 25 m (et de 30 m) alors qu'un partenaire non hors-jeu avait une occasion nettement meilleure et une passe sûre ; suites de tirs lointains de la même équipe dans une même possession ; - occasions franches refusées : porteur à 10 m ou moins du but, angle ouvert, […]

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L58`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-attributs-restants/03d` | 1 h 55 |
| `v2-realisme/32` | 1 h 45 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 20** |

Confiance : élevée. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

