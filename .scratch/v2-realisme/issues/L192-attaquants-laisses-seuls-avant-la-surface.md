# L192: Attaquants laissés seuls avant la surface, et marqueurs en retard (diagnostic)

**Status:** livré (23/12/2026), validé expert + QC ; clos sans correction (mesure seule, DEC-242) ; phase 2 (défense), en tête de la phase après `L191` (livré le 22/12/2026) et `L148`, avant `L93b`, `L55c` et `L57` ; dérogation du propriétaire du 22/12/2026 (règle 3 du `L136`, DEC-233 : « Votre ordre, avec dérogation »), valable pour ce seul ticket. Diagnostic d'abord, aucun code moteur.

**Origine :** même constat du propriétaire que le `L191` (« attaquants laissés totalement seuls par moment »). Réunit les tickets écrits sous les numéros `10l` et `10m` dans une ancienne copie du projet ; originaux : `.scratch/v2-realisme/apports-22-12-2026/originaux/`.

**Dette portée : D-68** (22/12/2026, DEC-236, décision du propriétaire à la clôture du `L191` : « Clore, dette au L192 ») : défenseurs en replacement devant le ballon près de leur but (C2' 1,04 par instant, cible ≤ 0,5) ; première hypothèse H1 : le retard de Teamwork sur la ligne (`bloc._line_for`, `line_lag_s`) à la montée seulement, comme la directive « piège collectif » du 28/10/2026 (aujourd'hui aussi au recul) ; critère d'arrêt de Fred dans `docs/DETTES.md` (D-68). Sondes réutilisables : `scripts/sonde_suivi_ligne.py`, `scripts/sonde_ligne_ballon.py`.

**Cause supposée :** le marquage ne commence qu'à `defense.DANGER_M` = 25 m du but. Au-delà, un attaquant n'est à personne en particulier. En deçà, un marqueur désigné loin de son attaquant met du temps à le rejoindre.

## Mesure de départ (22/12/2026, moteur `2b83ca6b`, 6 extraits de 20 min)

| | Ancien moteur | Aujourd'hui | Avec l'essai du `L191` |
|---|---|---|---|
| Attaquants entre 25 et 40 m du but : marqués | 19 % | 18 % | 18 % |
| Les mêmes : libres à 5 m ou plus | 61 % | 55 % | 55 % |
| Marqueurs à 5 m ou plus d'un attaquant à 25 m du but ou moins | 47 % | 30 % | 22 % |

Lecture : le `L191` seul ne change rien aux attaquants entre 25 et 40 m ; il réduit le retard des marqueurs. Limites : petit échantillon, instants corrélés, pas d'intervalle, autre poste que le PC. Un attaquant libre loin du ballon n'est pas toujours une faute : séparer côté du ballon et côté opposé, et chercher un repère réel.

## What to build

Diagnostic sur 100 matchs, après le `L191` : part des attaquants libres entre 25 et 40 m selon le côté du ballon et l'accès à une passe ; part qui reçoit puis tire ou fait tirer ; cause du retard des marqueurs (désignation tardive, distance de départ, allure).

**Hypothèse actionnable (DEC-108) :** les attaquants libres et accessibles de cette zone créent un danger mesurable. Positif : correctif créé (prise en charge par zone, le défenseur garde sa ligne). Négatif : clore en dette. Ambigu : graines 100 à 199.

**Déjà écarté sur l'ancien moteur :** étendre le marquage individuel à 40 m ; les attaquants libres baissent, mais la ligne se casse davantage (47 à 55 % près du but).

**À lire avant :** `L20` et ses enfants, `L149` (engagement du marquage, après la calibration), D-57.
**Attributs :** à vérifier au diagnostic (Marking, Positioning déjà lus). **Classification :** mesure seule.
**Blocked by:** `L191`. **Bloque:** `L54`.

## Contrat de mesure (23/12/2026, avant la série ; Fred niveau 2, DEC-241)

**Estimation révisée** (annoncée avant de commencer) : 3 h 30 au lieu de 2 h 40, l'essai de la D-68 n'étant pas compté au départ ; confiance faible. Le repère réel, ajouté par le contrat, est absorbé dans ce total.

**Repère réel** : 20 matchs SkillCorner (championnat d'Australie 2024/25, `scripts/suivi_reel.py`), indicatif pour la Ligue 1. Publié entre 25 et 40 m : non trouvé. Voisin lu par Fred : Hudl StatsBomb, zone 14, 27 à 50 % de receveurs sans défenseur à 4,6 m (deux équipes de Premier League).

**Réception, même définition des deux côtés** : le porteur change au profit d'un coéquipier du porteur connu précédent, même période ; receveur de champ (détecté, côté réel) qui garde le ballon au moins 0,3 s (3 images à 10 par seconde) ; distance au centre du but adverse, dimensions réelles du terrain ; état lu à la première image. **Libre** : aucun défenseur de champ à moins de 5 m. Coups de pied arrêtés exclus : phase `set_play` côté réel ; côté moteur, 5 s après un corner ou un coup franc (durée médiane réelle de la phase `set_play` : 4,8 s, 360 phases).

**A. Attaquants entre 25 et 40 m**
- Description sans vote, toutes les 0,5 s : part marquée, part libre, selon le côté (côté du ballon, axe, côté opposé) et l'accès à une passe (pas hors-jeu, à 40 m ou moins du porteur, réussite `pass_success_probability` au moins `OPEN_LANE_PROBABILITY`, positions réelles ; réussite jugée surestimée, D-50).
- **E1** = part libre du moteur moins part libre réelle, réceptions entre 25 et 40 m, en points.
- **E2** = part de la qualité des tirs (`ShotEvent.quality`, contre compris, définie pour tout tir) due au caractère libre. Chaque tir va à la dernière réception de la zone, dans les 10 s et avant la perte. E2 = somme, par strate, de [réceptions libres × (qualité par réception libre − par réception non libre)] / qualité du match hors coups de pied arrêtés ; strates : transition ou défense placée × 25-30, 30-35, 35-40 m × axe (largeur de la surface) ou côté ; strate à moins de 30 réceptions non libres : moyenne non libre de sa phase.
- **Positive** : E1 >= 10 points (borne basse > 0) et E2 >= 10 % (borne basse > 5 %). **Négative** : borne haute de E1 < 10 points, ou borne haute de E2 < 10 %. **Ambiguë** : sinon.

**B. Marqueurs en retard** : attaquant à 25 m ou moins, marqué, marqueur à 5 m ou plus.
- **E1b** : même écart que E1, réceptions à 25 m ou moins. Rapporté aussi : retards où aucun défenseur de champ n'est à moins de 5 m.
- Cause exclusive, dans l'ordre (« arriver » = être à 5 m, loi `movement.time_to_reach_s`, état copié à la désignation ou à l'entrée dans les 25 m) : PERCEPTION (à moins de 5 m de la place perçue) ; ALLURE (désigné assez tôt pour arriver à pleine vitesse) ; RELAIS (un autre marqueur juste avant) ; DÉSIGNATION TARDIVE (serait arrivé, désigné dès l'entrée ; sous-cause : aucun libre, ou libre non désigné) ; DISTANCE DE DÉPART. Parts non exclusives rapportées aussi.
- **Positive** : E1b >= 10 points (borne basse > 0) et une cause >= 50 % (borne basse >= 40 %). **Négative** : borne haute de E1b < 10 points. **Ambiguë** : sinon, ou cause dominante différente par instant et par épisode.
- Biais connu : ALLURE suppose que le marqueur connaît d'avance la place actuelle de l'attaquant ; elle est un maximum.

**C. H1 de la D-68**, en dernier, dans une copie jetable hors du dépôt (une ligne changée : sans ballon, hauteur perçue = la plus basse de la ligne du moment et de la ligne retardée). Terme du retard <= 0,15 m : simple contrôle de pose (vrai par construction). Test : C2' en baisse d'au moins 0,1, différence appariée par graine excluant 0 ; hors-jeu 3 à 5 ; batterie sans alerte non prédite. **Échec** : H1 abandonnée, D-68 reste ouverte, porteur à nommer à la porte 2. **Succès** : aucun code ; question au propriétaire, car H1 retire à Teamwork son effet sur le recul (DEC-035, carte des attributs).

**Lecture** : intervalles à 95 % par bootstrap sur les matchs (2 000 tirages, les deux échantillons pour E1 et E1b) ; au moins 300 réceptions libres et 300 non libres par source, sinon ambigu ; sensibilités sans vote : 3 et 4,6 m, 5 et 15 s, sans filtre de durée, défenseurs détectés seulement. E2 est une association, pas une preuve de cause.

**Sort des issues (DEC-108)** : A positive, sous-ticket « prise en charge par zone » proposé au propriétaire (marquage à 40 m exclu) ; B positive, sous-ticket sur la cause dominante ; négative, dette nommée, aucun ticket ; ambiguë, graines 100 à 199, puis le propriétaire.

**Critère d'arrêt** : empreintes changées par la sonde : retour au propriétaire.

## Validation de la sonde (DEC-185, avant la série)

`scripts/diagnostic_attaquants_libres.py` (empreintes dans `mesures/L192-sonde.sha256` : la première est la version de la série moteur, la deuxième suit le seul ajout de la mesure réelle sans ballon et de sa ligne d'analyse, la troisième est la version livrée, affichage seul modifié ; le relevé du moteur n'a pas changé entre les trois) : 100 empreintes de match sur 100 égales à `L191-suivi-100.json` (`mesures/L192-empreintes.log`) ; chaque cause obtenue sur données réelles (2 matchs) et en scène fixe ; recalcul hors de la sonde sur 2 matchs de 45 min (`mesures/l192_verif_main.py`, `L192-verification.log`) : 1 161 réceptions, 76 tirs suivis, 2 543 instants marqués dont 749 en retard, tous identiques sauf 2 réceptions d'engagement que le contrôle ne sait pas rattacher à leur lanceur (à 67 et 89 m du but, hors des zones mesurées).

## Résultats (23/12/2026, PC, moteur `51dee47e`, graines 0 à 99, 18 processus ; réel : 20 matchs)

Journal : `mesures/L192-analyse-100.log`. Intervalles à 95 %, bootstrap sur les matchs.

**A. Attaquants entre 25 et 40 m : issue négative.**

| Mesure | Moteur | Réel | Écart |
|---|---|---|---|
| Libres à la réception (E1) | 29,7 % [28,5 ; 31,0] (4 118 sur 13 845) | 63,3 % [59,4 ; 66,6] (681 sur 1 076) | **- 33,6 points [- 37,0 ; - 29,6]** (seuil + 10) |
| Part de la qualité des tirs due au caractère libre (E2) | **6,2 % [3,8 ; 8,6]** (seuil 10 %) | non mesurable | — |

Même sens dans chaque strate (phase, axe ou côté, distance) et à chaque sensibilité (3 et 4,6 m, sans filtre de durée, défenseurs détectés) ; E2 à 5 s 2,1 %, à 15 s 6,8 % [4,1 ; 9,8].

Description sans vote : 16,8 % des attaquants sans ballon de la zone sont marqués, 54,9 % [53,2 ; 56,7] sont libres (55 % à la mesure de départ), 12,9 % sont libres et accessibles à une passe. 85 % se trouvent dans la largeur de la surface.

**Ajout après la première lecture, sans vote** : même mesure sans ballon côté réel : **41,4 % [39,7 ; 42,7]** de libres. Les attaquants du moteur sont donc plus souvent seuls que les vrais **sans** ballon (+ 13,5 points), et moins souvent libres quand ils **reçoivent**. Observation à confirmer : positions réelles estimées hors caméra comprises, 5 s après un coup de pied arrêté exclues à la réception mais pas ici côté moteur, hauteur du ballon et phase non égalisées, mêmes 20 matchs réels. Réceptions de la zone par match : 138,4 contre 53,8.

**B. Marqueurs en retard : issue ambiguë (échantillon réel insuffisant).** Réceptions à 25 m ou moins : libres 14,0 % (495 sur 3 540) contre 35,4 % (70 sur 198), écart - 21,4 points [- 27,1 ; - 15,4]. Le contrat demandait 300 réceptions libres et 300 non libres par source : les 20 matchs réels sont tous lus, et les graines 100 à 199 n'ajoutent rien de ce côté.
- Marqueur à 5 m ou plus : 28,6 % [27,8 ; 29,4] des 269 355 instants marqués, dont attaquant vraiment seul 71,8 %.
- Causes par instant : distance de départ 34,8 %, relais 34,5 %, allure 23,3 %, perception 4,4 %, désignation tardive 3,0 % ; par épisode : relais 39,5 %, distance de départ 34,3 %, allure 18,4 %. Aucune n'atteint 50 %.
- Parts non exclusives par instant (réserve A1 ; chacune est un maximum, la place finale de l'attaquant étant supposée connue d'avance pour l'allure et la désignation tardive) : perception 4,4 %, allure 26,5 %, relais 46,3 %, **désignation tardive 50,8 %**. Les 3,0 % ci-dessus viennent de l'ordre d'attribution (allure et relais passent avant).
- Lecture : aucune cause exclusive ne domine ; une désignation dès l'entrée toucherait au plus 50,8 % des retards. La règle du contrat portant sur les causes exclusives, l'issue n'aurait pas été positive, quel que soit l'échantillon réel.

**C. H1 de la D-68 : échec, abandonnée.** Copie jetable du moteur (une ligne, supprimée depuis), 100 matchs (`L192-h1-suivi-100.log`, `L192-h1-apparie.log`, `L192-h1-batterie.log`) :
- contrôle de pose : terme du retard 0,62 -> - 0,04 m ;
- **C2' 1,041 -> 1,004**, différence appariée - 0,041 [- 0,079 ; - 0,004], pour - 0,1 exigé ;
- hors-jeu 4,38 -> 4,35 (dans 3 à 5) ;
- batterie : **une alerte**, tirs par équipe + 5,8 % (bande 5 %) ; non rejouée, H1 n'étant pas gardée. Buts 5,34 -> 5,50 et face-à-face 18,64 -> 19,42, dans leur bande.

Le moteur du dépôt n'ayant pas changé, les témoins de la règle 4 (buts, tirs, face-à-face) sont ceux du `L191`.

**Puissance non déclarée avant la série** (réserve A2, DEC-148) : le contrat fixait un minimum de réceptions, sans effet attendu comparé à l'incertitude pour E2, E1b et C2'. Demi-largeurs obtenues : E1 ± 3,7 points, E2 ± 2,4 points, E1b ± 5,9 points, C2' ± 0,038. Pour E1b, 198 réceptions réelles pour 600 exigées : l'issue ambiguë était acquise d'avance. À la reprise de D-73 et D-74, compter les cas réels disponibles avant de fixer le critère.

## Clôture (23/12/2026)

**Décision du propriétaire** (23/12/2026, réponse citée : « Clore avec dettes (Recommandé) » ; libellé rédigé par Claude : aucune correction ni nouvelle série, rien ne change à l'écran, trois dettes relues à la porte 2 : attaquants seuls sans ballon, marqueurs en retard, défenseurs devant le ballon D-68) : DEC-242. Aucun ticket créé (DEC-108).
- **D-73** : marqueurs en retard à 25 m ou moins ; **D-74** : attaquants seuls sans ballon entre 25 et 40 m ; **D-68** reste ouverte, relue à la porte 2, sans hypothèse suivante.

**Ce qui change à l'écran** : rien (mesure seule). Une observation (attaquants plus souvent seuls sans ballon que dans les vrais matchs) va dans le sens du constat du propriétaire, à confirmer ; leur liberté à la réception n'explique qu'une faible part du danger.

**Fichiers** : `scripts/diagnostic_attaquants_libres.py`, `tests/test_diagnostic_attaquants_libres.py` (5 tests), `mesures/l192_verif_main.py`, documentation. Aucun fichier de `v2engine/`.

**Suite complète** (PC, en parallèle) : 4 619 passés, 5 ignorés (`mesures/L192-suite.txt` ; 4 614 + 5 nouveaux tests), après correction de la ligne `L148b` du registre des estimations, illisible pour `test_analyse_estimations` depuis `51dee47e`.

**Temps** : estimé 3 h 30 (révisé ; 2 h 40 au ticket) ; réel environ 1 h 20 hors travail machine ; écart - 62 % : sonde écrite en une fois, lecteurs du suivi réel et sondes du `L191` réutilisés, aucun correctif.

## Décisions de Fred

- **Niveau 2** (23/12/2026, DEC-241) : contrat de mesure, repère réel SkillCorner, essai de H1 séparé.
- **Niveau 3** (23/12/2026, DEC-242) : clôture sans correctif ni rejeu, deux dettes distinctes, D-68 à la porte 2 ; soumise au propriétaire, validée.

## Estimation

Contrat 20 min ; sonde 1 h ; lecture et rapport 40 min ; clôture allégée 40 min. **Total 2 h 40**, confiance faible. Temps machine à part : 100 matchs.

## Acceptance criteria

- [x] Contrat et seuils écrits avant la série
- [x] Mesures rapportées avec intervalles, repère réel sourcé ou « non trouvé »
- [x] Issue nommée (correctif, dette ou série étendue) : dettes D-68, D-73, D-74

## Comments

- 23/12/2026, passage 1 : expert `APPROVED_WITH_RESERVATIONS`. A1 [FOND] parts non exclusives des causes omises (désignation tardive 50,8 %) : acceptée par le propriétaire (« Accepter A1 (Recommandé) »), écrite au ticket et en D-73. A2 [FOND] puissance non déclarée avant la série : acceptée par le propriétaire (« Accepter A2 (Recommandé) »), écrite au ticket et reportée à la reprise. A3 [RÉDACTION] « confirmé » remplacé par « à confirmer ». A4 [RÉDACTION] légende des deux empreintes de la sonde.
- 23/12/2026, passage 2 : expert `APPROVED` (A1 à A4 levées) ; QC `REFUSÉ` : import d'un nom privé (`_print`) dans la sonde (ticket 19). Corrigé par une fonction d'affichage propre à la sonde ; analyse relancée, sortie identique au journal.
- 23/12/2026, passage 3 : expert `APPROVED`, QC `VALIDÉ`, clôture VALIDÉ. Suite relancée sur la version livrée : 4 619 passés, 5 ignorés, après un passage à 1 échec passager hors du ticket (test V1 de durée des clips, match tiré sans graine, déjà vu au `L140c`), inscrit dans `docs/known_issues.md` (n° 50, A5 facultative).
