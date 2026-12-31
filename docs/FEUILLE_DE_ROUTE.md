# Feuille de route — matchs courts

Créée le 31/12/2026 (`format-court/01`, DEC-366). Remplace l'ordre unique des phases (`L136`), les portes 4 et 5 et `docs/NEXT_ACTIONS.md`, gardés pour l'historique.

## But (propriétaire, 31/12/2026)

- Deux périodes de **12 minutes à l'écran**, chrono de 0 à 90. Ni résumé, ni temps forts : on regarde tout le match.
- **2,7 à 3 buts** par match en moyenne, obtenus par **plus d'occasions** (13 à 16 tirs), pas par des gardiens plus faibles.
- **Attributs fidèles.** Aucun résultat imposé : la fréquence des surprises sort du jeu et se compare au réel selon l'écart de niveau.
- Jeu riche, varié, crédible à l'œil. Déroulé **très légèrement** accéléré (10 %), jamais d'arcade.
- Statistiques : ce qui a vraiment été joué. Fatigue : comme sur 90 minutes.
- Gardés : cartons et expulsions, remplacements, coups de pied arrêtés, styles et gestes. Ancien moteur : seulement pour les matchs non regardés.

## Ce que le format change

| Sujet | Conséquence |
|---|---|
| Moteur | Rien à réécrire : même jeu en temps réel, match plus court (environ 36 min simulées au lieu de 97, attentes comprises). Calcul et séries environ 2,7 fois plus rapides. |
| Temps morts | L'écran les saute déjà ; le chrono s'arrête pendant ces attentes. Les 12 minutes sont donc presque toutes jouées. |
| Buts, tirs | Le moteur produisait deux fois trop de buts pour 90 minutes ; il en produit un peu trop peu ici (2,1). L'ancien défaut devient une réserve : un attaquant seul devant le gardien environ 2 fois par match, comme en vrai. |
| Volumes d'un vrai match | Passes, tirs, tacles, corners par match ne se comparent plus au réel. Restent comparables : rythme par minute de jeu, parts, distances, durées, espaces. |
| Attributs | Ils agissent par action, pas par minute : rien à changer. Mais chacun a moins d'actions pour se montrer : l'effet doit être net entre 60 et 85. |
| Fatigue | Comptée trois fois plus vite (`movement.EFFORT_SCALE`). La récupération entre deux sprints reste en temps réel. |
| Temps additionnel | Compté au chrono affiché : 4 minutes affichées durent environ 16 × 4 s à l'écran. |
| Hasard | Autant de buts qu'un vrai match, donc autant de place pour les surprises : à vérifier contre les cotes, par écart de niveau. |
| Anciennes références | Séries, portes, bande de volumes et gardes par match : périmées. Nouvelle référence : série `fc1` (2,1 buts, 12 tirs). |

## Étapes

Une étape = un ou deux gros lots. Durées : travail effectif de Claude, hors calcul.

| | Étape | Contenu | Fini quand | Estimation |
|---|---|---|---|---|
| 1 | **Match court** (`format-court/01`) | horloge, chrono, fatigue, accélération de 10 %, mesures | 12 min par période à l'écran, 0 à 90 affiché | 3 h |
| 2 | **Buts et rythme** (`02`) | plus d'occasions, et plus variées (centres, corners, frappes) ; jeu un peu plus direct ; attaquant laissé seul (D-148) ; puis réglage des buts | 2,7 à 3 buts, 13 à 16 tirs, 200 matchs ; occasions variées | 8 h |
| 3 | **Fidélité** (`03`) | chaque attribut 60 contre 85 ; résultats selon l'écart de niveau contre les cotes ; attributs encore sans effet (Concentration, Determination, Bravery, Leadership) | effet net et dans le bon sens partout ; surprises à fréquence réelle | 8 h |
| 4 | **Variété : passes et centres** (`04`) | centres variés, une-deux et dédoublements, renversements, ballon lobé, contrôle orienté (`L39`, `L48`, `L161`, `L40c`, `L27`, `L28`, `L167`) | chaque geste vu dans une part crédible des actions | 10 h |
| 5 | **Variété : duels et frappes** (`05`) | feintes, dos au but, protection ; pied fort et faible, volée, première intention, puissance, lob (`L21`, `L24`, `L25`, `L30` à `L32`, `L83`, `L84`, `MF-01`, `L100d`) | idem ; tirs de types différents à l'écran | 12 h |
| 6 | **Coups de pied arrêtés** (`06`) | corners, coups francs, touches longues, penalty joué, gardien dans les airs (`L58` à `L64`, `L103`) | Corners, Free Kick, Long Throws, Penalty Taking, Aerial Reach, Command of Area agissent | 14 h |
| 7 | **Cartons et remplacements** (`07`) | fautes de contact, jaunes, rouges, jouer à dix, remplacements, gestion du score, geste moins sûr quand on fatigue (`L66`, `L70`, `L78`, `L86` à `L88`, `L90`, `L91`) | match complet du coup d'envoi à la fin | 14 h |
| 8 | **Styles et gestes préférés** (`08`) | styles par poste et consignes d'équipe (`SJ05` à `SJ11`, `L09`, `L10`, `L12`, `L75`, `L85`) | deux joueurs du même poste ne jouent pas pareil | 12 h |
| 9 | **Compétitions** (`09`) | tout match regardé est joué par ce moteur et son score compte ; l'ancien pour les autres | une journée complète jouable de bout en bout | 6 h |
| 10 | **Finitions** (`10`) | réglage final des buts, célébrations et gestes visibles (`E05`, `E06`), validation à l'œil | 2,7 à 3 buts sur 500 matchs, accord du propriétaire | 8 h |

Total : environ 95 h. Le nombre de buts bouge à chaque étape : il est relu à chaque lot et réglé pour de bon à l'étape 10.

**Retirés** : `E01` à `E04`, `E09` (résumé, temps forts) ; portes 4 et 5, `VIS-07`, `CAL-01`, `POOL-01`, `SCURVE-01`, `RESERVE-VIS`, `RESERVE-CAL`, `COUV-01`, `O01` ; `L80` à `L82` (repris aux étapes 2 et 10) ; VAR et échauffourées (`L89`). **En réserve**, repris seulement si le défaut se voit à l'écran : `L157`, `L46`, `L47`, `L72`, `L150`, `L41`, `L11`, `L165`, `L40d`, `L49`, `L50`, `L73`, `L149`, `L168`, `L166`, `L17c`, `L77`, `L34`, `L102`, `L06`, `L100a2`, `L71`, `L68`, `L69`, `L74` (repris à l'étape 3), `L76`.

## Méthode allégée (propriétaire, 31/12/2026 : « Oui, l'alléger »)

1. **Des lots plus gros**, sans sous-tickets ni portes. Une fiche courte par lot : but, critères chiffrés, résultat.
2. **Essayer d'abord** : un levier dans le processus de mesure, 100 à 200 matchs sur GitHub, avant tout code gardé.
3. **Par lot** : une série de 200 matchs contre la référence, la suite de tests, une revue. Suite et séries sur GitHub.
4. **Toujours exigé** : aucun attribut à l'envers ou sans effet, même graine même match, une cause corrigée et jamais une rustine, rien dans `main` sans demande.
5. **On garde** ce qui rapproche du but ci-dessus sans défaut choquant à l'écran ; ce qui se dégrade est écrit en une ligne dans la fiche.
