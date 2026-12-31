# L207: Protéger la profondeur : d'où viennent les face-à-face en plus

**Status:** livré (30/12/2026), validé expert + QC ; `L206` et `L207` retirés du moteur (DEC-361) ; **remis en service le 31/12/2026** (`L208`, DEC-364)

**Origine :** D-145 ; condition du propriétaire pour garder le `L206` (DEC-356, « Oui » puis « Maintenir », 30/12/2026). Lancement : « Enchaîne avec le L207 dès que le L206 est clos » (30/12/2026). Hors de l'ordre des phases (règle 3), par cette même décision.

**Le défaut** : depuis le `L206`, 21,8 face-à-face avec le gardien par match contre 15,4 (graines 0 à 199), + 23 % rapportés aux passes. Le contrôle plus court seul ne donne pas la hausse.

**Classification** : systémique (défense, gardien et tir lisent la même définition). **Critère d'arrêt** (DEC-356) : après correction, face-à-face par match dans la bande de garde autour de 15,4, sinon retrait du `L206` et du `L207`.

## Étape 1 : diagnostic (mesure seule)

**Ce que dit le code** : `shooting.one_on_one` déclare un porteur seul s'il est à 25 m ou moins du but, sans défenseur sur sa ligne de tir (portée d'une jambe) ni assez près pour gêner sa frappe (2,35 m à 10 m du but, 3,5 m au plus). Le gardien s'avance alors et l'arrêt se calcule en duel. Depuis le `L206`, le premier défenseur s'arrête à 2 ou 3 m : il peut être devant le porteur sans compter.

**Hypothèses, écrites avant la série** (part de la hausse des épisodes par match) :
- **H1, défenseur présent mais non compté** : un défenseur est entre le porteur et le but (plus près du but, à 5 m ou moins de la droite porteur-but).
- **H2, profondeur mal protégée** : le porteur est vraiment seul (aucun défenseur dans ce couloir). Origine lue ensuite : passe dans le dos, dribble, récupération.

H1 et H2 se partagent toute la hausse. **Lecture qui décide** : la part par match, car la condition du propriétaire est par match.
- Intervalle de la part de H1 entièrement au-dessus de 50 % : H1 seule. Entièrement au-dessous : H2 seule. Il traverse 50 % : les deux causes sont traitées, la plus grosse d'abord.
- Une cause n'est retenue que si elle est aussi plus fréquente **par passe** (intervalle au-dessus de 0). Sinon elle suit le volume (+ 15 % de passes, environ 40 % de la hausse à fréquence égale) et n'appelle pas de correction de comportement.
- Une origine porte H2 si elle fait la moitié au moins de la hausse de H2 et si sa propre hausse est établie ; sinon H2 est dite diffuse. « Dans le dos » est compris dans « passe » : si les deux passent, « dans le dos » prime.
- H1 vise le défenseur proche : la ligne « à 5 m ou moins » doit en porter la moitié au moins ; sinon le défenseur est loin devant, la définition n'est pas en cause et la question revient au propriétaire.

**Suites prévues** :
- H1 : la cause est la définition d'un joueur « seul ». Correction proposée à cet endroit, unique pour le gardien, l'arrêt et le but attendu. **Elle change aussi l'indicateur** : la condition de 15,4 devra se relire avec la même définition sur les deux moteurs, ce que seul le propriétaire peut accepter, avant tout code.
- H2 : correction de la couverture derrière le premier défenseur ou de la dernière ligne, selon l'origine.
- Aucune des deux plus fréquente par passe : effet de volume, retour au propriétaire.

**Série** : graines 0 à 199, moteur du `L205` (`372591f`) contre celui du `L206` (`0232d07`), GitHub, sonde `l207_origine.py` seule.

**Puissance** (calcul du contrôleur de sonde, relevés du `L206`) : hausse de + 5,77 ± 1,43 sur 100 matchs, part connue à environ ± 18 points ; environ ± 13 sur 200, d'où 200 graines.

**Validité** : 200 graines de chaque côté et empreintes égales, une à une, aux séries du `L206` (contrôlées par la lecture, arrêt sinon) ; entrées dans la définition à ± 5 % de la batterie sur chaque moteur (0-99 : 15,53 et 21,30 ; 0-199 : 15,40 et 21,76). Références 100-199 du `L206` jouées sur `50aef3c956ac149b` : égales au moteur final sur ces graines aussi (100 sur 100, série `l206l`). La sonde compte un épisode par possession, donc moins que la batterie, qui recompte chaque entrée.

**Validation de la sonde** : match entier, graine 3, deux moteurs : empreintes égales, 16 et 20 épisodes, 18 et 23 entrées comme la batterie ; une quinzaine d'épisodes relus avec le journal (contrôleur de sonde).

**Limites** : couloir de 5 m et 3 s pour un dribble, choix de mesure sans repère réel ; le couloir n'a pas de distance maximale (d'où la ligne à 5 m) ; un épisode est lu à son premier instant ; « passe » comprend les ballons repris après un duel ou un contre (environ 4 %) ; aucune comparaison au réel ici.

## Résultats de l'étape 1 (30/12/2026, 200 matchs par moteur, `L207-origine.log`)

**Validité** : 400 empreintes égales au `L206` ; entrées 15,51 et 21,89 par match (batterie 15,40 et 21,75, + 0,7 et + 0,6 %).

| Épisodes par match | Base | `L206` | Écart | Part de la hausse | Pour 1 000 passes |
|---|---|---|---|---|---|
| Tous | 15,07 | 21,13 | + 6,05 [5,09 ; 6,96] | 100 % | + 2,49 [1,80 ; 3,12] |
| H1, défenseur devant | 8,28 | 11,68 | + 3,40 | 56 % [49 ; 63] | + 1,42 [0,97 ; 1,87] |
| dont à 5 m ou moins | 4,95 | 6,81 | + 1,86 | 31 % | + 0,74 |
| H2, vraiment seul | 6,80 | 9,46 | + 2,65 | 44 % [37 ; 51] | + 1,07 [0,63 ; 1,51] |
| Venus d'une passe | 12,56 | 18,39 | + 5,83 | 96 % [91 ; 102] | + 2,60 |
| Reçus dans le dos de la ligne | 2,90 | 5,22 | + 2,33 | 38 % | + 1,25 [0,96 ; 1,56] |

**Verdict selon la règle écrite** : l'intervalle de H1 traverse 50 %, les deux causes comptent, chacune plus fréquente par passe. Le défenseur proche porte 55 % de H1. La passe porte H2 (90 %) ; « dans le dos » en fait 48 %, juste sous la moitié. Récupérations et dribbles : pas de hausse (dribble réussi avant : 0,12 et 0,04 par match, presque jamais).

## Essais exploratoires (graines 12900 à 12999, 100 matchs par levier, aucun verdict)

**1. Hauteur de la dernière ligne : réfutée** (`L207-leviers.log`). Hypothèse : `bloc.update` tient la ligne au plus haut tant qu'un défenseur est à moins de 3 m du porteur. Le réel (20 matchs, `L207-ligne-reelle.log`, association) montre une descente continue dès le contact : + 9,9 m au contact contre un porteur libre, + 7,7 à 2,5-3 m, + 4,5 à 5-7 m. Calée ainsi, la ligne ne change pas les face-à-face (20,88 → 20,83, ± 6 %) ; toujours au plus bas, elle les augmente (+ 18 % ± 7). Un premier envoi, qui changeait aussi des lectures d'attaque, a été arrêté avant toute lecture.

**2. Côté du premier défenseur** (`L207-zone.log`, 4 matchs contre 20 vrais, avant l'essai) : à 12-25 m du but, le défenseur le plus proche est aussi près qu'au réel (1,5 à 1,7 m contre 1,6 à 2,0), mais le porteur n'a personne entre lui et le but dans 15 à 16 % des instants, contre 5 % au réel. `defense.press_point` arrête le presseur du côté d'où il arrive, même derrière le porteur (il ne tourne que d'un arc de 1,5 m). Au contact cela se voyait peu ; à 2 ou 3 m la route du but reste ouverte. Essai, 100 matchs (`L207-leviers-presseur.log`) : face-à-face 15,49 avant le `L206`, 21,49 avec lui, **15,91** avec `cote`, 18,81 avec `derriere`. « Vraiment seul » 9,35 → 6,68 avec `cote` ; « personne devant » à 12-18 m seulement 13,0 → 11,1 % : mécanisme en partie confirmé. Leviers : `cote` (la distance se prend entre le porteur et le but), `derriere` (distance gardée seulement si déjà côté but).

## Étape 2 : contrat de la correction (DEC-360, écrit avant la série)

Accord du propriétaire : « Ok » (30/12/2026), à « Le premier défenseur qui garde ses distances doit-il toujours se placer entre le porteur et son but ? », chiffres d'essai et retrait des deux tickets en cas d'échec donnés.

**Règle** (`defense.press_point`) : quand le premier défenseur garde une marge (`standoff_margin_m` > 0) et qu'il a la place de la prendre avant le but, sa distance se compte depuis le porteur vers le but défendu ; l'arc de 1,5 m qui ferme la passe reste. Sans marge (porteur de dos, ballon trop poussé, premier au ballon) : au plus court, comme avant. Aucune constante, aucun attribut, aucun tirage. Égale au levier `cote` de l'essai, sauf à quelques mètres du but (place manquante).

**Classification** : systémique. **Critère d'arrêt** : ci-dessous. Les graines 12900 à 12999 ne votent pas.

**Série** : règle codée, graines 0 à 99 puis 100 à 199, GitHub ; références déjà jouées, mêmes graines : `L205` et `L206`. Le `L206` rejoue seulement les sondes `zone` et `cible`, nouvelles.

| | Critère, lu sur 0-99 puis 100-199 |
|---|---|
| C1 (DEC-356) | face-à-face par match (batterie), contre le `L205` : écart au plus égal à max(5 % ; 1,96·SE apparié) |
| C2, cause | « vraiment seul » pour 1 000 passes, contre le `L206` : intervalle entièrement sous 0 |
| C3, gain gardé | porteurs serrés à 1 s, brut, contre le `L205` : baisse établie ; A1 borne haute au plus 0,289 ; B1, A3, A4 tenus (seuils du `L206`) |
| Objectifs rapportés, sans vote | A2 2,35 m ; « personne devant » à 12-25 m, réel 5 % |

**Gardes contre le `L206`** (bande max(5 % ; 1,96·SE), dégradation confirmée sur les deux tranches) : batterie des 12, lignes 1 à 4 et 16 à 18 de la porte 3, gardes des dettes, écran, hors-jeu ; cible du premier défenseur (`l207_cible.py`) : changements de côté et sauts de plus de 2 m par 1 000 pas. Rapporté contre le `L205` : tout ce qui reste dégradé, en dette chiffrée ; dérive contre la porte 1. Témoins : tirs, buts, passes, tacles.

**Arrêt** : C1 ou C3 manqué sur les deux tranches : retrait du `L206` et du `L207`. Manqué sur une seule : les 200 graines réunies décident. C2 non établi avec C1 tenu : retour au propriétaire. Garde confirmée hors bande : volume expliqué, dette ; comportement, retour au propriétaire (le ticket correctif de la DEC-359 est déjà celui-ci). Ni `derriere`, ni seconde forme.

**Puissance** : C1, demi-largeur observée à l'essai ± 7 % sur 100 matchs (écart appariés), + 2,7 % à l'essai ; C3, 0,431 contre 0,660 à ± 0,006 ; C2, 9,35 → 6,68 à ± 10 %. Un écart de face-à-face sous 7 % n'est pas détectable sur une tranche, environ 5 % sur les deux.

**Précisions du contrôle de sonde (SÉRIE POSSIBLE), écrites avant la série** :
- C2 est en partie acquis d'avance : la règle envoie un défenseur dans le couloir qui définit « vraiment seul ». Si « tous les épisodes » pour 1 000 passes ne baisse pas aussi contre le `L206`, C2 ne prouve pas la cause.
- C1 tenu veut dire « pas de hausse prouvée au-delà de la bande », pas « revenu à 15,4 » : une vraie hausse de 5 % passerait environ 3 fois sur 4. L'écart et son intervalle sont donnés au propriétaire.
- Validité, arrêt sinon : 100 graines par tranche ; moteur `76f2834e0e753821` ; empreintes de `regle-lignes` égales à celles de `regle` ; empreintes de la série `l206` égales à celles du `L206`.
- Garde de la cible : dégradation si hausse ; total des changements de côté (et des sauts) divisé par les pas, écart apparié par graine ; intervalle large : « non conclu », jamais « inchangé ». C'est la cible visée, pas la course vue à l'écran.
- Rapporté sans vote : départ à 4-7 m, distance 2 s après la réception (1,10 m à l'essai comme au `L205`, 1,39 au `L206`, 2,60 au réel) : le gain du `L206` disparaît à 2 s.

**Limites** : tous les défenseurs connaissent le bon côté, seuls la marge et le temps d'arrivée les distinguent ; règle proche retirée au `L20b1` (DEC-184, D-47).

## Résultats de l'étape 2 (30/12/2026, GitHub, 200 matchs ; moteur `76f2834e0e753821`)

**Validité** : 400 empreintes sur 400 égales aux références attendues.

| | 0-99 | 100-199 | 200 réunies | Verdict |
|---|---|---|---|---|
| C1, face-à-face contre le `L205` | 15,53 → 16,31, + 5,0 % (bande 7,8) | 15,27 → 16,40, + 7,4 % (bande 7,3) | 15,40 → 16,36, **+ 6,2 % (bande 5,3)** | **manqué** (une tranche manquée, les 200 décident) |
| C2, « vraiment seul » pour 1 000 passes contre le `L206` | – | – | − 1,86 [− 2,26 ; − 1,46] ; tous les épisodes − 3,50 [− 4,12 ; − 2,89] | tenu |
| C3, serrés à 1 s, brut (`L205`) | 0,658 → 0,427 | 0,660 → 0,431 | – | tenu |
| C3, A1 (0,289 au plus) | 0,257, borne haute 0,260 | 0,258, 0,262 | – | tenu |
| C3, B1 ; A3 ; A4 | 1,64 s ; 0,893 ; 1,33 m | 1,64 s ; 0,891 ; 1,33 m | – | tenus |
| Objectif A2 (2,35 m) | 2,26 | 2,25 | – | non atteint |

Contre le `L206`, face-à-face 21,76 → 16,36 (− 24,8 %), tirs en face-à-face 3,62 → 2,08 (`L205` 2,10). Pour 1 000 passes, face-à-face 11,8 au `L205`, 14,5 au `L206`, 10,8 ici.

**Gardes contre le `L206`** : aucune sortie de bande, sur aucune tranche (batterie, lignes 1 à 4 et 16 à 18, écran). Cible du premier défenseur : changements de côté 11,7 → 7,2 et sauts 2,0 → 1,7 pour 1 000 pas, en baisse établie.

**Reste dégradé contre le `L205`** (0-99 ; 100-199, `L207-contre-L205-*.log`) :
- **attaquant laissé seul** : 20,05 → 21,30 ; 19,94 → 21,58 %, soit + 1,25 [0,71 ; 1,79] et + 1,64 point [1,12 ; 2,15], bande 1,00 : dégradé deux fois. C'est une part, le nombre de passes ne l'explique pas : comportement au sens de la DEC-359 ;
- course inutile après une passe : + 288 et + 318 m par match (bande 75), au rythme des passes arrivées (1,38 m par passe avant et après) ;
- hors-jeu 4,31 → 5,34 (+ 23,8 % ± 10,1), plus que les passes (+ 16,5 %) ; course rapide − 9,1 et − 8,9 % ;
- changements de rôle + 7,7 et + 8,7 %, allers-retours + 16,6 et + 16,9 % ; sauts de la ligne + 5,1 et + 4,3 %, non confirmés ;
- gardes des dettes (0-99, `L207-dettes.log`) : course rapide du milieu défensif − 16,4 % **contre le `L164c2`**, référence de cette dette, hors bande (par joueur : `L205` 671,3 m, `L206` 581,4, ici 580,6 : rien de plus que le `L206`) ; ballons libres et défenseurs centraux dans la bande.

 Dérive contre la porte 1 : pressings récupérateurs − 23,4 et − 22,3 %, course rapide − 19,0 et − 19,1 %, hors-jeu en alerte sur 100-199 ; buts et tirs n'y sont plus rouges.

**Témoins** (contre `L205` ; `L206`) : buts 6,83 ; 7,12 → 5,95 ; tirs par équipe 18,2 ; 20,1 → 16,8 ; passes 1 305 ; 1 504 → 1 520. Tacles par match (0-99) : 47,9 ; 25,2 → 30,1, dont gagnés 14,6 ; 7,9 → 8,8.

**À dire** : 2 s après la réception, départ à 4-7 m, l'adversaire est à 1,09 m, comme au `L205` (1,09 ; `L206` 1,39 ; réel 2,60) : le gain du `L206` ne dure qu'une seconde. « Personne devant » à 12-25 m : 14,1 → 11,2 et 13,0 → 11,8 % (réel 5) : mécanisme en partie seulement confirmé.

## Décision : retrait des deux (DEC-361)

C1 manqué sur les 200 graines réunies : le contrat et la condition du propriétaire (DEC-356) demandent le retrait du `L206` et du `L207`. Délégation du 30/12/2026, pour ce ticket et le suivant : « Continue le ticket seul puis enchaine automatiquement avc le suivant. Je valide automatiquement toutes les recommandations des experts donc ne me sollicite pas. » Fred recommande le retrait et juge que la délégation ne lève pas cette condition ; Claude suit.

- Moteur, tests touchés, carte, registres et série courante des gardes revenus à l'état du `L205` (empreinte `c9614606c570ec73`, celle de la révision `372591f`).
- Correctif complet archivé : `L207-correctif-retire.patch` (moteur, tests, carte, constante, registre des gardes) ; il se réapplique sur ce moteur (`git apply --check`).
- Gardés : les sondes `sonde_pression_porteur`, `l207_origine`, `l207_cible` (testées), `l207_zone` et `l207_ligne_reelle` (sans test), les relevés, les règles de méthode DEC-355 et DEC-359.
- Dettes : D-145 close, D-146 rouverte à son niveau d'origine (66 % contre 16), D-148 sans objet, D-149 reformulée, D-150 nouvelle (porteur dit « seul » avec un défenseur devant lui).

## Estimation

Diagnostic : sonde 30 min, lecture 20 min, clôture ou contrat de correction 30 min. Correction : code 30 min, tests et sonde 50, lecture et clôture 70 (2 h 30). Confiance moyenne. Machine : série environ 30 min.

**Durée réelle** : environ 4 h pour 3 h 50 (+ 4 %), approchée ; machine à part, environ 4 h de séries et la suite complète.

## Décisions de Fred

- DEC-361 (niveau 3) : retrait des deux tickets ; appliqué.
- DEC-360 (niveau 3) : distance gardée côté but, contrat ; validée par le propriétaire (« Ok »).

## Acceptance criteria

- [x] Hypothèses écrites avant la série
- [x] Série valide, H1 et H2 tranchées (les deux)
- [x] Correction à la cause, critère de 15,4 lu sur 0-99 et 100-199 : manqué, retrait des deux

## Comments

- **30/12/2026, contrôle de sonde (`simulafoot-test-advisor`)** : À CORRIGER (puissance et part sans intervalle, volume non séparé, validité non contrôlée, dribble jamais vu, étiquettes). Tout corrigé avant la série ; 200 graines au lieu de 100. Second passage : SÉRIE POSSIBLE, trois remarques traitées.
- **30/12/2026, revue, passage 1.** Contrôle qualité : VALIDÉ ; remarques facultatives reprises : note de version dans `l207_leviers.py`, clé inutile retirée de `l207_cible.py`, phrase sur les sondes testées corrigée. Expert : APPROVED_WITH_RESERVATIONS. A1 (fond) : bilan des dégradations contre le `L205` incomplet ; complété et mesuré sur les deux tranches (attaquant laissé seul, course inutile, rôles, allers-retours), D-148 et DEC-361 aussi. A2 : gardes des dettes et tacles ajoutés. A3 : durée du plan corrigée. Réserve A1 dans le champ de la délégation du 30/12/2026, qui nomme ce ticket.
- **30/12/2026, revue, passage 2.** Expert : APPROVED_WITH_RESERVATIONS, une réserve de rédaction (A4 : base du − 16,4 % mal indiquée), corrigée aux deux endroits.
- **30/12/2026, revue, passage 3.** Expert : APPROVED, sans réserve ; contrôle qualité : VALIDÉ. Clos : `L206` et `L207` retirés.
