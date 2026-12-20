# L23: Ballon disputé au sol et plafond d'engagement

**Lot** de la révision de la feuille de route (décision du propriétaire du 04/12/2026 (« GO » sur `docs/agents/revision-feuille-de-route.md`)). **Périmètre :** duel au ballon libre ; plafond d'engagement autour du ballon.

**Tickets fusionnés** (fichiers d'origine conservés, statut « fusionné dans `L23` ») :

- **`v2-realisme/11t`** (P1, 2 h 20 ; change le jeu, série avant/après à part) : Ballon disputé au sol : deux adversaires arrivent ensemble. Fichier : `.scratch/v2-realisme/issues/11t-ballon-dispute-au-sol.md`.
  - What to build : quand deux adversaires atteignent le ballon dans une fenêtre courte (valeur validée), un duel au ballon se résout entre eux : - **gain net** : un joueur contrôle (puis First Touch comme aujourd'hui) ; - **ballon contré entre les deux** : il repart selon la déviation au contact du 05d (ballon libre, second ballon) ; - **faute** : d'après la règle du tacle selon l'angle et la vitesse (11d), prudence de surface du 21c1. Les chances dépendent de l'**avance à l'arrivée**, de l'**élan** (vitesse vers le ballon) et de l'**équilibre** (joueur en contact perdu, 12c, ou en rotation, désavantagé), puis du rapport de force (Strength) et de l'engagement.
- **`v2-realisme/28b`** (P1, 2 h 05 ; change le jeu, série avant/après à part) : Plafond d'engagement autour du ballon. Fichier : `.scratch/v2-realisme/issues/28b-plafond-d-engagement-autour-du-ballon.md`.
  - What to build : Selon le diagnostic du 28a, limiter par équipe le nombre de joueurs qui s'engagent vers le ballon (chasseur, presseur, suiveurs, soutien) : au-delà du plafond validé, un joueur garde ou rejoint sa place de référence ou un espace libre (`off_ball.choose_space`), avec une durée minimale d'engagement pour éviter les allers-retours. Le choix de qui reste engagé suit le temps d'arrivée (comme le chasseur du `11l`).

**Test de légitimité au contrat, avant tout code (audit de la feuille de route du 18/12/2026, lot 3, DEC-144 ; `docs/AUTHORED_RULES.md`, section 2 ; DEC-113) :** le « plafond d'engagement » et la « durée minimale d'engagement » (`28b`), ainsi que la « fenêtre courte » du duel au ballon (`11t`), sont classés au contrat, chacun dans un des types du registre (`docs/REGISTRE_CONSTANTES.md`) :
- **loi** (`paramètre de loi`) : fonction continue des attributs, sans seuil, issue branchée sur les attributs (par exemple, qui reste engagé selon le temps d'arrivée et Teamwork) ;
- **constante physique sourcée** (`loi physique`) : borne du corps ou du jeu, avec sa source ;
- **constante de réglage** (rustine candidate) : nombre posé pour obtenir un résultat.
Une constante de réglage sans attribut ni repère réel : **le ticket est refusé** (DEC-113 ; `CLAUDE.md`, « Aucune rustine », même avec l'accord du propriétaire). Toute constante retenue est inscrite au registre `CON-01` (`docs/REGISTRE_CONSTANTES.md`) avec son type, sa justification et son test d'ablation, dans le même ticket.

**Changements de comportement du moteur :** 2. Chacun est codé, mesuré avant/après (série à part), puis figé avant le suivant : un dérapage reste attribuable (règle de la révision, leçon du `52b`). Mesures et validations du lot : sans série propre.

**Dette D-43 portée (décision du propriétaire du 20/12/2026, lancement du `L20a2` : « D-43 : L23 comme porteur accepté ; vérifier que son estimation et son périmètre couvrent la portée du tacle debout, sinon chiffrer l'ajout. D-43 reste « inconnu », jamais codé comme constante. ») :** le périmètre initial (duel au ballon libre, plafond d'engagement) ne couvrait pas la portée du tacle debout (`match.TACKLE_RADIUS_M`, 1,5 m, `match.py:113`, usages `:1074`, `:1085`, référence de `duel.py:311`). Ajout : chercher une source (longueur de jambe et fente) ou poser une loi (portée selon la taille et l'`Agility` du défenseur), test de légitimité de `docs/AUTHORED_RULES.md` au contrat ; tant qu'aucune n'est trouvée, la valeur reste « inconnu » au registre, jamais une constante produit. Estimation de l'ajout : 1 h 30 (repère 30 min, loi et tests 40 min, série et lecture 20 min) ; machine : une série avant/après. Le lot passe à 5 h 35 : découpage obligatoire au lancement (seuil de 4 h).

**Blocked by :** `L22` (dépendances des tickets fusionnés, ramenées aux lots).

**Bloque :** `L06`, `L26`, `L49`, `L54`, `L57`, `L80` (`L80` : règle du propriétaire du 22/11/2026 : tout ce qui change le jeu passe avant la calibration).

**Status:** découpé (20/12/2026) en `L23a` (portée du tacle debout, porteur de D-43), `L23b` (duel au ballon libre) et `L23c` (engagement autour du ballon et fin des mêlées), dans cet ordre, chacun avec une seule série avant/après ; décision du propriétaire du 20/12/2026 : « Oui au découpage en trois tickets, dans l'ordre L23a → L23b → L23c, chacun avec une seule série avant/après. » Conditions du propriétaire citées dans chaque fiche ; statut précédent : à faire

## Estimation

| Ticket | Estimation du ticket |
|---|---|
| `v2-realisme/11t` | 2 h 20 |
| `v2-realisme/28b` | 2 h 05 |
| Dette D-43, portée du tacle debout (ajout du 20/12/2026) | 1 h 30 |
| **Lot** (somme, moins 20 min par ticket fusionné) | **5 h 35** |

Confiance : moyenne. Lot au-delà de 4 h (seuil de `CLAUDE.md`) : découpage à examiner au lancement, et obligatoire si le diff de code moteur dépasse 400 lignes. Estimation à reprendre au lancement (analyse, développement, tests, intégration), selon la règle de `CLAUDE.md`.

## Acceptance criteria

- [ ] Critères d'acceptation de chaque ticket fusionné, repris et chiffrés au lancement (seuils posés avant le code)
- [ ] Une série avant/après par changement de comportement du moteur, sur la même machine
- [ ] Diff de code moteur du lot : 400 lignes au plus, sinon découpage annoncé au propriétaire
- [ ] Suite complète passée, compte comparé à l'attendu
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

### Visionnage du propriétaire (09/12/2026)

Constat : dans les mêlées de la surface, les joueurs se tassent autour du ballon et on ne voit plus qui l'a. Le plafond d'engagement de ce lot (`28b`) répond à la cause (trop de joueurs convergent). Ajouts au périmètre (proposition « L104 » du document d'analyse, fondue ici) :

- [ ] Mêlée (trois joueurs ou plus à moins de 2 m du ballon) : une issue dans un délai borné (passe, dégagement, ballon perdu ou gagné), mesurée sur 100 matchs (durée des mêlées par match, seuil posé au diagnostic)
- [ ] Les joueurs non engagés s'écartent ou couvrent au lieu de s'agglutiner
- [ ] À vérifier à l'écran : le porteur reste identifiable dans la mêlée (si le rendu cache le ballon, ticket d'écran à créer)
