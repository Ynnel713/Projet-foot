# L100a1: Face-à-face : engagement du gardien et plongeon dans les pieds

**Lot créé le 09/12/2026**, par découpage du `L100` selon le cahier des charges du propriétaire et sa revue du découpage (09/12/2026, recopiés dans le `L100`). Premier lot du face-à-face : le défaut le plus visible (le gardien « traversé » par un attaquant qui conduit tout droit). La faute et le penalty sont au `L100a2`.

**Ce qui existe déjà, lu dans le code (09/12/2026) :**

- Le gardien avance sur la bissectrice en face-à-face (`gardien.FACE_A_FACE`, `03e`, `L35`).
- Il n'est pas un adversaire du duel balle au pied : contournement et crochet l'excluent (`duel.take_on_defender`, `poste != "GK"`).
- Il reste candidat au tacle des joueurs de champ (`match._step_ball`) : Aggression pour la tentative, Tackling pour l'issue ; les gardiens n'ont pas de note Tackling dans les données. Chiffres : diagnostic du `L100`.

**What to build :**

1. **Le gardien entre dans le scoring des gestes du duel** comme un défenseur (contournement `L18a`, crochet `L19`) : à la place de Tackling, One on Ones (issue) et Anticipation (lecture du geste, contexte existant) ; portée du geste contre le gardien plus longue que contre un joueur de champ (il faut le passer avant qu'il plonge).
2. **Engagement du gardien** : distance d'engagement `d_commit` et probabilité d'engagement qui monte à mesure que l'attaquant approche. Rien n'est « à coup sûr ».
3. **Plongeon dans les pieds**, geste propre au gardien, avec ses issues (liste ci-dessous) ; un plongeon raté laisse le gardien au sol (durée au `L37b`).
4. **Le gardien n'intervient plus par le tacle des joueurs de champ** (ni Tackling ni Aggression).
5. **Hors surface** : même logique au pied, sans mains (plongeon au sol, pas de prise : « capté » devient « repoussé ») ; le reste du gardien hors surface est au `L102`.
6. **Machine à états** : `ballon libre → course gardien/attaquant (L101) → contrôle → face-à-face`. Le face-à-face ne s'évalue que si l'attaquant a le ballon.

**Attributs, par rôle (revue du propriétaire, point 3) :**

| Rôle | Attributs |
|---|---|
| distance d'engagement `d_commit` | Positioning, Rushing Out, Decisions, Composure |
| issue du plongeon (gardien) | One on Ones, Reflexes, Agility |
| issue du plongeon (attaquant) | Dribbling, Composure, Agility |
| volume du plongeon (allonge) | Aerial Reach, Agility |
| timing (tardif : faute, au `L100a2`) | Composure, Decisions |
| geste contre le gardien | Dribbling (attaquant) contre One on Ones, lecture par Anticipation (gardien) |

Agility joue déjà dans la rotation (`07f`) et Composure dans le tir : la règle anti double comptage (`docs/CARTE_ATTRIBUTS_V2.md`) est vérifiée avant le code et chaque dérogation est notée ici pour l'expert.

**Issues du face-à-face (8 catégories, mesurées au `L106`) :** capté ; repoussé (axe ou latéral) ; dévié en corner ; faute → penalty (au `L100a2`) ; raté → gardien au sol (`L37b`) ; but ; tir à côté (ou arrêté) ; passe ou feinte ratée.

**Constantes proposées (figées avant le code, délégation du propriétaire du 08/12/2026 ; à confirmer par le diagnostic du `L100` et ajustables une fois, avec justification, après la série avant/après) :**

- Note normalisée `r(x) = (x - 55) / 44`, bornée -1 à 1.
- `d_commit = 2,5 m + 0,8 m x r(Rushing Out) - 0,4 m x r(moyenne Decisions, Composure)` : le gardien qui ose sort plus tôt, le lucide plus tard et mieux ; Positioning réduit la dispersion de `d_commit` (écart type 0,6 m à 11, 0,4 m à 55, 0,2 m à 99), tirée une fois par face-à-face.
- Taux d'engagement : nul au-delà de `d_commit + 1,5 m`, puis monte linéairement jusqu'à 6 par seconde à `d_commit` et en deçà.
- Portée du plongeon : 2,0 m (au lieu de 1,5 m du tacle), + 0,2 m x r(moyenne Aerial Reach, Agility) : le gardien « prend un maximum de place ».
- Chance de gagner le plongeon : courbe de duel partagée, gardien (One on Ones 0,5 ; Reflexes 0,25 ; Agility 0,25) contre attaquant (Dribbling 0,5 ; Composure 0,25 ; Agility 0,25), centrée sur 0,60 à notes égales ; x 0,8 si l'attaquant est encore à plus de 2 m (parti trop tôt, l'attaquant l'évite), x 0,9 s'il est à moins de 0,8 m (trop tard).
- Plongeon gagné, dans la surface : capté 45 %, repoussé dans l'axe 20 %, repoussé latéralement 20 %, dévié en corner 15 %. Hors surface : capté devient repoussé.
- Plongeon raté : l'attaquant garde le ballon, le gardien est au sol 1,5 s (valeur provisoire jusqu'au `L37b`).
- Geste contre le gardien : possible jusqu'à `d_commit + 1,5 m` du gardien (au lieu de 2 m) ; mêmes formules que contre un défenseur, One on Ones à la place de Tackling.
- **Distribution cible des issues** (face-à-face où le gardien est engagé) : capté 15 à 25 % ; repoussé 10 à 20 % ; corner 3 à 8 % ; penalty 5 à 10 % (après le `L100a2`) ; but 30 à 50 % ; tir à côté 10 à 20 % ; passe ou feinte ratée 5 à 15 %. Refus : {80 % arrêt, 20 % but} ou {100 % but}.
- **Conversion cible**, tranchée par le propriétaire le 09/12/2026 : 45 à 50 % quand le gardien est avancé au contact ; 30 à 40 % quand il est sur sa ligne, angle fermé (ce second repère vient de la conversion des « grosses occasions » d'Opta, pas d'une mesure de face-à-face).

**Blocked by :** `L37b` (temps au sol : spec et constantes verrouillées avant ce lot), `L101` (décision du propriétaire du 09/12/2026). Ordre : `L37b` → `L101` → `L100a1` → `L100a2` → `L100b` → `L100c` → `L106` → `L100d`. La durée au sol provisoire ci-dessus est remplacée par celle du `L37b`.

**Lien :** `L100a2` (faute, penalty), `L102` (hors surface), `L93` (déviation, ballon touché d'abord), `L74` (Bravery), `L106` (validation), `L100b`, `L100c`, `L100d`.

**Bloque :** `L100a2`, `L100b`, `L80`, `L84`.

**Dette portée :** D-83, occasions trop faciles (`docs/DETTES.md`, `CAL-BLANC`) : 17,0 % des tirs marquent, contre environ 11 % au réel ; cause déduite, non mesurée. Rendez-vous : porte 3 (`L106`).

**Status:** en cours, état des lieux avant tout code (26/12/2026) ; propriétaire, 26/12/2026 : « Oui, commence par le plongeon dans les pieds » (DEC-298)

**Contrat :** classification **systémique** (le gardien entre dans le duel, les gestes de l'attaquant changent) ; fusion après la porte 3 (`L106`). Critère d'arrêt : à écrire avec la règle, avant le code. **Constantes ci-dessus : proposées, à revalider par le propriétaire avant le code** (figées le 08/12/2026, avant le `L101`, le `L153` et le `L37b`) ; la durée au sol est désormais celle du `L37b` (`gardien.ground_time_s`).

## État des lieux avant le code (jeu inchangé, sonde `l100a1_base.py`)

Le diagnostic du `L100` date du 09/12/2026 ; la définition du face-à-face (`L153`), la sortie (`L101`) et la course ont changé depuis. 100 matchs, graines 3 500 à 3 599 (3 000 à 3 105 déjà prises par `ATT-02b`), PC, 18 processus, environ 16 min, un seul passage. Seules les réponses ci-dessous servent à décider ; le reste est la base « avant » du ticket.

| Question | Mesure | Ce qu'on fera |
|---|---|---|
| **Q1** le défaut existe-t-il toujours ? | gardien traversé à moins de 3 m sans geste contre lui, par match, **avant** tout passage par la ligne de but ; à côté : toutes les traversées, et celles sans aucun porteur collé à la ligne | tout l'intervalle au-dessus de 1 : la règle se prépare ; tout en dessous : retour au propriétaire avant toute règle ; entre les deux : au propriétaire, avec les chiffres |
| **Q2** peut-il attendre que le ballon quitte le pied (question de Fred, DEC-298) ? | engagements attendus « ballon hors du pied, tout porteur », par match | tout au-dessus de 1 : déclencheur possible, à étudier ; tout en dessous : trop rare pour déclencher seul, la distance reste le déclencheur ; entre les deux : Fred |
| **Q3** la règle vaut-elle seulement en face-à-face « seul » ? | part des porteurs venus à 4 m ou moins sans aucun instant de face-à-face pendant leur possession | tout au-dessus de 25 % : la limiter au face-à-face laisserait le défaut, question posée à Fred ; tout en dessous : face-à-face seul ; entre les deux : Fred |
| **Q4** pourquoi hésite-t-il (`L155`) ? | fin des passages d'un seul pas dans l'état « face-à-face », par cause | part « défenseur » (deux causes ensemble) des passages d'un seul pas : tout au-dessus de 50 %, elle se traite avec la règle ; tout en dessous, dette ; entre les deux, Fred |

- **Engagements attendus** : somme du taux écrit au ticket (0 à 4,0 m, 6 par seconde à 2,5 m et moins), gardien moyen, jeu qui ne réagit pas. C'est un ordre de grandeur haut : après un plongeon, la possession finirait.
- **Témoins** (D-83) : tirs, tirs à 16 m ou moins, buts. Jamais des cibles.
- **Gardien traversé** : le porteur, vu devant ou à hauteur du gardien, passe plus près de la ligne que lui (0,5 m), dans le cadre ou plus près que lui du centre du but. Un porteur déjà derrière lui à la prise du ballon (dont des sorties perdues) est compté à part.
- **Contrôle de sonde, premier passage : À CORRIGER** (26/12/2026) : l'ancien compte (profondeur seule) prenait pour « traversé » des porteurs qui longent la ligne de but ou déjà derrière lui, 7 cas sur 19 relus ; graines prises ; Q4 sans intervalle. Corrigé avant la série.
- **Deuxième passage : À CORRIGER**, sur Q1 seulement : elle se décidait sans aucun porteur collé à la ligne, et écartait 8 traversées bien réelles où il se colle **après**. Désormais seules sont écartées celles où il était déjà passé par la ligne (3 sur 19). **Choix fait après avoir vu l'essai, et il change le verdict probable** ; sa raison est l'ordre des faits, pas le chiffre ; le seuil de 1 ne bouge pas. Les trois comptes sont montrés au propriétaire.
- **Défaut du moteur trouvé par le contrôle, hors de la règle du plongeon** : le ballon tenu et le joueur sont arrêtés au bord du terrain (`geometry.clamp_to_pitch`, `match._place_at_foot`). Un attaquant qui passe le gardien et entre dans le but balle au pied ne marque pas et ne sort pas : il reste sur la ligne. Jusqu'à 38 s (graine 9 311, Gouiri). Compté par la sonde : possessions d'au moins 0,5 s et secondes à 0,1 m ou moins de la ligne. Le plongeon ne le corrigerait pas et le cacherait en partie. À soumettre au propriétaire avec le résultat.
- **Essai de l'outil rejoué** (12 matchs, graines 9 300 à 9 311, `L100a1-pilote.log`, exclu) : Q1 1,33 (16 cas), toutes les traversées 1,58 (19), sans aucun collé 0,67 (8), ancien compte 2,92 (2,6 au `L100`) ; Q2 0,63 [0,35 ; 0,92] ; Q3 53 % [40 ; 64] ; Q4 78 % [68 ; 89] ; porteurs collés 2,50 par match [1,83 ; 3,33]. Passages d'un seul pas 3,08 par match et 17,6 % (3,75 et 17,2 % au `L153`). Empreintes égales avec et sans sonde, 6 sur 6 (`L100a1-neutre.log`). Seuils écrits après cet essai, choisis sur ce qui se voit à l'écran ; ils n'ont pas bougé quand la définition de Q1 a changé.
- **Puissance** à 100 matchs (demi-largeurs de l'essai divisées par 2,9) : Q1 ± 0,23 ; Q2 ± 0,1 ; Q3 ± 4 points ; Q4 ± 4 points.
- **À savoir** : une touche trop longue interceptée ferme la possession, Q2 est un peu sous-estimée. Q3 est prudente : un seul instant de face-à-face, même loin du gardien, classe la possession « en face-à-face ». Q1 à Q4 ne valident aucune constante.
- **Limites** : 9 affiches différentes ; le jeu ne réagit pas ; « geste » = contournement ou crochet visant le gardien (exclu aujourd'hui, donc toujours 0).

### Résultat (26/12/2026, 100 matchs, graines 3 500 à 3 599, PC, `L100a1-base.log`, sonde acceptée au troisième passage)

| Question | Résultat | Suite |
|---|---|---|
| **Q1** gardien traversé, sans geste | 1,93 par match [1,66 ; 2,20] ; toutes les traversées 2,11 ; sans aucun collé 1,11 [0,90 ; 1,34] | tout au-dessus de 1 : la règle se prépare. Le compte sans aucun collé, lui, serait « entre les deux » |
| **Q2** ballon hors du pied | 0,87 engagement par match [0,71 ; 1,05] | entre les deux, de peu : Fred |
| **Q3** jamais en face-à-face, à 4 m ou moins | 48,0 % [43,8 ; 51,9] | tout au-dessus de 25 % : Fred |
| **Q4** hésitation due à un défenseur | 61,1 % [55,9 ; 66,0] de 3,32 passages d'un seul pas par match | tout au-dessus de 50 % : se traite avec la règle |

- Engagements attendus, taux du ticket, jeu qui ne réagit pas : 2,57 par match en face-à-face seul, 6,78 pour tout porteur (homme) ; 6,94 à la distance du ballon.
- Porteur à 4 m ou moins : 8,17 par match, 14,7 s ; un défenseur à moins de 2 m de lui les trois quarts du temps.
- Face-à-face francs : 6,56 par match, 20,1 % de buts.
- **Porteur collé à la ligne de but** : 2,24 possessions par match [1,89 ; 2,61], 5,6 s par match ; durée médiane 1,8 s, plus longue 11,6 s ; 1,02 par match finissent à 3,7 m ou moins du centre du but. 82 des 193 traversées finissent ainsi.
- Témoins (D-83) : 34,2 tirs, 21,1 à 16 m ou moins, 5,66 buts, 16,6 % de buts par tir.

## Avis de Fred après l'état des lieux (26/12/2026, niveau 3, chaque point à soumettre au propriétaire)

**A. Ligne de but d'abord, dans un ticket à part** (confiance élevée). Systémique par la cause (`geometry.clamp_to_pitch`, touches comprises), fusion après la porte 3 ; Q1 et la base sont à remesurer ensuite.
- Règle proposée : ballon tenu qui franchit la ligne entre les poteaux : but ; ailleurs, touche, corner ou sortie de but, comme une passe. Aucune constante. Le porteur paie dans son choix le vrai prix d'une conduite dehors (`decision.dribble_options` vise aujourd'hui dehors sans rien risquer).
- Avant le code, jeu inchangé : franchissements par match et par ligne, « ballon poussé » séparé de « ballon posé au pied » (un receveur arrêté au bord ne doit pas sortir le ballon). Beaucoup de « posés » : retour à Fred.
- Hausse des buts écrite avant la série, comptée à part, jamais compensée ailleurs ; D-83 lue sur les buts par tir.

**B. Plongeon.** Points B1 à B6 à soumettre au propriétaire, un par un ; les puces suivantes sont les critères d'avant et d'après le code.
- B1. **Déclencheur** : le gardien plonge dès que le ballon passe à sa portée (réaction, plongeon et portée existants), une seule tentative par confrontation. Le ballon hors du pied n'est pas une condition.
- B2. **Qui** : tout porteur adverse, seul ou non ; il laisse faire un défenseur qui toucherait le ballon avant lui.
- B3. **Hésitation** : réglée en partie seulement ; sans baisse établie, dette, pas de seconde version.
- B4. **Constantes du 08/12/2026 : toutes retirées**, remplacées par des grandeurs du moteur : temps d'arrivée, portée, courbe et suite du tacle, temps au sol du `L37b`, Handling pour la prise.
- B5. **Issue** : One on Ones contre Dribbling, seuls. One on Ones sort de la portée du plongeon (déjà lu dans la portée debout) ; Agility sort de l'issue (trois effets cumulés) et garde la vitesse du plongeon et le temps au sol ; Reflexes par la réaction. Rushing Out, Decisions, Positioning, Aerial Reach, Composure : hors du plongeon.
- B6. **Découpage** : (1) ligne de but ; (2) `L100a1`, plongeon et fin du tacle du gardien ; (3) gestes de l'attaquant contre le gardien, sa propre série, avant la porte 3.
- **Avant le code** : règle jouée en ombre, 100 matchs, après le ticket de la ligne de but. Part des traversées où il aurait plongé avant d'être passé : tout au-dessus de 50 %, on code ; tout en dessous, non ; entre les deux, au propriétaire.
- **Après le code** : traversées sans plongeon ni geste sous 1 par match ; aucune issue au-dessus de 80 % ; One on Ones 85 gagne plus de plongeons que 60 ; gains du `L101`, batterie et `ECRAN-01` gardés. Un critère manqué : retrait.
- Non vérifié : affichage à l'écran d'un plongeon hors tir et d'un gardien au sol.

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 25 min |
| Développement | 1 h 30 |
| Tests | 40 min |
| Intégration et vérifications | 40 min |
| **Total** | **3 h 15** |

Confiance : moyenne (point délicat : plongeon et gestes contre le gardien sans casser les sorties du `L35`). Temps machine à part : série avant/après de 100 matchs (environ 10 min chacune, PC), suite complète.

## Acceptance criteria

- [ ] Constantes ci-dessus confirmées par le diagnostic du `L100`, dérogations à la règle anti double comptage notées
- [ ] Scène : porteur seul qui conduit droit sur le gardien : issues variées sur 1 000 tirages, aucune issue certaine ; avec un geste, réussite selon Dribbling contre One on Ones
- [ ] Le gardien n'utilise plus Tackling ni Aggression pour intervenir sur le porteur (test)
- [ ] En match (100 matchs, PC, avant/après) : les 8 métriques du `L106` ; distribution des issues dans la cible, ni {80 % arrêt, 20 % but} ni {100 % but} ; plus de gardien dépassé de près sans geste ; buts dans le bruit ou écart expliqué
- [ ] Le gardien qui hésite au face-à-face (un pas puis retour, environ 4 par match) et le gardien en mouvement au tir font partie des issues mesurées ; si la cause est le défenseur qui entre et sort de la zone de gêne, elle se corrige dans ce lot (constat du `L155`, fusionné le 17/12/2026, DEC-085)
- [ ] D-83 rapportée avant/après, en témoin et jamais en cible (règle d'or) : buts par tir, nombre de tirs, part des tirs de près (16 m), face-à-face par match ; dette relue et son statut écrit dans `docs/DETTES.md`
- [ ] Déterminisme à graine fixée (deux exécutions, PC) ; suite complète passée

## Comments

**Reçu du `L201` (26/12/2026, DEC-299 et DEC-300)** : base à remesurer sur le moteur du `L201`. À montrer : baisse établie de la part des entrées en conduite où le ballon passe à portée d'un gardien debout sans geste (73,3 % [68,0 ; 78,9], `L201-serie3-200.log`). `decision.goal_entry` ignore l'allonge du gardien : le choix de l'attaquant et le plongeon devront lire la même loi. Le `L201` ne fusionne pas dans `main` sans ce ticket.
