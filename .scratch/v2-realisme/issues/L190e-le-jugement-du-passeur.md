# L190e: Le jugement du passeur

**Status:** livré (30/12/2026), validé expert + QC ; clos sans code moteur (DEC-345) : écart dû au placement, largeur et direction du contrôle refusées avant le code ; phase 4 (attaque, collectif) ; premier lot du chantier « circuits de jeu » (DEC-340, propriétaire, 29/12/2026 : « A »), suite du `L190`

**Origine :** cinq tickets de suite sans code gardé (`L45a`, `L190a` à `L190d`). Lecture simple du 29/12/2026 (`mesures/L190-portrait-passes.log`, sans intervalle) : passes reçues dans l'axe 43 % contre 24 % au réel, sur les ailes 17 contre 43 % ; passes au sol qui reculent de 10 m ou plus 24 contre 11 %.

**Ce que fait le moteur aujourd'hui** (`v2engine/decision.py`, `_pass_option`) : le passeur note la place du receveur, l'espace tout droit devant lui et seulement s'il est devant le ballon, puis une seule suite, une passe au sol ; jamais un centre.

**Ce que verra le spectateur** (étape 2, si elle a lieu) : des latéraux et des ailiers libres servis plus souvent quand ils peuvent en faire quelque chose. L'étape 1 ne change rien à l'écran.

**What to build :**
1. Étape 1, une seule fois : l'écart sur les ailes vient-il de l'offre ou du choix ? Le relevé devient la boussole de tous les lots de passes.
2. Étape 2, la règle : contrat du `L190`, « Suite », inchangé. Règle et valeurs présentées au propriétaire **avant** tout code.

**Dettes portées :** D-59 (lue à l'étape 1, définition ci-dessous) et D-140, non remesurée ; toutes deux passent au lot « règle du passeur » (`L190`), à la clôture (DEC-345).

**Classification :** étape 1, mesure seule ; étape 2, systémique (la valeur d'une passe se lit pour toutes les passes). **Critère d'arrêt :** étape 1, table de verdict ci-dessous, aucune seconde mesure ; étape 2, celui du `L190` (« Suite ») : un point manqué, pas de code ou retrait, pas de second essai, lot suivant.

**Blocked by :** aucun. **Bloque :** la suite du chantier (DEC-340).

## Contrat de l'étape 1 (29/12/2026, avant toute lecture ; Fred, niveau 2, DEC-341)

**Hypothèses.** H1, le choix : nos ailiers et latéraux sont là, le passeur ne les sert pas. H2, l'offre : trop peu de partenaires se tiennent sur les ailes.

**Population** (celle du `L190d`). Passes au pied, au sol, dans le jeu courant, vers un joueur de champ, reçues ou non ; candidats : les coéquipiers de champ du passeur. Réel : 20 matchs SkillCorner. Moteur : 36 matchs, graines neuves 12416 à 12451, GitHub. Aile : au-delà du bord de la surface (20,16 m de l'axe, `v2engine/couloirs.py`), place du receveur **au départ** de la passe.

**Écart E** = part des passes vers les ailes, réel − moteur, sur cette population. Les 17 et 43 % connus viennent d'une autre (StatsBomb, passes hautes comprises, place à la réception) : ils ne s'appliquent pas ici.

**Modèle, un par côté** (logit conditionnel : quel coéquipier parmi les candidats). Contrôles du `L190d` (longueur, direction, tiers, adversaire du trajet), adversaire du candidat au départ, et goût pour les demi-espaces et les ailes selon la place du passeur (9 cases : 3 tiers x axe, demi-espaces, ailes), plus le côté opposé.

**Partage exact de E en trois**, situations de l'un jugées avec les coefficients de l'autre, à parts égales des deux ordres :
- **place du passeur** : il est lui-même plus ou moins souvent sur l'aile, en partie parce qu'on l'a servi avant ;
- **offre** : à passeur de même place, qui se trouve où, et avec quel espace ;
- **choix** : à situations égales, qui est servi. C'est un reste : il contient aussi le goût des passes longues ou en retrait ; la part du seul goût du couloir est donnée à part.

**Lecture A**, plus stricte : la place du passeur n'est pas isolée, elle tombe surtout dans l'offre.

**Vote** : tous les coéquipiers, vus ou non par la caméra ; images du départ à 0, − 2 et + 2 au réel. Intervalles à 95 % par matchs (500 tirages indépendants des deux côtés, modèles réajustés).

| Dans les trois cas | Verdict |
|---|---|
| Validité manquée | Mesure illisible : arrêt, propriétaire |
| E pas entièrement au-dessus de 0 dans un des cas | Pas d'écart établi ici : arrêt, propriétaire |
| Offre − choix entièrement au-dessus de 0 | **Placement** : le premier code porte sur le placement ; propriétaire |
| Choix − offre entièrement au-dessus de 0 **et**, en lecture A, choix d'au moins la moitié de E | **Choix** : préparer la règle, la présenter avant le code |
| Tout le reste | **Ambigu** : propriétaire, les deux lectures côte à côte |

Si le partage dit « choix » et la lecture A non : Fred recommande d'avance de suivre le partage ; le propriétaire tranche.

**Validité, lue avant le partage.**
- Chiffres connus : moteur, avance de liberté + 0,46 ± 0,11 m et adversaire au départ 7,8 m à 10 % près ; réel, même relevé qu'au `L190d` (11 609 passes ; 90,1 % reçues ; 11,4 % reculent de 10 m ou plus ; 19,3 % avancent).
- Modèle : part vers l'aile prédite selon le nombre de coéquipiers sur les ailes (0, 1, 2, 3 et plus), match laissé de côté : 3 points d'écart au plus en moyenne (convention de lecture, sans repère réel) ; part prédite par place du passeur : 0,1 point au plus.

**Sans vote** : images − 5 et + 5 ; joueurs vus seulement ; candidats à 25 m ou moins des deux côtés ; passes hautes ajoutées, sans les centres ; couloir au point de rencontre prévu ; réel sans les suites d'arrêt ; même partage pour l'axe ; nombre de coéquipiers sur les ailes pendant toute la possession, et non aux seules passes. Une lecture sans vote qui inverse le signe de choix − offre est dite au propriétaire en tête du rapport ; elle ne change pas le verdict.

**D-59, définition figée** (celle du `L190a`), sans vote : passes de la population, reçues dans l'axe devant la surface (16,5 à 30 m de la ligne, tiers central) ; receveur vu au départ et à la réception (l'adversaire aussi dans la première version ; corrigé par l'amendement) ; part des receveurs dont l'adversaire de champ le plus proche est à plus de 5 m, à la réception puis au départ. Choisie en connaissant 15 contre 24 %, sur les mêmes 20 vrais matchs : ce n'est pas une confirmation indépendante. Les 54,2 % du `L54b1` ne servent plus de référence.

**Issues** (DEC-108) : table ci-dessus. Aucune part ne règle le moteur ; grille de danger inchangée ; aucun bonus de côté.

**Limites déclarées** : environ 12 % des receveurs réels sont hors caméra, leur place est estimée ; on ne voit que les moments où une passe part ; un seul championnat réel, d'une autre saison ; association, pas preuve de cause.

**Amendement (29/12/2026, avant toute lecture d'une part par couloir ; contrôleur de sonde : `À CORRIGER`, quatre défauts, tous corrigés).**
- **« Placement » demande aussi une offre au-dessus de 0**, intervalle entier, dans les trois cas ; sinon ambigu. Sans cela, un écart fait par la seule place du passeur sortait « placement ». « Au moins la moitié de E » se lit au point.
- **La validité arrête la lecture** : un seul chiffre connu manqué et le programme n'affiche ni portrait ni partage. Le contrôle « par place du passeur » est presque nul par construction : il prouve que le calcul a convergé, rien de plus. Le vrai contrôle est celui du nombre de coéquipiers sur les ailes.
- **D-59** : seul le receveur doit être vu, comme au `L190a` ; ses 221 passes réelles sont retrouvées et font partie des chiffres connus. Le contrôleur a affiché par erreur la part réelle de D-59 sur 205 passes ; elle ne vote pas.
- **Puissance** (passes fabriquées, 36 x 300 et 20 x 510, goût et places différents d'un match à l'autre ; l'ampleur 0,2 ou 0,4 est une hypothèse). Écarts E de 4 à 9 points. Demi-intervalle de choix − offre : environ 2 points à 0,2, 3 à 4 points à 0,4 ; plus petite différence détectée 8 fois sur 10 : environ 3 et 5 points. Verdict juste 12 fois sur 12 à 0,2 ; 8 sur 12 à 0,4, le reste « ambigu » (3) ou « pas d'écart établi » (1) ; jamais le verdict contraire.
- **Cas relus à la main** : cinq passes réelles (places brutes du suivi) et cinq du moteur (positions des joueurs), places du passeur et du receveur identiques à la sonde. Couloirs comparés à ceux que publie SkillCorner, 3 matchs : 1 545 passeurs et 1 550 receveurs sur 1 560 (contrôleur).
- **Limites ajoutées** : aucun contrôle ne porte sur l'échange lui-même (goût de l'un appliqué aux situations de l'autre) ; les centres au sol réels restent dans la population, ceux du moteur, toujours en l'air, n'y sont pas ; 8,1 % des passes réelles suivent un arrêt de jeu (lecture sans vote prévue).

## Résultat de l'étape 1 (29/12/2026, `mesures/L190e-offre-choix.log`) : placement

36 matchs du moteur (42 934 passes, graines 12416 à 12451, GitHub, branche `mesure/l190e`) contre 20 vrais (11 609). Contrôle de sonde : `À CORRIGER`, puis `SÉRIE POSSIBLE`. Validité tenue en entier.

| Passes au sol vers les ailes | Points | Part de l'écart |
|---|---|---|
| Moteur 23,5 %, réel 39,8 % : écart | 16,3 [14,3 ; 18,1] | |
| Place du passeur | 7,3 [6,6 ; 7,9] | 45 % |
| Offre | 6,2 [5,0 ; 7,3] | 38 % |
| Choix | 2,8 [1,8 ; 3,9] | 17 % |

- Offre − choix : + 3,4 points [1,6 ; 5,0] à 0, + 2,8 [1,1 ; 4,5] à − 2, + 4,1 [2,2 ; 5,9] à + 2 : **placement** dans les trois cas. Les sept lectures sans vote vont dans le même sens ; à − 5 images l'intervalle touche 0. En lecture A, l'offre fait 13,2 points, le choix 3,1.
- L'offre seule fait 38 % de l'écart entier ; elle passe la moitié seulement à passeur de même place (6,2 sur 9,0), ou si l'on y range la place du passeur.
- **Le passeur est sur une aile dans 11,7 % des passes, contre 42,8 % au réel.** Coéquipiers sur les ailes : 1,99 contre 2,56 par passe ; seuls à 8 m : 1,34 contre 1,29, donc pas de manque de joueurs libres.
- Après coup, sans preuve : les ailes reçoivent 23,6 % des passes au sol mais n'en donnent que 11,7 % (réel 39,8 et 42,8 %). Le joueur servi quitterait l'aile avec le ballon ; pendant son contrôle il marche toujours vers le centre du but (`cerveau.decide`). Part non mesurée.
- **D-59**, sans vote : libre à 5 m à la réception 16,8 [14,5 ; 19,1] contre 24,0 % [19,6 ; 28,8] ; au départ 35,0 contre 46,2 %. Écart établi, déjà là au départ. Reste ouverte.

## Contrat de l'étape 2 : écarter l'équipe qui a le ballon (29/12/2026, avant toute lecture de largeur ; DEC-342, propriétaire : « A »)

**Ce que verra le spectateur :** ballon au calme, l'ailier se tient à environ 8 m de la touche au lieu de 11, le latéral reste dans son couloir ; l'équipe est plus étalée.

**Règle** (`Bloc.reference`, même couche) : largeur visée avec ballon 52 m au lieu de 46, entière jusqu'à 70 m de progression du ballon, fondue vers 46 m à 80 m (`WIDTH_FADE_M`), seulement en possession installée et au dernier tiers perçus. Pendant la relance, l'écartement existant (`ROLE_PLACE_BUILD_UP`) s'applique à la largeur de 46 m, inchangé : la largeur nouvelle s'efface en proportion de la part de relance appliquée (`build_up_share`). `WIDTH_HOLD_M` inchangé. Seule valeur nouvelle : 52 m (réel, médiane en construction 52,2 m, `docs/INDICATEURS_V2.md`). Aucun attribut lu, aucun bonus de côté, grille inchangée.

**Classification :** systémique.

**Calcul à blanc** (`scripts/sonde_largeur_possession.py`, moteur inchangé ; 36 matchs, graines 12416 à 12451, contre 20 vrais). Il refuse, il ne valide pas.
- **Validité** : coéquipiers sur les ailes pendant la possession 1,922 au moteur et 2,459 au réel (étape 1, mêmes images), à 0,001 près. Sinon le programme s'arrête avant toute largeur (contrôle de sonde : `À CORRIGER`, trois points, corrigés).
- **B1, prémisse** : largeur (écart en largeur entre les deux joueurs de champ extrêmes, dix joueurs, porteur de champ entre 35 et 70 m de son but, jeu courant) ; réel − moteur entièrement au-dessus de 0. Sinon : pas de code.
  Puissance (contrôle de sonde, avant lecture) : le réel seul a un demi-intervalle de 0,91 m ; un écart de moins de 1,3 m environ sera souvent manqué. Il se dira « non établi », jamais « aussi large qu'au réel » ; la suite est la même, pas de code.
- **B2, portée** : places recalculées avec 52 m aux mêmes images ; places sur les ailes en plus, par image de possession, au moins la moitié du manque (0,537 / 2 ; 0,268 au relevé), au point. Sinon : pas de code.
- **Sans vote** : la même hausse en ne décalant que les joueurs qui rejoignent leur place ; places à moins de 2 m de la touche ; parcours du joueur servi sur l'aile (réception, contrôle fini, fin ; pour le lot suivant).
- **Limites** : une place n'est pas une position (les joueurs en appel cherchent un espace autour d'elle) ; la réaction de la défense n'est pas jouée ; phases d'arrêt retirées au réel par l'étiquette `set_play`, au moteur par la seule remise en cours.

**Série, si B1 et B2 passent** : moteur avant et après, graines 0 à 99, GitHub ; critère manqué ou alerte rejoués sur 100 à 199.
- **C1** : coéquipiers sur les ailes pendant la possession, de 1,92 à 2,19 au moins (au point), hausse établie.
- **C2** : part des passes au sol vers les ailes en hausse établie. Aucun niveau visé.
- **C3** : largeur dans la zone de B1 pas établie au-dessus du réel.
- **Gardes** : passes perdues, batterie, ligne 2 (+ 5 % contre 2,493, puis 2,533), dettes, « 99 contre 11 ». Témoins : buts, tirs.
- **Rapportés** : passeur sur l'aile, passes qui reculent, D-135, D-59, effet écran.
- **Arrêt** : un point manqué et confirmé, ou une garde non tenue : retrait, pas de seconde valeur ; lot suivant, le joueur servi sur l'aile.

**Règle du passeur** (`L190`, « Suite ») : reportée, avec D-140 et D-59, après le joueur servi sur l'aile (DEC-342).

## Résultat du calcul à blanc de la largeur (29/12/2026, `mesures/L190e-largeur-a-blanc.log`) : refusée, pas de code

36 matchs (graines 12416 à 12451, GitHub, branche `mesure/l190e-largeur`), validité tenue (1,922 et 2,459).

| Point | Lu | Demandé | |
|---|---|---|---|
| B1, largeur au calme | 45,2 m contre 50,4 m au réel, écart 5,1 m [4,2 ; 6,0] | écart établi | tenu |
| B2, places sur les ailes en plus | 0,211 [0,196 ; 0,227] | 0,268 | **manqué** |

- **Comptage démenti** (expert, clôture, passage 1, A1 ; 30/12/2026) : la première version écrivait que nos joueurs ne suivent presque pas la place du bloc avec le ballon (0,056 par image). Faux : la sonde oubliait le rôle « tenir sa place », le plus fréquent en possession (`cerveau.py`, `_runs_or_holds`). **Amendement, avant la série** : mêmes 36 graines rejouées avec les trois rôles qui suivent leur place, sans vote ; B1 et B2 ne sont pas rejugés et doivent redonner 45,245 m et 0,211. Contrôle de sonde : `SÉRIE POSSIBLE`.
- **Joueur placé sur une aile et servi au sol**, moteur contre réel : encore sur l'aile à la réception 67,5 % contre 97,2 % ; contrôle fini 46,2 % (réel non lu) ; quand il rend le ballon 45,4 % contre 87,9 %. Le contrôle coûte 21 points, la conduite 1. La venue au ballon (32 points) est la question close au `L190c`.
- **Relevé corrigé** (`mesures/L190e-largeur-roles.log`, branche `mesure/l190e-roles` ; 45,245 m et 0,211 redonnés à l'identique) : par image de possession, 6,88 coéquipiers sur 9 sont à leur place, 1,93 en appel, 0,19 dans un autre rôle. Sur les ailes : 2,240 places, 1,922 joueurs, 2,459 joueurs au réel. Le manque de 0,537 joueur se partage en 0,219 de places trop peu larges et 0,318 d'écart entre place et joueur (à leur place 0,272 ; en appel 0,040 ; autre 0,006). Lu au point : les deux parts existent, laquelle est la plus grande n'est pas établi. Cause de cet écart inconnue ; le groupe est le rôle à l'instant (un joueur qui revient d'un appel compte « à sa place »).
- **B2 était mal posé, le refus tient** (Fred) : il comparait des places à un manque dont 59 % ne vient pas des places. Compté en joueurs, 52 m rend environ 0,173 (joueurs en appel non comptés), soit 32 % du manque, pour la moitié demandée. 52 m seul est clos.
- **Suite** (DEC-342, validée) : le joueur servi, pendant son contrôle. Dette de la largeur en possession : D-141.

## Contrat de l'étape 3 : où va le joueur pendant son contrôle (29/12/2026, avant toute lecture ; Fred, niveau 3, DEC-344, délégation DEC-343)

**Aujourd'hui** (`cerveau.decide`) : pendant son contrôle, tout joueur de champ marche vers le centre du but adverse, où qu'il soit et qui que ce soit en face.

**Ce que verra le spectateur :** l'ailier servi seul avance le plus souvent le long de sa touche ; pressé de face, le receveur s'écarte ou recule ; pressé dans le dos, il s'en éloigne.

**Règle.** Huit directions au pas de 45° (les cinq de la conduite, plus ± 135° et le recul) ; une direction dont le premier pas (2 m) sort du terrain est écartée. Parmi celles qui sont libres (`decision.free_point`, à l'allure du contrôle, adversaires **perçus**), la plus forte valeur de danger au point rendu ; aucune libre, celle dont le point à 2 m est atteint le plus tard par un adversaire. Choisie au contact, relue toutes les 0,5 s ; gardée tant qu'elle est libre. Allure de 40 % inchangée ; durées, contrôle orienté et gardien inchangés. Aucun attribut lu directement, aucun tirage, aucune règle de poste ni de côté. Une seule valeur ajoutée : les trois directions de recul (au réel, 45 % s'éloignent d'un adversaire à 4-6 m, D-77).

**Vu en écrivant les tests, avant lecture** : dans notre moitié, droit devant et 45° vers l'axe se valent presque dans la grille (10,74 contre 10,77 millièmes) ; près du but, l'axe l'emporte. La règle ne garde donc pas toujours l'ailier sur sa touche. Elle n'est pas retouchée.

**Classification :** systémique. **Hypothèse :** la cible « centre du but » cause l'essentiel de la sortie de l'aile entre la réception et la fin du contrôle.

**Avant le code** (`scripts/sonde_controle.py`, moteur inchangé ; intervalles à 95 % par matchs, 500 tirages) :
- **A1, ressemblance** : 20 vrais matchs, passes au sol reçues par un joueur de champ, possession d'au moins 1,0 s (convention). Depuis sa vraie place et sa vraie vitesse, 1,0 s de `movement.step` vers trois cibles (le but, la règle, sa propre course), notes à 55, adversaires à leur vraie place ; écart avec sa vraie place 1,0 s après. Vote, images − 2, 0 et + 2 : écart (règle) − écart (but) entièrement sous 0, **et** règle pas établie moins bonne que la course. Sinon : **pas de code**.
- **A2, portée** (lue seulement si A1 passe) : 36 matchs, graines 12416 à 12451 ; chaque contrôle rejoué à côté selon la règle, les autres joueurs gardant leur trajectoire. **R** : parmi les joueurs sur une aile à la réception, part encore sur l'aile en fin de contrôle. Vote, au point : R rejoué au moins à mi-chemin entre le moteur et la part réelle quand le joueur rend le ballon. Sinon : **pas de code**.
- **Validité d'A2** : 0,675 / 0,462 / 0,454 au moteur et 0,972 / 0,879 au réel, à 0,001 près ; le contrôle rejoué vers le but redonne R à 2 points près (les contacts ne sont pas rejoués). Sinon le programme s'arrête.
- **Sans vote** : sens et longueur du déplacement, éloignement de l'adversaire par distance (moins de 2, 2-4, 4-6, 6 m et plus), réel, moteur et règle ; changements de cap.
- **Un point manqué : pas de code, pas de seconde forme.** Si la course gagne, elle est notée pour le `L27`.

**Amendement (29/12/2026, avant toute lecture ; contrôleur de sonde : A1 `À CORRIGER`, A2 `SÉRIE POSSIBLE`).**
- **A1 doit tenir deux fois** : avec la règle relue à 0,5 s, et avec la règle lue **au contact seulement**. À 0,5 s, les vrais adversaires ont déjà réagi au vrai déplacement, ce que les deux autres cibles ne savent pas (arrivée changée dans 45 % des contrôles, 0,21 m en moyenne, un match).
- **Puissance d'A1** : 6 508 contrôles par cas, demi-intervalles de 0,020 à 0,026 m. A1 établit donc un sens, pas une ampleur ; l'ampleur est jugée par A2, puis C1.
- **Limites** : 97,6 % des contrôles vus par la caméra du début à la fin ; à + 2 images, 9 % des possessions finissent avant la seconde ; vraie vitesse des adversaires prolongée en entier (`projection` = 1), comme le fera le code. En A2, les adversaires suivent le porteur du match, qui rentre : le double resté sur l'aile peut trouver trop d'espace. A2 refuse, il ne valide pas. « S'éloigne de l'adversaire » : 1,0 s au réel, tout le contrôle au moteur, à ne pas comparer directement.

**Série** (avant / après, graines 0 à 99, GitHub ; manqué ou alerte rejoué sur 100 à 199) :
- **C1** : R au moins à mi-chemin (définition d'A2), hausse établie. **C2** : adversaire à 4-6 m à la réception, part des porteurs qui s'en sont éloignés par leur déplacement : hausse établie. **C3** : part des passes au sol jouées depuis une aile (base 11,7 %, réel 42,8 %) : hausse établie.
- **Gardes** : passes au sol qui reculent de 10 m ou plus, pas de hausse établie (la plus exposée) ; ballons perdus par le receveur, dans la bande max(5 % ; 1,96 × erreur type) ; batterie, ligne 2, dettes, « 99 contre 11 ».
- **Témoins** : buts, tirs, face-à-face, D-59, D-77, D-135, D-139, effet écran, effet par tranche de First Touch (cumul R1 à diagnostiquer).
- **Arrêt** : C1, C2 ou C3 manqué et confirmé, ou garde non tenue : retrait, pas de seconde version, lot suivant.

**Portée** : seule la direction du ticket `36` est prise ici. D-77 ne se clôt pas avec ce lot (les seuils de la DEC-247 ne sont pas lus). Restent au `L27` : contrôle continu (`26a`), touche poussée, axe de la passe préparée, D-77, D-135, D-139.

**Nouvelle estimation du ticket** : étapes 1 et 2 faites (environ 1 h 15) ; étape 3 : sonde et tests 40 min, code et tests 45 min, série et lecture 40 min, documentation et clôture 45 min. **Total ≈ 4 h**, confiance faible ; machine à part (trois séries GitHub, suite complète).

## Résultat de l'étape 3, A1 (29/12/2026, `mesures/L190e-controle-reel.log`) : règle refusée, pas de code

20 vrais matchs, 6 508 contrôles par cas. Écart moyen (m) à la vraie place 1,0 s après le début du contrôle :

| Cible | Image 0 | − 2 | + 2 |
|---|---|---|---|
| Le but (moteur d'aujourd'hui) | 1,678 | 1,646 | 1,717 |
| Règle candidate | 1,595 | 1,539 | 1,666 |
| Règle lue au contact seulement | 1,605 | 1,566 | 1,655 |
| **Sa propre course** | **1,424** | **1,408** | **1,390** |

- Règle meilleure que le but : établi dans les trois cas (− 0,083 m [− 0,107 ; − 0,062] à l'image 0). **Règle moins bonne que la course : établi aussi** (+ 0,171 m [+ 0,147 ; + 0,196]) : point manqué. Même lecture avec la règle lue au contact.
- Donc pas de code et pas de seconde forme dans ce ticket ; A2 n'a pas été jouée. La course est notée pour le `L27`.
- Sans vote : pendant 1,0 s de contrôle, un vrai joueur gagne du terrain dans 54 % des cas et en perd dans 22 % ; notre cible lui en ferait gagner dans 85 % et perdre dans 2 %. Il se déplace de 2,48 m, contre 1,81 m.

## Clôture : ce qui est établi, et la suite (DEC-345, Fred, niveau 3, délégation DEC-343)

**Aucun fichier de `v2engine/` n'a changé.** Établi :
1. nos ailes reçoivent 16,3 points de passes au sol de moins que les vraies, surtout parce que le passeur (7,3) et ses partenaires (6,2) n'y sont pas ; le choix du passeur en fait 2,8 ;
2. la largeur manque (45,2 m contre 50,4 m au calme) : il manque 0,54 coéquipier sur les ailes, 0,22 par des places trop peu larges, 0,32 parce que les joueurs sont plus près de l'axe que leur place (cause inconnue) ; dette D-141 ;
3. servi sur une aile, notre joueur la quitte : 46 % y sont encore au contrôle fini, 45 % quand il rend le ballon (réel 88 %) ;
4. pendant 1,0 s de contrôle, des trois cibles essayées (le but, l'espace libre, sa course), sa course est la plus proche de la vraie place ; écart restant 1,42 m pour 2,48 m parcourus, nos trois cibles avançant moins loin que lui (1,81 m vers le but). Cela classe des cibles, cela ne dit pas qu'il suit sa course.

**Critères non remplis, et pourquoi** : la règle du passeur, D-140, la série et le calcul à blanc du passeur ne sont pas faits ; le verdict « placement » les a repoussés (règle du propriétaire, puis DEC-342 et DEC-345).

**Suite** : `L27a`, « il prolonge sa course pendant son contrôle », puis contrôle continu (`26a`) dans le même ticket ; ensuite un lot « tenir la largeur avec le ballon » (D-141, créé à la reprise) ; puis la règle du passeur (`L190`, « Suite »), avec D-59 et D-140, si la part du choix est encore établie à la sonde de l'étape 1 ; puis la première moitié du `L48`. Les 20 matchs SkillCorner, déjà lus, ne peuvent pas valider la forme « course ».

## Points à vérifier à l'écran

Aucun : le jeu n'a pas changé.

## Décisions de Fred

- DEC-342 (niveau 3) : premier code sur la largeur de l'équipe en possession ; règle du passeur reportée. Validée par le propriétaire le 29/12/2026 : « A ». Largeur refusée à blanc.
- DEC-344 (niveau 3) : direction du contrôle vers l'espace libre perçu. Appliquée au titre de la délégation du propriétaire (DEC-343) ; refusée par A1.
- DEC-345 (niveau 3) : clôture sans code, `L27a` ensuite, puis un lot de largeur (rectification du 30/12/2026), puis la règle du passeur. Appliquée au titre de la même délégation.

- DEC-341 (niveau 2) : partage en trois parts à place du passeur égale, verdict au plus strict. Appliquée, une seule mesure. Une différence avec son avis : les passes hautes en forme de centre sont écartées des deux côtés par la même définition géométrique (parties d'une aile, dernier tiers, vers la surface), parce que l'étiquette « centre » n'existe pas dans les données réelles.

## Estimation

Étape 1 : contrat (avis de Fred) 20 min ; sonde et tests 30 min ; contrôle de sonde, lecture, rapport 40 min : **1 h 30**, machine comprise (série de 36 matchs sur GitHub, 15 à 20 min). Étape 2, à confirmer après le verdict : règle et calcul à blanc 1 h 30 ; code et tests 1 h 15 ; série, documentation, clôture 1 h 15. **Total ≈ 5 h 30**, confiance faible ; au-delà de 4 h, gardé en un seul ticket parce que la DEC-340 interdit un ticket de mesure seule dans ce chantier.

Durée réelle : environ 2 h de travail effectif (reprise après rejet comprise) contre 4 h annoncées au lancement de l'étape 3 (5 h 30 au départ ; approchée, déduite de l'horloge). Écart : trois arrêts avant le code, donc ni code, ni série de jugement. Machine à part : trois séries de 36 matchs (20 à 25 min chacune, GitHub), lecture de l'étape 1 9 min, suite complète 43 min.

## Acceptance criteria

- [x] Étape 1 : contrat daté avant toute lecture, contrôle de sonde `SÉRIE POSSIBLE`, verdict lu une seule fois
- [x] D-59 relue avec sa définition figée
- [ ] (reporté au lot « règle du passeur », DEC-345) Étape 2 (si « choix », ou sur décision du propriétaire) : règle et valeurs validées par le propriétaire avant le code ; D-140 remesurée
- [ ] (sans objet : aucune règle n'a passé les contrôles d'avant le code) Calcul à blanc, puis série (graines 0 à 99, alerte rejouée sur 100 à 199) selon le `L190`, « Suite »
- [x] Moteur inchangé (empreintes égales avec et sans sonde) ; suite complète, registre des couches et des estimations, tableau des tickets restants

## Comments

- 29/12/2026, Claude : créé à la reprise du chantier (DEC-340). Données réelles retéléchargées (autorisation du propriétaire du 29/12/2026) ; les 20 fichiers d'événements SkillCorner, absents du script `suivi_reel`, pris au même dépôt public.
- 29/12/2026, Claude : étape 1 lue, verdict « placement » ; arrêt prévu par le contrat, question posée au propriétaire (DEC-342). Aucun code moteur.
- 29/12/2026, propriétaire : « A » (DEC-342), puis « Enchaine les tickets automatiquement. Je valide toutes les recommandations des experts donc ne me sollicite pas. Pense a toujours viser le réalisme optimal » (DEC-343).
- 29/12/2026, Claude : largeur refusée au calcul à blanc, direction du contrôle refusée par la comparaison au réel ; clôture sans code (DEC-345). Mesures : `mesures/L190e-offre-choix.log`, `L190e-largeur-a-blanc.log`, `L190e-controle-reel.log` ; `l190e_puissance.py`, `l190e_cinq_passes.py`. Les parties `portee` et `jouer` de `scripts/sonde_controle.py` n'ont pas servi à une série : gardées pour le `L27a`.
- 30/12/2026, clôture, passage 1 : contrôle qualité `VALIDÉ` (réserves non bloquantes) ; expert `REJECTED`. A1 (bloquant) : cause de la largeur fausse, rôle `TENIR` oublié par la sonde ; corrigé, un test par rôle, 36 matchs rejoués. A2 (FOND, reformulation demandée) : « il ne va ni vers le but, ni vers l'espace libre » dépassait la mesure ; reformulé ici, à D-77, au plan et au classeur (délégation du propriétaire, DEC-343 : « Je valide toutes les recommandations des experts »). A3 (RÉDACTION) : `NEXT_ACTIONS.md` aligné. Contrôle qualité : joueur hors du terrain et match sans contrôle traités, calcul de B2 et moyenne d'A1 testés ; restent sans test propre `lp.real_match`, `sc.real_match` et `sc.reach_report`, à tester au `L27a` avant de s'en servir.
- 30/12/2026, clôture, passage 2 : contrôle qualité `VALIDÉ` ; expert `APPROVED_WITH_RESERVATIONS`. A1 (FOND) : « surtout parce que les joueurs restent plus près de l'axe que leur place » n'est pas établi (0,318 contre 0,219, écart dans la marge) ; acceptée au titre de la délégation du propriétaire du 29/12/2026 (DEC-343 : « Je valide toutes les recommandations des experts donc ne me sollicite pas ») et appliquée : « en partie » partout, intervalle des deux parts exigé à l'ouverture du lot de largeur (D-141). A2 (RÉDACTION) : « au plus 0,173 » corrigé. A3 (facultatif) : corrigé.
- 30/12/2026, clôture, passage 3 : expert `APPROVED` sans réserve ; contrôle qualité `VALIDÉ` (passage 2, seules deux cellules du classeur et des phrases de documents reformulées depuis) ; clôture `VALIDÉ`.
