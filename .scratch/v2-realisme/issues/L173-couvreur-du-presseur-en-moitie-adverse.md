# L173: Couvreur du presseur dans la moitié adverse (lot conditionnel)

**Status:** livré (19/12/2026), validé expert + QC ; **couvreur retiré** sur décision du propriétaire du 19/12/2026 (« Retirer le couvreur », DEC-157) ; outillage DEC-155 livré. Ancien statut : à faire, **activé** par la porte 1 (`L142`, 19/12/2026, DEC-154 : D-36 option B, rôle couvreur pendant le pressing d'équipe seulement ; décision du propriétaire « B : rôle pendant le pressing (Recommandé) ») ; phase 2, avant la porte 2 (`L54`) ; critères à déclarer en plus avant sa série : ballons libres disputés et course au-dessus de 19,8 km/h des DC et des MDC contre le candidat de la porte 1 (`L142-cand-banc-100.json`, dettes n° 22 et D-41, n° 4 et 17). Ancien statut : à faire, **conditionnel** (18/12/2026) : ne démarre qu'après le verdict positif de la porte 1 (`L142`) sur D-36 et le résultat de `L172` ; phase 2 (défense), avant la porte 2 (`L54`) ; créé par l'audit de la feuille de route du 18/12/2026, lot 2, sur décision écrite du propriétaire du 18/12/2026 (« Lot conditionnel « couvreur du presseur » […] Phase 2 (Défense), 3 h 50, conditionnel ») : dérogation à DEC-108 point 1 (règle 3 du `L136`), valable pour ce seul ticket (DEC-140). Un seul ticket conditionnel actif pour ce lot porteur (DEC-108 point 2).

**Origine :** D-36 (`docs/DETTES.md`) ; `L08d` (DEC-129), option A ou B de Q1 (`.scratch/v2-realisme/mesures/L08d-diagnostic-couverture.md`, section 4) ; sonde `L172`. Lot porteur aussi de D-34 et D-38 (D-35 est portée par `L176` depuis le 18/12/2026, DEC-149), **symptômes de D-36 : ne pas les traiter séparément ; aucune quatrième règle de sortie du pressing avant que le rôle couvreur existe** (leçon des `L08c`, `L170` et `L08d`).

**Ce que fera le joueur :** dans la moitié adverse, quand un coéquipier presse le porteur, un joueur reçoit le rôle de couvreur et se place derrière le presseur, côté but, comme le couvreur qui existe déjà dans la moitié défendue (`v2-collectif/07`) ; la couverture ne dépend plus de suiveurs lancés vers des receveurs hors d'atteinte.

**What to build :** une loi d'affectation du rôle de couverture du presseur dans la moitié adverse, branchée sur les attributs : un rôle, comme le couvreur existant, pas un seuil ni une règle binaire. Référence : D-36.
- Par défaut, la loi du couvreur existant (`v2engine/defense.py:681-700`) : choix au temps d'arrivée (Pace, Acceleration), titulaire gardé selon Anticipation (`_keep`, `L117`), justesse de la place selon Positioning (`bloc.placement_error`).
- Teamwork n'est lu qu'après vérification de `docs/CARTE_ATTRIBUTS_V2.md` (règle anti double comptage) et avis de Fred : Teamwork règle déjà l'engagement des suiveurs du pressing d'équipe (`_FOLLOWS`) ; le lire aussi pour le couvreur ferait deux chemins sur la même course (DEC-067).
- Étendue (partout, ou pendant le pressing d'équipe seulement : options A et B de Q1) : tranchée à `L142` ; l'option B se justifie par le métier, jamais par une exception de rustine.
- Change une constante du 30/10/2026 (condition « moitié propre ») : décision du propriétaire, à citer.

**Critères (à chiffrer au lancement, avant le code) :** couverture du presseur en moitié adverse vers le niveau de la moitié propre (base : 0,32 à 0,45 contre environ 0,78) ; défense préventive (`09g`) et hauteur du bloc dans ± 5 % ; puis patch du `L08d` (`L08d-code-retire.patch`) rejoué contre cette base : s'il dégrade encore la couverture au-delà de ± 5 %, la cause n'est pas le couvreur absent et D-34, D-35 se closent en dette ; s'il tient, D-35 et la règle du `L08d` se reprennent ; D-38 relue avec la sonde du `L44` partie `11m`. Témoins obligatoires (règle 4 du `L136`) : buts, tirs, face-à-face, jamais une cible.

**Corrections de méthode intégrées (décision du propriétaire du 19/12/2026, suite du `L142`, DEC-155 ; critères de verdict ci-dessus inchangés) :**
- **Base d'abord :** avant le code, mesurer la base sur laquelle le lot agit (couverture du presseur pendant le pressing d'équipe, moitié adverse, sur le moteur d'aujourd'hui) ; les cibles ci-dessus se chiffrent contre cette base.
- **Batterie de non-dégradation** (12 clés figées, `docs/agents/portes.md`, section « Batterie de non-dégradation et gardes des dettes ») : rapportée dans la série avant/après, bande max(± 5 %, ± 1,96·SE apparié) ; une sortie de bande est une alerte (rejeu sur les graines 100 à 199, puis le propriétaire), jamais un verdict de ce lot.
- **Lignes du `L163` rapportées contre la référence d'aujourd'hui, avant `L175`** : course au-dessus de 19,8 km/h des DC et des MDC, ballons libres disputés, retournements de la dernière ligne (`sonde_hauteur_ligne`, côté « après » contre `L142-cand-ligne-100.json`, contrôle des outils sur les graines 0 à 4 d'abord), demi-tours du gardien en sortie (« Rapporter les deux (Recommandé) »).
- **Gardes exécutables des dettes** n° 18, 22 / D-41 et 4-17 (MDC), dans la suite de tests par défaut, référence `L142-cand-banc-100.json` ; série périmée = échec (« (a) Échec jusqu'à nouvelle série (Recommandé) ») : la série de ce lot est enregistrée au registre avant la suite complète de clôture.
- **Étapes internes, une seule clôture :** (A) note de méthode et contrat (fait le 19/12/2026) ; (B) outillage hors moteur : batterie dans `scripts/porte.py`, registre et test des gardes, avec tests unitaires du calcul de bande (SE dominante, 5 % dominant, n incomplet) et critère d'arrêt (garde verte référence contre référence, rouge sur série modifiée DC + 10 % ; batterie référence contre elle-même : 12 écarts nuls) ; (C) code du couvreur ; (D) séries, lecture, enregistrement de la série, suite complète.

**Classification :** systémique (cause : rôle manquant, effets sur la couverture, la compacité, les sorties du pressing et les contacts). Attend la porte 2. **Critère d'arrêt :** couverture en moitié adverse dans la cible sans sortie de bande des gardes ; sinon retour au propriétaire.

**Retrait :** si `L142` tranche D-36 « dette acceptée » ou « requalifiée » sans ce rôle, ce lot est retiré (ligne retirée du tableau, D-36 close avec sa justification, D-34, D-35 et D-38 statuées dans le même mouvement) ; aucune ligne orpheline ne reste.

**Blocked by :** `L142`, `L172`. **Bloque :** porte 2 (`L54`) ; lot conditionnel `L175` en option (b) de la question pressing (loi d'engagement mesurée avec le couvreur en place, réserve A3, DEC-149) ; lot conditionnel `L176` (sortie du pressing par condition, avec couvreur : son prérequis est le critère de ce lot, DEC-149) ; lot conditionnel `L174`, par la porte 2.

## Lancement (19/12/2026, critères déclarés avant toute série)

**Étapes A et B :** A faite (DEC-155) ; B livrée : batterie de 12 clés (`scripts/porte.py batterie`), registre `docs/agents/gardes-dettes.json` et gardes `tests/test_gardes_dettes.py` (série courante : `L142-cand-banc-100`, empreinte de `v2engine/` du moteur `236986c`) ; tests unitaires de la bande (5 % dominant, SE dominante, n incomplet, séries non appariées refusées, témoins) ; critères d'arrêt de l'outillage tenus : garde verte référence contre référence, rouge sur DC + 10 %, batterie référence contre elle-même : 12 écarts nuls.

**Base (« base d'abord ») :** le moteur d'aujourd'hui est identique, fichier par fichier, au candidat de la porte 1 (`git diff 236986c HEAD -- v2engine` vide) : séries « avant » = `L142-cand-banc-100.json` (banc) et `L142-cand-ligne-100.json` (ligne), et sonde du `L173` jouée sur la révision de base (worktree), mêmes graines 0 à 99, PC, 18 processus. Base L172 (même moteur) : couverture en moitié adverse pendant le pressing 41,0 %, moitié propre 73,1 %.

**Décision de conception :** DEC-156 (Fred niveau 2, soumise avant application, restriction DEC-020 ; propriétaire, 19/12/2026 : « Valider (Recommandé) ») : même loi que dans la moitié propre, parmi tous les libres non réservés, avant les suiveurs ; Teamwork n'est pas lu ; changement de la constante du 30/10/2026 (« moitié propre ») : DEC-154, « B : rôle pendant le pressing (Recommandé) ».

**Critères (déclarés avant la série ; sonde `l173_sonde_couvreur.py`, comparaison appariée par graine) :**
- **K1** couverture du presseur, moitié adverse, pendant le pressing d'équipe : hausse significative (IC à 95 % de l'écart apparié entièrement au-dessus de 0) et moyenne après ≥ 57 % (moitié de l'écart 41,0 → 73,1 % comblée) ; couvreur attitré présent dans ≥ 50 % des échantillons couverts ; dénominateur : minutes de pressing en moitié adverse dans la bande de garde.
- **K2** défense préventive (possession installée, part) et hauteur du bloc sans ballon : dans la bande de garde max(± 5 %, ± 1,96·SE).
- **K3** batterie de 12 clés et gardes des trois dettes : rapportées ; une sortie = alerte (rejeu sur les graines 100 à 199, puis le propriétaire).
- **K4** patch du `L08d` rejoué contre cette base : règle du ticket telle qu'écrite.
- **K5** stabilité du rôle : changements de couvreur par minute de pressing en moitié adverse ≤ le même taux en moitié propre (série « après »).
- **K6** prix payé par les suiveurs : receveurs proches marqués pendant le pressing (moitié adverse) et récupérations dans le tiers adverse dans la bande ou en baisse d'au plus la bande ; PPDA qui ne baisse pas (IC de l'écart pas entièrement sous 0).
- **K7** lignes de dette (ballons libres, DC et MDC au-dessus de 19,8 km/h, contre `L142-cand-banc-100`), D-34 et D-38 lues par la sonde (presseur désigné dans l'ellipse, indiscipliné) ; lignes du `L163` : retournements de la dernière ligne (`sonde_hauteur_ligne` contre `L142-cand-ligne-100`), demi-tours du gardien en sortie.
- **Témoins** (règle 4) : buts, tirs, face-à-face ; jamais une cible.
- **Arrêt** : K1 manqué, K2, K5 ou K6 hors bande, ou alerte sur K3 : arrêt et retour au propriétaire, sans seconde version.

**Mesures ajoutées après la série 0 à 99, avant toute question au propriétaire (avis de Fred, niveau 1, 19/12/2026 ; même code, pas de seconde version ; critères déclarés avant ces séries) :** K6 hors bande (receveurs proches marqués, moitié adverse, − 8,7 %) et alerte K3 (garde MDC − 8,6 %, hors bande en baisse).
- **M1** : passes lancées pendant le pressing d'équipe, porteur en moitié adverse, vers un receveur à `FOLLOW_M` ou moins du porteur au lancement ; part réussie (prochain porteur coéquipier), appariée par graine, avant et après : dans la bande max(± 5 %, ± 1,96·SE) ou en baisse → la baisse de K6 est une étiquette (le rôle `MARQUAGE` compté), pas une brèche ; en hausse au-delà de la bande → l'adversaire exploite le receveur libre (recommandation de Fred : retirer le code).
- **M2** : rejeu sur les graines 100 à 199 (banc, contre `L142-cand-banc-g100-199`, et sonde, avant et après) : MDC et K6 confirmés ou non.
- **M3** : temps passé dans le rôle de couvreur pendant le pressing, par poste (MDC, DC, MC) et par moitié : les MDC couvreurs expliquent-ils la baisse de leur course rapide ?

## Résultats (19/12/2026, PC, 100 matchs appariés par graine, puis rejeu sur les graines 100 à 199)

Séries : base = moteur `236986c` (`L142-cand-banc-100.json`, `L142-cand-banc-g100-199.json`, `L142-cand-ligne-100.json` ; sonde `L173-sonde-avant-100.json`, `L173-sonde2-avant-100.json`, `L173-sonde2-avant-g100-199.json`, worktree de la base) ; après = moteur avec couvreur (`L173-apres-banc-100.json`, `L173-apres-banc-g100-199.json`, `L173-apres-ligne-100.json`, `L173-sonde-apres-100.json`, `L173-sonde2-apres-100.json`, `L173-sonde2-apres-g100-199.json`) ; patch du `L08d` rejoué sur le moteur avec couvreur (`L173-l08d-banc-100.json`). Comparaisons : `L173-sonde-comparaison.log`, `L173-sonde2-comparaison-100.log`, `L173-sonde2-comparaison-g100-199.log`, `L173-batterie.log`, `L173-batterie-g100-199.log`, `L173-ligne-comparaison.log`. Sonde neutre : la base reproduit le `L172` (66 697 échantillons pressés en moitié adverse pendant le pressing, couverture 41,0 %).

| Critère | Graines 0 à 99 | Graines 100 à 199 | Verdict |
|---|---|---|---|
| K1 couverture, moitié adverse, pressing | 41,0 → 62,7 % (+ 21,7 points, IC [+ 21,0 ; + 22,5]) ; attitré présent 0,3 → 86,0 % ; minutes de pressing + 3,6 % | 41,4 → 62,7 % ; attitré 85,8 % ; minutes + 4,5 % | tenu |
| K2 hauteur du bloc ; défense préventive | + 0,3 % ; − 1,0 % | + 0,3 % ; − 1,0 % | tenu |
| K3 batterie (12 clés) | 0 alerte (couverture du presseur + 16,2 %, compacité − 2,0 %, buts − 6,6 %, tirs − 3,3 %, face-à-face + 3,1 %) | 0 alerte | tenu |
| K3 gardes des dettes | ballons libres − 4,6 %, DC − 2,5 %, **MDC − 8,6 % (hors bande, en baisse)** | − 4,5 %, − 2,4 %, MDC − 3,2 % (dans la bande) ; MDC sur 200 graines − 5,9 % ± 2,4 % | alerte non confirmée au rejeu |
| K4 patch du `L08d` rejoué | couverture du presseur − 0,9 % (dans ± 5 %) ; compacité + 6,1 %, tirs par équipe − 8,6 % (information) | — | le patch « tient » |
| K5 changements de couvreur par minute de pressing | moitié adverse 4,20 ≤ moitié propre 5,08 | 4,14 ≤ 5,05 | tenu |
| K6 receveurs proches marqués, moitié adverse, pressing | **76,2 → 69,6 % (− 8,7 %, bande 5 %)** | **76,4 → 69,3 % (− 9,2 %)** | **hors bande** |
| K6 PPDA ; récupérations dans le tiers adverse | + 1,9 % (IC [− 1,0 ; + 4,8 %]) ; + 3,9 % | − 0,9 % ; + 4,1 % | tenu |
| M1 réussite des passes vers un receveur proche, moitié adverse, pressing | 89,6 → 90,6 % (+ 1,1 %) | 90,3 → 90,4 % (+ 0,1 %) | dans la bande |
| M3 temps dans le rôle de couvreur, moitié adverse, pressing (s par match) | MC 328, MDC 184, DC 27 | — | information |
| K7 D-38 et indiscipline (part des couvreurs) | presseur désigné dans l'ellipse 17,9 → 10,7 % ; indiscipliné 5,7 → 2,1 % ; retournements de la dernière ligne + 0,9 %, sauts − 1,8 % ; demi-tours du gardien en sortie 0,58 → 0,38 par match | — | information |
| Témoins (règle 4) | buts − 6,6 %, tirs par équipe − 3,3 %, face-à-face + 3,1 % | buts + 6,3 %, tirs − 2,8 %, face-à-face − 1,9 % | rapportés |

**Arrêt (règle déclarée) :** K6 hors bande, confirmé sur les deux tranches ; alerte K3 (MDC) rejouée sur les graines 100 à 199, non confirmée. Mesures M1 à M3 faites avant la question (avis de Fred, niveau 1). Lecture de Fred : K6 compte le rôle `MARQUAGE`, que le couvreur, attribué avant les suiveurs, retire par construction (risque annoncé dans DEC-156) ; M1 dans la bande : pas d'exploitation mesurée du receveur laissé libre ; recommandation « garder, dette portée par `L175` ».

## Décisions du propriétaire (19/12/2026)

- Question A (K6) : **« Retirer le couvreur »** (contre l'avis de Fred, « Garder, dette L175 ») : code du couvreur retiré, moteur revenu à `236986c` (empreinte du registre des gardes), DEC-157.
- Question B (garde MDC) : « Référence 725 m (Recommandé) » : sans objet après le retrait (le moteur revient à la série de référence ; garde verte contre `L142-cand-banc-100`), DEC-157.
- Statut de D-36 : **« C : diagnostic dédié »** (contre l'avis de Fred, « A : ouverte, portée par L175 ») : `L182` créé (diagnostic, phase 2, avant `L175` sur décision écrite du propriétaire, dérogations à la règle 2 du `L136` et à DEC-108 point 1, valables pour ce seul ticket, règle 3), DEC-158.
- Suites par les règles écrites : `L176` retiré (sa règle de retrait), D-35 redevient un symptôme de D-36, D-19a revient à `PER-01` ; `L175` continue sans couvreur et porte le risque écrit à ses gardes (réserve A3), et attend `L182` ; `L174` perd `L173` et `L176` de ses dépendances ; porteurs de la dette MDC (n° 4 et 17) : `L164`, `L175`.

## Décisions de Fred

- DEC-156 (niveau 2, soumise avant application, restriction DEC-020, validée « Valider (Recommandé) ») : choix du couvreur sans Teamwork, avant les suiveurs ; appliquée puis retirée avec le code.
- Mesures M1 à M3 et rejeu (niveau 1) ; lecture de K6 et recommandations A, B et D-36 (niveau 3, tranchées par le propriétaire, deux fois contre son avis).

## Estimation

**Réel (19/12/2026) : environ 3 h 15 de travail effectif** (outillage B 50 min, code et avis de Fred 30 min, sondes et critères 45 min, lectures et questions au propriétaire 40 min, documentation du retrait et clôture 30 min), contre 7 h 30 estimées : − 57 %. Causes : base déjà mesurée (moteur identique au candidat de la porte 1, aucune série « avant » de banc à jouer) ; calcul de la SE appariée déjà présent dans `scripts/porte.py` ; code du couvreur de quatre lignes ; aucune intégration (couvreur retiré). Machine : environ 2 h 10 (sondes de 100 matchs × 6, bancs × 3, sonde de ligne), hors total.

**Réestimé le 19/12/2026 (DEC-155) : 7 h 30 de travail effectif**, confiance faible : 3 h 50 initiales + batterie (2 h) + lignes du `L163` (10 min) + trois gardes (1 h 30). Au-delà du seuil de 4 h : pas de découpage en tickets (décision du propriétaire, « pas de nouveau ticket »), quatre étapes internes (A à D) et une seule clôture ; l'outillage (B) n'est pas du code moteur. Machine en plus : sonde de ligne côté « après » (environ 10 min) et contrôle des outils.

Estimation initiale : 3 h 50 de travail effectif (décision du propriétaire du 18/12/2026) : analyse 40 min, code 1 h 20, tests 40 min, série et lecture 40 min, intégration et clôture 30 min. Confiance : faible (étendue tranchée à `L142`). Machine à part : séries avant/après de 100 matchs (environ 25 min, PC, 18 processus), patch du `L08d` rejoué (environ 12 min).

## Comments

- 18/12/2026, Claude : créé par l'audit de la feuille de route, lot 2 (DEC-140).
- 18/12/2026, Claude : audit, lot 5, chaîne Pressing (DEC-149) : D-35 passe à `L176`, qui attend ce lot ; la reprise de la sortie par condition se fait dans `L176`, pas ici (pas de quatrième règle) ; en option (b), ce lot passe avant `L175` (ordre couvreur → base → sortie → style, réponse du propriétaire à la réserve A3) ; ce qu'il lit (Teamwork compris, DEC-067) se tranche à son lancement, avec Fred, contre la carte des attributs (réserve A4).
- 19/12/2026, Claude (porte 1, DEC-154) : activé, option B (pendant le pressing d'équipe) ; reçoit D-12 avec D-36 ; D-34, D-35, D-38 suivent D-36 sans quatrième règle de sortie du pressing ; lignes de dette ajoutées aux critères (ballons libres, DC et MDC au-dessus de 19,8 km/h, contre `L142-cand-banc-100`).
- 19/12/2026, Claude : corrections de méthode du propriétaire intégrées au contrat avant le code (DEC-155) : base d'abord, batterie fixe de 12 clés, lignes du `L163` rapportées (dont demi-tours du gardien et retournements de la ligne), gardes exécutables des trois dettes (série périmée = échec) ; réestimé à 7 h 30 ; avis de Fred (niveau 1, et 3 pour la série périmée, tranchée par le propriétaire).
- 19/12/2026, Claude (clôture, /valider-ticket-simulafoot) : expert APPROVED_WITH_RESERVATIONS au passage 1 (A1 RÉDACTION : dérogation à DEC-108 point 1 non citée dans L182 et DEC-158 ; A2 RÉDACTION : phrase tronquée du statut de L176 ; A3 facultatif : périmètre de l'empreinte), A1 et A2 corrigées sans solliciter le propriétaire (DEC-148) ; expert APPROVED au passage 2 ; QC VALIDÉ (réserve : git et tests non relancés par le QC ; remarque mineure de mise en page) ; clôture VALIDÉ. Suite PC : 4 535 passés, 1 échec (ligne du registre des estimations, corrigée, module relancé : 8 passés), 5 ignorés ; total 4 536 passés, 5 ignorés.
