# L173: Couvreur du presseur dans la moitié adverse (lot conditionnel)

**Status:** à faire, **activé** par la porte 1 (`L142`, 19/12/2026, DEC-154 : D-36 option B, rôle couvreur pendant le pressing d'équipe seulement ; décision du propriétaire « B : rôle pendant le pressing (Recommandé) ») ; phase 2, avant la porte 2 (`L54`) ; critères à déclarer en plus avant sa série : ballons libres disputés et course au-dessus de 19,8 km/h des DC et des MDC contre le candidat de la porte 1 (`L142-cand-banc-100.json`, dettes n° 22 et D-41, n° 4 et 17). Ancien statut : à faire, **conditionnel** (18/12/2026) : ne démarre qu'après le verdict positif de la porte 1 (`L142`) sur D-36 et le résultat de `L172` ; phase 2 (défense), avant la porte 2 (`L54`) ; créé par l'audit de la feuille de route du 18/12/2026, lot 2, sur décision écrite du propriétaire du 18/12/2026 (« Lot conditionnel « couvreur du presseur » […] Phase 2 (Défense), 3 h 50, conditionnel ») : dérogation à DEC-108 point 1 (règle 3 du `L136`), valable pour ce seul ticket (DEC-140). Un seul ticket conditionnel actif pour ce lot porteur (DEC-108 point 2).

**Origine :** D-36 (`docs/DETTES.md`) ; `L08d` (DEC-129), option A ou B de Q1 (`.scratch/v2-realisme/mesures/L08d-diagnostic-couverture.md`, section 4) ; sonde `L172`. Lot porteur aussi de D-34 et D-38 (D-35 est portée par `L176` depuis le 18/12/2026, DEC-149), **symptômes de D-36 : ne pas les traiter séparément ; aucune quatrième règle de sortie du pressing avant que le rôle couvreur existe** (leçon des `L08c`, `L170` et `L08d`).

**Ce que fera le joueur :** dans la moitié adverse, quand un coéquipier presse le porteur, un joueur reçoit le rôle de couvreur et se place derrière le presseur, côté but, comme le couvreur qui existe déjà dans la moitié défendue (`v2-collectif/07`) ; la couverture ne dépend plus de suiveurs lancés vers des receveurs hors d'atteinte.

**What to build :** une loi d'affectation du rôle de couverture du presseur dans la moitié adverse, branchée sur les attributs : un rôle, comme le couvreur existant, pas un seuil ni une règle binaire. Référence : D-36.
- Par défaut, la loi du couvreur existant (`v2engine/defense.py:681-700`) : choix au temps d'arrivée (Pace, Acceleration), titulaire gardé selon Anticipation (`_keep`, `L117`), justesse de la place selon Positioning (`bloc.placement_error`).
- Teamwork n'est lu qu'après vérification de `docs/CARTE_ATTRIBUTS_V2.md` (règle anti double comptage) et avis de Fred : Teamwork règle déjà l'engagement des suiveurs du pressing d'équipe (`_FOLLOWS`) ; le lire aussi pour le couvreur ferait deux chemins sur la même course (DEC-067).
- Étendue (partout, ou pendant le pressing d'équipe seulement : options A et B de Q1) : tranchée à `L142` ; l'option B se justifie par le métier, jamais par une exception de rustine.
- Change une constante du 30/10/2026 (condition « moitié propre ») : décision du propriétaire, à citer.

**Critères (à chiffrer au lancement, avant le code) :** couverture du presseur en moitié adverse vers le niveau de la moitié propre (base : 0,32 à 0,45 contre environ 0,78) ; défense préventive (`09g`) et hauteur du bloc dans ± 5 % ; puis patch du `L08d` (`L08d-code-retire.patch`) rejoué contre cette base : s'il dégrade encore la couverture au-delà de ± 5 %, la cause n'est pas le couvreur absent et D-34, D-35 se closent en dette ; s'il tient, D-35 et la règle du `L08d` se reprennent ; D-38 relue avec la sonde du `L44` partie `11m`. Témoins obligatoires (règle 4 du `L136`) : buts, tirs, face-à-face, jamais une cible.

**Classification :** systémique (cause : rôle manquant, effets sur la couverture, la compacité, les sorties du pressing et les contacts). Attend la porte 2. **Critère d'arrêt :** couverture en moitié adverse dans la cible sans sortie de bande des gardes ; sinon retour au propriétaire.

**Retrait :** si `L142` tranche D-36 « dette acceptée » ou « requalifiée » sans ce rôle, ce lot est retiré (ligne retirée du tableau, D-36 close avec sa justification, D-34, D-35 et D-38 statuées dans le même mouvement) ; aucune ligne orpheline ne reste.

**Blocked by :** `L142`, `L172`. **Bloque :** porte 2 (`L54`) ; lot conditionnel `L175` en option (b) de la question pressing (loi d'engagement mesurée avec le couvreur en place, réserve A3, DEC-149) ; lot conditionnel `L176` (sortie du pressing par condition, avec couvreur : son prérequis est le critère de ce lot, DEC-149) ; lot conditionnel `L174`, par la porte 2.

## Estimation

3 h 50 de travail effectif (décision du propriétaire du 18/12/2026) : analyse 40 min, code 1 h 20, tests 40 min, série et lecture 40 min, intégration et clôture 30 min. Confiance : faible (étendue tranchée à `L142`). Machine à part : séries avant/après de 100 matchs (environ 25 min, PC, 18 processus), patch du `L08d` rejoué (environ 12 min).

## Comments

- 18/12/2026, Claude : créé par l'audit de la feuille de route, lot 2 (DEC-140).
- 18/12/2026, Claude : audit, lot 5, chaîne Pressing (DEC-149) : D-35 passe à `L176`, qui attend ce lot ; la reprise de la sortie par condition se fait dans `L176`, pas ici (pas de quatrième règle) ; en option (b), ce lot passe avant `L175` (ordre couvreur → base → sortie → style, réponse du propriétaire à la réserve A3) ; ce qu'il lit (Teamwork compris, DEC-067) se tranche à son lancement, avec Fred, contre la carte des attributs (réserve A4).
- 19/12/2026, Claude (porte 1, DEC-154) : activé, option B (pendant le pressing d'équipe) ; reçoit D-12 avec D-36 ; D-34, D-35, D-38 suivent D-36 sans quatrième règle de sortie du pressing ; lignes de dette ajoutées aux critères (ballons libres, DC et MDC au-dessus de 19,8 km/h, contre `L142-cand-banc-100`).
