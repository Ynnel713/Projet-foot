# L138c: « Tenir sa place » sans ballon : étiquette de « se replacer », pas de sprint propre (Q3 du L138a)

**Status:** livré (14/12/2026), validé expert + QC ; phase 0, après le `L138a`, avant le `L141` (règle 2). Requalifié le 14/12/2026 en correction de déclaration (option C, DEC-040) : aucun code moteur.

**Origine :** `L138a` (13/12/2026). Sans ballon, le joueur qui tient sa place (étiquette `holds_place`, cerveau.py:572-585) passe par la course contre la menace (`defense.retreat_urgent` : Anticipation, Decisions, Work Rate, Pace) comme celui qui se replace : il peut « décider de sprinter » alors qu'il est déjà à sa place. Réponse du propriétaire du 13/12/2026 (Q3) : « Non pour tenir sa place sans ballon. Anticipation = timing de sprint, Work Rate = vitesse ; pas de sprint décidé pour “tenir”. »

## Contrat (14/12/2026)

- **Classification :** sans objet pour le moteur (aucun fichier de `v2engine/` dans le diff) ; ticket de déclaration et de mesure, clôture allégée.
- **Critère d'arrêt :** test « attribut 99 contre 11 » courant (graines 0 à 3) et contrôle complet (`-m integration`, graines 0 à 31) verts après le seul retrait de l'acceptation `_L138C` et la déclaration ; sinon retour au propriétaire. Fixé avant la série M1 (Fred) : hypothèse confirmée si au moins 50 % des départs au sprint du replacement ont lieu avec `threat_s` ≤ délai de réaction ; sinon option C.

## Diagnostic

- **Conflit avec DEC-001 :** « tenir sa place » est une étiquette, choisie selon l'écart à la place sous la tolérance de Teamwork (`bloc.holds_place`, 99 → 2 m, 11 → 9 m), posée sur la même loi de retour que « se replacer » (`L119`, `L128`). Couper l'urgence quand `holds_place` (« What to build » d'origine) ferait décider par Teamwork du droit de sprinter, avec un saut au seuil : retour de Teamwork dans l'allure, retiré au `L128` (DEC-001).
- **Fred (niveau 3, 14/12/2026) :** option A (à la lettre) rejetée ; B (distance fixe) nulle à 1 m, rustine au-delà ; D (place qui s'éloigne) couche sans cause mesurée ; hypothèse de cause : menace déjà dans la zone de danger (`threat_time_s` = 0, defense.py:329), il ne reste que le délai de réaction, la marge de Work Rate (0 à 1 s, defense.py:188) le dépasse, sprint dès 1 m d'écart. Diagnostic M1 demandé.
- **M1 (PC, graines 0 à 99, 16 min 36 ; sonde `.scratch/v2-realisme/mesures/L138c-sonde-m1.py`, moteur inchangé ; `L138c-m1-100.json`, `.log`) :** départs au sprint du replacement avec `threat_s` ≤ délai de réaction : **30,3 %** (71 451 / 235 535), sous le seuil de 50 % ; **hypothèse non confirmée**. Compléments : départs étiquetés « tenir » 28,7 % (54 % d'entre eux avec la menace dans la zone, chiffre conditionné par l'étiquette, donc par Teamwork, non retenu) ; écart à la place au départ, médiane 6,9 m (4,0 m menace dans la zone, 40 % de ces départs à 3 m ou moins) ; 27,6 % des pas de replacement sans ballon jugés urgents ; environ 118 départs au sprint par joueur et par match. Repli, pour comparaison : 17,4 %.
- **Décision du propriétaire (14/12/2026) :** « Oui, lance M1 », puis « Oui, option C » (DEC-040).

## Livré

- `docs/CARTE_ATTRIBUTS_V2.md`, table « Paires déclarées » : `tenir sa place` ajouté aux lignes Anticipation + Work Rate et Decisions + Work Rate (`think.allure`, même fonction que `se replacer`), décision datée.
- `tests/test_attribut_99_contre_11.py` : acceptation provisoire `_L138C` retirée.
- `docs/DECISION_LOG.md` : DEC-040 (DEC-038 et DEC-039 prises par la branche du `L138b`).
- Aucun code moteur ; registre des couches inchangé (aucun comportement changé).

## Tests (PC, 14/12/2026)

- Contrôle complet `tests/test_attribut_99_contre_11.py -m integration` (graines 0 à 31) : 2 passés, 18 min 55 (`.scratch/v2-realisme/mesures/L138c-integration.txt`).
- Suite complète, en parallèle : **4 469 passés, 5 ignorés** (tests NLG), 6 min 26 (`L138c-suite.txt`) ; égal à `main` après le `L138d`.
- Déterminisme : moteur inchangé, aucune empreinte touchée. Rien à vérifier à l'écran.

## Points ouverts (hors de ce ticket)

- Sprint pour 2 à 4 m quand la menace est déjà dans la zone : reste à l'écran.
- Fréquence des départs au sprint en replacement (environ 118 par joueur et par match) : signe possible de démarrages et arrêts en boucle de `read.sprinting` ; comportement à diagnostiquer, pas un volume. Rangé au `L138e` (réserve A1 de l'expert, phase 0, avant le `L141`).

## Estimation

Initiale (13/12/2026) : contrat 30 min ; code et tests 40 ; séries et lecture 50 ; carte et registre 20 ; clôture complète (code moteur) 80. Total 3 h 40, confiance moyenne.
Révisée (14/12/2026, requalification en option C) : contrat, Fred et M1 1 h ; carte, test et registre 30 min ; clôture allégée 40 min ; tableau et rapport 20 min. **Total 2 h 30**, confiance moyenne. Temps machine, hors total : M1 17 min, contrôle complet environ 20 min, suite complète environ 6 min.
Réel : 2 h 15 (contrat, Fred et M1 1 h ; carte, test et registre 25 min ; clôture 35 min ; tableau et rapport 15 min), soit − 10 % sur la révisée, − 39 % sur l'initiale (périmètre réduit : plus de code moteur ni de série avant / après). Temps machine réel : M1 16 min 36, contrôle complet 18 min 55, suite complète 6 min 26.

## Comments
- 13/12/2026, création (session du `L134`, ticket `L138a`) après la réponse du propriétaire à Q3.
- 14/12/2026, conflit avec DEC-001 relevé avant le code ; Fred niveau 3 ; M1 non confirmée ; option C retenue par le propriétaire.
- 14/12/2026, passage 1 de clôture (allégée) : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ (réserves non bloquantes : marge > réaction dans 58,2 % des départs, hors critère ; tests non relancés par le QC). A1 [réserve] : points ouverts sans ticket rangé ; **acceptée par le propriétaire, 14/12/2026 : « Oui, A1 en phase 0 »** → ticket `L138e`, fin de phase 0, avant le `L141`. A2 [facultatif] : numéros DEC-038 et DEC-039 à vérifier à la fusion du `L138b`.
