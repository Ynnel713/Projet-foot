# L02: Repli à la perte et coulissement

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** le bloc recule à la perte jusqu'au ballon contenu (1,5 s à confirmer) ; coulissement côté ballon.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L02` ») :

- **`v2-realisme/10m1`** (P1, 2 h 05 ; change le jeu, série avant/après à part) : Repli en hauteur à la perte, et remontée de la ligne dès que le ballon est contenu. Fichier : `.scratch/v2-realisme/issues/10m1-hauteur-de-repli-et-remontee-de-la-ligne.md`.
  - What to build : 1. **Cible de repli en hauteur.** À la perte, la place de référence du bloc vise une hauteur en retrait du ballon, d'une profondeur à proposer, au lieu de suivre le ballon vers l'avant. 2. **Ballon contenu** (définition validée par le propriétaire le 26/11/2026), lue sur le monde perçu. Le porteur est le porteur adverse, celui qui a récupéré le ballon. Le ballon est contenu quand l'adversaire cède du terrain ou ne progresse pas : - un des déclencheurs du pressing d'équipe de `v2engine/defense.py`, réutilisés tels quels (une seule définition partagée) : passe de l'adversaire vers son propre but, receveur au moins 3 m plus près de son but (`BACKWARD_PASS_M`), ou porteur adverse qui reçoit en reculant vers son but (`BACKWARD_MPS`) ; - ou porteur adverse pressé (presseur à `PRESSED_M` = 3 m ou moins) depuis au moins `MAX_REACTION_S` = 1,0 s sans avoir progressé ni passé.
- **`v2-realisme/10e`** (P1, 1 h 45 ; change le jeu, série avant/après à part) : Coulissement : côté ballon serré, côté opposé resserré vers l'axe. Fichier : `.scratch/v2-realisme/issues/10e-coulissement-cote-ballon.md`.
  - What to build : Sans ballon, les joueurs côté ballon suivent davantage le ballon en largeur et ceux du côté opposé rentrent vers l'axe (deux parts validées), ce qui compresse le bloc côté ballon.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L01` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L03`, `L54`, `L80`, `L81` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** livré (04/12/2026), validé expert + QC (`10e` livré ; `10m1` essayé et annulé, à reprendre avant le `L03`)

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/10m1` | 2 h 05 |
| `v2-realisme/10e` | 1 h 45 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 30** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Lancement (04/12/2026)

Lancé sur demande du propriétaire (« oui lance le », 04/12/2026, après la fusion du `L01`). Branche `claude/v2-realisme-L02`, partie de `main` à `9d776f2`.

**Mesure de lancement** (19 matchs, PC, `main` à `9d776f2`, `mesures/L02-lancement-repli.py`, sortie `mesures/L02-lancement-repli.log`) : 229 pertes dans le jeu par match (hors gardien et remises en jeu).
- **Ballon contenu**, définition du 26/11/2026. Avec 1,0 s de pression : 68 % des pertes, médiane 2,0 s après la perte, dont 43 % par la seule pression. Avec 1,5 s : 59 %, médiane 2,8 s, dont 14 % par la pression (le reste vient des passes en retrait). À 1,0 s, la remontée se déclencherait presque à chaque contre-pressing.
- **Position de l'équipe** qui perd au milieu (médianes, depuis son but). À la perte : ballon 56,5 m, dernier défenseur 39,3 m, centre 54,4 m. À 4 s : ballon 51,1 m, dernier défenseur 37,3 m, centre 50,2 m. Le centre reste au niveau du ballon, et le dernier défenseur n'est que 14 à 17 m derrière lui.
- **État de la série du `L01`** (100 matchs, PC, même code que `main`) : vitesse de recul du centre +1,13 m/s (vers son but ; le constat de −0,25 m/s du `10m` est dépassé), bloc reformé en 3,37 s, hors-jeu 4,03 par match.

**Constantes validées par le propriétaire** (« oui », 04/12/2026, sur la proposition chiffrée de Claude ; chiffres réels non trouvés, ordres de grandeur tactiques) :
- `10m1` :
  - pendant le repli, dernière ligne à 25 m au moins sous le ballon (`RETREAT_DEPTH_M`, paramètre d'équipe `Bloc.retreat_depth`) ;
  - jamais sous 16 m par l'effet du repli (`RETREAT_FLOOR_M`) ;
  - le porteur pressé ne fait plus monter la ligne pendant le repli ;
  - ballon contenu après 1,5 s de pression sans progression (`CONTAINED_PRESS_S`, ajusté depuis 1,0 s) ;
  - remontée à 2 m/s au plus (`LINE_RISE_MPS`), règle du hors-jeu inchangée.
- `10e` : côté ballon, suivi du ballon en largeur à 45 % (30 % aujourd'hui pour tout le bloc) ; côté opposé, rentrée vers l'axe jusqu'à 25 % de l'écart à l'axe, ballon sur la touche.

**Critères d'acceptation chiffrés** (posés avant les séries ; série avant = `mesures/L01-apres-100.json`, même machine, même code que la base) :
1. `10m1`, scènes : à la perte d'un porteur contre-pressé, ligne à 25 m sous le ballon. Ligne jamais sous le plancher ni relevée par le repli. Profondeur réglable par équipe. Ballon contenu par une passe en retrait, une réception en reculant, ou 1,5 s de pression sans progresser, pas avant. Remontée à 2 m/s au plus. Fin à la fenêtre de transition et à toute remise en jeu. Une prise du gardien n'est pas une perte.
2. `10m1`, série de 100 matchs : vitesse de recul du centre plus élevée qu'avant (écart significatif, positif) ; bloc reformé pas plus lentement.
3. `10m1` : hors-jeu au moins 1,5 par match (seuil du propriétaire, 26/11/2026), intervalle rapporté.
4. `10m1` : tirs de contre après récupération (dans son camp, dans le camp adverse) et buts en transition en baisse ou stables, sens mesuré.
5. `10m1`, relevé de 19 matchs : écart médian ballon - dernier défenseur, 2 s après une perte au milieu, de 14,3 m à 17 m au moins.
6. `10e`, scène : ballon sur une touche, le latéral du côté opposé est plus près de l'axe qu'avant et le latéral du côté du ballon plus près du ballon.
7. `10e`, série de 100 matchs : largeur du bloc sans ballon plus faible qu'avant (écart significatif).
8. Garde-fous de chaque série : buts et tirs par match dans le bruit, ou en baisse.
9. Déterminisme : mêmes empreintes sur deux exécutions ; suite complète verte, compte comparé.

## Rapport (04/12/2026)

**Bilan :** le lot livre le `10e` (coulissement). Le `10m1` (repli à la perte) est **essayé deux fois puis annulé** selon ses critères, comme le `57b` : aucun code du `10m1` n'est gardé.

### `10m1` : essais annulés

Code des essais conservé hors moteur : `mesures/L02-10m1-essai2.patch` (essai 2, l'essai 1 n'en diffère que par une ligne : plafond `max(ballon - 25, 16)` actif) et `mesures/L02-10m1-tests-essai.py` (9 tests de scène, verts sur l'essai 1). La fonction partagée `gives_ground` (déclencheurs du pressing et ballon contenu) n'est pas gardée non plus.

| Indicateur (100 matchs, PC) | Avant (`L01`) | Essai 1 : ligne à 25 m sous le ballon | Essai 2 : sans ce plafond |
|---|---|---|---|
| Vitesse de recul du centre (m/s) | 1,13 | 1,41 (+0,28, significatif) | 1,24 (+0,10, significatif) |
| Latence du repli (s) | 1,82 | 1,50 (significatif) | 1,57 (significatif) |
| Temps pour reformer le bloc (s) | 3,37 | **3,83 (+0,46, significatif)** | **3,60 (+0,23, significatif)** |
| Hors-jeu par match | 4,03 | 3,60 | 3,97 |
| Tirs de contre, récupération dans son camp | 0,78 | **1,36 (+0,58, significatif)** | 0,90 (dans le bruit) |
| Tirs de contre, récupération dans le camp adverse | 7,95 | 8,69 | 7,90 |
| Buts par match | 5,50 | 5,64 | 5,66 |
| Écarts significatifs | | 648 / 3 054 | 287 / 3 039 |

- Essai 1 : critères 2 (bloc reformé plus lentement) et 4 (contres en hausse) non tenus.
- Essai 2 : critère 2 non tenu.
- **Cause probable** : seule la dernière ligne se replie. Les joueurs du contre-pressing (`defense._counter_press`) restent au ballon, et l'équipe s'étire entre eux et la ligne. L'adversaire qui sort de la pression trouve l'espace, et le bloc met plus longtemps à se reformer. C'est le point de vigilance du ticket.
- **À reprendre** : le repli doit porter sur toute l'équipe, le contre-pressing compris (qui presse, qui recule). C'est un choix de jeu qui revient au propriétaire. Le `10m2` (lot `L03`) attend toujours le `10m1`.

### `10e` : coulissement, livré

- **Code** (`v2engine/bloc.py`) : sans ballon, `Bloc.reference` ajoute `slide_offset`. Côté ballon, le joueur suit le ballon en largeur à 45 % (`SLIDE_BALL_SIDE`), au lieu de 30 % pour tout le bloc. Côté opposé, il rentre vers le centre du bloc d'une part de son écart qui va jusqu'à 50 % (`SLIDE_FAR_TUCK`), ballon sur la touche. Les deux effets se fondent sur 10 m autour du centre du bloc. Un joueur du côté opposé ne franchit jamais l'axe du terrain et reste au moins à 1 m au-delà : c'est la garde du ticket `v2-collectif/04`. Côté ballon, le coulissement ne pousse jamais un joueur au-delà du ballon vers la touche : c'est la garde ajoutée après la réserve A1 de l'expert (premier passage). Une place qui était déjà au-delà du ballon avant le coulissement est gardée telle quelle.
- **Changement de constante après la validation** : 50 % au lieu de 25 % de rentrée côté opposé. Avec 25 %, le test a montré que le bloc glissait vers le ballon sans se resserrer, les deux bords bougeant d'environ 5 m. Le propriétaire a retenu la recommandation de Claude (« ok avec ta recommandation », 04/12/2026).
- **Tests** : `test_the_block_slides_toward_the_ball_side_and_the_far_side_tucks_in` (nouveau) et `test_the_block_slides_with_the_ball_more_in_length_than_in_width`. Ce dernier est adapté : sans ballon, le bloc glisse désormais plus loin que `BLOCK_SHIFT` ; avec ballon, le décalage est inchangé. `test_the_far_side_tightens_but_stays_occupied` (ticket 04) est inchangé et passe grâce à la garde.
- **Série de 100 matchs, code final avec la garde côté ballon** (PC, `mesures/L02-10e-garde-100.json`, comparée à `mesures/L01-apres-100.json`, `L02-10e-garde-comparaison.log`) :

| Indicateur | Avant | Après | Écart |
|---|---|---|---|
| Largeur sans ballon (m) | 40,33 | 37,93 | −2,39 ± 0,13 (significatif) |
| Largeur avec ballon (m) | 43,85 | 42,97 | −0,88 ± 0,06 (significatif, effet de bord : l'équipe repart d'une forme plus serrée) |
| Longueur sans ballon (m) | 33,19 | 33,25 | +0,06 ± 0,07, dans le bruit |
| Buts par match | 5,50 | 5,48 | −0,02 ± 0,62, dans le bruit |
| Tirs par équipe | 15,65 | 15,62 | −0,03 ± 0,70, dans le bruit |
| Hors-jeu par match | 4,03 | 4,68 | +0,65 ± 0,57 (significatif, à la limite) |
| Tirs de contre, récupération dans son camp | 0,78 | 0,88 | +0,10 ± 0,24, dans le bruit |
| Centres par équipe | | | −0,23 ± 0,44, dans le bruit |

311 écarts significatifs sur 3 036 (10,2 % : le placement change, les indicateurs de position bougent). La hausse des hors-jeu est cohérente avec un bloc plus serré qui laisse les attaquants adverses se placer derrière la ligne ; elle reste loin de tout plafond (le seul seuil est un plancher de 1,5 par match).
- Série intermédiaire, sans la garde côté ballon (`mesures/L02-10e-apres-100.json`, `L02-10e-comparaison.log`) : largeur sans ballon −1,64 m, buts 5,34, hors-jeu 4,26. Conservée pour mémoire.

### Critères

| Critère | Résultat |
|---|---|
| 1 à 5 (`10m1`) | sans objet : essais annulés (voir plus haut) |
| 6. `10e`, scène | atteint : latéral côté ballon plus près du ballon (plus de 4 m), latéral opposé plus près de l'axe, bloc plus étroit que 38 m ballon sur la touche |
| 7. `10e`, largeur sans ballon plus faible | atteint : −2,39 m, significatif |
| 8. Garde-fous | atteint : buts, tirs et contres dans le bruit ; hors-jeu en hausse (+0,65, significatif à la limite), signalé |
| 9. Déterminisme et suite | atteint : mêmes empreintes sur deux exécutions (`cdacfbc4…`, `382e6bed…`) ; **3 979 passés, 5 ignorés** (tests NLG, venv absent du PC), 0 échec, 2 min 31 ; 3 978 avant, + 1 test |

**Non exécuté** : contrôle à l'écran (le bloc doit glisser vers le ballon et se resserrer côté ballon) ; largeur par position du ballon (l'indicateur existe seulement en moyenne).

**Durée** : estimée 3 h 30 (210 min). Réelle, environ 3 h 05 (185 min, non chronométrée, estimée après coup) : analyse et mesure de lancement 40 min, développement 70 min (deux essais et la garde compris), tests 45 min, documentation 30 min. Écart −12 %. Temps machine hors total : relevé de lancement (environ 3 min), quatre séries de 100 matchs (environ 10 min chacune), empreintes, deux suites (2 min 26 et 2 min 31). La garde côté ballon (réserve A1) a pris environ 20 min, comptées dans le développement et les tests.

## Comments
- 04/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS. A1 (joueur côté ballon placé au-delà du ballon vers la touche) corrigée par une garde dans `Bloc.reference`, testée ; A2 (`10m1` non livré) ; A3 facultative (écran, largeur par position du ballon).
- 04/12/2026, passage 2 : expert APPROVED_WITH_RESERVATIONS (A1 corrigée, A2 maintenue, A3 facultative : hors-jeu +0,65 à surveiller) ; QC VALIDÉ (réserves non bloquantes : `10m1` reste ouvert, `_SLIDE_BLEND_M` = 10 m non soumis au propriétaire, écran non fait) ; clôture VALIDÉ. Réserve A2 acceptée par le propriétaire : « J'accepte tu peux fusionner ».

