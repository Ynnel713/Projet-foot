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

**Status:** livré (06/12/2026), validé expert + QC

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-attributs-restants/03d` | 1 h 55 |
| `v2-realisme/32` | 1 h 45 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 20** |

Confiance : élevée. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

**Reprise au lancement (06/12/2026, PC)** : analyse 35 min, développement 1 h, tests 45 min, intégration, mesures et documentation 40 min : **3 h** (confiance moyenne). Hypothèses : la taille est reportée au ticket de la hauteur du tir (option (c) du `03d`, mesure de la bande ci-dessous) ; le temps au sol après un plongeon (ajout du 24/11/2026 au `03d`) sort du lot vers un ticket nouveau, `L37b` (découpage prévu par l'estimation du `03d`) ; les frappes en déséquilibre, dos au but ou du mauvais pied du `32` attendent leurs tickets de geste ; la répartition des buts par origine et la stabilité globale sont déjà rapportées par le banc. Temps machine hors total : séries de 100 matchs avant et après (≈ 19 min chacune), suite complète (≈ 4 min), empreintes.

## Acceptance criteria

- [x] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code ; constantes proposées le 06/12/2026, validées par délégation : « Considéré que je valide toujours tes recommandations », propriétaire, 03/12/2026) :
  - `03d` : bande de 2,72 à 2,95 m mesurée avant le code (négligeable : taille reportée, option (c)) ; Agility 65 ou sans note → vitesse du plongeon inchangée (6,0 m/s) ; 25 → 4,4 m/s, 85 → 6,8 m/s, bornée 4,0-7,0 ; réaction et portée maximale inchangées ; scène : même tir arrêté à 85, marqué à 25 ; même loi pour le tireur (chance de but 25 > 65 > 85) ; série avant / après ;
  - `32` : indicateurs de garde (tirs au-delà de 25 et 30 m, tir-passe, suites de tirs lointains, occasions franches tirées ou refusées et leur suite, cohérence chance estimée / buts par zone, buts par tir cadré, arrêts relâchés, buts sur second ballon) rapportés par `measure_v2` ; scènes permanentes : seul à 8 m il tire ; à 28 et 35 m avec un partenaire démarqué et une passe sûre, il passe (tir sous la moitié de la passe) ; jamais binaire (Finishing 20 et 99 à 8 m : chance dans ]0,1 ; 0,9[ ; Long Shots 20 et 99 à 28 m : dans ]0,005 ; 0,3[)
- [x] Une série avant/après par changement de comportement du moteur, sur la même machine (un seul : Agility ; le `32` est sans effet sur le jeu)
- [x] Diff de code moteur du lot : 400 lignes au plus (≈ 50 lignes ajoutées ou retirées dans `v2engine/`)
- [x] Suite complète passée, compte comparé à l'attendu (4 165 passés, 5 ignorés, PC)
- [x] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

### Réalisation (06/12/2026, PC)

**Explication simple.**
- *Détente du gardien (`03d`)* : un gardien agile plonge plus vite. Sur un tir qui passe pendant son plongeon (après sa réaction, avant d'avoir atteint sa portée maximale), il va plus loin à temps. Le tireur évalue sa chance avec la même règle. Sa réaction (Reflexes) et sa portée maximale (2,8 m) ne changent pas.
- *Garde-fous (`32`)* : le banc rapporte désormais à chaque série des indicateurs de « tir absurde » et de cohérence entre la chance estimée au tir et les buts réels ; trois scènes permanentes gardent le bon sens du tireur.

**Taille : mesure avant le code** (`L37-bande-plongeon.py`, 447 tirs cadrés jugés de 38 matchs) : 0 % passent entre 2,72 et 2,95 m du gardien avec le plongeon fini (0,7 % à tout temps de vol) ; 28,4 % se jouent pendant le plongeon (79 buts), 10,3 % à 0,3 m ou moins du bord de la portée. Une portée maximale selon la taille serait sans effet en match : effet de la taille reporté au ticket de la hauteur du tir (`L34`, lucarne), option (c), choix par délégation. La vitesse du plongeon, elle, joue sur un tir cadré jugé sur quatre.

**Constantes** (chiffres réels non trouvés, ordres de grandeur ; validées par délégation du 03/12/2026) : vitesse du plongeon 6,0 m/s à Agility 65 (médiane des gardiens de Ligue 1 de la base), 0,04 m/s par point, bornée 4,0-7,0 m/s. Garde-fous (constantes de mesure) : tir lointain au-delà de 25 et 30 m ; tir-passe : partenaire non hors-jeu dont l'occasion vaut au moins 2 fois le tir et 0,10 de plus, passe sûre à 0,8 ; suite de tirs lointains en moins de 20 s ; occasion franche : 10 m ou moins du but, angle de 25° ou plus, aucun adversaire de champ à 2 m ni sur la ligne de tir ; second ballon : but dans les 10 s d'un arrêt repoussé.

**Code.**
- `shooting` : `keeper_profile` rend aussi la vitesse du plongeon (Agility, lue seule par la façade, seulement si la note existe) ; `keeper_reach_m(…, dive_mps)` ; `_keeper_cover` la prend dans le profil (évaluation). `match._keeper_reaches` l'applique à la résolution. `ShotFlight.keeper_profile` porte trois valeurs.
- `scripts/v2_indicators.py` : `on_shot_guard` (tirs lointains, tir-passe, suites), `_guard_open_chance` (occasions franches ; l'épisode se ferme au tir, au prochain porteur ou au coup de sifflet, une passe en vol ne le ferme pas : défaut trouvé à la série avant, corrigé et testé), `_guard_shot_event` (cohérence par zone, buts par tir cadré, relâchés, second ballon) ; `scripts/measure_v2.py` : lignes « garde-fous » du rapport.
- Tests : `tests/test_v2engine_detente_gardien.py` (3), `tests/test_v2engine_garde_fous_tir.py` (4 scènes), `tests/test_v2_indicators_garde_fous.py` (3) ; `test_v2engine_arret_notes_gardien` : profil de référence à trois valeurs.
- Carte des attributs : détente du gardien inscrite à Agility.

**Mesures (100 matchs appariés, `--processus 19`, PC)** (`L37-comparaison.txt`) : buts − 0,02 par match (5,46 → 5,44, bruit), part cadrée + 0,3 point (bruit), tirs − 0,1 par équipe (bruit), plongeons + 2,2 points (bruit). Effet global nul attendu : les gardiens de Ligue 1 ont une Agility proche de 65. Effet par niveau (`L37-grille-agility.txt`, chance de but estimée d'un tireur moyen seul, grille de 30 positions dans la surface et 25 hors surface) : surface 24,7 % (Agility 25), 23,3 % (45), 22,2 % (65), 21,3 % (85) ; hors surface 5,7 / 5,3 / 5,2 / 5,2 % (le gardien atteint sa portée maximale avant le ballon).

**Garde-fous relevés** (`L37-garde-fous-100.json`, code du lot, indicateur corrigé) : tirs au-delà de 25 m 1,93 par match, au-delà de 30 m 0 ; tir-passe 0,25 par match (13 % des tirs au-delà de 25 m) ; aucune suite de tirs lointains ; occasions franches 1,35 par match, 18,5 % refusées (pour une passe 0,12, puis ballon perdu 0,11 par match), tirées converties à 45 % ; cohérence chance estimée / buts : surface 19,7 / 19,9 %, hors surface à 25 m ou moins 8,3 / 7,2 %, au-delà de 25 m 5,1 / 4,1 % (n = 84 matchs) ; buts par tir cadré 44,7 % ; arrêts relâchés 2,0 % ; buts sur second ballon 0,08 par match. Lecture : pas de double punition ni de double récompense visible ; buts par tir cadré encore haut (réel environ 30 %), à régler au calibrage (`L80`).

**Déterminisme** : trois matchs de 15 min à graine fixée, deux exécutions, mêmes empreintes (`L37-empreintes.txt`). **Suite complète** : 4 165 passés, 5 ignorés (NLG), PC, en parallèle, 4 min 15 (`L37-suite.txt`) ; 10 tests ajoutés.

**Reporté** : effet de la taille (`L34`) ; temps au sol après un plongeon (`L37b`, créé) ; frappes en déséquilibre, dos au but, mauvais pied (tickets de geste) ; arrêts par hauteur (`05f`).

**Points à vérifier à l'écran** : aucun nouveau geste ; la vitesse du plongeon sera visible avec `v2-mise-en-scene/05`.

**Durée** : estimée 3 h, réelle ≈ 2 h 30 (analyse 35 min, développement 45, tests 35, intégration, mesures et documentation 35) : − 17 %. Durée non chronométrée, estimée après coup. Temps machine hors total : trois séries de 100 matchs (≈ 19 min chacune), une sonde de 38 matchs (≈ 4 min), une suite complète (4 min 15), empreintes (≈ 1 min).

#### Validation, passage 1 (06/12/2026)

- Expert : APPROVED. Contrôle qualité : VALIDÉ. Décision de clôture : VALIDÉ.
- A1 (facultatif) : mémoire des derniers tirs du banc (`_guard_shot`) remise à zéro au premier tir d'un nouveau match seulement ; homonyme d'un tireur tardif du match précédent compté « tiré » à tort avant ce tir (improbable, sans effet moteur).
- A2 (facultatif) : mise en forme de la condition du tir-passe (`scripts/v2_indicators.py`, suite d'espaces).
- QC : remarques non bloquantes (même mise en forme ; `keeper_reach_m` sans profil dans deux indicateurs de portée et `post_shot_xg` : gardien moyen, voulu pour l'xG après frappe).
- À surveiller : buts par tir cadré 44,7 % (`L80`) ; taille au `L34` ; temps au sol au `L37b`.
