# L138e: Départs et arrêts de sprint en boucle dans le replacement sans ballon (diagnostic, réserve A1 du L138c)

**Status:** livré (15/12/2026), validé expert + QC

**Origine :** réserve A1 de l'expert au `L138c` (14/12/2026), acceptée par le propriétaire le 14/12/2026 : « Oui, A1 en phase 0 ». La sonde M1 du `L138c` (PC, graines 0 à 99, `.scratch/v2-realisme/mesures/L138c-m1-100.log`) compte 235 535 départs au sprint en replacement sans ballon, soit environ 118 par joueur de champ et par match ; 27,6 % des pas de replacement sans ballon jugés urgents ; quand la menace est déjà dans la zone de danger, départ médian à 4,0 m de la place (40 % à 3 m ou moins) ; marge de Work Rate supérieure au délai de réaction dans 58,2 % des départs.

**Hypothèse (expert, non démontrée) :** menace dans la zone (`threat_time_s` = 0, defense.py:329), tout écart au-delà de `ARRIVAL_M` (1 m) donne un temps de retour positif (bloc.py:379-381) et, si la marge dépasse le délai de réaction, un sprint ; `read.sprinting` retombe à 1 m de la place (defense.py:355-358) et se rejuge au pas suivant (defense.py:374) : sprint, arrêt, sprint. À l'écran : des défenseurs qui hachent leur course près de leur place quand le ballon est dans le dernier tiers.

**What to build :** sonde hors moteur qui compte, par épisode sans ballon et par joueur, les bascules de `read.sprinting` (départ, arrêt), leur durée et l'écart à la place à chaque bascule, avec la position de la menace (dans la zone ou non) ; critère d'arrêt posé avant la série (graines 0 à 99, PC) ; conclusion : cause confirmée ou non, et, si confirmée, proposition de correctif au propriétaire (avis de Fred d'abord).

**Interdit avant ce diagnostic :** hystérésis, marge ou seuil sans attribut ni repère (refus automatique n° 1 de l'expert).

**Classification :** diagnostic (mesure seule) ; le correctif éventuel sera classé à son contrat. **Critère d'arrêt :** à poser au contrat, avant la série.

**Blocked by :** `L138c`. **Bloque :** `L141`.

## Estimation

Contrat 20 min ; sonde 40 ; lecture et rapport 40 ; clôture allégée 40. **Total 2 h 20**, confiance moyenne. Temps machine, hors total : série de la sonde (environ 17 min).

## Comments
- 14/12/2026, création (session du `L138c`) après acceptation de la réserve A1 par le propriétaire.

## Lancement (15/12/2026)

Sous la délégation du propriétaire du 14/12/2026 (« Enchaine les tickets assainissement de manière automatique sans me consulter. Je valide automatiquement tous les avis d'expert donc continue sans me solliciter jusqu'à ce que je te dises stop »). Branche `claude/v2-realisme-L138e`, depuis `main` `9353cc5` (moteur du `L133` ; les retraits des `L140a` à `L140c`, sur leurs branches, ne touchent pas la décision de sprint du replacement, `defense.retreat_urgent` avec `proportional`). Estimation inchangée : 2 h 20, confiance moyenne.

**Ce que fait le ticket, sans code moteur :** compter, pour chaque défenseur qui se replace sans ballon, ses départs au sprint (décision « je dois sprinter pour revenir à temps ») et ses arrêts, et voir s'il enchaîne sprint, arrêt près de sa place, sprint, quand le ballon est déjà dans le dernier tiers.

**Lecture du code** (`defense.retreat_urgent`, defense.py:337-375 ; appel du replacement, cerveau.py:579) : un joueur parti au sprint le reste tant qu'il est devant le ballon et à plus de `ARRIVAL_M` (1 m) de sa place ; sinon il « juge de nouveau » **au même pas** : son temps de retour (`return_time_s`, nul à 1 m ou moins) est comparé au temps de la menace (délai de réaction seul si la menace est dans la zone) moins la marge de Work Rate. Si la marge dépasse le délai de réaction, `0 > négatif` : il repart au sprint au même pas, sans arrêt visible du drapeau. L'allure exécutée est `replacement_intensity(urgent) × return_share` (cerveau.py:582), soit min(1, écart / 1 m) : près de sa place, le « sprint » est de toute façon ralenti. L'hypothèse de l'expert (sprint, arrêt à 1 m, sprint) doit donc être distinguée de deux autres lectures : (b) drapeau qui reste levé à la place (rejugé et reparti au même pas), allure réglée par l'écart ; (c) départs après un arrêt « derrière le ballon » (le joueur repasse derrière le ballon, juge de nouveau, puis la place glisse).

**Sonde** (`mesures/L138e-sonde-bascules.py`, hors dépôt moteur, enveloppes qui rendent le résultat tel quel, comme la M1 du `L138c`) : à chaque appel de `retreat_urgent` en replacement, état du drapeau avant et après, raison du relâchement (à sa place, derrière le ballon), rejugé et reparti au même pas, départs (avec l'écart à la place, menace dans la zone, marge > réaction, temps depuis le dernier arrêt du même joueur dans le même épisode), arrêts (raison, durée du sprint), vitesse réelle du joueur aux bascules. Graines 0 à 99, PC.

**Critères déclarés avant la série :**
- **C1 (hypothèse de l'expert, décisif)** : parmi les départs au sprint du replacement avec la menace dans la zone, part des **relances**, c'est-à-dire des départs à moins de 2 s d'un arrêt du même joueur dans le même épisode. Confirmée si ≥ 50 % ; infirmée sinon.
- **C2 (descriptif, lecture b)** : part des relâchements du drapeau suivis d'un nouveau sprint au même pas (« rejugé et reparti »), par raison (à sa place, derrière le ballon), menace dans la zone ou non.
- **C3 (descriptif, lecture c)** : répartition des arrêts par raison ; durée médiane des sprints ; écart médian au départ des relances.
- Témoins : aucun (mesure seule, moteur inchangé : empreintes identiques avec et sans sonde sur le match 0, vérifiées avant la série).

**Critère d'arrêt :** si C1 est confirmé, le ticket propose un correctif à la cause (avis de Fred d'abord), sans le coder ; si C1 est infirmé, le ticket nomme la lecture que les chiffres soutiennent (b ou c, ou aucune) et propose la suite (ticket de correctif, ou dette au tableau), sans code moteur. Aucune constante nouvelle.

**Classification :** diagnostic (mesure seule) ; clôture allégée.

## Mesure (15/12/2026, PC, graines 0 à 99, `main` `9353cc5`)

Sonde `mesures/L138e-sonde-bascules.py`, relevé `mesures/L138e-bascules-100.log` (26,7 min, 15 processus). Neutralité : empreintes identiques avec et sans sonde (match 0, 10 min). Cohérence : 235 535 départs au sprint, comme la M1 du `L138c`.

| Mesure | Valeur |
|---|---|
| **C1** : relances (départ < 2 s après un arrêt, même joueur, même épisode) parmi les départs, menace dans la zone | **22 086 / 70 495 (31,3 %)** : sous 50 %, **hypothèse infirmée** |
| C1 bis : idem hors zone | 32 977 / 165 040 (20,0 %) |
| Départs sans arrêt antérieur dans l'épisode | 53,9 % |
| Écart médian au départ : relances / autres départs | 3,5 m / 8,5 m |
| Relances : temps médian depuis l'arrêt ; vitesse au départ ; marge de Work Rate > réaction | 0,6 s ; 2,0 m/s ; 43 % |
| **C2** : drapeau relâché puis relevé au même pas : à sa place (zone / hors zone) | 94,6 % / 65,2 % |
| C2 : derrière le ballon (zone / hors zone) | 99,2 % / 91,6 % (2,25 millions de relâchements rejugés et repartis, contre 144 531 vrais arrêts) |
| **C3** : vrais arrêts : derrière le ballon / à sa place ; sprint médian avant l'arrêt | 69,6 % (1,0 s) / 30,4 % (2,6 s) |

**Lecture.** L'enchaînement sprint, arrêt à 1 m de sa place, sprint n'est pas le cas général (C1 infirmé). La lecture (b) est soutenue : le drapeau relâché est presque toujours relevé au même pas, sans effet visible. Les relances restantes sont minoritaires et courtes : le joueur repart 0,6 s après l'arrêt, sans s'être arrêté (2 m/s), à 3,5 m de sa place, où `return_share` ne freine rien (il n'agit qu'en deçà de 1 m). Les vrais arrêts viennent surtout du relâchement « revenu derrière le ballon » de `retreat_urgent` (defense.py:355-358) : une limite géométrique sans attribut, de la même famille que R10 (retirée au `L140c`, sur sa branche).

## Décision de Fred (niveau 1, 15/12/2026)

« C1 infirmé (31,3 % < 50 %) ; lecture (b) soutenue : le drapeau relâché est relevé au même pas dans 94,6 % (à sa place) à 99,2 % (derrière le ballon) des cas dans la zone, sans effet visible. Les relances restantes (écart médian 3,5 m, 0,6 s après l'arrêt, 2 m/s au départ) ne sont pas réduites par `return_share`, qui n'agit qu'en deçà de 1 m. Suite : aucun correctif ; le relâchement « revenu derrière le ballon » de `retreat_urgent` (defense.py:356-358), limite géométrique de la même famille que R10, est inscrit comme contexte du `L150` (phase 2), à diagnostiquer. Décision de Fred, niveau 1. »

`L150` existe : créé au `L140c` (15/12/2026, branche `claude/v2-realisme-L140c`, `5722e43`), pas encore sur `main` ; le contexte y sera reporté à l'assemblage de la porte 0 (`L141`), où les branches de la phase 0 se rejoignent. DEC-044.

**Classification :** diagnostic (mesure seule, aucun fichier de `v2engine/` modifié). **Critère d'arrêt** appliqué : C1 infirmé, lecture nommée (b), suite proposée (contexte du `L150`), aucun code moteur, aucune constante.

**Suite complète** (PC, 15 processus, 15/12/2026, branche sans code moteur modifié) : **4 469 passés, 5 ignorés** (`mesures/L138e-suite.txt`).

**Clôture allégée** (15/12/2026) : expert APPROVED (A1 facultatif : C2 compté par pas, à exprimer aussi par épisode au `L150` ; A2 facultatif : drapeau levé à moins de 1 m de la place, allure de sprint × `return_share` au lieu de l'allure calme, à noter au `L150`) ; QC VALIDÉ ; décision de clôture VALIDÉ. **À reporter au `L150` à l'assemblage de la porte 0 (`L141`)** : relances résiduelles d'environ 27 par joueur de champ et par match (11 avec la menace dans la zone), 0,6 s après l'arrêt, 3,5 m de la place ; 70 % des vrais arrêts « revenu derrière le ballon » (defense.py:355-358) ; A1 et A2 de l'expert.

**Durée** : estimée 2 h 20, réelle environ 1 h 50 (− 21 %). Temps machine à part : sonde 27 min, suite 6 min.
