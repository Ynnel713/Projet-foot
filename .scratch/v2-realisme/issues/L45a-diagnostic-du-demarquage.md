# L45a: Diagnostic du démarquage (avant tout code du `L45`)

**Status:** livré (29/12/2026), validé expert + QC

**Origine :** ouverture du `L45` par le propriétaire, 29/12/2026 : « Go L45, commence par le diagnostic ». D-131 et DEC-329 : la cause de l'absence d'effet d'Off the Ball est à diagnostiquer avant le code du `L45`.

**En quoi il consiste :** rien ne change dans le jeu. On suit chaque course sans ballon, du choix de l'espace jusqu'à la réception, pour voir à quel moment l'avantage d'un bon joueur sans ballon disparaît. On vérifie aussi que les deux changements prévus par le `L45` visent un défaut réel.

**Classification :** mesure seule (aucun fichier de `v2engine/`). **Critère d'arrêt :** une série, une extension au plus ; aucun code du `L45` avant la réponse du propriétaire sur ce résultat.

**Blocked by :** rien. **Bloque :** `L45` (code des `25a` et `25c`).

## Ce que le code fait aujourd'hui (lu le 29/12/2026)

- Deux ou trois coéquipiers appellent à la fois (`cerveau.CALLER_CAP`) ; les autres tiennent leur place.
- L'appelant choisit parmi 12 points autour de sa place, dans un rayon réglé par Off the Ball (`off_ball.choose_space`), note l'espace **au moment du choix**, puis y va à 55 % de sa vitesse, pendant 3 s au plus.
- Un porteur pressé ne reçoit aucune aide : le rôle `SOUTIEN` n'est jamais pris en match (`cerveau.interpret`).

## Contrat, écrit avant toute mesure

Seuils d'instrument ; aucun n'est une constante du moteur.

### A. Où se perd l'effet d'Off the Ball ?

Matchs réglés comme à l'`ATT-02c2` : joueurs de champ d'une équipe à 85, de l'autre à 60, puis l'inverse, même graine. Écart relatif 85 contre 60, intervalle à 95 % par graine.

| Maillon | Mesure |
|---|---|
| A1 choix | adversaire de champ le plus proche du point choisi, à l'instant du choix (m) |
| A2 course | adversaire de champ le plus proche du joueur, quand sa course finit, son équipe ayant encore le ballon (m) |
| A3 service | adversaire le plus proche de l'appelant servi, au dernier pas où le passeur tient le ballon (m), camp adverse |
| A4 passe | le même adversaire le plus proche, à la réception (m) |
| A5 toutes réceptions | réceptions en camp adverse sans adversaire à 3 m, tous receveurs, part (mesure nulle à l'`ATT-02c2`) |

**Trois états par maillon** (sens attendu : + partout) :
- **gardé** : écart d'au moins 5 %, intervalle au-dessus de 0, et (A2 à A4) au moins la moitié de l'écart d'A1 en mètres encore là ;
- **perdu** : borne haute sous 5 %, ou borne haute de cette part sous la moitié ;
- **non tranché** : tout le reste. Jamais une cause : extension, puis propriétaire.

**Cause = premier maillon qui n'est pas gardé, s'il est perdu** :
- A1 : le **choix** ; A2 : l'espace se perd pendant la **course** ; A3 : le **service** (on sert l'appelant marqué) ; A4 : la **passe** (l'adversaire revient pendant qu'elle voyage) ; A5 : la **dilution**, si l'appelant reçoit plus souvent seul ; sinon « il reçoit plus loin, sans être plus souvent seul ».
- A5 gardé : l'`ATT-02c2` n'est pas retrouvé, sonde suspecte, arrêt.
- **Mélange** : le maillon perdu est gardé sur les seuls appels vers un espace ; écrit tel quel (« plus d'appels dans le dos, donc plus près des défenseurs »), puis la suite de la chaîne se lit sur ces seuls appels. Perdu tous appels confondus et non tranché vers un espace : non tranché (mélange possible), extension.

Limites : A1 et A2 portent sur toutes les courses, A3 et A4 sur les seuls appelants servis en camp adverse (une sélection s'y ajoute). Les distances fondent pour tous entre le choix et la réception (environ 7,8 puis 3,9 m aux essais) : un effet resté égal en pourcentage tombe à la moitié en mètres, et A4 sortirait alors « non tranché ». Écarts donnés aussi en mètres.

Rapportés sans vote : l'appelant seul au départ de la passe, puis à la réception (parts) ; part des réceptions qui vont à un appelant ; distance au départ de la course et espace gagné pendant la course ; motifs de fin.

### B. Chercher les espaces en lisant le jeu (`25a`) apporterait-il quelque chose ?

Vraies notes. À chaque recherche d'espace avec un porteur, le meilleur point au sens du moteur (passe à 0,7 ou plus d'abord, puis distance à l'adversaire) est comparé entre :
- la **grille** actuelle ;
- les points **lus dans le jeu** qu'annonce le `25a` : lignes ouvertes depuis le porteur, entre les lignes adverses, dans le dos du marqueur, dans le rayon d'Off the Ball du joueur ;
- le **plafond** : tous les points du même rayon, tous les 2 m, que personne ne pourrait dépasser.

Mesures : part des recherches où au moins un espace est trouvable (B1) ; distance du meilleur point à l'adversaire (B2).
- **Utile** : les points lus dans le jeu gagnent au moins 10 points sur B1, ou 15 % sur B2, borne basse au-dessus du seuil.
- **Inutile** : le plafond lui-même reste sous les deux seuils, borne haute comprise.
- **Ambigu** : tout le reste.

**Condition commune :** l'espace gagné doit survivre à la course. Part gardée = (distance à l'adversaire en fin de course − au départ) / (distance promise au choix − au départ), sommes sur les courses vers un espace **menées à terme** (point atteint à 2 m près, ou nouvelle recherche au bout du délai) ; celles coupées parce que le joueur est servi ou change de rôle sont comptées à part. Borne haute sous un tiers : le `25a` n'est pas codé en premier. Tiers dans l'intervalle : B est ambigu.
- **Cette condition décide du `25a`, et d'elle seule vient « espace perdu » ; la règle A nomme la cause d'Off the Ball.** Si les deux désignent des moments différents, les deux sont présentés au propriétaire, le plus tôt dans l'action d'abord (choix, course, service, passe).
- La perte est coupée en deux : le point visé s'est refermé (distance promise − distance au même point à la fin), ou le joueur n'y est pas (le reste). La part au-dessus de la moitié, intervalle compris, nomme la perte ; sinon, les deux. Le point choisi étant le meilleur de douze, il se dégrade en partie tout seul : « refermé » ne prouve pas une réaction de la défense.
- **Dit d'avance** : aux essais, la part gardée est sous un tiers. La condition fermera donc probablement le `25a` ; le seuil, écrit avant les essais, n'est pas changé.
- Limites de B : positions vraies des adversaires et non perçues, ce qui avantage le `25a` ; hors-jeu non ramené, **ce qui le désavantage** (sens corrigé après la série, A1 de l'expert ; 41 à 43 % des meilleurs points sont au-delà de la ligne ; une fois ramenés, gains en distance de + 2,4 % et + 8,8 % au lieu de + 1,7 % et + 7,7 %, essai du contrôleur).

### C. Le porteur pressé manque-t-il de solutions courtes (`25c`) ?

Même lecteur sur le moteur (vraies notes) et sur les 20 matchs réels SkillCorner. **Épisode** : premier instant, lu toutes les 0,5 s, où un porteur de champ a un adversaire de champ à 3 m ou moins, une fois par conduite. **Solution courte** : coéquipier de champ entre 5 et 20 m, passe au sol à 0,7 ou plus selon la formule du moteur, notes toutes ramenées à 60 des deux côtés pour ne comparer que les positions.
- C1 : part des épisodes sans aucune solution courte. C2 : part avec deux ou plus.
- C3, moteur seul : dans les épisodes sans solution, part où un coéquipier qui n'appelle pas pourrait être en 2 s sur un point à 8-15 m du porteur, passe à 0,7 ou plus, à 8 m des autres.
- **Utile** : C1 dépasse le réel d'au moins 5 points, intervalle au-dessus de 0, et C3 vaut au moins la moitié de cet écart rapporté à C1.
- **Inutile** : borne haute de l'écart sous 5 points : le porteur pressé n'est pas plus seul qu'au réel.
- **Ambigu** : tout le reste, et tout cas où l'écart brut et l'écart à répartition égale par tiers du terrain ne sont pas du même côté de 5 points.
- Sensibilités, sans vote : tous les instants pressés ; solution lue par la seule géométrie (aucun adversaire à 1,5 m de la ligne).
- Limite connue avant la série : notre porteur est pressé bien plus souvent que le vrai (D-77 ; à l'essai, 71 % des images contre 12 %). C compare donc des porteurs pressés entre eux, pas le nombre de fois où ils le sont.

### D. Ce que voit le propriétaire (remarque du 08/12/2026), sans vote

Coéquipiers du porteur, moteur contre réel, mêmes instants : part du temps sous 1 m/s ; part au-dessus de 14,4 km/h ; distance au porteur du 1er, du 2e et du 3e coéquipier le plus proche ; coéquipiers à moins de 10 m.

### Ce qu'on fera (DEC-108)

| Résultat | Suite proposée au propriétaire |
|---|---|
| B utile, espace gardé | code du `25a` |
| B inutile, ou espace perdu | pas de `25a` tel qu'écrit ; correctif visant la perte mesurée |
| A nomme une cause | correctif d'Off the Ball visant ce moment, avis de Fred, puis propriétaire |
| A non tranché après l'extension | aucune cause écrite ; D-131 reste ouverte, propriétaire |
| C utile | code du `25c` |
| C inutile | pas de `25c` tel qu'écrit |
| Ambigu | extension unique, graines neuves ; encore ambigu : propriétaire |

**Séries** : A, 36 graines jouées dans les deux sens, 72 matchs ; B, C, D, 36 matchs aux vraies notes ; graines 12 000 à 12 035, extension 12 100 à 12 135. **Lecture de l'extension, pour A, B et C** : elle se réunit à la première série, et c'est la lecture réunie (72 graines) qui décide ; chaque moitié est donnée aussi, seule. **Puissance**, lue sur les seules largeurs d'intervalle : demi-largeur de 3 points au plus pour B1 et C1, sinon extension ; pour A, l'état « non tranché » joue ce rôle (demi-largeur visée : 5 % au plus).

## Validation de la sonde (29/12/2026, avant la série)

`scripts/sonde_demarquage.py`, `tests/test_sonde_demarquage.py` (81 tests, dont 17 ajoutés après le refus du contrôle qualité).

- **Elle ne change pas le match** : deux matchs entiers, vraies notes (graine 3) et Off the Ball réglé (graine 4), empreintes identiques avec et sans la sonde, avant et après les corrections du contrôleur ; environ 250 s par match dans les deux cas (cloud).
- **La grille recalculée est celle du moteur** : 0 espace choisi hors de la grille ; sur 25 scènes au hasard, même meilleur point que `off_ball.choose_space`.
- **Recalcul indépendant, moteur** : 736 courses d'un match de 15 min reprises depuis les seules positions brutes ; distances au départ et à la fin retrouvées à 0,04 m en médiane, 0,05 m au 95e centile (arrondi du relevé). 98 réceptions d'un match de 12 min, distance au départ de la passe et à la réception : 98 retrouvées, écart de 0,05 m au plus.
- **Recalcul indépendant, réel** : 10 épisodes d'un match SkillCorner repris depuis les images brutes : porteur, adversaire à moins de 3 m et nombre de solutions par la géométrie, 10 sur 10.
- **A5 est bien la mesure de l'`ATT-02c2`** : contrôleur, graine 4, 15 min, mêmes réceptions et mêmes « seul » que `scripts/sonde_choix.py`.
- **L'issue « espace gardé » est atteignable** : même lecture, adversaires laissés où ils étaient au choix : part gardée 54 % (deux matchs), au-dessus du tiers.
- **34 fautes plantées** dans une copie de la sonde (camp inversé, gardien compté, tirage en plus, service lu à la réception, etc.) : toutes vues par les tests.
- **Porteur pressé** : 71 % des images au moteur contre 12 % au réel. Vérifié à part (adversaire le plus proche, médiane 1,6 m contre 6,9 m) : défaut du moteur déjà connu (D-77), pas de la sonde.

**Contrôleur de sonde, passage 1 (29/12/2026) : `À CORRIGER`**, trois défauts, tous corrigés avant la série : (1) A3 accusait le service sans avoir lu l'espace au départ de la passe ; dans ses essais, l'appelant est servi seul 84 et 88 % du temps et ne l'est plus qu'à 58 et 56 % à la réception ; (2) « non établi » était pris pour « absent », et un reste minuscule pour un effet gardé ; (3) la part gardée mêlait des courses interrompues et contredisait la règle A. **Passage 2 : `À CORRIGER`**, deux précisions de la règle A, série possible sans troisième passage une fois faites telles quelles (faites) : non tranché vers un espace, lecture de l'extension. Repris aussi : courses reprises, issue de C quand les tiers du terrain contredisent l'écart brut.

**Chiffres vus avant la série** (essais, graines 3, 4 et 5, hors série ; ce ne sont pas des résultats) :
- B, deux matchs entiers : gain des points lus dans le jeu + 3,2 points et + 4,0 % de distance ; plafond + 6,9 points et + 11,6 % ; part gardée 21 % ;
- C, mêmes matchs : sans solution 8,2 % contre 7,3 % au réel ; à répartition égale, + 3,5 points ; soutien possible 93 % ;
- A, une seule graine dans ses deux sens (aucune valeur statistique) : choix + 3,4 % (+ 5,2 % vers un espace), fin de course + 0,3 %, réception − 9,8 %.

**Écrit après des essais, avant la série** : les trois états, l'effet minimal de 5 % et la moitié à garder (avant les chiffres d'A ci-dessus) ; la lecture de la chaîne sur les seuls appels vers un espace après un mélange (après eux : « mélange » seul n'expliquait pas la suite) ; la coupure de la perte en deux, les motifs de fin, le contrôle par tiers du terrain, la limite D-77. Seuils de B et de C inchangés depuis la première écriture.

### Correction après la série (refus du contrôle qualité, 29/12/2026)

- **Défaut** : la condition commune de B porte sur les courses « menées à terme » (point atteint, ou nouvelle recherche **au bout du délai**). La sonde y rangeait aussi les nouvelles recherches **avant** le délai de 3 s (contre-attaque, plan de passe). La règle écrite est la bonne ; c'est la sonde qui est corrigée. Aucun seuil ne change.
- **Correction** : motif de plus, « interrompue » (nouvelle recherche avant le délai, loin du point), comptée à part. Tests ajoutés : ce motif, appel dans le dos tenu, ballon mort, gardien porteur ou receveur, lecture du suivi réel ; 22 fautes plantées de plus, 22 prises.
- **Essai** (graines 12000 à 12003, déjà lues) : empreintes, recherches d'espace, lecture C et D, et tous les comptes de courses identiques, sauf ceux des courses menées à terme ; 1 323 courses interrompues sur 17 334 ; part gardée de 24,0 à 26,8 % [23,7 ; 29,9].
- **Contrôle de sonde, passage 3** (29/12/2026) : `À CORRIGER`, sur la seule règle de lecture (population et neutralité correctes ; sur un match, les 162 courses interrompues sont 99 contre-attaques et 63 plans de passe selon le moteur). Une première rédaction ajoutait une règle après lecture des chiffres : retirée. Passage 4 : `SÉRIE POSSIBLE`.
- **Dit avant le rejeu** : 36 matchs aux vraies notes, mêmes graines (12000 à 12035).
  - Toute différence hors des comptes « terme », « relancée » et « interrompue » arrête la lecture.
  - **Le contrat s'applique à la lettre, sans amendement.** Il ferme le `25a` de deux façons : plafond sous les deux seuils, et part gardée sous un tiers, borne haute comprise. Le plafond ne change pas au rejeu. Si la part gardée ferme aussi : inutile. Si elle ne ferme pas (tiers dans l'intervalle, ou au-dessus), les deux lignes du contrat se contredisent : le `25a` est rendu ambigu et soumis au propriétaire. (Au-dessus du tiers, borne basse comprise, la lettre dirait « inutile » par le plafond ; le soumettre est plus prudent que le contrat.)
  - **Pas d'autre extension** : la seule permise a été jouée pour A. C et D ne sont pas relus.
  - La coupure de la perte (point refermé, ou joueur pas au point) est relue sur la même population, avec la même règle (moitié, intervalle compris). Les nouvelles valeurs remplacent les anciennes partout ; l'ancienne part gardée, 20,5 % [19,4 ; 21,6], reste citée ici comme chiffre faux.
- **Limite** : une course à moins de 2 m de son point quand le joueur est servi ou change de rôle est comptée « atteinte » (63 sur 1 316 sur une mi-temps, sans effet sur la part gardée).
- **Résultat du rejeu** : 36 empreintes identiques ; aucune différence hors des comptes annoncés. 11 881 courses vers un espace interrompues sur 156 122 (7,6 %). Part gardée **23,0 % [21,7 ; 24,2]**, borne haute sous un tiers : les deux lignes du contrat ferment, `25a` **inutile**. Point visé refermé : 47,6 % [45,9 ; 49,3] de la perte (41,9 % avant).

## Résultats (29/12/2026, GitHub, moteur `b8f28a99`)

Série : 72 matchs réglés et 36 aux vraies notes, graines 12 000 à 12 035 (`mesures/L45a-serie.log`). A est sorti « non tranché » : extension unique de 72 matchs, graines 12 100 à 12 135 (`mesures/L45a-extension.log`) ; la lecture réunie (72 graines, 144 matchs) décide. Un lot figé par GitHub avant de jouer a été relancé, mêmes graines, même code.

### A. Off the Ball : non tranché, aucune cause nommée

| Maillon, lecture réunie | 85 | 60 | Écart | Part de l'écart du choix | État |
|---|---|---|---|---|---|
| A1 choix (m) | 8,59 | 8,16 | + 5,1 % [+ 4,1 ; + 6,1] | — | gardé |
| A2 fin de course (m) | 6,74 | 6,44 | + 4,6 % [+ 3,6 ; + 5,7] | 71 % [63 ; 79] | **non tranché** |
| A3 départ de la passe (m) | 6,79 | 6,56 | + 3,4 % [+ 2,1 ; + 4,7] | 53 % [33 ; 76] | perdu |
| A4 réception (m) | 4,27 | 4,17 | + 2,3 % [+ 0,8 ; + 3,8] | 23 % [8 ; 38] | perdu |
| A5 réceptions seul, tous (part) | 0,645 | 0,653 | − 1,1 % [− 2,1 ; − 0,2] | — | perdu |

- Règle : premier maillon non gardé, A2, non tranché après l'extension : **aucune cause écrite, D-131 reste ouverte**. L'extension seule laissait déjà A1 non tranché (+ 5,0 %, intervalle + 3,8 à + 6,1).
- « Non tranché » vient d'un effet collé au seuil de 5 % (A1 + 5,1 %, A2 + 4,6 %), pas d'un manque de matchs.
- Ce que les chiffres disent sans désigner de cause : l'avantage est petit dès le choix (0,43 m) et diminue à chaque étape (0,30, puis 0,23, puis 0,10 m).
- Sans vote : le mieux noté gagne plus d'espace en courant (0,47 contre 0,31 m), mais atteint moins souvent son point (50 contre 60 %) ; il part plus dans le dos (10,9 contre 6,9 % des appels) ; ses coéquipiers qui n'appellent pas reçoivent un peu moins souvent seuls (− 2,2 %).
- Pour tous, à 85 comme à 60 : l'appelant est seul dans 87 % des cas quand la passe part, 62 à 63 % quand il reçoit ; l'adversaire passe d'environ 6,7 à 4,2 m pendant que le ballon voyage. C'est la plus grosse perte mesurée. **Le départ de la passe n'a pas de repère réel** : rien ne dit si cette perte est anormale. À la réception, un écart est connu (`L194-analyse-100.log`, moteur d'avant le `L195`, à remesurer) : ballon reçu d'un coéquipier avec un adversaire à 3 m ou moins, 27,2 % contre 14,6 % au réel.

### B. Espaces lus dans le jeu (`25a`) : inutile

- Points lus dans le jeu : + 4,6 points d'espaces trouvables [+ 4,3 ; + 4,9], + 5,0 % de distance [+ 4,6 ; + 5,5]. **Plafond, tous les points du rayon : + 8,7 points [+ 8,3 ; + 9,1] et + 13,6 % [+ 12,8 ; + 14,4]**, sous les deux seuils (10 points, 15 %), mais **près de celui de distance** : le hors-jeu non ramené enlève environ 1 point au plafond (essai du contrôleur), et la distance peut baisser quand un point trouvable passe devant un point plus libre. À lui seul, le plafond ne ferme donc pas solidement le `25a`.
- **La conclusion solide vient de la condition commune** : part de l'espace gagné gardée, **23,0 % [21,7 ; 24,2]**, pour un tiers exigé (départ 6,2 m, promis 8,2, fin 6,6). Contrôle, adversaires figés : 57,8 %. Valeurs du rejeu (`L45a-rejeu.log`), sous la définition écrite.
- Perte : 52 % parce que le joueur n'est pas au point visé, 48 % [45,9 ; 49,3] au point visé lui-même : « le joueur n'y est pas » selon la règle, de très peu. 56 % des courses atteignent leur point ; 12 % sont relancées au bout du délai ; 8 % interrompues avant (contre-attaque, plan de passe) ; 18 % abandonnées pour un autre rôle ; 6 % servies en route.

### C. Soutien au porteur pressé (`25c`) : inutile

- Sans solution courte : 8,6 % [8,1 ; 9,1] contre 7,3 % [6,4 ; 8,2] au réel, + 1,3 point [+ 0,2 ; + 2,3] ; à répartition égale par tiers du terrain, + 4,3 points [+ 3,3 ; + 5,4]. L'écart existe mais reste sous 5 points ; à répartition égale, l'intervalle touche ce seuil. La sonde juge l'écart brut sur sa borne haute et l'écart à répartition égale sur sa valeur centrale, ce que le contrat ne précisait pas ; en valeurs centrales, l'issue est la même ; en bornes hautes des deux côtés (2,3 et 5,4 points), elle serait ambiguë.
- Une solution de plus serait presque toujours possible en 2 s (94,5 %), mais elle ne comblerait pas un manque marqué.
- Sensibilité : sur tous les instants pressés, + 5,3 points ; l'écart vient alors aussi des porteurs qui restent pressés (D-77).

### D. Coéquipiers du porteur, moteur contre réel (sans vote)

| Mesure | Moteur | Réel |
|---|---|---|
| Sous 1 m/s | 12,3 % | 13,8 % |
| Au-dessus de 14,4 km/h | 7,3 % | 13,9 % |
| Coéquipier le plus proche, 2e, 3e | 7,4, 11,7 et 15,4 m | 11,2, 14,9 et 18,4 m |
| Coéquipiers à moins de 10 m | 1,2 | 0,6 |
| Porteur pressé, part des images (D-77) | 71,7 % | 12,2 % |

Au réel, les vitesses ne portent que sur les joueurs vus par la caméra.

La remarque du 08/12/2026 se retrouve en partie : pas plus d'immobiles qu'au réel, mais des coéquipiers **trop près du porteur** et deux fois moins souvent en course rapide.

### Suite, soumise au propriétaire (avis de Fred, niveau 3, DEC-332 proposée)

- **Fred** : fermer le `L45` sans code ; ouvrir le `L190` par une mesure, moteur contre réel, de l'espace du receveur au départ puis à l'arrivée de la passe (question déjà posée par D-59). D-131 reste ouverte. Deux dettes : coéquipiers trop près du porteur (D-135), appels trop courts et trop lents (D-136).
- **Écart avec le contrat ci-dessus** : il prévoyait, `25a` inutile, un correctif visant la perte pendant la course. Fred le déconseille en premier : être exactement au point visé rendrait au plus 0,8 m (7,4 contre 6,6 m), une course compte comme arrivée dès 2 m du point, et courir plus vite touche une constante et la charge de course.
- **`25c`, à présenter tel quel** : inutile selon la règle, mais près du seuil ; ce n'est pas une absence démontrée.
- **Non mesuré ici** : le décalage quand l'axe est fermé (propriétaire, 09/12/2026) et le corps ouvert avant la passe (propriétaire, 24/11/2026) ; ils ne disparaissent pas avec le lot.
- Aucun code, aucun changement de statut du `L45` avant la réponse du propriétaire.

## Estimation

3 h : analyse 45 min, sonde 60 min, tests 30 min, lecture, documentation et clôture 45 min. Confiance moyenne. Machine à part : séries environ 40 min (GitHub), lecture du réel 10 min, suite complète environ 25 min.

## Acceptance criteria

- [x] Aucun fichier de `v2engine/` dans le diff
- [x] Sonde validée sur de vrais matchs (DEC-185) : empreinte inchangée, comptes et cas relus
- [x] Contrôleur de sonde avant la série (DEC-260)
- [x] Cause d'Off the Ball nommée par la règle A, ou extension jouée : extension jouée, aucune cause nommée
- [x] `25a` et `25c` classés utile, inutile ou ambigu : inutiles
- [x] Mesures D rapportées, moteur contre réel
- [x] Suite complète passée, compte cité avec la machine : 5 765 passés, 0 ignoré (cloud, 27 min 30 ; 5 701 attendus et 64 nouveaux) ; puis 17 tests ajoutés après le contrôle qualité, fichier rejoué (81 passés), moteur inchangé : **5 782**

**Temps réel :** environ 2 h 30 pour 3 h estimées (− 17 %), correction après refus comprise : outils des sondes précédentes repris tels quels, documentation écrite pendant la suite. Machine : série 34 min (dont un lot figé, relancé), extension 12 min, rejeu 9 min, suite 27 min 30.

## Comments

- 29/12/2026, Claude : moteur inchangé ; aucune décision du propriétaire engagée par ce ticket. Fred consulté après la série (niveau 3) : DEC-332, proposée.
- 29/12/2026, passage 1 (empreinte `ff642d87`) : expert `APPROVED_WITH_RESERVATIONS`, deux réserves `RÉDACTION`, aucune `FOND`. A1 : le plafond ne ferme pas solidement le `25a`, c'est la part gardée ; une limite était donnée dans le mauvais sens. A2 : « presque rien » trop fort dans les résumés. Corrigées, avec A3 et A4 (facultatives).
- 29/12/2026, passage 2 (empreinte `9fe9c612`) : expert `APPROVED` ; contrôle qualité **`REFUSÉ`** : courses interrompues avant le délai comptées « menées à terme », tests manquants. Sonde corrigée, 36 matchs rejoués (branche `mesure/L45a-3`) : part gardée 23,0 % au lieu de 20,5 %, `25a` toujours inutile. Voir « Correction après la série ».
- 29/12/2026, passage 3 (empreinte `afffae25`) : expert `APPROVED` ; contrôle qualité **`REFUSÉ`**, rédaction seule : « 23 % de l'espace visé » dans les résumés, au lieu de 23 % du gain espéré. Corrigé ; deux tests renforcés (changement de période, gardien porteur).
- 29/12/2026, passage 4 (empreinte `3ddeadcd`) : contrôle qualité `VALIDÉ` ; expert `APPROVED_WITH_RESERVATIONS`, une réserve `RÉDACTION` : dire que le `25c` serait ambigu si les deux écarts se lisaient en bornes hautes. Corrigée (section C).
- 29/12/2026, passage 5 (même empreinte) : expert `APPROVED`, contrôle qualité `VALIDÉ`, clôture `VALIDÉ`. Suite du `L45` (DEC-332) : attend le propriétaire.
