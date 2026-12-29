# L45: Espaces candidats et soutien en angle

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** espaces lus dans le jeu ; offrir une ligne de passe.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L45` ») :

- **`v2-realisme/25a`** (P1, 2 h ; change le jeu, série avant/après à part) : Espaces candidats lus dans le jeu, pas autour de la place. Fichier : `.scratch/v2-realisme/issues/25a-espaces-candidats-lus-dans-le-jeu.md`.
  - What to build : les points candidats sont produits par la lecture du jeu, en plus de la grille actuelle : (1) points sur les lignes de passe ouvertes depuis le porteur (angles où aucun adversaire perçu ne coupe la ligne, 08b) ; (2) points entre les lignes adverses (derrière les milieux, devant les défenseurs perçus) ; (3) points dans le dos du marqueur. Chaque point est noté comme aujourd'hui (passe trouvable, espacement de 8 m) plus la distance à la place de référence (ancre de structure : Teamwork règle combien il accepte de s'en éloigner, rayon existant de `Bloc.replacement`). Off the Ball garde son rayon (jusqu'où il cherche, justesse du choix). Positions des adversaires : celles que le joueur perçoit (08b), pas les vraies.
- **`v2-realisme/25c`** (P1, 2 h 10 ; change le jeu, série avant/après à part) : Soutien en angle : offrir une ligne de passe, pas courir au ballon. Fichier : `.scratch/v2-realisme/issues/25c-soutien-en-angle.md`.
  - What to build : une sélection « vers le porteur » dans `_runs_or_holds`, à côté de la sélection des appelants du 02g : quand le porteur est pressé (presseur à moins de `PRESSED_M`) ou a moins de solutions que le seuil validé, au plus un coéquipier (plafond validé, séparé de `CALLER_CAP`) prend le rôle de soutien. Il est choisi parmi les plus proches non appelants, et vise un point à distance de passe courte (bornes validées) sur une ligne ouverte (candidats du 25a), de préférence en diagonale pour former un triangle avec un autre coéquipier proche. Si la ligne se ferme, il se décale (nouvelle recherche, délai d'Off the Ball). Ce mécanisme de sélection est le seul « vers le porteur » : le décrochage du 25d l'étend, il n'en crée pas un second (sinon deux rôles concurrents convergent sur le porteur et recréent le regroupement). La branche `SOUTIEN` morte est réutilisée pour ce rôle ou retirée, avec les […]

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Blocked by :** `L04` (dépendances des tickets fusionnés, ramenées aux lots) ; `L108a`, `L108b` (décision du propriétaire du 09/12/2026 : la vitesse d'exécution des appels passe avant la décision de les faire).

**Bloque :** `L46`, `L47`, `L48`, `L49`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** clos sans code (29/12/2026, DEC-332, décision du propriétaire : « A »). Le diagnostic `L45a` ne justifie ni `25a` ni `25c` tels qu'écrits.

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/25a` | 2 h |
| `v2-realisme/25c` | 2 h 10 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 50** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

**29/12/2026, fermeture (propriétaire : « A », en réponse à la question posée à la clôture du `L45a`).** `25a` et `25c` sont retirés tels qu'écrits ; aucun critère ci-dessus n'est donc joué. Ce qui reste à traiter garde une place :

| Sujet | Où il va |
|---|---|
| Off the Ball sans effet visible (D-131) | `L190` ; sinon porte 4 (`L144`) |
| Coéquipiers trop près du porteur (D-135 ; remarque du 08/12/2026) | `L27`, avec D-77 et D-49 |
| Appels trop courts et trop lents (D-136 ; remarque du 08/12/2026) | `L47`, charge de course remesurée avant tout code |
| Décalage quand l'axe est fermé (visionnage du 09/12/2026) | `L190`, avec sa scène |
| Corps ouvert avant la passe (24/11/2026, ajouté au `25c`) | `L24` |
| Charge de course et hauteur du bloc en fin de match (09/12/2026) | déjà portés par `L46` et `L47` ; ligne à remesurer après `L47` |

`L46`, `L47` et `L48` partent de la grille d'espaces actuelle ; ils n'attendent plus ce lot.


### Remarque du propriétaire au visionnage (08/12/2026), lot jugé urgent

« Donner aux joueurs hors du ballon des appels tranchants (profondeur, démarquage dans le dos du bloc, soutien en retrait) plutôt que de rester statiques ou de converger vers le ballon. » Couvert par ce lot (soutien en angle, espaces entre les lignes et dans le dos du marqueur), puis `L46` (décrochage), `L47` (fixer un défenseur, contre-appel), `L48` (dédoublement, une-deux) ; l'appel en profondeur existe déjà (`L40a`, `L40b`). Ordre proposé : ce lot en tête de la file du jeu sans ballon. Mesure ajoutée au lancement : part du temps où les joueurs de champ hors du ballon sont quasi immobiles (moins de 1 m/s) en phase d'attaque, et distance moyenne au porteur des joueurs de la ligne du ballon (convergence), avant et après.

### Visionnage du propriétaire (09/12/2026)

Le soutien doit aussi offrir le **décalage** quand l'axe est fermé (lien `L99`) : un soutien qui ne propose qu'une réception dans l'axe ne règle pas les passes jouées à travers le bloc.

- [ ] Scène : axe fermé par trois adversaires, le soutien le plus proche se place sur une ligne de passe latérale libre

**09/12/2026, critère repris du `L108b` (réserve A1 acceptée par le propriétaire) :** charge de course des attaquants (AD, AG, BU, MOC) au-dessus de 14,4 km/h, sonde de 12 matchs `mesures/L08a-sonde-charge.py` : au plus 1,6 fois le repère de Bradley 2009 (attaquants 2 341 m, excentrés 3 138 m, milieux centraux 2 825 m pour le MOC), contre 1,9 à 2,6 fois au `L108b` ; distance totale vers 10 à 12 km (14,4 à 15 km au `L108b`).

**09/12/2026, suivi repris du `L08a` (réserve A1 acceptée par le propriétaire) :** remesurer la hauteur du bloc sans ballon par tranche (sonde `mesures/L08a-sonde-ligne.py`) après `L45`-`L47` : la ligne monte aujourd'hui de 0,73 m en 75-90 parce que les attaquants (vitesse atteignable 0,893) se fatiguent plus que les défenseurs (0,978) ; attendu après correction de la charge : écart nul ou négatif.
