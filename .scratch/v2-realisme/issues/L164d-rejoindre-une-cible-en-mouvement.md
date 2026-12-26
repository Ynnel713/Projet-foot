# L164d: Rejoindre une cible en mouvement

**Status:** livré (26/12/2026), validé expert + QC ; fusion dans `main` après la porte 3 (lancé le 25/12/2026, propriétaire : « Go et présente le » ; créé le même jour, DEC-287) ; phase 3, **avant le `L187`**, dérogation du propriétaire à la règle 2 des phases, 25/12/2026 : « Garder, corriger ensuite (Recommandé) »

**Origine :** `L164c2`, dette D-98. Le temps d'arrivée est juste vers un point fixe, mais le pressing vise la place du porteur à cet instant alors que le porteur court : le presseur qui recule ou court avec lui est jugé en retard et laisse sa place (0,8 -> 64,2 fois par match, graines 100 à 199).

**Ce que fera le joueur :** le défenseur qui recule face à un porteur lancé garde son rôle ; il ne le cède que si un partenaire plus proche à cet instant rejoint vraiment le porteur avant lui (phrase corrigée le 25/12/2026, DEC-288).

**Classification :** systémique (choix du presseur et du couvreur) ; fusion après la porte 3 (`L106`), avec le `L164c2`.

**Critère d'arrêt :** M1 sous le seuil : pas de code, dette, propriétaire. K1, K2, G1, G2, G3 ou C1 manqué : retrait, propriétaire (C2, C3, batterie : alerte, voir la série), pas de seconde version ni coefficient.

**Blocked by :** `L164c2`. **Bloque :** `L187`.

## Piste (avis de Fred, DEC-287)

- Temps de rencontre, une seule fois, dans `movement` : premier instant T où `time_to_reach_s(joueur, place + vitesse × T) <= T`, place bornée au terrain (toujours une réponse, même face à un porteur plus rapide). Cible immobile : résultat identique à aujourd'hui. Ni marge, ni coefficient, ni attribut nouveau.
- Pas de vitesse relative dans la loi : la vitesse de pointe se compte par rapport au sol.
- Lu par `_press_pool`, `_keep` et les choix du presseur et du couvreur. `press_point`, `anticipation.meeting_point` et `gardien.contact` inchangés. Chasseur de ballon libre hors périmètre (cause non mesurée ; s'il est traité un jour, il réutilise une boucle existante).
- Gain plafonné : environ 45 des 64 relais ; ceux d'une passe en vol (cible déjà fixe) restent.
- Risque : porteur qui zigzague, choix qui change à chaque pas ; à lire dans les reprises.

## Étape 1, diagnostic avant tout code

- **M1** : moteur du `L164c2`, graines 0 à 49, situations égales : pour chaque relais réel du presseur, et du couvreur à part, la règle « rencontre » garderait-elle le titulaire ? Compter aussi les relais qu'elle créerait. Borne basse à 95 % de la part nette évitée d'au moins 50 % : coder. Borne haute sous 50 % : ne pas coder. Sinon : graines 50 à 99, une fois, puis propriétaire. Couvreur sous le seuil : exclu du code.
- **M3** (D-41, propriétaire : « Accepter, chercher ensuite (Recommandé) ») : mètres au-dessus de 19,8 km/h des centraux, par rôle, moteurs du `L195` et du `L164c2`, graines 0 à 99. Un rôle qui porte au moins la moitié des + 39 m : cause localisée. Sinon : diffuse, dit au propriétaire.
- Base à jouer : `l164c2_sonde_relais.py`, moteur du `L164c2`, graines 0 à 99 (elle n'existe que sur 100 à 199).

### Précisions écrites avant la mesure (25/12/2026)

- **Définition corrigée.** « `time_to_reach_s(place à T) <= T` » demande d'y être passé avant T : le défenseur lancé devant le porteur passe au point avant lui sans pouvoir l'y attendre (scène « recule devant le porteur » : 0,25 s annoncé, 0,50 s dans la vraie course de `step`). Remplacée par « peut y être à l'instant T » (même freinage, même disque atteignable) : 0,45 s. Cible immobile : résultat identique.
- **M1, dénominateur** : les relais au contact du repère 64,2 (ballon tenu, titulaire candidat, à 2 m ou moins, qui s'éloigne du point à plus de 1 m/s, vitesse du porteur non comptée) ; le gain annoncé (45 sur 64) porte sur eux. Couvreur : même définition, le point étant sa place de couverture.
- **M1, part nette** : (relais au contact où la règle garde le titulaire, moins relais qu'elle créerait à 2 m ou moins, ballon tenu) / relais au contact ; matchs rééchantillonnés. Un relais créé se compte à l'apparition du souhait, pas à chaque pas.
- **Retours** : quand la règle n'aurait pas délogé A et que le moteur l'a fait, elle voudrait ensuite le reprendre : ce relais n'existerait pas, il est compté à part (2 s) et la part nette est aussi donnée en le comptant comme créé. Les trois lectures sont rapportées ; la première décide.
- **Limite** : lecture à un pas, sur le match du moteur actuel ; un relais seulement retardé d'un instant compte comme évité. Le match en vrai (K1, K2) tranche.
- **Vu à l'essai de la sonde** (graines 0 à 3, avant la série ; critères inchangés depuis) : la règle garde presque tous les titulaires délogés au contact, mais créerait environ 150 autres relais par match, distincts, où un défenseur placé devant le porteur passerait avant celui qui le poursuit.
- **M3** : rôle du pas précédent (`cerveau.think`), même seuil et même pas que le banc ; m par central et par match. Lecture (complétée avant la série, demande du contrôleur) : borne basse à 95 % de l'écart d'un rôle au moins égale à la moitié de l'écart total : hausse localisée dans ce rôle ; valeur centrale seule au-dessus de la moitié : indice ; sinon : diffuse. Un rôle dit où sont les mètres, pas pourquoi.

## Amendement du 25/12/2026 (DEC-288), avant l'essai décisif et tout code

- **M1 non joué comme critère** : le contrôleur de sonde l'a refusé (« À CORRIGER ») ; à un pas, 99 % des relais au contact évités ; titulaire fantôme suivi sur les mêmes trajectoires, 43 %. Aucune lecture hors match ne tranche.
- **Exploration à blanc** : trois variantes (graines 0 à 5, 6 matchs, moteur non modifié), chiffres des trois dans `L164d-essai-0-5.log`. Une seule retenue, « titulaire-presseur », avant l'essai décisif, parce qu'elle se limite à la cause mesurée ; « titulaire » avait de meilleures reprises (17,0 contre 21,3) et n'a pas été choisie pour cela. L'exploration est close : si l'essai ou la série échoue, aucune des deux autres n'est reprise.
- **Règle** : `_keep`, pour le presseur seul, compare le titulaire et le candidat à leur temps de rencontre avec le porteur ; le candidat reste choisi au point fixe. Couvreur inchangé.
- **R1, origine des reprises** (`L164d-reprises.log`, graines 100 à 199) : sur + 17,3 par match, 31 % passent par un relais au contact, 60 % partent d'une passe en vol. K2 mesurait donc surtout une autre cause.
- **Essai en match**, graines 200 à 249, `l164d_essai.py`, `aucune` contre `titulaire-presseur`, un seul passage ; bande DEC-155 = max(± 5 %, ± 1,96·SE appariée) :
  - **K1** : relais au contact réduits d'au moins moitié (borne à 95 %) ;
  - **K2** (propriétaire : « Juger chaque défaut à part (Recommandé) ») : reprises en 2 s ou moins sans hausse hors bande ; l'exigence de 15 au plus est levée, les reprises nées pendant une passe passent en dette ;
  - **G1** : part des pas, ballon tenu, où le presseur en place s'éloigne vraiment du porteur (plus de 1 m/s, vitesse du porteur comprise) sans hausse hors bande ;
  - **G2** : relais du couvreur et total des relais du presseur sans hausse hors bande.
  - **G3** (ajoutée sur contrôle de sonde, avant l'essai) : part des pas, ballon tenu, où le presseur est dépassé (plus loin de son but que le porteur, de plus de 1 m) alors qu'un partenaire disponible, côté but, est plus près du porteur d'au moins 2 m : sans hausse hors bande. Seuils de mesure, positions seules.
- **Pourquoi G3** : avec une règle volontairement mauvaise (« toujours » : le presseur en place n'est jamais délogé), K1, K2, G1 et G2 passaient tous (matchs 0 et 1 du contrôleur, puis graines 0 à 5, `L164d-essai-g3-0-5.log`). G3 la rejette : 2,75 -> 3,63 % des pas (+ 32 %, bande ± 0,46) ; « titulaire-presseur » 2,75 -> 2,54 %. « toujours » est rejouée à l'essai comme contrôle positif : si G3 ne la rejette pas, la garde est aveugle et l'essai ne conclut pas (pas de code, propriétaire).
- **Puissance à 50 matchs** (6 matchs, dispersion fragile) : K1 largement suffisante ; K2, bande d'environ ± 13 % : « tenu » veut dire « pas de hausse d'environ 20 % ou plus », non « pas de hausse » ; G2 ± 5 %, une hausse de 10 % est vue presque sûrement, le couvreur est le critère serré ; G3 demi-intervalle d'environ ± 5 %.
- **Rapportés sans verdict** : reprises par origine, repos après effort.
- Tout tenu : code, puis série 0 à 99 (verdict lu aussi sur 6 à 99 ; s'ils diffèrent : manqué). Un seul manqué : pas de code, propriétaire.

## Résultat de M3 (D-41, graines 0 à 99, `L164d-m3.log`)

- Hausse **localisée dans la compensation** (combler le trou laissé par un partenaire sorti) : 81,1 -> 111,7 m par central, + 30,6 ± 4,2 sur + 39,1, borne basse 26,4 au-dessus de la moitié (19,6). Zone de surface + 8,0 ± 4,4. Presseur − 0,8 ± 4,2 : ce ne sont pas les sorties au pressing.
- Conséquence : le `L164d` (presseur) ne traite pas D-41 ; où sont les mètres, pas encore pourquoi.

## Résultat de l'essai décisif (graines 200 à 249, un seul passage, `L164d-essai-g200-249.log`)

Contrôle de sonde : `SÉRIE POSSIBLE` au troisième passage. **Tous les critères tenus** :

| Critère | Sans la règle | Avec | Écart | Bande | Lecture |
|---|---|---|---|---|---|
| K1, relais au contact | 63,8 | 5,3 | − 26,6 ± 1,6 sous la moitié | borne haute au plus 0 | tenu |
| K2, reprises en 2 s ou moins | 23,6 | 19,1 | − 4,4 | ± 2,0 | tenu |
| G1, presseur qui s'éloigne (% des pas) | 9,6 | 9,5 | − 0,17 | ± 0,48 | tenu |
| G2, relais du couvreur | 225,5 | 221,6 | − 3,9 | ± 11,3 | tenu |
| G2, total des relais du presseur | 366,9 | 308,8 | − 58,1 | ± 18,3 | tenu |
| G3, dépassé avec un partenaire mieux placé (% des pas) | 3,0 | 2,4 | − 0,57 | ± 0,15 | tenu |

- **Contrôle positif** : « toujours » rejetée par G3 seule (+ 0,48 point, bande ± 0,15) ; la garde voit le défaut.
- **Sans verdict** : relais sur repos après effort 136,9 -> 149,1 (+ 12,2 ± 4,4) ; reprises nées d'une passe en vol 11,7 -> 12,6 (+ 0,9 ± 1,3), non touchées par la règle (dette).

## Code (25/12/2026)

- `movement.time_to_meet_s` et `can_be_at` ; `defense.arrival_time_s` reçoit la vitesse de la cible (nulle par défaut : même résultat qu'avant) ; `_keep` la reçoit du seul choix du presseur.
- Moteur codé contre essai : 14 empreintes sur 14 (graines 200 à 213).

## Critères en match (série unique contre le moteur du `L164c2`, graines 0 à 99)

- **K1** : relais au contact du presseur réduits d'au moins moitié (borne à 95 % ; repère 64,2).
- **K2** : reprises en 2 s ou moins sans hausse hors bande (amendé, DEC-288 ; écrit d'abord « 23,6 -> 15 au plus »). **G1**, **G2**, **G3** : comme à l'essai.
- **K3** : C1, C2 et C3 du `L164c2` non dégradés. Lecture écrite avant la série : **C1** sur sept familles, borne haute à 95 % d'au plus 1,18 % (le presseur sort du verdict : l'instrument ne sait pas viser une cible en mouvement ; le temps de rencontre est validé à part, voir « Limites » ; décision du moteur retrouvée à 100 % exigée, presseur compris) ; **C2**, part à contresens du chasseur sur ballon libre (6,08 %) et des lecteurs (2,16 %) sans hausse hors bande DEC-155 ; **C3**, lecteurs par passe au sol (0,2627) dans la bande, D-21 (0,6965) sans baisse démontrée.
- **Séries** : base jouée par `l164d_essai.py jouer aucune 100` dans une copie du moteur du `L164c2` (`6d52f4a0`), empreintes contre `L164c2-libre-apres-100.pkl.gz` ; « après » par la même commande sur le moteur codé, où `aucune` est ce moteur tel quel. Elle porte aussi les compteurs du ballon libre (C2 du chasseur) : la série à part du `L164c2` n'est pas rejouée. Les autres séries se comparent à celles du `L164c2` (`L164c2-serie`, `-l99`, `-banc`, `-ecran`).
- **Verdict sur 6 à 99** : K1, K2, G1, G2, G3 relus sans les graines de l'exploration ; s'ils diffèrent : manqué.
- **Alerte** (batterie, gardes, C2, C3) : rejeu sur les graines 100 à 199, moteur d'avant compris ; non confirmée : tenue ; confirmée : le propriétaire tranche (garder ou retirer), sans réglage.
- **Verdict de C2 et C3** (`l164d_k3.py`) : écart des parts groupées contre max(5 % de la base, demi-largeur à 95 % par rééchantillonnage des matchs). C2 : hausse ; lecteurs par passe : les deux sens ; D-21 : baisse démontrée.
- **C2 des lecteurs relevé à tous les appels** (demande du contrôleur) : sur un appel sur 113, 81 cas seulement, une hausse de 2,16 à 3 % passait. Base rejouée, donc son propre chiffre.
- **Correction de l'instrument de C1** (demande du contrôleur) : le titulaire hors de sa zone peut garder le pressing mais n'est jamais candidat ; l'analyse l'oubliait, sans effet avant ce ticket. Décision du moteur retrouvée sur **tous** les choix du presseur de six matchs : 271 090 sur 271 090.
- **C1, à rapporter aussi** : écart à la base des sept familles (0,55 % [0,47 ; 0,64]) ; la limite de 1,18 % laisserait passer un doublement.
- **Sans verdict, à dire au propriétaire** : relais hors contact (le total de G2 peut cacher leur hausse), relais sur repos (+ 12,2 ± 4,4 à l'essai), reprises nées d'une passe en vol, dérive contre la porte 1 (bloquante à la porte 3 seulement).
- **Puissance à 100 matchs** (estimée sur l'essai) : K2 ± 1,4 reprise (6 %) ; G2 couvreur ± 3,6, bande 5 % ; G3 ± 0,1 point, bande ± 0,15 ; C2 du chasseur ± 0,33 point sur 6,08 % ; C2 des lecteurs ± 0,07 point, donc bande de 5 % (± 0,09) ; alerte probable si l'écart vu à l'essai se maintient.
- **Vu en essayant les sondes** (graines 0 à 5, contrôle technique, critères écrits sans en tenir compte) : lecteurs à contresens 1,83 -> 2,02 %, au-dessus de la bande à 6 matchs ; relais hors contact + 22,5 (bande ± 14,8).
- **Même jeu partout** : empreintes pour les trois sondes ; `bench_series` et `tableau_ecran` n'en écrivent pas : buts par match comparés entre eux, et sha256 de `v2engine/` relevé au début de chaque tranche.
- **Contrôle de sonde de la série** : `À CORRIGER` (six points, traités ci-dessus), puis `SÉRIE POSSIBLE` au second passage. Le verdict de C1 se lit sur la seconde ligne « sans le presseur ».
- Batterie, gardes, `ECRAN-01`, témoins de la règle 4. Total des relais encore hors bande : rapporté, sans réglage.

## Résultat de la série (graines 0 à 99, PC, 18 processus, 25 et 26/12/2026)

**Tous les critères tenus ; batterie sans alerte ; une garde de dette (milieux défensifs) sortie de sa bande, non confirmée au rejeu.** `L164d-serie-lecture.log`, `L164d-c1.log`, `L164d-k3.log`, `L164d-batterie.log`, `L164d-ecran-comparaison.log`.

| Critère | `L164c2` | `L164d` | Écart | Bande | Lecture |
|---|---|---|---|---|---|
| K1, relais au contact, par match | 64,0 | 5,5 | − 26,5 ± 1,2 sous la moitié | borne haute au plus 0 | tenu |
| K2, reprises en 2 s ou moins | 24,1 | 20,0 | − 4,1 | ± 1,4 | tenu |
| G1, presseur qui s'éloigne (% des pas) | 9,5 | 9,5 | − 0,04 | ± 0,48 | tenu |
| G2, relais du couvreur | 221,9 | 222,6 | + 0,7 | ± 11,1 | tenu |
| G2, total des relais du presseur | 369,7 | 315,2 | − 54,6 | ± 18,5 | tenu |
| G3, dépassé, partenaire mieux placé (% des pas) | 3,0 | 2,5 | − 0,52 | ± 0,15 | tenu |
| K3 / C1, sept familles, désaccord avec l'instrument | 0,55 % | 0,6 % [0,5 ; 0,7] | — | borne haute 1,18 % | tenu |
| K3 / C2, chasseur à contresens | 6,08 % | 6,14 % | + 0,05 point | ± 0,30 | tenu |
| K3 / C2, lecteurs à contresens, tous les appels | 2,07 % | 2,06 % | − 0,01 point | ± 0,10 | tenu |
| K3 / C3, lecteurs par passe au sol | 0,2627 | 0,2632 | + 0,0005 | ± 0,013 | tenu |
| K3 / C3, D-21 | 69,65 % | 69,69 % | + 0,04 [− 1,02 ; + 1,12] | baisse non démontrée | tenu |

- **Même verdict sur 6 à 99**, pour K1, K2, G1, G2 et G3.
- **Décision du moteur retrouvée** 22 911 sur 22 911.
- **Batterie** contre `L164c2-banc-100.json` : 0 alerte sur 12. **Contre la porte 1** : deux alertes déjà connues, D-82 (− 23,5 %) et distance au-dessus de 19,8 km/h (− 9,1 %) ; bloquantes à la porte 3 seulement.
- **`ECRAN-01`** : course inutile + 13 m (bande ± 78), attaquant laissé seul − 0,03 point (bande ± 1,0) ; dans la bande.
- **Témoins (règle 4)** : buts 5,78 -> 5,50 (bande ± 13 %), tirs par équipe 17,10 -> 17,28, face-à-face 18,06 -> 17,82 ; aucun écart démontré.
- **Gardes des dettes** : ballons libres et centraux dans leur bande (centraux 420,8 -> 428,2 m, plafond 435 m). **Milieux défensifs hors bande** contre le `L188` : 661,8 -> 697,6 m (+ 5,4 %) ; rejeu 100 à 199 : + 4,3 %, dans la bande, alerte non confirmée. Sur 200 graines, + 32,3 ± 17,3 m, hausse réelle, dont + 11,4 ± 17,7 m pour le `L164d`, part non démontrée (`L164d-garde-mdc.log`). Statut : DEC-289.
- **Batterie au rejeu** (100 à 199) contre `L164c2-banc-g100-199.json` : 0 alerte sur 12 (`L164d-batterie-g100-199.log`).
- **Même jeu partout** : empreintes 100 sur 100 entre les trois sondes (déterminisme) ; buts du banc et de l'écran égaux sur 100 matchs ; sha256 de `v2engine/` identique au début des trois tranches.
- **Durée d'un match** : 169,3 -> 178,5 s au banc, à 18 processus (+ 5,5 %, bruit de charge de la machine compris ; première série : 172,5 s).
- **Sans verdict** : relais sur repos 139,5 -> 152,7 (+ 13,2 ± 3,2 : le presseur gardé finit plus souvent son effort) ; relais hors contact + 4,0 ± 5,8 (non établi) ; reprises nées d'une passe en vol 11,3 -> 13,2 (+ 1,9 ± 1,0, D-99).
- **Limites** : temps de rencontre optimiste contre la vraie course du moteur (`step`, 120 situations, `L164d-validation.log`) : médiane − 0,25 s, un cas sur dix à − 1,38 s ou pire (point fixe d'avant : − 1,64 et − 5,81 s) ; les 400 autres situations de cette validation comparent seulement la recherche à une grille plus fine. Effet lu dans les chiffres, pas regardé à l'écran ; candidat au pressing encore choisi au point fixe ; couvreur et chasseur inchangés.

## Correction du calcul après la première série (26/12/2026)

- **Trouvé par le contrôle de forme** (`forme.py` : pas de 0,1 s non inscrit), puis vérifié : quand le porteur croise le joueur de très près, ce passage dure parfois moins de 0,1 s, et la recherche pas à pas le sautait ; le joueur était alors jugé en retard de 0,5 à 2 s.
- **Fréquence** : 124 situations sur 20 000 tirées au hasard (0,62 %) ; dans 8 vrais matchs (graines 0 à 7), 8 temps sur 15 172, un choix de presseur changé sur 49 536. Essais ponctuels, relevé non conservé ; l'ancienne recherche n'existe plus dans le code.
- **Correction** (`movement._crossing`) : près de la cible, dixième de pas et fouille des creux. Reste 2 cas sur 100 000, 0,043 s au plus (`L164d-pas.log`, `l164d_pas.py`). Aucun changement de règle, de critère ni de sonde.
- **Le moteur ayant changé, la première série 0 à 99 ne compte plus** : rejouée en entier, mêmes sondes et mêmes critères (contrôle de sonde `SÉRIE POSSIBLE` inchangé). Les résultats ci-dessus sont ceux de la série rejouée. L'essai décisif (200 à 249) avait tourné avec l'ancienne recherche.

## Test de légitimité de `MEETING_STEP_S` (`docs/AUTHORED_RULES.md`, section 2 ; DEC-288, DEC-265)

- **(a) Type** : constante de calcul ; ni `authored`, ni constante physique (b et c sans objet). Valeur : le pas du moteur, égalité gardée par un test.
- **(d) Ablation** : sans pas, c'est la solution exacte du même premier instant ; écart mesuré ci-dessus.
- **(e) Contradiction** : aucune, le modèle de course est celui de `time_to_reach_s`.

## Tests

- Nouveau : `tests/test_v2_l164d_rencontre.py` (13 tests) : cible immobile à l'identique ; quatre scènes contre la vraie course de `step` ; premier instant contre un balayage à 0,002 s ; croisement bref retrouvé (1 500 cas, 0,001 s) ; être passé n'est pas y être ; porteur plus rapide, temps fini ; presseur qui recule gardé, dépassé remplacé ; presseur seul concerné.
- **Deux tests de sonde changés de graine, critères inchangés** : les parties ont changé et leur match n'avait plus de cas à observer. `test_sonde_profils.py` 3 -> 9 ; `test_sonde_figes.py` 4 -> 0. La graine 14, d'abord choisie, donnait 4 contre 5 : la règle y est rejouée sur des positions arrondies à 0,01 m et un joueur tombe sur le seuil ; sans arrondi, 5 contre 5. Défaut de l'outil de mesure, égalité vérifiée sur les 17 autres graines et sur 18 du moteur précédent.
- Carte des attributs : deux lignes pour `movement.time_to_meet_s` (Agility avec Pace, avec Acceleration), même grandeur que DEC-286. Registre des couches à jour.

## Décisions de Fred

- DEC-288 (niveau 3), tranchée par le propriétaire, K2 contre l'avis de Fred.
- DEC-289 (niveau 3) : dette des milieux défensifs ré-acceptée, référence déplacée au `L164c2`, écart écrit à `portes.md`. **Appliquée sous délégation du propriétaire (26/12/2026)** : « Finis ce ticket puis enchaine automatiquement sur les tickets suivants logiques. Je valide systématiquement les recommandations des experts donc ne me sollicite pas tant que je ne reprends pas le contrôle ».

## Acceptance criteria

- [x] M3 lu avant tout code ; M1 remplacé par l'essai en match (DEC-288) ; contrôle de sonde
- [x] Tests : cible immobile = loi actuelle ; porteur lancé et défenseur qui recule = titulaire gardé ; défenseur dépassé et partenaire plus proche = relais permis ; porteur plus rapide = temps fini
- [x] Une série, K1 à K3 ; suite complète ; registre des couches
- [x] D-98 et D-41 relues ; durée réelle relevée

## Estimation

3 h (analyse et sondes 1 h, développement et tests 1 h, lecture, dettes et clôture 1 h), confiance moyenne. Machine : environ 1 h 30 à 2 h.

## Comments

- 26/12/2026, Claude : suite complète (PC, `-n 16`) : 5 237 passés, 5 ignorés (NLG), 0 échec, 8 min 21 (`L164d-suite.txt`) ; passage précédent, même moteur : un échec, la garde des milieux défensifs, traité par DEC-289. Contrôle complet « attribut 99 contre 11 », 32 graines : `2 passed in 1884.16s (0:31:24)` (`L164d-controle-complet.log`). Déterminisme : empreintes égales 100 sur 100 entre trois sondes. Temps réel : environ 2 h 10 pour 3 h estimées (− 28 %) ; machine : environ 3 h 30 pour 1 h 30 à 2 h estimées (première série annulée par la correction du calcul).
- 26/12/2026, validation, passage 1 : expert `APPROVED_WITH_RESERVATIONS` (A1 et A2, RÉDACTION : − 9,1 % et non − 8,6 % contre la porte 1 ; biais du temps de rencontre et relevé non conservé à écrire), corrigées ; facultatif A3 fait (D-102). Contrôle qualité `VALIDÉ` ; une vérification ajoutée au test des croisements brefs (la réponse n'est jamais trop tôt). Sa remarque sur la fouille des creux non testée est démentie : sans elle, 3 des 1 500 cas de ce test échouent.
- 26/12/2026, validation, passage 2 : expert `APPROVED`, sans réserve ; contrôle qualité `VALIDÉ` ; clôture `VALIDÉ`. À signaler au propriétaire à son retour : DEC-289, appliquée sous délégation.
