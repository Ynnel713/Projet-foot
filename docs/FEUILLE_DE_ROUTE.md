# Feuille de route — matchs courts

Créée le 31/12/2026 (`format-court/01`, DEC-366). Remplace l'ordre unique des phases (`L136`), les portes 4 et 5 et `docs/NEXT_ACTIONS.md`, gardés pour l'historique.

## But (propriétaire, 31/12/2026)

**1. On reconnaît les joueurs à leur jeu.** « Quand je vois pedri et Bellingham je dois sentir une vraie différence meme si ce sont 2 très bons joueurs. » Les attributs et les gestes préférés se voient dans le style de jeu.

**2. Rien ne se répète.** « Je ne veux pas avoir la sensation de voir les mêmes actions et les mêmes buts […] Les passes, mouvements circuits de jeux, frappes , arrêts doivent tous être très variés comme dans le vrai foot. »

**3. Cohérent et réaliste à l'œil**, sans viser le réalisme absolu. Jamais d'arcade.

Cadre : deux périodes de 12 minutes à l'écran, chrono de 0 à 90, déroulé 20 % plus vite (DEC-380) ; 2,7 à 3 buts par match par plus d'occasions ; aucun résultat imposé, surprises à fréquence crédible selon l'écart de niveau ; statistiques de ce qui a été joué ; fatigue comme sur 90 minutes ; ni résumé, ni temps forts. Gardés, « exactement comme dans l'ancien projet » (propriétaire, 31/12/2026) : les coachs et leur style, le style par défaut, la conscience du score, le jeu en infériorité numérique ; et aussi cartons, remplacements, coups de pied arrêtés, styles et gestes. Ancien moteur : seulement les matchs non regardés.

## Comment on le mesure

- **Identité** (`mesures/identite.py`) : mêmes matchs, même place, seul le joueur change. Part des fois où l'on reconnaît le joueur à ses chiffres, sur 1 match puis sur 5 ; et ce qui le distingue (choix, passes, courses, zones). À chaque lot : l'écart doit grandir, dans le sens de ses attributs.
- **Variété** (même script) : nombre de sortes de tirs et de buts également fréquentes, part de la plus fréquente, chances que deux buts de suite se ressemblent, suites d'actions distinctes, réactions du gardien. À étendre aux passes et aux mouvements.
- **À l'œil** : le propriétaire tranche.

## Ce que le format change

| Sujet | Conséquence |
|---|---|
| Moteur | Rien à réécrire : même jeu en temps réel, match plus court (environ 36 min simulées au lieu de 97, attentes comprises). Calcul et séries environ 2,7 fois plus rapides. |
| Temps morts | L'écran les saute déjà ; le chrono s'arrête pendant ces attentes. Les 12 minutes sont donc presque toutes jouées. |
| Buts, tirs | Le moteur produisait deux fois trop de buts pour 90 minutes ; il en produit un peu trop peu ici (2,1). Un attaquant est vraiment seul devant le gardien 2,29 fois par match court : par minute de jeu, cela reste près de trois fois le réel (D-150, ouverte). |
| Volumes d'un vrai match | Passes, tirs, tacles, corners par match ne se comparent plus au réel. Restent comparables : rythme par minute de jeu, parts, distances, durées, espaces. |
| Attributs | Ils agissent par action, pas par minute : rien à changer. Mais chacun a moins d'actions pour se montrer : l'effet doit être net entre 60 et 85. |
| Fatigue | Comptée 2,75 fois plus vite, trois fois avant le `03i` (`movement.EFFORT_SCALE`). La récupération entre deux sprints reste en temps réel. |
| Temps additionnel | Compté au chrono affiché : 4 minutes affichées durent environ 16 × 4 s à l'écran. |
| Hasard | Autant de buts qu'un vrai match, donc autant de place pour les surprises : à vérifier contre les cotes, par écart de niveau. |
| Anciennes références | Séries, portes, bande de volumes et gardes par match : périmées. Nouvelle référence : série `fc1` (2,1 buts, 12 tirs). |

## Les lots, par priorité (refonte du 01/01/2027, DEC-388)

« prends tout ce qui reste à implémenter dans la roadmap et accorde leur une note de priorité de 1 à 4 pour le moteur. Les 1 sont les prioritaires et passeront devant les 4 […] Fais des lots un tout petit peu moins gros » (propriétaire). Cette liste remplace les étapes 3 à 8 (gardées dans l'historique Git).

**La note** répond à une question : si ce lot manquait, que vaudraient les autres ? **Dans une priorité, l'ordre des numéros est l'ordre de travail.** Un lot : 2 à 3 h, un effet visible. S'il dépasse 4 h, on livre ce qui marche et le reste devient le lot suivant.

### Priorité 1, les fondations

Sans elles, le reste serait faux ou caché : un beau dribble ne vaut rien si personne ne dispute le ballon, un centre non plus si personne ne déborde.

| N° | Lot | Ce qu'on voit | Tickets et dettes repris |
|---|---|---|---|
| 1.01 | **Ballons en l'air (`03d`)** | passes lobées, ballon piqué, hauteur visible ; **en cours, relectures** | `L40c`, `L40d`, D-165, D-167, D-121, D-61 |
| 1.02 | **L'axe se défend (`03k1`)** | serré dans l'axe, on perd le ballon comme en vrai (14 % en 5 s au milieu, 24 devant le but ; nous 6 et 9) ; le défenseur au contact dispute le ballon | D-163, D-168, D-82, D-146, D-77, D-145, D-43, `L23`, `L26` |
| 1.03 | **Recevoir serré ou lancé coûte** | un contrôle sous pression, en pleine course ou sur un ballon dur échappe parfois ; plus de ballon qui bondit, ni de contrôle qui avance tout seul | `L27` (première moitié), D-139, D-128, D-162, D-105, D-42, D-75, D-119 |
| 1.04 | **Attaquer le côté (`03k2`)** | ailiers larges, latéraux qui montent, on les sert ; l'équipe occupe la largeur | D-142, D-147, D-141, D-58, D-09, D-16, D-39, D-140, D-05 |
| 1.05 | **Déborder ou repiquer (`03k3`)** | bon pied : extérieur, vers la ligne ; inversé : il repique, le latéral double ; le défenseur ferme l'un, il prend l'autre | `L48`, D-151 |
| 1.06 | **Centrer, et la tête au but (`03k4`)** | en retrait, premier poteau, second ; la tête dépend de la façon dont le ballon arrive (`v2engine/contact.py`) | `L39`, D-03, D-122, D-123, D-60 |
| 1.07 | **Chacun son rôle pendant un centre (`03k5`)** | attaquer la surface, abords, soutien, latéral opposé, retrait : règles de la fiche `03k` | D-57, D-04, D-89 |
| 1.08 | **Une équipe qui se tient** | plus d'équipe coupée en deux, d'attaquants 6 m hors-jeu, de défenseur qui traîne ; dernière ligne juste près du but | D-160, D-161, D-86, D-87, D-88, D-10, D-13, D-68, D-24, D-08, D-49, D-38, D-135 |
| 1.09 | **Devant le but, c'est plus dur** | moins d'attaquants seuls face au gardien (6,7 par match contre 2,4 en vrai), marqueurs à l'heure | D-150, D-83, D-73, D-59, D-74, D-148, D-109, D-01, D-02, D-33 |
| 1.10 | **Mesurer la variété partout** | un seul script : passes, contrôles, dribbles, défense, têtes, arrêts ; identité sur des joueurs ordinaires ; outils remis à jour | D-172, D-25, D-149, D-69, D-171, `L17c` |

**Après le 1.09 : un match regardé par le propriétaire.** Ses remarques passent avant la priorité 2.

### Priorité 2, la richesse

Ce que vous demandez de voir : frappes, arrêts, dribbles, défense, appels, combinaisons. L'écran d'abord, pour que chaque geste livré se voie.

| N° | Lot | Ce qu'on voit | Tickets et dettes repris |
|---|---|---|---|
| 2.01 | **Les gestes se voient, le ballon** | course d'élan, pied de frappe, trajectoire courbe, tête, ballon qui quitte le pied sans saut ; gardien qui plonge et ses bras | `E06` (moitié), D-117, D-134, D-79, D-84 |
| 2.02 | **Les gestes se voient, le corps** | tacle debout et glissé, joueur à terre, crochet, feinte, protection, contrôle manqué | `E06` (moitié) |
| 2.03 | **Frapper selon l'élan et le ballon** | frappe branchée sur `contact.py` : ballon arrêté, en mouvement, de côté ; première intention, après un contrôle, après une conduite | `MF-01`, `L30`, `L32`, D-18, D-66 |
| 2.04 | **Pied fort, pied faible** | données complétées (pied connu pour 39 % des joueurs), effet sur frappes, centres et passes ; il se remet sur son bon pied | `L83` (pied) |
| 2.05 | **Frappes : ras de terre, puissante, placée** | le joueur choisit son geste ; croisée, décroisée ; rebond avant la ligne | `L84` (moitié), D-124, D-169 |
| 2.06 | **Frappes : enroulée, lob, volée** | effet du ballon enfin utilisé ; lob sur gardien avancé ; demi-volée ; dribbler le gardien, feinter la frappe | `L84`, `L31`, `L100d`, `L34`, D-110 |
| 2.07 | **Gardien : comment il touche le ballon** | bloqué, capté, boxé, repoussé dans l'axe ou de côté, bout des doigts, poteau, corner, relâché : règle de l'arrêt ci-dessous | D-125, D-115, D-95, D-94, D-97 |
| 2.08 | **Gardien : face-à-face et second ballon** | arrêt du pied, de la jambe, en croix ; en deux temps, double arrêt ; ballon repoussé ailleurs que dans les pieds | D-111, D-113, D-116, D-118, D-120, D-14, D-26, D-106, D-132 |
| 2.09 | **Gardien : sorties, place et relances** | sortie aérienne captée, boxée ou manquée ; hors de sa surface ; place ballon à 30-45 m ; relance variée ; gardiens reconnaissables | `L58` (gardien), `L102`, `L166`, D-103, D-104, D-112, D-96 |
| 2.10 | **Garder le ballon au contact** | protection dos ou épaule, se retourner, jeu dos au but, provoquer la faute | `L21`, `L24`, D-56, D-67 |
| 2.11 | **Dribbles : feinte et rythme** | feinte de corps, changement d'allure, fixer puis décaler | `L25`, D-27 |
| 2.12 | **Dribbles : gestes techniques** | passement de jambes, double contact, roulette, petit pont ; gestes préférés de chaque joueur | `L76`, `L75` |
| 2.13 | **Défendre : contenir et choisir** | temporiser, orienter vers la touche ou le mauvais pied, retarder le tacle, fermer la frappe ou le centre, un seul défenseur à la fois | D-46, D-48, D-98, D-99, D-100, D-20, D-21, D-22, D-44, D-45, D-47, D-34, D-35, D-36, `L149` |
| 2.14 | **Défendre : à chacun sa façon** | stoppeur, libéro, défenseur de zone, latéral offensif ou prudent, sentinelle ; lire une passe, dernier défenseur, retour désespéré | `SJ05` à `SJ11` (reste), D-90, D-91, D-17, D-41, D-70, `L150` |
| 2.15 | **Appels : plus longs, plus variés** | appel croisé, en diagonale, contre-appel, fixer pour libérer, leurre ; courses menées au bout | `L47`, `L06` (arc), D-136, D-143, D-129, D-127, `L165` |
| 2.16 | **Décrocher, dézoner, surcharger** | décrochage du neuf, projection du milieu, latéral intérieur, surcharge puis côté opposé | `L46`, `L72`, D-154 |
| 2.17 | **Combinaisons** | une-deux, appui et remise, passe cachée, entre les lignes, renversement, contre à trois ; plus vers l'avant, moins en retrait | `L161`, `L41`, `L49`, `L77`, `L157`, `L167`, D-144, D-166, D-72, D-50, D-51, D-52, D-138, D-137, D-76 |
| 2.18 | **Jeu de tête et seconds ballons** | prendre position, prolonger, dévier, dégager de côté ; gagner et rejouer le second ballon | `L58` (champ), D-81, D-80, D-133, D-78 |
| 2.19 | **Contrôles : les gestes** | orienté qui élimine, poitrine, cuisse, ballon aérien tué, dos au jeu | `L27` (fin), `L28` |
| 2.20 | **Chaque joueur se reconnaît** | ailiers distincts ; attributs encore invisibles entre 60 et 85 ; deux joueurs ordinaires du même poste distingués | D-153, D-28, D-92, D-93, D-130, D-131 |

Un match regardé après 2.09 (frappes et gardiens) et après 2.20.

### Priorité 3, le match et l'équipe

Coups de pied arrêtés, coachs, rythme, score, fatigue, cartons, remplacements.

| N° | Lot | Ce qu'on voit | Tickets et dettes repris |
|---|---|---|---|
| 3.01 | **Corners : se placer et défendre** | zones, marquage, joueurs restés derrière | `L60`, `L103` |
| 3.02 | **Corners : varier** | premier poteau, second, rentrant, sortant, joué court, écrans | `L61`, D-32 |
| 3.03 | **Coups francs** | direct enroulé ou puissant, mur ; indirect, joué vite | `L62` (direct), `L63` |
| 3.04 | **Penalty, coup franc centré, touche** | tireur désigné, gardien qui choisit ; touche longue | `L64`, `L59`, `L62` (touche) |
| 3.05 | **Coachs : possession et contre-attaque** | deux équipes qui se reconnaissent | `L10`, `L12` |
| 3.06 | **Coachs : défensif, offensif, pressing** | hauteur, agressivité, mélange de styles, coach sans style | `L09`, `L174`, D-37 |
| 3.07 | **Chaque formation a son jeu** | trois défenseurs, deux pointes, losange ; bloc haut ou bas | nouveau |
| 3.08 | **Le rythme du match** | accélérer, ralentir, endormir, jouer vite une remise ; temps forts nés du jeu | `L11` |
| 3.09 | **Jouer le score** | mener en reculant, en gardant le ballon ou en attaquant ; se découvrir | `L73`, `L78`, D-29, D-31 |
| 3.10 | **Fin de match et mi-temps** | tout pour égaliser, gardien qui monte ; plan revu à la pause | `L79`, fiches `04` et `10` du chantier coach |
| 3.11 | **La fatigue se voit dans les gestes** | exécution, lucidité, pressing qui baisse | `L70`, `L71`, `L168`, D-06, D-07 |
| 3.12 | **Les erreurs** | relance ratée, mésentente, glissade, excès de confiance, concentration en fin de match | nouveau ; Concentration, Composure |
| 3.13 | **Les fautes** | contact, faute tactique, sévérité de l'arbitre, avantage ; faute du gardien et penalty | `L66`, `L68`, `L100a2`, D-53, D-62, D-65 |
| 3.14 | **Jaunes et rouges, jouer à dix** | prudence du joueur averti, réorganisation à dix et contre dix | `L86`, `L91`, D-30, D-40 |
| 3.15 | **Remplacements : faire entrer un joueur** | mécanique, blessure sur contact | `L87` |
| 3.16 | **Remplacements : décider** | score, style, fatigue, cartons | `L88`, `L90` |
| 3.17 | **Le match regardé compte** | une journée complète jouable avec ce moteur | ancienne étape 8 |

### Priorité 4, le rare et le décor

Ce qui arrive une fois tous les dix matchs, ou n'a pas d'effet sur le jeu.

| N° | Lot | Ce qu'on voit | Tickets et dettes repris |
|---|---|---|---|
| 4.01 | **Gestes rares** | flottante, pointu, extérieur, talonnade au but, sombrero, prolongement acrobatique | reste des listes |
| 4.02 | **Caractère** | courage, leadership, détermination | `L74` |
| 4.03 | **Cas d'arbitrage** | main, hors-jeu rares, erreur de l'assistant, simulation | `L69`, D-63, D-64 |
| 4.04 | **VAR et échauffourées** |  | `L89` |
| 4.05 | **Célébrations et réactions** |  | `E05` |
| 4.06 | **Sorties de but, postes naturels** |  | `L85`, `L83` (postes) |
| 4.07 | **Physique fine** | allure continue, trajectoires réelles | `L50`, D-11, D-12 |
| 4.08 | **Ménage des outils et des dettes acceptées** | relire ce qui reste, retirer ce qui ne sert plus | D-15, D-23, D-101, D-102, `COUV-01` |

**Clôture.** Contrôle « 99 contre 11 » complet à la fin de chaque priorité ; réglage du nombre de buts relu à chaque lot, fixé pour de bon après la priorité 3 ; dernier match regardé par le propriétaire.

**Durée** : 55 lots, environ 157 h de travail de Claude (priorité 1 : 30 h, 2 : 60 h, 3 : 51 h, 4 : 16 h), à 30 % près.

### Règles communes

- Un geste naît de la situation, d'un attribut et du style du joueur, jamais d'un tirage « pour varier ».
- À partir du 2.01, un geste est livré **avec son affichage** et sa raison dans la trace.
- Un geste vu moins d'une fois tous les dix matchs n'est pas compté comme fait (priorité 4 exceptée).
- Un lot qui dégrade un lot déjà livré se corrige avant de continuer.
- Dettes « acceptées » : citées ici pour être relues, pas forcément corrigées.

### Règle de l'arrêt (lot 2.07)

**Règle de l'arrêt** (« La qualité des arrêts dépend du niveau du gardien mais aussi de la frappe, certaines sont imparables, d'autres nécessitent de gros réflexes ou une belle détente ») : une seule loi, en deux temps, sans tirage d'issue.
1. **Peut-il l'atteindre ?** Temps qu'il a (distance, vitesse, ballon masqué, dévié, qui flotte ou rebondit) contre temps qu'il lui faut (Reflexes pour réagir, Agility pour plonger, Jumping Reach et taille pour la hauteur, Positioning pour être déjà bien placé, One on Ones en face-à-face). Trop court pour tout gardien : imparable. Existe déjà, à compléter.
2. **Comment le touche-t-il ?** Marge qu'il lui reste (corps, deux mains, une main, bout des doigts) et force du ballon, contre Handling : bloqué, capté, boxé, repoussé (direction et hauteur données par le contact), dévié, relâché. À écrire : aujourd'hui tiré au sort selon le danger du tir et Handling.
Chaque arrêt garde sa raison dans la trace (réflexe, détente, placement, sur lui), pour l'écran et les notes. Tests : même frappe, gardiens 40, 75 et 99 ; même gardien, frappes de plus en plus dures ; une frappe imparable l'est aussi pour un 99, une frappe sur lui est prise par un 40 presque toujours.

### Comment on vérifie la variété partout

Lot 1.10, dans un seul script (`mesures/variete.py`) : sortes de passes, de contrôles, de dribbles, de gestes défensifs, de têtes et d'arrêts, comptées comme les tirs et les buts (nombre de sortes également fréquentes, part de la plus fréquente, deux de suite identiques) ; suites d'actions décrites par leurs gestes et leurs zones, pas seulement « passe, passe, tir ». **Identité** : en plus des neuf vedettes, trois trios de joueurs de Ligue 1 du même poste et du même niveau. Repères réels là où nos données le permettent, sinon à l'œil du propriétaire.

**Livrés avant la refonte** : match court (`01`), style et attributs (`02`), grappes (`03a`), pressing (`03c`), vitesse à l'écran (`03i`), jeu sur les côtés, première passe (`03b`), gardiens prudents et vraies frappes (`03h`), frappes de loin (`03j`).

**Tout ancien ticket qui apporte une plus-value reste** (propriétaire, 31/12/2026 : « En fait tout ancien ticket apportant une plus value doit rester ») : il passe par un essai rapide ; seul un essai sans effet l'écarte, et c'est écrit dans la fiche du lot.

**Retirés, sans objet dans le nouveau projet** : `E01` à `E04`, `E09` (résumé et temps forts, abandonnés par le propriétaire) ; portes 4 et 5 (`L144`, `L124`), `VIS-07`, `CAL-01`, `POOL-01`, `SCURVE-01`, `RESERVE-VIS`, `RESERVE-CAL`, `O01`, `L80` à `L82` (outils de l'ancienne méthode ; le réglage des buts est à l'étape 8).

## Méthode allégée (propriétaire, 31/12/2026 : « Oui, l'alléger »)

1. **Des lots de 2 à 3 h**, un effet visible chacun, sans portes ; une clôture et un commit par lot (DEC-374). Une fiche courte par lot : but, critères chiffrés, résultat.
2. **Essayer d'abord** : un levier dans le processus de mesure, 100 à 200 matchs sur GitHub, avant tout code gardé.
3. **Par lot** : une série de 200 matchs contre la référence, la suite de tests, une revue. Suite et séries sur GitHub.
4. **Toujours exigé** : aucun attribut à l'envers ou sans effet, même graine même match, une cause corrigée et jamais une rustine, rien dans `main` sans demande.
5. **On garde** ce qui rapproche du but ci-dessus sans défaut choquant à l'écran ; ce qui se dégrade est écrit en une ligne dans la fiche.
