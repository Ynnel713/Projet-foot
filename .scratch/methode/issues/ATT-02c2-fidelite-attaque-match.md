# ATT-02c2: Fidélité aux attributs, onze attributs de choix, de course et d'endurance, en match à 85 contre 60

**Status:** livré (29/12/2026), validé expert + QC

**Origine :** seconde moitié d'`ATT-02c` (DEC-280, DEC-328), premier lot de la phase 4 (DEC-327). Délégation du propriétaire (DEC-312, 28/12/2026) : « Continue et enchaine les tickets tout seul. Je valide automatiquement toutes les recommandations des experts donc ne me sollicite pas jusqu'à nouvel ordre ».

**En quoi il consiste :** rien ne change dans le jeu. On joue de vrais matchs où une seule note change : les dix joueurs de champ d'une équipe à 85, les dix de l'autre à 60, puis l'inverse sur la même affiche. On regarde si la différence se voit : ses passes arrivent, il gagne la course, il sprinte encore à la fin.

**Classification :** mesure seule. **Critère d'arrêt :** Decisions (témoin du forçage, visible à l'`ATT-01b`) non visible sur l'écart au meilleur choix ; Composure active sans pression, établie sur deux séries ; sens inverse établi ou cause inconnue ; 1 476 matchs, plus 600 d'extension, hors pilote. Alors : arrêt, propriétaire. Aucun ticket pour un attribut non tranché (DEC-108).

**Blocked by :** `ATT-02c1`. **Bloque :** porte 4 (`L144`).

## Contrat figé avant toute série (DEC-328, Fred, niveau 3)

**Match** : un attribut par match ; une graine, deux matchs (rôles inversés), une unité de rééchantillonnage. Écart relatif entre l'équipe à 85 et l'équipe à 60, équipes entières, gardiens exclus (`sonde_gardien.gap`).

| Attribut | Mesure qui vote | Sens | À l'écran | Formule, 60 puis 85 |
|---|---|---|---|---|
| Passing | passes qui n'arrivent pas à un coéquipier, part des passes hors centres et remises | − | ses passes arrivent | écart en direction 2,8° → 2,0° |
| Dribbling | contournements et crochets réussis face à un joueur de champ, part | + | il passe son homme | 0,43 → 0,78 face à Tackling 65 |
| Flair (tendance) | décisions du porteur jouées risquées (`decision.is_risky_option`), part | libre | il ose le geste ou la passe risquée | idée de talonnade 0,055 → 0,113 |
| Decisions (témoin) | écart au meilleur choix, en part de sa valeur ; **indicateur direct** : ballon perdu dans les 5 s après sa décision | − | il choisit la bonne option | erreur 0,335 → 0,185 |
| Vision | passes reçues qui gagnent 15 m ou plus vers le but, par passe | + | il trouve la passe longue vers l'avant | portée 28 → 48 m |
| Off the Ball | réceptions en camp adverse sans adversaire à moins de 3 m, part | + | il se démarque | délai avant l'appel 0,68 → 0,34 s |
| Composure | première décision pressée de chaque conduite (adversaire de champ à 3 m) suivie d'une perte dans les 5 s, part | − | pressé, il ne panique pas | erreur au contact 0,55 → 0,42 |
| Pace | courses au ballon disputées de 10 m ou plus gagnées, part | + | il dépose le défenseur | 31,3 → 34,6 km/h |
| Acceleration | mêmes courses, de 3 à 10 m | + | il jaillit le premier | montée en vitesse 1,18 → 1,06 s |
| Agility | distance au porteur suivi, 1 s après son changement de direction (m) | − | il ne se fait pas décrocher | rotation + 13 % |
| Stamina | mètres à plus de 25 km/h : dernier quart d'heure rapporté au premier | + | il sprinte encore à la 80e | énergie d'un sprint − 24 % |

**Attentes écrites avant la série** : Pace, Acceleration et Agility ont une formule qui bouge de 10 à 13 % : « visible » n'est possible que si l'issue (course gagnée) amplifie l'écart. Passing : « effet dilué » probable (`ATT-01b` : − 9,5 %). Decisions : visible (`ATT-01b`). Courses longues (5 à 8 par match à l'essai), courtes (22 à 26) et changements de direction (15 à 33) : trop rares pour démontrer une absence ; « non tranché » est probable.

**Définitions.** *Passe* : décision de passe du porteur, reçue si un coéquipier prend le ballon le premier ; le terrain gagné se lit jusqu'au point **visé**, pas au point de réception. *Course disputée* : ballon que plus personne n'attend (`ball.receiver` vide : ni passe en vol, ni receveur visé) ; départ quand les deux chasseurs que désigne le moteur (`designate_chasers`, joueurs de champ) y courent tous les deux (rôle « ballon libre »), à moins de 2 m d'écart du point où l'un d'eux le prendra, 3 m ou plus en moyenne ; prise par un autre ou coupée par un arrêt : non comptée. *Changement de direction* : le porteur a tourné de 60° ou plus en une demi-seconde, à 2 m/s ou plus avant et après ; le défenseur de champ le plus proche est à 3 m ou moins ; lu 1 s après **s'il a encore le ballon** ; un au plus par seconde. Les cas où la défense prend le ballon dans la seconde sont donc exclus : cela joue contre Agility (effet sous-estimé, « inverse » possible à tort) ; leur part est comptée sans vote et lue avant tout arrêt pour sens inverse. La plupart des virages finissent autrement : sur les deux matchs entiers relus, 134 virages au contact, 36 % lus, 4 % où la défense prend le ballon, 60 % où il est déjà parti (surtout une passe). **Agility ne se lit donc que sur le tiers des virages où le porteur garde le ballon une seconde.** *Seul* : aucun adversaire à 3 m, gardien compris ; vers 0,7 à l'essai, 15 % y valent environ 10 points. *Quarts d'heure* : les 900 premières et les 900 dernières secondes jouées, temps additionnel compris ; rapport interne à l'équipe, jamais une distance cible ; Stamina agit déjà pendant le premier, ce qui réduit l'écart. Ces seuils sont des réglages d'instrument (Fred, sans repère réel), figés avant le pilote.

**Courses : ce que valent les 15 %.** Une course a un gagnant et un perdant : + 15 % n'est que 54 % contre 46 %. Le seuil ne change pas (DEC-278) ; la lecture donne aussi l'écart en courses gagnées par match, et un « visible » de moins d'une course par match est écrit tel quel.

**Contrôle négatif de Composure** : écart au meilleur choix des décisions prises sans **aucun adversaire à 5 m**, gardien compris (`PRESSURE_RADIUS_M` : là où la formule de Composure est nulle). Précision de la règle de Fred (« sans pression, l'effet doit être nul ») : à 3 m la gêne agit encore, et la perte dans les 5 s peut venir d'une décision suivante, elle pressée. Une alerte isolée est attendue une fois sur vingt par hasard : elle demande l'extension, et n'arrête que si l'extension, jugée seule, la confirme dans le même sens. `plan` en donne l'écart détectable.

**Compteurs, sans vote** (l'attribut agit-il là où la formule le met ?) : écart-type de direction des passes (Passing), pressées (Composure) ; chance du geste au moment où il le tente (Dribbling) ; talonnades (Flair) ; coéquipiers envisagés (Vision) ; joueurs en appel (Off the Ball) ; réserve en fin de match (Stamina). Agility n'en a pas : sa mesure est l'issue même. Pace et Acceleration : sur les mêmes courses, qui arrive **le premier à 1 m du ballon** (parti de plus loin : celui qui l'avait au pied n'arrive pas), et combien de fois ce premier ne le prend pas ; lus sans entrer dans la table des causes. Chaque compteur a un sens attendu, celui de la formule.

**Verdicts, règles et extension : DEC-278, inchangées** : visible à 15 % au moins, intervalle à 95 % hors de 0 dans le bon sens ; absence : 13 % détectable au pilote, intervalle dans ± 15 %, deux séries ; une extension au plus, graines neuves, jugée seule, si non tranché, fragile (Holm sur les onze) ou absence à confirmer. Si la demande dépasse 600 matchs, ordre : Decisions (le témoin doit pouvoir être tranché), alerte de Composure, absence à confirmer, fragile, indicateur direct, non tranché, la plus petite taille d'abord ; le reste est rapporté non tranché. Decisions, témoin, se juge pour l'arrêt sur sa seule mesure principale, après son extension s'il en a une.

**Cause unique** de ce qui n'est pas visible, première ligne vraie : (1) sens inverse, indicateur direct ou compteur compris : inconnue, propriétaire ; (2) non tranché après l'extension : trop peu de matchs ; (3) formule qui bouge de moins de 15 % : **saturation** si elle ne monte plus à 85, **amplitude étroite** sinon (DEC-328 ; n'autorise pas à élargir la loi) ; (4) l'effet est établi, ou le compteur bouge : effet dilué ; compteur imprécis : trop peu de matchs ; sinon : mauvais branchement.

**Écart détectable** : calculé sur la différence entre les deux équipes d'un match aux vraies notes ; l'inversion des rôles annule en série l'effet d'affiche, pas au pilote : l'erreur va dans le sens prudent.

**Taille des séries** : 36, 54 ou 108 graines par attribut, la première où l'écart détectable passe sous 13 % ; au plafond de 1 476 matchs, ramenées à 36 dans l'ordre Decisions, Vision, Flair, Composure, Stamina, Agility, Acceleration, Off the Ball, Dribbling, Pace, Passing.

**Ce qu'on fera (DEC-108)** : non visible : lot correcteur nommé à la clôture d'après la cause. Déjà nommés : Passing, recalage unique du risque de passe si l'effet est dilué, `v2-modele-de-frappe/01` si la frappe change trop peu ; Decisions et Vision `L157`. Non tranché : rapporté tel quel. Visible : base de la porte 4.

**Mise en garde écrite avant la série (Pace)** : sur les deux matchs relus, le premier arrivé ne prend pas le ballon dans 5 courses longues sur 13 et 9 courtes sur 48. Relu pas à pas : le ballon rebondit (jusqu'à 4,5 m), le plus rapide passe dessous et le second le prend à la redescente ; ou il court à 45 cm du ballon sans le toucher (D-78, D-127). La mesure qui vote reste « courses gagnées » (contrat de Fred, ce que l'œil voit). Si Pace n'est pas visible mais que le plus rapide arrive bien le premier plus souvent, la clôture nomme cette reprise du ballon, pas la vitesse.

**Témoins** : buts par match ; jamais une cible.

**Graines** : pilote 10 700 à 10 735 ; série 10 800 à 10 907 au plus (mêmes affiches pour les onze) ; extension 11 000 à 11 107 au plus.

## Validation de la sonde (DEC-185)

- **Neutralité** : graine 3 aux vraies notes, graine 4 avec Pace réglé, matchs entiers : empreintes égales avec et sans sonde.
- **Comptes** (`ATT-02c2-essai.log`, graine 3 aux vraies notes) : 1 205 passes, 11 % n'arrivent pas ; 1 700 décisions du porteur ; 28 gestes du duel, 18 réussis ; 8 courses longues et 22 courtes disputées ; 15 changements de direction lus ; 100 décisions sans adversaire à 5 m.
- **Base déjà connue** : écart au meilleur choix 0,21 à 0,23 (`ATT-01b` : 0,209 à 60, 0,125 à 85) ; 520 à 717 passes par équipe (`ATT-01` : 470 à 730 par équipe). Même ordre. Passes perdues 10 à 15 %, contre 13 à 15 % à l'`ATT-01b`.
- **Cas relus pas à pas** (graine 3) : six courses (départ, les deux coureurs, prise du ballon), trois changements de direction (le défenseur le plus proche au virage, une seconde après), trois réceptions : conformes aux définitions.
- **Défaut corrigé avant tout pilote** : le premier contrôle négatif de Composure lisait les décisions sans adversaire à 3 m ; la gêne du moteur va jusqu'à 5 m, il aurait donné un faux arrêt.
- **Contrôleur de sonde, avant le pilote** : passage 1 `À CORRIGER` (départ des courses, virages, cas relus) ; passage 2 `À CORRIGER` sur un seul point bloquant, le compteur « premier arrivé », ajouté entre-temps : il désignait aussi celui qui avait déjà le ballon au pied. Corrigé et testé ; les onze mesures qui votent n'étaient pas touchées.
- **Passage 3 : `SÉRIE POSSIBLE`** (pilote seulement ; le plan repasse au contrôle).
- **« Ancien moteur »** : sans objet, aucun fichier de `v2engine/` ne change.

## Pilote et taille de la série (29/12/2026, 36 matchs aux vraies notes, graines 10 700 à 10 735, cloud, GitHub, sonde du commit de mesure `32d048ad`)

Relevés : `ATT-02c2-pilote.json`, `ATT-02c2-plan.json`, `ATT-02c2-plan.log`. Aucun effet n'y est lu : aucune note réglée.

| Attribut | Base | Gestes par équipe et par match | Écart détectable à la taille retenue | Graines | Peut conclure à une absence |
|---|---|---|---|---|---|
| Passing | 11,5 % de passes perdues | 600 | 7,1 % | 36 | oui |
| Dribbling | 68,3 % de gestes réussis | 14,6 | 8,4 % | 36 | oui |
| Flair | 6,3 % de décisions risquées | 925 | 12,0 % | 54 | oui |
| Decisions | 0,197 ; direct 20,2 % de pertes | 925 | 5,1 % ; direct 6,7 % | 36 | oui |
| Vision | 4,9 % de passes longues vers l'avant | 600 | 9,7 % | 108 | oui |
| Off the Ball | 64,1 % de réceptions seul | 307 | 2,3 % | 36 | oui |
| Composure | 20,0 % de pertes, pressé | 542 | 6,9 % | 36 | oui |
| Pace | courses longues | 7,1 | 14,5 % | 108 | **non** |
| Acceleration | courses courtes | 19,7 | 11,2 % | 108 | oui |
| Agility | 1,85 m du porteur | 13,8 | 10,7 % | 36 | oui |
| Stamina | 0,57 du premier quart d'heure | 516 m | 10,9 % | 108 | oui |

- **Total : 1 404 matchs** (plafond 1 476, aucune taille réduite), graines 10 800 à 10 907. Contrôle de Composure sans pression : écart détectable 9,4 %.
- **Pace** ne peut pas conclure à une absence : un effet nul sortira « non tranché ».
- **Le premier arrivé ne prend pas le ballon** (sans vote) : 36 % des courses longues (91 sur 254), 21 % des courtes (149 sur 708). La mise en garde sur Pace tient ; un indice, le seuil de 1 m ne prouve pas la cause.
- **Virages** : 75 par match, 37 % lus, 4 % pris par la défense.
- **Attente remplacée** : les attentes jugeaient les courses courtes et les virages trop rares pour démontrer une absence ; le pilote dit l'inverse pour Acceleration (11,2 %) et Agility (10,7 %). Seule Pace ne le peut pas.
- **Contrôleur de sonde, passage 4 : `SÉRIE POSSIBLE`** (plan recalculé à l'octet près, 351 lots relus, un match du pilote rejoué ici à l'identique). Une extension repasse au contrôle.

## Extension, écrite avant l'envoi (29/12/2026)

- **Demandée par la règle** (`ATT-02c2-lecture.log`, 1 404 matchs) : Off the Ball et Agility, absence à confirmer ; Pace, non tranché. 360 matchs (36, 36 et 108 graines, à partir de 11 000), sur 600 permis. Les huit autres attributs n'en demandent pas : aucun fragile après Holm, contrôle de Composure sans pression sans alerte (+ 3,2 % [- 3,6 ; + 10,0]).
- **Contrôleur de sonde, passage 5 : `SÉRIE POSSIBLE`** (liste recalculée, envoi et chemin de lecture vérifiés).
- **Annoncé avant le résultat** : Pace peut rester « non tranché » (environ une chance sur deux si l'effet vrai est celui de la série) et ne sortira jamais « absence » ; Off the Ball est lue si finement (erreur type d'environ 0,7 point) qu'un écart de - 1 à - 2 %, invisible à l'écran, peut sortir « inverse » : la règle s'applique, avec l'ampleur écrite. Agility « inverse » : part des virages pris par la défense lue d'abord, sur l'extension.

## Résultat (29/12/2026, 1 764 matchs, GitHub : série 1 404, extension 360)

Relevés dans `.scratch/methode/mesures/` : `ATT-02c2-lecture.log` (tableau complet, série et extension), `-lecture-serie.log` (avant l'extension), `-extension-sans-vote.log`, `-relectures.log` et son script. Relevés bruts (3,8 Mo) non suivis : ils se rejouent depuis les commits de mesure `be360f0c` et `c30a2c72` (série), `fb564145` (extension) et leurs graines.

| Attribut | 85 | 60 | Écart [IC 95 %] | Verdict | Cause | Porteur |
|---|---|---|---|---|---|---|
| Passing : passes perdues | 0,110 | 0,118 | − 7,1 % [− 10,2 ; − 4,0] | établi, peu visible | effet dilué | recalage unique du risque de passe |
| Dribbling : gestes réussis | 0,773 | 0,701 | + 9,8 % [+ 5,4 ; + 14,9] | établi, peu visible | effet dilué | `L25` |
| Flair (tendance) : décisions risquées | 0,074 | 0,066 | + 12,3 % [+ 9,1 ; + 15,6] | établi, peu visible | effet dilué | `L72` |
| Decisions (témoin) : écart au meilleur choix | 0,124 | 0,220 | − 55,6 % [− 58,7 ; − 52,4] | **visible** ; direct − 8,4 % | — | — |
| Vision : passes longues vers l'avant | 0,082 | 0,044 | + 59,0 % [+ 55,8 ; + 62,3] | **visible** | — | `L157` (D-26, voir plus bas) |
| Off the Ball : réceptions seul | 0,647 | 0,652 | − 0,8 % [− 2,1 ; + 0,5], puis − 0,6 % [− 1,8 ; + 0,5] | absence démontrée | effet dilué, **avec réserve** | `L45` |
| Composure : pertes, pressé | 0,191 | 0,200 | − 4,5 % [− 7,3 ; − 1,7] | établi, peu visible | effet dilué | `L157` |
| Pace : courses longues gagnées | 0,524 | 0,476 | + 9,5 % [− 0,5 ; + 19,5], puis + 7,5 % [− 1,5 ; + 16,9] | non tranché | trop peu de matchs | « aller au bout de sa course » |
| Acceleration : courses courtes gagnées | 0,536 | 0,464 | + 14,2 % [+ 8,8 ; + 19,4] | établi, peu visible | amplitude étroite | « aller au bout de sa course » |
| Agility : distance du défenseur (m) | 1,886 | 1,903 | − 0,9 % [− 7,1 ; + 5,1], puis + 1,1 % [− 5,3 ; + 8,0] | absence démontrée | amplitude étroite | `L25` |
| Stamina : sprint du dernier quart d'heure | 0,677 | 0,538 | + 22,9 % [+ 17,1 ; + 28,7] | **visible** | — | — |

Aucun arrêt : témoin Decisions visible ; Composure sans pression sans effet établi (+ 3,2 % [− 3,6 ; + 10,0]) ; aucun sens inverse sur une mesure qui vote.

- **Off the Ball, réserve sur la cause** : « effet dilué » sort de la règle figée, à cause d'un compteur (joueurs en appel) à + 0,8 % [+ 0,1 ; + 1,5]. L'extension ne le retrouve pas (− 0,1 % [− 0,8 ; + 0,7]). Lu dans le code : ce compteur est presque sourd, le nombre d'appelants étant plafonné à 2 ou 3 (`cerveau.CALLER_CAP`). La cause réelle n'est donc pas établie ; à diagnostiquer à l'ouverture du `L45`.
- **Pace** : le plus rapide arrive bien le premier plus souvent (+ 36,6 % [+ 26,5 ; + 46,7], puis + 42,3 % [+ 34,2 ; + 51,0]), mais le premier arrivé à 85 laisse le ballon à l'autre dans 28 puis 29 % des cas, contre 24 puis 23 % à 60 (écart + 14,8 % [− 2,2 ; + 32,1], puis + 24,5 % [+ 7,3 ; + 42,3], établi à l'extension). Comme écrit avant la série, c'est la **reprise du ballon** qui est nommée, pas la vitesse. Lu dans le code : le point visé sur un ballon libre (`anticipation.loose_ball_target`) ne reçoit ni la hauteur ni les rebonds ; le lien avec ces pertes reste à diagnostiquer.
- **Courses gagnées de plus que l'autre équipe, par match** : Pace + 0,36, puis + 0,27 ; Acceleration + 1,42.
- **Agility** : ne se lit que sur le tiers des virages où le porteur garde le ballon ; la part prise par la défense ne bouge pas de façon établie. L'absence vaut pour le défenseur qui suit un virage, pas pour l'attribut entier (voir les buts plus bas).

**Relectures écrites après la lecture, sans vote ni correction pour leur nombre** (`ATT-02c2-relectures.log`) :

- **Vision coûte des buts** : l'équipe à 85 en Vision marque 0,81 but de moins par match que l'autre [− 1,17 ; − 0,46] (108 graines). Elle joue plus de décisions risquées (9,2 contre 6,2 %), perd un peu plus de passes (12,0 contre 11,4 %) et s'éloigne un peu plus du meilleur choix (0,210 contre 0,200). Même sens que l'`ATT-01` à 20 contre 80 (D-26). D'autres mesures bougent aussi : 23 % de gestes du duel en moins, réceptions seul − 2,3 %. **Mécanisme non démontré** : que la longue passe soit trop souvent un mauvais choix est une hypothèse, à vérifier au `L157a` (voir plus d'options peut aussi relever le meilleur choix, donc l'écart). Les buts restent un témoin, jamais une cible.
- **Pace pèse sur le match** malgré son verdict : + 1,21 but par match [+ 0,88 ; + 1,54], puis + 1,29 [+ 0,99 ; + 1,62] à l'extension. L'effet existe, il passe par autre chose que les longues courses disputées.
- **Agility pèse peut-être aussi** : + 0,29 but par match [− 0,18 ; + 0,75] sur la série, puis + 1,00 [+ 0,42 ; + 1,60] à l'extension : établi une fois sur deux. Il agit peut-être ailleurs que sur le défenseur suivi (porteur, freinage) : à lire à l'ouverture du `L25`, avant d'y renforcer quoi que ce soit.
- **Decisions pèse le plus** : + 3,29 buts par match [+ 2,64 ; + 3,94].

**Attentes écrites avant la série** : tenues pour Passing (dilué), Decisions (visible) et Pace (non tranché) ; Acceleration et Agility tranchées, comme le pilote l'annonçait.

**Suite complète** : **5 605 passés, 0 ignoré** (cloud) : 5 594 en suite complète (24 min 22, sonde dans son état final), puis 11 tests ajoutés à la revue, fichiers touchés rejoués ; ni la sonde ni le moteur n'ont changé.

**Fichiers de l'`ATT-02c1` repris ici** : `scripts/sonde_attaque.py` et `tests/test_sonde_attaque.py` reçoivent les reports de sa revue (intervalle de Balance imprimé, quatre tests) ; l'impression change, aucun verdict.

## Décisions de Fred

- Niveau 3, DEC-328 (avant la série) : méthode, mesures, seuils, cause « amplitude étroite ».
- Niveau 3, DEC-329 (après la lecture) : porteurs des attributs non visibles, cause écrite d'Off the Ball, dette D-131. Appliquée sous la DEC-312. Une question reste au propriétaire, inscrite au `L144` : Flair compte-t-il comme une tendance à la porte 4 ?

## Estimation

3 h : analyse 25 min, sonde 60 min, tests 40 min, lecture, documentation et clôture 55 min. Confiance moyenne. Machine : pilote environ 15 min, série environ 3 h (GitHub, 1 404 matchs), extension éventuelle 1 h 10, suite complète environ 25 min.

**Réel** (déduit de l'horloge, approché ; en recouvrement avec la clôture de l'`ATT-02c1` et la préparation du `L202`) : environ 2 h 30, soit − 17 % : analyse 25 min, sonde 50 min, tests 30 min, lecture, documentation et clôture 45 min. Machine : pilote 20 min, série 3 h, extension 35 min, suite 24 min.

## Acceptance criteria

- [x] Aucun fichier de `v2engine/` dans le diff
- [x] Sonde validée sur de vrais matchs (DEC-185) : empreinte inchangée, comptes et cas relus
- [x] Contrôleur de sonde avant le pilote et avant la série (DEC-260)
- [x] Taille et droit de conclure à une absence écrits par attribut avant la série
- [x] Témoin Decisions visible ; Composure sans effet hors pression
- [x] Onze attributs classés ; cause unique et lot correcteur pour chaque attribut non visible
- [x] Tableau complet des vingt attributs d'attaque et de physique dans `docs/ATTRIBUTS_VISIBLES.md` ; `ATT-02c` clos dans `ATT-02`
- [x] Suite complète passée, compte cité avec la machine

## Comments

- 29/12/2026, passage 1 (empreinte `7fff8a47`) : expert `APPROVED_WITH_RESERVATIONS`, contrôle qualité `REFUSÉ` ; ticket non clos. **Contrôle qualité** : aucun test ne contrôlait les comptes finaux de plusieurs mesures qui votent (Passing, Vision, Flair, Composure, Decisions, Dribbling, seuil de sprint) ; aucune erreur trouvée dans la sonde. Corrigé : 11 tests, dont un virage au plus par seconde et les bornes des courses ; 16 défauts plantés dans une copie de la sonde, tous détectés. Non repris : `fewer_line` à un seul match (sonde de l'`ATT-02c1`, sans effet). **Expert** : A1 (fond) effet d'Agility sur les buts non rapporté : ajouté ici, à la D-131, au `L144`, au tableau 8 et au tableur, sous la DEC-312 ; A2 (rédaction) deux hypothèses écrites comme des faits : reformulées ; A3 (rédaction) reports de l'`ATT-02c1` non dits : dits ; A4 (facultatif) valeurs de Pace à 60 : ajoutées.
- 29/12/2026, passage 2 (empreinte `7fa174c2`) : expert `APPROVED`, contrôle qualité `VALIDÉ`, clôture `VALIDÉ`. Facultatifs : A5 (deux formules de suivi alignées dans `PLAN_V2` et `NEXT_ACTIONS`), fait ; A6 (durée réelle, environ 20 min de plus avec les tests de la revue), noté ici.
