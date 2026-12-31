# L27: Contrôle imparfait et contrôle orienté

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** contrôle continu (plus de tout ou rien) ; direction du contrôle orienté.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L27` ») :

- **`v2-realisme/26a`** (P1, 2 h ; change le jeu, série avant/après à part) : Contrôle imparfait continu, plus de tout ou rien. Fichier : `.scratch/v2-realisme/issues/26a-controle-imparfait-continu.md`.
  - What to build : l'issue du contrôle devient continue, sur le principe de l'écart gaussien du tir (`v2-collectif/35b`) : distance et direction du ballon après le contact tirées autour de l'intention (pied, ou direction orientée du 31b), avec une dispersion qui croît avec la difficulté (vitesse et angle d'arrivée du ballon, hauteur, type de réception, pression) et décroît avec First Touch (Technique pour les ballons difficiles, rayons de la carte). Le joueur va chercher le ballon là où il est (physique de course existante) ; s'il est trop loin ou qu'un adversaire est plus près, le ballon est libre. Le contrôle raté actuel devient la queue de la distribution, pas un cas à part.
- **`v2-realisme/36`** (P1, 2 h ; change le jeu, série avant/après à part) : Direction du contrôle orienté : vers l'espace, loin du presseur, vers la suite. Fichier : `.scratch/v2-realisme/issues/36-direction-du-controle-oriente.md`.
  - What to build : au contact, le receveur qui oriente son contrôle choisit la **direction de sa touche** parmi quelques candidates, dans la monnaie commune de la décision (`decision.py`, `v2-collectif/33`), sur ce qu'il perçoit (`08b`, `08c`) : - vers l'**espace libre** le plus proche (candidats du `25a` s'il est livré, sinon points libres de la conduite) ; - **à l'opposé du presseur** (celui qu'il a vu au scan ; un presseur non perçu dans son dos n'est pas évité, d'où la valeur du scan) ; - dans l'axe de la **passe suivante préparée** (plan de passe du `v2-collectif/14`) ou de sa **course** (lien `38`). La touche pousse le ballon d'une courte distance dans cette direction (ballon à distance du pied, `04e`), le corps suit (`_orient`, rotation bornée du `07a`), et la réception se joue vers cette direction au lieu du but. L'issue de la touche (distance, écart) reste celle du `26a`, centrée sur la […]

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Dette D-77 portée par ce lot** (`L194`, DEC-247, décision du propriétaire du 23/12/2026 : « Avec le L27 (Recommandé) ») : après un contrôle, l'adversaire est à 3 m ou moins du passeur dans 91,2 % des passes contre 36,8 % au réel, l'excès naît surtout pendant la garde (0,60) ; le porteur y contribue en moyenne plus que le défenseur, qui n'est pas hors de cause ; cause non prouvée. **Puissance à déclarer avant la première série** (réserve A1 de l'expert au `L194`) : cas réels disponibles comptés d'abord, effet attendu comparé à l'incertitude, intervalle sur la part du porteur. À reprendre au lancement : le contrôle **non orienté** est compris (le ticket `36` le laissait inchangé) ; première étape, une série avant tout code (part de l'excès née pendant la réception ; règle et critère d'arrêt : DEC-247, seuils à confirmer par le propriétaire) ; la nouvelle direction remplace la cible « but adverse » de `cerveau.decide`, sans couche de plus ; cumul de First Touch, du délai de réception et de la gêne à diagnostiquer (R1).

**Ajoutées à la porte 2 (24/12/2026, DEC-265) :** D-75 (interceptions presque toujours maîtrisées, après D-76) ; part attaquante de D-49 (coéquipiers du porteur collés au ballon), lue avec D-77.

**Blocked by :** `L17` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L28`, `L31`, `L77`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** à faire

**À la clôture (DEC-270, 24/12/2026 ; propriétaire : « Chercher le retard d'abord (Recommandé) »)** : D-86 (b), rejouer une seule fois l'essai à blanc du `L196` (`scripts/sonde_ligne_reelle.py jouer --part 0.63`, mêmes seuils, graines neuves), sur accord du propriétaire. Second échec : piste fermée. Avant de le rejouer : assertions à ajouter sur les lignes « règle et plafonds », « 10-25 m », « écart absolu » et « ligne plafonnée » de `compare` (contrôle qualité du `L196`). **Et D-87, avec cet essai (`L202`, 29/12/2026, DEC-330)** : revoir d'abord ses seuils par un contrôle d'atteignabilité (11 points d'attaquants en moins derrière la ligne et 0,64 m : la fréquence de toutes les situations ne vaut que 0,20 m de retard) ; lire les défenseurs trop avancés avec la hauteur de la ligne ; piste à éprouver : à 25-40 m, notre dernier homme est plus bas que le vrai avec un attaquant dans le dos (`scripts.sonde_raisons`, relevé réel à refaire par `reel`). **Lire d'abord la profondeur de nos attaquants derrière la ligne** : au `L198`, à situation égale et au-delà de 25 m, le vrai défenseur descend 1,95 m de **plus** que le nôtre [1,33 ; 2,67], donc ne pas partir sur « le faire moins descendre » (D-73). Lire aussi 40-70 m, où faire remonter les défenseurs sans raison peut rendre jusqu'à 0,91 m [0,87 ; 0,96] ; un essai y demande l'accord du propriétaire (DEC-330).

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/26a` | 2 h |
| `v2-realisme/36` | 2 h |
| **Lot** (somme, moins 20 min par ticket fusionné) | **3 h 40** |

Confiance : moyenne. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

- 24/12/2026, Claude : **avant tout usage de D-75 et D-77**, remesurer leur base sur le moteur courant ; leurs chiffres datent d'avant le `L195`, qui a changé la réception des passes au sol (réserve A1 de l'expert au `L54a`, propriétaire : « Accepter A1 (Recommandé) »).
- 26/12/2026, DEC-294 : ce lot porte aussi **D-76 par zone** (moins de 3 m du passeur, au-delà), après D-77 : un écart n'est confirmé que s'il va dans le même sens dans les deux lectures StatsBomb (« Ground » ; « Ground » et « Low »), intervalle à 95 % au-delà de 5 % du réel ; base du moteur du `L164d` : 9,27 %, dont 2,8 et 6,4 %. Et **le défaut restant de D-82** : un défenseur ne part couper une passe que s'il peut amener son corps sur la ligne, alors qu'il touche à 1 m ; admettre tous ceux à portée de jambe est refusé (`L199` : 24 % de passes coupées, presque toutes aux pieds du passeur) ; à relire sans code d'abord, interdits de DEC-292.

- 29/12/2026, `L205` (DEC-331) : ce lot porte aussi **D-132** (contrôle raté du gardien vers son propre but, puis départ arrêté : un but contre son camp tous les onze matchs), avec D-106, et **D-133** (joueur seul de la tête qui attend un ballon en train de sortir). Mesure à refaire avec `l205_libres.py`.
- 29/12/2026, `L190e` (DEC-345) : ce lot est découpé. `L27a`, tout de suite : direction pendant le contrôle (le joueur prolonge sa course ; la direction du ticket `36` vers l'espace libre est refusée, moins ressemblante au réel que sa course), puis `26a`, avec D-139. Le reste (touche poussée, axe de la passe préparée, D-77, D-135, D-137) vient après la première moitié du `L48`. Fait à noter, sans y toucher : un vrai joueur se déplace de 2,48 m pendant 1,0 s de contrôle, contre 1,81 m avec notre cible et notre allure de 40 %.
- 30/12/2026, `L27a` : direction du contrôle **close** (la course est juste au réel, mais ferait sortir plus de joueurs de l'aile tant que le receveur rentre pendant la passe, D-137) ; `26a` essayé sous une forme réduite (DEC-346), codé puis retiré, **pas de seconde forme**. Restent à ce lot : touche poussée, axe de la passe préparée, D-77, D-135, D-76, D-82, D-86, D-87, D-132, D-133, D-139 (sans seconde forme du contrôle un peu long), D-137 close au `L27b` (30/12/2026). Fait à noter pour D-82 : avec la règle retirée, les pressings récupérateurs montaient de 16 à 19 % (porte 1 : 20 %).
- 30/12/2026, `L48a` : deux dettes de plus à ce lot. D-143, partenaires qui montent deux fois trop après une passe vers l'avant (à prendre d'abord, diagnostic avant tout correctif) ; D-144, retours au passeur trois fois trop rares.
- 30/12/2026, `L206` et `L207` retirés (DEC-361), puis remis le 31/12/2026 (`L208`, DEC-364). Dettes à ce lot : D-146 (porteur trop serré), D-147. `L27b` non rejugé (DEC-362) ; `L27c` fait le 31/12/2026, aucun code (DEC-363) : D-143 précisée, D-151 nouvelle, à prendre d'abord.
