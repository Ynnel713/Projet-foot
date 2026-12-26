# L199: Le défenseur qui coupe une passe la touche à 1 m, pas avec le corps sur la ligne

**Status:** livré (26/12/2026), validé expert + QC ; essai négatif, clos sans code (DEC-294)

**Autorisation :** délégation du propriétaire du 26/12/2026 : « Finis ce ticket puis enchaine automatiquement sur les tickets suivants logiques. Je valide systématiquement les recommandations des experts donc ne me sollicite pas tant que je ne reprends pas le contrôle ».

**Origine :** D-82 (bloquante à la porte 3) : un pressing récupère moins souvent le ballon qu'à la porte 1 (0,2075 -> 0,1588). `L187a` : la part due au `L164c2` (environ 30 % de l'écart) vient des défenseurs qui coupent une passe, 50,7 -> 27,5 récupérations par match.

**Le défaut :** pour partir couper une passe, un défenseur doit pouvoir amener son **corps** sur la ligne du ballon avant lui (`anticipation.reading_point`). Une fois parti, il touche pourtant le ballon à **1 m** (`match.READER_REACH_M`), comme le receveur, dont le calcul a déjà été corrigé (`L195`, `anticipation._in_reach_by`).

**Ce que fera le joueur :** un défenseur à qui il suffit de tendre la jambe tentera de couper la passe, au lieu d'y renoncer.

**Classification :** systémique (la coupe des passes est lue par la défense, le passeur et les transitions) ; fusion après la porte 3 (`L106`).

**Critère d'arrêt :** essai négatif : pas de code, D-82 au propriétaire. Essai ambigu : une extension (graines 2 400 à 2 499), puis propriétaire. Après le code, garde confirmée hors bande au rejeu : retrait, propriétaire. Interdits (DEC-292) : délai fixe, marge, seconde portée, chance de lecture retouchée pour atteindre 0,2075.

## Étape 1 : qui partirait en plus ? (moteur du `L164d`, aucun changement)

Au `L187a`, 1 162 défenseurs par match seraient admis à la lecture avec la portée de jambe, contre 607 aujourd'hui (avant le tirage d'Anticipation). Partage des admis en plus : distance du passeur à la coupe, écart à la ligne au départ, temps de passage du ballon.

**Hypothèse** (Fred) : la majorité est déjà à 1 m de la ligne **et** à moins de 3 m du passeur (borne basse au-dessus de 50 %). Vraie : la règle fait surtout partir des joueurs collés au passeur, et l'essai dira si trop de passes sont touchées. Fausse : elle rend surtout des coupes en cours de trajet. Dans les deux cas, l'essai de l'étape 2 est joué ; le partage explique son résultat, il ne le remplace pas.

## Étape 2 : essai en match (graines neuves 2 300 à 2 399, copie du moteur, une seule ligne changée)

`reading_point` : « son corps est sur la ligne à temps » devient « il a le ballon à portée de jambe à temps » (`_in_reach_by`, règle existante du receveur). Rien d'autre.

| Issue | Condition | Suite |
|---|---|---|
| Positif | T, part des passes au sol du jeu courant touchées d'abord par un adversaire de champ : borne haute à 95 % d'au plus **10,8 %**, **et** récupérations par lecteur, dans les 5 s d'un pressing, en hausse établie (borne basse au-dessus de 0) | étape 3 |
| Négatif | borne basse de T au-dessus de 10,8 % | pas de code, propriétaire |
| Ambigu | le reste | extension 2 400 à 2 499, lue sur les 200 matchs, puis propriétaire |

- Graines : le contrat disait 200 à 299 ; changées avant l'essai, car déjà jouées par `L38b`, `L164c1`, `L164d`, `L187a` et `L187b` (contrôleur de sonde).
- T exclut les relances à la main du gardien, comme au `L193`.
- **10,8 %** : borne haute du réel quand on compte les passes « Ground » et « Low » de StatsBomb (10,23 % [9,68 ; 10,81], D-76). T mesurée au `L193` : 10,17 %, sur un moteur antérieur ; base à remesurer ici.
- Rapportés sans décision : part des pressings suivis d'une récupération, récupérations par cause, touches à moins de 3 m du passeur, passes au sol.
- **Puissance** : T, demi-intervalle de ± 0,2 point à 100 matchs (`L193`) ; récupérations par lecteur, ± 1,9 par match (`L187a`).

## Étape 3 : code et série, seulement si l'essai est positif (graines 0 à 99, moteur du `L164d` contre moteur modifié)

- **R1** : récupérations par lecteur en hausse établie ; T sous la même limite.
- **Gardes** : batterie des 12, gardes des dettes (centraux 435 m, milieux défensifs 714,8 m), `ECRAN-01`, grappes, face-à-face compris. Hors bande : rejeu sur 100 à 199 ; confirmée : retrait.
- **Attente dite d'avance** : D-82 ne reviendra sans doute pas à la porte 1 ; environ 70 % de l'écart est antérieur au `L164c2` et vient lui aussi de la lecture des passes, devenue juste au `L164b` (`L188`, DEC-214 ; corrigé sur l'avis de Fred, la première version disait « sans cause mesurée »).
- Témoins : buts, tirs, face-à-face. D-76 et D-75 relues.

## Résultat (100 matchs par moteur, graines 2 300 à 2 399, PC)

**Essai négatif : pas de code, étape 3 non jouée.** Relevés : `L199-partage.log`, `L199-comparaison.log`, `L199-en-route.log`.

| Par match | Moteur | Règle essayée | Écart |
|---|---|---|---|
| T, passes au sol touchées d'abord par un adversaire | 9,27 % [9,08 ; 9,44] | **24,31 % [23,67 ; 24,89]** | limite 10,8 % |
| Récupérations par lecteur, 5 s après un pressing | 28,4 | 241,1 | + 212,8 ± 10,0 |
| Pressings suivis d'une récupération | 0,1569 | 0,3395 | |
| Coupes à moins de 0,5 m du départ | 5,6 | 207,0 | + 201,4 ± 9,5 |
| De 0,5 à 1 m | 8,3 | 12,5 | + 4,2 ± 0,9 |
| De 1 à 3 m | 20,8 | 22,9 | + 2,1 ± 1,3 |
| De 3 à 10 m | 38,3 | 37,1 | − 1,2 ± 1,5 |
| Au-delà de 10 m | 40,4 | 36,4 | − 4,1 ± 1,7 |

- **Pourquoi** : au départ de la passe, le ballon est déjà à moins de 1 m du défenseur collé au passeur. La règle le déclare « à portée » sans qu'il ait à bouger, et il prend le ballon aussitôt. Ce n'est plus lire une passe, c'est un contre ou un tacle.
- **Hypothèse du partage, vraie** : 74,8 % [74,3 ; 75,2] des admis en plus sont à 1 m de la ligne et à moins de 3 m du passeur ; 46,8 % sont derrière ou à côté de lui.
- **Et sans ces joueurs-là ?** Coupes à plus de 1 m du départ, à nombre de passes égal : + 8,5 par match [+ 5,6 ; + 11,3], loin des + 20 écrits à DEC-294 et des 40 récupérations manquantes. Ordre de grandeur seulement : mesuré dans un match où 200 passes de plus sont déjà coupées aux pieds du passeur.
- **Base** : T vaut 9,27 % et non 10,17 % (`L193`). Cause probable, non établie : le `L164c2`, qui a retiré environ 15 passes perdues par match. Les autres comptes retrouvent le `L187a` sur 100 autres graines (pressings 832,7 contre 830,5 ; lecteurs 332,1 contre 330,8).
- **Par zone** (D-76) : trop de coupes près du passeur (2,8 % des passes, réel 1,0 ou 1,4 %) ; en route, 6,4 % contre 6,7 ou 8,8 % selon que StatsBomb est lu sans ou avec les passes « Low » : manque non confirmé.

**À l'écran :** rien ne change. Un défenseur laisse encore parfois filer un ballon à portée de jambe ; un pressing récupère le ballon environ une fois sur six.

**Décision (DEC-294, Fred, niveau 3)** : clôture sans code. D-82 reste bloquante à la porte 3, référence porte 1 inchangée ; repère réel mesuré avant cette porte (fiche `L106`). Changer la référence revient au propriétaire en personne : la délégation du 26/12/2026 n'est pas utilisée pour cela.

**Chiffres repris d'autres relevés** : 0,2075, 0,1588, 50,7, 27,5, 830,5 et 330,8, `L187a-pressings.log` et D-82 ; 10,23 [9,68 ; 10,81], 1,0, 1,4 et 7,6 %, `L193-analyse-100.log` ; 6,7 et 8,8 %, soustraction de ces lignes ; 2,8 et 6,4 %, coupes par distance rapportées aux 1 224,9 passes.

## Instrument

`mesures/l199_sonde.py` : une seule partie par graine, sondes du `L187a` (récupérations par cause) et du `L193` (passes touchées) réunies, sans tirage ajouté ; empreintes contre `L164d-empreintes-0-99.json` sur les graines 0 à 5.

## Contrôle préalable, connu avant l'essai officiel (graines 0 à 5, 26/12/2026)

- Sonde neutre : 6 empreintes sur 6.
- T : 9,88 % [9,11 ; 10,57] -> 23,54 % [20,99 ; 26,55] (`L199-validation.log`, refait après les corrections du contrôleur ; 9,87 et 23,46 % avec les relances à la main) ; récupérations par lecteur 29,5 -> 222,5 par match. **L'issue négative est donc attendue.** Les critères écrits au-dessus ne changent pas.
- 45 % des défenseurs admis en plus sont derrière ou à côté du passeur : le ballon part sans venir vers eux.
- Comparaison aux chiffres connus : admis par le moteur 598 par match (607 au `L187a`) ; à portée de jambe 1 156 (1 162) ; récupérations par lecteur 29,5 (27,5) ; T 9,88 % (10,17 % au `L193`, moteur antérieur).
- Contrôleur de sonde (26/12/2026) : À CORRIGER, quatre points corrigés (relances à la main, graines, validation écrite, chemins). Son recalcul séparé, graine 0 du moteur modifié : 563 admis en plus contre 563 ; 322 coupes au journal du match contre 322 ; empreinte identique avec et sans sonde. Cas relus : 18,8 s, Abline passe, Diomandé, à 0,60 m de lui et derrière la ligne de départ, coupe à 18,9 s ; 164,5 s, Zakaria passe, Danois, à 0,96 m, coupe à 164,6 s. 209 des 322 coupes arrivent dans le dixième de seconde qui suit la passe.
- Le partage compte aussi les remises en jeu (19 passes sur 1 389, négligeable) ; pour un joueur derrière le passeur, « écart à la ligne » est sa distance au passeur.
- Ajout à la sonde après cette lecture : endroit des coupes par tranche de distance, et part des défenseurs derrière le passeur (rapportés, sans décision).

## Critères d'acceptation

- [x] Sonde neutre (6 empreintes sur 6) et contrôlée (quatre points corrigés)
- [x] Partage des admis en plus
- [x] Essai lu selon la table : négatif
- [x] Sans objet (essai négatif) : code, tests, série, gardes, carte, registre, suite complète, « 99 contre 11 »
- [x] D-82, D-76 relues

## Estimation

3 h 30 si l'essai est positif (sonde et lecture 1 h, développement et tests 1 h, série et gardes 45 min, documentation et clôture 45 min) ; 1 h 45 sinon. Confiance moyenne. Machine : environ 35 min pour l'essai, puis environ 2 h 30.

**Réel** : 1 h 15 pour 1 h 45 (issue sans code), − 29 % ; machine 45 min, contrôles compris.

## Comments

- 26/12/2026 : résultat et DEC-294. Décision de Fred appliquée sous la délégation citée en tête ; la question de la référence de D-82 attend le propriétaire (fiche `L106`).
- 26/12/2026, passage 1 : QC VALIDÉ (trois retouches de rédaction, faites) ; expert APPROVED_WITH_RESERVATIONS. **A1** (fond : la règle de lecture du repère réel pouvait lever le blocage faute de preuve) et **A2** (fond : une porte ne peut pas être seul porteur de D-82), acceptées au titre de la délégation citée en tête (« Je valide systématiquement les recommandations des experts »), reportées dans la fiche `L106`, D-82, DEC-294 et la fiche `L27` ; A3, A4 (rédaction) corrigées ; A5 : T avec la règle bornée vers 10,0 %, corrigé ; « 9,87 et 23,46 % » et « 209 des 322 coupes » n'ont pas de relevé conservé.
- Suite complète (PC, `-n 18`, 8 min 06) : 5 237 passés, 5 ignorés, égal à l'attendu.
- Aucun fichier de `v2engine/`, `scripts/` ou `tests/` modifié ; règle essayée dans une copie (`C:\simulafoot-series\L199`), une ligne : `if ball_s is not None and not _in_reach_by(opponent, point, ball_s)`.
- 26/12/2026, passage 2 : expert APPROVED, QC VALIDÉ, clôture.
