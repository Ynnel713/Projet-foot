# Révision de la feuille de route : regroupement des tickets en lots

**Statut :** proposition du 04/12/2026, **validée le 04/12/2026** (« GO » du propriétaire) et appliquée le même jour : fichiers de lots créés, anciens tickets au statut « fusionné dans `<lot>` », `docs/PLAN_V2.md` et `CLAUDE.md` mis à jour. Liens entre lots complétés après la revue de clôture (section 8). Les sections 1 à 7 gardent le texte de la proposition.

**Demande (04/12/2026) :** réduire le nombre de tickets en les regroupant en lots plus gros, pour réduire le coût fixe de chaque clôture (dossier de revue, expert, contrôle qualité, suite complète, documentation, commit), sans perdre la lisibilité des mesures.

**Source :** statut, priorité, « Blocked by », « Bloque » et estimation de chaque `.scratch/*/issues/*.md` encore ouvert (« à faire », « suspendu », « implémenté » non clos), branche `claude/v2-realisme-52` à `ebab82b` (égale à `main`). Inventaire complet en annexe. Les 12 tickets V1 en sommeil du document du 27/11 ont été supprimés le 27/11/2026 (`.scratch/abandons/README.md`) : ils ne sont plus comptés.

## 1. Synthèse

| | Avant | Après |
|---|---|---|
| Tickets ou lots ouverts | 214 tickets | **102 lots** (+ 1 si `AC/08` est découpé au lancement, voir L16) |
| Clôtures expert + QC à venir | 214 | 102 |
| **Clôtures économisées** | | **107** sur les tickets regroupés, plus 5 tickets mis de côté (section 4) : **112 au total** |
| Séries avant/après (une par changement de jeu) | inchangé | 158 |
| Travail effectif estimé | 399 h (somme des tickets) | **364 h** (lots) |

Hypothèses de l'estimation :
- l'estimation d'un lot est la somme de ses tickets, moins 20 min par ticket fusionné : un seul dossier de revue, une seule suite complète, une seule documentation, un seul commit ;
- 46 tickets n'ont pas d'estimation. Ils sont comptés pour 2 h, avec une confiance faible. Liste : `C/34a`, `C/34b`, `C/34d`, `C/36a`, `C/35a`, `C/34c`, `C/35c`, `AR/11`, `C/32a`, `C/32b`, `C/27`, `R/15c2`, `R/15c4`, `R/15c3`, `AR/03a`, `AR/02a`, `C/17`, `C/19`, `C/20`, `C/21`, `C/36b`, `CG/02`, `CG/04`, `C/22a`, `C/22b`, `C/22c`, `AR/04a`, `AR/04b`, `AR/10a`, `AR/10b`, `C/15e2c`, `AR/09a`, `CG/05a`, `AR/09b`, `CG/05b`, `AR/09c`, `EM/19`, `MS/04`, `EM/15`, `EAM/06`, `EAM/07`, `EAM/08`, `EAM/09`, `EAM/10`, `EM/16`, `XD/08` ;
- le gain réel porte surtout sur le temps machine et les tokens : un passage d'expert et un de contrôle qualité par lot au lieu d'un par ticket, soit environ 107 revues de moins. Je ne l'ai pas chiffré en tokens.

Abréviations des chantiers : `R` v2-realisme, `C` v2-collectif, `AR` v2-attributs-restants, `AC` v2-attributs-contextes, `CG` v2-coach-et-gestion-de-match, `MS` v2-mise-en-scene, `EM` v2-ecran-match, `EAM` ecran-avant-match, `XD` expert-dispositif.

## 2. Règles de regroupement appliquées

1. **Un lot regroupe des tickets qui touchent le même mécanisme ou le même code.** Il compte le plus souvent deux tickets, parfois trois quand l'un est une mesure ou une validation.
2. **Une série avant/après par changement de comportement du moteur** (leçon du `52b`). La colonne « Changements » donne le nombre de séries du lot. Dans un lot, chaque changement est codé, mesuré avant/après puis figé avant le suivant. Un dérapage reste ainsi attribuable à un seul changement.
3. **Mesures, outils et validations sans effet sur le jeu** : regroupés librement. Les tickets de validation (`09h`, `10j`, `13i`, `14d`, `15f`, `16g`, `20d`, `04q`, `25h`, `31b`, `39`, `40`, `41`, `12g`) rejoignent le dernier lot de leur thème.
4. **Diff de code moteur visé : 300 à 400 lignes au plus par lot.** Les lots à trois changements de jeu (L66, L68, L86, L89) sont les plus exposés : à découper au lancement si le diff dépasse.
5. **Ordre** : graphe des lots sans cycle, vérifié par script sur les liens complets (section 8). Un seul lot attend un lot de numéro plus grand : `L06` attend `L23` (`09h` après `28b`). Dépendances souples : section 5.
   - Les décisions déjà prises sont tenues : `13a`, puis `09f`, puis `10m1` (lots L01 et L02) ; tout ce qui change le jeu passe avant la calibration (22/11/2026).
   - `10e` (coulissement) entre dans L02, avec `10m1`, parce que `10m2` l'attend.
6. **Fichiers protégés de `CLAUDE.md`** : aucun lot n'en demande la modification. Une exception reste à accorder au cas par cas, comme aujourd'hui.
7. **Clôture d'un lot** : un seul passage `/valider-ticket-simulafoot` sur le fichier du lot, et une seule suite complète. Les mesures avant/après de chaque changement sont dans le rapport du lot.

## 3. Lots, dans l'ordre proposé

### Moteur avant la calibration (79 lots, 163 tickets)

| Lot | Titre | Tickets fusionnés | Périmètre | Changements | Estimation | Confiance | Attend |
|---|---|---|---|---|---|---|---|
| L01 | Consignes d'équipe et attaquant de pointe | `R/13a`, `R/09f` | structure neutre des consignes (tracée, sans effet), avant-centre qui reste haut sans ballon | 1 | 3 h 05 | élevée | — |
| L02 | Repli à la perte et coulissement | `R/10m1`, `R/10e` | le bloc recule à la perte jusqu'au ballon contenu (1,5 s à confirmer) ; coulissement côté ballon | 2 | 3 h 30 | moyenne | L01 |
| L03 | Resserrement à la perte et validation des transitions | `R/10m2`, `R/10n` | resserrement en largeur à la perte ; validation des transitions (mesure) | 1 | 2 h 25 | moyenne | L02 |
| L04 | Couloirs et largeur en possession | `R/09a`, `R/09b` | couloirs et demi-espaces (module partagé, mesure) ; occupation de la largeur | 1 | 3 h 10 | élevée | — |
| L05 | Demi-espaces et formations asymétriques | `R/09c`, `R/09d` | demi-espaces selon le rôle ; formations asymétriques | 2 | 2 h 50 | moyenne | L04 |
| L06 | Défense préventive, appels en arc, validation de l'occupation | `R/09g`, `R/09i`, `R/09h` | un défenseur de plus que les attaquants ; appels en arc et temporisés ; validation (mesure) | 2 | 4 h 20 ⚠ | moyenne | L01, L04, L05, L23 |
| L07 | Arbitrage des styles et rôles cohérents | `R/13j`, `R/13h` | budget tactique et arbitrage par phase (sans effet seul) ; rôles cohérents avec la formation | 1 | 3 h 20 | moyenne | L01 |
| L08 | Style pressing et bloc selon l'énergie | `R/13b`, `R/20e` | style Pressing ; le bloc et le pressing suivent la capacité restante | 2 | 3 h 40 | moyenne | L01, L07 |
| L09 | Styles défensif et offensif | `R/13c`, `R/13d` | styles Défensif et Offensif | 2 | 3 h 45 | moyenne | L01, L06, L07 |
| L10 | Style contre-attaque et consigne de largeur | `R/13e`, `R/13g` | style Contre-attaque ; consigne de largeur | 2 | 3 h 05 | moyenne | L01, L04, L07 |
| L11 | Tempo : lecture du pressing et tempo du porteur | `C/15b3`, `R/34` | jouer avant la pression après contrôle ; temporiser ou accélérer | 2 | 4 h 25 ⚠ | moyenne | — |
| L12 | Style possession et note du coach | `R/13f`, `R/13k` | style Possession et tempo ; qualité d'exécution collective du plan | 2 | 3 h 50 | moyenne | L01, L07, L08, L09, L10, L11 |
| L13 | Validation des styles | `R/13l`, `R/13i` | le plan bute sur l'effectif ; des équipes différentes, pas meilleures (mesures) | 0 | 3 h 05 | élevée | L07, L08, L09, L10, L12 |
| L14 | Attributs en contexte : normes et Flair | `AC/07`, `AC/05` | mise aux normes documentaire ; Flair, goût du risque du porteur | 1 | 3 h 05 | élevée | — |
| L15 | Attributs en contexte : Positioning et Balance | `AC/04b`, `AC/06` | Positioning en défense ; Balance après contact | 2 | 4 h 05 ⚠ | moyenne | — |
| L16 | Solde de la liste de transition, partie 1 | `AC/08` | AC/08 (6 h 30) découpé en deux moitiés au lancement ; première moitié | 1 | 6 h 30 ⚠ | faible | L14 |
| L17 | Ballon au pied du porteur | `R/04e`, `R/04f` | le ballon n'est plus collé au porteur ; jouable par un adversaire entre deux touches | 2 | 4 h | moyenne | — |
| L18 | Contournement et défenseur face au dribble | `R/04g`, `R/04r` | contournement ; état du défenseur (élan, appuis, distance) | 2 | 3 h 45 | moyenne | — |
| L19 | Crochet et tacle glissé | `R/04h`, `R/04j` | crochet ; tacle glissé en dernier recours | 2 | 3 h 40 | moyenne | L18 |
| L20 | Marquage dos au but et cadrage en un contre un | `R/10l`, `R/10o` | coller, gêner le retournement ou passer devant ; reculer, orienter, sortir fort | 2 | 3 h 45 | moyenne | L18 |
| L21 | Protection du ballon et pression cumulée | `R/04i`, `R/04p` | protection dos au défenseur ; second adversaire au contact | 2 | 3 h 35 | moyenne | L17, L20 |
| L22 | Chasseur de ballon libre et tacle gagné | `R/11l`, `R/11u` | chasseur désigné stable ; possession propre ou ballon dévié après un tacle | 2 | 3 h | moyenne | L19 |
| L23 | Ballon disputé au sol et plafond d'engagement | `R/11t`, `R/28b` | duel au ballon libre ; plafond d'engagement autour du ballon | 2 | 4 h 05 ⚠ | moyenne | L22 |
| L24 | Se retourner au contact et jeu dos au but | `R/04o`, `R/04s` | retournement seulement si angle et espace ; remise, conservation ou jeu vers l'avant | 2 | 4 h | moyenne | L18, L20, L21, L22 |
| L25 | Feinte et changement de rythme | `R/04k`, `R/04l` | feinte de frappe ou de passe ; démarrage-arrêt | 2 | 4 h | moyenne | L18, L19 |
| L26 | Ballon échappé et validation des duels | `R/11n`, `R/04q` | ballon échappé après un contact perdu ; validation dos au but, protection, duels (mesure) | 1 | 3 h 25 | moyenne | L20, L21, L22, L23, L24 |
| L27 | Contrôle imparfait et contrôle orienté | `R/26a`, `R/36` | contrôle continu (plus de tout ou rien) ; direction du contrôle orienté | 2 | 3 h 40 | moyenne | L17 |
| L28 | Contrôle aérien et prise de balle en course | `R/37`, `R/38` | pied, cuisse, poitrine ; contrôler sans casser son élan | 2 | 3 h 35 | moyenne | L17, L27 |
| L29 | Physique du ballon : effet, rotation, validation | `R/14b`, `R/14c`, `R/14d` | enroulé ; rotation et rebond ; validation (mesure) | 2 | 4 h 20 ⚠ | moyenne | — |
| L30 | Tir de première intention et arrivée du ballon | `C/34a`, `C/34b` | reprise sans contrôle ; difficulté de frappe selon l'arrivée | 2 | 3 h 40 | faible | — |
| L31 | Volée et difficulté de passe selon l'arrivée | `C/34d`, `C/36a` | volée et demi-volée ; passe selon l'arrivée du ballon | 2 | 3 h 40 | faible | L27, L30 |
| L32 | Puissance de frappe et course du tireur | `C/35a`, `C/34c` | vitesse du tir selon Long Shots et l'élan ; élan et timing | 2 | 3 h 40 | faible | L30 |
| L33 | Hauteur visée, poteaux et barre | `C/35d`, `C/35c` | hauteur visée du tir ; poteaux et barre | 2 | 3 h 40 | moyenne | — |
| L34 | Tir au-dessus et ballon dévié | `R/05f`, `R/05i` | tir au-dessus par la vraie hauteur ; but sur ballon dévié, contre son camp | 2 | 3 h 40 | moyenne | — |
| L35 | Gardien : ballon libre et placement fin | `R/03m`, `R/03n` | course au point d'interception ; placement avant la frappe | 2 | 3 h 35 | moyenne | — |
| L36 | Gardien : contre-pied et tir masqué | `R/03l`, `R/05k` | anticiper le côté, être pris à contre-pied ; voir partir le ballon en retard | 2 | 3 h 55 | moyenne | L25, L29, L34 |
| L37 | Gardien : portée du plongeon et garde-fous | `AR/03d`, `R/32` | portée selon taille et détente ; garde-fous de la frappe et du gardien (mesures) | 1 | 3 h 20 | élevée | — |
| L38 | Erreur d'exécution continue de la passe | `R/23a` | erreur continue au lieu du tout ou rien (3 h 30) | 1 | 3 h 30 | moyenne | — |
| L39 | Centres : erreur continue et variété | `R/23b`, `AR/11` | erreur continue du centre ; centres variés | 2 | 3 h 25 | moyenne | L38 |
| L40 | Passes en retrait, en profondeur et lobées | `C/32a`, `C/32b` | passes en retrait et en profondeur ; passe lobée | 2 | 3 h 40 | faible | L38 |
| L40d | Réception et volume de la passe d'anticipation | — (créé le 08/12/2026, report du `L40b`) | course du receveur qui lit la passe, dosage, valeur perçue | 1 | 2 h 45 | faible | L40b |
| L41 | Lignes de passe anticipées et validation du QI foot | `R/33`, `R/35` | lignes qui vont se fermer ou s'ouvrir ; style reconnaissable (mesure) | 1 | 3 h 30 | moyenne | L11, L40 |
| L42 | Joueur libre : diagnostic et correction | `R/30a`, `R/30b` | options évidentes ignorées (diagnostic) ; voir et valoriser le joueur libre | 1 | 4 h 25 ⚠ | moyenne | — |
| L43 | Renversement et jeu long des défenseurs | `C/15d`, `C/15c` | renverser quand un côté est saturé ; jeu long après une récupération | 2 | 4 h 45 ⚠ | moyenne | L04, L40, L42 |
| L44 | Pressing et solutions de passe ; contacts entre coéquipiers | `C/27`, `R/11m` | effet du pressing sur les solutions (mesure puis réglage) ; contacts restants entre coéquipiers (diagnostic d'abord) | 1 | 3 h 50 | faible | — |
| L45 | Espaces candidats et soutien en angle | `R/25a`, `R/25c` | espaces lus dans le jeu ; offrir une ligne de passe | 2 | 3 h 50 | moyenne | L04 |
| L46 | Décrochage et dézonage | `R/25d`, `R/25f` | décrocher derrière le ballon ; dézoner et compenser | 2 | 3 h 25 | moyenne | L04, L45 |
| L47 | Fixer un défenseur et contre-appel | `R/25e`, `R/25g` | appel leurre ; se défaire du marqueur | 2 | 3 h 25 | moyenne | L06, L45 |
| L48 | Dédoublement et passe et va | `R/25i`, `R/31a` | dédoublement du latéral ; une-deux | 2 | 4 h 40 ⚠ | moyenne | L04, L45 |
| L49 | Validation du jeu sans ballon et des combinaisons | `R/25h`, `R/31b` | jeu sans ballon ; une-deux, triangles, remises (mesures) | 0 | 2 h 55 | élevée | L23, L31, L45, L46, L47, L48 |
| L50 | Allure continue, validation de la physique, trajectoires réelles | `R/29a`, `R/12g`, `R/27c` | moins de joueurs plantés ; validation physique et comparaison aux trajectoires réelles (mesures) | 1 | 4 h 25 ⚠ | moyenne | L49 |
| L51 | Défense centrale : sauts de place et profondeur tenue | `R/10b3`, `R/10c2` | sauts de la place de référence ; couverture de la profondeur pendant la passe | 2 | 3 h 20 | moyenne | — |
| L52 | Centre en retrait et trou au milieu | `R/10h`, `R/10i` | défendre le centre en retrait ; compenser un trou au milieu | 2 | 3 h 10 | moyenne | — |
| L53 | Posture du défenseur et piège du hors-jeu | `R/08g`, `R/09k` | voir ballon et adversaire ; monter la ligne au bon moment | 2 | 3 h 30 | moyenne | — |
| L54 | Validation de la défense | `R/10j`, `R/40`, `R/41` | défense collective, niveaux et profils, métriques de match (mesures) | 0 | 4 h 45 ⚠ | élevée | L02, L20, L23, L51, L52, L53 |
| L55 | Physique de la tête et remise de la tête | `R/15c2`, `R/15c4` | vitesse et direction après une tête ; passe de la tête | 2 | 3 h 40 | faible | — |
| L56 | Tête au but et tête du gardien | `R/15c3`, `R/15c1b` | tir de la tête ; gardien hors de sa surface | 2 | 2 h 25 | faible | L55 |
| L57 | Dégagement de la tête et seconds ballons | `R/15d`, `R/15e` | dégagement défensif ; seconds ballons après un duel aérien | 2 | 2 h 55 | moyenne | L22, L23, L55 |
| L58 | Gardien dans les airs et validation du jeu aérien | `AR/03a`, `R/15f` | sorties sur centres, capter ou boxer ; validation (mesure) | 1 | 2 h 55 | faible | L37, L39, L55, L56, L57 |
| L59 | Tireurs désignés et touche ordinaire | `R/16j`, `R/16k` | table des tireurs (sans effet seul) ; appels, marquage et remise rapide | 1 | 2 h 55 | élevée | — |
| L60 | Corner : placement offensif et défense | `R/16a`, `R/16b` | placement offensif ; zone, individuelle ou mixte | 2 | 3 h 25 | moyenne | L01 |
| L61 | Corner : appels, écrans et exécution | `R/16c`, `R/16d` | appels et écrans ; exécution (Corners) | 2 | 3 h 30 | moyenne | L29, L39, L59, L60 |
| L62 | Coup franc direct et touche longue | `R/16e`, `R/16f` | mur et frappe ; Long Throws | 2 | 3 h 20 | moyenne | L29, L32, L59 |
| L63 | Coup franc indirect et passe en retrait au gardien | `R/16h`, `R/21e` | loi 13 ; loi 12.2 | 2 | 3 h 20 | moyenne | L40 |
| L64 | Coup franc centré, penalty et validation des coups de pied arrêtés | `R/16i`, `AR/02a`, `R/16g` | placement des deux équipes ; penalty ; validation (mesure) | 2 | 4 h 35 ⚠ | faible | L59, L60, L61, L62, L63 |
| L65 | Arbitre : ce qu'il voit et gravité de la faute | `R/21a`, `R/21b` | décision sur ce qu'il voit ; gravité selon l'action | 2 | 4 h | moyenne | L19 |
| L66 | Fautes de contact au duel | `R/21c3`, `R/21c4`, `R/21c5` | charge dans le dos ; tenir ; contact irrégulier à la protection | 3 | 3 h 20 | moyenne | L18, L21 |
| L67 | Fautes du gardien et fautes aériennes | `R/21c2`, `R/21c7` | sorties sur ballon libre ; charge au saut, sortie aérienne | 2 | 2 h 35 | moyenne | — |
| L68 | Faute tactique, obstruction et sévérité de l'arbitre | `R/21c6`, `R/21c8`, `R/21j` | casser une transition ; contact léger toléré ; arbitre du jour | 3 | 4 h 20 ⚠ | faible | L18, L65, L66 |
| L69 | La main et hors-jeu, cas absents | `R/21d`, `R/21i` | loi 12 (main) ; rebond après un tir, déviation (loi 11) | 2 | 3 h 40 | moyenne | L63, L65 |
| L70 | Fatigue : exécution et lucidité | `R/20a`, `R/20b` | la fatigue dégrade le geste et la décision | 2 | 3 h 40 | moyenne | L38 |
| L71 | Récupération, forme du jour et validation de la fatigue | `R/20c`, `R/20f`, `R/20d` | récupération aux arrêts et à la mi-temps ; forme du jour ; validation (mesure) | 2 | 4 h 05 ⚠ | moyenne | L70 |
| L72 | Surcharges et profils individuels | `C/17`, `C/19` | surcharges et espaces libres ; profils et tendances | 2 | 3 h 40 | faible | L46, L47 |
| L73 | Limites connues et adaptation au score | `C/20`, `C/21` | les joueurs connaissent leurs limites ; score, temps et fatigue | 2 | 3 h 40 | faible | L70, L72 |
| L74 | Bravery et Leadership | `R/17b`, `R/17c` | se jeter pour contrer ; amortir la baisse après un but encaissé | 2 | 2 h 55 | moyenne | L73 |
| L75 | Gestes préférés avant la calibration | `AR/05a` | lignes de gestes préférés branchées (2 h 45) | 1 | 2 h 45 | moyenne | L39, L61, L64, L72 |
| L76 | Gestes techniques et choix du geste | `R/04m`, `R/04n` | passement, petit pont ; choix du geste et validation du dribble | 2 | 4 h 50 ⚠ | faible | L14, L17, L18, L19, L21, L24, L25, L75 |
| L77 | Passe en course et validation de la technique | `C/36b`, `R/39` | passe en course ; joueurs techniques reconnaissables (mesure) | 1 | 3 h 30 | moyenne | L18, L27, L28, L31, L32, L76 |
| L78 | Gestion du score selon le coach | `CG/02`, `CG/04` | gestion du score selon le style ; tout pour égaliser, gardien qui monte | 2 | 3 h 40 | faible | L58, L73 |
| L79 | Temps additionnel et révision à la mi-temps | `CG/09`, `CG/10` | règle commune du temps additionnel ; révision du plan à la mi-temps | 2 | 3 h 10 | moyenne | L01, L12, L78 |

### Calibration générale (3 lots, 3 tickets)

| Lot | Titre | Tickets fusionnés | Périmètre | Changements | Estimation | Confiance | Attend |
|---|---|---|---|---|---|---|---|
| L80 | Calibration, lot 1 : volumes, passes, rythme | `C/22a` | inchangé | 1 | 2 h | faible | L01 à L79 (tous les lots du moteur avant la calibration) |
| L81 | Calibration, lot 2 : tactique collective | `C/22b` | inchangé | 1 | 2 h | faible | L02, L03, L08, L43, L49, L50, L80 |
| L82 | Calibration, lot 3 : tirs, buts, arrêts de jeu | `C/22c` | inchangé | 1 | 2 h | faible | L33, L36, L81 |

### Après la calibration (10 lots, 20 tickets)

| Lot | Titre | Tickets fusionnés | Périmètre | Changements | Estimation | Confiance | Attend |
|---|---|---|---|---|---|---|---|
| L83 | Pied fort et postes naturels | `AR/04a`, `AR/04b` | pied fort, pied faible ; postes naturels | 2 | 3 h 40 | faible | L72, L82 |
| L84 | Finitions et lob du gardien | `AR/10a`, `AR/10b` | placée, puissante, enroulée ; lob et dribble du gardien | 2 | 3 h 40 | faible | L35, L36, L65, L72, L82, L83 |
| L85 | Gestes préférés après calibration et sorties de but | `AR/05b`, `C/15e2c` | lignes après calibration ; choix court ou long des sorties de but | 2 | 3 h 20 | moyenne | L75, L82, L83 |
| L86 | Cartons, prudence et simulation | `AR/09a`, `R/11o`, `R/21f` | fautes graves, cartons, expulsions ; prudence de l'averti ; simulation | 3 | 4 h 55 ⚠ | faible | L64, L65, L79, L82 |
| L87 | Mécanique du remplacement et blessures | `CG/05a`, `AR/09b` | remplacement en V2 ; blessures sur contact (remplacement forcé) | 2 | 3 h 40 | faible | L64, L71, L79, L82, L83, L86 |
| L88 | Remplacements tactiques et blessures sans contact | `CG/05b`, `R/20g` | selon score, style, cartons ; sans contact et crampes | 2 | 3 h 40 | faible | L78, L79, L82, L86, L87 |
| L89 | VAR et échauffourées | `R/21g`, `R/21h`, `AR/09c` | VAR buts, penalties, rouge et identité ; échauffourées | 3 | 5 h ⚠ | faible | L65, L69, L79, L82, L86 |
| L90 | Décision de remplacer et validation | `CG/05c`, `CG/05d` | qui sort et quand ; validation (mesure) | 1 | 3 h 30 | moyenne | L70, L78, L82, L86, L87, L88 |
| L91 | Jouer à dix | `CG/08` | resserrer, protéger l'axe | 1 | 2 h 05 | moyenne | L01, L07, L78, L82, L86, L87 |
| L92 | Validation indépendante | `R/18c` | 1 000 à 2 000 matchs (mesure) | 0 | 1 h 20 | élevée | L82 |

### Écran et mise en scène, en parallèle (9 lots, 22 tickets)

| Lot | Titre | Tickets fusionnés | Périmètre | Changements | Estimation | Confiance | Attend |
|---|---|---|---|---|---|---|---|
| E01 | Séquences d'occasion et taxonomie des moments | `MS/01a`, `MS/01b` | séquences fiables ; score d'intérêt | 0 | 2 h 55 | élevée | L03, L49, L86, L89 |
| E02 | Fenêtres, sélection et API des moments | `MS/01c`, `MS/01d`, `MS/01e` | fenêtres ; budget et modes ; moments dans l'API | 0 | 3 h 20 | élevée | E01 |
| E03 | Sélecteur et lecteur des moments | `EM/19`, `MS/01f`, `MS/01g` | match complet ou temps forts ; lecteur, barre et surimpressions | 0 | 5 h 05 ⚠ | moyenne | E02 |
| E04 | Moments clés, résumé et validation des modes | `MS/02`, `MS/03`, `MS/07a` | mode court ; résumé de 10 à 15 min ; validation | 0 | 3 h 35 | moyenne | E02, E03 |
| E05 | Célébrations et panneau du joueur | `MS/04`, `EM/15` | célébrations ; analyse du joueur sélectionné | 0 | 3 h 40 | moyenne | E02 |
| E06 | Gestes visibles et réactions des joueurs | `MS/05`, `MS/06` | chute, tacle glissé, plongeon ; protestations, fair-play | 0 | 3 h 40 | moyenne | L19, L36, L65, E05 |
| E07 | Écran avant-match : modale | `EAM/06`, `EAM/07` | coquille ; onglets, groupes, mini-cartes | 0 | 3 h 40 | moyenne | — |
| E08 | Écran avant-match : recherche et recette | `EAM/08`, `EAM/09`, `EAM/10` | recherche ; aléatoire ; finitions | 0 | 5 h 20 ⚠ | moyenne | E07 |
| E09 | Finitions de l'écran et validation après calibration | `EM/16`, `MS/07b` | accessibilité, performance, recette ; modes après calibration | 0 | 2 h 30 | moyenne | L82, E04 |

### Outillage (1 lots, 1 tickets)

| Lot | Titre | Tickets fusionnés | Périmètre | Changements | Estimation | Confiance | Attend |
|---|---|---|---|---|---|---|---|
| O01 | Preuve des décisions du propriétaire | `XD/08` | outillage du contrôle qualité | 0 | 2 h | moyenne | — |

⚠ : lot au-delà de 4 h (seuil de `CLAUDE.md`). Composé surtout de mesures ou d'écran : L54, E03, E08. L16 : `AC/08` (6 h 30), à couper en deux moitiés. À découper au lancement si le diff dépasse 400 lignes : L06, L11, L15, L23, L29, L42, L43, L48, L50, L64, L68, L71, L76, L86, L89.

Les lots de l'écran (E01 à E09) avancent en parallèle du moteur : ils ne touchent pas `v2engine/`. E06 attend L19 (tacle glissé), L36 (contre-pied du gardien) et L65 (arbitre). E09 attend la calibration (L82).

## 4. Tickets proposés à l'abandon, au déclassement ou à la clôture

| Ticket | Proposition | Raison |
|---|---|---|
| `R/52b` Recaler le tirage du choix du porteur | abandonner | essai S2 rejeté (buts 5,5 → 13,1) ; la série 53 à 57 a montré que l'excès de buts vient des pertes dans son propre tiers, pas du tirage du choix |
| `CG/06` Remplacements V1 selon le coach, le résultat et la fatigue | abandonner | remplacements de la V1 : animation V1 désactivée depuis le 24/10/2026, tickets V1 en sommeil supprimés le 27/11/2026 |
| `R/10d2` Protection de l'axe : un milieu prend en charge l'adversaire qui décr… | déclasser | en attente d'une référence réelle depuis sa création ; hors lots tant qu'aucun repère n'est trouvé |
| `AR/06` Enrichissement des données (gestes préférés, pied fort) | déclasser | enrichissement des données : action du propriétaire (scraping connecté), pas un ticket de code ; Claude prépare la liste à la demande |
| `R/15a2` Sélection des joueurs qui attaquent le ballon aérien | clore | implémenté le 29/11/2026 par fusion-sur-main/04a2 ; reste une clôture administrative (statut à corriger, pas de code) |

## 5. Points à trancher par le propriétaire

1. **Le principe des lots et l'ordre proposé** (section 3), en particulier :
   - `10e` (coulissement) avec `10m1` dans L02 ;
   - les styles (L07 à L13) après l'occupation (L04 à L06), car `13c`, `13d` et `13g` attendent `09g` et `09b`.
2. **La durée de 1,5 s du `10m1`**, proposée au `57e`, à revérifier au lancement (réserve A2 de l'expert).
3. **Les cinq tickets de la section 4** : `52b` et `CG/06` à abandonner ; `10d2` et `AR/06` à déclasser ; `15a2` à clore.
4. **Dépendances souples gardées avant la calibration :**
   - `30b` est « à coordonner » avec `C/22a` (L42 avant L80) ;
   - le volet cartons du `41` attend `AR/09a` (L86), après la calibration. L54 mesure le reste et laisse ce volet ;
   - `CG/09` (L79) : la règle commune passe avant ; le bilan se refait à la livraison de chaque cause (`AR/09a`, `09b`, `20g`, `CG/05a`), comme le prévoit le ticket.
5. **`AC/08` (6 h 30)** : le découper en deux lots au lancement (L16 et un L16 bis), comme son statut le demande déjà.
6. **Lots lourds (⚠)** : les accepter tels quels, avec découpage au lancement si le diff dépasse 400 lignes, ou les découper dès maintenant.
7. **Seuil de découpage** : relever le seuil de `CLAUDE.md` (section 6).
8. **Document des tickets restants** (point 7 de la demande) : généré après le GO, une fois les lots créés (`docs/agents/tickets-restants-2026-12-04.pdf`), sur le modèle du document du 27/11 (synthèse par phase, puis tableaux « Lot / Titre / Ce qu'il fait / Attend »), en PDF.

## 6. Modification de `CLAUDE.md` (proposée, écrite le 04/12/2026 après accord)

Section « Estimer la durée d'un ticket », dernière puce. Texte actuel :

> - Un ticket estimé au-delà d'environ 2 h est examiné pour découpage avant le code (seuil indicatif).

Texte proposé :

> - Un ticket ou un lot estimé au-delà d'environ 4 h de travail effectif est examiné pour découpage avant le code (seuil indicatif, relevé de 2 h à 4 h le JJ/MM/2026 : sur le PC, les tickets vont plus vite, et regrouper réduit le coût fixe de chaque clôture). Un lot regroupe des tickets du même mécanisme ; il garde une série avant/après par changement de comportement du moteur et vise au plus 300 à 400 lignes de code moteur (`docs/agents/revision-feuille-de-route.md`).

## 7. Mise en œuvre après le GO (point 6 de la demande)

- Un fichier par lot : `.scratch/<chantier>/issues/LNN-<titre>.md`, dans le chantier de son premier ticket. Il contient :
  - les tickets fusionnés, avec leur « What to build » repris ;
  - les dépendances entre lots ;
  - une estimation du lot, et des critères chiffrés par changement de jeu.
- Les anciens tickets ne sont pas supprimés : leur statut passe à « fusionné dans `LNN` (JJ/MM/2026) ». Les « Bloque » et « Blocked by » qui les citent pointent vers le lot.
- Les tickets mis de côté prennent leur nouveau statut (abandonné, déclassé, clos), avec la décision du propriétaire citée.
- `docs/PLAN_V2.md` reçoit une entrée « Révision de la feuille de route » et le tableau des lots.
- `CLAUDE.md` n'est modifié qu'après accord explicite (section 6).
- Clôture : `/valider-ticket-simulafoot` sous l'identifiant `projet/revision-feuille-de-route` (documentaire, sans code moteur), puis commit et push sur la branche de travail. La fusion sur `main` attend le GO.
- Puis le document des tickets restants, en PDF, sur le modèle du 27/11.

## 8. Correctif après la revue de clôture (04/12/2026)

L'expert a rejeté le premier passage (anomalie A1) : les liens des lots venaient des seuls « Blocked by » des tickets fusionnés, lus en partie. La calibration (`L80` à `L82`) n'attendait plus la plupart des lots qui changent le jeu : la règle du 22/11/2026 n'était plus portée par les liens. Correctif :

- **Liens recalculés** : pour chaque lot, union de ses liens d'origine et des renvois « → lots » des lignes « Blocked by » et « Bloque » de tous ses tickets fusionnés, lus par segment, puis rendus symétriques (« Bloque » de X = lots dont X est dans « Blocked by »). Graphe vérifié sans cycle par script.
- **Règle de la calibration explicite** : `L80` attend tous les lots `L01` à `L79` ; `L81` attend `L80` ; `L82` attend `L81` ; chaque lot de la phase « Après la calibration » attend `L82`. La piste écran (`E01` à `E09`) et `O01` gardent leurs seuls liens propres.
- **Renvois écartés comme souples ou mal lus** (aucun ne bloque) : bilan complet du `CG/09`, refait à la livraison de chaque cause ; lignes du `AR/05b`, branchées à la livraison de leur ticket porteur ; « recommandé avant » du `32` ; volet cartons du `41` (section 5) ; « passe après `22c` » écrit dans une ligne « Bloque » ; `30b` « à coordonner » avec `22a` (`L42` reste avant `L80`) ; « clos par `22c` » du `22a`, qui n'est pas une dépendance (anomalie A3, renvoi `L82` retiré du `22a`).
- **Ordre** : un seul lien vers un lot de numéro plus grand, `L06` (validation de l'occupation, `09h`) qui attend `L23` (plafond d'engagement, `28b`). Le document des tickets restants le place dans la bonne vague.
- **Lots lourds** (réserve A2) : marque ⚠ au-delà de 4 h, le seuil de `CLAUDE.md`, au lieu de 4 h 30 (19 lots).

## 9. Leçons des échecs (journal, ticket `v2-realisme/L115`)

Une ligne par ticket retiré ou correctif annulé, ajoutée au moment de l'échec (règle de `CLAUDE.md`, section « Méthode »).

| Échec | Leçon |
|---|---|
| `52b` | le symptôme (buts) venait d'une autre couche (pertes dans son propre tiers) : diagnostic avant recalage |
| `10m1` | recul de ligne à la perte, dégradé quatre fois sur quatre : une exception de bascule ne remplace pas la bascule (`L105`) |
| `L108c` | réduire l'allure ne réduit pas un mouvement incessant : la cause était la décision de bouger (`L112`) |
| `L111` | corriger le prix d'une seule option déplace le risque vers l'option voisine, plus mal payée (relances longues) |
| `L98c` | effet noyé : le défaut venait de l'empilement des couches ; inventaire avant correctif |
| `L113` (1re version) | marge trop large : charge en hausse ; une constante de temps sans attribut ni repère est refusée |
| `L98` (rustine résiduelle, vue au `L115`) | un point fixe déguisé en référence mobile reste une rustine : le point tenu avance par sauts de 1 m (`bloc.py:801-825`) et `L98` a été validé sans que ce défaut soit vu ; un ticket validé peut contenir une rustine résiduelle, l'audit n'est pas un exercice unique |
| `L115` (+ 42 %) | une condition de GO qui exige une lecture de code ou une rédaction de tickets s'estime avant d'être acceptée : le prochain GO porte une ligne « surcoût estimé : X » |
| `L123` (porte C, retirée avant le lancement) | une porte placée juste après le lot de validation de son thème refait sa mesure de clôture et ne couvre aucun risque de plus : lire le tronc commun contre la porte précédente à la clôture de ce lot suffit (`L50`), la porte suivante (`L124`) reprend les métriques du thème |
| `L117` (variante temporelle, écartée le 11/12/2026) | un délai de réaction appliqué comme durée de relais ne borne pas l'avance : un compte à rebours qui repart à chaque changement du premier arrivé laisse le titulaire jusqu'à 4,6 s, et un relais au centième près fait osciller le chasseur ; la règle d'avance d'arrivée (délai de celui qui déloge) a été gardée, rejouée sur les graines 100 à 199 avant décision |
| `L120` (correctif retiré le 11/12/2026, clos sans correction) | lisser une référence (terme de pression gardé sur le receveur pendant la passe) ne lisse pas la dernière ligne qui la suit : lu au départ, il saute encore à la réception (− 16 % seulement) et avance la réaction de la ligne (face-à-face + 7,7 %) ; relu en continu, il multiplie les petits sauts ; les deux font se retourner davantage les défenseurs (+ 4 %). Mesurer l'effet visible (retournements) avant de choisir quelle référence lisser ; une version qui atteint le critère par un écart au modèle validé n'est pas une réserve |
| `L119` (réserve A1 sans ticket ouvert, vue au `L105`) | une réserve de l'expert qui touche le moteur doit porter son ticket le jour où elle est acceptée : la décision d'urgence non mise à jour par la loi du `L119` (A1) a été rangée dans un ticket au périmètre différent (`L105`, bascule homogène, prémisse fausse) au lieu d'être corrigée dans le `L119` ou dans un ticket dédié ; elle aurait dû être dans le `L119` |
| `L117` (réserve « à relire à la porte A » sans référence, vue au contrat du `L121`) | une réserve « à relire » doit dire **contre quoi** elle se relit : la charge MDC et MC acceptée au `L117` (+ 5,5 et + 5,1 % contre `main`) serait sortie rouge par construction à la porte A, comparée à `main` avec une bande de 5 % ; même piège que les figés du `L119`. Toute dette acceptée nomme sa base de relecture le jour de l'acceptation (même leçon que A1 du `L119`) |
| porte A (`L121b`, charge des DC, 12/12/2026) | réserve acceptée sans référence de comparaison définie = piège à la porte : la charge MDC et MC du `L117`, acceptée « à relire » sans dire contre quoi, aurait été rouge par construction contre `main` ; la charge des DC, hors de la réserve, est sortie rouge sur 0 à 99. Toute dette nomme sa référence, son seuil et sa porte de relecture (tableau des dettes de `portes.md`) |
| porte A (`L121b`, 12/12/2026) | réserve sans ticket ouvert = dette qui s'évapore : coulissement (0,25 contre 0,39), Teamwork dans la distance et départ arrêté du test de scène du `L105` n'avaient pas de ticket ; créés (`L125`, `L126`, `L127`) avant la fusion du thème A |
| `L128` puis `L129` (hypothèse « artefact d'étiquette » avancée deux fois, démentie deux fois par la lecture du code, 12/12/2026) | avant de formuler une hypothèse d'artefact de mesure, lire le code de la sonde : clé de comptage, dénominateur, ce qui est lu (rôle ou action affichée). La 3b compte par rôle, et l'étiquette « tenir sa place » porte le même nom que le rôle ; la lecture aurait évité deux allers-retours avec le propriétaire |
| porte A (`L121b`, trou de process QC) | le QC n'a pu vérifier que le contrat était commité avant les séries (pas de `git` ni d'horodatage) : le dossier de clôture d'une porte joint le commit du contrat et l'heure des relevés (`portes.md`, « Trace du contrat ») |
| `L132` (option (a), retirée le 13/12/2026) | faire suivre au joueur la vitesse d'une référence qui s'arrête et change de sens environ 12 fois par minute lui transmet ces arrêts (une vitesse suivie passe par zéro à chaque demi-tour ; 3b + 9 %), alors que le retard de l'ancienne loi les filtrait ; avant de faire suivre une référence, mesurer ses changements de sens à l'échelle du pas (0,1 s, pas seulement sur 0,5 s) et établir s'ils sont légitimes ; même famille que le `L120` |
| `L94` (R5 et dernier défenseur, retirés au `L140a`, 14/12/2026) | une exception par poste qui réécrit le prix de la perte pour une seule option masque un défaut commun à tous les porteurs : mesurée seule, elle portait 25 fois l'effet chez le gardien et presque rien chez le central ; elle a été validée parce que la question au propriétaire ne disait pas qu'elle était une rustine : une proposition de correctif dit désormais si elle agit sur la cause ou sur le symptôme (règle « Aucune rustine ») |
| `L51c` (clos sans correction le 16/12/2026) | une référence lue par un seul joueur porte les sauts de sa perception (changement de lecteur, vue rafraîchie) ; mettre en commun ce que voient plusieurs joueurs retire les sauts mais efface l'angle mort voulu (M2 : 28,3 % -> 2,3 %) : mesurer l'angle mort, pas seulement les sauts, avant de proposer une perception partagée ; une hypothèse de cause (le gain) se vérifie en boucle ouverte avant la question (réfutée : 23 %) |
| `L53a`, volet « signaux » du `09k` (non repris le 16/12/2026, DEC-064) | la ligne qui ne monte pas après une passe en retrait ou un porteur dos au but est, dans environ 80 % des cas, déjà à une limite validée (piège de `TRAP_DEPTH_M`, ligne plus lente que l'attaquant, pression maximale) : mesurer ce qui retient un comportement « manquant » avant d'ajouter un déclencheur ; un seuil sur un volume de mouvement (montées en vol) ne sépare pas le geste juste du geste fautif : déclarer la population visée (passes vers l'avant) avant la série (réserve A1 de l'expert) |
| `L53c` (correction retirée le 17/12/2026, DEC-069) | supprimer un mouvement mesuré (la ligne qui monte pendant le vol d'une passe vers l'avant : 14,4 % -> 0,3 %) ne corrige pas un symptôme qu'on lui a attribué par la décomposition de ce mouvement : les défenseurs qui traînent (rapport 1,01) sont en retard sur une montée faite avant la passe ; concrètement, le symptôme était compté au départ de la passe, avant la phase que la correction modifiait, et la part « 72 % par le mouvement continu » portait sur une fenêtre surtout prise pendant la possession adverse : vérifier, avant le code, que la fenêtre où l'on compte le symptôme recouvre la phase que la correction change ; à défaut, vérifier en boucle ouverte que le symptôme visé suit la cause (geler le terme sur un échantillon court et compter le symptôme), pas seulement que la cause est la plus grosse part ; un critère pré-enregistré sur le symptôme a évité de livrer une correction sans effet utile et qui coûtait des hors-jeu |
| `L96` (correction retirée le 17/12/2026, DEC-070 à DEC-072) | une règle qui ne bouge qu'une dimension (la largeur du latéral opposé : 5,0 -> 12,8 m de l'axe) ne peut pas tenir un seuil posé sur une distance (ailier à plus de 15 m de tout défenseur : 71,1 % -> 53,1 %, cible 30 %) quand l'écart restant est dans l'autre dimension (environ 17 m en longueur) : décomposer la distance du symptôme en largeur et en longueur avant de poser le seuil ; une prémisse chiffrée du contrat (vol de 1,9 s) se vérifie sur la grandeur que la règle lira (vol d'un renversement d'une aile à l'autre : 3,9 s au modèle, 2,6 s au plafond), pas sur un échantillon voisin ; une décision antérieure du propriétaire sur le même attribut (Pace par le plus lent de la ligne, 13/12) se rappelle dans la question, avant son accord ; une borne vers une place doit rester du côté de l'adversaire qu'elle surveille (ailier hors de portée : le latéral repartait au-delà de lui, transition 14,2 % -> 18,3 %) ; une sonde modifiée se réessaie sur un match court avant une série |
| `L08c` (correction retirée le 17/12/2026, DEC-079) | une règle de sortie jugée à un événement (le changement de porteur) doit trancher par écrit les cas où l'événement ne se produit pas, ou se produit sans rien à juger (porteur qui garde le ballon, arrêt de jeu, aucun receveur à moins de `FOLLOW_M`) : sinon l'épisode n'a plus de fin (contre-pressings au-delà de 10 s 6,5 %, seuil 5 % ; médiane de ces épisodes 26,2 s, 311 sans aucun changement de porteur) ; la sonde d'entrée simulait la règle sous le plafond de 5 s qu'elle devait retirer, et ne pouvait donc pas voir la queue : simuler une sortie par condition sans le plafond qu'elle remplace, et lire le 95e centile avant le code ; un critère principal se vérifie contre l'ordre de grandeur de l'effet avant le code (C1 de fatigue intenable : 0,1 à 0,25 s contre des marges étalées sur plus de 2 s, DEC-078) |
| `L170` (correction retirée le 18/12/2026, DEC-126) | une règle qui remplace une durée fixe se mesure, dès le palier d'entrée, sur les métriques de la porte de sa phase et pas seulement sur la grandeur qu'elle corrige : le palier du `L170` rejouait la règle dans la sonde mais n'y lisait que la durée des épisodes, alors que le `L08c` avait déjà montré le même écart de porte 1 (+ 5,9 / - 6,0 %) ; une décomposition par strate (pressing actif ou non × situation × moitié) tranche entre effet du temps de pressing et défaut de structure en une série : ici l'écart naissait dans les strates, y compris dans les strates classées sans pressing (définitions différentes entre les séries : la série avant classe « pressing » toute la fenêtre fixe de 5 s, la série après range « sans pressing » les instants qui suivent une sortie par condition ; écart hors pressing non établi) (composition - 7 % et - 21 %), et la couverture reculait surtout dans la moitié adverse ; une stratification sur un état que la règle modifie repose sur une définition commune aux deux séries (par exemple « dans les 5 s qui suivent un déclencheur » des deux côtés) |
| `L08d` (correction retirée le 18/12/2026, DEC-129) | trois règles différentes (sortie par la course, sortie à l'arrêt de jeu, entrée par la course) avec la même signature de porte désignent une fonction que la chose retirée remplit par accident : avant une quatrième règle, lire ce qui produit la métrique (ici, aucun rôle `COUVERTURE` dans la moitié adverse, condition du `v2-collectif/07` jamais relue après le pressing d'équipe) ; la sonde d'entrée l'annonçait (22 % des affectations auraient passé la règle, aucun gradient par Pace ni Acceleration) et ne portait pas de seuil d'arrêt |
| `L08b` (correction retirée le 18/12/2026, DEC-130) | un critère d'effet se dimensionne avant la série par un calcul de puissance : taille d'effet attendue (ici + 1,3 point d'engagement, soit environ + 0,09 récupération haute par match) contre la demi-largeur de l'intervalle à la taille prévue (environ 0,54 à 200 matchs) ; le calcul se faisait avec les données du `L08d` et montrait C2 hors d'atteinte ; un levier qui multiplie la cote d'une probabilité déjà proche de 1 (0,87) ne crée pas de contraste : lire la base avant de poser un levier de style |
| `L178` à `L181` (retirés le 19/12/2026, DEC-152) | une transformation d'entrée sur le rang (percentile) se juge d'abord par une table de faisabilité sans match, sur la distribution réelle : quand la note haute de la plage visée est déjà au dernier décile (80 au P86 à P98), toute courbe sur le rang comprime le haut et ne gagne qu'en écrasant la majorité ; avec deux gardes (haut et bas) à 0,95, aucune transformation monotone ne dépasse + 28 % ; la visibilité se corrige alors dans le branchement de l'attribut (amplitude de son effet), pas dans sa forme d'entrée ; une garde du haut sans garde du bas laisse passer des courbes absurdes |
| porte 1 (`L142`, trois rouges confirmés le 19/12/2026, DEC-154) | un ticket systémique qui attend une porte déclare dans ses critères toutes les lignes du contrat de cette porte (ou de la porte A si le contrat n'est pas encore écrit), pas une sélection : au `L163`, ballons libres disputés et course rapide des DC étaient déjà significatifs dans sa comparaison, hors de ses huit indicateurs déclarés, et ne sont apparus qu'à la porte |
| `L173` (couvreur retiré le 19/12/2026 par le propriétaire, DEC-157 ; `L176` retiré avec lui) | critère principal tenu (couverture 41,0 → 62,7 %, batterie sans alerte) mais retiré : dans le pressing haut, l'effectif est fixe et tout rôle ajouté se prend sur un autre (ici un marqueur : receveurs proches marqués − 8,7 %) ; le contrat d'un rôle nouveau nomme d'avance qui le paie et le prix admis, et un critère compté sur une étiquette de rôle (`MARQUAGE`) se double d'un critère d'effet (réussite des passes, M1) avant la série ; quatrième essai retiré sur D-36 après `L08c`, `L170`, `L08d` : diagnostic de disponibilité (`L182`) avant tout correctif |
| `L182` (règle « négatif » appliquée, lecture démentie, 19/12/2026, DEC-161 ; réserve A3 de l'expert) | une règle de diagnostic ne relie une classe à une cause que si sa métrique mesure cette cause : « effectif saturé » se lit sur la part sans aucun disponible, à tout temps, pas sur une part « à temps » ; le `L182` mesurait des temps (disponibles trop loin) et sa branche négative concluait à la saturation, démentie par 0,0 % d'échantillons sans disponible ; le contrat d'un diagnostic écrit, pour chaque classe, la ligne qui porte sa cause |
| `L183b` (partie correctif retirée le 19/12/2026 par le propriétaire, sans code moteur, DEC-167 ; clos en mesure seule) | un contrefactuel de place doit porter les bornes existantes de la loi qu'il corrige : la décomposition du `L183` (DEC-164) et le modèle de DEC-166 déplaçaient la place du bloc sans le plafond de la dernière ligne, qui bloque la montée dans 79,6 % des secondes (sonde M1) ; mesurer l'ampleur et la composition d'un correctif calculé sans l'appliquer, avant le code, a évité un correctif qui aurait glissé le bloc de 15 m vers le ballon et vidé le côté opposé (+ 27,8 points) |
| `L20a2` (correctif non créé, Q0 négative le 20/12/2026, DEC-175 ; clos en mesure seule) | une capacité mesurée avec un délai de réaction compté à l'arrêt rend le test aveugle quand le délai égale la durée de l'action (0,72 s contre un vol de 0,6 s) : l'autotest doit inclure une durée réaliste, et le modèle du délai (élan gardé) se fixe avant la série, sur la loi du moteur (`time_to_reach_s`, `delay_s`) ; même en A, un contrefactuel dont la tolérance (1 m) est plus fine que l'effet cherché et dont la durée d'action ne dépasse pas le délai ne voit presque pas la variable testée (Q0 2,8 %, cause non confirmée, réserve A1 de l'expert) : mesurer aussi la grandeur d'intérêt elle-même (proximité à la réception) |
| `L20a3` (étape 2 non créée malgré C0 positive, décision du propriétaire du 20/12/2026, DEC-178 ; clos en mesure seule) | une condition de faisabilité remplie (« coller » atteignable dans 7,9 % des cas, au-dessus du seuil de 5 %) ne suffit pas à créer un correctif : il faut aussi que la mesure désigne la couche où naît le défaut ; ici l'écart à la réception était hérité du départ de la passe (marqueur bien placé encore à sa distance dans 77,7 %, témoin sans passe 86,4 %), et le mécanisme visé aurait fait une seconde couche pour environ un cas par match ; une règle pré-enregistrée « positive : correctif » doit écrire aussi le poids minimal du cas et la couche attendue, et un témoin sans l'événement (fenêtre de même durée) se sélectionne au début de la fenêtre, jamais à sa fin (tautologique à 100 %, vu à l'essai) |
| `L20b1` (critères 1 et 2 du correctif jugés sur un instrument démenti, 20/12/2026, DEC-182) | un instrument de rotation ne mesure pas une position : `h1_sign` comptait le sens dans lequel la cible du presseur tourne depuis son approche directe, si bien qu'un presseur venu de l'axe qui se place entre le porteur et le but était compté « vers la touche » ; la statistique avait été corrigée au niveau 1 (DEC-179) contre un biais de compacité, sans être essayée sur le cas qui doit passer ; avant toute série, l'autotest d'un instrument inclut le cas que le correctif doit produire (ici, presseur venu de l'axe qui rejoint la ligne porteur → but, compté « fermé ») et celui qu'il doit refuser ; une statistique relative (écart à un contrefactuel) se vérifie contre la grandeur absolue qu'elle prétend décrire. |
| `L20b1` (correctif retiré le 20/12/2026, défaut non confirmé par la mesure corrigée, DEC-184 et DEC-186) | une classe de mesure doit être prouvée atteignable par la loi mesurée, sur toute la plage des attributs qui la règlent : la correction C1 (DEC-183) comptait « ouvert » une cible à plus de 1,5 m du chemin alors que la cible est à la distance d'arrêt (0,8 à 1,6 m) du porteur, si bien que la catégorie était vide par construction et l'issue fixée ; l'essai de 2 matchs l'a montré, la vérification à la main sur l'ancien moteur a ensuite trouvé deux erreurs de comptage (touche longue et contrôle raté comptés comme pertes) ; sur le fond, déplacer la cible d'un défenseur ne prouve rien tant que le porteur n'y réagit pas : la décision portait sur la réaction du porteur (S2), et elle a tranché contre le correctif ; une règle « sans seuil d'ampleur » (DEC-182) n'exempte pas d'un calcul de puissance déclaré avant la série (effet attendu comparé à l'incertitude ; ici fait a posteriori, réserve A1) ; règle générale inscrite au protocole (DEC-185). |
| `L186` (correctif retiré le 20/12/2026 par sa règle, garde des récupérations totales en échec, DEC-188) | un filtre de déclenchement juste à l'écran peut coûter ce que l'équipe gagnait par le déclenchement qu'il retire : le pressing lancé sur un receveur hors difficulté récupérait autant que l'autre (14,9 % contre 14,7 % pendant la fenêtre, 27,8 récupérations par équipe et par match), si bien que filtrer a ôté 21,9 points de temps en pressing et 8 récupérations par match ; la base l'avait montré avant le code et le contrat l'avait nommé (« la garde décide si ces ballons sont repris ailleurs ») ; quand la base montre que la classe retirée porte autant de résultat que la classe gardée, le contrat écrit, avant le code, par quel chemin ces ballons seraient repris ailleurs, et sans chemin nommé le correctif ne se code pas : on mesure d'abord comment cette classe récupère (question ouverte de D-37, porte 2) |
| `L186` (paire Anticipation + Teamwork, DEC-189 : scène rare écrite pendant la série, non avant comme le demandait le propriétaire ; réserve A1 de l'expert, acceptée le 20/12/2026 avec étiquetage) | une preuve demandée « avant la série » s'écrit avant de lancer la série, même quand elle ne dépend pas de la série : trouvée après, elle reste valable pour l'existence du cas mais porte l'étiquette « preuve post-hoc » (existence seulement, fréquence non revendiquée, rôles vérifiés par mutation sur le moteur actuel) et ne peut fonder aucun critère de fréquence ou de typicalité sans une scène pré-enregistrée ; un instant relevé sur un moteur ensuite retiré se nomme comme tel dans le test |
| `L185` (étape 2 non créée, décision du propriétaire du 19/12/2026, DEC-172 ; clos en mesure seule) | une définition à deux conditions liées par « et » peut produire l'issue à elle seule : quand une condition est presque toujours fausse (porteur tourné vers le but adverse environ 90 % du temps), la part mesurée dit la rareté de la condition, pas la cause ; avant la série, vérifier sur l'essai la fréquence de chaque condition seule, et lire en plus la conséquence de jeu (ici, les récupérations : pressings couverts et découverts récupèrent autant) avant de laisser une part décider d'un correctif ; une relance sur d'autres graines du même moteur ne corrige pas une définition choisie après la mesure |
| `L20a1` (v1 et v2 annulées le 20/12/2026, v3 retenue, DEC-174) | un critère sur le résultat final (« dos au jeu au-dessus de 50 % ») doit d'abord vérifier que la géométrie le permet (72 % des réceptions avec contact ne pouvaient pas finir dos au jeu) ; une règle de perception recalculée à chaque pas avec un délai de réaction recompté change d'avis en cours de vol ; lue au seul départ de l'action, elle manque l'adversaire qui arrive pendant celle-ci : la lecture se fait au départ, puis à chaque événement de perception (tour de tête, contact senti), à sens unique |
| `L184b` (2b non créée, règle « négatif » appliquée le 19/12/2026, DEC-170 ; clos en mesure seule) | un déclencheur peut être atteignable et pourtant faux : l'hypothèse « l'atteinte manque » visait la faisabilité du pressing, alors que les chiffres montrent un déclencheur sur l'événement (le ballon recule) et non sur la difficulté du receveur (85,8 % face au jeu, récupérations presque égales, 15,9 contre 13,8 %) ; le diagnostic d'un déclencheur mesure d'abord si l'événement porte le signal réel (receveur en difficulté), avant la faisabilité de la réponse ; mesurer l'orientation et la pression en information dans la même sonde a donné la piste suivante sans seconde série |
| `L175` (retiré par sa règle le 19/12/2026, DEC-162) | un lot écrit sur un majorant ne se lance pas avant de remesurer la grandeur réelle : la lecture C du `L171` (37,6 %, suiveurs cumulés depuis le lancement) laissait croire à une base saturée ; la mesure par pas donne 32,1 %, déjà dans la cible, le nombre de suiveurs étant plafonné par les receveurs proches et non par le tirage ; le garde-fou écrit au ticket a arrêté le lot avant le code ; quand un diagnostic qualifie un chiffre de majorant, le lot qui en dépend commence par sa remesure, et la saturation se cherche aussi dans le temps (fréquence, durée), pas seulement dans le nombre |

## 10. Ordre unique des phases (13/12/2026, ticket `L136`)

L'ordre des lots de la section 3 est remplacé par **six phases** fermées chacune par une porte (assainissement, structure d'équipe, défense, gardien, attaque, match complet puis calibration), avec quatre règles d'ordre et des garde-fous automatiques : `.scratch/v2-realisme/issues/L136-ordre-unique-des-phases.md` et `CLAUDE.md`, « Ordre unique des phases ». Les sections 1 à 8 restent comme historique ; les dépendances (« Blocked by » des fiches) ont été contrôlées mécaniquement contre l'ordre des phases après la revue de l'expert (13/12/2026) : exceptions de placement (`L58` en phase 4, `L75` en phase 5), dépendances levées par la décision du 09/12/2026 (lots d'importance 3 après la calibration) et lots découpés, tous nommés au `L136`, section 2.

## Annexe : inventaire des tickets ouverts

214 tickets. Priorité et estimation telles qu'écrites dans le ticket (vide : non renseignée). Mécanismes : fichiers ou fonctions du moteur cités dans le ticket (extraction automatique, indicative). Dépendances : texte des lignes « Blocked by » et « Bloque », abrégé.

| Ticket | Titre | Statut | P | Estimation | Blocked by | Bloque | Mécanismes | Lot |
|---|---|---|---|---|---|---|---|---|
| `EAM/06` | 06-coquille-de-la-modale | à faire | — | — | 03 | — | — | E07 |
| `EAM/07` | onglets, groupes, grille de mini-cartes — 2 h (moyenne) | à faire | — | — | 06, 01, 02b | — | — | E07 |
| `EAM/08` | 08-recherche-intelligente | à faire | — | — | 07 | — | — | E08 |
| `EAM/09` | 09-aleatoire-dans-le-filtre | à faire | — | — | 07 | — | — | E08 |
| `EAM/10` | 10-finitions-et-recette | à faire | — | — | 02, 03, 04, 05, 06, 07, 08, 09 | — | — | E08 |
| `XD/08` | Preuve des décisions du propriétaire pour le contrôle qualité | à faire | — | — | aucun. | aucun. | — | O01 |
| `AC/04b` | Positioning en défense : couverture de la profondeur et placement sur les ligne… | à faire | P2 | 2 h 20 | 01, 02. | — | anticipation.pass_readers, bloc.positioning_error_m | L15 |
| `AC/05` | Flair : goût du risque dans la décision du porteur | à faire | P2 | 1 h 55 | 01, 02. | — | scripts/measure_v2_meilleur_choix.py, decision.backheel_idea_probability, decision.choose_action | L14 |
| `AC/06` | Balance après contact : conduite, contrôle et frappe en déséquilibre | à faire | P2 | 2 h 05 | 01, 02. | — | duel._balance_curve | L15 |
| `AC/07` | Mise aux normes des tickets à venir : contexte et poids dans chaque ligne « Att… | à faire | P2 | 1 h 30 | aucun (peut suivre 01 et 02 pour citer les noms de contextes). | — | — | L14 |
| `AC/08` | Solde de la liste de transition : deux contextes pour chaque attribut encore cl… | à faire — à découper en lots … | P2 | 6 h 30 | 02 ; `v2-collectif/15b1` (premier contexte de Vision et Anticipation) ; ticket 07 (pour repérer les contextes… | — | contextes.py | L16 |
| `AR/02a` | Penalty | à faire | — | — | `v2-collectif/29` (livré), `v2-collectif/30` (fautes sifflées) ; `v2-collectif/28a` et `28b` (calcul et issue… | 09a ; 03 (a, b, c) ; `v2-coach-et-gestion-de-match/05a` ; `v2-collectif/22a`. Alimente le temps additionnel (… | ui/src/utils/matchStats.js, match.py | L64 |
| `AR/03a` | Gardien dans les airs : sorties sur centres, capter ou boxer | à faire | — | — | 01, 02 (a, b), `v2-hauteur-ballon/03`. | `v2-coach-et-gestion-de-match/04` ; `v2-collectif/22a`. | — | L58 |
| `AR/03d` | Gardien : portée du plongeon selon la taille et la détente (Agility) | à faire | — | 1 h 55 | `03b1` (livré). | `v2-collectif/22a` (tout ce qui change le jeu passe avant la calibration, décision du 22/11/2026) ; `03a` (mê… | shooting.py, shooting.keeper_profile, shooting.keeper_reach_m, shooting.py | L37 |
| `AR/04a` | Pied fort et pied faible | à faire | — | — | `v2-collectif/19` ; passe après `v2-collectif/22c` (contrôle de non-régression). | 10a (côté ouvert ou fermé selon le pied fort, sans bloquer) ; lignes « Pied » du catalogue, ticket 05b (05 dé… | — | L83 |
| `AR/04b` | Postes naturels | à faire | — | — | `v2-collectif/19` ; passe après `v2-collectif/22c` (contrôle de non-régression). | `v2-coach-et-gestion-de-match/05a` (entrant hors de son poste naturel). | — | L83 |
| `AR/05a` | Gestes préférés, lignes branchées avant la calibration | à faire | — | 2 h 45 | `v2-collectif/19` pour le principe ; chaque ligne est branchée quand son ticket porteur est livré (ouverts : … | `v2-realisme/04n` (penchants de fréquence du geste de dribble : le 04n les lit dès que la ligne « Conduite et… | decision.py, decision.py | L75 |
| `AR/05b` | Gestes préférés, lignes branchées après la calibration | à faire | — | 1 h 40 | 05a (même mécanisme de biais) ; chaque ligne est branchée quand son ticket porteur est livré (04a, 09a, 09c, … | — | — | L85 |
| `AR/06` | Enrichissement des données (gestes préférés, pied fort) | à faire | — | — | — | — | scrape_fminside_attributes.py | déclasser |
| `AR/09a` | Fautes graves, cartons et expulsions | à faire | — | — | 02a (penalty), 07a (duels), `v2-collectif/29` (livré), `v2-collectif/30` ; passe après `v2-collectif/22c` (co… | 09b, 09c ; `v2-realisme/11o` (prudence au tacle selon le risque de carton, ajouté le 16/11/2026) ; `v2-realis… | duel.foul_severity | L86 |
| `AR/09b` | Blessures | à faire | — | — | 07a (contacts du duel), 09a (gravité de la faute), `v2-coach-et-gestion-de-match/05a` (remplacement forcé), `… | `v2-coach-et-gestion-de-match/05b` (cas « blessure ») ; `v2-realisme/20g` (blessures sans contact et crampes)… | — | L87 |
| `AR/09c` | Échauffourées | à faire | — | — | 09a, `v2-collectif/30`, `v2-coach-et-gestion-de-match/09` (règle commune du fond du temps additionnel, ajouté… | aucun. Alimente `v2-mise-en-scene/03` (les échauffourées s'ajoutent au résumé à leur livraison) sans le bloqu… | — | L89 |
| `AR/10a` | Finitions : placée, puissante, enroulée, première intention | à faire | — | — | `v2-collectif/28a` et `28b`, `v2-collectif/19` (principe des penchants), `v2-collectif/22c` (passe après la c… | 10b. | shooting.AIM_INSIDE_POST_M | L84 |
| `AR/10b` | Lob et dribble du gardien | à faire | — | — | 10a, 03b, 07a ; `v2-realisme/21b` (gravité de la faute), `v2-realisme/03l` (gardien qui part tôt) ; `v2-haute… | aucun. | match.py, match.py | L84 |
| `AR/11` | Centres variés | à faire | — | — | 01 (centres et jeu aérien), `v2-collectif/28b` (issue du tir), `v2-collectif/29` (mode de ballon, livré) ; `v… | — | — | L39 |
| `CG/02` | Gestion du score selon le style du coach | à faire | — | — | 01 ; v2-collectif/21 (qui doit exposer l'adaptation au score comme des paramètres modulables). | 05b ; 05c (ajouté le 26/11/2026, audit des remplacements) ; 08, 10 (ajouté le 26/11/2026, audit de la gestion… | v2_indicators.py | L78 |
| `CG/04` | Tout pour égaliser : risques maximaux et gardien qui monte | à faire | — | — | 02, 03 ; v2-attributs-restants/01, 02b (corners et coups francs travaillés) et 03 (a, b ; Eccentricity au 03b… | — | v2_indicators.py | L78 |
| `CG/05a` | Mécanique du remplacement en V2 | à faire | — | — | 07 (livré), 03 ; `v2-collectif/12` ; `v2-attributs-restants/02a`, `02b` (arrêts de jeu, dépendance d'origine,… | 05b ; `v2-attributs-restants/09b` (remplacement forcé) ; 05c, 05d (ajoutés le 26/11/2026, audit des remplacem… | added_time.BACKGROUND_S, perception_memory.update | L87 |
| `CG/05b` | Remplacements tactiques selon le score, le style, les cartons et les blessures | à faire | — | — | 05a, 01, 02 ; `v2-attributs-restants/09a` et `09b` pour les cas « carton » et « blessure » (ajoutés à leur li… | 05c, 05d (ajoutés le 26/11/2026, audit des remplacements). | — | L88 |
| `CG/05c` | Décision de remplacer : qui sort, selon la fatigue, le carton, la performance e… | à faire | — | 2 h 10 | 05a, 05b, 02 ; `v2-realisme/19b`, `12e` (livrés) ; `v2-attributs-restants/09a` (terme « carton ») et `v2-real… | 05d. | v2_resultats.py | L90 |
| `CG/05d` | Validation des remplacements : volume, minute, raisons, effet et cohérence avec… | à faire | — | 1 h 40 | 05a, 05b, 05c ; `v2-realisme/01e`, `06c` (livrés). | aucun (passe après la calibration, comme 05b : contrôle de non-régression de `v2-collectif/22c`). | v2_indicators.py | L90 |
| `CG/06` | Remplacements V1 selon le coach, le résultat et la fatigue | à faire | — | — | — | — | events.py | abandonner |
| `CG/08` | Jouer à dix : resserrer, protéger l'axe, couvrir avant d'attaquer | à faire | — | 2 h 05 | `v2-attributs-restants/09a` (l'expulsion) ; `09b` pour le cas « blessure sans remplaçant » (dépendance partie… | aucun (passe après `v2-collectif/22c`, comme 09a et 05b : contrôle de non-régression). | duel.py, duel.py | L91 |
| `CG/09` | Temps additionnel : chaque cause jouée remplace sa part du fond | à faire | — | 1 h 30 | 03 (livré). La règle (point 1) est démarrable seule. Le bilan complet (point 2) se refait à la livraison de c… | 05a, `v2-attributs-restants/09a`, `09b`, `09c`, `v2-realisme/20g`, `21g`, `21h` (la règle commune doit existe… | — | L79 |
| `CG/10` | Révision du plan à la mi-temps selon la première période | à faire | — | 2 h | 07, `v2-realisme/06c` (livrés) ; 02 ; `v2-realisme/13a`, `13j`, `13k`. | aucun. | — | L79 |
| `C/15b3` | Lecture du pressing et délai après contrôle (jouer avant le presseur, ou l'atte… | à faire | P2 | 2 h 25 | 15b1 (livré). | — | possession.reception_delay_s | L11 |
| `C/15c` | Jeu long des défenseurs en match : après une récupération, et face à un pressin… | à faire | P2 | 2 h 50 | 15a, `v2-attributs-contextes/01` et `02`. | — | serie_15a_strat.py, diag_match.py, decision.py, danger.loss_cost, decision.py, possession.pass_success_probab… | L43 |
| `C/15d` | Renversement du jeu quand un côté est saturé | à faire | P1 | 2 h 15 | `v2-realisme/30b` (voir le joueur libre : la portée de Vision actuelle, 30 m à la médiane, exclut le côté opp… | `v2-collectif/22b` (calibration tactique). | decision.py, cerveau.CALLER_IF_FREE, decision.py | L43 |
| `C/15e2c` | Choix court ou long des sorties de but | à faire | P2 | — | `15e2b` (les contres changent la valeur réelle des relances longues). | — | decision.LONG_BALL_WON, restart.restart_target | L85 |
| `C/17` | Surcharges, espaces libres et déséquilibres | à faire | — | — | 14, 16 ; `v2-realisme/25e`, `25f` (ajoutés le 14/11/2026). | — | — | L72 |
| `C/19` | Profils et tendances individuelles | à faire | — | — | 13, 18 ; `v2-realisme/25f` (ajouté le 14/11/2026). | — | — | L72 |
| `C/20` | Les joueurs connaissent leurs limites | à faire | — | — | 18, 19. | — | — | L73 |
| `C/21` | Adaptation au score, au temps et à la fatigue | à faire | — | — | 04, 12 ; `v2-realisme/20b` (ajouté le 10/11/2026, audit de la roadmap). | — | — | L73 |
| `C/22a` | Calibration, lot 1 : volumes physiques, passes et rythme | à faire | — | — | liste complète du ticket 22 : tickets 01 à 21 (18 : partie livrée ; ses critères restants sont clos par 22c) … | 22b. | anticipation.meeting_point, possession.pass_velocity | L80 |
| `C/22b` | Calibration, lot 2 : tactique collective | à faire | — | — | 22a ; `v2-realisme/20e` (ajouté le 10/11/2026, audit de la roadmap) ; `v2-realisme/25h`, `27c` (ajoutés le 14… | 22c. | — | L81 |
| `C/22c` | Calibration, lot 3 : tirs, buts et arrêts de jeu | à faire | — | — | 22b ; `v2-realisme/27d` (ajouté le 14/11/2026) ; `v2-realisme/18m` (ajouté le 21/11/2026) ; `35d` (ajouté le … | passent après la calibration, avec un simple contrôle de non-régression : `v2-attributs-restants/10a` et `10b… | v2_resultats.py, decision.shot_value, shooting.BLOCK_CHANCE | L82 |
| `C/27` | Effet du pressing sur les solutions de passe | à faire | — | — | 08. | — | — | L44 |
| `C/32a` | Passes en retrait et en profondeur | à faire | — | — | 33, 29, 16 (tous livrés) ; `v2-realisme/23a` (erreur d'exécution continue de la passe, ajouté le 10/11/2026).… | 32b ; 22a. | defense.py, defense.py | L40 |
| `C/32b` | Passe lobée | à faire | — | — | 32a (même cadre de choix), `v2-hauteur-ballon/03`. | 22a ; 15d (ajouté le 21/11/2026, audit de réalisme). | — | L40 |
| `C/34a` | Tir de première intention | à faire | — | — | 31 (jeu à une touche), 28b. | 34b, 34d, 10a. | — | L30 |
| `C/34b` | Difficulté de frappe selon l'arrivée du ballon | à faire | — | — | 34a. | 34c, 36a. | — | L30 |
| `C/34c` | Course du tireur : élan et timing | à faire | — | — | 34b, 35a. | 36b. | — | L32 |
| `C/34d` | Volée et demi-volée | à faire | — | — | 34b, `v2-hauteur-ballon/02a`. | 10a. | — | L31 |
| `C/35a` | Puissance de frappe | à faire | — | — | 28b. | 34c, 10a (frappe puissante). | shooting.save_shares | L32 |
| `C/35c` | Poteaux et barre | à faire | — | — | 35b ; `v2-hauteur-ballon/02a` pour la barre. | — | shooting.line_height_m | L33 |
| `C/35d` | Hauteur visée du tir | à faire | — | 2 h | 35b ; `v2-hauteur-ballon/02a2`. | 22c. | — | L33 |
| `C/36a` | Difficulté de passe selon l'arrivée du ballon | à faire | — | — | 31, 34b (même calcul de l'angle d'arrivée) ; `v2-realisme/26a` (ajouté le 14/11/2026). | 36b ; `v2-realisme/31b` (ajouté le 26/11/2026, audit des combinaisons). | — | L31 |
| `C/36b` | Passe en course | à faire | — | — | 36a, 34c (même lecture de la course). | — | possession.dosage_quality | L77 |
| `EM/15` | 15-panneau-analyse-du-joueur-selectionne | à faire | — | — | — | — | — | E05 |
| `EM/16` | 16-finitions-accessibilite-performance-recette | à faire | — | — | — | — | ui/src/components/match/PlayerMarker.jsx | E09 |
| `EM/19` | 19-selecteur-match-complet-temps-forts | à faire | — | — | — | — | — | E03 |
| `MS/01a` | Séquences d'occasion fiables (réserves A1 et A2 du `v2-collectif/28c`) | à faire | — | 1 h 30 | — (`v2-collectif/28c` livré le 08/11/2026). | 01b. | v2_indicators.py, scripts/measure_v2.py, occasion.py, v2_chain.py, ball.came_from, match.py | E01 |
| `MS/01b` | Taxonomie des moments et score d'intérêt | à faire | — | 1 h 45 | 01a. | 01c. | v2_indicators.py, moments.py | E01 |
| `MS/01c` | Fenêtres des moments : construction, ancre, suite, fusion | à faire | — | 1 h 45 | 01b. | 01d. | — | E02 |
| `MS/01d` | Sélection sous budget et modes côté serveur | à faire | — | 1 h 15 | 01c. | 01e, 02, 03. | — | E02 |
| `MS/01e` | Moments dans l'API | à faire | — | 1 h | 01d. | 01f ; 04 (règle de déduction du passeur). Alimente `v2-ecran-match/08c` et `10c` (passe décisive à afficher, … | api/routers/v2.py | E02 |
| `MS/01f` | Lecteur : modes, enchaînement des moments, carton de contexte | à faire | — | 2 h | 01e ; `v2-ecran-match/19` (composant du sélecteur, livré d'abord avec les modes grisés : ordre décidé le 19/1… | 01g, 02, 03. | ui/src/hooks/useMatchPlayback.js | E03 |
| `MS/01g` | Lecteur : barre de progression et surimpressions | à faire | — | 1 h 45 | 01f. | 03. | ui/src/utils/matchStats.js | E03 |
| `MS/02` | Moments clés (mode court, Tier 1) | à faire | — | 1 h | 01d (mode côté serveur), 01f (lecture). | 03, 07a. | — | E04 |
| `MS/03` | Résumé du match (« Temps forts », 10 à 15 minutes) | à faire | — | 1 h 45 | 01d, 01g, 02. | 07a. | — | E04 |
| `MS/04` | Célébrations | à faire | — | — | `v2-collectif/29`, `v2-mise-en-scene/01e` (règle de déduction du passeur depuis le journal, à reprendre telle… | — | — | E05 |
| `MS/05` | Gestes visibles à l'écran : chute, tacle glissé, plongeon, filet | à faire | P3 | 2 h | `v2-realisme/19b`, `v2-realisme/04j`, `v2-realisme/03l` ; `v2-hauteur-ballon/02b`. | rien. | ui/src/components/match/V2Pitch.jsx | E06 |
| `MS/06` | Réactions des joueurs : protestations, frustration, fair-play | à faire | P3 | 2 h | 04 (même mécanisme d'étiquettes) ; `v2-realisme/19b`, `v2-realisme/21a`. | rien. | — | E06 |
| `MS/07a` | Validation des modes de visionnage (premier passage) | à faire | — | 1 h 30 | 02, 03. | 07b. | scripts/measure_moments.py | E04 |
| `MS/07b` | Validation des modes de visionnage après la calibration (second passage) | à faire | — | 50 min | 07a ; `v2-collectif/22c`. | rien. | scripts/measure_moments.py | E09 |
| `R/03l` | Gardien : anticiper le côté, être pris à contre-pied, rester figé sur un tir im… | à faire | P1 | 2 h | 03f, 07a ; `v2-attributs-restants/03b1` (03b découpé le 22/11/2026 : seul l'arrêt, 03b1, est un prérequis). V… | `v2-mise-en-scene/05` ; `v2-attributs-restants/10b` (piqué sur un gardien parti tôt). | match._keeper_reaches, shooting.keeper_reach_m | L36 |
| `R/03m` | Gardien : course au ballon libre jugée sur le point d'interception de l'adversa… | à faire | P1 | 1 h 40 | — | `v2-attributs-restants/10b` (lob : un gardien sorti à tort) ; `v2-collectif/22a`. | sonde.py, anticipation.loose_ball_target, defense.arrival_time_s | L35 |
| `R/03n` | Gardien : placement fin avant la frappe | à faire | P2 | 2 h 15 | `03f` (livré). | — | — | L35 |
| `R/04e` | Le ballon n'est plus collé au porteur | à faire | P1 | 2 h 15 | 04d (Vitesse de conduite selon Dribbling et la pression). | 04f ; `04i`, `26a`, `36`, `38` (ajoutés le 24/11/2026). | v2_indicators.py, api/routers/v2.py, match.py, ball.position, match.py | L17 |
| `R/04f` | Ballon jouable par un adversaire entre deux touches | à faire | P1 | 2 h 05 | 04e (Le ballon n'est plus collé au porteur). | `26a`, `38` (ajoutés le 24/11/2026). | match._contacts | L17 |
| `R/04g` | Duel un contre un : le contournement | à faire | P1 | 2 h 05 | 04a (Conduite : même risque de perte à l'évaluation et à la résolution). | 04h, 04j, 04r (ajouté le 24/11/2026), 21c (ajouté le 10/11/2026, audit de la roadmap). | duel.py, decision.dribble_options, duel.py | L18 |
| `R/04h` | Duel un contre un : le crochet | à faire | P1 | 2 h | 04g (Duel un contre un : le contournement); 04r (état du défenseur face au dribble, ajouté le 24/11/2026); 07… | rien. | — | L19 |
| `R/04i` | Duel : protection du ballon dos au défenseur | à faire | P1 | 2 h | 04a (Conduite : même risque de perte à l'évaluation et à la résolution); 04e (distance du ballon au pied, vol… | 21c (ajouté le 10/11/2026, audit de la roadmap) ; 04o, 04p, 04q (ajoutés le 26/11/2026, audit duels et dos au… | duel.tackle_success_probability | L21 |
| `R/04j` | Le tacle glissé | à faire | P1 | 2 h | 04g (Duel un contre un : le contournement). | 21b ; `v2-mise-en-scene/05` (ajouté le 10/11/2026, audit de la roadmap). | duel.foul_severity, match.TACKLE_RADIUS_M | L19 |
| `R/04k` | Duel un contre un : la feinte de frappe ou de passe | à faire | P2 | 2 h 20 | 04g (contournement), 04h (crochet), 04r (état du défenseur, ajouté le 24/11/2026), `v2-attributs-contextes/01… | 04n. | shooting.py, anticipation.pass_readers, shooting.py | L25 |
| `R/04l` | Duel un contre un : le changement de rythme (démarrage-arrêt) | à faire | P2 | 2 h | 04g (contournement), 04r (état du défenseur, ajouté le 24/11/2026), `12a` (freinage selon Agility), `v2-attri… | 04n. | movement.step | L25 |
| `R/04m` | Duel un contre un : les gestes techniques (passement, petit pont, roulette, dou… | à faire | P2 | 2 h 40 | 04f (ballon jouable entre deux touches), 04g (contournement), 04h (crochet), 04i (protection), 04r (état du d… | 04n. | — | L76 |
| `R/04n` | Choix du geste de dribble selon la situation, et validation de la variété | à faire | P2 | 2 h 30 | 04g, 04h, 04i, 04k, 04l, 04m, 04r, 04s (ajoutés le 24/11/2026) ; 04o (retournement au contact, déjà déclaré p… | `v2-collectif/22a` (calibration des volumes) ; `39` (ajouté le 24/11/2026). | decision.py, danger.loss_cost, decision.py | L76 |
| `R/04o` | Se retourner au contact : seulement quand l'angle, l'espace et le défenseur le … | à faire | P1 | 2 h 10 | 04i (protection), 10l (marqueur collé) ; `04r` (état du défenseur, ajouté le 29/11/2026, fusion) ; `11u` (iss… | 04q (validation), 04n (le choix des gestes l'inclut) ; `04s` (le choix entre les issues appelle ce risque), `… | decision.rotation_keep_probability, duel.contact_share, possession.pressure | L24 |
| `R/04p` | Pression cumulée : un deuxième adversaire au contact | à faire | P1 | 1 h 55 | 04a (livré) ; 04i (pour la protection). | 04q (validation) ; `v2-collectif/22a` (ajouté le 29/11/2026, fusion). | possession.py, decision.py, cerveau.py, restart.py, cerveau.py, decision.keep_ball_probability, decision.py | L21 |
| `R/04q` | Validation : jeu dos au but, protection et duels selon le profil | à faire | P1 | 1 h 55 | 04i, 04o, 04p, 10l, 11t, 11u (et 11n pour le volet Balance) ; `04s` (issues dos au but) (ajouté le 29/11/2026… | `v2-collectif/22a` (calibration des duels). | v2_indicators.py | L26 |
| `R/04r` | Le défenseur face au dribble : élan, appuis, distance et temps de réajustement | à faire | P1 | 2 h | `04g` (premier geste), `12a`, `12b`, `07f` (livrés) ; `v2-attributs-contextes/01` et `02` (livrés). | `04h`, `04k`, `04l`, `04m`, `04n`, `39`, `v2-collectif/22a` ; `10o`, `21c6` (volet « défenseur battu »), `04s… | defense.press_point, defense.stop_distance_m | L18 |
| `R/04s` | Dos au but : remise, retournement, conservation ou jeu vers un côté | à faire | P1 | 2 h 10 | `04i` (protection), `10l` (marqueur collé), `04r` (état du défenseur), `11u` (retournement raté : ballon cont… | `04n` (le retournement entre dans le choix du geste), `04q`, `v2-collectif/22a`. | decision.py, decision.py | L24 |
| `R/05f` | Tir au-dessus de la barre par la vraie hauteur | à faire | P1 | 2 h | 05b (Arrêt : le gardien atteint ou non le ballon); `v2-hauteur-ballon/02a`; `v2-collectif/35b`. | rien. | — | L34 |
| `R/05i` | But sur ballon dévié, but contre son camp | à faire | P1 | 2 h 00 | 19b ; `v2-hauteur-ballon/02a` (hauteur du ballon dévié, ou règle provisoire validée). | rien. | match._blocked, restart.award | L34 |
| `R/05k` | Tir masqué : le gardien voit partir le ballon en retard | à faire | P1 | 2 h 15 | 05b (arrêt par portée du gardien) ; 08a (géométrie de la vision). | `v2-collectif/22c` (calibration des tirs). | shooting.keeper_reach_m | L36 |
| `R/08g` | Posture du défenseur : voir à la fois le ballon et son adversaire | à faire | P2 | 1 h 45 | `08e`, `07f` (livrés). | `09k`, `40`, `v2-collectif/22a`. | scan.py, movement.desired_facing, scan.py | L53 |
| `R/09a` | Couloirs et demi-espaces : définition et mesure | à faire | P1 | 1 h 35 | 01d (Banc : distance par poste, temps et distance à haute intensité, appels selon la définition sourcée). | 09b ; `v2-collectif/15d` (ajouté le 21/11/2026, audit de réalisme). | — | L04 |
| `R/09b` | Occuper la largeur en possession | à faire | P1 | 1 h 55 | 02d (Place de référence avec ballon selon le rôle); 09a (Couloirs et demi-espaces : définition et mesure). | 09c, 09h, 13g ; `v2-collectif/15d` (ajouté le 21/11/2026, audit de réalisme) ; 25i (ajouté le 21/11/2026). | off_ball.choose_space | L04 |
| `R/09c` | Occuper les demi-espaces selon le rôle | à faire | P1 | 1 h 40 | 09b (Occuper la largeur en possession); 02c (Rôle de poste par défaut, porté par le joueur et tracé). | 09h. | — | L05 |
| `R/09d` | Formations asymétriques | à faire | P1 | 1 h 30 | 02d (Place de référence avec ballon selon le rôle); 02e (Place de référence sans ballon selon le rôle). | 09h. | — | L05 |
| `R/09f` | Un attaquant reste haut quand l'équipe défend | à faire | P1 | 1 h 30 | 02e (Place de référence sans ballon selon le rôle). | 09g, 13e ; 10m1 (ordre décidé par le propriétaire le 26/11/2026). | bloc.py, bloc.py | L01 |
| `R/09g` | Défense préventive : un défenseur de plus que les attaquants restés haut | à faire | P1 | 2 h | 02f (Tenir sa position en possession); 09f (Un attaquant reste haut quand l'équipe défend). | 09h, 13c, 13d. | cerveau.py, defense.py, cerveau.py, defense.py | L06 |
| `R/09h` | Validation de l'occupation tactique | à faire | P1 | 1 h 15 | 09b (Occuper la largeur en possession); 09c (Occuper les demi-espaces selon le rôle); 09d (Formations asymétr… | rien. | — | L06 |
| `R/09i` | Appels en arc et appels temporisés | à faire | P1 | 1 h 45 | 07e, 08e, 02g. | 09h. | — | L06 |
| `R/09k` | Montée de la ligne au bon moment : le piège du hors-jeu joué avec discernement | à faire | P2 | 2 h 05 | `09j`, `v2-collectif/23`, `08e` (livrés) ; `08g` (posture, pour la lecture de l'appel). | `10j`, `40`, `41`, `v2-collectif/22a`. | bloc.py, bloc.py | L53 |
| `R/10b3` | Sauts de la place de référence d'un défenseur central d'un tick à l'autre | à faire | P2 | 1 h 50 | 10b2 (Le défenseur central ne prend la couverture que si sa place reste tenue). | 10j (mesure de stabilité à refaire au 10j de toute façon). | verif10b2.py, flip10b2.py, bloc.py | L51 |
| `R/10c2` | Couverture de la profondeur tenue pendant la passe, stable et efficace | à faire | P2 | 1 h 50 | 10c (Couverture de la profondeur derrière la ligne). | 10j. | profondeur.py, bloc.py, bloc.py | L51 |
| `R/10d2` | Protection de l'axe : un milieu prend en charge l'adversaire qui décroche entre… | à faire | P2 | 2 h 30 | — | — | defense.py | déclasser |
| `R/10e` | Coulissement : côté ballon serré, côté opposé resserré vers l'axe | à faire | P1 | 1 h 45 | 01f (Fabrique de scènes de test partagée). | 10j, 10m2 (ajouté le 26/11/2026, audit des transitions ; morceau de 10m). | bloc.py, bloc.py | L02 |
| `R/10h` | Défendre le centre en retrait | à faire | P1 | 1 h 40 | 10f (Défense de la surface : premier poteau, second poteau, point de penalty, retrait). | 10j. | — | L52 |
| `R/10i` | Compensation d'un trou au milieu | à faire | P1 | 1 h 50 | 10d (Protection de l'axe : le milieu récupérateur fait écran). | 10j. | defense.py, defense.py | L52 |
| `R/10j` | Validation de la défense collective | à faire | P1 | 2 h 05 | 10a (Choix du presseur selon la zone et la responsabilité); 10b (Le défenseur central ne quitte sa ligne que … | `40`, `41` (ajoutés le 24/11/2026). | — | L54 |
| `R/10l` | Marqueur au contact du receveur dos au but : coller, gêner le retournement ou p… | à faire | P1 | 2 h 05 | 07c, 08b, `v2-attributs-contextes/04a` (livrés). | 04o (retournement au contact), 04q (validation) ; `10o` (sortir fort sur le receveur dos au jeu), `04s`, `40`… | defense.py, anticipation.pass_readers, defense.py | L20 |
| `R/10m1` | Repli en hauteur à la perte, et remontée de la ligne dès que le ballon est cont… | à faire | P1 | 2 h 05 | 01f (livré) ; 13a et 09f (ordre décidé par le propriétaire le 26/11/2026, pas une dépendance technique) ; mes… | 10m2, 10n, `v2-collectif/22b`. | scripts/mesure_recuperations.py, anticipation.py, defense.py, bloc.py, bloc.py | L02 |
| `R/10m2` | Resserrement du bloc en largeur à la perte | à faire | P1 | 1 h 05 | 10e (Coulissement) ; 10m1 (Repli en hauteur et remontée de la ligne). | 10n, `v2-collectif/22b`. | bloc.py, bloc.py | L03 |
| `R/10n` | Validation des transitions offensives et défensives | à faire | P1 | 1 h 40 | 10m1 (Repli en hauteur et remontée de la ligne) ; 10m2 (Resserrement en largeur) ; 01e (séries longues et int… | `v2-collectif/22b`. Partage avec `v2-mise-en-scene/01b` la définition de l'action de contre-attaque (récupéra… | v2_indicators.py | L03 |
| `R/10o` | Cadrage en un contre un : reculer, orienter le porteur vers l'extérieur, attend… | à faire | P1 | 2 h | `v2-collectif/08`, `10k`, `v2-attributs-contextes/04a` (livrés) ; `04r` (lecture du défenseur face au dribble… | `40`, `v2-collectif/22a`. | danger.py, danger.py, defense.press_point, duel.tackle_attempt_factor | L20 |
| `R/11l` | Chasseur désigné stable sur ballon libre | à faire | P1 | 1 h 40 | 11k (livré). | `v2-realisme/28b` (ajouté le 21/11/2026, audit de réalisme). | cerveau.nearest_field_player, defense.arrival_time_s, match._step_player | L22 |
| `R/11m` | Contacts restants entre coéquipiers : près de la cible et cibles mobiles | à faire | P1 | 2 h 10 | 11k (livré). | rien. | — | L44 |
| `R/11n` | Le porteur qui perd un contact peut perdre le contrôle du ballon (Balance) | à faire | P1 | 1 h 50 | 11i (livré). | `04q` (volet Balance de la validation des duels, déjà déclaré par le `04q` ; réciprocité rétablie le 29/11/20… | match._unsettle | L26 |
| `R/11o` | Prudence au tacle selon le risque de carton (joueur averti, dernier défenseur) | à faire | P2 | 1 h 50 | `v2-attributs-restants/09a` (cartons et expulsions) ; 11h. | rien. | duel.foul_severity, duel.tackle_attempt_factor | L86 |
| `R/11t` | Ballon disputé au sol : deux adversaires arrivent ensemble | à faire | P1 | 2 h 20 | 05d, 11c, 12c, 21c1 (livrés ou à vérifier) ; `11l` (chasseur désigné stable, pour qu'un seul joueur par équip… | 04q (validation) ; `v2-collectif/22a` (volume de duels et de fautes) ; `15e` (seconds ballons disputés au sol… | match._contacts | L23 |
| `R/11u` | Tacle gagné : possession propre ou ballon dévié | à faire | P1 | 1 h 40 | 05d, 11d (livrés) ; 04j pour le volet glissé. | 04q (validation) ; `11t` (issues communes), `04s` (retournement raté : ballon contré), `04o` (issue du retour… | contextes.py, touches.py, match.py, ball.holder, ball.velocity, match._foul | L22 |
| `R/12g` | Validation de la physique des déplacements | à faire | P1 | 1 h 15 | 12a (Freinage individualisé : Agility); 12b (Perte de vitesse en virage); 12c (Balance : rester debout et con… | rien. | — | L50 |
| `R/13a` | Consignes d'équipe : lecture des styles et structure neutre | à faire | P1 | 1 h 55 | 01f (Fabrique de scènes de test partagée). | 13j, 13b, 13c, 13d, 13e, 13f, 13g, 13h, 16b ; 10m1 (ordre décidé par le propriétaire le 26/11/2026) ; `v2-coa… | — | L01 |
| `R/13b` | Style Pressing | à faire | P1 | 2 h | 13a (Consignes d'équipe : lecture des styles et structure neutre); 13j (Arbitrage des styles par phase); 12e … | 13i, 13k, 13l, 20e (ajouté le 10/11/2026, audit de la roadmap). | — | L08 |
| `R/13c` | Style Défensif | à faire | P1 | 2 h 05 | 13a (Consignes d'équipe : lecture des styles et structure neutre); 13j (Arbitrage des styles par phase); 02g … | 13i, 13k, 13l. | — | L09 |
| `R/13d` | Style Offensif | à faire | P1 | 2 h | 13a (Consignes d'équipe : lecture des styles et structure neutre); 13j (Arbitrage des styles par phase); 02g … | 13i. | — | L09 |
| `R/13e` | Style Contre-attaque | à faire | P1 | 2 h | 13a (Consignes d'équipe : lecture des styles et structure neutre); 13j (Arbitrage des styles par phase); 09f … | 13i, 13k, 13l. | decision.choose_transition | L10 |
| `R/13f` | Style Possession et tempo | à faire | P1 | 2 h 05 | 13a (Consignes d'équipe : lecture des styles et structure neutre); 13j (Arbitrage des styles par phase) ; `v2… | 13i, 13k, 13l. | decision._TRANSITION_WEIGHTS | L12 |
| `R/13g` | Consigne de largeur | à faire | P1 | 1 h 25 | 13a (Consignes d'équipe : lecture des styles et structure neutre); 09b (Occuper la largeur en possession). | 13i. | bloc.py, bloc.py | L10 |
| `R/13h` | Rôles cohérents avec la formation | à faire | P1 | 1 h 40 | 02c (Rôle de poste par défaut, porté par le joueur et tracé); 13a (Consignes d'équipe : lecture des styles et… | 13i ; `v2-coach-et-gestion-de-match/08` (ajouté le 26/11/2026, audit de la gestion de match). | — | L07 |
| `R/13i` | Validation des styles : des équipes différentes, pas meilleures | à faire | P1 | 1 h 55 | 13b (Style Pressing); 13c (Style Défensif); 13d (Style Offensif); 13e (Style Contre-attaque); 13f (Style Poss… | rien. | v2_indicators.py | L13 |
| `R/13j` | Arbitrage des styles par phase de jeu, budget tactique et couples contradictoir… | à faire | P1 | 2 h | 13a (Consignes d'équipe : lecture des styles et structure neutre). | 13b, 13c, 13d, 13e, 13f, 13k, 13i ; `v2-coach-et-gestion-de-match/08`, `10` (ajouté le 26/11/2026, audit de l… | — | L07 |
| `R/13k` | Note du coach : qualité d'exécution collective du plan | à faire | P1 | 2 h 05 | 13j ; 13b, 13c, 13e, 13f (leviers à moduler) ; 20e (intensité selon la capacité restante). | 13i, 13l ; `v2-coach-et-gestion-de-match/10` (ajouté le 26/11/2026, audit de la gestion de match). | simulation.py | L12 |
| `R/13l` | Validation : le plan du coach bute sur les limites de l'effectif | à faire | P1 | 1 h 30 | 13b, 13c, 13e, 13f, 13k, 20e ; 01e (séries longues et intervalles). | 13i. | — | L13 |
| `R/14b` | Effet latéral du ballon (enroulé) | à faire | P2 | 2 h | 14a (Freinage du ballon au sol : roulement et air); `v2-hauteur-ballon/02a`. | 14c, 14d, 16d, 16e. | — | L29 |
| `R/14c` | Rotation et rebond | à faire | P2 | 1 h 45 | 14b (Effet latéral du ballon (enroulé)). | 14d. | — | L29 |
| `R/14d` | Validation de la physique du ballon | à faire | P2 | 1 h 15 | 14a (Freinage du ballon au sol : roulement et air); 14b (Effet latéral du ballon (enroulé)); 14c (Rotation et… | rien. | — | L29 |
| `R/15a2` | Sélection des joueurs qui attaquent le ballon aérien | implémenté | — | 1 h 50 | 15a1. | 15b, 15e, 16a, 16f. | — | clore |
| `R/15c1b` | Tête du gardien hors de sa surface | à faire | P2 | 45 min | `15c1` (livré). | — | match._step_loose_ball | L56 |
| `R/15c2` | Physique de la tête | à faire | P2 | — | `15c1`. | — | possession.attempt_control | L55 |
| `R/15c3` | Tête au but | à faire | P2 | — | `15c2`. | — | possession.attempt_control | L56 |
| `R/15c4` | Remise et passe de la tête | à faire | P2 | — | `15c2`. | — | possession.attempt_control | L55 |
| `R/15d` | Dégagement défensif de la tête | à faire | P2 | 1 h 35 | 15c (Qualité de la tête : Heading) ; depuis la découpe du 24/11/2026 : `15c1` (le dégagement devient une opti… | 15f. | decision.clearance_point | L57 |
| `R/15e` | Seconds ballons après un duel aérien | à faire | P2 | 1 h 40 | 15a (Qui attaque la trajectoire aérienne, par le `15a2`); 05d (Déviation du ballon au contact d'un corps) ; v… | 15f. | — | L57 |
| `R/15f` | Validation du jeu aérien | à faire | P2 | 1 h 15 | 15b (Duel aérien : taille, Jumping Reach, Strength au contact); 15c (Qualité de la tête : Heading); 15d (Déga… | rien. | — | L58 |
| `R/16a` | Corner : placement offensif | à faire | P2 | 1 h 50 | 15a (Qui attaque la trajectoire aérienne). | 16b, 16d, 16i (ajouté le 10/11/2026, audit de la roadmap). | restart.place | L60 |
| `R/16b` | Corner : défense en zone, individuelle ou mixte | à faire | P2 | 1 h 55 | 16a (Corner : placement offensif); 10f (Défense de la surface : premier poteau, second poteau, point de penal… | 16c, 16g, 16i (ajouté le 10/11/2026, audit de la roadmap). | — | L60 |
| `R/16c` | Corner : appels et écrans | à faire | P2 | 1 h 55 | 16b (Corner : défense en zone, individuelle ou mixte); 11b (Collision asymétrique : Strength). | 16g. | — | L61 |
| `R/16d` | Corner : exécution (Corners) | à faire | P2 | 1 h 55 | 16a (Corner : placement offensif); 14b (Effet latéral du ballon (enroulé)); `v2-attributs-restants/11` ; 16j … | 16g. | — | L61 |
| `R/16e` | Coup franc direct et mur | à faire | P2 | 2 h 05 | 05b (Arrêt : le gardien atteint ou non le ballon); 14b (Effet latéral du ballon (enroulé)); `v2-collectif/35a… | 16g, 16i (ajouté le 10/11/2026, audit de la roadmap). | — | L62 |
| `R/16f` | Touche longue (Long Throws) | à faire | P2 | 1 h 35 | 15a (Qui attaque la trajectoire aérienne) ; 16j (Tireurs désignés) (ajouté le 10/11/2026, audit de la roadmap… | 16g. | — | L62 |
| `R/16g` | Validation des coups de pied arrêtés | à faire | P2 | 1 h 15 | 16b (Corner : défense en zone, individuelle ou mixte); 16c (Corner : appels et écrans); 16d (Corner : exécuti… | rien. | v2_chain.py | L64 |
| `R/16h` | Coup franc indirect : distinguer direct et indirect (loi 13) | à faire | P2 | 2 h 10 | `v2-collectif/30` (livré). | 21e, 21i ; 16i. | match._award_offside_free_kick, match._play_restart, restart.DEAD_S | L63 |
| `R/16i` | Coup franc centré : placement des deux équipes, ligne défensive et hors-jeu | à faire | P2 | 2 h | 16a, 16b, 16e, 16h. | 16g. | restart.place | L64 |
| `R/16j` | Tireurs désignés : une table par équipe pour penalty, corner, coup franc et tou… | à faire | P2 | 1 h 30 | `v2-collectif/29` (livré). | 16d, 16e, 16f ; `v2-attributs-restants/02a`. | restart._taker | L59 |
| `R/16k` | Touche ordinaire : appels, marquage et remise rapide | à faire | P2 | 1 h 45 | `v2-collectif/29` (livré) ; 02g (livré). | 16g. | restart.DEAD_S, restart.place | L59 |
| `R/17b` | Bravery : se jeter pour contrer, plonger dans les pieds | à faire | P2 | 1 h 35 | 05c (Contre : le défenseur touche réellement le tir); 03e (Gardien : fermer l'angle dans un face-à-face). | rien. | shooting.BLOCK_CHANCE | L74 |
| `R/17c` | Leadership : amortir la baisse collective après un but encaissé | à faire | P2 | 1 h 40 | `v2-collectif/21`. | rien. | — | L74 |
| `R/18c` | Validation indépendante sur 1 000 à 2 000 matchs | à faire | P1 | 1 h 20 | 18b (Protocole de validation indépendante); `v2-collectif/22c`. | rien. | — | L92 |
| `R/20a` | La fatigue dégrade l'exécution technique | à faire | P1 | 2 h | 19a, 12e. | 20d ; `v2-collectif/22a`. | movement.py, movement.py | L70 |
| `R/20b` | La fatigue dégrade la lucidité : décisions et réaction | à faire | P1 | 2 h | 19a, 12e. | 20d ; `v2-collectif/21` ; `v2-collectif/22a` ; `v2-coach-et-gestion-de-match/05c` (terme « lucidité », ajouté… | anticipation.py, anticipation.py | L70 |
| `R/20c` | Récupération pendant les arrêts de jeu et à la mi-temps | à faire | P1 | 1 h 30 | 12e. | 20d ; `v2-coach-et-gestion-de-match/05a` ; `v2-collectif/22a` (par 20d). | — | L71 |
| `R/20d` | Validation de la fatigue et des remplacements : profils comparés | à faire | P1 | 1 h 30 | 19b, 19d, 20a, 20b, 20c, 12f. | `v2-collectif/22a`. | — | L71 |
| `R/20e` | Le bloc et le pressing suivent ce que les joueurs peuvent encore donner | à faire | P1 | 2 h | 12e, 10a, 10c, 13b. | `v2-collectif/22b`. | defense.py, bloc.py, bloc.py, defense.py | L08 |
| `R/20f` | Forme du jour : un bon joueur peut passer à côté de son match | à faire | P1 | 1 h 45 | 19a, 01e. | `v2-collectif/22a`. | — | L71 |
| `R/20g` | Blessures sans contact, coups et crampes selon la charge | à faire | P2 | 2 h | 12f, 19a ; `v2-attributs-restants/09b` ; `v2-coach-et-gestion-de-match/09` (règle commune du fond du temps ad… | rien. | — | L88 |
| `R/21a` | L'arbitre décide sur ce qu'il voit : fait réel et décision séparés | à faire | P1 | 2 h 20 | 19b. | 21d, 21f, 21g, 21i, 21j (ajouté le 14/11/2026) ; `v2-mise-en-scene/06` ; recommandé avant `v2-attributs-resta… | offside.py, duel.should_attempt_tackle, duel.tackle_probabilities, match._foul | L65 |
| `R/21b` | Gravité de la faute selon l'action (loi 12) | à faire | P1 | 2 h | 11d, 04j. | `v2-attributs-restants/09a` ; 21c ; 21h ; `v2-attributs-restants/10b` (ajouté le 10/11/2026, audit de la road… | duel.foul_severity | L65 |
| `R/21c2` | Faute du gardien dans ses sorties sur un ballon libre | à faire | P1 | 1 h 30 | 21c1. | — | — | L67 |
| `R/21c3` | Charge dans le dos du porteur | à faire | P1 | 1 h 25 | 21c1. | — | match._foul | L66 |
| `R/21c4` | Tenir un adversaire (maillot, bras) | à faire | P1 | 1 h 35 | 21c1 ; volet (b) : 04g. | `21c8` (ajouté le 24/11/2026). | — | L66 |
| `R/21c5` | Contact irrégulier à la protection du ballon | à faire | P1 | 1 h | 21c1, 04i. | — | duel.shoulder_foul_probability | L66 |
| `R/21c6` | Faute tactique pour casser une transition | à faire | P1 | 1 h 50 | 21c1, 21b ; volet « défenseur battu » : `04r` (ajouté le 24/11/2026). | — | — | L68 |
| `R/21c7` | Fautes aériennes : charge dans le dos au saut, sortie aérienne du gardien | à faire | P1 | 1 h 25 | 21c1, 15b. | — | — | L67 |
| `R/21c8` | Obstruction et contact léger toléré | à faire | P2 | 1 h 50 | `21c4` ; `21b` (gravité, occasion manifeste) ; `21a` (contact vu ou non, volet arbitre ; sinon tout contact a… | `v2-collectif/22a`. | duel.should_attempt_tackle, duel.tackle_probabilities, match._foul | L68 |
| `R/21d` | La main (loi 12) | à faire | P2 | 2 h | `v2-realisme/07a` (orientation du corps), 21a ; `v2-hauteur-ballon/02a`. | 21g. | — | L69 |
| `R/21e` | Passe en retrait au gardien (loi 12.2) | à faire | P1 | 1 h 30 | 16h ; `v2-attributs-restants/03c` (relances) ou `v2-collectif/32a` (passe en retrait), le premier livré des d… | rien. | match.py, match.py, possession.attempt_control | L63 |
| `R/21f` | Simulation : tomber sans faute | à faire | P2 | 1 h 45 | 21a, `v2-attributs-restants/09a`. | 21g (cas du penalty à tort). | — | L86 |
| `R/21g` | VAR : buts et penalties | à faire | P2 | 2 h 10 | 21a, 21d, 21f, 21i, 19b ; `v2-attributs-restants/09a` ; `v2-coach-et-gestion-de-match/09` (règle commune du f… | 21h. Alimente `v2-mise-en-scene/01b` et `02` (moments VAR en Tier 1 : but annulé, penalty accordé ou retiré, … | — | L89 |
| `R/21h` | VAR : rouge direct et erreur d'identité | à faire | P2 | 1 h 30 | 21g, 21b, `v2-attributs-restants/09a`, `v2-coach-et-gestion-de-match/09` (règle commune du fond du temps addi… | rien. Alimente `v2-mise-en-scene/01b` et `02` (rouge après révision VAR en Tier 1, ajouté à sa livraison ; 26… | — | L89 |
| `R/21i` | Hors-jeu : rebond après un tir, déviation contre jeu volontaire, gêne d'un adve… | à faire | P1 | 2 h | 19b, 21a, 16h. | 21g. | offside.py, match._step_ball | L69 |
| `R/21j` | Sévérité de l'arbitre du jour | à faire | P2 | 1 h 20 | 21a, 21b. | rien. | — | L68 |
| `R/23a` | Erreur d'exécution continue de la passe | à faire | P1 | 3 h 30 | 19a (façade des notes), 19c (garde probabiliste : chiffre l'écart actuel de la passe). | 23b ; `v2-collectif/32a`. Le `20a` branchera la fatigue sur cette loi d'écart s'il est livré après ; sinon, c… | shot_calibration.py, decision.py, occasion.py, off_ball.py, decision.py, match.py, off_ball.py | L38 |
| `R/23b` | Erreur d'exécution continue du centre | à faire | P1 | 1 h 45 | 23a (loi d'écart de la passe) ; `v2-attributs-restants/01` (le centre existe). | `v2-attributs-restants/11`. Le `15f` (validation du jeu aérien) gagne à voir des centres imparfaits, sans en … | scenes.py, match.py, match.py | L39 |
| `R/25a` | Espaces candidats lus dans le jeu, pas autour de la place | à faire | P1 | 2 h | 09b (même fonction `choose_space`, contrainte de couloir à garder). | 25c, 25d, 25e, 25f, 25g ; 25i (ajouté le 21/11/2026) ; 31a (ajouté le 26/11/2026, audit des combinaisons). | off_ball.choose_space | L45 |
| `R/25c` | Soutien en angle : offrir une ligne de passe, pas courir au ballon | à faire | P1 | 2 h 10 | 25a. | 25d, 25h ; 31b (ajouté le 26/11/2026, audit des combinaisons). | match.py, cerveau.interpret, match.py, off_ball.SPACING_MIN_M | L45 |
| `R/25d` | Décrochage : les joueurs derrière ou à hauteur du ballon se proposent aussi | à faire | P1 | 1 h 45 | 25a, 25b, 25c. | 25f, 25h. | defense.py, cerveau._call_rank, defense.py | L46 |
| `R/25e` | Fixer un défenseur pour libérer un coéquipier (appel leurre) | à faire | P1 | 2 h | 25a, `v2-collectif/16` (livré). | 25h, `v2-collectif/17` (surcharges). | defense.py, defense.py | L47 |
| `R/25f` | Dézoner de temps en temps, et compenser la place laissée | à faire | P1 | 2 h | 25a, 25d, 09b. | 25h, `v2-collectif/17`, `v2-collectif/19`. | — | L46 |
| `R/25g` | Contre-appel : se défaire de son marqueur | à faire | P1 | 1 h 45 | 25a, 09i (même course en deux temps). | 25h. | off_ball.choose_space | L47 |
| `R/25h` | Validation du jeu sans ballon | à faire | P1 | 1 h 30 | 25a à 25g, 24 ; `v2-realisme/28b` (ajouté le 21/11/2026, audit de réalisme du propriétaire) ; 25i (ajouté le … | `v2-collectif/22b` (calibration tactique) ; 27c. | v2_indicators.py, scripts/measure_v2.py | L49 |
| `R/25i` | Dédoublement du latéral | à faire | P1 | 2 h 15 | `25a` (espaces candidats), `09b` (occupation de la largeur). | `25h` (validation du jeu sans ballon). | cerveau._runs_or_holds, possession.pass_aim | L48 |
| `R/26a` | Contrôle imparfait continu, plus de tout ou rien | à faire | P1 | 2 h | 07c, 07d, `v2-collectif/31b` (livrés) ; 04e, 04f (ballon devant le porteur, ballon jouable entre deux touches… | `v2-collectif/36a` (même calcul de l'arrivée du ballon), `36`, `37`, `38` (ajoutés le 24/11/2026), `v2-collec… | possession.attempt_control | L27 |
| `R/27c` | Comparer le moteur aux trajectoires réelles | à faire | P1 | 1 h 40 | 27b ; 25h (indicateurs du jeu sans ballon). | `v2-collectif/22b`. | scripts/measure_v2.py | L50 |
| `R/28b` | Plafond d'engagement autour du ballon | à faire | P1 | 2 h 05 | 28a ; `11l` (chasseur désigné stable). | 09h, 10j, 25h (contrôles d'occupation, de défense et de jeu sans ballon après correction de la grappe). | defense.COVER_DEPTH_M, off_ball.choose_space | L23 |
| `R/29a` | Allure continue : moins de joueurs plantés, plus de trot d'ajustement | à faire | P1 | 2 h 10 | 27b (livré). | 12g (validation de la physique), `v2-collectif/22a` (calibration des volumes de course). | movement.py, api/routers/v2.py, movement.ARRIVAL_DEADZONE_M, movement.accel_tau_s, movement.py | L50 |
| `R/30a` | Options offensives évidentes ignorées par le porteur : diagnostic | à faire | P1 | 2 h 30 | 08f (livré). | 30b. | decision.py, bloc.FREE_M, bloc.builds_up, danger.danger | L42 |
| `R/30b` | Voir et valoriser le joueur libre | à faire | P1 | 2 h 15 | 30a ; à coordonner avec `v2-collectif/22a` (passes par match déjà au-dessus du repère : 1 091 contre 890 à 94… | `v2-collectif/15d` (le renversement suppose de voir le côté opposé) ; `v2-collectif/22a`. | decision._pass_option, decision.free_point, decision.visible_teammates | L42 |
| `R/31a` | Passe et va : le passeur repart dans l'espace libéré (une-deux) | à faire | P1 | 2 h 45 | 25a (espaces candidats) ; `v2-collectif/14`, `v2-collectif/31a`, 02g, 08e (livrés). | 31b ; `v2-collectif/22a` (réserve A2 du `v2-collectif/31a`). | decision.py, offside.py, match.py, ball.plan, cerveau._call_rank, decision.py | L48 |
| `R/31b` | Validation des combinaisons : une-deux, triangles, remises, déviations et progr… | à faire | P1 | 1 h 45 | 31a, 25c, 15c, `v2-collectif/36a` ; 01e (livré : séries longues et intervalles). | `v2-collectif/22b`. Alimente `v2-mise-en-scene/01b` et `03` (bonus « belle construction » du Tier 2, ajouté à… | v2_indicators.py | L49 |
| `R/32` | Garde-fous de la frappe et du gardien en match | à faire | P1 | 1 h 45 | rien. | — | scripts/measure_v2.py, shooting.shot_outcome_shares | L37 |
| `R/33` | Lignes de passe qui vont se fermer ou s'ouvrir : anticiper la réaction adverse | à faire | P1 | 2 h 05 | rien (dépendances livrées : `v2-collectif/33`, `v2-realisme/08d`). | — | anticipation.pass_readers, decision.anticipation_share, possession._cut_chance | L41 |
| `R/34` | Tempo du porteur : temporiser ou accélérer selon l'état du jeu | à faire | P2 | 2 h 20 | `v2-collectif/15b3` (mécanisme du délai après contrôle). | — | danger.loss_cost, decision.choose_action, possession.reception_delay_s | L11 |
| `R/35` | Validation du QI foot : un style reconnaissable, pas une note qui gonfle | à faire | P2 | 1 h 45 | `33`, `34`, `v2-collectif/32a` (volets correspondants seulement si livrés ; la validation peut tourner avant … | — | — | L41 |
| `R/36` | Direction du contrôle orienté : vers l'espace, loin du presseur, vers la suite | à faire | P1 | 2 h | `26a` (dispersion autour de l'intention), `04e` (ballon à distance du pied) ; `v2-collectif/31b`, `08c` (livr… | `38`, `39`, `v2-collectif/22a`. | decision.py, cerveau.py, ball.position, ball.receiving, cerveau.py | L27 |
| `R/37` | Contrôle d'un ballon aérien : pied, cuisse, poitrine | à faire | P1 | 2 h 05 | `26a` (issue continue du contrôle) ; `v2-hauteur-ballon/03a`, `15c1` (livrés). | `39`, `v2-collectif/22a`. | match.py, ball.z, match.py, possession.attempt_control | L28 |
| `R/38` | Prise de balle en course : contrôler sans casser son élan | à faire | P1 | 1 h 50 | `36` (direction du contrôle), `04e`, `04f`, `26a`. | `39`, `v2-collectif/22a`. | cerveau.py, ball.receiving, cerveau.py, possession.reception_delay_s | L28 |
| `R/39` | Validation de la technique : des joueurs techniques reconnaissables, sans autor… | à faire | P2 | 1 h 50 | `04n`, `04r`, `36`, `37`, `38` (volets correspondants seulement si livrés ; la validation peut tourner avant … | — | scenes.py | L77 |
| `R/40` | Validation de la défense : niveaux et profils de défenseurs | à faire | P2 | 1 h 50 | `10j` ; `08g`, `09k`, `10o`, `10l` (volets correspondants seulement si livrés ; la validation peut tourner av… | — | scenes.py, anticipation.pass_readers, bloc.positioning_error_m | L54 |
| `R/41` | Métriques défensives de match : fautes, hors-jeux, relances, buts concédés | à faire | P2 | 1 h 30 | `10j` ; `09k` (volet hors-jeux, si livré) ; `v2-attributs-restants/09a` (volet cartons, si livré). La mesure … | — | v2_indicators.py | L54 |
| `R/52b` | Recaler le tirage du choix du porteur | suspendu | P2 | 2 h 15 | `52a` ; depuis l'essai rejeté, le diagnostic `53` (valeur des conduites, choisi par le propriétaire le 03/12/… | — | decision.choose_action | abandonner |
