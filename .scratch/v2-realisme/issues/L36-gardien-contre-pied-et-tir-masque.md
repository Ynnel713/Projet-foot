# L36: Gardien : contre-pied et tir masqué

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** anticiper le côté, être pris à contre-pied ; voir partir le ballon en retard.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L36` ») :

- **`v2-realisme/03l`** (P1, 2 h ; change le jeu, série avant/après à part) : Gardien : anticiper le côté, être pris à contre-pied, rester figé sur un tir imparable. Fichier : `.scratch/v2-realisme/issues/03l-gardien-reaction-au-tir-et-contre-pied.md`.
  - What to build : Au départ du tir, le gardien peut anticiper un côté en lisant le tireur (orientation du corps 07a, pied, angle) : bonne lecture, portée vers ce côté plus grande ; mauvaise lecture, portée du côté opposé réduite (contre-pied). La tendance à partir tôt vient d'Eccentricity (tendance, jamais une qualité) et la justesse de la lecture d'Anticipation. Le gardien décide sur ce qu'il perçoit au départ du tir, jamais sur le point d'arrivée : il reste figé quand le ballon arrive avant la fin de sa réaction, quand il est pris à contre-pied ou masqué ; sinon il plonge vers le côté lu, même en vain. Sa réaction est tracée (plongeon, pas, figé, contre-pied) pour que l'écran la montre (`v2-mise-en-scene/05`) ; l'issue du tir reste celle de la portée.
- **`v2-realisme/05k`** (P1, 2 h 15 ; change le jeu, série avant/après à part) : Tir masqué : le gardien voit partir le ballon en retard. Fichier : `.scratch/v2-realisme/issues/05k-tir-masque.md`.
  - What to build : Un tir est masqué quand un joueur (coéquipier ou adversaire du gardien) se trouve près de la ligne ballon-gardien au départ du tir et assez près du gardien pour couvrir le ballon à ses yeux. Le gardien voit alors le ballon plus tard : son temps de réaction part de l'instant où le ballon sort du masque (ou d'un retard fixe à proposer). Même loi pour l'évaluation du tir par le tireur (chance de but) et pour la résolution (principe du 18g). Tracé (tir masqué ou non, retard).

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L25`, `L29`, `L34` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L80`, `L82`, `L84`, `E06` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** livré (06/12/2026), validé expert + QC

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/03l` | 2 h |
| `v2-realisme/05k` | 2 h 15 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 55** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

**Reprise au lancement (06/12/2026, PC)** : analyse 45 min, développement 1 h 30, tests 50 min, intégration, mesures et documentation 55 min : **4 h** (confiance moyenne). Hypothèses : les volets du 24/11/2026 du `03l` dépendants de lots non livrés (faux appel sur une feinte, `L25` ; lecture de la hauteur, `L34` ; de l'effet, `L29`) sont reportés, comme le prévoit le `03l` ; la vigilance (Concentration, règle R3) est reportée à un ticket de suite (constante et condition à proposer à part) ; la lecture selon la distance est couverte par le seuil de vol du départ anticipé. Lot au seuil de 4 h : gardé d'un tenant (deux changements séparés, une série chacun, diff estimé sous 400 lignes). Temps machine hors total : trois séries de 100 matchs (≈ 19 min chacune), suite complète (≈ 3 min), empreintes.

## Acceptance criteria

- [x] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code ; constantes proposées le 06/12/2026, validées par délégation : « Considéré que je valide toujours tes recommandations », propriétaire, 03/12/2026) :
  - `05k` : défenseur sur la ligne à 2 m du gardien → masqué, retard appliqué et tracé ; écarté de 3 m → non masqué ; même loi à l'évaluation et à la résolution (tests) ; part des tirs masqués et conversion mesurées avant / après ;
  - `03l` : réaction tracée sur chaque tir cadré jugé ; bon côté → il atteint plus, contre-pied → moins (scène) ; Anticipation 99 contre 11 : plus de bons côtés (0,73 contre 0,50) ; Eccentricity haute : plus de départs anticipés (0,34 à 99, 0,04 à 25) ; taux d'arrêt mesuré avant / après, sans réglage pour le ramener
- [x] Une série avant/après par changement de comportement du moteur, sur la même machine
- [x] Diff de code moteur du lot : 400 lignes au plus (≈ 280 lignes ajoutées ou retirées dans `v2engine/`)
- [x] Suite complète passée, compte comparé à l'attendu (4 155 passés, 5 ignorés, PC)
- [x] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

### Réalisation (06/12/2026, PC)

**Explication simple.**
- *Tir masqué (`05k`)* : quand un joueur, de l'une ou l'autre équipe, se trouve entre le tireur et le gardien au moment de la frappe, le gardien ne voit le ballon qu'à sa sortie de derrière ce joueur, et ne commence à réagir qu'à ce moment. Le retard est fort pour un tir qui passe juste derrière l'écran, faible pour un tir croisé qui en sort vite ; plus l'écran est près du gardien, plus il cache. Le tireur évalue sa chance avec la même règle.
- *Contre-pied (`03l`)* : sur un tir qui arrive vite (moins de 0,5 s jusqu'à lui) et qu'il voit partir, le gardien peut partir d'un côté dès la frappe. Un excentrique le fait plus souvent ; une bonne anticipation lui fait choisir plus souvent le bon côté. Bon côté : il va plus loin ; mauvais : il est pris à contre-pied. Sa réaction est tracée pour l'écran (plongeon, pas, figé, contre-pied).

**Constantes** (chiffres réels non trouvés, ordres de grandeur ; validées par délégation du 03/12/2026) : écran de 0,35 m de demi-largeur, à plus de 2 m du tireur (au contact, il gêne et peut contrer, il ne cache pas la frappe ; ajout en cours de code, un test existant de pression le montrait), retard plafonné à 0,3 s ; départ anticipé : élan de 3 m/s le long de la ligne pendant la réaction, vol jusqu'au gardien de 0,5 s au plus, chance 0,10 + 0,004 par point d'Eccentricity au-dessus de 40 (bornée 0,04-0,35), bon côté 0,60 + 0,003 par point d'Anticipation au-dessus de 55 (bornée 0,50-0,75).

**Code.**
- `shooting` : `screens_between`, `screen_delay_s` (sortie du masque vue des yeux du gardien, au plus tard à la hauteur de l'écran) ; `_keeper_cover` allonge la réaction de chaque bord du retard de son angle ; coéquipiers `mates` passés jusqu'à l'évaluation (`occasion_quality`, `shot_outcome_shares`, `physical_shot_chance`, `neutral_xg`, `neutral_open_chance`). `keeper_lean_go` (Eccentricity), `keeper_lean_right` (Anticipation), `keeper_lean_odds`, `lean_side_y` ; `_aimed` mélange trois cas (sans départ, bon côté, contre-pied), chacun par `_goal_angles(read=…)` et `_read_cover` (bords de l'élan vers chaque côté). `keeper_reaction` et `KEEPER_REACTIONS`. Le gardien de repli (sans gardien identifiable) prend la référence.
- `match` : écrans relevés à la frappe (`ShotFlight.screens`), retard appliqué et tracé dans `_keeper_reaches` (`ShotEvent.screen_delay_s`, `keeper_reaction`, `keeper_read`) ; départ anticipé tiré à la frappe (nouveau flux `lecture`, sans décaler les autres), élan ajouté à `ShotFlight.keeper_velocity` (loi du 03f).
- `decision` et `occasion` : coéquipiers passés à l'évaluation du tir. `scripts/v2_indicators.py` : indicateurs des tirs masqués, des réactions et des départs anticipés ; `scripts/mesure_duels.py` : sonde adaptée à la signature.
- Carte des attributs : rôles du gardien inscrits à Eccentricity et Anticipation (lus seuls, hors registre ; Eccentricity reste dans la liste de transition).

**Mesures (100 matchs appariés par série, `--processus 19`, PC).** Série avant : code du lot, retard tracé mais non appliqué (`L36-05k-avant-100.json`, identique au bit près à `L35c-apres-100.json` : l'instrumentation ne change pas le jeu).

| Mesure | Avant | Après `05k` | Après `03l` |
|---|---|---|---|
| Buts par match | 6,07 | 5,30 | 5,46 |
| Tirs par équipe | 16,95 | 17,45 | 17,09 |
| Tirs cadrés (part) | 38,4 % | 35,3 % | 35,0 % |
| Tirs contrés (part) | 23,7 % | 25,1 % | 25,5 % |
| Tirs cadrés jugés masqués (part) | 6,8 % | 8,3 % | 9,2 % |
| Conversion des cadrés jugés masqués | 48,9 % | 60,4 % | 55,1 % |
| Conversion des cadrés jugés non masqués | 45,6 % | 40,8 % | 44,1 % |
| Retard moyen d'un tir masqué | 0,096 s (non appliqué) | 0,101 s | 0,103 s |
| Départ anticipé (part des cadrés jugés) | — | — | 10,7 % |
| Contre-pied (part des cadrés jugés) | — | — | 4,0 % |
| Gardien figé / pas / plongeon | 46,7 / 20,6 / 32,7 % | 44,8 / 24,9 / 30,3 % | 44,2 / 23,4 / 28,5 % |

- `05k` (`L36-05k-comparaison.txt`) : buts − 0,77 par match (IC [− 1,38 ; − 0,17], significatif), part cadrée − 3,3 points et conversion des cadrés non masqués − 5,4 points (significatifs), tirs + 0,5 par équipe et masqués + 1,8 point (bruit). Lecture : le tireur valorise désormais les tirs qu'un joueur masque ; il tire un peu plus dans des situations encombrées (plus de contres, moins de cadrés), ce qui coûte plus de buts que l'écran n'en rapporte. Aucun réglage (règle du ticket) ; à surveiller (réserve).
- `03l` (`L36-03l-comparaison.txt`) : buts + 0,16 (bruit), tirs − 0,36 par équipe (bruit), contre-pieds + 4,6 points et plongeons − 3,0 points (significatifs) ; conversion après un départ anticipé : bon côté 42,5 %, contre-pied 76,6 %.
- Lot (`L36-lot-comparaison.txt`) : buts − 0,61 (IC [− 1,21 ; − 0,01]), part cadrée − 3,4 points, contres + 2,2 points (significatifs), tirs + 0,15 par équipe (bruit).

**Déterminisme** : trois matchs de 15 min à graine fixée, deux exécutions, mêmes empreintes (`L36-empreintes.txt`). **Suite complète** : 4 155 passés, 5 ignorés (NLG), PC, en parallèle, 4 min 09 (`L36-suite.txt`) ; 7 tests ajoutés (`tests/test_v2engine_gardien_lecture.py`).

**Reporté** : volets du 24/11/2026 du `03l` : faux appel sur une feinte (`L25`), lecture de la hauteur (`L34`) et de l'effet (`L29`), lots non livrés ; vigilance (Concentration, règle R3) à un ticket de suite. Simplifications : un écran cache le ballon quelle que soit sa hauteur ; le tireur et le gardien lisent un côté par rapport au gardien, pas un point.

**Points à vérifier à l'écran** (avec `v2-mise-en-scene/05`) : gardien figé sur un tir masqué, départ du mauvais côté sur un contre-pied.

**Durée** : estimée 4 h, réelle ≈ 2 h 40 (analyse 50 min, développement 55, tests 25, intégration, mesures et documentation 30) : − 33 %. Cause : volets du 24/11/2026 reportés (compris dans le seuil de 4 h), code du `03l` écrit pendant la série du `05k`. Temps machine hors total : trois séries de 100 matchs (≈ 20 min chacune), deux suites complètes (≈ 4 min), empreintes (≈ 1 min).

#### Validation, passage 1 (06/12/2026)

- Expert : APPROVED_WITH_RESERVATIONS. Contrôle qualité : VALIDÉ. Décision de clôture : VALIDÉ (réserve acceptée : « J'accepte », propriétaire, 06/12/2026, en réponse à « Acceptes-tu la réserve A1 de l'expert pour clôturer le L36 ? »).
- A1 (réserve) : effet indirect du `05k` (buts − 0,77, cadrés − 3,3 points, conversion des non masqués − 5,4 points) inexpliqué ; hypothèse : écran vu à la décision mais disparu à la frappe. Diagnostic avant `L80` (part des tirs décidés avec écran vu et masqués à la frappe, conversion des « écran perdu ») ; correctif possible : juger l'écran à la place de frappe prévue, pas élargir le masque.
- A2 (facultatif) : indicateurs « gardien contre-pied » (03l) et « gardien à contre-pied » (03f) aux noms proches ; renommer le second (« élan opposé au tir »).
- A3 (facultatif) : mise en forme de `keeper_lean_go` et `keeper_lean_right` (continuation avant `else`).
- A4 (facultatif) : le côté lu est la direction réelle du ballon, pas le corps du tireur ; affinage avec `L25`.
- QC : réserves non bloquantes (baisse de buts à prendre en compte avant `L80`, volets reportés, style).
