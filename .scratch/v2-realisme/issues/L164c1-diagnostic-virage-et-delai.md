# L164c1: Coût du virage et délai de réaction dans les choix de la défense, diagnostic (mesure seule)

**Status:** livré (25/12/2026), validé expert + QC ; mesure seule (aucun fichier de `v2engine/`) ; phase 3, rang du `L164c`

**Origine :** découpage du `L164c` au lancement, DEC-283 (avis de Fred, niveau 3 ; propriétaire, 25/12/2026 : « Trois étapes (Recommandé) »). Suite, créée seulement si la mesure la justifie : `L164c2` (loi du virage), puis `L164c3` (délai de réaction ; D-22 en patch et série séparés).

**En quoi il consiste :** rien ne change dans le jeu. Un défenseur lancé de côté ou dans le mauvais sens se croit aussi rapide qu'un défenseur bien orienté. On mesure en match combien de fois cette erreur, puis la façon de compter le temps de réaction, font choisir un autre joueur.

**Classification :** mesure seule (la cause, elle, est systémique). **Critère d'arrêt :** instrument non validé ou empreintes différentes : pas de série, retour au propriétaire. Une seule série (100 matchs, graines 0 à 99, PC) ; graines 100 à 199 seulement si une issue est ambiguë ; pas de seconde version après lecture. **Exception** (25/12/2026, refus du contrôle qualité, amendement ci-dessous) : une série de reprise, mêmes graines 0 à 99, pour la seule base écran ; aucune issue n'est relue.

**Blocked by :** aucun. **Bloque :** `L164c2`, `L164c3`, `L187`.

## Contrat, écrit avant la série

**Instrument** (`l164c_instrument.py`) : temps minimal pour passer exactement par le point, sous les limites réelles de `movement.step` ; direction visée constante, résolue par bissection ; ni poursuite, ni rayon d'arrêt. Deux versions : **cap libre** (juge les lois) et **regard sur le ballon** (`look_at` réel : il recule ou se retourne selon `faces_run`).

**Lois comparées, hors du moteur** : actuelle (`time_to_reach_s`) ; A, disque atteignable ; B, freinage de l'élan contraire selon Agility, puis A.

**Décisions relevées** (échantillon régulier par famille, un appel sur N, N fixé à l'essai avant la série) :

| Famille | Décision relevée |
|---|---|
| presseur, couvreur | joueur retenu par `defense._keep` parmi les candidats, règle du titulaire comprise |
| sortie couverte | un partenaire arrive avant l'attaquant à la place que le défenseur quitterait (`_leaves_uncovered`) ; une décision par candidat examiné |
| compensation | un partenaire arrive avant l'attaquant au trou déjà ouvert (`_compensate`) ; une décision par candidat examiné |
| chasseur | joueur désigné par `designate_chasers`, par équipe |
| receveur pris dans le dos | réponse de `pinned_from_behind` |
| lecteur de passe | adversaire du couloir éligible ou non (`reading_point`) |
| sortie du gardien | première condition de `gardien.race` : il arrive au point visé avant l'adversaire, sa marge comprise ; la seconde (contact sur la trajectoire) n'est pas jugée ; gardien déjà sorti : exclu, le moteur ne lit pas cette condition |

Non jugé : le tri préalable des candidats au pressing (`_press_pool`). Presseur, couvreur et chasseur votent sur les vrais choix (au moins deux candidats) ; la part sur toutes les décisions est affichée à côté.

**D-54, règle de lecture**, par famille : part des décisions qui changent entre la loi actuelle et l'instrument (cap libre), intervalle à 95 % par rééchantillonnage des matchs (2 000 tirages) ; erreur de la loi actuelle sur le joueur dont le sort change (instrument − loi), médiane sur ces décisions.

| Issue | Condition | Suite (DEC-108) |
|---|---|---|
| Positive | au moins une famille : borne basse au-dessus de 2 %, erreur médiane d'au moins 0,2 s | `L164c2` créé |
| Négative | toutes les familles : borne haute sous 2 % | D-54 proposée acceptée ; passage au délai |
| Ambiguë | tout le reste | graines 100 à 199, puis propriétaire |

Seuils choisis en connaissant le `L164a` (71 % des appels avec un élan de côté ou contraire). Le critère de DEC-207 (sous-ensemble de côté ou contraire, erreur médiane contre 0,2 s) est donné en information. Précision attendue : environ ± 0,5 point pour 4 000 décisions par famille ; une vraie part entre 1,5 et 2,5 % peut rester ambiguë. Huit familles sont lues sans correction pour tests multiples : une famille positive de justesse, seule, est signalée comme fragile.

Condition de Fred (DEC-284) : si une famille n'est positive que sur les vrais choix et ne l'est plus quand on compte toutes ses décisions, elle ne crée pas seule le `L164c2` ; l'issue est alors ambiguë.

**Verdict indépendant du rayon (D-54)** : sur chaque décision, la part des décisions changées est refaite avec un point atteint à 0,3, 0,41 et 0,6 m, loi et instrument mesurés à la même distance. L'issue (au-dessus ou au-dessous de 2 %) doit rester la même par famille ; sinon la famille ne vote pas.

**Lois A et B**, critère pour le `L164c2` (forme choisie sur les graines 0 à 49, seules affichées ici ; jugée sur 50 à 99 au `L164c2`) : égale à la loi actuelle à 0,02 s près pour un joueur arrêté ou lancé droit ; de côté ou à contre-sens, erreur absolue médiane d'au plus 0,1 s et 90e centile d'au plus 0,2 s, en tout et par tiers d'Agility ; décisions en désaccord avec l'instrument réduites d'au moins moitié ; aucun coefficient ajusté. Ici, A et B sont seulement mesurées.

**Cap du corps** : part des joueurs retenus par le moteur (il part, il lit, il sort) pour qui le regard sur le ballon coûte au moins 0,2 s de plus que le cap libre. À partir de 5 % (borne basse) : dette nommée, pas d'ajout au `L164c2`.

**D-44, à blanc** (loi actuelle ; aucun effet sur le jeu) : le délai compté en gardant l'élan, au lieu d'un temps mort à l'arrêt. S'il passe à portée de jambe du point (`portee.LEG_REACH_M`, valeur existante) pendant le délai, il y est à cet instant (défaut de `delay_s` relevé par Fred).
- Sortie couverte, compensation et receveur pris dans le dos : part des décisions changées, mêmes seuils que D-54 (2 %).
- Presseur, couvreur, chasseur : la règle du titulaire (`L117`) est rejouée à chaque pas sous les deux modèles ; relais et reprises en 2 s ou moins. À blanc, le titulaire délogé par le modèle ne part pas vraiment : il revient au pas suivant, ce qui gonfle les relais. La hausse lue est donc un **majorant probable**. Borne haute d'au plus 5 % : l'élan gardé de DEC-207 peut être essayé au `L164c3`, relais gardés sous surveillance. Au-delà : **non conclu** (jamais « hausse établie »), règle du `L117` gardée, question au propriétaire. Contrôle : la règle actuelle rejouée doit rendre le titulaire du moteur.

**D-22** (DEC-284), pressings d'équipe qui ouvrent un épisode, hors contre-pressing, suivis jusqu'à la fin du délai de tous les joueurs de champ. **Écart** d'un joueur : distance, à la fin de son propre délai, entre sa position et celle qu'il aurait eue en gardant sa vitesse de l'ouverture.
- **Part qui vote** : pressings où au moins deux partenaires deviennent suiveurs au même pas, avant leur propre délai, et sont chacun écartés d'au moins 1 m.
- **Témoin** : part des écarts d'au moins 1 m chez les partis avant leur délai, moins la même part chez les partenaires à 15 m ou moins du ballon à l'ouverture, ni suiveurs ni presseur (intervalle par rééchantillonnage des matchs).
- **Positive** : borne basse de la part d'au moins 20 % et borne basse de la différence au-dessus de 0. **Non conclu** : borne haute de la part sous 20 %, ou borne haute de la différence à 0 ou moins : le seuil de 1 m est hors d'atteinte pour les délais courts, une part basse ne prouve pas que le départ groupé est invisible ; question au propriétaire, jamais « dette acceptée » sur ce seul résultat. **Ambiguë** : propriétaire. Pas d'issue négative possible.
- En information : anciennes lectures (départs ensemble, déplacés ou non ; avance médiane). Si l'issue est positive, le changement de lecture (amendements ci-dessous) est montré au propriétaire avant tout patch.

**Base de l'effet à l'écran, pour la suite** : part des prises de rôle (presseur, couvreur, compensation, marquage), à 2 m/s ou plus, suivies d'un demi-tour dans la seconde (vitesse passée à plus d'un quart de tour de celle du départ ; un arrêt n'en est pas un, il est compté à part ; suivi vidé à la mi-temps).

**Validation avant la série** : autotest de l'instrument ; empreintes de l'essai identiques au moteur nu ; résultat du moteur retrouvé par la sonde sur chaque décision relevée (loi actuelle) ; 10 cas de match relus, dont 3 de côté et 2 à contre-sens ; contrôle de `simulafoot-test-advisor`.

Tous ces seuils sont des seuils d'instrument, pas des constantes produit.

## Résultats (100 matchs, graines 0 à 99, PC ; rejeu 100 à 199 pour une seule question)

Validité : empreintes 100 sur 100 (série) et 100 sur 100 (rejeu) ; décision du moteur retrouvée 22 597 fois sur 22 597 pour six familles (gardien : contrôle sur les deux temps d'arrivée) ; sortie couverte et compensation (8 114 décisions) vérifiées par lecture du code, pas par rejeu ; 7 décisions sans solution sur 30 711 ; contrôle du rayon impossible pour 22 autres, gardées au vote ; 10 cas de la série relus par un second calcul, 10 confirmés. Relevés : `L164c1-serie-100.log`, `L164c1-analyse-100.log`, `L164c1-verif-main.log`, `L164c1-serie-g100-199.log`, `L164c1-rejeu-dos.log`, `L164c1-lois.log`.

**D-54, virage : POSITIVE** (deux familles, bornes basses nettement au-dessus de 2 % ; verdict identique aux trois rayons).

| Famille | Décisions changées | Erreur médiane | Issue |
|---|---|---|---|
| chasseur de ballon libre | 5,1 % [4,3 ; 5,8] | + 0,38 s | positive |
| lecteur de passe | 4,0 % [3,3 ; 4,6] | + 0,60 s | positive |
| presseur (vrais choix) | 2,3 % [1,7 ; 3,1] ; 1,3 % sur toutes | + 0,85 s | ambiguë |
| gardien qui sort | 1,8 % [1,4 ; 2,3] | + 0,07 s | ambiguë |
| compensation | 1,7 % [1,4 ; 2,1] | + 0,05 s | ambiguë |
| sortie couverte | 1,4 % [1,0 ; 1,7] | + 0,04 s | négative |
| receveur pris dans le dos | 1,4 % [1,0 ; 1,8] | + 0,35 s | négative |
| couvreur | 1,2 % [0,8 ; 1,5] | + 0,44 s | négative |

En information : 67,2 % des joueurs en jeu ont plus de 1 m/s d'élan de côté ou contraire ; pour eux, erreur médiane de la loi actuelle + 0,134 s (signée ; en valeur absolue 0,135 s sur les graines 0 à 49), sous les 0,2 s de DEC-207 ; l'erreur est concentrée (0,609 s au 90e centile, graines 0 à 49).

**Lois, graines 0 à 49** (le jugement se fait sur 50 à 99, au `L164c2`) :

| Critère | Loi actuelle | Loi A | Loi B |
|---|---|---|---|
| erreur absolue médiane (au plus 0,1 s) | 0,135 | 0,045 | 0,024 |
| 90e centile (au plus 0,2 s) | 0,609 | 0,185 | 0,126 |
| 90e centile, plus agiles | 0,668 | **0,215** | 0,142 |
| désaccords retirés, famille la moins bonne (au moins 50 %) | — | **44 %** (presseur) | 63 % (presseur) |

La loi B tient les critères ; la loi A en manque deux. Joueur arrêté ou lancé droit : A et B égales à la loi actuelle à 0,0001 s près (804 cas sur les graines 0 à 99, donc aussi sur les graines réservées ; égalité mathématique, sans effet ; `L164c1-lois.log` donne désormais les graines 0 à 49).

**Cap du corps** : 1,8 % [1,6 ; 2,0] des joueurs retenus : rien.

**D-44, délai en gardant l'élan** : sortie couverte 0,6 % [0,4 ; 0,9], compensation 0,6 % [0,4 ; 0,9] : négatives. Receveur pris dans le dos 1,7 % [1,3 ; 2,1], ambiguë, puis **1,3 % [0,9 ; 1,7] au rejeu : négative** (200 graines, en information : 1,5 % [1,2 ; 1,8]). Relais à blanc (majorants) : presseur + 47,3 % [45,9 ; 48,8], couvreur + 41,6 % [39,7 ; 43,6], chasseur + 11,9 % [11,6 ; 12,2] : **non conclu**. Contrôle : titulaire du moteur retrouvé partout pour couvreur et chasseur, 4 416 268 fois sur 4 418 441 pour le presseur (99,95 % ; cause probable, lue dans le code et non mesurée : après 5 s d'effort, `defense.py:669-676` remplace le presseur après la règle du titulaire).

**D-22, pressing d'équipe : NON CONCLU.** 293 pressings par match ; 10,8 % [9,8 ; 11,8] avec au moins deux départs groupés visibles (environ 32 par match) ; partis avant leur délai écartés d'au moins 1 m 26,0 % contre 18,5 % chez les témoins, différence 7,5 points [6,6 ; 8,4]. Le seuil de 1 m est hors d'atteinte pour les délais courts : limite de l'instrument, pas preuve que le départ groupé est invisible.

**Base de l'effet à l'écran** : demi-tour dans la seconde après une prise de rôle : presseur 33,5 %, couverture 29,7 %, marquage 29,6 %, compensation 19,6 % (série de reprise, `L164c1-base-ecran.log` ; ancienne règle, arrêts compris : 33,9 / 29,8 / 29,7 / 19,8 %).

## Suite (DEC-285, propriétaire, 25/12/2026)

- D-54 : [`L164c2`](L164c2-loi-du-virage.md) créé, loi B seule.
- D-44 : « Fermer (Recommandé) » : acceptée pour les estimations de la défense, pas de `L164c3` ; la partie `decision.py` reste au `L165`.
- Relais du presseur, du couvreur et du chasseur : « Garder la règle (Recommandé) » (`L117`), ce qui remplace DEC-207 sur ce point.
- D-22 et reprise de cible du marqueur : « Début de l'attaque (Recommandé) » : lot « aller au bout de sa course », premier de la phase 4.

## Décisions de Fred

DEC-283 (niveau 3), DEC-284 (niveau 2), DEC-285 (niveau 3). Fred a coécrit ce contrat : l'expert conclut, pas lui.

## Estimation

Cadrage et instrument 1 h ; sonde et analyse 1 h 15 ; lecture et rapport 30 min ; dettes et clôture 30 min ; total **3 h 15**, confiance moyenne. Machine (hors total) : série de 100 matchs, analyse, suite complète, environ 30 min.

**Durée réelle** : environ **1 h 30** de travail (− 54 %), lue sur l'horloge (de 12 h 28 à la clôture, attentes déduites). Écart : l'instrument a tenu dès sa première forme (deux avaient échoué au `L164a`), et la rédaction s'est faite pendant les séries. Machine : environ 1 h 10 (deux séries de plus que prévu : rejeu 100 à 199 et reprise).

## Acceptance criteria

- [x] Contrat écrit avant la série ; instrument et sonde validés ; contrôle de sonde favorable
- [x] Une série de 100 matchs, empreintes 100/100 ; issues de D-54, D-44, D-22 et du cap lues selon le contrat
- [x] Aucun fichier de `v2engine/` dans le diff
- [x] Suite complète, dettes et suite du lot à jour, durée réelle relevée

## Comments

- 25/12/2026, Claude (**amendements avant la série**, après un essai de 9 fois 15 minutes sur les graines 200 à 208, hors série) : (1) contrôle du rayon : le balayage tous les 10° manquait le point au-delà de quelques mètres et écartait la décision entière (213 sur 2 588) ; il part désormais des directions qui passent par le point, porte sur toutes les décisions et n'en écarte plus aucune ; (2) D-22 : la première définition comptait aussi les suiveurs entrés longtemps après l'ouverture (avance médiane vue à l'essai : − 0,73 s), qui ont eu le temps de réagir ; le vote porte sur les départs d'avant le délai, l'ancienne lecture reste affichée en information ; seuils inchangés. Chiffres de D-54 et D-44 vus à l'essai, règles inchangées.

- 25/12/2026, Claude (**amendements avant la série**, après le contrôle de `simulafoot-test-advisor`, `À CORRIGER`, et l'avis de Fred, DEC-284 ; essais vus : graines 200 à 217, 15 minutes chacune, hors série, et 4 matchs entiers du contrôleur, graines 0 à 3, qui sont dans la série : empreintes et relais, décisions changées du gardien et de la place comblée sur 0 et 1, comptes de départs de D-22 sur 2 et 3) :
  1. gardien déjà sorti exclu ; votes sur les vrais choix ; « place comblée » séparée en deux familles ; délai de la compensation lu à la ligne du moteur ; cap lu sur les joueurs retenus ; lois A et B affichées sur les graines 0 à 49 seulement ;
  2. relais à blanc lus comme un majorant : à l'essai, + 48 % (presseur, couvreur) et + 13 % (chasseur), gonflés par le retour du titulaire ;
  3. D-22, **troisième lecture**. La première (avance médiane de tous les suiveurs) donnait − 0,73 s à l'essai, donc négative ; la deuxième (départs avant le délai) donnait 61,6 % et + 0,52 s, donc positive, mais l'avance y était positive par construction : ce critère ne pouvait pas échouer. La troisième demande un départ visible et un témoin ; elle a été écrite et codée sans lire sa valeur.
- 25/12/2026, Claude : essai des graines 209 à 217 : empreintes 9 sur 9, décision du moteur retrouvée 2 037 fois sur 2 037, 1 décision sans solution sur 2 843 ; 10 cas de match relus par un second calcul (`l164c1_verif_main.py`, pas de 0,005 s) : 10 sur 10 confirmés à 0,02 s près.
- 25/12/2026, Claude : essai des graines 218 à 226 (sonde actuelle, règle de D-22 déjà écrite) : empreintes 9 sur 9, moteur retrouvé 325 fois sur 325, 0 décision sans solution. **D-22 vue à cet essai** : 9,3 % [5,0 ; 14,0] ; partis avant leur délai écartés d'au moins 1 m 257 sur 998, témoins 119 sur 647 ; recalcul séparé à partir des positions brutes : mêmes comptes.
- 25/12/2026, Claude (**amendement avant la série**, second contrôle de `simulafoot-test-advisor`, `À CORRIGER`) : l'écart de 1 m est hors d'atteinte pour les délais de 0,4 à 0,5 s (1 % des joueurs peuvent l'atteindre, un tiers des partis ; graines 227 à 235, contrôleur) ; même au sprint parfait, la part plafonnerait à 33,3 %, contre 10,4 % réels. L'issue « négative » de D-22 devient donc « non conclu ». Seuil et calcul inchangés : baisser le seuil après avoir vu les chiffres (23,9 % à 0,75 m, 36,6 % à 0,5 m) serait une quatrième lecture.
- 25/12/2026, Claude : **départ arrêté** (réserve du cadrage). Source trouvée : PMC9819841 (Hermosilla-Palma et al., 2022, 17 professionnels chiliens) : 30 m en 4,15 ± 0,17 s, aucun temps à 5 ou 10 m, départ et chronométrage non précisés. Le moteur donne 4,42 s à la note 70 et 4,24 s à 80. Pas de quoi conclure à 5 et 10 m : le point reste ouvert.
- 25/12/2026, Claude : autotest de l'instrument, 32 cas à la main : égal à la loi actuelle pour un joueur arrêté ou lancé droit ; une course en deux directions gagne au plus 0,02 s ; le pas change le résultat de 0,014 s au plus. Essai hors match, 3 000 situations tirées au sort : 11 sans solution au premier balayage, d'où un balayage plus fin en repli.

- 25/12/2026, Claude (**après la série 0 à 99, avant le rejeu**) : une seule question du contrat reste ambiguë et appelle les graines 100 à 199 : D-44, receveur pris dans le dos, 1,7 % [1,3 ; 2,1]. (D-54 est positive ; ses familles ambiguës prises seules ne changent pas son issue.) Règle du rejeu : même calcul, même seuil de 2 %, lu sur les graines 100 à 199 **seules** ; les 200 graines réunies sont données en information ; encore ambiguë : propriétaire. Aucune autre lecture n'est tirée du rejeu. Sonde et analyse inchangées ; empreintes comparées à `L54a2-l99-g100-199.json` (même moteur : 4 matchs nus sur 4 identiques).
- 25/12/2026, Claude (**résultats et suite**) : série et rejeu lus selon le contrat, sonde, instrument et analyse inchangés entre le contrôle favorable et la fin de la lecture (sha256 comparées). Décisions du propriétaire du 25/12/2026, une par question : D-22 « Début de l'attaque (Recommandé) » ; D-44 « Fermer (Recommandé) » ; relais « Garder la règle (Recommandé) » ; marqueur « Début de l'attaque (Recommandé) » (DEC-285). Les questions lui disaient, pour les choix de couverture et de receveur dans le dos, « au plus 1,7 % » : valeur de la première série ; le rejeu donne 1,3 %.
- 25/12/2026, Claude (**limites**) : (1) les décisions sont rejugées une par une, hors match : l'effet du virage sur le jeu entier (récupérations, passes lues) n'est pas mesuré, il l'est au `L164c2` ; (2) les graines 0 à 3 avaient été vues en partie par le contrôleur de sonde ; (3) l'instrument suppose une seule direction de course (une course en deux temps gagne au plus 0,02 s à l'essai).
- 25/12/2026, Claude : suite complète sur le PC (`-n 18`, 6 min 55) : 5 192 passés, 5 ignorés (tests NLG), attendu inchangé (`L164c1-suite.txt`).
- 25/12/2026, **revue, passage 1** : expert `APPROVED_WITH_RESERVATIONS` (deux réserves de fond, cinq de rédaction) ; contrôle qualité `REFUSÉ` (demi-tours : un arrêt était compté). Clôture non prononcée.
  - A1 (fond) : les lois A et B avancent par pas de 0,05 s et peuvent sauter le passage d'un joueur lancé presque droit et tout près du point (match 29, t 814,9 : 0,98 s au lieu de 0,12). Sans effet ici. Propriétaire, 25/12/2026 : « Accepter (Recommandé) » ; inscrite au `L164c2`, avant tout jugement de la loi.
  - A2 (fond) : « désaccords réduits d'au moins moitié » ne disait pas sur quoi. Propriétaire, 25/12/2026 : « Juger sur l'ensemble (Recommandé) » ; inscrite au `L164c2`.
  - A3 à A7 (rédaction) : corrigées dans les documents. A8, A9 (facultatives) : reprises ci-dessus et dans `L164c1-autotest.log` ; l'essai hors match de 3 000 situations n'a pas de relevé conservé.
- 25/12/2026, Claude (**amendement avant la série de reprise**) : `_half_turns` compte un produit scalaire strictement négatif, l'arrêt (vitesse exactement nulle à la fin de la seconde ; un joueur presque arrêté n'est compté nulle part) est donné à part, le suivi est vidé à la mi-temps. Limite : il ne l'est pas à l'engagement après un but. Essais vus, hors série : graines 236 à 244 (20,3 / 29,0 / 29,4 / 31,0 %, arrêts 0,1 % au plus) et 218 à 226 rejouées par le contrôleur (0,6 point d'écart au plus). Reprise : graines 0 à 99, sortie `L164c1-serie-100b.pkl.gz` (la première série est gardée), lue par `l164c1_base_ecran.py` : empreintes, appels, décisions, pressings et titulaires doivent être identiques à la première série match par match, seul le champ `rôles` des pressings (adresse mémoire) étant exclu ; une seule différence : rien n'est lu. Seule la base écran est lue ; `l164c1_analyse.py` n'est pas relancée sur la reprise.
- 25/12/2026, Claude : série de reprise, graines 0 à 99 : empreintes 100 sur 100 ; appels, décisions, pressings et titulaires identiques à la première série, 100 matchs sur 100 ; base écran remplacée (0,4 point d'écart au plus, arrêts 0,1 % au plus). Aucune issue relue.
- 25/12/2026, **revue, passage 2** : expert `APPROVED`, sans réserve ; contrôle qualité `VALIDÉ` ; clôture `VALIDÉ`. Deux remarques facultatives : le commentaire de `BOUND_S` devrait dire « hors de deux cas » (à reprendre au `L164c2`) ; 4 regards sur le ballon non résolus dans la série, sans effet.
