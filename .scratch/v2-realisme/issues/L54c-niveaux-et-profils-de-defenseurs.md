# L54c: Niveaux et profils de défenseurs (mesure seule)

**Status:** livré (25/12/2026), validé expert + QC

**Origine :** découpage du `L54` (DEC-253, 23/12/2026) ; reprend le ticket `40`. Phase 2, dernier ticket avant `ATT-02` ; la phase 3 l'attend. Délégation du propriétaire du 25/12/2026 : « Go l54c puis enchaine automatiquement sur les suivants. Considére que je valide automatiquement toutes les recommandations d'experts ».

**En quoi il consiste :** rien ne change dans le jeu. On vérifie qu'un défenseur fort se distingue d'un faible (placement, lecture, duel, relance) et que quatre profils se reconnaissent, chacun avec sa faiblesse : relanceur, stoppeur, défenseur de couverture, latéral défensif.

**Classification :** mesure seule. **Critère d'arrêt :** la série et au plus une extension ; aucun réglage, aucun code moteur. Un profil sans signature ou sans contrepartie devient une dette nommée, porteur de lecture `ATT-02`, sans nouveau ticket (DEC-108).

**Blocked by :** `L54a`, `L54b1`, `L196`, `L54b2a`, `L54b2b`, `L197` (D-88), `L198` (D-87). **Bloque :** `ATT-02`, phase 3.

## Contrat figé avant toute série (DEC-277, Fred, niveau 3)

**Partage avec `ATT-02`** : ici, le défenseur entier (six notes ensemble, puis profils) ; là-bas, chaque attribut seul entre 60 et 85 (le « chacun seul » du `40`).

**Qui est réglé** : tous les centraux (`DC`) d'une équipe, ou tous ses latéraux (`LB`, `RB`, `LWB`, `RWB`). Partout ailleurs, les défenseurs des deux équipes sont à la médiane de leur poste ; les autres joueurs gardent leurs vraies notes. Chaque affiche est jouée deux fois, rôles inversés, même graine.

**Réglage après la composition** (`match._build_players`), notes et champ `pace` compris : même joueur, même place, même rôle, même intensité de style. Sinon le moteur alignerait d'autres joueurs. Limite : l'effet du profil par le style (écartement des centraux à la relance, place du latéral avec ballon) n'est pas mesuré ; pour les latéraux, le rôle que donnerait chaque jeu de notes est compté à part, sans match.

**Notes** : dixième centile, médiane et neuvième décile des titulaires de Ligue 1 (41 centraux, 34 latéraux, composition du moteur, relevé du 25/12/2026 : `mesures/L54c-notes.py`, `mesures/L54c-notes.log`).

| Note | Centraux bas / médiane / haut | Latéraux bas / médiane / haut |
|---|---|---|
| Positioning | 61 / 72 / 80 | 41 / 69 / 80 |
| Anticipation | 57 / 75 / 87 | médiane 70 |
| Marking | 63 / 70 / 80 | 47 / 63 / 79 |
| Tackling | 62 / 73 / 80 | 48 / 72 / 84 |
| Decisions | 56 / 67 / 77 | médiane 70 |
| Composure | 55 / 65 / 74 | médiane 60 |
| Passing | 50 / 60 / 70 | 55 / 65 / 70 |
| First Touch | 50 / 60 / 65 | médiane 65 |
| Vision | 41 / 55 / 65 | médiane 60 |
| Strength | 66 / 78 / 85 | médiane 60 |
| Aggression | 57 / 76 / 90 | médiane 60 |
| Pace | 55 / 65 / 75 | médiane 70 |
| Crossing | non réglé | 54 / 73 / 86 |
| Dribbling | non réglé | 53 / 61 / 73 |

**Bras** (notes non citées : médiane du poste) :

| Bras | Haut | Bas |
|---|---|---|
| neutre | aucune | aucune |
| niveau haut / niveau bas | Positioning, Anticipation, Marking, Tackling, Decisions, Composure | les mêmes |
| relanceur | Passing, First Touch, Composure, Vision | Tackling, Strength, Aggression, Marking |
| stoppeur | Aggression, Strength, Tackling | Positioning, Anticipation, Passing |
| couverture | Positioning, Anticipation, Pace | Aggression, Strength, Passing |
| latéral défensif | Marking, Tackling, Positioning | Crossing, Dribbling, Passing |
| latéral offensif (contraste, pas un cinquième profil) | Crossing, Dribbling, Passing | Marking, Tackling, Positioning |

Bravery et Concentration ne sont pas branchés : exclus. Heading est branché mais hors de la définition du `40` : non réglé.

**Profils : une signature, une contrepartie, jugées contre les autres profils.** Reconnaître un stoppeur, c'est le distinguer d'un relanceur, pas d'un joueur théorique. Contre un central médian, un vrai stoppeur ne tente qu'environ 13 % de tacles de plus (calcul sur `duel.attempt_tackle_probability`) ; ce second chiffre est rapporté, sans décider.

| Profil | Signature | Contre | Contrepartie | Contre |
|---|---|---|---|---|
| Relanceur | passes qui cassent une ligne et reçues, pour 100 passes (+) | stoppeur et couverture | duels gagnés, par 30 min de ballon adverse (-) | stoppeur |
| Stoppeur | tacles tentés, par 30 min de ballon adverse (+) | relanceur et couverture | fautes par tacle tenté (+) | couverture |
| Couverture | passes adverses coupées, pour 100 passes adverses (+) | stoppeur et relanceur | duels gagnés (-) | stoppeur |
| Latéral défensif | réceptions adverses dans son couloir, à 35 m ou moins du but, avec lui à 3 m, part (+) | latéral offensif | passes vers l'avant de 10 m ou plus réussies, pour 100 passes (-) | latéral offensif |

**Niveau : quatre dimensions**, haut contre bas.

| Dimension | Mesure | Sens |
|---|---|---|
| Placement | distance moyenne à la place demandée, défense placée, joueurs dont le rôle est de tenir ou rejoindre leur place (un presseur en est loin à raison) ; proxy : la place demandée a ses propres défauts, D-86 et D-88 | - |
| Lecture | passes adverses coupées, pour 100 passes adverses | + |
| Duel | part des duels disputés gagnés | + |
| Relance | conduites pressées (adversaire à 3 m ou moins) dont l'équipe perd le ballon en 5 s, part | - |

**Définitions.** *Duel disputé* : tacle tenté (debout ou glissé), contournement ou crochet subi ; une faute ou un tacle raté est perdu par le défenseur. *Casse une ligne* : 10 m gagnés et 3 adversaires dépassés (`diagnostic_entonnoir`). *Duel gagné* : ballon contré compris, même resté libre. *Passe coupée* : premier toucher d'un défenseur du groupe sur une passe adverse (perte « passe interceptée »), pas forcément une récupération ; remises en jeu exclues ; passes adverses : centres et passes du gardien compris. *Conduite pressée* : première décision pressée de chaque conduite (le porteur redécide toutes les 0,5 s) ; la perte est celle de l'équipe, même après une passe réussie. *Axe* (indicateur direct du placement, sans vote) : réceptions adverses dans l'axe à 35 m ou moins, sans central ni latéral à 3 m ; un milieu proche n'est pas vu. *Couloir* : à plus de 20,16 m de l'axe, du côté du latéral. Ballon adverse : ballon tenu par un joueur de champ adverse.

**Seuils.** Écart relatif = écart / moyenne des deux bras. Intervalle à 95 % par rééchantillonnage des graines (les deux sens d'une affiche restent ensemble).
- **Reconnu** : intervalle hors de 0 dans le bon sens et écart d'au moins 15 % contre **chacun** des profils cités ; contrepartie : intervalle hors de 0.
- **Établi, peu visible** : hors de 0, mais sous 15 %. Dette, chiffre transmis à `ATT-02`.
- **Contrepartie absente** (intervalle entier dans ± 15 %, ou sens inverse) : « profil sans faiblesse », dette. **Ambiguë ou non jugeable : « contrepartie non tranchée »**, jamais « sans faiblesse ».
- **Négatif** : intervalle entier dans ± 15 % sans effet établi, ou sens inverse. Dette, `ATT-02` nomme l'attribut et le lot correcteur.
- **Ambigu** : le reste. Une extension de 54 graines (2450 à 2503), jugées seules ; puis dette « non tranché ». Une absence d'effet ne se démontre que si l'écart détectable est d'environ 13 % ou moins : le pilote dit, mesure par mesure, si « négatif » est atteignable ; sinon l'issue est « non tranché ».
- **Non jugeable en match** (pilote) : signature « non jugeable », dette ; ni « reconnu », ni « absent ».
- **Niveau** : « se distingue » si au moins 3 dimensions sur 4 sont établies (Holm sur les 4), dont 2 à 15 % ou plus, aucune en sens inverse ; « non tranché » si les dimensions ambiguës ou non jugeables suffiraient à atteindre ce compte ; sinon « ne se distingue pas ». Haut contre médiane est rapporté ; « un bon se distingue d'un moyen » ne s'écrit que si cet écart exclut 0.
- **Pas de surhomme** : au niveau haut, le porteur gagne au moins 20 % des duels disputés (borne basse ; seuil d'instrument, sans source).

**Défauts collectifs connus** (D-86, D-87, D-88) : présents dans tous les bras, ils s'annulent dans l'écart mais peuvent cacher une signature. Une signature défensive non établie (stoppeur, couverture) est relue ballon à 40-70 m du but défendu ; présente là seulement : dette « masquée par la ligne trop haute ». Cette relecture ne change jamais le verdict.

**Série** : graines 2205 à 2258 (54, soit 6 fois les 9 affiches distinctes). Neutre 54 matchs, sept autres bras 108 : **810 matchs**. L'intervalle par affiche (8 degrés de liberté) est rapporté à côté.

**Pilote aveugle** : 36 matchs du seul bras neutre (graines 2259 à 2294), pour la moyenne et la dispersion de chaque mesure, sans montrer aucun effet de profil. Écart détectable à 80 % = 2,8 × √2 × erreur-type relative du rapport agrégé, dispersion prise par match et par équipe, la plus grande des deux gardée (au bras neutre, les deux équipes d'un match s'opposent). À 25 % ou moins avec 54 graines : la série part. Au-delà : bras concernés agrandis à 108 graines (2331 à 2384 en plus). Encore au-delà : mesure déclarée « non jugeable en match » avant la série. Aucune mesure de remplacement après lecture d'un bras de profil.

**Pilote lu (25/12/2026, 36 matchs, bras neutre, `mesures/L54c-pilote.log`), plan de série arrêté avant toute lecture d'un bras de profil :**

| Mesure | Au bras neutre | Écart détectable, 54 graines | 108 graines | « Négatif » atteignable |
|---|---|---|---|---|
| tacles tentés, 30 min | 5,2 | 19,0 % | 13,4 % | non |
| duels gagnés, 30 min | 3,1 | **26,6 %** | 18,8 % | non |
| fautes par tacle | 0,55 | 19,1 % | 13,5 % | non |
| part des duels gagnés | 0,43 | 18,9 % | 13,4 % | non |
| passes coupées, pour 100 | 1,9 | 16,9 % | 11,9 % | à 108 graines |
| passes cassant une ligne, pour 100 | 13,9 | 10,3 % | 7,3 % | oui |
| passes vers l'avant, pour 100 | 18,4 | 14,9 % | 10,6 % | non |
| pertes sous pression | 0,17 | 9,5 % | 6,7 % | oui |
| distance à la place | 3,7 m | 3,8 % | 2,7 % | oui |
| couloir, lui à 3 m | 0,15 | 22,4 % | 15,8 % | non |

- Seuls les duels gagnés dépassent 25 % à 54 graines ; ils servent de contrepartie au relanceur et à la couverture, contre le stoppeur. **Ces trois bras passent à 108 graines** (2331 à 2384 en plus, 324 matchs) ; toutes leurs mesures se lisent alors sur les 108. Les autres bras restent à 54.
- Total : 810 + 324 = **1 134 matchs**.
- Relecture à 40-70 m, sans vote : tacles non jugeables (26,6 % à 108 graines), passes coupées lisibles à 108.
- **Extension fixée avant lecture** : même taille que la série pour les bras concernés, sinon elle serait moins précise que ce qu'elle doit départager : 54 graines (2450 à 2503), ou 108 (2450 à 2557) pour relanceur, stoppeur et couverture. Jugée seule.
- Lecture unique, après les quatre tranches ; compte des matchs contrôlé avant (270, 270, 270, 324, sans doublon). Les trois bras à 108 graines se comparent au neutre sur 54 graines, pour information.

**Effet à l'écran, par signature :**

| Profil | Ce que ferait le joueur | Indicateur |
|---|---|---|
| Relanceur | sa passe traverse une ligne adverse et arrive | passes qui cassent une ligne, reçues |
| Stoppeur | il va au contact du porteur au lieu d'attendre | tacles tentés |
| Couverture | il touche la passe avant l'attaquant | passes coupées |
| Latéral défensif | l'ailier reçoit avec lui sur le dos | réceptions du couloir avec lui à 3 m |
| Niveau haut | il est à sa place, coupe, gagne ses duels et garde le ballon sous pression | les quatre dimensions |

**Amendement du 25/12/2026, avant le pilote et avant toute lecture d'un bras en série** (contrôleur de sonde, `À CORRIGER`) : latéral lu sur le complément (lui à 3 m), car la part « sans lui » vaut environ 94 % au bras neutre et ne pouvait presque plus bouger ; une seule perte par conduite ; passe coupée à 40-70 m classée à son départ, comme les passes adverses ; formule de puissance ; pilote de 36 matchs ; graines d'extension décalées (l'essai avait joué 2300 à 2307) ; issues « non jugeable » et « non tranchée ». Graines 2205 à 2258 et 2259 à 2294 déjà jouées au `05e` sur un ancien moteur, pour les tirs seulement : pas neuves au sens strict, sans contamination ici.

**Validation de la sonde** (`mesures/L54c-validation-sonde.txt`, script `mesures/L54c-validation.py`, graine 5, trois matchs) : vraies notes, empreinte et 66 passes cassant une ligne égales à `diagnostic_entonnoir` ; issue des conduites pressées retrouvée sur la piste du ballon dans 1 043 cas sur 1 044 ; distance au latéral retrouvée à 1,5 m près dans 33 cas sur 45 avec une image par seconde ; rejoué au pas exact par le contrôleur sur deux des trois matchs, 27 distances sur 27 à 0,06 m près ; chaque catégorie de duel atteinte. Le contrôleur a recompté tacles, gestes et passes coupées sur un match : égaux. Ces trois matchs ont montré deux bras de profil, hors des graines de la série ; aucune mesure n'a été changée ensuite.

**Non mesuré** : « cadrer l'ailier » (mécanisme retiré, `L20b`, DEC-186) ; « espaces dans son dos » et cartons du stoppeur (sans lien avec ses notes dans le moteur) ; leurres (`25e`, non livré) ; buts, tirs et centres (témoins).

**Repères réels** : central de Premier League 2017/18, 0,8 tacle et 1,3 interception par 90 min (StatsBomb, 10/06/2018 ; définitions différentes, repère sans cible). Écart chiffré entre stoppeur, relanceur et couverture réels, part de duels perdus par les meilleurs : non trouvés.

**Instrument écarté** : `scripts/mesure_duels.py`, faussé depuis le tacle glissé (`L19`) : le second appel de `best_placed_tackler` par pas y ferme toutes les confrontations ouvertes. Ses relevés postérieurs au 07/12/2026 ne se lisent pas ; nouvelle sonde `scripts/sonde_profils.py`.

## Résultat (25/12/2026, PC)

1 134 matchs, graines 2205 à 2258 et 2331 à 2384, aucun doublon, lecture unique (`mesures/L54c-lecture.log`).

**1. Niveau : un central fort se distingue d'un faible.** Trois dimensions établies sur quatre, dont deux visibles, aucune en sens inverse.

| Dimension | Haut | Bas | Écart [IC 95 %] | Lecture | Haut contre médiane |
|---|---|---|---|---|---|
| distance à sa place | 3,52 m | 4,14 m | - 16,2 % [- 17,5 ; - 14,9], soit 0,62 m | visible | - 3,2 % [- 4,5 ; - 1,8] |
| duels disputés gagnés | 48,6 % | 33,8 % | + 36,0 % [+ 23,5 ; + 48,4] | visible | + 16,5 % [+ 2,7 ; + 29,8] |
| pertes sous pression | 16,0 % | 17,6 % | - 9,9 % [- 15,5 ; - 3,7] | établi, peu visible | - 6,7 % [- 12,0 ; - 1,3] |
| passes coupées, pour 100 | 1,82 | 1,90 | - 4,3 % [- 12,6 ; + 4,3] | **non tranché** au sens du contrat (voir point 3) | - 1,7 % [- 9,7 ; + 5,8] |

Un bon central se distingue aussi d'un moyen en placement, en duel et en relance (écarts qui excluent 0), pas en lecture ; ces écarts sont faibles (0,11 m pour la place). Le duel contre la médiane ne tient pas par affiche ([- 5,3 ; + 36,2]).

**Portée du placement** : cette mesure restitue surtout l'erreur que Positioning ajoute à la place demandée (`bloc.py:144` ; calcul de l'expert : écarts attendus et observés presque égaux). Elle prouve que la note agit, guère plus ; l'indicateur direct (point 4) va en sens contraire.

**Pas de surhomme** : le porteur gagne encore 51,4 % [46,6 ; 56,1] des duels disputés face au niveau haut.

**2. Profils des centraux.**

| Profil | Signature | Contre | Écart [IC 95 %] | Contrepartie | Verdict |
|---|---|---|---|---|---|
| Relanceur | passes qui cassent une ligne, 18,5 pour 100 | stoppeur 13,1 ; couverture 13,1 | + 34,1 % [30,3 ; 38,0] ; + 34,7 % [30,6 ; 39,0] | duels gagnés - 18,4 % [- 30,6 ; - 5,8] | **reconnu**, avec sa faiblesse |
| Stoppeur | tacles, 6,5 par 30 min | relanceur 2,9 ; couverture 3,2 | + 77,2 % [67,7 ; 86,5] ; + 67,4 % [56,9 ; 77,9] | fautes par tacle 0,54 contre 0,27, + 66,0 % [53,9 ; 78,7] | **reconnu**, avec sa faiblesse face au défenseur de couverture seulement |
| Couverture | passes coupées, 1,74 pour 100 | stoppeur 1,97 ; relanceur 1,70 | - 12,0 % [- 17,1 ; - 7,0] ; + 2,5 % [- 2,6 ; + 7,3] | duels gagnés - 17,5 % [- 30,8 ; - 5,1] | **négatif** : il coupe moins que le stoppeur |

Contre un central médian (information) : relanceur + 32,0 %, stoppeur + 13,9 % [2,2 ; 26,2] (13 % calculés avant la série), couverture - 6,3 % [- 13,5 ; + 1,5]. Le taux de fautes du stoppeur (0,544) égale celui du central médian au pilote (0,546) : il n'est élevé que face au défenseur de couverture (0,274).

**3. La lecture du jeu ne se voit pas dans les passes coupées, et c'est le fait principal du ticket.** Positioning et Anticipation hauts ne font couper davantage ni au niveau haut, ni au profil de couverture ; la relecture ballon à 40-70 m (sans vote) est partagée : même sens contre le stoppeur (- 20,8 % [- 30,7 ; - 10,3]), sens opposé et ambigu contre le relanceur (+ 9,6 % [- 1,1 ; + 20,4]). **La ligne trop haute (D-86) n'est pas exclue** : à 50-70 m aussi, les joueurs restent environ 4 m trop haut. **Cause non nommée** ; hypothèses pour `ATT-02`, non vérifiées : un défenseur bien placé ferme la ligne et la passe n'est plus tentée ; un défenseur mal placé est plus souvent sur la trajectoire ; Anticipation et Positioning s'annulent quand ils varient ensemble ; l'indicateur est dilué. Le ticket ne les départage pas.

*Indicateur dilué* : la passe coupée est un premier toucher (`match.py:1712`) ; elle mêle les passes lues et les passes ratées arrivées sur le défenseur. Anticipation 87 lit 76 % des passes, 57 en lit 32 % : à occasions égales, avec + 4,3 % au plus d'écart observé, les coupes dues à la lecture pèseraient environ 3 % du total, ou un autre effet les compense (calcul de l'expert). `ATT-02` sépare les coupes des joueurs présents dans `ball.readers` des autres.

*Mesures antérieures* (`docs/ATTRIBUTS_VISIBLES.md`) : Anticipation seule, équipe entière, donne + 14,6 % d'interceptions par passe adverse de 60 à 85 (`ATT-01b`) et + 12,6 % de 70 à 80 (`ATT-01c`). La lecture agit donc ; ici, seuls les centraux changent, et six notes ensemble. Les deux résultats ne se contredisent pas.

*Portée de « non tranché »* : le contrat ne permet de dire « absent » que si l'écart détectable prévu est d'environ 13 % ou moins ; le pilote l'annonçait à 16,9 % pour 54 graines. L'intervalle tient pourtant entier dans ± 15 % et la précision obtenue est d'environ 12,1 %. La sonde imprime « absent » : elle n'applique pas cette règle. Le verdict du niveau n'en dépend pas ; celui de la couverture non plus (108 graines, sens inverse contre le stoppeur).

**4. Indicateur direct, sans vote, en sens contraire** : l'adversaire reçoit dans l'axe sans central ni latéral à 3 m dans 69,4 % des cas face au niveau haut, contre 66,8 % face au niveau bas (+ 3,9 % [1,8 ; 5,9]). Être plus près de sa place demandée ne rapproche donc pas de l'adversaire. Cohérent avec D-86 à D-88 (la place demandée a ses défauts), sans le prouver.

**5. Latéral défensif : non tranché, signature et contrepartie.**

| Mesure | Série (54 graines) | Extension (54 graines, 2450 à 2503, jugée seule) |
|---|---|---|
| réceptions du couloir avec lui à 3 m, contre latéral offensif | 15,3 % contre 13,8 %, + 10,4 % [- 5,7 ; + 27,1], ambigu | 14,2 % contre 13,5 %, + 4,8 % [- 13,4 ; + 22,7], ambigu |
| passes vers l'avant, pour 100 | 18,2 contre 18,4, - 0,9 % [- 5,9 ; + 4,3] | 18,5 contre 17,7, + 4,2 % [- 1,4 ; + 9,7] ; par affiche [+ 1,9 ; + 8,3] |

Le latéral défensif n'est donc pas reconnu. **Contrepartie non tranchée au sens du contrat** (écart détectable prévu 14,9 %, au-dessus de 13 %) ; les intervalles tiennent entiers dans ± 15 % aux deux séries et la précision obtenue, environ 7,3 %, est meilleure que prévu : aucune baisse visible de ses passes vers l'avant n'est mesurée malgré ses notes de passe (55 contre 70), et l'extension penche plutôt vers une hausse. Limite : le rôle est gardé. Avec leurs notes, 33 latéraux sur 34 auraient le rôle « latéral défensif », et 21 sur 34 le rôle « piston » avec les notes du latéral offensif (`mesures/L54c-roles-lateraux.log`) : dans un vrai match, le profil passe aussi par le rôle, que cette mesure ne voit pas (`mesures/L54c-extension.log`).

**6. Conclusion** : deux profils sur quatre reconnus avec leur faiblesse (relanceur, stoppeur). Dettes D-90 (lecture du jeu et défenseur de couverture) et D-91 (latéral défensif), porteur de lecture `ATT-02`. Aucun code, aucun ticket créé (DEC-108).

**Témoins** (sans vote, jamais une cible) : buts encaissés par match, 2,21 au niveau haut contre 3,09 au niveau bas.

## Estimation

Analyse 30 min, sonde 45 min, tests 30 min, lecture, documentation et clôture 45 min, total **2 h 30**, confiance moyenne (1 h 50 au `40`, sans contrôle de sonde ni revue de l'expert). Machine : pilote environ 5 min, série de 1 134 matchs, environ 2 h 40 en quatre tranches, suite 6 min 30.

**Réel (25/12/2026)** : environ **1 h 30** (analyse 15, sonde 20, tests 20, lecture, documentation et clôture 35), - 40 %. Cause : sonde bâtie sur trois sondes existantes (`diagnostic_entonnoir`, `sonde_bloc`, `rapport_defensif`) et contrat écrit d'avance. Machine : environ 3 h 15 (pilote, série de 1 134 matchs, extension de 216, trois suites). Lu sur l'horloge, attentes déduites.

## Acceptance criteria

- [x] Contrat, notes, seuils et issues écrits avant toute série (DEC-277)
- [x] Sonde neutre (mêmes empreintes), relue par le contrôleur de sonde avant le pilote et avant la série
- [x] Rapport par niveau et par profil ; contreparties lues ; dettes écrites pour ce qui ne se reconnaît pas
- [x] Tests de garde : le meilleur défenseur perd encore des duels ; seuls les joueurs visés changent
- [x] Indicateurs définis dans `docs/INDICATEURS_V2.md`
- [x] Déterminisme (test : deux exécutions égales), suite complète : 5 095 passés, 5 ignorés (PC, `-n 18`, 6 min 24, `mesures/L54c-suite.txt`) ; 55 tests de la sonde
- [x] Durée réelle relevée : environ 1 h 30 de travail effectif pour 2 h 30 estimées (- 40 %) ; machine environ 3 h 15

## Décisions de Fred

- DEC-277 (niveau 3) : contrat de mesure.

## Comments

**25/12/2026, contrôle de sonde (`simulafoot-test-advisor`), deux passages avant la série** : (1) `À CORRIGER`, cinq points avant le pilote et quatre avant la série (issues sans données, puissance, pertes comptées plusieurs fois, zone des passes coupées, graines, validation, libellés, effet à l'écran, niveau) ; (2) `SÉRIE POSSIBLE`, taille de l'extension à fixer avant lecture (fait).

**25/12/2026, clôture, passage 1** (empreinte `738bb04f`) : expert `APPROVED_WITH_RESERVATIONS`, contrôle qualité `VALIDÉ`. Réserves de fond, acceptées sous la délégation du propriétaire du 25/12/2026, qui nomme ce ticket (« Considére que je valide automatiquement toutes les recommandations d'experts ») : (A1) ligne trop haute (D-86) écartée sans preuve : écrite « non exclue » ; (A2) `ATT-01b` et `ATT-01c` non cités, indicateur dilué : ajoutés ici et dans D-90, partage des coupes demandé à `ATT-02` ; (A3) « absent » et « sans faiblesse » interdits par la règle de puissance : « non tranché au sens du contrat » ici, dans DEC-277 et dans D-91. Rédaction : (A4) placement, moyen et faiblesse du stoppeur précisés ; (A5) `ATT-02` cite D-90 et D-91, relevé des notes joint (`mesures/L54c-notes.py`). Facultatif, fait : (A6) avertissement en tête de `scripts/mesure_duels.py`, hausse des passes vers l'avant à l'extension.

Tests renforcés après ce passage (contrôle qualité) : notes des huit bras contre la fiche, fiche du club intacte, comptages à la main (réceptions, place, passes adverses, remises, lignes), effets fabriqués retrouvés par le rapport, garde à 20 % au lieu de 15 %. La lecture s'arrête si un match est en double ou si une affiche n'a pas ses deux sens. Neuf défauts plantés dans la sonde, neuf détectés (`mesures/L54c-defauts-plantes.log`) ; relecture de la série et de l'extension identique, au caractère près.

**25/12/2026, clôture, passage 2** (empreinte `f65be3e9`) : expert `APPROVED`, contrôle qualité `REFUSÉ` : aucun test ne vérifiait le comptage des tacles de la sonde (tacles, fautes, duels gagnés, tacles à 40-70 m), dont dépend le verdict du stoppeur ; aucun bug trouvé. Corrigé par deux tests, la sonde n'a pas changé : chaque issue de tacle et de geste plantée une par une, à une distance connue ; tacles d'un vrai match recomptés par un relevé posé sous la sonde. Les défauts cités, plantés un par un, font tous échouer un test.

**25/12/2026, clôture, passage 3** (empreinte `0c86b0cc`) : expert `APPROVED` sans réserve, contrôle qualité `VALIDÉ` ; clôture `VALIDÉ`.
