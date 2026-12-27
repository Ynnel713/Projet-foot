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

**Status:** livré (27/12/2026), validé expert + QC ; propriétaire, 26/12/2026 : « Oui, commence par le plongeon dans les pieds » (DEC-298)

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

## Règle fixée avant l'ombre (27/12/2026, cloud, DEC-303)

**Délégation**, texte transmis par la session Claude d'origine, que cette session n'a pas reçu directement du propriétaire : « enchaine les tickets automatiquement. Considere que je valide automatiquement les recommandations des experts donc enchaine sans me solliciter dans l'ordre logique des tickets, le 1er est plongeon gardien je crois. » (27/12/2026). B1 à B6 et les points ci-dessous sont donc **appliqués sous délégation**, à lui signaler ; un verdict négatif n'est pas une recommandation. Non couverts : fusion dans `main`, rustine, téléchargement externe.

**Second avis de Fred** (niveau 3, confiance moyenne), qui corrige le premier après lecture du code :
- B1 : « une seule tentative par confrontation » n'existe pas dans le code ; il **retente une fois relevé**. Élan nul dans la portée (elle part de sa place actuelle).
- B2 : aucun calcul pour le défenseur, l'ordre des contacts suffit (`_touch_intercepted` passe d'abord).
- B4 : la prise vient de Handling, pas de la part propre du tacle (elle ferait décider One on Ones de la prise).
- B5 : One on Ones contre Dribbling gardé ; Dribbling joue déjà sur la longueur de touche et la perte en conduite : cumul mesuré dans l'ombre.

**La règle**, sans constante neuve, après `_touch_intercepted`, avant la sortie du ballon et le tacle :
1. Rien si le porteur est un gardien, ballon en main ou sur coup franc, si le gardien ne peut pas toucher le ballon (`portee.can_touch_from_s`), ou si le porteur s'éloigne du but (moitié sans constante de `gardien.shooter_arms`).
2. Contact au premier instant du pas où le ballon est dans `shooting.keeper_reach_m` (`keeper_profile` hors face-à-face). Temps écoulé depuis la touche en cours ou depuis son relevé, le plus tardif ; sans touche (contrôle, rotation) : 0, portée debout.
3. Gagné selon `duel_probability(One on Ones, Dribbling)`, 0,50 à notes égales, sans facteur d'approche du tacle.
4. Gagné, mains permises : capté avec la part `save_shares(0, …, Handling)`, puis `fumbles`. Sinon, ou hors surface : repoussé (`_ball_won_at_contact`, ballon contré). La part captée (0,70 à Handling 60) est **celle du tir facile, sans repère réel pour ce geste** (question de niveau 3).
5. Au sol (`ground_time_s`) sauf ballon capté. Raté : le porteur garde le ballon, sans contact subi (faute au `L100a2`).
6. Le gardien sort des candidats au tacle, debout et glissé. Événement propre au journal (« plongeon »).
7. Choix du porteur inchangé ici (lot des gestes, B6) : il ignore encore le plongeon, le gain mesuré sera donc probablement trop beau.

### Ombre et base du cloud (jeu inchangé, sonde `l100a1_ombre.py`), critères écrits avant l'essai et la série

100 matchs, graines 4 600 à 4 699, une seule passe pour la base et l'ombre ; elle servira d'« avant » apparié si la sonde ne change pas. Essai sur graines exclues 9 300 à 9 311.

| Critère | Tout au-dessus de 50 % | Tout en dessous | Entre les deux |
|---|---|---|---|
| **T** : traversées sans geste où il aurait plongé avant | on code | on ne code pas | arrêt, propriétaire (hors délégation) |
| **E** : premiers plongeons d'une possession sans traversée, entrée dans le but ni tir ensuite | arrêt, propriétaire | tenu | affiché, ne bloque pas |

- Intervalle à 95 % par rééchantillonnage des matchs. Aucun match ajouté, aucun seuil bougé.
- **Traversée** : le porteur **ou le ballon tenu**, d'abord devant le gardien, passe derrière lui (0,5 m) à moins de 3 m, dans le cadre ou plus près du centre du but ; entrée dans le but à moins de 3 m comprise. Q1, ancienne définition, à côté.
- T élevé ne prouve pas que la règle est bonne (portée 2,8 m, seuil 3 m) : elle atteint le défaut, c'est tout.
- Annexes, sans verdict : K3 C, plongeons (distance, face-à-face, hors surface, défenseur proche, ballon loin du pied, temps écoulé), touches rejouées avant leur fin, tiers de Dribbling, tacles et prises actuels du gardien, ballons attendus gagnés, tirs et entrées qui suivent (baisse attendue, jamais visée).

### Critères d'arrêt après le code (un manqué : retrait, pas de seconde version)

Traversées sans plongeon ni geste sous 1 par match (lecture ci-dessous) ; K3 C en baisse établie (DEC-300) ; aucune issue (capté, relâché, repoussé, raté) au-dessus de 80 % ; One on Ones 85 gagne plus de plongeons que 60 ; gains du `L101`, batterie et `ECRAN-01` gardés.

**Lecture du premier critère**, fixée avant la série de base (27/12/2026, demande du contrôleur) : la définition est celle de **Q1**, celle qui existait quand Fred a écrit le seuil ; la traversée de l'ombre, plus large, est affichée à côté. Un gardien encore au sol après un plongeon n'est pas « passif » (comme pour K3 C) : ce cas est exclu du compte qui décide et affiché. Tout l'intervalle sous 1 : tenu ; tout au-dessus : manqué ; entre les deux : incertain, propriétaire.

### Essai et contrôle de sonde (27/12/2026)

- **Effet attendu à l'écran** : l'attaquant qui passe à portée du gardien le voit se jeter ; un plongeon sur deux à notes égales lui prend le ballon.
- **Essai**, 12 matchs, graines 9 300 à 9 311, exclus (`L100a1-ombre-essai.log`) : traversées 2,75 par match [1,92 ; 3,75] ; T 72,7 % [53,6 ; 89,3] ; E 17,1 % [7,1 ; 22,9] ; premiers plongeons 3,42 ; portée debout seule dans 80 % d'entre eux ; 66 % des touches rejouées avant leur fin (l'horloge repart). Chiffres connus retrouvés dans leur ordre de grandeur (PC entre parenthèses) : Q1 1,58 (1,93), K3 C 58 % (73), buts balle au pied 2,00 (1,58).
- **Neutralité** : empreintes égales avec et sans sonde, 4 matchs entiers sur 4 (`L100a1-ombre-neutre.log`).
- **Puissance** à 100 matchs : T ± 6 points, E ± 3 points, traversées ± 0,32 par match.
- **Contrôle : À CORRIGER, trois points, tous repris avant la série** : gardien au sol relevé à la traversée ; lecture du premier critère ; ce paragraphe. T et E recomptés sans la sonde par le contrôleur sur 2 matchs (9 303 et 9 309) : 17 possessions sur 17, mêmes instants. Révision et empreinte du moteur ajoutées au relevé.
- **À savoir** : quand une touche est rejouée dans le pas, le temps écoulé repart de 0 pour tout le pas ; **le code devra lire la même horloge**. Un porteur déjà derrière le gardien à la prise n'est jamais « traversé ». E écarte aussi une traversée antérieure au plongeon.
- Tranches de 50 au lieu de 25 (`poste-cloud.md`) : chaque match est écrit aussitôt, la mémoire ne s'accumule pas.

### Résultat de l'ombre et base du cloud (27/12/2026, 100 matchs, graines 4 600 à 4 699, moteur `fea2bd8`, `L100a1-ombre-base.log`)

| Critère | Mesure | Verdict |
|---|---|---|
| **T** | 81,9 % [76,6 ; 86,8] | tout au-dessus de 50 % : **on code** |
| **E** | 24,6 % [19,4 ; 30,1] | tout en dessous : **tenu** |

- **« Avant » des critères d'arrêt** : traversées Q1 sans geste 1,34 par match [1,11 ; 1,58] ; K3 C 74,3 % [65,3 ; 82,9] ; entrées en conduite 1,05 ; buts balle au pied 1,66 [1,38 ; 1,98].
- **Plongeons attendus** : 3,09 par match pour le premier de chaque possession ; un défenseur est à 1,5 m ou moins du porteur dans 64 % des cas ; portée debout seule dans 78 % ; hors de la surface dans 8 %.
- **Dribbling** : chance moyenne du gardien 62 % sous 70 de Dribbling, 37 % à 70 et plus.
- **Témoins** : 32,3 tirs, 6,29 buts, 19,5 % de buts par tir, 15,6 face-à-face (5,4 francs) par match.
- **Hésitation du face-à-face (Q4, constat du `L155`)** : 3,27 passages d'un seul pas par match (20 % des passages). La fin vient d'un défenseur dans 60 % des cas [55 ; 65].
- **Incident** : le conteneur a redémarré pendant la seconde tranche. Les 92 matchs écrits étaient intacts ; les 8 manquants ont été rejoués avec la même sonde et le même moteur.

**Suite complète de départ** (autre session cloud, `fea2bd8`) : 5 297 passés, 2 échoués, 23 min 37. Les deux échecs (`test_sonde_gardien`, `test_sonde_profils`) reproduits ici : la graine choisie sur le PC donne sous Linux un match sans l'événement attendu. À corriger dans ce ticket, après le code, sans retirer de vérification.

## Code (27/12/2026, cloud)

- `match._dive_contact` (quand et où il atteint le ballon) et `match._keeper_dive` (issue), appelés par `match._step_ball` après `_touch_intercepted`, avant la sortie du ballon et le tacle ; `gardien.not_leaving_goal`, moitié sans constante de `shooter_arms`, partagée ; événement `trace.PLONGEON` (joueur : le gardien ; autre : le porteur ; détail : raté, repoussé, relâché, capté).
- Le gardien sort des candidats au tacle, debout et glissé.
- **Aucune constante produit.** `_DIVE_SAMPLES` = 5 points par pas (0,02 s) : précision du calcul, la même que la sonde de l'ombre.
- Ballon repoussé : `_ball_won_at_contact`, comme un ballon contré par un tacle, porteur déséquilibré compris ; pas de « tacle contré » au journal.
- Plongeon raté sans sortie du ballon : le pas (0,1 s) s'arrête là, ni tacle d'un défenseur ni décision du porteur ; tout reprend au pas suivant (gardé par un test).
- Ballon capté : comme un tir capté, le gardien est posé au point de contact (jusqu'à 2,8 m en un pas, sans animation) : même limite connue que l'arrêt (`_keeper_save`).
- `scripts/v2_chain.py` lit le plongeon : gagné, il donne le ballon à l'équipe du gardien ; raté, l'attaque continue.
- Scène du ticket, 1 000 tirages, notes égales (70) : raté 50,0 %, capté 36,9 %, repoussé 12,1 %, relâché 1,0 %.
- **Tests** : 21 nouveaux (`tests/test_v2engine_plongeon_gardien.py`), 2 dans `tests/test_v2_chain.py`. Quatre tests de sonde dépendaient d'une graine qui, sur ce moteur ou sous Linux, ne montre plus l'événement cherché (tir, lancer, tacle gagné, geste) : ils cherchent maintenant la première graine qui le montre, vérifient chaque match essayé, et échouent si aucune ne le montre. Aucune vérification retirée.

## Test de légitimité de la constante de calcul (`docs/AUTHORED_RULES.md`, section 2)

`match._DIVE_SAMPLES` = 5 points par pas.

- **(a) Type** : constante de calcul ; ni `authored`, ni constante physique (b et c sans objet).
- **(d) Ablation** : 200 points au lieu de 5, 20 000 situations tirées au hasard (`l100a1_points.py`, `L100a1-points.log`) : aucune décision différente, point de contact à 0,018 m en moyenne, 0,193 m au plus. Gardé par un test.
- **(e) Contradiction** : aucune, portée et temps écoulé suivent la loi de l'arrêt.

## Mesures d'après le code : lectures écrites avant les séries (27/12/2026)

Tout se joue dans le cloud, 4 processus, les deux moteurs. « Avant » : `fea2bd8`. Un critère d'arrêt manqué : retrait du code, pas de seconde version.

| Série | Matchs | Lecture |
|---|---|---|
| **A**, sonde `l100a1_ombre.py` (inchangée), `l100a1_comparer.py` | 100, graines 4 600 à 4 699, « après » apparié à la base | critères d'arrêt 1 à 3 |
| **B**, `l100a1_notes.py`, un gardien à 85 de One on Ones, l'autre à 60, camps alternés | 40, graines 4 700 à 4 739 | critère 4 |
| **C**, `l100a1_trois_releves.py` : banc, `ECRAN-01` et sonde du `L101` sur les mêmes matchs | 100 par moteur, graines 0 à 99 | batterie, effet à l'écran, gains du `L101` |
| **D**, banc seul, révisions de référence des gardes de dettes (DEC-304) | 100 par révision, graines 0 à 99 | gardes des dettes |

1. **Traversées** (Q1, sans plongeon, geste ni gardien au sol) : tout l'intervalle sous 1 par match : tenu ; tout au-dessus : manqué ; entre les deux : incertain, propriétaire. Un plongeon raté exclut toute traversée suivante du même porteur, même gardien relevé ; « au sol » compte aussi un arrêt ou un plongeon sur un autre porteur.
2. **K3 C** : tout l'intervalle de l'écart sous 0 : tenu ; sinon manqué. Plongeon raté au pas même de l'entrée : c'est un geste ; gagné : l'entrée n'a pas eu lieu, elle n'est pas comptée. **Puissance** : écart à ± 18 points s'il reste 40 entrées, donc une baisse d'au moins 25 à 30 points est visible ; en dessous, un « manqué » peut venir du manque de cas, mais la suite reste le retrait.
3. **Issues** : aucune part au-dessus de 80 % (la part mesurée ; l'intervalle est affiché).
4. **One on Ones** : tout l'intervalle de l'écart (85 moins 60) au-dessus de 0 : tenu ; tout en dessous : manqué ; entre les deux : incertain, propriétaire. **Puissance** : écart attendu 29 points (69 contre 40 %), à ± 12 à 15 points ; 91 à 97 %.
5. **Gains du `L101`** (série C). Lignes qui décident : « B gardé » (K1, l'intervalle seul), « G1, perdues, sorties d'au moins 1 m » et « G3, demi-tours » (dégradation établie **et** hors de la bande DEC-155 ; le mot ALERTE de l'outil ne lit que la bande). Les autres lignes sont rapportées. Dégradation : un rejeu sur les graines 100 à 199 ; confirmée, retrait. « Tenu » veut dire « pas de forte perte établie » : visibles à 80 %, une perte d'environ 29 points sur K1, un doublement de G1 ou de G3.
6. **Batterie et `ECRAN-01`** (série C) : bande max(± 5 %, ± 1,96·SE appariée) ; alerte : rejeu sur les graines 100 à 199, puis propriétaire. Une baisse des buts, des tirs ou des face-à-face est rapportée, jamais visée.
7. **Gardes des dettes** (série D) : ballons libres disputés contre `fb274824` ; course rapide des DC et des MDC contre `6d52f4a0`. Bande max(± 5 %, ± 1,96·SE), dans les deux sens ; plafond des DC 435 m, valeur du PC. Sortie : rejeu 100 à 199, puis propriétaire. Les trois clés sont lues aussi contre `fea2bd8`, pour ne pas attribuer au plongeon un effet du `L164d`, du `L101` ou du `L201`.
- **Témoins** : tirs, buts, buts par tir (D-83), issue des face-à-face francs. **Baisse des buts balle au pied attendue** : le `L201` les avait gardés jusqu'à ce plongeon (DEC-300).
- « Ballon pris par le gardien », dans l'issue des face-à-face, comprend les plongeons repoussés, que l'attaquant peut reprendre.
- **Hésitation (B3)** : baisse établie des passages d'un seul pas, par match, sinon dette, sans seconde version.
- Contre la porte 1 : non lue ici, sa référence n'a pas encore été rejouée dans le cloud (à faire avant la porte 3).

**Contrôle de sonde, À CORRIGER, points repris avant toute série** : entrée fantôme au pas d'un plongeon gagné (environ 1 pour 100 matchs, dans le sens attendu) ; moteur écrit et vérifié dans chaque dossier de relevés ; contrôle d'un match par moteur ; lectures et puissances ci-dessus. Le contrôleur a dit ne pas avoir besoin d'un nouveau passage si ces points sont faits ainsi. La sonde de l'ombre n'a pas changé ; `scripts/diagnostic_face_a_face.py`, qu'elle utilise, lit en plus le plongeon, sans effet sur l'« avant ». Validation : 16 premiers plongeons attendus sur 16 réels au même instant (`L100a1-egalite.log`) ; empreintes égales avec et sans sonde, 4 sur 4 ; trois relevés communs identiques à ceux des outils séparés (graine 9 300).

**Séries jouées sur GitHub Actions** (propriétaire, 27/12/2026 : « Oui, mets en place les séries sur GitHub Actions », puis « Oui, applique l'exception et envoie l'essai ») : série C « avant » et série D, branche `mesure/L100a1`, 300 matchs en 34 min. Preuve d'égalité avec le poste cloud : 8 matchs du nouveau moteur joués des deux côtés, les trois relevés identiques hors temps de calcul et nom de dossier.

**Rejeu du critère 5, lecture écrite avant la série (27/12/2026).** Graines 0 à 99 : « G1, perdues, sorties d'au moins 1 m » 0,09 → 0,19 par match, écart + 0,10 [+ 0,02 ; + 0,19], bande 0,09 : dégradation établie et hors bande. Rejeu des deux moteurs sur les graines 100 à 199, **cette ligne seule**, même règle : dégradation établie (intervalle entier au-dessus de 0) **et** écart hors de la bande : confirmée, le code est retiré ; sinon : non confirmée, critère tenu, et l'écart des 200 matchs réunis est rapporté. Les deux autres lignes décisives (K1, G3) étaient tenues et ne se rejouent pas.

### Résultats (27/12/2026, moteur `ccf049bb25c479fe`, cloud)

| Critère | Avant | Après | Verdict |
|---|---|---|---|
| 1. Traversées Q1 sans geste, par match | 1,34 | 0,25 [0,16 ; 0,36] | **tenu** |
| 2. K3 C, gardien passif à portée | 74,3 % | 2,2 %, écart − 72 points [− 81 ; − 63] | **tenu** |
| 3. Issues de 362 plongeons (3,62 par match) | — | raté 49,7 %, capté 31,5 %, repoussé 18,0 %, relâché 0,8 % | **tenu** |
| 4. One on Ones 85 contre 60, plongeons gagnés | — | 69,3 % (88) contre 38,2 % (68), + 31 points [+ 13 ; + 49] | **tenu** |
| 5. Gains du `L101`, graines 0 à 99 | K1 76,9 % ; G1 0,09 ; G3 0,06 | 65,0 %, écart [− 30 ; + 7] ; **0,19, écart + 0,10 [+ 0,02 ; + 0,19]** ; 0,07 | G1 : alerte, rejouée |
| 5. Rejeu, graines 100 à 199, G1 seul | 0,18 | 0,20, écart + 0,02 [− 0,09 ; + 0,13] | alerte **non confirmée : tenu** |
| 6. Batterie et `ECRAN-01` | | 0 alerte sur 12, deux indicateurs dans la bande ; de même sur les graines 100 à 199 | **tenu** |
| 7. Gardes des dettes | | ballons libres 126,2 → 122,1 ; DC 422,6 → 410,6 m ; MDC 694,2 → 688,5 m | **dans la bande** |

- **200 matchs réunis** : G1 0,14 → 0,20, écart + 0,06 [− 0,01 ; + 0,13], pour une bande de 0,07 : hausse possible, non établie. K1 72,6 → 65,4 %, écart − 7 points [− 20 ; + 5], non établi. À relire à la porte 3.
- **Témoins** (sonde de l'ombre, 100 matchs) : tirs 32,3 → 32,2 ; buts 6,29 → 5,87, non établi ; buts par tir 19,5 → 18,2 %, non établi ; hors buts balle au pied 14,3 → 15,7 %, non établi. Banc, 200 matchs : buts 6,95 → 5,70, − 1,25 [− 1,67 ; − 0,84], établi. Entrées en conduite dans le but 1,05 → 0,46 ; buts balle au pied 1,66 → 0,81 : la baisse attendue par la DEC-300.
- **Ballon touché par le gardien puis repris par l'adversaire** (réserve A1 de l'expert) : graines 0 à 99, 1,94 → 2,16 par match, dans la bande ; graines 100 à 199, 1,78 → 2,43, + 0,65 [+ 0,30 ; + 1,01], bande 0,36, **alerte** ; 200 réunis, 1,86 → 2,29, + 0,43 [+ 0,17 ; + 0,69], bande 0,26, **hausse établie, hors bande**. Une partie des ballons repoussés revient à l'attaque. Ligne non décisive selon la lecture écrite avant la série ; **dette D-111**.
- **Tirs, banc, 200 matchs** : 33,40 → 32,53, − 0,87 [− 1,71 ; − 0,02] : légère baisse établie.
- **Reflexes (D-95)** : non traitée ici ; la lecture des tirs par distance (D-83 et D-95) n'a pas été faite.
- **Face-à-face francs** (5,4 → 5,1 par match) : ballon pris par le gardien 0,9 → 12,1 % ; tir manqué ou arrêté 39,8 → 32,3 % ; tir et but 15,8 → 17,6 %, non établi ; passe 16,4 → 17,4 %.
- **Hésitation (B3)** : 3,27 → 3,04 passages d'un seul pas, écart [− 0,68 ; + 0,22] : pas de baisse établie, **dette D-109**.
- **Ce que l'attaquant n'a pas appris** : `decision.goal_entry` ignore toujours l'allonge du gardien (reçu du `L201`) ; il entre dans le duel sans prévoir le plongeon : **dette D-110**, portée par le `L100c`.
- **Contrôle « attribut 99 contre 11 »**, 32 graines : 2 passés (`L100a1-attribut-99-11.txt`).
- **Déterminisme** : 8 matchs entiers joués deux fois, sur le poste et sur GitHub : trois relevés identiques (`L100a1-egalite.log`).

Relevés : `L100a1-comparaison.log` (critères 1 à 3, témoins, hésitation), `L100a1-notes.log`, `L100a1-l101.log`, `L100a1-l101-rejeu.log`, `L100a1-l101-200.log`, `L100a1-batterie.log`, `L100a1-batterie-rejeu.log`, `L100a1-ecran.log`, `L100a1-ecran-rejeu.log`, `L100a1-gardes.log`.

- **Suite complète** (cloud, moteur définitif) : 5 328 passés, 0 échoué, 0 ignoré ; puis 14 tests ajoutés à la revue et les cinq fichiers de tests touchés rejoués entiers, moteur inchangé : 5 342.

**Outillage livré avec ce ticket** (DEC-305) : `scripts/serie_github.py`, `.github/workflows/series.yml`, `tests/test_serie_github.py`, exception du verrou `mesure/…` avec 16 scénarios (`test-verrou.sh` : 63 réussis, 0 échoué).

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

- [x] Constantes : toutes retirées (B4, DEC-303), aucune constante produit ; double comptage : registre des couches et carte des attributs, contrôle « 99 contre 11 »
- [x] Scène : porteur seul qui conduit droit sur le gardien : issues variées sur 1 000 tirages, aucune issue certaine. Gestes de l'attaquant contre le gardien : hors de ce ticket (B6, DEC-303)
- [x] Le gardien n'utilise plus Tackling ni Aggression pour intervenir sur le porteur (test)
- [x] En match (100 matchs, cloud, avant/après), mesuré par les critères d'arrêt de la DEC-303 à la place des 8 métriques, qui restent au `L106` (penalty, gestes et angle n'existent pas encore) : aucune issue au-dessus de 80 % ; cible du 08/12/2026 (capté 15 à 25 %, but 30 à 50 %) **non lue**, reportée au `L106` ; plus de gardien dépassé de près sans geste ; buts dans le bruit ou écart expliqué
- [x] Mesuré, non corrigé (dette D-109) : le gardien qui hésite au face-à-face (un pas puis retour, environ 4 par match) et le gardien en mouvement au tir font partie des issues mesurées ; si la cause est le défenseur qui entre et sort de la zone de gêne, elle se corrige dans ce lot (constat du `L155`, fusionné le 17/12/2026, DEC-085)
- [x] D-83 rapportée avant/après, en témoin et jamais en cible (règle d'or) : buts par tir, nombre de tirs, part des tirs de près (16 m), face-à-face par match ; dette relue et son statut écrit dans `docs/DETTES.md`
- [x] Déterminisme à graine fixée (deux exécutions, cloud) ; suite complète passée : 5 328 passés, 0 échoué, 0 ignoré (cloud, 12 paquets, 49 min)

## Comments

**Passage 1 de la clôture (27/12/2026).** Expert : `APPROVED_WITH_RESERVATIONS`. Contrôle qualité : `REFUSÉ`, aucun bug du moteur, tests incomplets. Aucune décision de clôture.

Réserves de fond, soumises au propriétaire une par une le 27/12/2026 :
- **A1**, ballons repoussés rendus à l'attaque (1,86 → 2,29 par match) : position de Claude, dette sans réglage ; propriétaire : « J'accepte la dette » (D-111, relue à la porte 3).
- **A2**, Reflexes (D-95) non traitée : position de Claude, report au `L106` ; propriétaire : « J'accepte le report ».
- **A3**, règle B1 à B6 appliquée sous une délégation reçue indirectement : règle présentée en mots simples ; propriétaire : « Je valide la règle ».

Réserves de rédaction A4 (cible du 08/12/2026 non lue) et A5 (relevés non joints) : corrigées, `L100a1-egalite.log` ajouté.

Contrôle qualité, points repris : garde du coup franc testée (retirée exprès, un test échoue) ; test du lancer et test des tirs rétablis (la graine 11 est toujours jouée) ; tests ajoutés pour le plongeon dans `diagnostic_face_a_face.py`, l'équipe sans gardien et le pas d'un plongeon raté ; exclusion du tacle testée sur le ballon ; outil des séries : journal coupé, fichier manquant et contenus différents sous un même nom refusés ; vérifié sur GitHub (branche `mesure/L100a1-outil2` ; un premier essai, `mesure/L100a1-outil`, a échoué parce que chaque lot écrit le même fichier de révision, corrigé). `v2engine/` n'a pas changé.

**Passage 2 (27/12/2026).** Expert : `APPROVED`, sans réserve. Contrôle qualité : `REFUSÉ` : les neuf points du premier passage sont levés, aucun bug du moteur, mais le test de la chaîne (`v2_chain`) passait sans la garde qu'il annonçait. Aucune décision de clôture. Repris : `test_whose_dive_gives_the_ball_to_whom`, touche d'un autre porteur, fichier manquant dans le journal. Dix-sept gardes du code retirées une à une dans une copie jetable : seize faisaient échouer un test ; la dernière (porteur qui s'éloigne du but) non, son test est refait avec un témoin et la garde.

**Passage 3 (27/12/2026).** Contrôle qualité : `VALIDÉ` (remarque non bloquante : les gardes de `fetch`, outil de mesure, sans test). Expert : `APPROVED`, sans réserve. Clôture : `VALIDÉ`. Fusion après la porte 3, avec le `L201`, sur GO du propriétaire.

**Reçu du `L201` (26/12/2026, DEC-299 et DEC-300)** : base à remesurer sur le moteur du `L201`. À montrer : baisse établie de la part des entrées en conduite où le ballon passe à portée d'un gardien debout sans geste (73,3 % [68,0 ; 78,9], `L201-serie3-200.log`). `decision.goal_entry` ignore l'allonge du gardien : le choix de l'attaquant et le plongeon devront lire la même loi. Le `L201` ne fusionne pas dans `main` sans ce ticket.
