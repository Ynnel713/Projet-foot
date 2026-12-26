# L187a: Gêne = temps d'arrivée, étape 1 : la mesure

**Status:** livré (26/12/2026), validé expert + QC (lancé le 26/12/2026) ; phase 3, après le `L164d` ; premier des deux tickets du `L187`

**Autorisation :** délégation du propriétaire du 26/12/2026 : « Finis ce ticket puis enchaine automatiquement sur les tickets suivants logiques. Je valide systématiquement les recommandations des experts donc ne me sollicite pas tant que je ne reprends pas le contrôle ». Le `L187` suit le `L164d` dans l'ordre de la phase 3 : il est un ticket suivant logique. Les avis de Fred de niveau 3 ci-dessous sont appliqués à ce titre.

**Origine :** `L187` (DEC-200, D-48, D-43, D-82), découpé en deux sur avis de Fred : `L187a` mesure seule, `L187b` code si M1 est positive.

**Question :** un adversaire qui fonce sur le joueur en possession devrait-il le gêner davantage qu'un adversaire planté à la même distance, et de combien ?

**Classification :** systémique dans sa cause ; ce ticket est une **mesure seule**, aucun fichier de `v2engine/`.

**Critère d'arrêt :** verdict de M1, M1 bis et M2 selon les tableaux ci-dessous, écrits avant la série ; aucune autre lecture ne décide après elle. Une seule extension (graines 100 à 199) par mesure ambiguë.

**Ce qui se verrait** (au `L187b`) : le receveur chargé joue plus tôt et rate un peu plus ; la passe jouée devant un adversaire lancé est moins précise que devant un adversaire arrêté.

## La loi essayée (Fred, niveau 3, DEC-290)

- Gêne = max(0 ; 1 − distance équivalente / 5 m) : même forme et même rayon qu'aujourd'hui.
- À 1 m ou moins : distance équivalente = distance réelle.
- Au-delà : T = premier instant où l'adversaire, parti de sa place et de son élan réels, arrive à 1 m du joueur en mouvement. Distance équivalente = 1 m + ce que le même corps couvrirait en T en partant arrêté.
- Corps de référence : note 55 en Pace, Acceleration et Agility, pour tous. Les vraies capacités comptent déjà dans la course de l'adversaire : les lire ici aussi serait un double comptage. Délai de réaction non compté, pour la même raison.
- Tir hors de la loi : il garde la sienne (ticket 28a), à reposer avec les chiffres ci-dessous.

## M1 : l'effet sur les gestes (`l187a_gene.py`)

Issue **calculée** par les lois du moteur, à jeu inchangé (DEC-187) : pas une observation du jeu modifié. Précision attendue à 100 matchs : environ ± 0,9 point sur le net du contrôle, ± 0,2 sur celui de la passe.

Le moteur joue sans changement ; à chaque contrôle, passe, pas de conduite et réception, la gêne est relue sous la loi actuelle et sous la loi essayée, puis passée dans les lois du moteur (contrôle raté, écart de passe, perte en conduite, délai). Groupes : tranches de 1 m entre 1 et 5 m, tiers des vitesses de rapprochement les plus fortes et les plus faibles de chaque tranche. **Contraste** : issue moyenne du tiers rapide sur celle du tiers lent, moins un. **Net** : rapport du contraste sous la loi essayée à celui sous la loi actuelle, mêmes relevés. Intervalle à 95 % par rééchantillonnage des matchs.

| Issue | Condition | Suite (DEC-108) |
|---|---|---|
| Positive | borne basse nette d'au moins + 15 % sur la passe ou le contrôle, et borne basse nette au-dessus de 0 sur l'autre | `L187b` créé |
| Négative | borne haute nette sous + 15 % sur les deux | D-48 proposée acceptée, pas de `L187b` |
| Ambiguë | tout le reste, ou contraste **brut** de signe contraire établi (borne haute sous 0) sur l'un des deux | graines 100 à 199, puis propriétaire |

**Amendé le 26/12/2026 après le pilote (graines 200 à 205), avant la série** : la première version supposait un contraste nul sous la loi actuelle ; il est de − 7,4 % au contrôle, à cause de la composition des groupes. Le net l'enlève (DEC-291).

**M1 bis, élan du receveur.** La loi suppose que le receveur garde sa vitesse, alors que le moteur le ralentit. À chaque contrôle avec un adversaire entre 1 et 5 m : vraie place du receveur T secondes plus tard (T : temps de la loi, au plus 1,25 s environ), comparée à (i) sa place s'il garde sa vitesse et (ii) sa place s'il s'arrête net. Médiane des écarts (i) − (ii), intervalle par match :

| Issue | Condition | Suite |
|---|---|---|
| Loi gardée | borne haute sous 0 | rien |
| Loi à revoir | borne basse au-dessus de 0 | pas de `L187b` en l'état, propriétaire |
| Doute | tout le reste | loi gardée, doute écrit au rapport |

**Rapporté sans décision** : niveau moyen de la gêne et de l'issue par usage (hors ± 5 % : annoncé au propriétaire avant le code, avec son effet à l'écran, sans coefficient de compensation) ; vraies capacités ; corps 45 et 65 ; gêne nulle ou non ; tir ; inversions de l'allure demandée au porteur à 0,1, 0,25 et 0,5 de gêne ; gêne au contrôle avec l'élan de l'adversaire seul, puis des deux. Le critère d'arrêt sur les inversions, écrit par Fred avant le pilote, est **levé** : au pilote, 11,2 -> 18,9 par minute de conduite à 0,1 de gêne (0,1 m/s, invisible) ; une boucle non fermée ne dit pas si l'allure oscille. Il devient une garde du `L187b` : vitesse réelle, 0,5 m/s, moteur modifié.

## M2 : pourquoi le pressing récupère moins depuis le `L164c2` (`l187a_pressings.py`)

Deux moteurs, mêmes graines : `5190307a` (avant) et `6d52f4a0` (après). Récupérations dans les 5 s d'un pressing, par cause : lecteur de passe, autre passe, tacle, contrôle raté, reste.

| Issue | Condition | Suite |
|---|---|---|
| Positive | baisse par lecteur, borne basse d'au moins 7 par match, **et** récupérations, dans le moteur d'avant, d'un lecteur que la loi d'après refuse : borne basse d'au moins 7 | cause établie ; correctif « lecteur à portée de jambe », porté par D-82 |
| Négative | borne haute sous 7 sur l'une des deux | cause non établie ; D-82 garde son porteur |
| Ambiguë | tout le reste | graines 100 à 199, puis propriétaire |

7 = la moitié des 14 récupérations perdues (DEC-287). Précision attendue : ± 2,3 par match. Contrôle : la part des pressings suivis d'une récupération doit redonner 0,1710 -> 0,1556 (moyenne des parts par match ; retrouvée ; le relevé affiche la part globale, 0,1711 -> 0,1558). Rapporté : bilan net des récupérations, distance à la course du ballon à la coupe, joueurs admis à la lecture sous trois lois (celle du moteur, celle du `L164c2`, celle du `L164c2` à portée de jambe, 1 m).

**Correctif, s'il est créé** (Fred) : le lecteur est admis s'il a le ballon à portée de jambe à temps, par la règle qui sert déjà au receveur (`L195`, DEC-254). Après le `L187b`, avant le recalage du risque de passe (DEC-265). Pas de ticket maintenant (DEC-108). Il ne ramènera sans doute pas D-82 à la porte 1.

## M3 : les vrais matchs (`l187a_reel.py`)

20 matchs suivis par SkillCorner, hors Git. Réussite des passes quand l'adversaire le plus proche se rapproche vite moins réussite quand il se rapproche lentement, à distance (0,5 m) et longueur (5 m) égales. **Sens contraire établi** (borne basse au-dessus de 0) : arrêt, propriétaire. Sinon : ne bloque pas.

**Résultat** : − 1,1 point [− 2,9 ; + 1,0], 5 843 passes comparées sur 14 258 : non concluant, même sens que la loi. Lu une première fois avant la série avec des tranches trop larges (1 m, et 0-15-30 m et plus : − 1,5 point [− 3,4 ; + 0,5]) ; refait à la revue avec celles écrites ci-dessus, même verdict. Limites : positions à 10 images par seconde, vitesse sur 0,6 s, longueur prise au joueur visé. La gêne en temps prédit un peu mieux la réussite réelle que la distance, sans que ce soit établi (erreur − 0,00148 ± 0,00166) ; entre 1 et 2 m, le sens est inverse (tiers lent 82,0 %, tiers rapide 83,3 %).

## Pilote (graines 200 à 205, PC, contrôle technique)

Relevés : `L187a-pilote.log` (avant correction des sondes), `L187a-essai-sondes.log` (après), `L187a-validation.log`.

- Sondes : les huit scènes calculées par Fred retrouvées à 0,01 près, adversaire planté à 0,00002 près.
- M1 : contrôle + 13,2 % net [+ 9,5 ; + 16,6], passe + 16,4 % [+ 15,7 ; + 17,1] ; M2 : 21,5 ± 9,5 par lecteur, corroboration 27,5 ± 7,0. Les critères amendés l'ont été en les connaissant.
- `L187a-pilote.log` affiche « empreintes identiques 0 sur 6 » : la référence ne couvre que les graines 0 à 99, le pilote jouait 200 à 205, rien n'était donc comparé. Identité vérifiée ensuite : 2 sur 2 et 6 sur 6 à l'essai, 100 sur 100 en série.
- La passe passerait tout juste le seuil : une issue ambiguë est possible en série.

- **Contrôle de sonde** (`À CORRIGER`, quatre points bloquants, traités) : verdict de M2 aligné sur la fiche ; une perte de balle ancienne n'explique plus une récupération récente ; DEC-290 et DEC-291 écrites avant la série ; essai refait (graines 0 et 1 pour M1, 0 à 5 pour M2) : empreintes 2 sur 2, 6 sur 6 et 6 sur 6 contre le moteur sans sonde, récupérations jamais au-dessus des pertes par cause, même compte de lecteurs admis par la loi du moteur et celle du `L164c2` dans le moteur d'après.
- **Limite connue** : « vraies capacités » sous-estime un peu l'adversaire rapide entre 5 et 6 m (sans effet sur le verdict).

## Résultats (graines 0 à 99, PC, 18 processus, 26/12/2026)

Empreintes 100 sur 100 contre le moteur sans sonde, pour les trois séries. Relevés : `L187a-gene.log`, `L187a-pressings.log`, `L187a-reel.log`, `L187a-serie-*.log`, `L187a-grappes-100.log`.

**M1 : POSITIVE, `L187b` créé.** L'écart entre un adversaire lancé et un adversaire qui ne l'est pas, à distance égale :

| Geste | Loi actuelle | Loi essayée | Net [95 %] |
|---|---|---|---|
| Passe : écart de direction | + 0,2 % | + 16,4 % | **+ 16,2 % [+ 16,0 ; + 16,4]** |
| Contrôle : part ratée | − 6,8 % | + 6,2 % | + 14,0 % [+ 12,9 ; + 15,2] |
| Conduite : perte | + 0,2 % | + 62,1 % | + 61,9 % [+ 60,5 ; + 63,3] (sans décision) |
| Réception : délai | − 1,6 % | − 20,7 % | − 19,5 % [− 19,7 ; − 19,2] (sans décision) |

- Aujourd'hui, l'élan de l'adversaire ne change rien à la gêne ; les − 6,8 % du contrôle viennent de la composition des groupes. « Tiers lent » : adversaire qui se rapproche lentement ou s'éloigne, pas seulement planté.
- M1 établit l'ampleur de l'effet de la loi essayée, pas que le vrai jeu la demande : seule M3 pourrait le dire, et elle n'est pas concluante.
- La positive tient à la passe seule ; le contrôle est positif mais n'établit pas 15 %. Corps 45 et 65 : mêmes chiffres à 0,2 point près. Vraies capacités : passe + 15,1 %.
- **M1 bis : loi gardée**, − 0,24 m [− 0,25 ; − 0,23] : sur 714 contrôles par match, supposer que le receveur garde sa vitesse se trompe de 0,53 m, supposer qu'il s'arrête net, de 0,82 m.

**Niveaux qui changeront au `L187b`** (hors ± 5 %, à dire au propriétaire) : le receveur est plus pressé (gêne 0,29 -> 0,44) : il joue 0,17 s plus tôt et rate 4,04 % de ses contrôles au lieu de 3,84 % ; le porteur perd un peu moins de ballons en conduite (− 6,7 %). La passe garde son niveau moyen.

**Autres relevés, sans décision** : allure demandée au porteur, changements de sens par minute de conduite 10,9 -> 18,0 (à 0,1 de gêne), 3,6 -> 8,3 (0,25), 0,9 -> 3,4 (0,5, soit 0,54 m/s) : à garder au `L187b` sur la vitesse réelle. Tir : gêne propre 0,195 ; elle est nulle alors que la gêne en temps dépasse 0,3 sur 6,5 % des tirs (7,3 % avec la gêne actuelle).

**M2 : POSITIVE, cause établie pour la part de D-82 due au `L164c2`** (0,0153 sur les 0,0517 perdus depuis la porte 1, environ 30 % ; le reste, antérieur, n'est pas expliqué). Depuis le `L164c2`, un pressing récupère 14,4 ± 3,3 ballons de moins par match dans les 5 s (0,1711 -> 0,1558) :

| Récupérations après pressing, par match | Avant (`5190307a`) | Après (`6d52f4a0`) | Écart |
|---|---|---|---|
| Lecteur de passe | 50,7 | 27,5 | **− 23,2 ± 1,9** |
| Autre passe | 55,2 | 65,4 | + 10,2 ± 2,1 |
| Tacle | 11,5 | 11,0 | − 0,4 ± 0,7 |
| Contrôle raté | 5,7 | 6,1 | + 0,3 ± 0,7 |
| Reste | 20,6 | 19,3 | − 1,3 ± 1,3 |

« Reste » compte aussi les récupérations dont la perte de balle n'a pas été tracée : 11,6 puis 10,9 par match.

- **Corroboration** : avant, 24,0 ± 1,2 récupérations par match venaient d'un lecteur que la loi d'après refuse. Il coupait la passe à 0,78 m de la course du ballon (médiane ; sa place au début du pas de 0,1 s, approximation). 70 % seraient admis s'il lui suffisait d'avoir le ballon à portée de jambe (1 m) ; les 30 % restants, environ 7 par match, seraient refusés quand même : non expliqués.
- La nouvelle loi demande au lecteur d'amener son corps sur la ligne du ballon, alors qu'il le touche à 1 m. Admis à la lecture, avant tirage : 770 par match avant, 607 après, 1 162 si la portée comptait.

**M3** : non concluante, même sens (voir plus haut) ; ne bloque pas.

**D-49, grappes** (moteur du `L164d`) : au moins trois joueurs à moins de 2 m du ballon 7,12 % du temps [7,00 ; 7,24] ; 7,24 % au `L164c2`, 7,61 % à la porte 2 ; épisodes de 1 s et plus sans duel tracé : 10 720 sur 11 775. Toujours cinq fois le haut du réel (0,56 à 1,30 %). Tacles debout tentés et manqués non comptés : relevé demandé par Fred, laissé au `L21` avec D-43.

## Lectures sans décision

- D-49 : grappes, `l23c_sonde_melees.py`, moteur du `L164d`, contre `L54a2-cand-grappes-100.json` (7,61 %).
- D-46 (temporiser) : hypothèse, le dépassement du porteur sur une fenêtre fixe ne dépend pas de la gêne ; lue au `L187b` seulement, où la gêne change.

## Critères d'acceptation

- [x] Sondes contrôlées (`simulafoot-test-advisor`), empreintes identiques au moteur non sondé
- [x] M1, M1 bis et M2 sur les graines 0 à 99, verdict selon les tableaux
- [x] M3 rapportée
- [x] D-48, D-43, D-49 et D-82 relues ; porteur de D-43 désigné
- [x] Aucun fichier de `v2engine/` au diff

## Estimation

2 h 30 (analyse et sondes 1 h 15, lecture 30 min, dettes et clôture 45 min), confiance moyenne. Machine : environ 1 h.

## Comments

- 26/12/2026, Claude : aucun fichier de `v2engine/`, aucun test : suite complète non rejouée, celle du `L164d` vaut pour ce moteur (5 237 passés, 5 ignorés, PC). Temps réel : environ 1 h 50 pour 2 h 30 estimées (− 27 %) ; machine : environ 1 h 10 pour 1 h estimée.
- 26/12/2026, revue, passage 1 : expert `APPROVED_WITH_RESERVATIONS`, contrôle qualité `REFUSÉ` (tranches de M3 plus larges que celles écrites). Aucune série rejouée, aucun verdict changé.
  - Réserves `FOND` A1 (part de D-82 expliquée) et A2 (saut de la loi essayée à 1 m, inscrit au `L187b` avec ses scènes et son relevé) : **acceptées** au titre de la délégation du propriétaire du 26/12/2026 : « Je valide systématiquement les recommandations des experts donc ne me sollicite pas tant que je ne reprends pas le contrôle ».
  - Passage 2 : expert `APPROVED`, contrôle qualité `VALIDÉ`.
  - `RÉDACTION` A3 à A6 corrigées ; A8 (facultative) écrite ; A7 laissée (import d'une constante privée pour un affichage).
  - Contrôle qualité : M3 refaite avec les tranches déclarées ; validation renforcée (scènes à 0,01, comparaison dans les deux sens avec l'écart du moteur, élan de côté et cible en mouvement : 0,008 s au plus sur 119 cas) ; suivi des receveurs initialisé.
