# L205: Un ballon libre qui entre dans le but est un but

**Status:** livré (29/12/2026), validé expert + QC

**Origine :** dettes D-107 et D-108 (`L201`), deuxième lot de la phase 4 (propriétaire, 28/12/2026, DEC-323). DEC-331.

**Le défaut :** un ballon libre est jugé « sorti » dès que son trajet du pas franchit une ligne, avant tout contact (`match._step_loose_ball`). Entre les poteaux et sous la barre, sans tir en vol, il donne un corner ou une sortie de but. Un joueur qui pouvait le toucher avant la ligne, dans ce même pas de 0,1 s, ne le touche jamais, toutes lignes comprises.

**Ce que verra le spectateur :** un tir contré qui finit au fond compte comme but ; un joueur à portée joue le ballon juste avant qu'il sorte. Un ballon claqué par le gardien entre les poteaux monte avant la ligne, dans le moteur ; **l'image ne le montre pas encore passer au-dessus de la barre** (D-134). Et, plus gênant, un ballon rendu au gardien qui roule dans son but compte lui aussi : aujourd'hui caché derrière un corner.

**Cause :** l'ordre du jugement (la ligne avant les joueurs), et un but réservé au tir en vol. Le ballon tenu a été corrigé au `L201`, pas le ballon libre.

**Classification :** systémique, comme le `L201` dont c'est la suite (Fred). Aucune fusion dans `main` (porte 3 rouge, DEC-327).

**Critère d'arrêt :** C1, C2 ou C3 non nul : erreur de code, corrigée, série relancée. C4, C5 ou C6 hors seuil, confirmé sur les graines 100 à 199 : arrêt et propriétaire, pas de seconde version. Alerte sur les buts confirmée avec C4 tenu : le propriétaire tranche, rien n'est compensé ailleurs.

## Règle (Fred, niveau 3, DEC-331)

1. **Contacts d'abord.** Ils se calculent sur le pas entier ; seuls comptent ceux qui ont lieu au plus tard quand le ballon atteint la ligne (sur elle, il est encore en jeu, Loi 9). Le pas n'est pas raccourci : la place des joueurs se déduit de la fin du pas.
2. **But** si personne ne l'a touché, entre les poteaux et sous la barre, avec le test de hauteur du tir en vol. Un seul jugement pour le ballon libre et le ballon tenu, retour à la faute compris (but contre son camp de l'équipe avantagée).
3. **Sinon**, ballon sorti, comme avant.
4. **Ballon claqué** dont le trajet coupe la ligne entre les poteaux : il reçoit la hauteur qui met son bas à celle de la barre sur la ligne. Corner, comme la convention écrite. À l'écran, la hauteur se perd sur la ligne (D-134). Gardien sur sa ligne : ballon posé à cette hauteur.
5. **À qui compte le but** : tir cadré contré qui entre sans autre touche, but du tireur, issue du tir « but », contre gardé en trace. Tir non cadré dévié dedans : contre son camp. Nouvelle touche : dernier toucheur.
6. **Remises en jeu**, ballon entré sans autre touche : dans son propre but, corner ; dans le but adverse, sortie de but pour une touche. (Le coup franc indirect n'existe pas dans le moteur : le hors-jeu rend le ballon à un joueur, au pied.)

Aucune constante, aucun attribut, aucun tirage de plus.

**Écarté :** corriger le gardien dans le même ticket (deux causes distinctes ; la course touche tous les receveurs, une règle pour le seul gardien serait une rustine) ; le corriger d'abord (faux corners gardés) ; marquer le claqué sans hauteur ; toucher à `possession.MISS_RETRY_S` (partagée).

## Ballons rendus au gardien : comptés, pas corrigés ici

Quatre scènes relues pas à pas (essai de 8 matchs, moteur inchangé) :

| Scène | Ce qui se passe |
|---|---|
| 9400 à 919 s ; 9406 à 5 305 s | passe jamais jointe : le gardien freine et s'arrête au point de réception, le ballon lui passe à 1,8 m puis à 1,1 m, il le poursuit et freine de nouveau derrière lui |
| 9401 à 5 505 s ; 9402 à 3 736 s | contrôle raté à 3 ou 4 m de sa ligne, ballon dévié vers son but à 3 m/s ; 0,5 s sans pouvoir rejouer, départ arrêté ; le ballon entre 1,3 et 1,8 s après. En 9401, son défenseur, à 10 m du but, lui passe le ballon vers le but |

- Passe jamais jointe : D-127 complétée, lot « aller au bout de sa course » (rang 13). Contrôle raté : dette nouvelle, `L27` (rang 11), avec D-106. Ordre de la phase inchangé (Fred).
- Le comptage donne la fréquence de chaque défaut ; une catégorie sans aucun cas sur 100 matchs n'ouvre ni ne complète de dette. Aucun résultat n'ajoute de correctif ici.

## Comptage de base (avant le code, jeu inchangé)

Sonde `l205_libres.py`, 100 matchs, graines 0 à 99, cloud (GitHub), moteur `779858cc` (empreinte `596bc382269fdafc`, celui du `L204`).

**Hypothèse actionnable :** environ un ballon libre par match entre sous la barre sans compter.
- Au moins 0,2 par match (borne basse) : le code se fait, avec la prévision écrite d'après ce comptage.
- Moins de 0,2 (borne haute sous 0,2) : cas trop rare pour une série de 100 matchs ; règle et scènes testées, série réduite aux gardes.
- Entre les deux : 100 matchs de plus, graines 100 à 199.

**Validité :** 100 empreintes égales à celles du `L204` (`L204-0-99-trace.json`), donc sonde neutre.

**Corrections de la sonde avant la série** (contrôle du 29/12/2026 : premier verdict `À CORRIGER`, deuxième `SÉRIE POSSIBLE` avant le comptage, troisième `SÉRIE POSSIBLE` avant la série du moteur corrigé) :
- la remise en jeu directe est notée à part, avec son genre, quelle que soit l'origine : une touche adressée au gardien ou un coup franc échappaient à l'exclusion de C1 ;
- ballon en l'air : plafond du moteur (`_jump_ceiling`, sortie du rayon comprise), et cas listés à part ;
- film pour toute sortie où un joueur était à portée, touches comprises, avec son nom ;
- contact sur la ligne même admis (le ballon y est encore en jeu, Loi 9) ;
- une passe au gardien se ferme dès que l'action change ; contrôle raté du gardien : ballon de son équipe et ballon adverse séparés ;
- ligne « dont but selon la règle du L205 », qui fonde la prévision.

**Cas relus au film** : les quatre scènes de gardien ; 9404 à 1 556 s, tir cadré contré, au fond à 24 m/s ; 9400 à 2 998 s, claqué à 3 m du but, qui roule au sol entre les poteaux ; 9405 à 4 779 s, plongeon dans les pieds à 0,5 m de la ligne (une seule image : le ballon entre au pas suivant) ; 9401 à 4 353 s, 9402 à 1 006 s et à 5 455 s, passes le long de la touche qu'un ailier, à moins d'un mètre, ne peut pas jouer avant la sortie.

**Jamais vus, vérifiés par appel direct** : tir relâché ou repoussé, conduite, remise directe (0 cas en 8 matchs). L'issue « but » n'existe pas sur ce moteur : couverte par les scènes de test et par un essai de 8 matchs du moteur corrigé, avant la série.

**Puissance** : à 0,75 ballon par match, l'intervalle sur 100 matchs est d'environ ± 0,17, assez pour trancher contre 0,2.

**Essai (8 matchs, graines 9 400 à 9 407, technique, aucune décision)** : 6 ballons entrés sous la barre hors claqué, 0,75 par match [0,38 ; 1,00] : 1 tir cadré contré, 1 plongeon dans les pieds, 2 passes au gardien jamais touchées, 2 contrôles ratés du gardien ; 8 claqués entre les poteaux ; 4 ballons sortis alors qu'un joueur pouvait les toucher avant la ligne, aucun touché. Ordres de grandeur compatibles avec le `L201`, sur un autre moteur (0,95 à 1,40 par match sur 200 matchs ; 14 claqués en 18 matchs), mais répartition différente : 1 tir contré en 8 matchs, contre 10 en 18.

### Résultat du comptage (29/12/2026, 100 matchs, `L205-base.log`)

Empreintes : 100 sur 100 égales au `L204`. Ballons entrés sous la barre, par match [95 %] :

| Origine | Cas | Par match |
|---|---|---|
| tir cadré contré | 35 | 0,35 [0,24 ; 0,47] |
| tir non cadré dévié | 14 | 0,14 [0,08 ; 0,21] |
| contrôle raté du gardien, ballon de son équipe | 12 | 0,12 [0,06 ; 0,19] |
| passe au gardien jamais touchée | 9 | 0,09 [0,04 ; 0,15] |
| autres (passe 3, plongeon 1, conduite 1, contrôle raté sur ballon adverse 1) | 6 | 0,06 |
| **total hors claqué** | 76 | **0,76 [0,58 ; 0,97]** |
| **dont but selon la règle** (personne à portée avant la ligne) | 71 | **0,71 [0,54 ; 0,90]**, dont contre son camp 0,34 [0,23 ; 0,47] |
| claqué entre les poteaux, au sol | 76 | 0,76 [0,58 ; 0,95] |

Ballon sorti alors qu'un joueur l'atteignait avant la ligne : 0,39 par match (24 touches et 12 lignes de but au sol, 3 en l'air), aucun touché. Borne basse au-dessus de 0,2 : le code se fait.

**Ballons rendus au gardien** : 28,0 passes par match, 6,3 % de contrôles ratés, 0,6 % jamais touchées. Les 21 ballons entrés étaient tous visés entre ses poteaux. Jamais touchée (9) : passe de 18 m, le ballon passe à 1,2 m d'un gardien presque arrêté (1,4 m/s). Contrôle raté (12) : gardien à 3 m de son but, ballon de 11 m/s, il entre à 2,2 m/s avec le gardien à 2 m ; dans 2 cas seulement les 0,5 s sans rejouer durent encore : c'est surtout le départ arrêté qui le bat.

**Prévision, écrite avant la série** : buts 6,00 → environ 6,7 par match (+ 0,5 à + 0,9) ; contre son camp 0,05 → environ 0,4 ; corners en baisse d'environ 0,7 ; buts autres que sur ballon libre inchangés.

## Critères de la série avant et après (écrits avant le code)

Graines 0 à 99, cloud, moteur corrigé contre `779858cc`, apparié par graine.

| | Critère | Tenu si |
|---|---|---|
| C1 | ballon libre entré entre les poteaux, sous la barre, sans être touché ni compté but (hors remise directe refusée par la règle 6 et retour à une faute) | 0 |
| C2 | ballon claqué compté but | 0 |
| C3 | ballon **au sol** sorti alors qu'un joueur autorisé l'atteignait avant la ligne | 0 |
| C4 | buts autres que sur ballon libre | dans max(5 % ; 1,96 x erreur type de l'écart apparié) |
| C5 | ligne 2 de la porte 3, contre 2,493 | + 5 % au plus (rejeu : 2,533) |
| C6 | les autres lignes de la batterie, gardes des dettes, « 99 contre 11 », suite complète | règle commune |

- **Exceptions de C3, écrites avant la série** : coup franc ou penalty sifflé avant la ligne ; ballon en l'air, listé et relu un par un (il laisse descendre le ballon de la tête, ou son saut tiré est trop court).
- **Puissance de C4** : une bande d'environ ± 0,67 but ne détecte de façon fiable (80 %) qu'un écart proche d'un but par match ; elle garde contre une erreur grossière, C1 à C3 font le reste.
- **Relevés comparés** : `libres205`, base du `L205` ; banc et écran, série « après » du `L204` ; trace, ligne et alignement, série à part du `L204` (sans banc, qui fausse les lignes 4 et 17). Même moteur `596bc382269fdafc`, mêmes machines GitHub. Condition de lecture : empreintes égales entre les deux séries du moteur corrigé, et entre deux exécutions.
- **C5** se lit sur l'écart moyen, apparié par graine, comme au `L204`.
- **Banc, changement de définition** : un tir contré qui entre quitte « tirs contrés » et rejoint « buts par tir cadré » (environ 0,35 tir par match) ; à dire pour D-83, ce n'est pas un effet de jeu.
- **Témoins sans seuil** : buts, buts contre son camp par origine, tirs, face-à-face, corners, buts par tir (D-83), écran (`ECRAN-01`).
- **Alerte probable, dite avant** : la bande des buts était de ± 11,2 % au `L204`, soit environ 0,67 but ; une hausse de 0,7 but par match est à la limite. Jamais un réglage de volume.
- **Tests (scènes)** : tir cadré contré qui entre ; tir non cadré dévié dedans ; contre puis seconde touche ; passe en retrait qui entre ; gardien qui touche avant la ligne dans le même pas (scène de D-108, inversée) ; joueur qui touche avant la touche ; contact possible seulement après la ligne ; claqué entre les poteaux, de loin et sur la ligne ; touche directe dans chaque but ; but contre son camp pendant l'avantage ; hors-jeu touché avant la ligne.
- **Déterminisme** : deux exécutions, mêmes empreintes.

## Résultats de la série (29/12/2026, cloud, moteur `c9614606c570ec73`)

**Validité.** Graines 0 à 99 : empreintes du moteur corrigé égales entre les deux séries (100 sur 100) et au rejeu (4 sur 4). Graines 100 à 199, rejouées à cause de l'alerte sur les buts : base rejouée égale au `L204` (100 sur 100).

| | Critère | Graines 0 à 99 | Graines 100 à 199 | Lecture |
|---|---|---|---|---|
| C1 | entrés sous la barre sans compter | 152 → 0 | 165 → 0 | tenu |
| C2 | claqués comptés but | 0 | 0 | tenu |
| C3 | ballon au sol sorti devant un joueur à portée | 36 → 0 | 25 → 0 | tenu |
| C4 | buts autres que sur ballon libre | 6,00 → 6,24, + 0,24 [− 0,20 ; + 0,68], bande ± 0,44 | 5,86 → 6,06, + 0,20 [− 0,27 ; + 0,67], bande ± 0,47 | dans la bande |
| C5 | ligne 2 de la porte 3 | 2,493 → 2,505, + 0,5 % | 2,533 → 2,515, − 0,7 % | tenu (+ 5 %) |
| C6 | autres lignes de la batterie | 11 vertes sur 12 | 11 vertes sur 12 | tenu, sauf les buts |
| C6 | gardes des dettes, « 99 contre 11 » | 3 dans la bande ; 2 passés (32 graines de scène) | — | tenu |
| C6 | buts par match | 6,00 → 6,89, + 0,89 [+ 0,41 ; + 1,37] | 5,86 → 6,76, + 0,90 [+ 0,41 ; + 1,39] | **alerte confirmée : au propriétaire** |

(C1 compte aussi les claqués au sol entre les poteaux, qui passent maintenant au-dessus de la barre dans le moteur.)

**Les deux ballons en l'air sortis au-dessus d'un joueur, relus pas à pas** : graine 12 à 1 967 s, une faute est sifflée dans le duel (exception écrite). Graine 69 à 2 921 s, un attaquant seul attend que le ballon descende à son front et ne voit pas la ligne : il pouvait le toucher à 0,025 s, l'attend à 0,047 s, le ballon sort entre les deux. Hors du sujet, 1 cas en 200 matchs : D-133.

**D'où viennent les buts en plus** (200 matchs, par match) : 0,68 sur ballon libre (135 buts) ; les autres, + 0,22 [− 0,10 ; + 0,54], ne sont pas établis.

| Origine des 135 buts | Cas | Compté à |
|---|---|---|
| tir cadré contré | 61 | tireur |
| tir non cadré dévié | 19 | contre son camp |
| passe au gardien jamais touchée | 23 | contre son camp |
| contrôle raté du gardien, ballon de son équipe | 18 | contre son camp |
| contrôle raté du gardien, ballon adverse | 5 | contre son camp |
| autres (conduite, passe, plongeon, contrôle raté) | 9 | selon le dernier toucheur |

**Contre la porte 1** (dérive cumulée, DEC-256 ; `L205-derive.log`, cloud) :

| Ligne | Graines 0 à 99 | Graines 100 à 199 | Lecture |
|---|---|---|---|
| Buts par match | 5,94 → 6,89, + 16,0 %, bande 10,2 | 6,22 → 6,76, + 8,7 %, bande 11,1 | alerte non confirmée ; proche de la limite, à surveiller jusqu'à la porte 4 |
| Pressings suivis d'une récupération | − 21,0 % | − 22,9 % | rouge connu (D-82, `L27`), inchangé |
| Course rapide | − 10,9 % | − 11,1 % | dérive connue ; référence déplacée au `L188` (DEC-322) |

Les autres lignes ne montrent aucune dégradation (face-à-face − 27 %).

**Prévision contre mesure** : buts sur ballon libre prévus 0,71, mesurés 0,65 et 0,70 ; buts en plus prévus + 0,5 à + 0,9, mesurés + 0,9 (haut de la fourchette) ; contre son camp prévus 0,4, mesurés 0,46 et 0,39 ; corners prévus − 0,7, mesurés − 0,69 et − 0,54.

**Témoins** : tirs − 0,84 et + 0,54, dans la bande ; face-à-face − 3,2 % et − 0,5 %, dans la bande ; effet à l'écran, les deux indicateurs dans la bande sur les deux séries. Buts par tir cadré (banc) 0,399 → 0,443 : le changement de définition (tir contré qui entre) en explique environ un tiers, le reste n'est pas établi (calcul de l'expert ; noté en D-83).

**Tests** : 40 scènes nouvelles et une scène de D-108 inversée. Contrôle par erreurs volontaires (27, une à la fois) : 25 attrapées ; les deux autres n'effacent pas le genre de la remise après un arrêt ou un contre, ce qui ne peut pas arriver sur une remise.

**Relevés** : `L205-base.log`, `L205-apres.log`, `L205-comparaison.log`, `L205-batterie.log`, `L205-ligne2.log`, `L205-defense.log`, `L205-ecran.log`, `L205-gardes.log`, `L205-attribut-99-11.txt`, `L205-cas-en-l-air.log`, `L205-banc-100.json` (buts par tir cadré), et les mêmes en `L205-rejeu-…` pour les graines 100 à 199 (ni ligne ni alignement au rejeu : verts à la première série) ; traces `L205-0-99-trace.json` et `L205-100-199-trace.json`.

**À voir à l'écran** : un tir contré qui finit au fond, compté ; un ballon claqué, qui monte puis retombe d'un coup sur la ligne et roule dans le but avant le corner (défaut d'écran connu, D-134, environ 0,8 fois par match) ; un ballon rendu au gardien qui entre (encore trop fréquent).

## Question au propriétaire (posée à la clôture : critère d'arrêt)

**Réponse du propriétaire (29/12/2026)** : « J'accepte et je reprends le contrôle des tickets et des décisions ». Hausse acceptée jusqu'à la correction du gardien.

Une fois corrigé, environ 0,9 but de plus par match (6,0 → 6,9), dont un tous les cinq matchs sur un ballon rendu au gardien, ce qui n'arrive presque jamais en vrai (tous les buts contre son camp réunis : environ 0,1 par match, ordre de grandeur non sourcé ; le moteur en a 0,4). Accepter ces buts jusqu'à la correction du gardien (rangs 11 et 13) ? Fred recommande oui ; s'il se trompe, le score est plus gonflé que prévu jusque-là. Refus : le `L205` attend la correction du gardien. À savoir : la hausse consomme presque toute la marge sur les buts à la porte 4 (contre la porte 1 : + 16,0 % et + 8,7 %, pour une bande de 10 à 11 % ; sur les 200 matchs réunis, environ + 12 %, hausse réelle même si la règle ne la dit pas confirmée) ; les lots suivants qui ajouteraient des buts la rendraient rouge.

## Estimation

Analyse 40 min, développement 50 min, tests 50 min, vérifications et clôture 80 min : **3 h 40**. Confiance : moyenne (origines mal connues avant le comptage). Machine à part : comptage 15 min, série 40 min (GitHub), suite complète 25 min.

**Durée réelle** : environ 3 h 20 (− 9 %), déduite de l'horloge. Machine : séries environ 1 h 40 (dont 25 min perdues, machine GitHub figée au téléchargement du code), suite 28 min, « 99 contre 11 » 45 min.

## Décisions de Fred

- **DEC-331 (niveau 3, appliquée sous la DEC-312)**, sauf l'acceptation de la hausse des buts, au propriétaire.

**Blocked by :** rien. **Bloque :** rien.

## Comments

- 29/12/2026, contrôle qualité : VALIDÉ, aucun bloquant. Remarques : liste `heights` d'un test jamais vérifiée (sans effet sur ce qu'il attrape) ; changement de `sonde_attaque.py` défensif ; `shot_calibration.py` et `mesure_tirs_par_distance.py` lisent encore « contré » (noté dans `INDICATEURS_V2.md`) ; ballon à l'aplomb d'un poteau et claqué qui s'arrête avant la ligne non testés.
- 29/12/2026, expert, passage 1 : APPROVED_WITH_RESERVATIONS, empreinte `5a71038b`. A1 (fond) hausse des buts : au propriétaire. A2 (fond) dérive contre la porte 1 non rapportée : calculée, ajoutée à la question et au `L144`. A3 (fond) ballon claqué au-dessus de la barre dans le moteur mais pas à l'écran : option (a) recommandée par l'expert, appliquée sous la délégation (DEC-312), phrases corrigées, dette D-134. A4 et A5 (rédaction) : corrigées. Facultatifs : A6 notée en D-133, A7 (docstring de `shooting.parry_velocity`) au prochain lot moteur.
- 29/12/2026, expert, passage 2 : APPROVED_WITH_RESERVATIONS, empreinte `4a1d15de`. A2 à A5 levées ; reste A1, au propriétaire. Facultatifs A8 et A9 repris.
- 29/12/2026, propriétaire, réserve A1 (hausse des buts, + 0,9 par match) : « J'accepte et je reprends le contrôle des tickets et des décisions ». La délégation DEC-312 prend fin avec ce ticket.
- 29/12/2026, clôture VALIDÉ. Réserve A1 acceptée par le propriétaire (citation ci-dessus) ; A2 à A5 levées par l'expert au passage 2.
