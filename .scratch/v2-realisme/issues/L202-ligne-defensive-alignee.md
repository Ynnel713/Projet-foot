# L202: Ligne défensive alignée (piège du hors-jeu)

**Status:** livré (29/12/2026), validé expert + QC

**Origine :** constat du propriétaire à l'écran, 28/12/2026 : « j'ai aussi vu que l'alignement défensif pour le piège du hors jeu était encore très loin d'être réglé avec des défenseurs qui restent 2-3 mètres derrière la ligne et qui remettent tous les attaquants adverses en jeu ». Dette D-87.

**Dérogations du propriétaire (28/12/2026, « oui, l'alignement en tête de phase 4 », DEC-320), pour ce seul ticket :** quatrième ticket sur D-87 (limite de la DEC-256, après `L54b1`, `L54b2a` et `L198`) ; premier rang de la phase 4, avant le `L45`.

**À l'écran :** les défenseurs montent et descendent ensemble ; un défenseur seul ne remet plus aussi souvent toute l'attaque adverse en jeu.

**Point de départ (ballon à 25-40 m du but, `L54b1`, `L54b2a`, `L198`) :** un défenseur à plus de 3 m derrière la médiane 50,0 % du temps contre 13,0 % au réel ; retard moyen du plus reculé 3,58 m contre 1,67 ; passes avec un attaquant gardé en jeu par le plus reculé seul 26,7 % contre 17,3. Le plus reculé rejoint sa place dans 41 % des instants, marque dans 30 %, couvre dans 15 % : corriger un seul de ces rôles ne rend jamais les 0,80 m exigés.

**Hypothèse (à vérifier, écrite avant tout lancement) :** le défaut n'est pas dans un rôle mais dans l'absence de réglage commun : chaque défenseur court vers sa propre cible (sa place, son attaquant, sa couverture), à son rythme, sans lire la profondeur de ses voisins. Un vrai défenseur règle sa profondeur sur celui qui commande la ligne et la quitte pour une raison nommée (suivre une course, sortir presser, couvrir).

**Diagnostic avant tout code moteur (issues écrites avant) :**
1. Base remesurée sur le moteur d'après la porte 3, mêmes sondes (`scripts.sonde_marqueur`, `L54b2a`), en séparant les instants où le plus reculé a une raison de l'être et ceux où il n'en a pas.
2. Gain au plus si les défenseurs sans raison se réglaient sur leurs voisins, tous rôles ensemble, à positions inchangées puis en essai hors du dépôt.
   - **Positif** (seuils à proposer au propriétaire au lancement ; repère : 0,80 m du `L198`) : loi de ligne commune, conçue avec Fred ; attributs candidats à trancher par la carte (Positioning, Teamwork, Concentration, Leadership), sans double comptage.
   - **Négatif** : la hauteur de la ligne ou la place des attaquants est en cause ; retour au propriétaire, D-87 avec D-86 (b) au `L27`.
   - **Ambigu** : une seule extension de la série, puis propriétaire.

**Interdits :** marqueur borné à la ligne, marge, position forcée, réglage par poste (DEC-272) ; régler le nombre de hors-jeu.
**À ne pas perdre :** attaquants lâchés dans le dos (D-73), face-à-face, buts et tirs en témoins ; hors-jeu entre 3 et 5 par match ; `defense.DANGER_M` sans source, jamais corrigé seul.

**Classification :** systémique. **Critère d'arrêt :** diagnostic négatif, ou critère d'essai manqué : aucun code, retour au propriétaire.

**Blocked by :** `L106`. **Bloque :** rien (l'essai de D-86 (b) au `L27` se lit après lui).

## Contrat et résultats du diagnostic (29/12/2026, DEC-330)

**En une phrase :** aucun changement dans le jeu. Ballon à 25-40 m du but, faire remonter les défenseurs qui traînent sans raison ne suffirait pas (au plus 0,59 m pour 0,80 exigés). Au milieu du terrain (40-70 m), la question reste ouverte : 0,91 m au plus. Le défaut vu par le propriétaire reste à l'écran, en dette (D-87).

**Instrument :** `scripts/sonde_raisons.py`, mêmes instants que `scripts.sonde_marqueur` (0,5 s, ballon tenu par un joueur de champ adverse, coups de pied arrêtés exclus, quatre défenseurs de métier au moins, tous vus). Moteur inchangé.

**Raisons d'être bas**, lues sur les positions et les vitesses seules, au moteur comme au réel, vraies à l'instant lu ou dans la seconde qui précède. La « ligne » d'un défenseur est la médiane des autres défenseurs de métier :
- ballon à hauteur de la ligne ou derrière ;
- course à suivre : attaquant sans ballon, vu, couple réciproque à 5 m ou moins en largeur, à 10 m ou moins de la médiane en profondeur, 4,2 m/s ou plus vers le but, déjà derrière la ligne ou l'atteignant en 1 s ;
- il tient le porteur : à 3 m ou moins du ballon ;
- il couvre un partenaire sorti : son voisin direct, plus haut que lui, est à 3 m ou moins du ballon ;
- ligne pas reformée : ballon perdu depuis 5 s ou moins ;
- attaquant dans le dos : celui du même couple est derrière la ligne, quelle que soit sa vitesse.

Ces distances sont des réglages d'instrument ; aucune n'entre dans le moteur. Deux versions, étroite et large, sont rapportées sans décider.

**Histoire de la règle, à lire avec le résultat.** Le premier contrat (deux définitions) ne pouvait rendre ni positif ni négatif : le pilote du moteur l'a montré (`L202-pilote-premier-contrat.log`). La règle en vigueur, une seule définition et une seule mesure, a été écrite après ce pilote et avant toute lecture du réel ; aucun autre amendement. Un premier calcul du « gain au plus en passes » (− 1,5 point) était faux et a été retiré.

**Étape 1, moteur seul, pilote de 36 matchs de 15 min, graines 0 à 35** (`L202-atteindre-pilote.log`) :

| Contrôle écrit avant | Attendu | Trouvé |
|---|---|---|
| M1 : la correction peut-elle encore atteindre 0,80 m, ou 3,1 points de passes ? | ferme si une borne haute est dessous | 0,76 m [0,68 ; 0,85] et 8,5 points [7,5 ; 9,6] : ne ferme pas |
| M2, faux réel favorable (F1 : retard sans raison × 0,3) | POSITIF | **NÉGATIF : contrôle manqué**, 0,26 m [0,18 ; 0,33] |
| M2, faux réel défavorable (F2 : attaquant dans le dos moitié moins souvent) | NÉGATIF | NÉGATIF |

F1 manqué : la règle ne peut pas rendre positif, donc **pas de série contre le réel qui décide, retour au propriétaire**. Le plafond exact, calculé ensuite, l'explique : aucune remontée des défenseurs sans raison ne baisse le retard de plus de 0,66 m [0,58 ; 0,73]. Il ne remplace pas M1 après coup.

**Suite recommandée par Fred (niveau 3) :** aucun essai, aucun code, D-87 reste en dette. Appliquée sous la délégation du propriétaire (DEC-312, 27/12/2026, redite le 28/12/2026 : « Je valide automatiquement toutes les recommandations des experts donc ne me sollicite pas jusqu'à nouvel ordre »), et rapportée. Seuils pris sous cette même délégation : 0,80 m, celui que le propriétaire avait validé au `L198` pour le marqueur seul ; 0,64 m, sa borne basse d'essai ; 3,1 points de passes, un tiers de l'écart de 9,4 (26,7 contre 17,3 %), nouveau, par analogie avec la DEC-271.

**Confirmation, critère écrit avant de la lancer** : 36 matchs de 90 min, graines 72 à 107, borne haute de la baisse du retard au plus, par remontée, sous 0,80 m. Sinon : propriétaire, sans nouvelle définition.

| Ballon à 25-40 m (`L202-confirmation.log`, cloud) | Valeur |
|---|---|
| **Baisse du retard au plus, par remontée** | **0,59 m [0,55 ; 0,64] : critère tenu** |
| Aucune raison d'être bas | 25,0 % des instants [24,0 ; 26,1], retard 3,04 m [2,83 ; 3,26] |
| Remontée du dernier homme au plus (M1) | 0,68 m [0,63 ; 0,74] : ferme ici, alors que le pilote (15 min) ne fermait pas ; même conclusion que le critère |
| Passes avec un attaquant remis en jeu, baisse au plus | 8,1 points [7,4 ; 9,0] |
| F1, F2 | NÉGATIF (attendu POSITIF), NÉGATIF (attendu) |
| À titre d'information : si les défenseurs trop avancés redescendaient aussi | 1,19 m [1,12 ; 1,27] |

**Portée de la clôture.** Seule la **remontée** est jugée, à 25-40 m. Remonter ou redescendre vers la ligne la rendrait plus droite, mais redescendre abaisse la médiane sans faire remonter le dernier homme : il garderait les mêmes attaquants en jeu (faux gain refusé au `L198`). La clôture ne dit donc pas qu'aucune loi de ligne commune ne peut servir. Elle dépend aussi de la raison « attaquant dans le dos » : sans elle (version étroite, pilote), la remontée au plus valait 2,39 m [2,10 ; 2,71].

**Deux résultats qui nuancent cette clôture** (réserve A1 de l'expert, 29/12/2026 ; mesurés, sans critère écrit avant, donc sans conclusion) :
- **Attaquants remis en jeu**, ce que le propriétaire voit à l'écran, toutes distances : 27,1 % des passes [26,1 ; 28,2] contre 15,5 % au réel [10,9 ; 19,5], soit 11,6 points de trop. Faire remonter les défenseurs sans raison en retirerait **au plus 8,1 points** [7,4 ; 9,0], bien plus que les 3,1 exigés : sur cette mesure, rien n'est écarté. C'est un majorant : avec un faux réel favorable (F1), le gain simulé était nul (− 0,6 point [− 1,2 ; 0,0]).
- **Ballon à 40-70 m** : retard 2,89 contre 1,84 m. Le dernier homme n'a aucune raison d'être bas dans 46,0 % des instants, et cette situation porte la première part de l'excès, 0,47 m [0,40 ; 0,54] sur 1,05. Baisse au plus par remontée : **0,91 m [0,87 ; 0,96]**, au-dessus de 0,80 (pilote : 0,95 [0,86 ; 1,02]). L'hypothèse de la fiche y reste donc ouverte. Plafond à alignement parfait : un vrai défenseur sans raison traîne lui aussi de 1,36 m.

## Lecture unique du réel (explicative, ne rouvre rien ici)

Recommandée par Fred, règle figée et contrôlée avant d'ouvrir : « nos derniers hommes sont plus bas que les vrais quand un attaquant est dans leur dos », ballon à 25-40 m, repère 0,64 m. Borne basse au-dessus : piste renforcée ; borne haute dessous : piste écartée ; entre les deux : aucune cause nommée.

**Lecteur validé d'abord** (`L202-valider.log`, 20 matchs SkillCorner) : retard réel 1,67 m [1,56 ; 1,80], égal à la valeur connue du `L54b1` ; courses dans le dos annotées retrouvées 74 sur 137 (étroite), 97 (large) ; raison inconnue 2,0 %.

| Le plus reculé, ballon à 25-40 m (`L202-lecture-reel.log`) | Part, moteur | Part, réel | Retard, moteur | Retard, réel | Part de l'excès |
|---|---|---|---|---|---|
| Attaquant dans le dos | 45,0 % | 33,9 % | 4,15 m | 2,02 m | **0,96 m [0,82 ; 1,10] : piste renforcée** |
| Autre raison | 30,1 % | 19,9 % | 3,36 m | 2,27 m | 0,33 m [0,26 ; 0,41] |
| Aucune raison | 25,0 % | 46,3 % | 3,04 m | 1,18 m | 0,46 m [0,41 ; 0,52] |
| Situations plus fréquentes | | | | | 0,20 m [0,15 ; 0,26] |

Excès total : 3,63 contre 1,67 m. Seule la première ligne était testée ; les autres sont rapportées. Elles vont toutes dans le même sens : nos derniers hommes sont plus bas que les vrais dans **chaque** situation, et la fréquence des situations n'explique que 0,20 m.

**Ce que la piste ne dit pas.** Elle ne sépare pas : un défenseur plus bas que le vrai pour un même attaquant ; des attaquants eux-mêmes placés plus bas chez nous ; un ballon déjà à hauteur de la ligne au même instant. Corriger parfaitement les marqueurs ne rendait que 0,56 m au `L198`. **Le marquage n'est donc pas désigné comme cause.**

**Un résultat du `L198` va contre une lecture trop rapide de cette piste** (réserve A2 de l'expert). À situation égale, attaquant à 25 m ou moins du but, aucun écart établi ; **au-delà de 25 m, le vrai défenseur descend 1,95 m de plus que le nôtre [1,33 ; 2,67]**. Sans égaliser les situations, attaquant 4 à 6 m derrière la ligne, le vrai est à − 5,1 m contre − 2,8 chez nous. Conclure « nos défenseurs devraient moins suivre l'attaquant » irait donc contre cette mesure, et risquerait de lâcher des attaquants dans le dos (D-73). L'explication la plus compatible avec les deux mesures est que nos **attaquants** se placent plus bas derrière la ligne : hypothèse non testée, à lire en premier au `L27`.

**Effet de la pondération**, calculé après la lecture : la règle pèse l'écart par la fréquence du moteur (45,0 %). Pesé par celle du réel (33,9 %), il vaut 0,72 m [0,59 ; 0,86], borne basse sous le repère de 0,64 : la même règle aurait dit « aucune cause nommée » (`L202-ponderation.log`). La piste est donc fragile.

## Retour au propriétaire

- **À l'écran, le défaut du 28/12/2026 reste.** Ballon à 25-40 m, on aurait gagné au mieux environ 0,6 m sur 3,6 m, sous les 0,8 m fixés. À dire avec : au milieu du terrain, le gain possible est plus grand (au plus 0,91 m sur 2,89), et la part des passes où un attaquant est remis en jeu pourrait baisser d'au plus 8,1 points sur les 11,6 de trop.
- **Suite retenue sous la délégation : la première.** (1) Fermer sans rien changer au jeu et transmettre la piste au `L27`. (2) Fermer sans la lecture du réel. (3) Faire monter aussi le défenseur qui a un attaquant dans le dos, pour le mettre hors-jeu : gain possible plus grand, risque d'attaquants seuls face au gardien ; nouveau ticket et accord du propriétaire pour revenir sur son choix du 30/10/2026. **Question inscrite au `L144`**, avec le chiffre des passes, celui du milieu du terrain et le résultat contraire du `L198`.
- **Pour la reprise (`L27`, puis `L144`)** : les seuils du rendez-vous de D-87 (11 points d'attaquants en moins derrière la ligne **et** 0,64 m) sont à revoir avant toute série, par un contrôle d'atteignabilité : la fréquence de toutes les situations réunies ne vaut que 0,20 m. Aucun autre ticket sur D-87 sans décision du propriétaire.

**Décisions de Fred :** niveau 3, DEC-330 (contrat, clôture sans code, portée). Il ne conclut pas sur le contrat qu'il a écrit : l'expert vérifie (DEC-260).

**Relevés** : tous rejoués avec la sonde livrée, mêmes valeurs (seules les bornes de la lecture à blanc bougent, de 0,1 m au plus : 1 000 tirages au lieu de 300), sauf `L202-pilote-premier-contrat.log` et `L202-cas-relus.log`, produits par la version du premier contrat et par celle du pilote, avant la règle en vigueur (réserve A3 de l'expert).

**Contrôle de sonde** (`simulafoot-test-advisor`) : trois passages ; SÉRIE POSSIBLE avant la confirmation, puis avant la lecture du réel (affichage essayé sur un faux réel ; les trois issues atteignables ; demi-largeur 0,14 m).

## Critères d'acceptation

- [x] Base remesurée sur le moteur d'après la porte 3, avec et sans raison (diagnostic 1)
- [x] Gain au plus à positions inchangées (diagnostic 2) ; essai hors du dépôt : sans objet à 25-40 m, le plafond l'écarte ; à 40-70 m, non joué, accord du propriétaire nécessaire
- [x] Règle, seuils et issues écrits avant chaque série ; contrôle de sonde favorable avant chacune
- [x] Témoins : moteur inchangé, donc buts, tirs, hors-jeu et D-73 inchangés, non rejoués
- [x] Défauts plantés exprès dans une copie de la sonde : 36 sur 36 font échouer un test
- [x] Aucun fichier de `v2engine/` modifié ; registre des couches inchangé
- [x] Suite complète passée : 5 650 passés et un échec (27 min 20, cloud), dû à la ligne du registre des estimations encore incomplète pendant la suite ; ligne remplie, fichier rejoué ; puis 10 tests ajoutés à la sonde (2 avant la revue, 8 après le refus du contrôle qualité), fichier rejoué ; **5 661 passés, 0 ignoré**
- [x] Match déterministe : deux exécutions identiques, même empreinte que `scripts.sonde_marqueur` (test)

**Classification finale :** mesure seule (aucun code moteur). **Critère d'arrêt rencontré :** contrôle M2 manqué, diagnostic sans correction possible à 25-40 m : aucun code.

**À vérifier à l'écran :** rien de nouveau, le jeu n'a pas changé.

## Estimation

Analyse 45 min, développement 1 h 15, tests 40 min, intégration et vérifications 50 min : **3 h 30**. Confiance : faible (loi non choisie). Machine à part : séries sur GitHub, environ 1 h 30 chacune.

**Réel : environ 3 h 20** (− 5 % ; durée déduite de l'horloge, approchée, en recouvrement avec l'`ATT-02c2`) : pas de loi à concevoir ni à essayer ; deux contrats, trois contrôles de sonde et deux passages de revue. Machine : confirmation environ 40 min dans le cloud, lectures 25 min, suite complète.

## Comments

- 29/12/2026, passage 1 (empreinte `2237f4f6`) : expert `APPROVED_WITH_RESERVATIONS`, contrôle qualité `REFUSÉ` ; ticket non validé.
  - Contrôle qualité : le choix de la version et les colonnes des courses annotées n'étaient pas testés ; lecteur réel et vues de position sans test direct ; situation absente au réel comptée 0 m. Huit tests ajoutés, garde posée (non mesurable au lieu de 0 m), relevés inchangés.
  - Expert, A1 (fond) : passes et ballon à 40-70 m passés sous silence. A2 (fond) : résultat contraire du `L198` omis, « descend trop » écrit comme une cause. A3 (rédaction) : relevé d'une version antérieure. A4 (facultatif) : plafond à 40-70 m. **Toutes appliquées**, réserves de fond acceptées sous la DEC-312 (propriétaire, 28/12/2026 : « Je valide automatiquement toutes les recommandations des experts donc ne me sollicite pas jusqu'à nouvel ordre »), rapportées à la clôture.
- 29/12/2026, passage 2 (empreinte `127910c4`) : expert `APPROVED`, contrôle qualité `VALIDÉ`, clôture `VALIDÉ`. Facultatifs : A5 (portée de la classification finale précisée), fait ; A6 (en-tête de `L202-ponderation.log`), fait.
