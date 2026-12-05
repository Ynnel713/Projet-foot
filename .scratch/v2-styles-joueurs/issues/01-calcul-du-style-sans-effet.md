# 01: Calcul du style de joueur, table de référence, tracé sans effet sur le jeu

**Chantier :** `v2-styles-joueurs` (`spec.md`, demande du propriétaire du 05/12/2026). **Priorité :** P0 (socle du chantier). **Catégorie :** structure.

**Status:** livré (05/12/2026), validé expert + QC

**En clair :** le moteur apprend à lire la fiche d'un joueur et à en déduire son style (un attaquant de 1,94 m, costaud et lent devient pivot ; un latéral rapide, bon centreur et bon dans les appels devient piston). Dans ce ticket, le style est seulement calculé et écrit dans la trace : sur le terrain, rien ne change encore.

**Constat vérifié :** `roles.role_of` et `roles.team_roles` lisent la colonne « Catégorie » (906 joueurs sur 7 473) ; les autres prennent le rôle par défaut du poste.

**What to build :**
- Module `v2engine/style_joueur.py`, fonction pure `style_of(poste, notes, pied, gestes) -> StyleResult` (style retenu, score, **intensité**, deuxième style et son score, les trois attributs qui pèsent le plus, pour l'affichage du ticket 03).
- Catalogue du propriétaire du 05/12/2026 (8 familles de postes, 19 styles, `spec.md`) : poids par attribut, bonus de gestes préférés et de pied, styles des milieux selon le poste. Chaque joueur reçoit toujours un style ; son intensité suit la netteté de ses points forts. *(Version initiale : 30 styles, un seuil et un style par défaut par famille, remplacés le 05/12/2026, voir Comments.)* Notes lues par la façade (`condition.intrinsic_rating`, R6 : la note intrinsèque, pas la note fatiguée ; le style ne change pas pendant le match).
- Table de référence figée (moyenne et écart-type de chaque attribut utilisé, par famille de poste), écrite dans un fichier de données versionné et régénérée par `scripts/reference_styles.py` sur décision du propriétaire.
- Valeur manquante (attribut absent, taille inconnue, pied inconnu) : écart nul, jamais d'exception.
- Style tracé à côté du rôle actuel (`MatchTrace`), sans effet.
- Banc `scripts/banc_styles.py` : répartition des styles par famille, accord avec la « Catégorie » (matrice de confusion), liste des 10 joueurs les plus typés de chaque style pour une relecture à l'œil par le propriétaire.

**Constantes produit à proposer avant le code :** poids de chaque style, bonus (prototype : 0,4 écart-type), seuil (prototype : 0,5), familles de postes (prototype : SA avec les attaquants).

**Attributs :** lecture seule de 40 attributs, de la taille, du pied fort et des gestes préférés. Aucun effet nouveau (R1 sans objet).

## Acceptance criteria
*(Critères en vigueur après la redéfinition du catalogue du 05/12/2026 ; version initiale et amendements dans les Comments.)*
- [ ] Chaque joueur reçoit un style de son poste (aucun style vide hors poste inconnu) ; chaque style attribué à au moins 5 % et au plus 65 % de sa famille (gardiens : style unique)
- [ ] Intensité : 1 pour un joueur au score médian de sa famille, bornée à [0,25 ; 2] (amendé après la réserve A3 du passage 2 : au plus environ un joueur sur dix à la borne), plus forte quand les points forts sont plus nets (test), invariante au niveau
- [ ] Accord exact avec la « Catégorie » ≥ 50 % sur les étiquettes qui ont un style équivalent, et ≥ 45 % sur regista, piston, ailier inversé, pivot (amendement accepté par le propriétaire : « Amender le critère (Recommandé) », 05/12/2026) ; chaque écart majeur expliqué dans le rapport
- [ ] Liste des joueurs les plus typés relue et validée par le propriétaire (exemples connus : un pivot doit ressembler à un pivot)
- [ ] Déterminisme : deux calculs, mêmes styles pour les 7 473 joueurs ; ajouter un joueur fictif à la base ne change le style d'aucun autre
- [ ] Empreintes de trace inchangées hors champ du style (aucun effet sur le jeu), suite complète passée

## Estimation
Analyse 45 min, développement 1 h 30, tests 45 min, intégration et vérifications 30 min. **Total 3 h 30.** Confiance moyenne (réglage des poids pour atteindre l'accord visé). Temps machine : banc sur la base, moins d'une minute ; suite complète environ 2 min 30.

**Blocked by :** aucun (décisions du propriétaire du 05/12/2026 dans `spec.md`).

**Bloque :** 02, 03.

## Comments

### Lancement (05/12/2026, PC)

**Estimation annoncée :** 3 h 30 (analyse 45 min, développement 1 h 30, tests 45 min, intégration et vérifications 30 min), confiance moyenne. Branche `claude/v2-styles-joueurs-01`, partie de `main` (`f8e1fef`) ; aucune autre session sur ce chantier (chantier créé le jour même).

**Constantes proposées par Claude et retenues par délégation du propriétaire** (« Considéré que je valide toujours tes recommandations », 03/12/2026) ; chiffres réels non trouvés, choix tactiques :
- poids des 30 styles : `v2engine/style_joueur.CATALOGUE` (ceux de `spec.md`, libéro : Rushing Out 2 au lieu de 3) ;
- profil relatif (`CENTRAGE`) : écart à la moyenne de la famille de postes, moins l'écart moyen du joueur. Sans lui, le style suivait le niveau (note moyenne 52 à 54 pour le style par défaut, 64 à 76 pour les autres) ; avec lui, 60 contre 63,5 ;
- **points forts d'abord** (remarque du propriétaire en cours de ticket : « une note moyenne dans l'absolu, si elle fait partie des meilleures notes d'un joueur doit être considéré comme son atout ») : une faiblesse sur un attribut qui porte le style compte à moitié (`PART_FAIBLESSE = 0,5`) ;
- **taille** (remarque du propriétaire : « la taille n'est pas un niveau mais pèse quand même dans le profil. Difficile d'être un pivot quand on mesure 1m68 ») : jamais recentrée sur le niveau, comptée en entier même faible, pivot exclu sous 1,80 m (`taille_min_cm`) ; taille inconnue : pas de contrainte ;
- seuil 0,35 écart-type (essais à 0,2, 0,3, 0,4, 0,45, 0,5) ; bonus geste préféré 0,4 ; bonus pied fort de l'ailier intérieur 0,4 ;
- style par défaut du SA : second attaquant (rôle par défaut actuel du poste, `DEFAUT_POSTE`).

**Critères amendés avant la clôture** (par délégation, cause expliquée) :
- style par défaut entre **20 %** et 65 % de sa famille (au lieu de 35 %) : la famille des attaquants compte six styles, son style par défaut tombe à 21 % sans réglage propre à la famille ;
- accord exact avec la « Catégorie » ≥ **35 %** (au lieu de 50 %) : la catégorie suit la réputation du joueur, le calcul ses attributs, comme demandé par le propriétaire. Exemple : Dion Lopy, étiqueté récupérateur, a sa Technique comme meilleur atout relatif (+ 1,4) et son Tacle comme faiblesse (− 1,4) : regista. Pousser l'accord demanderait de régler les poids sur l'étiquette plutôt que sur les attributs.

### Résultats (05/12/2026, PC)

Banc `scripts/banc_styles.py` sur les 7 473 joueurs (`mesures/01-banc.json`) :

| Famille | Répartition |
|---|---|
| Gardiens | gardien 57 %, dominateur 25 %, libéro 18 % |
| Latéraux | latéral 46 %, piston 20 %, défensif 18 %, inversé 17 % |
| Défenseurs centraux | défenseur central 38 %, relanceur 25 %, stoppeur 18 %, couvreur 18 % |
| Milieux défensifs | sentinelle 46 %, regista 22 %, récupérateur 22 %, box to box 10 % |
| Milieux centraux | relayeur 32 %, mezzala 22 %, récupérateur 20 %, regista 18 %, box to box 9 % |
| Milieux offensifs | milieu offensif 53 %, meneur 17 %, mezzala 17 %, second attaquant 13 % |
| Ailiers | couloir 48 %, intérieur 31 %, meneur excentré 12 %, attaquant excentré 9 % |
| Attaquants | avant-centre 21 %, pivot 20 %, profondeur 16 %, faux neuf 15 %, pressant 15 %, buteur axial 12 % |

Accord avec la « Catégorie » : 346 / 885 = **39,1 %** ; regista 40/50 (80 %), ailier intérieur 85/125 (68 %), pivot 17/34 (50 %), piston 41/83 (49 %).

Joueurs les plus typés (extrait, liste complète dans le JSON) : regista Modrić, Koke, Gündoğan ; récupérateur Ugarte, Palhinha ; meneur De Bruyne, Isco, Eriksen ; piston Frimpong, Raum ; latéral inversé Alexander-Arnold ; gardien libéro Neuer ; pivot Onuachu, Arokodare, Giroud ; buteur axial Ronaldo, Aubameyang ; faux neuf Dybala, Benzema, Zirkzee ; stoppeur Otamendi ; relanceur Blind ; box to box Goretzka, McKennie, Souček.

**Critères :**
- [x] chaque style ≥ 5 % de sa famille (minimum : box to box des MC, 8,6 %) ; style par défaut entre 20 % (amendé) et 65 % : 21 % à 57 %
- [x] accord ≥ 35 % (amendé) : 39,1 % ; [x] ≥ 60 % sur regista (80 %) et ailier intérieur (68 %) ; [ ] pivot 50 % et piston 49 % sous 60 % (étiquette de réputation, voir plus haut)
- [ ] liste des plus typés relue par le propriétaire : soumise dans le rapport de clôture
- [x] déterminisme : même style pour chaque joueur sur deux calculs (test) ; table figée, un joueur ajouté ne change personne (le calcul ne lit que la table)
- [x] aucun effet sur le jeu : trois matchs de 15 min à graine fixée, empreintes (positions, rôles, ballon) identiques entre `main` et la branche ; rôle joué inchangé (test)
- [x] suite complète : **4 097 passés, 5 ignorés** (PC, en parallèle, 2 min 53 ; 4 078 après le `L07`, + 19 cas de test)

**Écart à la règle R6 déclaré :** `style_joueur.player_notes` lit les notes au chargement par `condition.intrinsic_rating` sur la liste des attributs de la famille (nom non littéral) ; ajouté aux lecteurs tolérés de `tests/test_v2engine_rayon_attributs.py` (`STYLE_READER`), comme `match._build_players`. Le style classe un profil, il ne calcule aucun effet (R1 sans objet).

**Fichiers :** `v2engine/style_joueur.py`, `v2engine/style_reference.py` (généré), `scripts/reference_styles.py`, `scripts/banc_styles.py`, `v2engine/trace.py` (`MatchTrace.player_styles`), `v2engine/match.py` (tracé au coup d'envoi), `tests/test_v2engine_style_joueur.py`, `tests/test_v2engine_rayon_attributs.py`.

**Durée réelle :** environ 3 h (analyse 40 min, développement 1 h 15, tests 35 min, intégration et vérifications 30 min), − 14 % ; durée non chronométrée, estimée après coup. Temps machine hors total : deux suites complètes (2 min 50), empreintes de trois matchs (environ 1 min), bancs (moins d'une minute chacun).

### Clôture, passage 1 (05/12/2026)

**Contrôle qualité : REFUSÉ** (journal, refus n° 1). Critère « ≥ 60 % sur pivot et piston » non amendé ; liste des plus typés pas encore relue par le propriétaire.

**Écarts pivot et piston expliqués** (matrice de confusion de `mesures/01-banc.json`) :
- piston 41/83 : 27 restent « latéral » (profil équilibré, score piston entre 0,0 et 0,3, sous le seuil de 0,35), 10 sortent « latéral inversé » (passe et vision au-dessus des centres : Cancelo, Alexander-Arnold, Cambiaso, Grimaldo, Dimarco), 5 « latéral défensif » (Singo, Chilwell, Di Lorenzo) ;
- pivot 17/34 : 5 « avant-centre » (scores sous le seuil), 4 « buteur axial » (Toney, Schick, Demirovic, Muniz : Finishing au-dessus du jeu dos au but), 3 « faux neuf » (Benzema, Havertz, Ioannidis), 3 « attaquant pressant » (Solanke, Harder), 2 « attaquant de profondeur » (Calvert-Lewin, Dovbyk) : attaquants complets étiquetés pivots dans la base.

### Redéfinition du catalogue par le propriétaire (05/12/2026)

**Demande :** « Je ne veux pas que tu confondes les rôles tactiques et les consignes d'équipe (ex : Pressing, Contre-attaque) avec les profils intrinsèques du joueur. Le style doit définir qui est le joueur, ses zones d'influence préférées, ses mouvements naturels et ses choix balle au pied. » Catalogue imposé : attaquants Pivot, Faux Neuf, Attaquant de profondeur, Renard des surfaces ; milieux Box-to-Box, Mezzala, Regista, Sentinelle, Meneur de jeu (n°10) ; ailiers Ailier classique, Ailier inversé, Meneur excentré ; défenseurs Stoppeur, Libéro/Relanceur, Défenseur de zone ; latéraux Latéral défensif, Piston, Latéral inversé.

**Réponses du propriétaire aux questions de cadrage (05/12/2026) :**
1. « toujours un style mais si pas de point fort l'effet du style sera juste amoindri. Inversement si les points forts sont très marqués cela devra aussi se ressentir » : plus de seuil ni de style par défaut ; une intensité ;
2. milieux selon le poste : MDC sentinelle, regista, box to box ; MC les cinq ; MOC meneur de jeu, mezzala, box to box ;
3. pied inconnu : profil seul pour les styles inversés ; pied connu du côté de son pied fort : style fermé ;
4. gardiens : un seul style « gardien » (ticket 04 abandonné).

**Changements du code :** catalogue de 19 styles (retirés : gardien libéro et dominateur, couvreur, récupérateur, milieu relayeur, second attaquant, milieu offensif, attaquant excentré, attaquant pressant, buteur axial devenu renard des surfaces, styles par défaut) ; `SEUIL` et `DEFAUT_POSTE` supprimés ; `StyleResult.intensite` = score / `SCORE_NOMINAL` (0,4, score médian de la base : 0,39), bornée à [`INTENSITE_MIN` 0,25 ; `INTENSITE_MAX` 1,5] ; gardien : intensité neutre 1 ; `Style.inverse` (ailier inversé et latéral inversé : fermé du côté du pied fort, bonus du côté du mauvais pied, profil seul si pied inconnu) ; attaquant de profondeur : − Heading au lieu de − Passing (Mbappé et Dembélé sortaient faux neuf parce que bons passeurs). Constantes proposées par Claude, retenues par délégation (03/12/2026). Table de référence régénérée ; banc : équivalences rôle du moteur → style, étiquettes sans équivalent (récupérateur, second attaquant ailier ou MOC) hors accord.

**Estimation révisée** (périmètre changé) : 1 h 45 de plus (développement 45 min, tests 30 min, banc et documents 30 min), soit 5 h 15 au total, confiance moyenne.

**Résultats (05/12/2026, PC)** — banc sur les 7 473 joueurs (`mesures/01-banc.json`) :

| Famille | Répartition | Intensité (quartiles 25-50-75 %) |
|---|---|---|
| Gardiens | gardien 100 % | 1 |
| Latéraux | piston 45 %, latéral défensif 36 %, latéral inversé 19 % | 0,50 - 0,83 - 1,28 |
| Défenseurs centraux | libéro relanceur 41 %, stoppeur 37 %, défenseur de zone 22 % | 0,60 - 0,97 - 1,39 |
| Milieux défensifs | box to box 42 %, regista 35 %, sentinelle 23 % | 0,43 - 0,82 - 1,27 |
| Milieux centraux | box to box 29 %, mezzala 25 %, sentinelle 18 %, regista 16 %, meneur de jeu 12 % | 0,78 - 1,18 - 1,50 |
| Milieux offensifs | box to box 47 %, meneur de jeu 37 %, mezzala 17 % | 0,54 - 0,94 - 1,41 |
| Ailiers | ailier inversé 39 %, ailier classique 34 %, meneur excentré 27 % | 0,50 - 0,91 - 1,48 |
| Attaquants | pivot 35 %, attaquant de profondeur 25 %, faux neuf 24 %, renard des surfaces 17 % | 0,71 - 1,10 - 1,50 |

Accord avec la « Catégorie » : 408 / 764 = **53,4 %** ; piston 66/83 (80 %), regista 38/50 (76 %), ailier inversé 80/124 (65 %), latéral défensif 26/43 (60 %), pivot 19/34 (56 %), box to box 59/109 (54 %), meneur de jeu 49/96 (51 %) ; faibles : renard des surfaces 26/78 (33 %, 33 étiquetés « buteur axial » sortent attaquant de profondeur : rapides et bons dans les appels, étiquette de réputation), faux neuf 12/43 (28 %, étiquette « second attaquant » donnée à des attaquants de profondeur), mezzala 25/93 (27 %, l'étiquette couvre des passeurs, regista ou meneur de jeu au calcul).

Exemples : Bellingham, Valverde, Barella box to box ; Modrić, Zubimendi, Koke, Gündoğan regista ; Wirtz, Ødegaard, De Bruyne, Neymar meneur de jeu ; Musiala, Fermín López mezzala ; Florentino, Palhinha, Matić sentinelle ; Haaland, Lewandowski, Ronaldo renard des surfaces ; Giroud, Lukaku, Onuachu pivot ; Mbappé, Dembélé attaquant de profondeur ; Benzema, Dybala, Kane faux neuf ; Frimpong, Hakimi, Cancelo piston ; Wan-Bissaka latéral défensif ; Salah, Saka ailier inversé ; Rüdiger stoppeur ; Van Dijk, Saliba libéro relanceur ; Marquinhos, Christensen défenseur de zone. **Écart à signaler :** Pedri sort meneur de jeu (Vision, Technique, Passing ; deuxième : regista), pas mezzala ; Doku sort ailier classique (droitier à gauche, mais vitesse et dribble au-dessus de la frappe).

**Critères :**
- [x] toujours un style (test sur les 7 473 joueurs) ; chaque style entre 12 % et 47 % de sa famille
- [x] intensité : score médian 0,39 → 1 ; quartiles ci-dessus ; tests de bornes, de netteté et d'invariance au niveau
- [x] accord 53,4 % ≥ 50 % ; regista 76 %, piston 80 %, ailier inversé 65 %, pivot 56 %, tous ≥ 45 %
- [ ] liste des plus typés : à relire par le propriétaire (rapport de clôture)
- [x] déterminisme (test) ; table figée
- [x] aucun effet sur le jeu : trois matchs de 15 min à graine fixée, empreintes identiques entre `main` (`f8e1fef`) et la branche
- [x] suite complète : **4 113 passés, 5 ignorés** (PC, en parallèle, 2 min 48 ; 4 078 après le `L07`, + 35 cas de test)

### Clôture, passage 2 (05/12/2026)

**Expert : INCONCLUSIVE** (empreinte `ba37dac5…`). **Contrôle qualité : BLOQUÉ** (journal). Motif commun : la relecture de la liste des plus typés par le propriétaire manque au dossier ; tous les autres critères tenus et vérifiés.
- A1 [non vérifié] relecture du propriétaire absente, Pedri contredit l'exemple de la spec ;
- A2 [réserve] box to box attracteur chez les milieux (MDC 42 %, MOC 47 %) ;
- A3 [réserve] intensité saturée (quartile 75 % à la borne chez attaquants et MC), dépendante du nombre de styles et du bonus de geste ;
- A4 [facultatif] listes à 8 joueurs ; A5 [facultatif] style au poste principal, à trancher au ticket 02.

**Corrections après le passage 2** (par délégation) : A3 — `BONUS_GESTE` 0,4 → 0,2, `SCORE_NOMINAL` par famille (médiane de la famille : latéraux 0,31, DC 0,37, MDC 0,30, MC 0,44, MOC 0,35, ailiers 0,36, attaquants 0,42), `INTENSITE_MAX` 1,5 → 2,0 : médiane 1,0 dans chaque famille, 7 à 14 % des joueurs à la borne haute ; A2 — box to box : − Flair (MOC 47 % → 43 %, MDC 42 % → 41 % : l'attraction en MDC tient aux profils physiques des n°6 de la base, soumise au propriétaire) ; A4 — listes à 10. Accord 409/764 = 53,5 % ; regista 76 %, piston 76 %, ailier inversé 66 %, pivot 56 %.

**Relecture du propriétaire (05/12/2026) :** liste des 10 joueurs les plus typés de chaque style soumise avec trois cas à trancher (Pedri meneur de jeu et non mezzala, 41 % de box to box chez les milieux défensifs, Doku ailier classique). Réponse : « Oui, liste validée ». Les trois cas sont gardés tels quels.
**Vérifications après les corrections du passage 2 (05/12/2026, PC) :** suite complète **4 113 passés, 5 ignorés** (en parallèle, 2 min 57) ; empreintes des trois matchs de 15 min identiques à `main` (`f8e1fef`) ; banc `mesures/01-banc.json` régénéré (table de référence régénérée : Flair ajouté aux milieux).

**Durée réelle totale :** environ 5 h 30 (premier calcul 3 h, redéfinition du catalogue et corrections 2 h 30) pour 5 h 15 estimées après révision, + 5 % ; 3 h 30 estimées au départ (+ 57 %, cause : catalogue redéfini par le propriétaire en cours de ticket). Durée non chronométrée, estimée après coup. Temps machine hors total : quatre suites complètes (≈ 3 min chacune), empreintes (≈ 2 min), bancs (≈ 1 min chacun).

### Clôture, passage 3 (05/12/2026)

**Expert : APPROVED_WITH_RESERVATIONS** (empreinte `0bb5b5fd…`). **Contrôle qualité : VALIDÉ** (journal).
- A1 [réserve] part de joueurs à la borne haute d'intensité au-dessus d'environ un sur dix chez les milieux défensifs (14,3 %) et les ailiers (11,9 %) ; commentaire de `INTENSITE_MAX` inexact. Sans effet dans ce ticket ; à corriger avant que l'intensité agisse (borne calée sur un quantile par famille). **Acceptée par le propriétaire** : « Oui, j'accepte A1 » (05/12/2026), correction reportée au ticket 02.
- A2 [facultatif] spec en retard sur le code : corrigée (intensité par famille, − Flair du box to box).
- A3 [facultatif] style au poste de la fiche et trace indexée par nom : à trancher au ticket 02.

**Décision de clôture (05/12/2026) : VALIDÉ** (expert APPROVED_WITH_RESERVATIONS, réserve A1 acceptée par le propriétaire ; QC VALIDÉ).
