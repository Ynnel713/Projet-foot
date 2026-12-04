# L03: Resserrement à la perte et validation des transitions

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** resserrement en largeur à la perte ; validation des transitions (mesure).

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L03` ») :

- **`v2-realisme/10m2`** (P1, 1 h 05 ; change le jeu, série avant/après à part) : Resserrement du bloc en largeur à la perte. Fichier : `.scratch/v2-realisme/issues/10m2-resserrement-en-largeur-a-la-perte.md`.
  - What to build : À la perte, la place de référence du bloc se resserre vers l'axe, avec la même part que le coulissement de 10e, jusqu'à la défense placée où 10e prend le relais sans saut de cible. La part de resserrement est un paramètre d'équipe, lisible plus tard par le style (13c, 13j).
- **`v2-realisme/10n`** (P1, 1 h 40 ; sans effet sur le jeu (mesure, outil ou structure)) : Validation des transitions offensives et défensives. Fichier : `.scratch/v2-realisme/issues/10n-validation-des-transitions.md`.
  - What to build : Banc seulement, moteur inchangé. Les nouvelles mesures sont définies dans `docs/INDICATEURS_V2.md` et ajoutées à `scripts/v2_indicators.py` : 1. durée réelle du contre-pressing, du moment de la perte à la récupération, à l'abandon ou au repli, et part des contre-pressings qui récupèrent en moins de 5 s ; 2. joueurs projetés au-delà du ballon 3 s et 6 s après une récupération ; 3. buts, tirs et grosses occasions concédés dans les 15 s d'une perte, par zone de perte.

**Changements de comportement du moteur :** 1. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L02` (dépendances des tickets fusionnés, ramenées aux lots) ; `v2-realisme/10m3` (retour derrière le ballon après une perte dans son camp), pour le `10n` seulement : la validation des transitions vient après lui. Le `10m1` est abandonné (04/12/2026, décision du propriétaire) : le `10m2` ne l'attend plus.

**Bloque :** `L80`, `L81`, `E01` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** livré (04/12/2026), validé expert + QC

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/10m2` | 1 h 05 |
| `v2-realisme/10n` | 1 h 40 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **2 h 25** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Lancement (04/12/2026)

Lancé sur demande du propriétaire (« lance le L03 », 04/12/2026). Branche `claude/v2-realisme-10m3`, à jour avec `main` (`4f171d1`, `10m3` livré). Seuils, définitions et recommandations retenus par la consigne permanente du propriétaire du 03/12/2026 (« Considéré que je valide toujours tes recommandations et les avis d'expert »).

**Constat de lancement du `10m2`** (relevé de 19 matchs, PC, `mesures/L03-10m2-lancement.py` et `.log`) : le constat du ticket (« le coulissement ne vaut qu'en défense placée ») est dépassé. Depuis le `10e`, `Bloc.reference` applique la forme sans ballon et le coulissement en transition défensive comme en défense placée (`_WITHOUT_BALL`). La largeur de l'équipe qui perd passe de 43,8 m à la perte à 39,1 m à 3 s (écart apparié − 4,68 ± 0,07 m sur 3 991 pertes), puis à 34,7 m à 6 s (défense placée : 33,3 m). La place de référence ne saute pas au passage en défense placée : c'est la même. **Recommandation retenue : pas de code moteur pour le `10m2`.** Un test verrouille le comportement. La part de resserrement comme paramètre d'équipe est reportée aux tickets de style (`13c`, `13j`), qui la liront : sans lecteur aujourd'hui, elle ne servirait à rien.

**Estimation revue** : 2 h 10 (`10m2` 30 min : relevé, test, documentation ; `10n` 1 h 40, inchangé). Confiance moyenne.

**Critères d'acceptation chiffrés** (posés avant le code) :
1. `10m2` : largeur de l'équipe qui perd 3 s après la perte inférieure à celle de la perte, écart apparié significatif ; scène : place de référence plus étroite qu'avec ballon, et pas de saut (moins de 2 m) entre transition défensive et défense placée.
2. `10n` : trois mesures définies dans `docs/INDICATEURS_V2.md` et ajoutées au banc, testées sur des scènes (perte puis récupération en 3 s → contre-pressing de 3 s ; deux appels après une récupération → deux joueurs projetés).
3. `10n` : série de 100 matchs, nombre fixé avant la mesure, au moins 200 buts. Part des buts après un ballon gagné, récupération et erreur adverse séparées, avec intervalle. Si elle n'est pas à 85 % ou moins avec une borne haute sous 90 %, un ticket est ouvert.
4. Rapport : repli, contre-pressing, joueurs projetés, pertes en transition, contre-attaques concédées, origine des buts ; repères réels sourcés ou « non trouvé » ; chaque écart renvoyé à un ticket.
5. Moteur inchangé : mêmes empreintes sur deux exécutions ; suite complète verte, compte comparé (3 986 au `10m3`).

## Rapport (04/12/2026)

- **Code** : aucun changement du moteur (`v2engine/` intact). Banc :
  - `scripts/v2_indicators.py` : `counter_attack` (définition publique partagée de la contre-attaque) et `Collector._transitions`. Ce dernier couvre les pertes dans le jeu, le contre-pressing (début, fin, durée, récupération en moins de 5 s), les joueurs projetés à 0, 3 et 6 s, et les tirs, grosses occasions et buts de l'adversaire dans les 15 s d'une perte, par tiers. L'origine des buts du 19e est aussi relevée dans la série.
  - `scripts/measure_v2.py` : comptes par match et parts d'origine des buts dans le rapport.
- **Corrections après le passage 1 de l'expert** (réserves A1, A2 et facultative A4, appliquées par la consigne permanente du propriétaire du 03/12/2026) : variante collective du contre-pressing (A1) ; effectif des récupérations suivies à chaque marque des joueurs projetés et caractère conditionnel documenté (A2) ; fin datée à 8,0 s au bout de la fenêtre, branche « nouvelle perte » inatteignable retirée, contre-pressing ouvert au coup de sifflet clos « fin du match » (A4). Série de 100 matchs relancée sur le banc corrigé (18,6 min) ; les valeurs déjà publiées sont inchangées, sauf la durée moyenne (2,90 → 2,89 s, fin de fenêtre à 8,0 s) et le nombre de contre-pressings (184,8 → 184,9, ceux clos « fin du match »).
- **Tests** : `tests/test_v2_transitions_banc.py`, 9 scènes (2 ajoutées pour A1 et A4, effectif A2 vérifié dans la scène des joueurs projetés) : contre-pressing de 3 s, fin 1 s après la dernière pression, perte sans pression, remise en jeu et prise du gardien qui ne sont pas des pertes, deux joueurs projetés, contre-attaque par tiers et fenêtre de 15 s, contre-attaque coupée par une remise, variante collective (seul le dépossédé près du ballon : pas collectif), fin de fenêtre à 8,0 s et fin du match. `tests/test_v2engine_bloc.py` : `test_the_block_tightens_at_the_loss_and_hands_over_to_set_defence_without_a_jump` (`10m2`).
- **Définitions, repères et résultats** : `docs/INDICATEURS_V2.md`, section 95. Série de 100 matchs (PC, graines 0 à 99, 518 buts, `mesures/L03-transitions-100.json` et `.log`, 19,2 min machine) :

| Mesure | Valeur (par match, sauf mention) | Repère réel |
|---|---|---|
| Pertes dans le jeu / suivies d'un contre-pressing | 221,7 / 184,9 (83 %) | 0,47 des possessions sous pression en 5 s (StatsBomb), non comparable |
| Durée du contre-pressing | 2,89 s (récupération : 3,52 s ; fin de la pression : 2,34 s) | non trouvé |
| Contre-pressings qui récupèrent en moins de 5 s | 10,1 % (tiers défensif 17,5 %, médian 11,7 %, offensif 5,5 %) | non trouvé |
| Variante collective (un autre que le dépossédé presse dans la 1re seconde, réserve A1) | 111,4 par match (60,3 %) ; durée 3,14 s ; récupération en moins de 5 s 11,2 % | non trouvé |
| Joueurs projetés au-delà du ballon, à 0 / 3 / 6 s | 3,89 / 3,56 / 4,00 ; récupérations suivies 221,7 / 202,3 / 172,7 (échantillon conditionnel, réserve A2) | non trouvé |
| Tirs de l'adversaire dans les 15 s d'une perte | 7,10 (perte dans son tiers défensif 4,53) | non trouvé |
| Grosses occasions de l'adversaire dans les 15 s | 33,1 (10,6 après une perte dans son tiers défensif) | non trouvé |
| Buts de l'adversaire dans les 15 s | 1,33 (26 % des buts ; 1,11 après une perte dans son tiers défensif) | non trouvé |
| Buts après un ballon gagné | **77,0 %** = récupération 64,1 + erreur adverse 12,9 ; IC 95 % [73,4 ; 80,7] ; délai médian 20,4 s | non trouvé (seuil produit : 85 %) |
| Repli : latence, recul, bloc reformé | 1,81 s, 1,16 m/s, 3,38 s | voir sections 7 et 8 |
| Pertes en transition ; tirs de contre (son camp / camp adverse) ; buts en transition | 13,6 % ; 0,77 / 7,31 ; 1,44 | voir sections 8 et 19e |

### Critères

| Critère | Résultat |
|---|---|
| 1. `10m2` | atteint sans code moteur : − 4,68 ± 0,07 m à 3 s (relevé) ; scène verte (plus étroit que la forme avec ballon, pas de saut) |
| 2. Mesures et scènes | atteint : 9 tests de scène |
| 3. Origine des buts | atteint : 518 buts ; 77,0 %, borne haute 80,7 %, sous 85 % et sous 90 % : aucun ticket ouvert. Avant (19e, cloud) : 95,4 % = 80,6 + 14,8, délai médian 3,3 s |
| 4. Rapport | atteint. Écarts renvoyés : le volume de buts (5,18 par match) et la part des buts en contre-attaque (26 %) relèvent de la calibration (`L80`, `L81`, qui lisent ces indicateurs) ; aucun réglage ici |
| 5. Déterminisme et suite | atteint : moteur inchangé ; banc, mêmes empreintes sur deux exécutions de 2 matchs (`ffa6922e…` au passage 1 ; `203bf389…` deux fois, banc corrigé) ; **3 996 passés, 5 ignorés** (tests NLG, venv absent du PC), 0 échec, 2 min 48 ; 3 986 avant, + 10 tests |

- **Série avant/après** : sans objet, aucun changement du moteur (règle de la révision : une série par changement de comportement).
- **Non exécuté** : contrôle à l'écran (rien ne change à l'écran).
- **Durée** : estimée 2 h 25 au lot, revue à 2 h 10 au lancement (130 min). Réelle, environ 2 h 15 (135 min, non chronométrée, estimée après coup) : analyse 25 min, relevé `10m2` 15 min, développement du banc 35 min, tests 20 min, intégration et vérifications 15 min, documentation 25 min. Écart + 4 % sur l'estimation revue avant la revue ; avec les corrections du passage 1 de l'expert (25 min : variante collective, effectifs, fin de fenêtre, deux tests, documentation), environ 2 h 40 (160 min), soit + 23 % sur l'estimation revue et + 10 % sur l'estimation du lot : sous 30 %. Temps machine hors total : relevé de 19 matchs (3 min), deux essais de 2 matchs, série de 100 matchs (19,2 min au lieu des 10 min annoncés, signalé ; l'outil estimait lui-même 19 min), suite complète (2 min 28).

## Comments

- 04/12/2026, passage 1 : expert APPROVED_WITH_RESERVATIONS. A1 (début du contre-pressing par simple proximité, le dépossédé suffit) et A2 (joueurs projetés : échantillon conditionnel, effectif non publié) corrigées et documentées en section 95 ; A3 facultative (valeur « avant » des origines non recalculée, même fonction, critère absolu) laissée ; A4 facultative (fin à 8,1 s, branche inatteignable, contre-pressing non clos au coup de sifflet) corrigée. Appliqué par la consigne permanente du propriétaire du 03/12/2026 (« Considéré que je valide toujours tes recommandations et les avis d'expert »).
- 04/12/2026, passage 2 : expert APPROVED (A1 et A2 du passage 1 levées) ; facultatifs : A1 (184,8 au lieu de 184,9 contre-pressings par match) corrigé dans la documentation ; A2 (fenêtre de début dépassée d'un tick, fin de pression entre 7 et 8 s classée « fin de la transition », effet négligeable) laissé, à reprendre si une calibration lit cette durée ; A3 (valeur « avant » des origines) laissé. QC VALIDÉ (remarque mineure : « 7 scènes » au lieu de 9 dans le tableau des critères, corrigée). Première décision de clôture BLOQUÉ (rapport enregistré en résumé), puis clôture VALIDÉ sur le rapport intégral.

