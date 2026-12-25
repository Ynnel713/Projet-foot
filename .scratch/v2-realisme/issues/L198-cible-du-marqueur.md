# L198: Cible du marqueur : suit-il l'attaquant derrière la ligne, ou reste-t-il aligné ?

**Status:** livré (25/12/2026), validé expert + QC

**Origine :** dette D-87 (DEC-272), avant la phase 3 par dérogation du propriétaire du 24/12/2026 (« Avant le gardien (Recommandé) »). Lancé le 25/12/2026 : « Go cible du marqueur ». Un échec ne bloque pas la phase 3.

**En quoi il consiste :** chez nous, celui qui marque se place toujours entre son attaquant et le but, même quand l'attaquant est déjà dans le dos de la défense. Il traîne donc derrière ses partenaires et remet des adversaires en jeu. On regarde ce que fait un vrai défenseur dans ce cas. Rien ne change dans le jeu pendant cette mesure.

**Mécanisme (code)** : tout attaquant à 25 m ou moins du but (`defense.DANGER_M`) reçoit le marqueur le plus proche, dont la cible est à 1-4 m de lui vers le but selon Marking (`defense._goal_side`, `marking_distance_m`). La ligne n'entre pas dans cette cible.

**Mesures de départ (`L54b2a`, `mesures/L54b2a-lecture.log`, 100 matchs, ballon à 25-40 m)** : retard du plus reculé sur la médiane 3,58 m contre 1,67 au réel, excès 1,91 m ; « marquer » en porte 1,18 m.

**Décision antérieure concernée** (propriétaire, 30/10/2026, `v2-collectif/07`) : « marquage côté but, sans tenir la ligne » dans les 25 derniers mètres. Le propriétaire accepte de la rouvrir entre la surface et 25 m, sur preuve et après essai (25/12/2026 : « Oui, sur preuve (Recommandé) »). Dans la surface, rien ne change.

## Règles figées avant toute lecture du réel (DEC-276)

Seuils sans repère réel, proposés par Fred ; le seuil d'essai est validé par le propriétaire (25/12/2026 : « Oui, 0,8 m (Recommandé) »).

**Instrument :** `scripts/sonde_marqueur.py`. Mêmes instants que le `L54b2a` (0,5 s, ballon tenu par un joueur de champ adverse, coups de pied arrêtés exclus, quatre défenseurs de métier au moins, tous vus). Moteur : 36 matchs de 90 min, graines 36 à 71 (le pilote a vu 0 à 17). Réel : 20 matchs SkillCorner ; Metrica (2 matchs, sans postes : quatre joueurs les plus reculés, même définition au moteur), sens seulement.

**Couple** : attaquant sans ballon, vu, à 10 m ou moins en profondeur de la médiane des défenseurs, et défenseur de métier le plus proche **en largeur seulement**, réciproque, à 5 m ou moins en largeur (3 et 7 m rapportés). La profondeur reste libre, sinon la courbe suivrait par construction.

**Ligne** : médiane des autres défenseurs de métier. x = profondeur de l'attaquant moins la ligne ; y = profondeur du marqueur moins la ligne. Zone qui décide : ballon à 25-40 m, x de - 8 à 0 m.

**Deux marquages au moteur** (relevé par le contrôle de sonde) : le rôle « marquer » vient du marquage côté but (attaquant à 25 m ou moins du but, `DANGER_M`) ou du pressing d'équipe (`defense.py:774`), où le suiveur se met côté **ballon**. Séparés par la distance de l'attaquant au centre du but, à vol d'oiseau comme au moteur (`defense.py:710`) ; à 25 m ou moins, il peut rester quelques suiveurs, quand l'attaquant n'a pas reçu de marqueur. **La question porte sur le marquage côté but : zone qui décide, attaquant à 25 m ou moins.** Plus loin : rapporté.

**Part de suivi p** (définition remplacée le 25/12/2026, avant la série et avant toute lecture du réel) : y moyen à situation égale, sur les mêmes cases ; p = (y réel - y « il tient ») / (y « il suit » - y « il tient »). 0 : il se tient comme nos joueurs à leur place ; 1 : comme nos marqueurs. **Contrôle de sélection** (Fred) : le marqueur étant le défenseur libre le plus proche, celui « à sa place » près d'un attaquant dans le dos est souvent resté haut (+ 0,7 m au pilote), ce qui pousse p vers « il suit » ; p est donc aussi lu avec « il tient » = 0 m, et les deux lectures doivent conclure pareil, sinon indécis. Rapporté en premier, car sans ce biais : écart réel - moteur de y sur tous les couples, en mètres, dans les cases remplies au réel et au moteur, avec sa propre couverture. La première définition (pente de la profondeur du défenseur selon celle de l'attaquant) avait une demi-largeur de 3,7 au pilote dans cette zone : inexploitable. Cases : x (2 m), distance de l'attaquant au but (16,5 m ou moins, 16,5-25, plus de 25), ballon gêné ou non (défenseur à 3 m ou moins) ; au moins 30 couples et 5 matchs dans **chacune** des trois lectures (réel, il suit, il tient). Si elles couvrent moins de 50 % des couples du moteur : indécis. Couverture des cases remplies au réel et au moteur rapportée à part. Poids du moteur pour décider, poids du réel rapportés ; conclusions contraires : propriétaire.

**Puissance.** Plafond, au pilote (18 matchs de 15 min) : demi-largeur 0,12 à 0,19 m, environ douze fois moins de jeu que la série. Part de suivi : à 25 m ou moins, presque tout attaquant a un marqueur ; le pilote n'a que 124 couples « à sa place », trop peu pour une case commune, donc pas de lecture ; environ 1 500 attendus sur la série. **Avant d'ouvrir le réel**, la lecture est jouée à blanc, 18 matchs du moteur contre les 18 autres (`lire --a-blanc`) : p attendu entre 0 et 1, écart de y dont l'intervalle contient 0. **Sinon, le réel n'est pas ouvert** et la sonde repasse au contrôle. Cet essai contrôle la justesse, pas la puissance : 18 matchs du moteur donnent environ 21 000 instants contre 4 317 au réel, la demi-largeur du réel sera plus grande. Si elle dépasse 0,25 au réel, p n'est pas interprété et seul l'écart de y en mètres est lu. p compare à nos joueurs, pas à la ligne : p = 0 ne veut pas dire « aligné », et notre moteur, qui mélange les deux rôles, a lui-même un p proche du seuil ; y réel en mètres rapporté à côté.

**Le retard est un indicateur indirect.** Ce qui se voit est l'attaquant remis en jeu : rapporté pour chaque cas, part des instants où un attaquant en jeu passerait hors-jeu. Au pilote : 18,0 % pour (a), 18,6 % pour (b), 18,1 % pour tous les marqueurs, donc rien de plus en reculant ceux qui sont devant la ligne.

1. **Étape 0, moteur seul, avant d'ouvrir le réel : plafond du gain** (amendé le 25/12/2026 après un pilote du moteur, graines 0 à 17, 15 min par match, `mesures/L198-pilote.log` ; réel non lu ; seuil de 0,80 m inchangé). Retard recalculé à positions inchangées dans les trois cas qu'une loi peut produire : (a) marqueurs mis au niveau de la ligne quand l'attaquant qu'ils marquent est derrière elle ; (b) marqueurs derrière la ligne ramenés à son niveau ; (c) marqueurs dont la cible est plus basse que leur place, visant leur place. **Le plus grand des trois compte.**
   - Fermer se lit sur tous les marqueurs, suiveurs du pressing compris (majorant) : si aucune des trois bornes hautes n'atteint 0,80 m, aucun essai, point 1 bis.
   - Ouvrir se lit sur les marqueurs côté but seuls : moyenne à 0,80 m ou plus, points 2 à 6 (lectures 3 à 5 à coder et à faire contrôler avant d'ouvrir le réel).
   - Entre les deux : propriétaire, avant d'ouvrir le réel.
   - Rapportés sans décider : tous les marqueurs alignés ; tous visant leur place.
   - Raison de l'amendement : la première règle retenait aussi « tous les marqueurs alignés » (0,88 m [0,73 ; 1,02] au pilote, au-dessus du seuil). Elle comptait les marqueurs placés devant la ligne : les reculer abaisse la médiane sans déplacer le plus reculé, donc l'attaquant reste en jeu. Pilote : (a) 0,51 m, (b) 0,49, (c) 0,35, tous visant leur place - 0,08. L'amendement va dans le sens de la fermeture et a été fait après lecture du pilote ; annoncé au propriétaire dans la conversation du 25/12/2026, avant la série, sans réponse demandée (le seuil qu'il a validé ne change pas).

   **1 bis. Sans essai, le réel est lu une seule fois**, si l'étalonnage du point 2 sépare : p avec sa demi-largeur (au-dessus de 0,25, p n'est pas interprété), p par situation (exploratoire), y selon x, part des couples dont l'attaquant est derrière la ligne. Ni point 4, ni point 5. Cette lecture ne rouvre aucun essai ; elle choisit le porteur de D-87 :
   - borne basse de p au-dessus de 0,7 : le vrai défenseur suit aussi ; D-87 rattachée à D-86 (b) (`L27`) ;
   - borne haute de p sous 0,7 : le vrai défenseur tient davantage ; écart réel, gain insuffisant seul ; porteur nommé à la porte 3, avec les parts « se replacer » et « couvrir » ;
   - sinon : porte 3, sans porteur nommé.
2. **Étalonnage au moteur** : y des couples dont le défenseur marque cet attaquant (il suit) et de ceux dont le défenseur rejoint seulement sa place (il tient, biais compris). Écart dont l'intervalle contient 0 : l'instrument ne sépare pas, le réel n'est pas lu.
3. **Lecture du réel, si un essai est possible.** Demi-largeur de p regardée d'abord, sans la moyenne : au-dessus de 0,25, ambigu.
   - **Positif** : borne haute de p sous 0,7 ; **et** p varie d'au moins 0,3 (intervalle excluant 0) entre deux états d'une seule situation (distance de l'attaquant au but ; ballon gêné ou libre ; attaquant lancé vers le but à 2 m/s ou plus, ou non), choisie sur 10 matchs réels et vérifiée sur les 10 autres (même sens, erreur moyenne sur y de 0,5 m au plus) ; **et** réponse dans le temps de même sens ; Metrica non contraire. Suite : point 4.
   - **Négatif** : borne basse de p au-dessus de 0,7. Le vrai défenseur suit aussi. Aucun code ; D-87 rattachée à la hauteur de la ligne (D-86 (b), `L27`), relue à la porte 3.
   - **Ambigu** : tout le reste, y compris « il tient partout pareil » (borner le marqueur à la ligne est interdit, DEC-272). Dette à la porte 3, sans autre instrument.
4. **Gain avec le comportement réel** : chaque marqueur décalé de (moyenne réelle - moyenne moteur) dans sa case, dispersion gardée. **Essai seulement si le gain moyen atteint 0,80 m et sa borne basse 0,64 m**, et sur accord du propriétaire. Partage de l'excès entre comportement et fréquence des situations : rapporté.
5. **Réponse dans le temps** (confirme le sens, ne fixe aucune valeur) : l'attaquant passe de x ≥ 0 à x ≤ - 1 m en 1 s, par sa course (1,5 m au moins, plus que la ligne), défenseur aligné au départ (|y| ≤ 1 m), même possession, ballon non reçu par lui ; recul du défenseur moins celui du défenseur le plus éloigné en largeur, rapporté à celui de l'attaquant, 2 s après. Moins de 30 cas ou 5 matchs : pas de lecture.
6. **Essai à blanc, s'il a lieu** : 36 matchs appariés, graines jamais jouées, une seule valeur. Retenu si le retard baisse d'au moins 0,64 m (borne basse) **et** si les passes avec un attaquant gardé en jeu par le plus reculé seul baissent (intervalle excluant 0 ; 26,7 % contre 17,3 au réel, `mesures/L54b1-rapport.log`). Gardes : attaquants lâchés (D-73, attaquant seul), réceptions à 25 m ou moins sans défenseur côté but, face-à-face, buts, tirs et demi-tours sans hausse au-delà de la bande de DEC-155 ; hors-jeu entre 3 et 5 par match ; ligne remontée de 0,5 m au plus ; Marking 99 contre 11 : au moins 1 m d'écart au marqué. Un critère ou une garde manqué : aucun code, pas de seconde valeur. Avant tout code gardé : série de 100 matchs et fidélité entre 60 et 85.

**Forme de la loi, si le réel en donne une** : profondeur visée = w × (point côté but de l'attaquant, à la distance de Marking) + (1 - w) × (profondeur de sa place dans la ligne) ; largeur : celle de l'attaquant ; w continu, tiré du réel, selon une seule situation. Marking garde son seul effet (la distance à l'homme) ; Positioning n'entre pas dans w (double comptage).

**Interdits** : marqueur borné à la ligne, marge, zone, position forcée, réglage par poste.

**Limites connues** : à positions inchangées, on ne voit pas l'attaquant qui se recale sur le marqueur, ni la ligne qui suit l'attaquant ; le suivi réel ne donne aucune note de joueur.

**Classification :** systémique ; livré en mesure seule tant qu'aucun essai n'est retenu. **Critère d'arrêt :** instrument qui ne sépare pas, plafond ou gain sous le seuil, issue négative ou ambiguë, critère ou garde manqué : aucun code, dette à la porte 3 (`L106`). Troisième ticket sans code sur D-87 (`L54b1`, `L54b2a`, `L198`) : pas de quatrième (DEC-256).

**Blocked by :** `L197`. **Bloque :** `L54c`, phase 3.

## Estimation

Analyse 30 min, sonde et tests 50 min, lecture 25 min, documentation et clôture 45 min, total **2 h 30**, confiance moyenne ; hypothèse : lecteurs du `L54b2a` réutilisés, essai non compris (+ 1 h s'il a lieu). Machine : 36 matchs environ 8 min, réel environ 1 min, suite 6 min 30.

## Résultat (25/12/2026, PC)

36 matchs de 90 min, graines 36 à 71 (`mesures/L198-plafond.log`) ; 20 matchs SkillCorner (`mesures/L198-lecture-reel.log`), lus une seule fois, après le plafond et l'essai à blanc.

**1. Aucun essai possible.** Ballon à 25-40 m, retard 3,54 m [3,40 ; 3,72]. Gain à positions inchangées, tous les marqueurs : (a) 0,56 m [0,50 ; 0,62], (b) 0,54 [0,47 ; 0,60], (c) 0,38 [0,31 ; 0,48], pour 0,80 exigés. Marqueurs côté but seuls : 0,53, 0,53 et 0,39. Tous les marqueurs alignés : 0,85 m [0,78 ; 0,91], sans attaquant de plus mis hors-jeu (16,1 % des instants contre 16,2 % pour (a)). **La première règle, écartée après le pilote, aurait donc ouvert la voie de l'essai ; la décision n'en dépend pas** : le surplus vient des suiveurs du pressing, et les marqueurs côté but tous alignés ne donnent que 0,57 m [0,51 ; 0,63], sous 0,80 même avec cette première règle ; la lecture du réel, ambiguë, aurait de toute façon exclu un essai (point 3). Le plus reculé rejoint sa place dans 41 % des instants, marque dans 30 %, couvre dans 15 % : corriger le marqueur seul ne peut pas suffire.

**2. L'instrument sépare** : y - 4,49 m quand il marque, + 1,70 m quand il rejoint sa place, écart 6,19 m [4,85 ; 7,57]. À blanc (`mesures/L198-lecture-a-blanc.log`) : écart moteur - moteur - 0,05 m [- 0,38 ; 0,30], p 0,80 [0,71 ; 0,85] : conditions remplies.

**3. Réel : indécis.** Les cases communes ne couvrent que 40 % des couples du moteur (50 % exigés). Au poids du réel (78 % couverts), p vaut 0,84 [0,76 ; 0,89], et 0,63 [0,52 ; 0,73] avec « il tient » à 0 m : les deux lectures ne concluent pas pareil. **Limite de l'instrument** : à blanc, le moteur comparé à lui-même est indécis aussi (0,80 et 0,70) ; un réel identique à nous n'aurait pas pu sortir « il suit ».

**Exploratoire, sans décider :**

| À situation égale | Écart réel - moteur de la profondeur du défenseur | Couverture |
|---|---|---|
| attaquant à 25 m ou moins du but | - 0,11 m [- 0,62 ; 0,36] | 42 % |
| le même, au poids du réel | - 0,10 m [- 0,50 ; 0,27] | 93 % |
| 16,5 à 25 m | - 0,23 m [- 0,76 ; 0,26] | 49 % |
| 16,5 m ou moins | + 1,02 m [0,28 ; 1,66] (le vrai est plus haut) | 17 % |
| plus de 25 m | - 1,95 m [- 2,67 ; - 1,33] (le vrai descend plus) | 79 % |

- L'attaquant proche de la ligne est **derrière elle dans 46,8 % des cas [45,2 ; 48,6] contre 25,3 % au réel [23,0 ; 27,4]**.
- À 25 m ou moins, aucun écart établi entre vrais défenseurs et nôtres. Au-delà, les vrais descendent davantage avec l'attaquant.
- Place du défenseur selon celle de l'attaquant, sans égaliser les situations : attaquant 4 à 6 m derrière la ligne, vrai défenseur - 5,1 m contre - 2,8 chez nous ; 2 à 4 m derrière, - 2,8 contre - 1,6. Composition différente : l'attaquant est à 25 m ou moins du but dans 63 % des couples réels contre environ un tiers des nôtres. Même sens que la lecture au-delà de 25 m ; aucun appui à « le vrai défenseur tient davantage ».
- Metrica non lue : prévue seulement pour le point 3, qui ne s'ouvre qu'avec un essai possible.
- **Cause du retard non nommée.** La fréquence des attaquants dans le dos est un candidat, pas une preuve : aucun partage de l'excès n'a été calculé, l'attaquant se cale aussi sur notre défenseur le plus bas, et une ligne 0,71 m plus basse n'avait pas réduit le retard (`L54b2a`).

**4. Conclusion** : aucun code. Le choix du 30/10/2026 (marquage côté but) est inchangé. D-87 reste en dette. Propriétaire, 25/12/2026 : « Oui, remesurer plus tard (Recommandé) ». Relue à la porte 3 (`L106`) sans bloquer, avec la même sonde ; tranchée en phase 4 avec la hauteur de la ligne (D-86 (b), `L27`), jugée à la porte 4 (`L144`).

**Contrôles** : empreintes et sommes des 36 matchs égales à la série du `L54b2a` (`mesures/L198-controle.log`). Seul le compteur « cumul, couvreur » du partage diffère, sur 10 matchs (quatre avec un écart de valeur, six où s'ajoute une clé nulle) : la nouvelle sonde l'alimente aussi aux instants que l'ancienne écarte (moins de quatre défenseurs de métier) ; aucune lecture du ticket ne l'utilise. Les relevés de positions (environ 130 Mo) ne sont pas archivés : ils se rejouent avec les commandes de la sonde.

## Acceptance criteria

- [x] Étape 0 lue et écrite avant toute lecture du réel
- [x] Étalonnage lu ; règle 1 bis appliquée (aucun essai possible, l'instrument sépare)
- [x] Issue écrite dans `docs/DETTES.md` (D-87), DEC-276 au registre
- [x] Retard retrouvé sur les mêmes graines, empreintes égales à celles du `L54b2a`
- [x] Déterminisme (test : deux exécutions égales), suite complète : 5 040 passés, 5 ignorés (PC, `-n 18`, 6 min 14) ; 38 tests de la sonde ; 14 défauts injectés, 13 détectés, le quatorzième équivalent (ligne simplifiée ensuite)
- [x] Durée réelle : environ 1 h 15, revue comprise, pour 2 h 30 estimées (- 50 %) : ni essai, ni lectures 3 à 5 ; lecteurs du `L54b2a` réutilisés ; temps lu sur l'horloge, machine comprise

## Décisions de Fred

- DEC-276 (niveau 3) : contrat de mesure et règle de décision ; plafond amendé après le pilote ; part de suivi lue sur la place moyenne ; seconde lecture de contrôle.
- Conclusion (niveau 3, validée par le propriétaire) : aucun essai, cause non nommée, D-87 relue à la porte 3 puis au `L27`.

## Comments

**25/12/2026, passage 1 de `/valider-ticket-simulafoot`** : expert `APPROVED_WITH_RESERVATIONS`, quatre réserves de rédaction, aucune de fond, corrigées : (A1) « au plus » sans « à positions inchangées », et première règle non signalée comme ouvrant l'essai ; (A2) nombre de matchs du contrôle ; (A3) source de 26,7 et 17,3 % ; (A4) profil y selon x et Metrica absents du résultat. À surveiller à la porte 3 et au `L27` : lire d'abord l'écart réel - moteur en mètres ; seuils de D-87 à valider avec un calcul de puissance.

**25/12/2026, contrôle de sonde (`simulafoot-test-advisor`), trois passages avant la série** : (1) À CORRIGER, six points (deux marquages mêlés, puissance absente, indicateur trompeur, couverture, DEC non inscrite, bornes hautes) ; (2) À CORRIGER, distance au but lue en profondeur seule ; (3) SÉRIE POSSIBLE, trois précisions sur la lecture, faites avant l'essai à blanc.

**25/12/2026, passage 2** : expert `APPROVED`, aucune anomalie ; contrôle qualité `VALIDÉ` ; clôture VALIDÉ. **Tests à ajouter avant de rejouer la sonde (porte 3, `L27`)**, non bloquants ici : garde du réel refusée par une seule des deux conditions, et chemin qui l'autorise ; changement de séquence dans `MarkerReader` ; poids du réel ; `real_report` et `profile` ; plafond à 0,80 m exactement ; attaquant marqué présent dans l'image sur un match joué.
