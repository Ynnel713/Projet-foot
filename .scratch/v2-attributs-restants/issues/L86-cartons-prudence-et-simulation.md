# L86: Cartons, prudence et simulation

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** fautes graves, cartons, expulsions ; prudence de l'averti ; simulation.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L86` ») :

- **`v2-attributs-restants/09a`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Fautes graves, cartons et expulsions. Fichier : `.scratch/v2-attributs-restants/issues/09a-fautes-graves-cartons-expulsions.md`.
  - What to build : à partir de la gravité enregistrée par `v2-collectif/30`, un carton selon la gravité et l'historique du joueur (second jaune), l'expulsion et l'équipe à 10 qui se réorganise. Expression de la **contrepartie** des caractéristiques : - **Aggression** : plus de duels engagés mais aussi plus de fautes et de cartons ; - gestes **Dives Into Tackles** (plus de tacles glissés, ballons gagnés et fautes), **Does Not Dive Into Tackles**, **Argues With Officials** (plus de cartons pour soi).
- **`v2-realisme/11o`** (P2, 1 h 50 ; change le jeu, série avant/après à part) : Prudence au tacle selon le risque de carton (joueur averti, dernier défenseur). Fichier : `.scratch/v2-realisme/issues/11o-prudence-selon-le-risque-de-carton.md`.
  - What to build : une fois les cartons en place (09a), le taux de tentative de tacle (`duel.tackle_attempt_factor`, ticket 11h) est réduit pour un joueur averti, et pour le dernier défenseur selon le risque de rouge. **Contrainte du propriétaire :** le dernier rempart reste une urgence défensive (11h) : il ne doit pas laisser l'attaquant marcher vers le but. La prudence modère donc son tacle sans l'annuler, par exemple en le rendant moins risqué : moins de tacles par derrière, plus de tacles de face. Le réel pèse aussi la faute « professionnelle », où le défenseur accepte le rouge pour empêcher le but ; depuis 2016, dans la surface, une faute commise en jouant le ballon vaut un jaune, pas un rouge.
- **`v2-realisme/21f`** (P2, 1 h 45 ; change le jeu, série avant/après à part) : Simulation : tomber sans faute. Fichier : `.scratch/v2-realisme/issues/21f-simulation.md`.
  - What to build : Un attaquant au contact léger dans la surface peut tomber sans faute. L'arbitre (21a) décide : penalty à tort, jaune pour simulation ou rien. Attribut ou geste préféré à proposer (aucune colonne de la base ne porte la simulation : à vérifier dans les 58 gestes) ; sinon constante unique.

**Changements de comportement du moteur :** 3. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L64`, `L65`, `L82` (dépendances des tickets fusionnés, ramenées aux lots ; `L79` retiré le 17/12/2026, DEC-098 ; `L82` : la phase « Après la calibration » attend la fin de la calibration).

**Bloque :** `L87`, `L88`, `L89`, `L90`, `L91`, `E01`.

**Status:** à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-attributs-restants/09a` | non estimé (compté 2 h) |
| `v2-realisme/11o` | 1 h 50 |
| `v2-realisme/21f` | 1 h 45 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **4 h 55** |

Confiance : faible. Lot au-delà de 4 h (seuil de `CLAUDE.md`) : découpage à examiner au lancement, et obligatoire si le diff de code moteur dépasse 400 lignes. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

