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

## Étapes (ordre revu le 31/12/2026, DEC-368, puis DEC-372)

Une étape = un thème, découpé en lots de 2 à 4 h (DEC-374). Durées : travail effectif de Claude, hors calcul.

| | Étape | Contenu | Fini quand | Estimation |
|---|---|---|---|---|
| 1 | **Match court** (`format-court/01`), faite | horloge, chrono, fatigue, accélération de 10 %, mesures | 12 min par période à l'écran, 0 à 90 affiché | 3 h |
| 2 | **Style et attributs des joueurs** (`02`), faite | selon le style (mezzala, box to box, meneur…) et les attributs : choix balle au pied, puis appels, projections, décrochages, pressing et zones (`SJ05` à `SJ11`) | Pedri, Bellingham et Valverde reconnus à la même place ; idem ailiers et buteurs | 8 h |
| 3 | **Variété des circuits** (`03`) | ballons en l'air partout (renversement, ouverture, ballon piqué), une-deux, dédoublement ; centres variés ; décrochage, fixation et contre-appel, surcharges ; lignes de passe qui vont s'ouvrir, tempo ; contrôle orienté et contrôle aérien ; placement après une perte, engagement et arrivées communes en attaque ; personnalité défensive de chaque style, stoppeur, défenseur de zone, sentinelle (reste de `SJ05` à `SJ11`) (`L39`, `L48`, `L161`, `L40c`, `L40d`, `L46`, `L47`, `L72`, `L41`, `L11`, `L157`, `L27`, `L28`, `L167`, `L49`, `L77`, `L150`, `L165`, `L149`, `L06`, `COUV-01`) | aucune suite d'actions dominante ; chaque circuit vu régulièrement | 12 h |
| 4 | **Variété des duels, des frappes et des arrêts** (`04`) | protection, dos au but, feintes, changements de rythme, gestes techniques ; frappe enroulée, puissante, croisée, piquée, volée, première intention, tête, pied faible ; ballon dévié ; arrêts variés ; gestes préférés ; gardien hors de sa surface et en sortie ; allure continue (`L21`, `L24`, `L25`, `L76`, `L30` à `L32`, `L34`, `MF-01`, `L83`, `L84`, `L100d`, `L58`, `L75`, `L85`, `L102`, `L166`, `L50`) | deux buts de suite se ressemblent rarement | 13 h |
| 5 | **Coups de pied arrêtés** (`05`) | corners et coups francs variés, coup franc direct, touche longue, penalty joué (`L59` à `L64`, `L103`) | les attributs dédiés agissent ; plusieurs combinaisons | 6 h |
| 6 | **Coach et conscience du score** (`06`) | repris tel que prévu dans l'ancien projet : styles du coach (Pressing, Possession, Contre-attaque, Défensif, Offensif), leur mélange, le comportement par défaut d'un coach sans style, la note du coach ; gestion du score selon le style (mener en reculant, en gardant le ballon ou en continuant d'attaquer ; se découvrir quand on est mené ; tout pour égaliser, gardien qui monte) ; plan revu à la mi-temps ; pressing qui baisse avec la fatigue (`L174`, `L09`, `L10`, `L12`, `L73`, `L78`, `L79` ; fiches `01`, `02`, `04`, `10` de `v2-coach-et-gestion-de-match`, `L168`) | deux équipes au coach différent se reconnaissent ; à la 80e, l'équipe menée et celle qui mène ne jouent plus pareil | 9 h |
| 7 | **Cartons, infériorité numérique et remplacements** (`07`) | fautes variées, jaunes, rouges, jouer à dix et contre dix, remplacements décidés par le coach selon le score, son style, la fatigue, les cartons et les blessures, geste moins sûr quand on fatigue, caractère (Bravery, Leadership) ; main, cas de hors-jeu, VAR et échauffourées (`L66`, `L68`, `L70`, `L71`, `L74`, `L86` à `L88`, `L90`, `L91`, `L100a2`, `L69`, `L89`) | match complet du coup d'envoi à la fin | 11 h |
| 8 | **Compétitions et finitions** (`08`) | tout match regardé joué par ce moteur, son score compte ; nombre de buts ; attributs encore sans effet (Concentration, Determination, Bravery, Leadership) ; validation à l'œil ; célébrations et gestes visibles ; risque de la conduite recalé (`L74`, `E05`, `E06`, `L17c`) | une journée complète jouable ; 2,7 à 3 buts ; accord du propriétaire | 9 h |

Total : il reste environ 60 h (étapes 3 à 8). Les anciens tickets qui améliorent ou diversifient le jeu restent valables (propriétaire, 31/12/2026 : « Les anciens tickets servant a améliorer et diversifier le jeu sont toujours valable ») : ils sont rangés dans leur étape, leur fiche d'origine sert de contenu. Un lot en traite plusieurs, avec une clôture et un commit ; chacun y est coché, ou écarté avec sa raison. Le nombre de buts est relu à chaque étape et réglé pour de bon à la dernière.

### Lots de l'étape 3

| Lot | Ce qu'on voit | Anciens tickets |
|---|---|---|
| `03a` | **grappes** : les partenaires s'écartent du porteur et occupent le terrain, moins de joueurs collés au ballon | dettes D-49, D-135, D-39, D-38, D-141 |
| `03c` | **pressing** : l'équipe sort ensemble, au bon moment, et le porteur a le temps de jouer quand on ne presse pas ; tacles et duels retrouvés (D-157) | dettes D-22, D-36, D-37, D-77, D-82 ; **livré le 31/12/2026** ; buts en dette (D-158) |
| `03i` | **le match défile un peu plus vite** : 1,2 fois la réalité à l'écran, périodes toujours de 12 minutes (demande du 31/12/2026) | **livré le 31/12/2026** (DEC-380) |
| `03b` | **jeu sur les côtés** : l'ailier et le latéral libres sont servis, renversements, dédoublements, centres variés | `L48`, `L39`, `L161`, dettes D-03, D-121, D-142, D-153, D-158 (buts) ; couloir opposé vide (D-09, D-16, D-39), équipe coupée en deux (D-160), jeu vers l'avant et coup d'envoi (D-166) ; **livré le 31/12/2026** (DEC-381) ; restent au `03d` : renversements, dédoublement (`L48`), centres variés (`L39`), couloir opposé ; au `03e` : équipe coupée en deux |
| `03h` (après le `03b`) | **ne plus donner le ballon** : le gardien et les centraux ne montent plus balle au pied jusqu'à l'adversaire, on dégage long quand il le faut, l'attaquant seul face au gardien va au but | dettes D-71, D-61, D-80, D-159 ; **livré le 01/01/2027** (DEC-384), avec la vitesse des frappes (D-18) et les gardiens (D-164), avancés de l'étape 4 |
| `03j` (après le `03h`) | **frappes de loin** : le gardien atteint moins loin un ballon haut, les lucarnes existent ; moins de tirs au-delà de 25 m, plus entre 16 et 25 m ; il recule pendant le vol | dettes D-169, D-170 ; **livré le 01/01/2027** (DEC-385) |
| `03d` | ballons piqués, ouvertures, une-deux ; moins de passes en arrière | `L40c`, `L40d`, `L41`, `L167`, `L49` ; hauteur du ballon visible à l'écran (D-165), passes à travers un adversaire (D-167) ; repris du `03b` : `L48`, `L39`, `L161`, D-03, D-09, D-16, D-39, D-142, D-121 (centres trop lents), D-140 (zone saturée) ; du `03j` : D-169 (place du gardien, ballon à 30-45 m), D-171, D-172 |
| `03e` | décrochages, fixations, contre-appels, surcharges | `L46`, `L47`, `L72` ; attaquants loin hors-jeu (D-161) ; repris du `03b` : équipe coupée en deux (D-160) |
| `03f` | contrôles orientés et aériens, placement après une perte | `L11`, `L149` (venus du `03c`), `L157`, `L27`, `L28`, `L77`, `L150`, `L165` ; écart à l'adversaire comparé au réel (DEC-377) ; ballon qui bondit à la réception (D-162) |
| `03g` | styles défensifs : stoppeur, défenseur de zone, sentinelle ; bilan des gestes manquants | reste de `SJ05` à `SJ11`, `L06`, `COUV-01` ; ailiers peu distincts (D-153) |

Le `03c` passe avant le `03b` (propriétaire, 31/12/2026, DEC-376). Un lot qui dépasse 4 h au lancement est recoupé. Les étapes 4 à 8 sont découpées en lots à leur ouverture.

Défauts vus à l'écran par le propriétaire le 31/12/2026 (« Tous ces défauts ne sont pas urgents mais tous seront a corriger ») : tous rangés ci-dessus ; la défense passive dans la surface (D-163) à l'étape 4 ; les gardiens transpercés (D-164) repris au `03h`.

**Tout ancien ticket qui apporte une plus-value reste** (propriétaire, 31/12/2026 : « En fait tout ancien ticket apportant une plus value doit rester ») : il n'y a plus de réserve, chacun est rangé dans son étape. Il y passe par un essai rapide ; seul un essai sans effet l'écarte, et c'est écrit dans la fiche de l'étape.

**Retirés, sans objet dans le nouveau projet** : `E01` à `E04`, `E09` (résumé et temps forts, abandonnés par le propriétaire) ; portes 4 et 5 (`L144`, `L124`), `VIS-07`, `CAL-01`, `POOL-01`, `SCURVE-01`, `RESERVE-VIS`, `RESERVE-CAL`, `O01`, `L80` à `L82` (outils de l'ancienne méthode ; le réglage des buts est à l'étape 8).

## Méthode allégée (propriétaire, 31/12/2026 : « Oui, l'alléger »)

1. **Des lots de 2 à 4 h**, un effet visible chacun, sans portes ; une clôture et un commit par lot (DEC-374). Une fiche courte par lot : but, critères chiffrés, résultat.
2. **Essayer d'abord** : un levier dans le processus de mesure, 100 à 200 matchs sur GitHub, avant tout code gardé.
3. **Par lot** : une série de 200 matchs contre la référence, la suite de tests, une revue. Suite et séries sur GitHub.
4. **Toujours exigé** : aucun attribut à l'envers ou sans effet, même graine même match, une cause corrigée et jamais une rustine, rien dans `main` sans demande.
5. **On garde** ce qui rapproche du but ci-dessus sans défaut choquant à l'écran ; ce qui se dégrade est écrit en une ligne dans la fiche.
