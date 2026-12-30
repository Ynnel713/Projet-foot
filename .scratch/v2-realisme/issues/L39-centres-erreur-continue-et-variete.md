# L39: Centres : erreur continue et variété

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** erreur continue du centre ; centres variés.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L39` ») :

- **`v2-realisme/23b`** (P1, 1 h 45 ; change le jeu, série avant/après à part) : Erreur d'exécution continue du centre. Fichier : `.scratch/v2-realisme/issues/23b-erreur-d-execution-continue-du-centre.md`.
  - What to build : Le centre reprend la loi d'écart du `23a` et y ajoute la hauteur : la direction, la vitesse et l'angle d'élévation **au départ** sont tirés autour du centre idéal, et la trajectoire physique (`v2-hauteur-ballon/02a`) donne le point de chute et la hauteur (une seule loi avec la passe, recommandation A4 de l'expert, 10/11/2026). L'écart est d'autant plus large que Crossing est bas et que le geste est difficile techniquement (pression et Composure, centre en pleine course, pied et angle de frappe) ; comme au `23a`, les défenseurs sur la trajectoire agissent par la physique, pas par l'écart. C'est ce qui fait naître naturellement le centre au troisième poteau, le centre trop près du gardien et le centre contré par le premier défenseur. La note passe par la façade (`19a`) ; aucun effet de fatigue ici (`20a`). Les types de centres (enroulé, tendu, en retrait, au ras du sol) restent au […]
- **`v2-attributs-restants/11`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Centres variés. Fichier : `.scratch/v2-attributs-restants/issues/11-centres-varies.md`.
  - What to build : Le ticket 01 crée le centre et le duel aérien. Ce ticket en fait un geste **varié et cohérent** : un centre n'est pas toujours le même ballon dans la surface.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L38` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L58`, `L61`, `L75`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/23b` | 1 h 45 |
| `v2-attributs-restants/11` | non estimé (compté 2 h) |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 25** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

### Reçu du `L56a` (28/12/2026, DEC-318)

- **Premier pas du lot, dette D-121** : la vitesse des ballons en l'air. `possession._launch_speed` dose le centre comme une passe au sol (arrivée à 6 m/s) : un centre de 30 m vole à 12,3 m/s de moyenne, en 2,4 s ; au réel, le ballon qui précède une tête au but vole à 19,3 m/s [16,9 ; 21,6] (`../mesures/L56-reel-centres.log`). À lire en même temps : `possession.pass_aim`, qui calcule l'avance du receveur avec la durée d'une passe au sol. Le `L161` (renversement) lit la même loi : une seule loi pour les deux.
- **Interdit** : multiplier la vitesse par un facteur, coder une vitesse réelle en dur, régler la vitesse sur les buts de la tête.
- **À la clôture du lot** : créer le ticket de la tête au but (dette D-122), avant le `L58`, avec les critères de reprise de la DEC-318, complétés par la DEC-319 (tête piquée avec rebond, chaque issue présente), et le code conservé (`../mesures/L56a-candidat.patch`). Avant sa scène : A0 par origine et par longueur, valeur attendue de chaque critère, diagnostic sans code des cadrés et des buts par distance (réserve de l'expert, 28/12/2026 : même avec un ballon à la bonne vitesse, 20 à 23 % de buts prévus pour 19,4 au plus).
- 28/12/2026 (DEC-321, demande du propriétaire : « Bref le coeur du football, le jeu, les combinaisons, les passes, le chantier le plus important ») : un centre vaut 0,5 quel que soit l'attaquant qui le reçoit ; choix second poteau ou retrait : à diagnostiquer, valeur à soumettre au propriétaire.
- 30/12/2026, `L190f` (DEC-348), sans vote : un centre imaginé par le passeur pour son partenaire ne change presque rien (ailier ou latéral libre servi + 0,03 point, passes au sol vers une aile − 0,05 ; 36 matchs), mesuré pour un porteur hors des couloirs extérieurs (premier chiffre) et avec le 0,5 fixe de D-121.
