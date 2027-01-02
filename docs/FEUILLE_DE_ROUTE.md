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
| Buts, tirs | Le moteur produisait deux fois trop de buts pour 90 minutes ; il en produit ici 3,05 (moteur du `03d`, 296 matchs), en haut de l'objectif. Un attaquant est vraiment seul devant le gardien 2,3 fois par match court : par minute de jeu, cela reste près de trois fois le réel (D-150, ouverte). |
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
| 1.01 | **Ballons en l'air (`03d`)** | passes lobées, ballon piqué, hauteur visible ; **livré le 01/01/2027** | `L40c`, `L40d`, D-165, D-167, D-121, D-61 |
| 1.02 | **Mesurer la variété** | un seul script pour passes, centres, têtes, contrôles, duels ; identité sur des joueurs ordinaires ; **référence fixe** pour tous les lots suivants ; le contrôle des notes lit aussi le second joueur d'un duel ; **livré le 01/01/2027** | D-149, D-172, D-25 |
| 1.03 | **L'axe se défend** | au contact, le défenseur dispute le ballon ; sans pluie de fautes ; **livré le 01/01/2027** | D-163, D-168, D-82, D-146, D-77, D-145, D-43, D-53, `L23`, `L26` |
| 1.04 | **Lever le ballon coûte** | un défenseur ou un gardien tranquille relance au sol ; un ballon en l'air arrive moins souvent. Perdre le ballon sous pression : trois séries d'essais sans effet, porté par le 1.14 (DEC-393) ; **livré le 01/01/2027** | D-175 (joueurs libres) |
| 1.05 | **La défense près de son but** | les défenseurs restent alignés ; un attaquant hors-jeu n'est plus suivi dans leur dos ; **livré le 02/01/2027** (trous, retours, ligne trop basse à 40-60 m : lot 1.13 ; sortie sur les côtés : lot 1.06) | D-86, D-87, D-88, D-68, D-24, D-10, D-13, D-59, D-74, D-163, D-146, D-77 |
| 1.06 | **Attaquer le côté (`03k`)** | **première partie, la défense, livrée le 02/01/2027 (DEC-403) : les milieux du centre glissent vers le côté du ballon ; reste la partie attaque, `1.06b`, maintenant ; ailiers reconnus 72 % (D-188)** ; **la défense sort d'abord sur les côtés (expert, 01/01/2027 : prises serrées 14 % contre 35 en vrai, `1.04-serie.log`)** ; ailiers larges, latéraux qui montent et qu'un partenaire couvre, renversements : on sert le couloir | D-142, D-147, D-141, D-58, D-09, D-16, D-39, D-140, D-179, D-05, `L161` |
| 1.07 | **Le bon pied de chaque joueur** | données complétées (connu pour 39 % des joueurs) ; rien d'autre ne change encore | `L83` (données) |
| 1.08 | **Déborder ou repiquer** | bon pied : extérieur, vers la ligne ; inversé : il repique, le latéral double ; le défenseur ferme l'un, il prend l'autre ; ailiers enfin distincts | `L48`, D-151, D-153, D-178 |
| 1.09 | **Centrer, et la tête au but** | en retrait, premier poteau, second ; la tête dépend de la façon dont le ballon arrive (`v2engine/contact.py`, constantes à valider avant) | `L39`, D-03, D-121 (vitesse du centre), D-122, D-123, D-179 |
| 1.10 | **Le gardien et la défense sur un centre haut** | il sort capter ou boxer, ou reste ; le défenseur dégage sur le côté, pas toujours droit devant. **Livré avec le 1.09**, sinon pluie de buts de la tête | `L58` (gardien), D-80, D-81 |
| 1.11 | **Occuper la surface** | trois dans la surface (1,6 aujourd'hui, les milieux n'arrivent jamais), abords, soutien, latéral opposé, retrait | fiche `03k`, D-04 |
| 1.12 | **Défendre un centre** | qui prend le premier poteau, le second, le retrait ; qui suit l'arrivant, qui sort sur le centreur | D-57, D-89, D-73 |
| 1.13 | **Une équipe d'un seul bloc** | **livré en partie le 02/01/2027 (DEC-399, DEC-400)** : les attaquants n'attendent plus hors-jeu, la défense suit le ballon à la hauteur du réel ; **1.13b, livré le 02/01/2027 (DEC-402)** : des attaquants moins alignés ; reste, **1.13c** après le 1.12 : équipe coupée en deux, trous, milieux qui redescendent, grappes | D-160, D-161, D-174, D-49, D-38, D-135, D-08, D-184, D-86 (ligne trop basse à 40-60 m), D-87 (reste), D-88, D-68 |
| 1.14 | **Jouer vers l'avant** | **test d'amont fait, deux essais retirés (02/01/2027) ; repris à sa place, après le 1.13** ; un joueur pressé tente et perd plus de ballons (25 % contre 38 en vrai) ; moins de passes en retrait ; plus de passe à travers un groupe ; une bonne vision sert enfin | D-166, D-173 (ballon piqué), D-167 (reste), D-72, D-50, D-51, D-52, D-76, D-26, D-139, D-175 (défenseur pressé), D-181, D-182 (variété des passes), D-183, D-82, D-61 (part des dégagements), `L27` (pression), D-69, D-75, D-119, `L23` et `L26` (reste) |
| 1.15 | **Devant le but, c'est plus dur** | moins d'attaquants seuls face au gardien (2,3 par match court, environ 0,9 en vrai) | D-150, D-83, D-148, D-109, D-02, D-145 |
| 1.16 | **Des contrôles propres** | plus de ballon qui bondit, de contrôle qui avance tout seul, de demi-tour instantané | D-162, D-105, D-42, D-175, D-178, D-128, `L17c`, D-139 (suite de la réception sous pression) |
| 1.17 | **Voir les duels et les têtes** | tacle debout et glissé, joueur à terre, tête, ballon qui quitte le pied sans saut | `E06` (partie), D-117, D-79, D-84 |

**Après le 1.17** : réglage du nombre de buts (400 matchs contre la référence fixe), contrôle des notes « 99 contre 11 », et **un match regardé par le propriétaire**. Contrôle des notes aussi après le 1.12.

### Priorité 2, la richesse

Ce que vous demandez de voir : frappes, arrêts, dribbles, défense, appels, combinaisons. L'écran d'abord, pour que chaque geste livré se voie.

| N° | Lot | Ce qu'on voit | Tickets et dettes repris |
|---|---|---|---|
| 2.01 | **Voir les frappes et le gardien** | course d'élan, pied de frappe, plongeon, bras | `E06` (partie), D-134 |
| 2.02 | **Garder le ballon au contact** | protection dos ou épaule, se retourner, jeu dos au but, provoquer la faute ; dessiné | `L21`, `L24`, D-56, D-67, D-43 |
| 2.03 | **Frapper selon l'élan et le ballon** | `contact.py` : ballon arrêté, en mouvement, de côté ; première intention, après un contrôle, après une conduite | `MF-01`, `L30`, `L32`, D-66 |
| 2.04 | **Pied faible** | effet sur frappes, centres et passes ; il se remet sur son bon pied | `L83` (effet) |
| 2.05 | **Frappes : ras de terre, puissante, placée** | croisée, décroisée ; rebond avant la ligne ; le tireur se juge bien de loin | `L84` (moitié), D-124, D-169, D-171 |
| 2.06 | **Frappes : enroulée et lob** | trajectoire courbe, à l'écran aussi ; lob sur gardien avancé | `L84`, `L100d` |
| 2.07 | **Frappes : volée, et face au gardien** | volée, demi-volée ; dribbler le gardien, feinter la frappe ; ballon dévié | `L31`, `L34`, D-110 |
| 2.08 | **Gardien : comment il touche le ballon** | bloqué, capté, boxé, repoussé dans l'axe ou de côté et en hauteur, bout des doigts, poteau, corner, relâché ; remplace le tirage actuel | D-125, D-115, D-95, D-94, D-97, D-177 |
| 2.09 | **Gardien : face-à-face et second ballon** | arrêt du pied, de la jambe, en croix ; en deux temps, double arrêt | D-111, D-113, D-116, D-118, D-120, D-14, D-106, D-132 |
| 2.10 | **Gardien : place, hors de sa surface, relances** | gardiens reconnaissables | `L102`, `L166`, D-103, D-104, D-112, D-96 |
| 2.11 | **Dribbles : feinte et rythme** | feinte de corps, changement d'allure, fixer puis décaler ; tourner avec le ballon a un coût | `L25`, D-27 |
| 2.12 | **Dribbles : gestes techniques** | passement de jambes, double contact, roulette, petit pont ; gestes préférés de chaque joueur | `L76`, `L75` |
| 2.13 | **Défendre : contenir et orienter** | temporiser, orienter vers la touche ou le mauvais pied, retarder le tacle, se jeter devant la frappe (courage) | D-46, D-48, D-47, D-45, D-44, `L74` (Bravery) |
| 2.14 | **Défendre : qui presse, qui couvre** | un seul défenseur à la fois, les autres couvrent ; pas d'hésitation | D-98, D-99, D-100, D-20, D-21, D-22, D-34, D-35, D-36, `L149` |
| 2.15 | **Défenseurs centraux reconnaissables** | stoppeur, libéro, défenseur de zone ; lire une passe, dernier défenseur | `SJ05` à `SJ11` (reste), D-90, D-41, D-70, D-17 |
| 2.16 | **Latéraux et sentinelles reconnaissables** | offensif ou prudent ; serrer son ailier ; protéger la défense | `SJ05` à `SJ11` (reste), D-91 |
| 2.17 | **Les secondes qui suivent** | après une perte : repli ou contre-pressing ; après une récupération : contre-attaque à trois ou garder | `L150`, D-129 |
| 2.18 | **Sortir le ballon sous pression** | relance à plusieurs depuis l'arrière ; jouer avant que le presseur arrive | `L11` (porteur), `L157` |
| 2.19 | **Appels : plus longs, plus variés** | croisé, en diagonale, contre-appel, fixer pour libérer, leurre ; courses menées au bout | `L47`, `L06` (arc), D-136, D-143, D-127, `L165`, D-60 |
| 2.20 | **Décrocher, dézoner, surcharger** | décrochage du neuf, projection du milieu, latéral intérieur, surcharge puis côté opposé | `L46`, `L72`, D-154 |
| 2.21 | **Combinaisons** | une-deux, appui et remise, passe cachée, entre les lignes | `L41`, `L49`, `L77`, `L167`, D-144, D-137, D-138 |
| 2.22 | **Jeu de tête et seconds ballons** | prendre position, prolonger, dévier ; gagner et rejouer le second ballon | `L58` (champ), D-133, D-78 |
| 2.23 | **Contrôles : les gestes** | orienté qui élimine, poitrine, cuisse, ballon aérien tué, dos au jeu | `L27` (fin), `L28` |
| 2.24 | **Corners : se placer et défendre** | zones, marquage, joueurs restés derrière | `L60`, `L103` |
| 2.25 | **Corners : varier** | premier poteau, second, rentrant, sortant, joué court, écrans | `L61`, D-32 |
| 2.26 | **Les erreurs** | relance ratée, mésentente, glissade, excès de confiance, concentration en fin de match | Concentration, Composure |
| 2.27 | **Chaque joueur se reconnaît** | notes encore invisibles entre 60 et 85 ; deux joueurs ordinaires du même poste distingués | D-28, D-92, D-93, D-130, D-131 |

Mêmes rendez-vous après le 2.10 (frappes et gardiens) et après le 2.27.

### Priorité 3, le match et l'équipe

Coups de pied arrêtés, coachs, rythme, score, fatigue, cartons, remplacements.

| N° | Lot | Ce qu'on voit | Tickets et dettes repris |
|---|---|---|---|
| 3.01 | **Coups francs** | direct enroulé ou puissant, mur ; indirect, joué vite | `L62` (direct), `L63` |
| 3.02 | **Penalty, coup franc centré, touche** | tireur désigné, gardien qui choisit (aujourd'hui 78 % pour tous) ; touche longue | `L64`, `L59`, `L62` (touche) |
| 3.03 | **Coachs : possession et contre-attaque** | les consignes du coach existent mais n'agissent pas encore : à construire | `L10`, `L12` |
| 3.04 | **Coachs : défensif, offensif, pressing** | hauteur, agressivité, mélange de styles, coach sans style | `L09`, `L174`, D-37 |
| 3.05 | **Chaque formation a son jeu** | trois défenseurs, deux pointes, losange ; bloc haut ou bas | nouveau |
| 3.06 | **Le rythme du match** | accélérer, ralentir, endormir, jouer vite une remise ; temps forts nés du jeu | `L11` (équipe) |
| 3.07 | **Jouer le score** | mener en reculant, en gardant le ballon ou en attaquant ; se découvrir | `L73`, `L78`, D-29, D-31 |
| 3.08 | **Fin de match et mi-temps** | tout pour égaliser, gardien qui monte ; plan revu à la pause | `L79`, fiches `04` et `10` du chantier coach |
| 3.09 | **La fatigue se voit dans les gestes** | exécution, lucidité, pressing qui baisse ; aujourd'hui elle ne touche que la course | `L70`, `L71`, `L168`, D-06, D-07 |
| 3.10 | **Les fautes** | contact, faute tactique, gravité liée au geste ; faute du gardien et penalty | `L66`, `L68`, `L100a2`, D-62, D-65, D-180, D-53 |
| 3.11 | **Jaunes et rouges, jouer à dix** | prudence du joueur averti, réorganisation à dix et contre dix | `L86`, `L91`, D-30, D-40 |
| 3.12 | **Remplacements : faire entrer un joueur** | mécanique, blessure sur contact | `L87` |
| 3.13 | **Remplacements : décider** | score, style, fatigue, cartons | `L88`, `L90` |
| 3.14 | **Le match regardé compte** | une journée complète jouable avec ce moteur ; peut être avancé à tout moment | ancienne étape 8 |

### Priorité 4, le rare et le décor

Ce qui arrive une fois tous les dix matchs, ou n'a pas d'effet sur le jeu.

| N° | Lot | Ce qu'on voit | Tickets et dettes repris |
|---|---|---|---|
| 4.01 | **Gestes rares** | flottante, pointu, extérieur, talonnade au but, sombrero, reprise acrobatique | reste des listes |
| 4.02 | **Caractère** | leadership, détermination | `L74` (reste) |
| 4.03 | **Arbitrage : cas rares** | main, hors-jeu rares, erreur de l'assistant, simulation, VAR, échauffourées | `L69`, `L89`, D-63, D-64 |
| 4.04 | **Célébrations et réactions** |  | `E05` |
| 4.05 | **Sorties de but, postes naturels** |  | `L85`, `L83` (postes) |
| 4.06 | **Physique fine** | allure continue, trajectoires réelles | `L50`, D-11, D-12 |
| 4.07 | **Ménage des outils et des dettes acceptées** | relire ce qui reste, retirer ce qui ne sert plus | D-15, D-19, D-23, D-101, D-102, `COUV-01` |

**Clôture.** Dernier rendez-vous de réglage après la priorité 3 (nombre de buts : D-01, D-33) ; dernier match regardé par le propriétaire.

**Durée** : 65 lots (priorité 1 : 17, 2 : 27, 3 : 14, 4 : 7), **200 à 260 h** de travail de Claude. Les lots visent 2 à 3 h ; les derniers en ont pris 4 à 6, l'estimation en tient compte.

### Règles communes

- Un geste naît de la situation, d'un attribut et du style du joueur, jamais d'un tirage « pour varier ».
- À partir du 2.01, un geste est livré **avec son affichage** et sa raison dans la trace.
- Un geste rare en vrai reste rare : sa fréquence se compare au réel, elle ne se gonfle pas pour être vue.
- Un lot qui dégrade un lot déjà livré se corrige avant de continuer. Les chiffres des centres (1.09) sont rejoués après le 1.15.
- **Nombre de buts** : bande 2,3 à 3,5 à chaque lot, relevé des tirs, de leur qualité, des arrêts, des attaquants seuls, des penaltys et des buts par origine. Réglé aux seuls rendez-vous, à la cause, jamais par un coefficient ni en changeant le gardien pour rattraper les buts.
- **Une gêne ne compte qu'une fois** : sur un même joueur, on mesure l'effet cumulé (tacle et contrôle serré ; contact et précision de la tête ; élan, déséquilibre et pied faible ; fatigue et erreurs).
- Les constantes sont présentées au propriétaire, groupées à chaque rendez-vous.
- Dettes « acceptées » : citées ici pour être relues, pas forcément corrigées.

### Contact balle-corps (lots 1.09 et 2.03)

Description donnée par le propriétaire (01/01/2027), module `v2engine/contact.py`, **pas encore codé** : « pour chaque frappe/tête, calcule le vecteur vitesse relatif balle-joueur, l'angle d'incidence et le point de contact. La qualité/puissance = projection du vecteur balle sur la direction d'action × vitesse relative × facteur de surface, avec forte perte si la balle arrive de derrière ou de côté. » Tête au 1.09, pied au 2.03, même module. Existe déjà, à reprendre et non à doubler : le choc tête contre ballon de la remise (`tete.strike`). Constantes (facteur de surface, pertes selon l'angle) proposées au propriétaire avant le code.

### Règle de l'arrêt (lot 2.08)

**Règle de l'arrêt** (« La qualité des arrêts dépend du niveau du gardien mais aussi de la frappe, certaines sont imparables, d'autres nécessitent de gros réflexes ou une belle détente ») : une seule loi, en deux temps, sans tirage d'issue.
1. **Peut-il l'atteindre ?** Temps qu'il a (distance, vitesse, ballon masqué, dévié, qui flotte ou rebondit) contre temps qu'il lui faut (Reflexes pour réagir, Agility pour plonger, Jumping Reach et taille pour la hauteur, Positioning pour être déjà bien placé, One on Ones en face-à-face). Trop court pour tout gardien : imparable. Existe déjà, à compléter.
2. **Comment le touche-t-il ?** Marge qu'il lui reste (corps, deux mains, une main, bout des doigts) et force du ballon, contre Handling : bloqué, capté, boxé, repoussé (direction et hauteur données par le contact), dévié, relâché. À écrire : aujourd'hui tiré au sort selon le danger du tir et Handling.
Chaque arrêt garde sa raison dans la trace (réflexe, détente, placement, sur lui), pour l'écran et les notes. Tests : même frappe, gardiens 40, 75 et 99 ; même gardien, frappes de plus en plus dures ; une frappe imparable l'est aussi pour un 99, une frappe sur lui est prise par un 40 presque toujours.

### Comment on vérifie la variété partout

Lot 1.02, dans un seul script (`mesures/variete.py`) : sortes de passes, de contrôles, de dribbles, de gestes défensifs, de têtes et d'arrêts, comptées comme les tirs et les buts (nombre de sortes également fréquentes, part de la plus fréquente, deux de suite identiques) ; suites d'actions décrites par leurs gestes et leurs zones, pas seulement « passe, passe, tir ». **Identité** : en plus des neuf vedettes, trois trios de joueurs de Ligue 1 du même poste et du même niveau. Repères réels là où nos données le permettent, sinon à l'œil du propriétaire.

**Livrés avant la refonte** : match court (`01`), style et attributs (`02`), grappes (`03a`), pressing (`03c`), vitesse à l'écran (`03i`), jeu sur les côtés, première passe (`03b`), gardiens prudents et vraies frappes (`03h`), frappes de loin (`03j`).

**Tout ancien ticket qui apporte une plus-value reste** (propriétaire, 31/12/2026 : « En fait tout ancien ticket apportant une plus value doit rester ») : il passe par un essai rapide ; seul un essai sans effet l'écarte, et c'est écrit dans la fiche du lot.

**Retirés, sans objet dans le nouveau projet** : `E01` à `E04`, `E09` (résumé et temps forts, abandonnés par le propriétaire) ; portes 4 et 5 (`L144`, `L124`), `VIS-07`, `CAL-01`, `POOL-01`, `SCURVE-01`, `RESERVE-VIS`, `RESERVE-CAL`, `O01`, `L80` à `L82` (outils de l'ancienne méthode ; le réglage des buts est à l'étape 8).

## Méthode allégée (propriétaire, 31/12/2026 : « Oui, l'alléger »)

1. **Des lots de 2 à 3 h**, un effet visible chacun, sans portes ; une clôture et un commit par lot (DEC-374). Une fiche courte par lot : but, critères chiffrés, résultat.
2. **Essayer d'abord** : un levier dans le processus de mesure, 100 à 200 matchs sur GitHub, avant tout code gardé.
3. **Par lot, à partir du 1.02** (DEC-390) : petits essais (deux réglages au plus), tests verts, relecture du code par l'expert et le contrôle qualité, puis une seule série d'environ 300 matchs contre la référence. Reconnaissance des joueurs tous les 3 ou 4 lots et à chaque lot qui touche à leur style. **Un match regardé par le propriétaire tous les 3 ou 4 lots** : le premier après le 1.04. Suite et séries sur GitHub.
4. **Toujours exigé** : aucun attribut à l'envers ou sans effet, même graine même match, une cause corrigée et jamais une rustine, rien dans `main` sans demande.
5. **On garde** ce qui rapproche du but ci-dessus sans défaut choquant à l'écran ; ce qui se dégrade est écrit en une ligne dans la fiche.
