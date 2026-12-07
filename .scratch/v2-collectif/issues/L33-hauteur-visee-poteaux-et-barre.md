# L33: Hauteur visée, poteaux et barre

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** hauteur visée du tir ; poteaux et barre.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L33` ») :

- **`v2-collectif/35d`** (priorité non renseignée, 2 h ; change le jeu, série avant/après à part) : Hauteur visée du tir. Fichier : `.scratch/v2-collectif/issues/35d-hauteur-visee-du-tir.md`.
  - What to build : revoir la loi de hauteur du tir pour que la part des tirs rasants corresponde à un repère réel (à sourcer, sinon le noter « non trouvé ») sans changer la répartition des issues (cadré, à côté, au-dessus, dévissé) fixée par le `35b`. Pistes à proposer au propriétaire avant le code : hauteur visée, écart vertical distinct de l'écart horizontal, troncature basse de la visée. Toute constante nouvelle ou modifiée est proposée avant d'être codée.
- **`v2-collectif/35c`** (priorité non renseignée, non estimé ; change le jeu, série avant/après à part) : Poteaux et barre. Fichier : `.scratch/v2-collectif/issues/35c-poteaux-et-barre.md`.
  - What to build : Un tir dont le point d'arrivée touche le cadre (poteau ou barre, rayon du montant plus rayon du ballon) **heurte le montant**. Trois suites, selon l'angle d'arrivée et le côté touché : **rentrant** (but), **renvoyé dans le terrain** (ballon libre, seconds ballons), **sortant** (sortie de but ou corner selon le dernier toucheur). Les poteaux se calculent à plat dès 35b ; la barre demande la hauteur (`v2-hauteur-ballon/02a`). Tracé et rejoué à l'écran.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** aucun lot ouvert (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L80`, `L82` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** livré (07/12/2026), validé expert + QC (réserve A1 acceptée par le propriétaire, réglage des montants renvoyé au `L82`) ; statut précédent : implémenté (07/12/2026)

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-collectif/35d` | 2 h |
| `v2-collectif/35c` | non estimé (compté 2 h) |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 40** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

Critères chiffrés posés au lancement (07/12/2026), d'après ceux des tickets fusionnés :

- [x] Repères réels, sourcés ou « non trouvé », et constantes proposées avant le code (validées par délégation du propriétaire, règle du 03/12/2026) :
  - hauteur : 52 % des buts de la Coupe du monde 2022 dans la moitié basse du but (SoccerAnalytics, données ouvertes StatsBomb : <https://socceranalytics.net/articles/where-world-cup-players-aim.html>) ; part des tirs rasants ou roulants à la ligne : **non trouvée** ;
  - montants : 222 tirs sur les montants en Premier League 2023-24 (The Analyst : <https://theanalyst.com/articles/what-if-every-shot-hit-post-crossbar-actually-went-in/>), pour environ 10 000 tirs (total estimé, non sourcé), soit environ 2 % ; une analyse cite 3,4 % (définition non lue, page inaccessible) ; part des contacts qui rentrent : **non trouvée** (estimation de blog : environ 11 %) ;
  - constantes : `match.POST_RADIUS_M` = 0,06 m (Loi 1 : poteaux et barre de 12 cm au plus) ; `match.WOODWORK_RESTITUTION` = 0,6 (ballon sur montant métallique à vitesse de tir : non trouvé, ordre de grandeur, sous le 0,70 du rebond au sol) ; la loi de hauteur (35d) n'en ajoute aucune.
- [x] 35d, 50 matchs (PC, graines 0 à 49) : tirs en vol visés sous le sol **36,3 % → 0 %** (cible : 0, sans pic construit) ; tirs qui franchissent la ligne en roulant **255 sur 953 → 1 sur 1 022** ; histogramme des hauteurs à la ligne plat de 0 à 2,2 m (47 à 63 par tranche de 0,2 m), sans pic ; buts dans la moitié basse **77,9 % → 51,3 %** (repère 52 %, cible ± 8 points).
- [x] Répartition des issues (cadré, à côté, au-dessus, dévissé) dans le bruit à chaque changement (séries de 100 matchs) ; critère 1 du `02a2` (cadrés : haut du ballon sous la barre ; au-dessus : bas au-dessus) toujours à 100 % (651 et 285 sur 50 matchs).
- [x] 35c, scènes contrôlées : poteau effleuré par l'extérieur (sortie de but), poteau pris en plein (renvoyé dans le terrain), intérieur du poteau opposé sur un tir de biais (rentre), dessous de la barre effleuré (rentre), pris franchement (redescend devant la ligne, en jeu), dessus de la barre (sortie de but), tirs nettement dedans ou dehors (aucun contact) : `tests/test_v2_poteaux_barre.py`.
- [x] 35c, en match : part des tirs sur les montants rapportée (cible : « quelques pour cent », repère environ 2 %) : **4,2 %** (100 matchs, IC [3,5 ; 4,9]), au-dessus du repère, accepté par le propriétaire (voir Comments) ; suites tracées (`ShotEvent.woodwork`, `woodwork_exit`) et comptées au banc.
- [x] La barre ne se touche qu'avec la hauteur du ballon (contact en 3D sur la trajectoire du pas, `hauteur.step_height`).
- [x] Aucun attribut nouveau (rayon des attributs inchangé, `docs/CARTE_ATTRIBUTS_V2.md`).
- [x] Une série avant/après par changement de comportement (PC) ; déterminisme : mêmes empreintes sur deux exécutions (6 matchs) ; suite complète au compte attendu ; V1 inchangée (aucun fichier V1 touché).
- [x] Diff de code moteur du lot : environ 200 lignes (`match.py`, `shooting.py`, `trace.py`), sous 400.
- [x] Durée réelle relevée, comparée à l'estimation (Comments, `docs/agents/suivi-estimations.md`).

## Ce qui a été fait

- **Hauteur des tirs (35d)**, `shooting.line_height_m` : la hauteur des tirs sous la barre suit toujours la loi du `35b`, mais conditionnée à « entre le sol et la barre » par transport de quantile (troncature basse, sans constante). Le rang de chaque tir est gardé, donc la part sous la barre et la part au-dessus ne changent pas. Plus aucun tir ne retombe avant la ligne ; `ground_strike_m` est gardée pour une hauteur négative, qui n'arrive plus en match.
- **Haut de la fenêtre (35c)** : jusqu'au centre du ballon sous le bord bas de la barre (avant : haut du ballon sous la barre). Le dessous de la barre se touche donc : barre rentrante, ou barre puis sol devant la ligne.
- **Contact avec les montants (35c)**, `match._woodwork` et `_woodwork_gap` : poteaux et barre ronds (`POST_RADIUS_M`), contact quand le centre du ballon passe à son rayon plus celui du montant, cherché sur la trajectoire du pas en 3D (40 points puis dichotomie), après le contre et le gardien. Rebond : composante normale renvoyée à `WOODWORK_RESTITUTION`, composante tangentielle gardée. Suite selon la vitesse renvoyée, prolongée jusqu'à la ligne : **rentré** (but), **sortie de but** (directe, au-dessus ou sur le côté), ou **renvoyé dans le terrain** (ballon libre, second ballon, **au sol** ou **en l'air** selon que son sommet dépasse 0,5 m). Le tir non marqué reste « à côté » ou « au-dessus » (un tir sur le montant est compté hors cadre). Bloc de sortie du ballon mis en commun (`_ball_out`).
- **Évaluation** (`shooting._goal_angles`) : sans toucher le poteau, marque le ballon qui passe entier à l'intérieur (centre à 3,55 m du centre du but au plus), même règle qu'en match (règle du `05e`). Ponytail : les ballons qui touchent le montant et rentrent (environ un quart des contacts) n'y sont pas comptés ; les tirs sous la barre qui la touchent restent comptés comme sous la barre.
- **Banc** (`scripts/v2_indicators.py`, `scripts/measure_v2.py`) : tirs sur les montants (part), part de la barre, part rentrée, et part de chaque suite.
- **Tests** : `tests/test_v2_poteaux_barre.py` (nouveau, 10 tests) ; `test_v2_hauteur_tirs.py` adapté à la nouvelle fenêtre ; quatre scènes réglées au seuil rapprochées (frappe de loin à 19 m au lieu de 20 m ; tir à 27 m au lieu de 28 m ; tir droit sur le gardien avancé, abaissé pour rester à hauteur de mains) : la frappe vaut un peu moins depuis les poteaux, le sens de chaque test est gardé.

## Résultats (PC, 100 matchs, graines du banc)

- **35d** (`L17b-apres-100.json` → `L33-35d-apres-100.json` ; `main` identique au code du `L17b`) : buts − 0,04 ± 0,68 par match ; cadrés − 0,7 ± 2,2 points ; au-dessus − 0,4 ± 1,5 ; dévissés + 0,5 ± 0,6 ; passes réussies − 0,11 ± 0,23 ; 209 indicateurs significatifs sur 3 390 (environ 6 %, de l'ordre du hasard).
- **35c** (`L33-35d-apres-100.json` → `L33-35c-apres-100.json`) : buts + 0,32 ± 0,70 ; cadrés + 0,4 ± 2,1 points ; à côté + 0,9 ± 1,6 ; au-dessus + 0,4 ± 1,6 ; contrés − 1,5 ± 2,0 ; 155 significatifs sur 3 387 (4,6 %).
- **Lot entier** (`L17b-apres-100.json` → `L33-35c-apres-100.json`) : buts 5,59 → 5,87 (+ 0,28 ± 0,64, bruit) ; écarts significatifs : tirs contrés − 2,1 ± 2,1 points, tirs à côté + 2,0 ± 2,0, tirs par équipe + 0,95 ± 0,73 (17,9 → 18,9). Lecture : sans tirs envoyés dans le sol, plus de ballons passent au-dessus des jambes des défenseurs ; la frappe vaut un peu plus et est un peu plus souvent choisie. À reprendre à la calibration (`L82`).
- **Montants** (`L33-35c-apres-100.log`) : 4,23 % des tirs ; barre 40 % des contacts ; suites : rentré 28 %, sortie de but 17 %, en jeu au sol 13 %, en jeu en l'air 42 %. Relevé de 50 matchs (`L33-montants-1.json`) : poteau 53 (13 rentrés, 8 sortis, 32 renvoyés), barre 31 (11 rentrés, 8 sortis, 12 renvoyés).
- Suite complète (PC, 07/12/2026, en parallèle) : **4 207 passés, 5 ignorés** (tests NLG, venv absent).

## Points à vérifier à l'écran

- Rebonds sur le poteau et sur la barre (trajectoire du ballon après le contact) ; barre rentrante ; ballon renvoyé dans le terrain puis disputé.

## Comments

- 07/12/2026 — lancement : estimation du lot reprise à 3 h 40 (220 min), confiance moyenne ; deux changements de comportement, une série de 100 matchs chacun (environ 19 min de machine, hors total). « Avant » du 35d : série `L17b-apres-100.json` (`main` identique au code du `L17b`, `git diff dbd6b67 origin/main` vide).
- 07/12/2026 — demandes du propriétaire en cours de lot : « pense à toutes les suites après poteau ou barre (rentrant, revient dans le terrain, par en l'air, part en 6 mètres, par sur le coté etc », puis « poteaux rentrants également, avec des fréquences réalistes ». Fait : suites tracées et comptées ; barre rentrante rendue possible (haut de la fenêtre au centre du ballon sous la barre). Fréquences : 4,2 % des tirs sur les montants (repère environ 2 %, 3,4 % selon une source non lue) et 28 % des contacts qui rentrent (aucun repère sourcé) ; l'excès vient de la dispersion des tirs du `35b`, qui envoie trop de ballons près des montants, pas du rebond. Décision du propriétaire, dans cette conversation, à la question posée (« Je garde les fréquences actuelles des montants et renvoie le réglage fin à la calibration (L82) ? ») : « Oui, garde-les ». Réglage fin renvoyé au `L82`.
- 07/12/2026 — durée réelle environ 3 h 10 (190 min) contre 3 h 40 estimées (− 14 %, sous 30 %) : loi de hauteur sans constante, outils de mesure du `02a2` réutilisés ; temps ajouté par les suites demandées en cours de lot (barre rentrante, suites tracées) et par cinq tests réglés au seuil à adapter.
- 07/12/2026 — revue expert, passage 1 : APPROVED_WITH_RESERVATIONS. A1 [réserve] : montants trop fréquents (4,23 % des tirs, 3,0 % hors ballons rentrés, contre environ 2 %), dus à la dispersion horizontale du `35b` ; acceptée par le propriétaire, dans cette conversation, à la question posée (« Je garde les fréquences actuelles des montants et renvoie le réglage fin à la calibration (L82) ? ») : « Oui, garde-les » ; à surveiller au `L82` : part des montants hors buts, part des buts après un montant, tirs contrés (21 %), conversion (15,5 %). A2 [facultatif] : commentaire périmé dans `match.py` (tir parti trop bas, hauteur négative), à reprendre au prochain passage sur ce fichier. A3 [facultatif] : ballon renvoyé qui garde `landed = False` ; cas `vx` nul derrière la ligne.
- 07/12/2026 — contrôle qualité, passage 1 : VALIDÉ, deux réserves de documentation : (1) ligne absente du registre des estimations, ajoutée ; (2) commentaire de `shooting._goal_angles` (« environ 14 % des montants » au lieu des 28 % mesurés), à reprendre avec A2 au prochain passage sur ce fichier. Décision de clôture (`cloture.py decision`) : VALIDÉ (expert APPROVED_WITH_RESERVATIONS, réserve acceptée par le propriétaire, QC VALIDÉ).
- 07/12/2026 — fusion dans `main` (GO du propriétaire) : le verrou a refusé le push de `main`, car l'empreinte recalculée après le checkout de `main` différait de celle de la revue (fins de ligne de deux fichiers de tests, contenu identique au commit revu `de24c0d`). Second passage sur l'état de `main` : suite complète 4 207 passés, 5 ignorés (NLG) ; expert APPROVED_WITH_RESERVATIONS (même réserve A1, acceptée ; A2 et A3 facultatives inchangées ; un premier rendu refusé par `cloture.py` pour sa ligne « Ticket : » libellée « (passage 2) », réémis à l'identique sur le fond) ; contrôle qualité VALIDÉ ; décision de clôture VALIDÉ ; `main` poussé (`73002ff`).
