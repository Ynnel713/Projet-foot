# L06b: Appels en arc, suites de la revue du L06

**Origine :** réserves A2, A3 et A4 de l'expert sur le lot `v2-realisme/L06` (05/12/2026), acceptées par le propriétaire et reportées ici (rapport de clôture et Comments du ticket `L06`).

**Status:** à faire

## What to build

- **A4, allers-retours résiduels** (change le jeu, série avant/après) : pendant le vol d'une passe qui n'est pas pour lui (`ball.receiver` différent du coureur), le coureur d'un appel en arc garde son point d'arc au lieu de sprinter vers son point d'appel (`v2engine/cerveau.py`, branche APPEL). Mesure : part des appels réglés avec au moins un aller-retour (9,0 % au `L06`, script de la vérification V2 de l'expert) proche de 0, sans hausse du hors-jeu.
- **A3, arc latéral** (change le jeu, même série que A4 ou à part) : le point d'attente est décalé le long de la ligne, vers le côté opposé au porteur, au lieu d'un simple recul de 3 m (`off_ball.arc_point`). Constante de décalage à proposer avant le code ; validation à l'écran.
- **A2, hors-jeu par profil** (mesure seule) : le banc enregistre les hors-jeu par équipe ; avec `--profil "Off the Ball"`, rapporter le hors-jeu par appel dans le dos selon le profil (attendu par le ticket d'origine `09i` : en baisse à Off the Ball élevé).

## Estimation

2 h 30 (analyse 20 min, développement 50, tests 30, intégration 25, vérifications 25). Confiance : moyenne. Temps machine hors total : une à deux séries de 100 matchs (environ 19 min), une série par profil de 50 matchs (environ 10 min).

## Acceptance criteria

- [ ] Critères chiffrés posés au lancement, avant le code
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Suite complète passée, compte comparé à l'attendu (4 055 passés au `L06`, PC)
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

**Blocked by :** aucun (`L06` livré pour `09g` et `09i`).

## Comments

