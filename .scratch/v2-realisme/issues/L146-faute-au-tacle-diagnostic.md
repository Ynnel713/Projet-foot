# L146: Une faute sur deux au tacle (diagnostic, Q2 du L139b)

**Status:** livré (15/12/2026), validé expert + QC

**Origine :** Q2 du `L139b`, décision du propriétaire du 14/12/2026 : « GO pour Q2 ». Série « après » du `L133` (PC, graines 0 à 99) : 43 tacles tentés par match, environ 20 fautes issues des tacles, 44 % des tacles debout en faute (39 % de face, 50 % de côté, 68 % par derrière), 69 % des tacles glissés ; 19 % des tacles gagnent le ballon. Deux couches empilées : la base de faute `_FOUL_BASELINE` 0,30 (ticket 30, calée sur « une dizaine de fautes par match ») multipliée par les facteurs d'angle et de vitesse du `11d`, sans recalage. Et la faute est tirée indépendamment de la réussite puis annule le gain (`duel.py:365-369`) : un tacle propre et réussi est sifflé aussi souvent qu'un tacle raté. À l'écran : un défenseur sur deux qui tacle est sifflé.

**Avis de Fred (niveau 3) :** le total (23,7 fautes par match) est dans la fourchette réelle : défaut de comportement, pas de volume. Lier la faute à l'échec ferait entrer Tackling dans la faute, ce que le ticket 30 exclut : décision antérieure, au propriétaire, après le diagnostic. Baisser la base : calibration de volume, renvoi au `L80` (Q5).

**What to build :** sonde hors moteur, sans tirage : part de faute par vitesse de rapprochement et par angle, contribution de chaque facteur du `11d` ; part de faute parmi les tacles réussis et parmi les tacles ratés ; glissés à part. Conclusion et proposition au propriétaire, avis de Fred d'abord.

**Interdit avant ce diagnostic :** recalage de `_FOUL_BASELINE` ou des facteurs, cible de nombre de fautes (règle d'or).

**Classification :** diagnostic (mesure seule) ; le correctif éventuel sera classé à son contrat. **Critère d'arrêt :** à poser au contrat, avant la série.

**Blocked by :** `L139b`. **Bloque :** `L141`.

## Estimation

Contrat 20 min ; sonde 40 ; lecture et rapport 30 ; clôture allégée 40. **Total 2 h 10**, confiance moyenne. Temps machine, hors total : série de la sonde (environ 18 min).

## Comments
- 14/12/2026, création (session du `L139b`) sur décision du propriétaire : « GO pour Q2 ».

## Lancement (15/12/2026)

Sous la délégation du propriétaire du 14/12/2026 (« Enchaine les tickets assainissement de manière automatique sans me consulter. Je valide automatiquement tous les avis d'expert donc continue sans me solliciter jusqu'à ce que je te dises stop »). Branche `claude/v2-realisme-L146`, depuis `main` `9353cc5`. Estimation inchangée : 2 h 10, confiance moyenne.

**Ce que fait le ticket, sans code moteur :** regarder, pour chaque tacle tenté, d'où vient sa chance d'être sifflé (la base liée à l'Aggression, l'angle, la vitesse d'arrivée, le glissé) et vérifier qu'un tacle qui prend proprement le ballon est sifflé aussi souvent qu'un tacle raté.

**Lecture du code** (`duel.resolve_tackle`, duel.py:359-370 ; `tackle_probabilities`, 344-356 ; `tackle_approach_factors`, 298-310) : faute = min(0,90 ; base(Aggression) × facteur d'angle (1,0 de face, 1,3 de côté, 2,0 par derrière) × facteur de vitesse (+ 10 % par m/s au-delà de 2 m/s, au plus × 1,5) × 1,5 si glissé). Deux tirages indépendants sur le flux `DUEL` : réussite puis faute ; la faute annule le gain.

**Sonde** (`mesures/L146-sonde-faute.py`, enveloppe de `match.resolve_tackle` qui rend le résultat tel quel ; les deux tirages du flux `DUEL` sont lus au passage, sans en ajouter ni en changer ; empreintes vérifiées identiques sans sonde) : par tacle, glissé ou non, angle, vitesse de rapprochement, Aggression, base de faute, facteurs, plafond atteint, chance de réussite, tirage de réussite (gagné ou raté avant la faute), faute.

**Critères déclarés avant la série (graines 0 à 99, PC) :**
- **F1 (vérification)** : tacles tentés et fautes par match identiques à la sonde du `L145` (43,14 et 20,08, même moteur).
- **F2 (décisif, faute indépendante de la réussite)** : part de faute parmi les tacles dont le tirage de réussite gagne, contre parmi ceux qui ratent, IC à 95 % par rééchantillonnage des matchs. **Confirmé** si les IC se recouvrent (un tacle qui prend proprement le ballon est sifflé aussi souvent qu'un raté).
- **F3 (décisif, couches empilées)** : part de la chance de faute moyenne due aux facteurs du `11d` et du glissé, (faute moyenne − base moyenne) / faute moyenne ; et fautes attendues par match avec la base seule, la base et l'angle, la base et la vitesse, la base et le glissé. **Empilement confirmé** si les facteurs portent au moins un tiers de la chance de faute moyenne (la base du ticket 30 était calée seule sur « 30 % des tacles »).
- Descriptif : part de faute par angle (face, côté, derrière), par tranche de vitesse, debout ou glissé ; part des tacles au plafond de 0,90.

**Critère d'arrêt :** proposition au propriétaire (avis de Fred d'abord), sans code, sans recalage ni cible de nombre de fautes (règle d'or, Q5 au `L80`).

**Classification :** diagnostic (mesure seule) ; clôture allégée.

## Mesure (15/12/2026, PC, graines 0 à 99, `main` `9353cc5`)

Sonde `mesures/L146-sonde-faute.py`, relevé `mesures/L146-faute-100.log` (23,8 min, 15 processus). Neutralité : empreintes identiques avec et sans sonde (match 0, 10 min).

| Mesure | Valeur |
|---|---|
| **F1** : tacles tentés et fautes par match (L145 : 43,14 et 20,08) | 43,14 et 20,08 (identiques) ; 46,5 % des tacles en faute |
| **F2** : faute parmi les tirages de réussite gagnants / ratés | 50,5 % [48,4 ; 52,7] / 44,0 % [42,2 ; 45,8] : IC disjoints, **sens inverse** de l'hypothèse ; **non confirmé** au critère déclaré |
| F2 : tirages gagnants annulés par la faute | 8,55 par match sur 16,92 |
| **F3** : chance de faute moyenne / base moyenne (Aggression) | 0,472 / 0,360 : facteurs du `11d` et du glissé 23,8 % (seuil 1/3) : **empilement non confirmé** |
| F3 : fautes attendues par match : base seule ; base et angle ; base et vitesse ; base et glissé ; moteur | 15,52 ; 19,42 ; 15,76 ; 16,15 ; 20,36 (160 tacles sur 4 314 au plafond de 0,90) |
| Descriptif : debout (face, côté, derrière) ; glissé ; vitesse > 4 m/s | 44,5 % (38,1, 47,0, 68,4 %) ; 69,4 % ; 55,6 % |

**Vérification de composition** (demandée par Fred, niveau 1, sur le relevé existant, `mesures/L146-composition.log`) : la chance de faute calculée coïncide avec la part observée dans chaque groupe (gagnants 0,499 calculée contre 0,505 observée, base 0,389 ; ratés 0,454 contre 0,440, base 0,341) ; à base égale (tiers d'Aggression), gagnants et ratés sont sifflés autant (tiers inférieur 23,5 % contre 24,2 % ; médian 50,2 contre 44,7 ; supérieur 61,9 contre 63,1). L'écart de F2 vient donc de la composition (les tacleurs qui réussissent sont aussi plus agressifs) : la faute est bien tirée sans lien avec l'issue du duel (duel.py:365-369).

## Avis de Fred (niveau 3, 15/12/2026)

« Conclusion (15/12/2026, avis de Fred, niveau 3) :
- F1 conforme.
- F3 : empilement non confirmé (23,8 % < 1/3). La surcharge vient de la base elle-même : 15,5 fautes par match avec la base seule, contre une dizaine au ticket 30, sous l'effet conjoint de 43 tentatives au lieu de ~35 et d'une base moyenne de 0,36 (tacleurs plus agressifs, à diagnostiquer). L'angle porte l'essentiel du reste (~3,9 fautes par match).
- F2 non confirmé au critère déclaré (IC disjoints, 50,5 % contre 44,0 %, sens inverse). Le code établit que la faute est tirée indépendamment de l'issue (duel.py:365-369). L'écart est attribué à la composition, vérifié sur le relevé par la chance de faute moyenne de chaque groupe (résultat : calculée et observée coïncident dans chaque groupe ; à base égale, gagnants et ratés sont sifflés autant).
- Défaut de comportement retenu : un tacle qui prend le ballon est sifflé au moins aussi souvent qu'un tacle raté (8,55 gains annulés par match).
- Proposition au propriétaire : correctif en phase 2 (porte `L54`), classé local, faute liée à l'issue du tacle à chance moyenne de faute constante (garde ± 5 % sur 20,1 fautes de tacle par match). Base et nombre de tentatives renvoyés au `L80`.
- Aucun recalage, aucune cible de nombre de fautes. »

Observation pour le `L80` (sans action) : les tacles font environ 20 des 23,7 fautes par match (85 %).

**Question au propriétaire, en attente (Q-L146)** — niveau 3 (ticket hors périmètre, constante nouvelle, contradiction avec la décision du ticket 30 du 04/11/2026, double comptage possible selon R1) : la délégation du 14/12/2026 ne la couvre pas ; elle est posée au rapport de fin de série.
- À l'écran aujourd'hui : un tacle qui prend proprement le ballon est sifflé à peu près une fois sur deux, aussi souvent qu'un tacle qui fauche le joueur.
- (a) Avis de Fred : un ticket en phase 2 (défense) : un tacle qui touche le ballon en premier sera rarement sifflé, un tacle raté plus souvent, avec le même nombre total de fautes ; un bon tacleur commettra un peu moins de fautes qu'un mauvais à agressivité égale (ce que la règle du 04/11/2026, faute liée à la seule agressivité, excluait) ; un réglage nouveau (écart de risque entre tacle gagnant et raté) sera proposé chiffré dans le ticket.
- (b) Ne rien changer avant le `L80` : les tacles parfaits restent sifflés jusqu'à la calibration.
- (c) Baisser seulement la base : moins de fautes partout, défaut intact, et réglage de volume interdit avant le `L80`.
- Si Fred se trompe (tacles gagnants réellement souvent fautifs, la jambe qui suit après le ballon sur un glissé) : défenseurs trop propres, un peu moins de coups francs près de la surface et de penalties ; la garde de ± 5 % et la porte `L54` le détecteraient ; le correctif tient dans une seule fonction.

Numéro réservé pour le correctif : `L152` (« Faute au tacle liée à l'issue du duel »), phase 2, créé seulement après la réponse du propriétaire. DEC-046 (proposée).

**Classification :** diagnostic (mesure seule, aucun fichier de `v2engine/` modifié). **Critère d'arrêt** appliqué : proposition au propriétaire (avis de Fred d'abord), sans code, sans recalage ni cible de nombre de fautes.

**Suite complète** (PC, 15 processus, 15/12/2026, aucun code moteur modifié) : **4 469 passés, 5 ignorés** (`mesures/L146-suite.txt`).

## Clôture (15/12/2026)

- 15/12/2026, passage 1 : expert APPROVED (A1 facultatif : calcul de composition non versionné, consigné ici : chance de faute calculée et part observée par groupe gagnant / raté, par glissé et par tiers de base, sur `L146-faute-100.json` ; A2 facultatif : base moyenne 0,36 contre 0,30 au ticket 30, effet de sélection probable, à reprendre au `L80`) ; QC VALIDÉ ; clôture VALIDÉ.
- Durée : estimée 2 h 10, réelle environ 1 h 50 (écart sous 30 %).

## Décision du propriétaire (15/12/2026)

Réponse du propriétaire du 15/12/2026 à la question Q-L146 : « Q-L146, faute au tacle […] Que faire ? » : « (a) Lier faute et issue (Recommandé) ». Option (a) retenue : correctif en phase 2 (défense), la faute liée à l'issue du tacle, à nombre total de fautes de tacle constant ; le Tackling agira donc indirectement sur la faute (la règle du ticket 30 du 04/11/2026, faute liée à la seule Aggression, est levée pour ce correctif) ; l'écart de risque entre tacle gagnant et tacle raté sera proposé chiffré au propriétaire dans le ticket. DEC-046 validée. Correctif créé : [`L152`](L152-faute-au-tacle-liee-a-l-issue-du-duel.md), phase 2, ajouté à la fin, avant la porte `L54` (règle 2).
