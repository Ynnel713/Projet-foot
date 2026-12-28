# L56: Tête au but et tête du gardien

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** tir de la tête ; gardien hors de sa surface.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L56` ») :

- **`v2-realisme/15c3`** (P2, non estimé ; change le jeu, série avant/après à part) : Tête au but. Fichier : `.scratch/v2-realisme/issues/15c3-tete-au-but.md`.
  - What to build : le tir de la tête passe par la résolution physique du tir (`05a`) avec la physique du `15c2` : frappe plus lente qu'au pied, visée vers le bas, gardien ; têtes cadrées et buts de la tête mesurés (profils Heading 99 contre 11).
- **`v2-realisme/15c1b`** (P2, 45 min ; change le jeu, série avant/après à part) : Tête du gardien hors de sa surface. Fichier : `.scratch/v2-realisme/issues/15c1b-tete-du-gardien-hors-de-sa-surface.md`.
  - What to build : un gardien hors de sa surface (il ne joue pas à la main) passe par le même choix du geste de la tête que les joueurs de champ (`15c1` : en pratique surtout le dégagement, dans sa moitié). À trancher avec le propriétaire avant le code : inclure ou non le gardien hors de sa surface comme adversaire du duel aérien (`15b1`) et de la bascule (`15b2`).

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Dettes portées (porte 2, 24/12/2026, DEC-265) :** D-78 (ballon laissé descendre et perdu).

**Blocked by :** `L55` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L58`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** découpé le 28/12/2026 (DEC-317) en `L56a` (tête au but) et `L56b` (tête du gardien hors de sa surface, D-81, D-78) ; se suit dans ces deux tickets

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/15c3` | non estimé (compté 2 h) |
| `v2-realisme/15c1b` | 45 min |
| **Lot** (somme, moins 20 min par ticket fusionné) | **2 h 25** |

Confiance : faible. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

- **22/12/2026, remarque du propriétaire (pendant le `L55a`), à traiter au lancement :** « attention concernant la précision des têtes pour marquer un but, finishing devrait avoir un % je pense » ; inscription demandée par le propriétaire (« Oui, l'inscrire »). Piste de Claude, non validée : contexte « tête au but » (exécution) Heading environ 0,7 et Finishing environ 0,3, sur le modèle de « remise de la tête » (`L55a`, DEC-229 : Heading 0,7, Passing 0,3) ; Finishing y règle un effet distinct du tir au pied (choix du coin, placement), Composure reste le modulateur de pression (une fois). Au lancement : avis de Fred sur les poids et le double comptage, puis soumission au propriétaire avant le code. Le tir de la tête part aujourd'hui à 30 m/s avec Finishing neutre à 50 (`decision.header_twin`, provisoire) ; vitesse à reprendre avec la loi du choc du `L55a` (`tete.header_max_speed_mps`), sans préempter `L32` (D-18).
- 23/12/2026 : porteur de la dette D-79 (`docs/DETTES.md`, têtes à vérifier à l'écran : réserve A3 du `L55a`, tête tendue et tête du front du `L55c`). La part du fouet du cou selon la hauteur (`tete.neck_share`) existe depuis le `L55c` ; le tir de la tête ne la lit pas encore.
- 23/12/2026, à corriger avec ce ticket (remarque du contrôle qualité au `L57b`) : racine carrée de `possession.header_clearance_launch` sans plancher à 0 : tirage extrême (Heading, Composure, Balance et Technique à 11, adversaire à moins de 0,14 m) ; non atteint en match, les corps restant à 0,6 m.
- 23/12/2026 : porteur de la dette D-81 (`docs/DETTES.md`, remise de la tête presque toujours réussie après un duel aérien, 89,5 % contre 49,6 % au réel), décision du propriétaire à la fin du `L57c` (« Avec le L56 (Recommandé) », DEC-252). Première étape, sans série : dans les fichiers StatsBomb du PC, passes de la tête disputées contre non disputées, par longueur, seuils écrits avant ; sépare la précision de la tête et l'effet du duel. Troisième cause possible, que cette étape ne voit pas : adversaires trop loin des cibles avant le duel (réserve A1 de l'expert, acceptée par le propriétaire : « Accepter A1 (Recommandé) ») ; l'écarter avant tout correctif. Tout correctif serait systémique.
