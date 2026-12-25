# L164c2: Coût du virage et du freinage dans le temps d'arrivée (loi B)

**Status:** livré (25/12/2026), validé expert + QC ; fusion dans `main` après la porte 3 ; lancé le 25/12/2026 (propriétaire : « Oui, démarre » ; créé le même jour, DEC-285) ; phase 3, rang du `L164c`, avant le `L187`

**Origine :** `L164c1`, D-54 positive : chasseur de ballon libre 5,1 % et lecteur de passe 4,0 % de décisions changées par l'erreur sur le virage.

**Ce que fera le joueur :** un défenseur lancé de côté ou dans le mauvais sens compte le temps de freiner et de tourner. Un partenaire mieux orienté part à sa place vers le ballon libre, et il ne tente plus de couper une passe qu'il n'atteindrait pas.

**Classification :** systémique (loi commune lue par la défense, le gardien et l'attaque) ; fusion après la porte 3 (`L106`).

**Critère d'arrêt :** un critère de la loi manqué sur les graines 50 à 99 : retrait, D-54 en dette, ni loi A ni coefficient, pas de quatrième ticket (DEC-256). Batterie hors de sa bande (DEC-155) : propriétaire.

**Blocked by :** `L164c1`. **Bloque :** `L187`, solde de D-41, porte 3 (`L106`).

## Contrat déjà fixé (`L164c1`, écrit avant sa série)

Loi B, `law_brake_s` de `l164c_instrument.py` : freiner d'abord l'élan contraire (Agility), puis disque atteignable. Jugée sur les graines 50 à 99 de `L164c1-serie-100.pkl.gz` :
- égale à la loi actuelle à 0,02 s près pour un joueur arrêté ou lancé droit ;
- de côté ou à contre-sens : erreur absolue médiane d'au plus 0,1 s, 90e centile d'au plus 0,2 s, en tout et par tiers d'Agility ;
- décisions en désaccord avec l'instrument réduites d'au moins moitié, **lues sur l'ensemble des vrais choix des huit familles** (réserve A2 de l'expert ; propriétaire, 25/12/2026 : « Juger sur l'ensemble (Recommandé) ») ; familles en information, une famille nettement moins bonne est signalée au propriétaire. Puissance : 85 désaccords restants sur 341 aux graines 0 à 49, risque de rejet par hasard négligeable ; par famille, il aurait été d'environ 1 sur 8 ;
- aucun coefficient ajusté, aucune constante nouvelle.

Déjà vu sur les graines réservées : le premier critère (arrêté ou lancé droit), par égalité mathématique (réserve A4).

**Avant tout jugement sur les graines 50 à 99** (réserve A1 de l'expert ; propriétaire, 25/12/2026 : « Accepter (Recommandé) ») : `law_disk_s` avance par pas de 0,05 s et saute une fenêtre plus courte. Un joueur lancé presque droit et tout près du point paraît alors à une seconde du ballon (match 29, t 814,9, à 0,65 m : loi actuelle 0,119 s, instrument 0,122 s, lois A et B 0,98 s). Chercher le premier passage sans pas fixe, par exemple depuis le temps de la loi actuelle ; ni marge, ni exception de distance. Test : ce cas, plus une grille de 0,3 à 2 m, 4 à 8 m/s, 0 à 0,5 m/s de côté ; si la fenêtre existe, la loi rend son premier instant.

## Contrôle avant le jugement (25/12/2026, avant toute lecture des graines 50 à 99)

- **Premier passage sans pas fixe** (`first_pass_s` de `l164c_instrument.py`) : le temps d'une course droite dans une direction fixe minore celui de la loi A et lui est tangent si la direction va du centre du disque au point. On part de la course droite vers le point (la loi actuelle), puis on refait la direction, sans jamais dépasser le premier passage. Ni pas, ni marge, ni constante.
- **Tout près du ballon** : 1 944 cas (0,3 à 2 m, 4 à 8 m/s, 0 à 0,5 m/s de côté) contre un balayage à 0,0002 s : jamais plus tard que lui, point dans le disque à 1e-11 m près. Sur 4 000 cas tirés au hasard, un écart : une fenêtre de 0,00008 s que le balayage saute et que la loi trouve. Cas du match 29 : 0,122 s, comme l'instrument.
- **Graines 0 à 49** (`L164c2-loi-0-49.log`) : chiffres du `L164c1` retrouvés (|e| médiane 0,024 s, 90e centile 0,126 s ; désaccords 341 -> 85).
- **Jugement** : `l164c2_loi.py 50 100`, une seule exécution ; mêmes critères, codés dans le script avant lecture. Les rayons de contrôle de D-54, sans rôle ici, ne sont plus calculés (durée).

## Jugement de la loi (25/12/2026, graines 50 à 99, `L164c2-loi-50-99.log`) : TENUE

- Arrêté ou lancé droit : écart à la loi actuelle d'au plus 0,00006 s (394 joueurs).
- De côté ou à contresens (9 072 joueurs) : |e| médiane 0,024 s, 90e centile 0,124 s ; par tiers d'Agility 0,026 / 0,128, 0,023 / 0,115, 0,021 / 0,145 s. Loi actuelle : 0,133 et 0,621 s.
- Désaccords, ensemble des vrais choix : 338 -> 96 (− 72 %). **Familles nettement moins bonnes, à signaler au propriétaire** : gardien 26 -> 17 (− 35 %), presseur 23 -> 13 (− 43 %) ; les six autres de − 70 à − 88 %.
- Élan de côté et contraire à la fois (1 428 joueurs) : erreur signée médiane + 0,011 s, 10e et 90e centiles − 0,079 et + 0,070 s. Loi trop pessimiste de plus de 0,1 s : 108 joueurs sur 13 484, presque tous dans ce cas ; pire cas réel − 0,33 s, joueur qui s'éloigne vite d'un point à moins de 2 m (un cas à − 0,71 s : joueur déjà sur le point, à 2 cm, que l'instrument compte arrivé).

## Contrat de la série en match (écrit le 25/12/2026, avant le code moteur)

- **Changement du moteur :** `movement.time_to_reach_s` rend la loi B, en un seul endroit ; `reaches_by` reste la même comparaison, exacte. Attribut ajouté à cette grandeur : Agility, par le freinage existant (`decel_max_mps2`), aucune couche ni constante nouvelle. `decision.py` n'est pas touché (`L165`, D-50).
- **Décisions de Fred :** DEC-286 (niveau 3, paires d'Agility dans le temps d'arrivée ; validée par le propriétaire). Loi fixée au `L164c1`, recherche fixée par la réserve A1.
- **Effet attendu à l'écran :** le joueur qui court à contresens du ballon libre laisse la place à un partenaire mieux orienté ; il ne se lance plus pour couper une passe qu'il n'atteindrait pas.
- **Base :** aucun fichier de `v2engine/` modifié depuis `d26dc1aa` (`L195`), donc aucune série « avant » : `L195-banc-100.json` (et `-g100-199`), `L195-ecran-100.json`, `L195-l99-100.json`, `L54a2-cand-grappes-100.json`, `L164c1-serie-100b.pkl.gz`. Série « après » : graines 0 à 99, PC, 18 processus.
- **C1, cause traitée :** décisions du moteur en désaccord avec l'instrument, huit familles, vrais choix (`l164c1_analyse.py`) : base 679 sur 28 881 (2,35 %) ; borne haute de l'intervalle à 95 % d'au plus 1,18 % (la moitié). Familles en information.
- **C2, effet à l'écran (mesure du chasseur remplacée, voir l'amendement) :** part des chasseurs de ballon libre retenus alors qu'ils s'en éloignent à plus de 1 m/s (base 11,48 %, prévision 9,11 %) et part des lecteurs admis à contresens (base 3,48 %, prévision 1,91 %) (`l164c2_effet.py`, `L164c2-prevision.log`) : les deux baissent, intervalle à 95 % sous 0.
- **C3, cohérence :** lecteurs par passe au sol (base 0,3356) en baisse de 10 à 30 % (prévision 19 %) ; hors fourchette : arrêt et diagnostic. D-21 (0,641 ; réel 0,750 à 0,801) ne baisse pas de façon démontrée.
- **C4, non-dégradation :** batterie des 12 indicateurs contre `L195-banc-100.json`, gardes des trois dettes, deux indicateurs `ECRAN-01`, relais et reprises du chasseur (hausse hors de la bande DEC-155). Toute alerte est rejouée sur les graines 100 à 199 ; confirmée : propriétaire.
- **C5, durée d'un match :** au plus + 5 %, mesurée à machine égale (moteurs alternés, mêmes graines).
- **Témoins, jamais une cible (règle 4) :** buts, tirs, face-à-face. **Information :** dérive contre la porte 1 (bloquante à la porte 3), demi-tours, grappes (7,61 %), grosses occasions avec l'ancienne et la nouvelle formule (`l164c2_banc_ancienne.py` : même jeu, seul l'instrument d'`occasion.py` garde l'ancienne loi ; ses autres indicateurs doivent être identiques à la série « après », ce qui contrôle le déterminisme sur 100 matchs).
- **Prévu, sans compensation :** moins de lecteurs, donc peut-être moins de récupérations (D-82).
- **Suite :** C1, C2 ou C3 manqué : retour au propriétaire, sans seconde version ni coefficient. Une seule série « après ».

### Validation avant la série (25/12/2026)

- **Moteur contre instrument :** même temps à 1e-12 s près sur 34 769 joueurs réels, à 6e-12 s sur 300 000 cas au hasard ; `reaches_by` exact ; jamais plus court que l'ancienne loi.
- **C5 tenu avant la série** (`L164c2-duree.log`, graines 1 à 8, les deux moteurs en même temps) : + 3,2 % (moyenne des écarts + 3,4 ± 3,4). Première écriture : + 5,7 %, hors critère ; accélérée sans changer le résultat (direction de départ approchée, arrêt au point atteint) : 8 empreintes sur 8 identiques.
- **Sondes, 2 matchs (graines 1 et 2, contrôle technique, aucune décision) :** empreintes égales au moteur nu dans les trois sondes qui en portent ; décision du moteur retrouvée 444 sur 444 ; `l164c2_banc_ancienne.py` : 3 435 indicateurs, 27 différents, tous de grosses occasions.
- **Contrôle « attribut 99 contre 11 » avant la série :** trois échecs attendus, sans effet sur la série. (1) Agility + Pace et Agility + Acceleration sur `defense.arrival_time_s` et `movement.time_to_reach_s` : paires voulues (R5), déclarées dans la carte (DEC-286 ; propriétaire, 25/12/2026 : « Oui, la garder (Recommandé) »). (2) et (3) Deux scènes figées, engendrées par le moteur testé, ne montrent plus leur cas : régénérées, critères inchangés (receveur du centre arrêté ; faux effet : graine 934, instant 5).

### Amendement du contrat (25/12/2026, avant la série, contrôle de sonde « À CORRIGER »)

- **C1, calcul ajouté** (`l164c2_c1.py`) : intervalle à 95 % de l'ensemble, matchs rééchantillonnés ; base 2,35 % [2,17 ; 2,53]. Critère inchangé (borne haute d'au plus 1,18 %). En information : l'ensemble sans le chasseur (194 de ses 679 désaccords viennent surtout de passes en vol ; base 1,94 %), et l'ensemble aux poids de familles de la base. Le « 5,1 % » du chasseur au `L164c1` porte sur la même population, passes en vol comprises : à dire au propriétaire. Les verdicts « D-54 » de `l164c1_analyse.py` ne se lisent pas sur la série « après ».
- **C2, chasseur, mesure remplacée** : `designate_chasers` désigne aussi pendant une passe en vol (91 % des désignations sur 2 matchs), où le joueur tient un autre rôle. Seules comptent désormais les désignations sans receveur, à chaque pas (`l164c2_sonde_libre.py`) ; l'ancienne part (11,48 %, prévision 9,11 %) passe en information. Base rejouée (`L164c2-libre-avant-100.pkl.gz`, moteur d'avant, graines 0 à 99, empreintes de référence 100 sur 100) : 3 781 désignations sur ballon libre par match, 256 prises, 18,1 relais ; **à contresens 9,00 %**. Prévision à situations égales : 9,18 % -> 8,32 % (− 0,86 point ; − 9 %), soit 8,2 % attendus en match. **Critère : baisse, intervalle à 95 % de l'écart sous 0** (`l164c2_sonde_libre.py lire AVANT APRES`). Puissance : 87 % pour l'effet prévu, 63 % aux trois quarts, 33 % à la moitié. Effet attendu à l'écran plus petit qu'écrit plus haut : sur 842 cas relevés à contresens, 758 gardent le même joueur (déjà en course et toujours le plus rapide malgré son freinage), 84 passent la main (8 cas gardés relus à la main, temps estimé à moins de 0,14 s du réel).
- **C2, chasseur, limites :** l'élan se lit contre la position du ballon à cet instant, pas contre le point visé ; un joueur qui court devant un ballon qui roule compte aussi. « S'éloigne vraiment du ballon » (vitesse du ballon comprise) et « nouveau chasseur à contresens » : en information. Surtout, **82 % des cas à contresens sont à 2 m ou moins du ballon** (médiane 1,1 m) : le joueur dépasse le ballon et un partenaire à 4 ou 5 m prend le relais ; au-delà de 2 m, la part prévue passe seulement de 2,65 à 2,40 %. Un C2 tenu ne prouvera donc pas que les longues courses à contresens diminuent, et le rapport au propriétaire le dira. Part par tranche de distance (1 m ou moins, 1 à 2, 2 à 5, plus de 5 m) en information.
- **C2, lecteur, dénominateur précisé** : lecteurs admis à contresens (avant le tirage d'Anticipation), sur tous les adversaires dans le couloir de la passe (3,48 % -> 1,91 %). Parmi les seuls admis, en information : 19,4 % -> 13,1 %. La loi ne fait qu'allonger les temps : à situations égales, cette baisse est mécanique ; la série dit si elle subsiste quand le jeu change. Puissance : 98 % pour l'effet prévu, 84 % aux trois quarts, 50 % à la moitié.
- **C2, issue ambiguë** : un indicateur en baisse dont l'intervalle touche 0 est rejoué sur les graines 100 à 199, et les 200 matchs sont lus ensemble, une seule fois ; intervalle encore sur 0 : « non démontré », retour au propriétaire. Un indicateur en hausse : C2 manqué. Les deux sont exigés.
- **C3, lecture** : sur la valeur centrale ; intervalle qui chevauche 10 ou 30 % : tenu, mais signalé. `l164b_analyse.py` affiche encore l'ancienne fourchette (35 à 55 %) et son verdict : seuls ses nombres se lisent. D-21 : pas de baisse démontrée, intervalle à 95 %.
- **C4, relais et reprises** : bande max(5 % ; 1,96·SE) affichée ; relais du chasseur jugés sur le ballon libre (`l164c2_sonde_libre.py`), ceux passes en vol comprises en information.
- **C5** : jugé sur la valeur centrale (+ 3,4 %) ; la borne haute (6,8 %) dépasse 5 %, donc non démontré au sens de l'intervalle.
- **Second passage du contrôle de sonde** : `SÉRIE POSSIBLE` (25/12/2026). Reprises du chasseur (passes en vol comprises) en information. Puissance des deux parts de C2 ensemble : environ 85 %.
- **Population** : les prévisions sont à situations égales ; la série ne l'est pas.
- **M1 (DEC-286, critère d'arrêt de Fred)** : `l164c2_m1.py`, `L164c2-m1.log`, avant la série : 2 166 joueurs à élan contraire (graines 0 à 49), Agility 99 contre 11 : gain estimé médian 0,108 s, gain réel 0,158 s, estimé moins réel **− 0,029 s** (limite + 0,02 s) : **tenu**. L'estimation crédite plutôt moins l'agilité que la course ne la rend. Erreur signée par tiers d'Agility : + 0,022, + 0,017, + 0,012 s. Premier passage sur une décision sur trois : − 0,031 s, même verdict.

### Rejeu de l'alerte C4 sur les relais (écrit le 25/12/2026, avant le rejeu ; contrôle de sonde « À CORRIGER », points repris)

- **Alertes (graines 0 à 99), hors de la bande DEC-155**, par match : relais du chasseur sur ballon libre 18,1 -> 23,2 (+ 27,9 % ± 8,9) ; reprises du chasseur 8,5 -> 10,5 (+ 23,4 % ± 11,8, passes en vol comprises). Hors du contrat, à rapporter : relais du presseur 313,0 -> 379,4 (+ 21,2 % ± 1,8), reprises du presseur 6,7 -> 26,0, reprises du couvreur 9,4 -> 13,0 (+ 38,6 % ± 12,2) (règle rejouée par `l164c1_sonde.py`).
- **Rejeu, graines 100 à 199** : (1) `l164c1_sonde.py 100 --debut 100`, nouveau moteur, lue par `l164c2_effet.py` contre `L164c1-serie-g100-199.pkl.gz` : relais et reprises des trois rôles ; (2) `l164c2_sonde_relais.py`, deux moteurs, empreintes contre (1) et contre la base ; relais du chasseur sur ballon libre par `l164c2_sonde_libre.py lire AVANT APRES` sur ces fichiers.
- **Verdict** : une alerte est confirmée si sa hausse est encore hors de la bande sur ces 100 matchs. Confirmée : propriétaire, après avis de Fred ; aucun réglage ici. Verdict par match ; en information, relais du chasseur rapportés aux désignations, en baisse (+ 35,7 % ± 8,3 selon le contrôleur, graines 0 à 99).
- **Explication, sans verdict** : relais réels du presseur, par cause (repos, lecture de passe, plus candidat, passe en vol, ballon au pied). Hypothèse : le délogé est un joueur qui dépasse le porteur ou s'en éloigne à plus de 1 m/s, puis revient en 2 s ou moins. Essai sur 2 matchs (graines 0 et 1, empreintes 2 sur 2 dans chaque moteur, lignes qui font le total) : délogé au contact (2 m ou moins) qui s'éloigne de la place du porteur 1,5 -> 59,5 par match, d'où une ligne ajoutée avant le rejeu, vitesse du porteur comprise : le presseur qui recule devant un porteur lancé ne s'en éloigne pas vraiment, alors que le temps d'arrivée vise un point fixe. Limite : reprise vue seulement si le retour est lui-même un relais.

### Résultats, graines 0 à 99 (25/12/2026)

- **C1 : tenu.** 2,35 % -> 0,54 % [0,5 ; 0,63] des vrais choix (limite 1,18 %) ; sans le chasseur 1,9 % -> 0,4 % ; aux poids de la base 0,53 %. Gardien 1,8 -> 0,8 %, presseur 2,3 -> 0,4 % (`L164c2-c1.log`).
- **C2 : tenu.** Chasseur sur ballon libre à contresens 9,00 % -> 6,08 %, − 2,92 points [− 3,27 ; − 2,58] ; lecteurs 3,48 % -> 2,16 %, − 1,32 point [− 2,25 ; − 0,56] ; parmi les seuls admis, non démontré (− 3,63 points [− 8,91 ; + 1,36]).
- **C3 : tenu.** Lecteurs par passe au sol 0,3356 -> 0,2627 (− 21,7 % [20,4 ; 23,1]) ; D-21 0,641 -> 0,697 (en hausse, vers le réel 0,750 à 0,801).
- **C4 : alertes à rejouer.** Batterie, 11 lignes vertes sur 12 ; **pressings suivis d'une récupération 0,1710 -> 0,1556 (− 9,0 %)**, soit − 25,0 % contre la porte 1 (D-82, bloquante à la porte 3) ; relais (section ci-dessus). `ECRAN-01` dans la bande : course inutile 1 493,75 -> 1 552,51 m (+ 58,8 [+ 21,8 ; + 95,8], bande ± 74,7), attaquant laissé seul 20,53 -> 19,93 %. La hausse de la course inutile est établie, bien que dans la bande ; elle se retrouve à 2 m ou moins du ballon (196,3 -> 203,8 m, + 7,5 [− 0,5 ; + 15,5], bande ± 9,8) et sans arrivée au ballon en 2 s (1 145,8 -> 1 193,9 m, + 48,1 [+ 16,6 ; + 79,6], bande ± 57,3). Gardes des dettes : lues ensuite, D-41 hors bande (plus bas).
- **Témoins** : buts 5,62 -> 5,78, tirs par équipe 17,52 -> 17,10, face-à-face 18,92 -> 18,06, tous dans la bande ; tirs adverses après une perte 8,40 -> 6,92. Demi-tours du presseur 33,5 -> 28,0 %, couverture 29,7 -> 23,6 %, compensation 19,6 -> 13,6 %, marquage 29,6 -> 29,9 %.

- **Déterminisme et formule des grosses occasions** : `l164c2_banc_ancienne.py`, 100 matchs, 3 978 indicateurs sur 4 013 identiques, les 35 autres tous de grosses occasions. Grosses occasions par match 164,7 -> 174,2 à formule égale, 180,1 avec la nouvelle.

### Résultats du rejeu, graines 100 à 199 (25/12/2026) : alertes confirmées

- **Relais du chasseur sur ballon libre** 18,7 -> 25,5 par match (+ 36,5 % ± 10,0) : confirmée. **Reprises du chasseur** 8,8 -> 11,1 (+ 26,2 % ± 13,3) : confirmée. Hors contrat : presseur, relais 312,2 -> 376,4 (+ 20,6 % ± 2,1), reprises 6,7 -> 25,3 ; couvreur, reprises 9,6 -> 12,9.
- **Récupérations après pressing** 0,1706 -> 0,1572 (− 7,8 %) : confirmée. Tirs par équipe 16,95 -> 17,80 (+ 5,0 %, au bord de la bande) après − 2,4 % sur les graines 0 à 99 : environ + 1 % sur les 200 matchs. Buts 5,41 -> 5,96 (+ 10,2 %, bande ± 11,5 %) après + 2,8 % sur les graines 0 à 99 : environ + 6 % sur les 200 matchs, incertitude d'environ ± 9 %, non démontré.
- **C1 non rejoué ; C2 retrouvé** : chasseur 8,85 -> 6,09 %, lecteurs 4,04 -> 1,84 %.
- **Cause des relais du presseur, mesurée** : + 60,8 par match au total ; les relais où le délogé est à 2 m ou moins du porteur et s'éloigne de sa place à plus de 1 m/s passent de 0,8 à 64,2 par match. Dans 71 % de ces cas, il ne s'éloigne pas vraiment, vitesse du porteur comprise : il recule ou court avec lui. Le remplaçant est à 3,3 m en médiane. Le temps d'arrivée vise la place du porteur à cet instant, un point fixe, alors que la cible bouge ; l'instrument de C1 jugeait lui aussi contre un point fixe.

### Décisions du propriétaire (25/12/2026) et suites

- **Loi gardée** sur la branche, fusion après la porte 3 : « Garder, corriger ensuite (Recommandé) » (DEC-287). Les relais passent en dette D-98 ; correction à la cause au `L164d` (cible en mouvement), avant le `L187`, par dérogation. D-82 reste au `L187`, bloquante.
- **Troisième alerte de C4, garde de D-41** (les gardes des trois dettes font partie de C4 ; elles ont été lues après la batterie, par la suite de tests) : hors bande et confirmée au rejeu, course rapide des centraux 385,6 -> 420,8 m contre la référence du `L188` (+ 9,1 %), + 10,3 % contre le `L195`, + 11,6 % au rejeu, + 1,5 % contre la porte 1 ; cause non établie. « Accepter, chercher ensuite (Recommandé) » : nouvelle référence, plafond exécutable à 435 m, cause cherchée au `L164d`. Gardes MDC et ballons libres : dans la bande.
- **Paires d'Agility** : « Oui, la garder (Recommandé) » (DEC-286). Le contrôle complet « attribut 99 contre 11 » (32 graines, joué avant la clôture sur conseil de l'expert) a trouvé les deux mêmes paires sur l'endroit où le receveur va chercher le ballon (2 cas chacune, rien d'autre) : même temps d'arrivée, « Oui, le garder (Recommandé) » ; deux lignes déclarées pour cette seule action, une scène chacune, la paire disparaît quand l'attribut est neutralisé dans `movement`.
- **Dettes relues** : D-54 soldée ; D-49 (grappes 7,61 -> 7,24 %) ; D-50 et D-82 mises à jour ; D-41 ré-acceptée ; D-98 ouverte.
- **Limites à garder en tête** : sur ballon libre, l'effet à l'écran est faible (82 % des cas à 2 m ou moins ; vitesse du ballon comprise, le chasseur s'éloigne presque autant : 33,2 -> 32,4 %, puis 33,5 -> 33,0 %, non démontré au rejeu). Familles où la loi corrige le moins au jugement : gardien (− 35 %) et presseur (− 43 %).

### Tests

- Nouveaux : `tests/test_v2_l164c2_virage.py` (dont la dérive pendant le freinage contre un balayage, lacune signalée par le contrôle qualité), deux scènes du receveur (`test_attribut_99_contre_11.py`), plafond de D-41 dans `tests/test_gardes_dettes.py`. Adaptés : élan opposé (`test_v2engine_temps_arrivee.py`), deux scènes (`test_attribut_99_contre_11.py`), une graine (`test_sonde_profils.py`, 3 -> 15) ; critères inchangés.
- Suite complète et déterminisme : voir `## Comments`.

## À écrire avant la série (avis de Fred, DEC-285)

- **Piège principal** : la loi B ne fait qu'allonger les temps. Moins de lecteurs de passe, donc peut-être moins de récupérations, alors que D-82 (− 17,6 % contre la porte 1) est bloquante à la porte 3 : prévu, écrit, sans aucune compensation.
- Erreur signée quand l'élan est à la fois de côté et contraire (match 1, t 1195,7 : loi B 2,20 s, instrument 2,06 s).
- `occasion.py` lit la même loi : grosses occasions comptées avec les deux formules.
- `decision.py` garde son propre calcul : le passeur peut paraître plus pessimiste (D-50, recalage prévu après le `L187`).
- Lecteurs du `L164b` remesurés (DEC-209) ; grappes contre `L54a2-cand-grappes-100.json` (7,61 %, D-49) ; D-41 relue ; demi-tours après une prise de rôle contre la base du `L164c1` (presseur 33,5 %, couverture 29,7 %, marquage 29,6 %, compensation 19,6 %).
- Stabilité du chasseur près du ballon ; cas où la loi B est trop pessimiste (environ 200 joueurs sur 30 700 au-delà de 0,1 s, relevé de l'expert).
- Batterie fixe, tableau `ECRAN-01`, dérive contre la porte 1 ; registre des couches à jour.
- Départ arrêté à 5 et 10 m : toujours sans source valable (`L164c1`, commentaires) ; non jugé ici.

## Estimation

3 h (analyse 30 min, développement 45 min, tests 45 min, lecture, dettes et clôture 1 h), confiance moyenne : la loi est écrite et vérifiée hors du moteur, l'effet en match est inconnu. Machine : environ 1 h 30.

## Acceptance criteria

- [x] Critères de la loi tenus sur les graines 50 à 99, avant tout branchement
- [x] Loi commune remplacée en un seul endroit ; tests ; registre des couches
- [x] Série avant/après, 100 matchs, bandes contre le bruit ; suite complète
- [x] D-54 soldée ou inscrite en dette ; durée réelle relevée

## Comments

- 25/12/2026, Claude : suite complète (PC, `-n 18`) : 5 224 passés, 5 ignorés (NLG), 0 échec, 7 min 12 ; contrôle complet « attribut 99 contre 11 » (32 graines) : passé, 20 min 55, après déclaration des paires du receveur. Première passe : 2 échecs (garde D-41, soumise au propriétaire ; graine d'une scène), traités. Déterminisme : 100 matchs, empreintes égales entre quatre sondes (graines 0 à 99) et entre deux (100 à 199). Temps réel : environ 2 h 50 pour 3 h estimées (− 6 %) ; machine : environ 4 h 10 pour 1 h 30 estimées (base du chasseur rejouée après le contrôle de sonde, rejeu des alertes sur les deux moteurs).
- 25/12/2026, validation, passage 1 : expert `APPROVED_WITH_RESERVATIONS` (A1 et A2, RÉDACTION : garde D-41 comprise dans C4 ; buts au rejeu et hausse de la course inutile à écrire), corrigées ; facultatifs A3 (registre des couches) et A4 (contrôle complet) faits. Contrôle qualité `VALIDÉ`, deux tests manquants signalés, ajoutés.
- 25/12/2026, validation, passage 2 : expert `APPROVED`, sans réserve ; contrôle qualité `VALIDÉ` ; clôture `VALIDÉ`. Facultatif A5 : relevé en échec du premier contrôle complet conservé (`L164c2-controle-complet-1-echec.log`). Reste sans lot : cause des relais du chasseur sur ballon libre (D-98).
