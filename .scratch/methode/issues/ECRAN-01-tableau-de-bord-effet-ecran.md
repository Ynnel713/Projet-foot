# ECRAN-01: Tableau de bord d'effet écran

**Status:** livré (24/12/2026), validé expert + QC (DEC-258) ; section « Outillage et méthode » ; **avant le prochain lot systémique** (`L195`).

**What to build :** une commande qui joue une série de matchs et rend un tableau : quatre indicateurs de ce qu'un spectateur verrait, plus une information. Elle compare deux moteurs graine par graine. Aucun code moteur.

| # | Indicateur | Ce que le spectateur verrait | Sonde de départ | Défaut connu à retrouver |
|---|---|---|---|---|
| 1 | Course inutile après une passe | un défenseur court après une passe qu'il ne peut pas couper | `l188_sonde_attribution.py` | moteur du `L164b` (`fee27bc2`) contre celui du `L188` |
| 2 | Porteur orienté ou dévié | l'adversaire oblige le porteur à changer de direction | `l20b_sonde_cadrage.py`, `l20b3_sonde_cause.py` | défaut provoqué : copie jetable du moteur d'aujourd'hui où le porteur ne voit plus qu'un adversaire ferme une direction (`decision.dribble_options`, une ligne) |
| 3 | Attaquant laissé seul | personne à côté de lui, puis il reçoit et tire | `scripts/diagnostic_attaquants_libres.py` (`L192`) | ancien moteur `fc8b8e7` contre `3eefd3f3` (avant le `L191`) : marqueurs à 5 m ou plus de leur attaquant à 25 m du but, 47 % puis 30 % (tableau du `L192`) |
| 4 | Hésitation | un joueur repart en arrière dans les 2 s | `L141-ecran-virages.py`, ligne 2 de la porte | moteur d'avant le `L164b` (`9416403c`) contre `fee27bc2` : là où sont nés les + 25,1 % d'allers-retours de rôle de la porte 2 (DEC-254) |
| info | Délai de réaction (moteur) | retard du départ après un événement, au pas de 0,1 s | sondes d'ici | ne compte à l'écran que si le retard se voit aussi dans la trajectoire affichée |

**Classification :** mesure seule. **Critère d'arrêt :** une sonde qui ne retrouve pas son défaut connu sort du tableau, le propriétaire est informé.

## Contrat du lancement (24/12/2026, écrit avant toute série)

**Choix de construction :** `scripts/tableau_ecran.py` lit les seules positions des joueurs et du ballon, le porteur, le ballon mort et les tirs ; aucun rôle ni calcul interne, aucune fonction du moteur remplacée. Les sondes de départ, liées à des noms internes, ne marcheraient pas sur les anciens moteurs : leurs définitions sont reprises sur l'image, pas leur code. Indicateurs lus sur une image toutes les 0,5 s, comme l'écran.

| # | Mesure exacte | Dénominateur | Dégradation | Validation attendue (graines 0 à 39, appariées) |
|---|---|---|---|---|
| 1 | mètres courus à 4 m/s ou plus par un défenseur vers un ballon de passe qui s'éloigne de lui (cap à 30° au plus), passe arrivée, défenseur à plus de 5 m du receveur à l'arrivée | par match | hausse | `fee27bc2` → `fb274824` : « amélioré » |
| 2 | porteur lancé (3 m/s ou plus) : part des instants où il tourne de 30° ou plus, ou tombe sous 1,5 m/s, dans la seconde, ballon gardé tout du long ; défenseur à 4 m ou moins devant lui, moins la même part sans personne à 8 m devant | instants de conduite (0,5 s) | baisse | moteur d'aujourd'hui → copie `aveugle` : « dégradé » |
| 3a | attaquants sans ballon à 25 m du but ou moins, sans défenseur de champ à moins de 5 m | attaquants-instants | hausse | `fc8b8e7` → `3eefd3f3` : « amélioré » |
| 3b | réceptions à 40 m du but ou moins, sans défenseur à moins de 5 m, suivies d'un tir de l'équipe en 5 s sans perte | par match | information | aucune : sens non établi (à 25 m ou moins, 14 % de réceptions libres au moteur contre 35 % au réel, `L192`, petit échantillon) |
| 4 | deux changements de sens de plus de 90° en 2 s (déplacements de 0,5 m ou plus), joueur de champ sans ballon | par joueur et par heure de jeu effectif | hausse | `9416403c` → `fee27bc2` (un seul commit de moteur) : « dégradé » |
| info | premier écart de 0,5 m/s à la vitesse d'avant après un changement de possession, au pas du moteur et sur les images | médiane par match | aucune | entre 0,4 et 1,0 s au pas du moteur (délai de réaction selon Anticipation) |

- **Lecture** : bande max(± 5 %, ± 1,96·SE appariée), 100 matchs, graines 0 à 99 ; « dégradé », « amélioré » ou « dans la bande ».
- **Puissance** : écart type apparié relevé sur la validation ; la plus petite variation visible à 100 matchs est écrite à côté de chaque indicateur.
- **Issues** : défaut connu retrouvé dans le bon sens, hors de la bande : indicateur gardé ; pas retrouvé : sorti du tableau et propriétaire informé, sans retouche des seuils après lecture ; dans le bon sens mais dans la bande : graines 40 à 99 ajoutées une fois, puis même règle.
- **Limite dite d'avance** : 1, 3 et 4 ont été choisis sur un effet déjà mesuré à l'intérieur du moteur ; qu'il se voie à l'écran est justement la question. Le défaut de 4 compte des changements de **rôle**, souvent repris après 0,1 s : s'il ne donne pas de demi-tour visible, c'est une vraie réponse, à dire comme telle. Entre `fc8b8e7` et `3eefd3f3`, 150 commits de moteur ; la mesure d'origine porte sur le marqueur, pas sur l'attaquant seul, sur un petit échantillon.
- **Proxy déclaré de l'indicateur 1** : il compte aussi le repli normal derrière une passe vers l'avant, et le défenseur qui va presser le receveur sans arriver. Une hausse au `L195` ne se lit donc comme une dégradation que si la part partie à 2 m ou moins du ballon (information) monte aussi.
- **Hors de la mesure 2** : instants où le ballon quitte le porteur dans la seconde (passe, tir, perte), comptés en information. **Reprise après la pause** : comptée comme ballon mort.
- **Cas relus à la main** : dix par indicateur (1, 2, 3a, 4), tirés à pas régulier dans les cas gardés des premiers matchs du moteur qui a le défaut (1 et 4 : `fee27bc2` ; 3a : `fc8b8e7`), ou du moteur d'aujourd'hui (2 : seulement les porteurs gênés et déviés), positions relues dans le film ; **au moins huit sur dix** montrent l'effet annoncé (1 : il court derrière un ballon qui lui échappe ; 2 : un défenseur devant lui, il oblique ou freine ; 3a : personne près de lui ; 4 : il part, revient, repart), sinon l'indicateur sort.
- **Copie `aveugle`** : le porteur y garde le contournement et le risque de perte ; s'il bute sur le défenseur et ralentit, il compte comme dévié et l'écart peut ne pas baisser. Un échec resterait un échec, cette cause serait citée.
- **Délai de réaction** : un joueur qui change d'allure pour une autre raison compte comme une réaction, la médiane est tirée vers le bas.

## Résultat (24/12/2026, PC ; `ecran01-validation.txt`, `ecran01-relecture.txt`)

| # | Indicateur | Défaut connu | Écart apparié [IC 95 %] | Cas relus | Verdict |
|---|---|---|---|---|---|
| 1 | Course inutile après une passe | `fee27bc2` → `fb274824`, 40 matchs | 2 098 → 1 526 m, − 571 [− 637 ; − 506], bande ± 105 | 8 sur 10 | **gardé** |
| 2 | Porteur dévié | moteur d'aujourd'hui → `aveugle`, 100 matchs (40, puis la rallonge prévue) | − 2,2 → − 3,2 points, − 1,0 [− 2,2 ; + 0,3], bande ± 1,25 | 10 sur 10 | **sorti** : défaut non retrouvé |
| 3 | Attaquant laissé seul (3a) | `fc8b8e7` → `3eefd3f3`, 40 matchs | 28,8 → 21,8 %, − 7,0 [− 8,6 ; − 5,4], bande ± 1,6 | 10 sur 10 | **gardé** |
| 4 | Hésitation | `9416403c` → `fee27bc2`, 40 matchs | 4,86 → 4,49, − 0,38 [− 0,63 ; − 0,13] : sens inverse | non relus | **sorti** : défaut non retrouvé |
| info | Délai de réaction | 0,4 à 1,0 s attendu au pas du moteur | 0,37 s ± 0,01 ; 0,05 s sur l'image | — | **sorti** : hors de la fourchette écrite, et aucun retard visible à l'image |

- **Le tableau garde deux indicateurs sur quatre** (critère d'arrêt de DEC-258). Aucun seuil n'a été retouché après lecture. Les deux effets sans mesure deviennent la dette D-84.
- **Relecture à la main**, faite par Claude : indicateur 1 tout juste au seuil ; les deux cas refusés sont des joueurs à 35 et 40 m du ballon qui se replacent (proxy déclaré). Indicateur 3 : facile à obtenir, la définition contient déjà l'effet. Indicateur 4 : inutile, il était déjà sorti.
- **Indicateur 4, ce que cela dit et ne dit pas** : là où les allers-retours de **rôle** sont nés (`L164b`), les demi-tours visibles n'ont pas augmenté. Soit ces changements de rôle ne se voient pas à l'écran, soit la sonde ne les voit pas : non tranché. Le rouge de la porte 2 (+ 25,1 %, DEC-254) reste une mesure de rôle.
- **Indicateur 2, cause possible** : la copie `aveugle` a peu changé la course du porteur (il garde le contournement et le risque de perte) mais il a moins lâché le ballon devant un défenseur (61,6 → 55,5 %) : ce défaut provoqué se voit dans la passe, pas dans la direction.
- **Délai de réaction, à garder en mémoire (mesure non validée)** : l'ancien moteur `fc8b8e7` donnait 0,79 s au pas du moteur et 0,47 s sur l'image, contre 0,37 s et 0,04 s pour `3eefd3f3`. « Aucun retard visible » vaut pour les moteurs récents, pas pour l'ancien.
- **Puissance à 100 matchs** (écart type apparié de la validation) : indicateur 1, ± 38 à 63 m, sous la bande de 5 % (77 m) ; indicateur 3, ± 0,45 à 1,0 point, sous la bande de 5 % (1,04 point). La bande de 5 % décide donc, pas le bruit.
- **Moteur d'aujourd'hui, référence du `L195`** (`ecran01-reference-100.json`, graines 0 à 99) : 1 545 m ± 43 de course inutile par match, dont 199 m partis à 2 m ou moins du ballon et 1 222 m sans arrivée au ballon ; 20,8 % ± 0,6 d'attaquants seuls, 13,4 % ± 0,5 hors-jeu exclus. Sans repère réel : aucune donnée de position réelle comparable lue ici.
- **Neutralité** (`ecran01-controles.txt`) : buts égaux au banc `L57b-apres2-100.json` sur 100 matchs sur 100 ; sept moteurs, 15 minutes de jeu chacun, mêmes scores et mêmes tirs avec et sans la sonde. Le script réduit aux deux indicateurs rend les mêmes valeurs que la sonde validée sur 18 matchs sur 18.
- **Durée d'une lecture** : environ 15 min pour 100 matchs à 18 processus, par moteur.

## Vérification demandée par l'expert (24/12/2026, `ecran01-verif-expert.txt`, script `ecran01_verif_expert.py`)

Règle écrite par l'expert avant les matchs : l'indicateur reste si l'effet tient sans les cas douteux, hors de la bande ; sinon il sort. 200 matchs, graines 0 à 39, cinq moteurs ; valeurs sans correction retrouvées à l'identique.

| Question | Sans les cas douteux | Écart apparié [IC 95 %] | Bande | Issue |
|---|---|---|---|---|
| Indicateur 3 sans les attaquants hors-jeu, `fc8b8e7` → `3eefd3f3` | 22,34 → 14,24 % | − 8,10 [− 9,50 ; − 6,70] | ± 1,40 | **reste** |
| Indicateur 1 sans les joueurs qui arrivent à 2 m du ballon dans les 2 s, `fee27bc2` → `fb274824` | 1 709 → 1 206 m | − 504 [− 566 ; − 441] | ± 85 | **reste** |
| Même lecture, départs à 2 m ou moins du ballon | 394 → 128 m | − 265 [− 282 ; − 248] | ± 20 | **reste** |

- Parts dans le moteur d'aujourd'hui : 46,4 % des attaquants seuls sont hors-jeu ; 20,8 % des mètres « inutiles » finissent par une arrivée au ballon (36,9 % de ceux partis à 2 m ou moins).
- Ces deux défauts de lecture n'étaient pas dits au contrat. Deux informations ajoutées au tableau (« sans arrivée », « hors-jeu exclus ») et l'avertissement écrit dans `portes.md` ; les deux indicateurs et leurs seuils ne changent pas (mêmes valeurs sur 100 matchs sur 100).

## Contrat d'origine

- Définition de chaque indicateur en une phrase, dénominateur, sens de la dégradation, bande max(± 5 %, ± 1,96·SE appariée), calcul de puissance.
- Validation par sonde (DEC-185) : défaut connu retrouvé sur l'ancien moteur, au moins dix cas relus à la main dans la trace, catégories atteignables, neutralité (mêmes scores avec et sans la sonde) ; puis relecture par le contrôleur de sonde (DEC-260).
- Repère réel cité quand il est comparable, sinon « sans repère ».
- Extraits de 12 s en aveugle seulement si deux indicateurs se contredisent.

**Blocked by :** rien. **Bloque :** `L195`, `VIS-07`.

## Estimation

3 h : indicateurs 1 et 4 une heure, 2 et 3 une heure, information et commande 30 min, documentation et clôture 30 min. Confiance : moyenne. Temps machine : trois à cinq séries de 100 matchs, environ 10 min chacune.

## Acceptance criteria

- [x] Quatre indicateurs validés, ou retirés avec leur raison
- [x] Une seule commande, un seul tableau, deux moteurs comparés graine par graine
- [x] Moteur d'aujourd'hui mesuré sur les graines 0 à 99, référence du `L195`
- [x] Usage documenté dans `docs/agents/portes.md`

## Comments

- 24/12/2026, Claude : créé (DEC-258).
- 24/12/2026, Claude : contrôleur de sonde `À CORRIGER` (C1 à C7 : passes comptées comme déviations, pause, défauts connus mal choisis, relecture sans seuil), puis `SÉRIE POSSIBLE`, tout corrigé avant la série. 400 matchs, environ 1 h 10 de machine.
- 24/12/2026, Claude : contrôle qualité `REFUSÉ` au premier passage (aucun bug trouvé, tests trop faibles) : cinq tests ajoutés ; `REFUSÉ` au second (valeur et verdict de l'indicateur 3 jamais vérifiés) : deux tests ajoutés, match réel renforcé ; 35 erreurs volontaires du code, toutes détectées. Expert, premier passage : deux vérifications demandées (section ci-dessus) ; second passage : `APPROVED_WITH_RESERVATIONS`, réserve de rédaction A1 (sort du délai de réaction) corrigée, proposition A2 adoptée (lecture de l'indicateur 3, `portes.md`). 300 matchs de plus, 40 min de machine. 13 tests nouveaux ; suite 4 758 passés, 5 ignorés (PC, 6 min 23).
- 24/12/2026, Claude : suite complète en échec avant la clôture sur `test_analyse_estimations.py`, à cause d'une ligne du registre des estimations écrite aux commits précédents ; ligne corrigée, test non modifié.
- 24/12/2026, passage 3 : expert `APPROVED`, aucune anomalie ; contrôle qualité `VALIDÉ` (non bloquant : la commande `jouer` n'a pas de test) ; clôture `VALIDÉ`.
- 24/12/2026, passage 4 : `CLAUDE.md` ajouté à la liste des fichiers revus (oubli signalé par le verrou de commit) ; expert `APPROVED`, aucune anomalie ; clôture `VALIDÉ`.
- Durée réelle : environ 2 h 10 de travail effectif (estimé 3 h, − 28 %), estimée sur l'horloge : une seule sonde lisant l'image remplace la reprise des quatre sondes de départ.
