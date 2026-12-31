# Feuille de route — matchs courts

Créée le 31/12/2026 (`format-court/01`, DEC-366). Remplace l'ordre unique des phases (`L136`), les portes 4 et 5 et `docs/NEXT_ACTIONS.md`, gardés pour l'historique.

## But (propriétaire, 31/12/2026)

**1. On reconnaît les joueurs à leur jeu.** « Quand je vois pedri et Bellingham je dois sentir une vraie différence meme si ce sont 2 très bons joueurs. » Les attributs et les gestes préférés se voient dans le style de jeu.

**2. Rien ne se répète.** « Je ne veux pas avoir la sensation de voir les mêmes actions et les mêmes buts […] Les passes, mouvements circuits de jeux, frappes , arrêts doivent tous être très variés comme dans le vrai foot. »

**3. Cohérent et réaliste à l'œil**, sans viser le réalisme absolu. Jamais d'arcade.

Cadre : deux périodes de 12 minutes à l'écran, chrono de 0 à 90, déroulé 10 % plus vite ; 2,7 à 3 buts par match par plus d'occasions ; aucun résultat imposé, surprises à fréquence crédible selon l'écart de niveau ; statistiques de ce qui a été joué ; fatigue comme sur 90 minutes ; ni résumé, ni temps forts. Gardés : cartons, remplacements, coups de pied arrêtés, styles et gestes. Ancien moteur : seulement les matchs non regardés.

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
| Fatigue | Comptée trois fois plus vite (`movement.EFFORT_SCALE`). La récupération entre deux sprints reste en temps réel. |
| Temps additionnel | Compté au chrono affiché : 4 minutes affichées durent environ 16 × 4 s à l'écran. |
| Hasard | Autant de buts qu'un vrai match, donc autant de place pour les surprises : à vérifier contre les cotes, par écart de niveau. |
| Anciennes références | Séries, portes, bande de volumes et gardes par match : périmées. Nouvelle référence : série `fc1` (2,1 buts, 12 tirs). |

## Étapes (ordre revu le 31/12/2026, DEC-368)

Une étape = un ou deux gros lots. Durées : travail effectif de Claude, hors calcul.

| | Étape | Contenu | Fini quand | Estimation |
|---|---|---|---|---|
| 1 | **Match court** (`format-court/01`), faite | horloge, chrono, fatigue, accélération de 10 %, mesures | 12 min par période à l'écran, 0 à 90 affiché | 3 h |
| 2 | **Personnalité** (`02`), faite | selon le style (mezzala, box to box, meneur…) et les attributs : choix balle au pied, puis appels, projections, décrochages, pressing et zones (`SJ05` à `SJ11`) | Pedri, Bellingham et Valverde reconnus à la même place ; idem ailiers et buteurs | 8 h |
| 3 | **Variété des circuits** (`03`) | centres, une-deux, dédoublements, renversements, ballons lobés ; équipes qui ne construisent pas toutes pareil (`L39`, `L48`, `L161`, `L40c`, `L09`, `L10`, `L12`) | aucune suite d'actions dominante ; chaque circuit vu régulièrement | 7 h |
| 4 | **Variété des frappes et des arrêts** (`04`) | enroulée, puissante, croisée, piquée, volée, première intention, tête, pied faible ; arrêts variés (`L30` à `L32`, `L83`, `L84`, `L100d`, `L58`) | deux buts de suite se ressemblent rarement | 7 h |
| 5 | **Coups de pied arrêtés** (`05`) | corners et coups francs variés, coup franc direct, touche longue, penalty joué (`L59` à `L64`, `L103`) | les attributs dédiés agissent ; plusieurs combinaisons | 6 h |
| 6 | **Cartons et remplacements** (`06`) | jaunes, rouges, jouer à dix, remplacements, gestion du score (`L78`, `L86` à `L88`, `L90`, `L91`) | match complet du coup d'envoi à la fin | 7 h |
| 7 | **Compétitions et finitions** (`07`) | tout match regardé joué par ce moteur, son score compte ; nombre de buts ; attributs encore sans effet (Concentration, Determination, Bravery, Leadership) ; validation à l'œil | une journée complète jouable ; 2,7 à 3 buts ; accord du propriétaire | 8 h |

Total : environ 43 h après l'étape 1, contre 95 h dans la première version : étapes regroupées, une seule clôture par étape, contrôles des anciens outils en archive, contenu ramené à ce qui se voit. Le nombre de buts est relu à chaque étape et réglé pour de bon à la dernière.

**Retirés** : `E01` à `E04`, `E09` (résumé, temps forts) ; portes 4 et 5, `VIS-07`, `CAL-01`, `POOL-01`, `SCURVE-01`, `RESERVE-VIS`, `RESERVE-CAL`, `COUV-01`, `O01` ; `L80` à `L82` (repris à l'étape 7) ; VAR et échauffourées (`L89`). **En réserve**, repris seulement si le défaut se voit à l'écran : `L157`, `L46`, `L47`, `L72`, `L150`, `L41`, `L11`, `L165`, `L40d`, `L49`, `L50`, `L73`, `L149`, `L168`, `L166`, `L17c`, `L77`, `L34`, `L102`, `L06`, `L100a2`, `L71`, `L68`, `L69`, `L74` (repris à l'étape 7), `L27`, `L28`, `L21`, `L24`, `L25`, `L66`, `L70`, `L75`, `L85`, `MF-01`, `E05`, `E06`.

## Méthode allégée (propriétaire, 31/12/2026 : « Oui, l'alléger »)

1. **Des lots plus gros**, sans sous-tickets ni portes. Une fiche courte par lot : but, critères chiffrés, résultat.
2. **Essayer d'abord** : un levier dans le processus de mesure, 100 à 200 matchs sur GitHub, avant tout code gardé.
3. **Par lot** : une série de 200 matchs contre la référence, la suite de tests, une revue. Suite et séries sur GitHub.
4. **Toujours exigé** : aucun attribut à l'envers ou sans effet, même graine même match, une cause corrigée et jamais une rustine, rien dans `main` sans demande.
5. **On garde** ce qui rapproche du but ci-dessus sans défaut choquant à l'écran ; ce qui se dégrade est écrit en une ligne dans la fiche.
