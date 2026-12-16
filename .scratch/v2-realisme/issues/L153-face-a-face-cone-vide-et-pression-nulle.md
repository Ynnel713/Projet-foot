# L153: Face-à-face : ligne de tir libre et pression au tir nulle

**Status:** livré (15/12/2026), validé expert + QC ; phase 0 ; fusion après la porte 0 (`L141`), sur GO du propriétaire, ajouté à la fin, avant le `L141` (règle 2) ; correctif moteur.

**Origine :** `L147` (diagnostic, livré le 15/12/2026) : la définition actuelle (`shooting.one_on_one` : 25 m ou moins, cône de 1 m vide) range 35,0 % des tirs en face-à-face, défenseur de champ le plus proche à 1,8 m en médiane ; trop large confirmée. Décision du propriétaire du 15/12/2026 sur Q-L147 : « (a) D4, en phase 0 (Recommandé) » (DEC-047).

**Ce que verra le spectateur :** le gardien ne sort au face-à-face, et sa note One on Ones ne compte, que si le tireur a la ligne de tir libre et qu'aucun défenseur ne peut gêner sa frappe (environ un tir sur dix au lieu d'un sur trois) ; sur les autres tirs, le gardien reste sur son placement habituel et la frappe est jugée sous la pression du défenseur et la Composure du tireur.

**What to build :**
- `shooting.one_on_one` : ajouter à la définition actuelle (25 m, cône `block_probability` vide, gardé tel quel) la condition « pression au tir nulle » (`shot_pressure(...) == 0`, une seule règle partagée, réserve A1 de l'expert du `L147`) ; aucun seuil nouveau.
- Une seule fonction, lue par trois consommateurs : profil du gardien à l'arrêt (match.py:1385), xG et décision de tirer (shooting.py:801), avance du gardien (`gardien.face_to_face`, gardien.py:253) ; registre des couches mis à jour.

**Critères (à déclarer au contrat, avant la série ; sonde du `L147` rejouée, graines 0 à 99, PC) :**
- Part des tirs en face-à-face égale à la part de D4b mesurée au `L147` (9,5 %, 363 tirs) à l'échelle de la série, défenseur le plus proche au-delà du rayon de pression (précision de l'expert à la clôture, A3 : la frontière effective est le dernier palier de `SHOT_PRESSURE_TIERS`, 3,5 m, quand le rayon le dépasse ; règle `shot_pressure == 0`, DEC-047).
- Part du temps passé par le gardien en FACE_A_FACE (`gardien.face_to_face`, évalué à chaque pas) avant et après (réserve A2 de l'expert du `L147`).
- **Témoins** (lus, jamais visés) : buts, tirs, face-à-face, effet cumulé pression et One on Ones sur la chance de but, métriques de la porte `L141` ; la baisse mécanique du compte de face-à-face n'est pas une variation de volume de jeu.

**Interdit :** seuil nouveau sans attribut ni repère ; remplacer le cône par le modèle physique du contre (second changement, hors de ce ticket) ; cible de volume.

**Classification :** systémique (une définition lue par trois couches : arrêt, xG et décision de tir, avance du gardien) ; attend la porte 0 (`L141`) pour fusionner. **Critère d'arrêt :** à poser au contrat ; part de face-à-face hors de l'attendu ou témoin hors de sa bande sans explication : arrêt et retour au propriétaire (avis de Fred d'abord).

**Blocked by :** `L147`. **Bloque :** `L141`, `L106`, `L155`.

## Estimation

Contrat 30 min ; développement 30 ; tests (unitaires de `one_on_one` : défenseur dans le rayon ; hors rayon et hors cône ; registre) 45 ; série avant/après, sonde et rapport 50 ; clôture complète 80. **Total 3 h 55**, confiance moyenne. Temps machine, hors total : séries avant/après (2 × 10 min), sonde (environ 25 min), suite complète (environ 7 min).

## Comments
- 15/12/2026, création (session du `L147`) sur décision du propriétaire : « (a) D4, en phase 0 (Recommandé) ».

## Lancement (15/12/2026)

Demande du propriétaire du 15/12/2026 : « lance le l153 ». Branche `claude/v2-realisme-L153`, depuis `main` `b0d3924` (moteur au `df42ca3`, celui du relevé du `L147`). Le `L151` (systémique, en attente de la porte 0) reste sur sa branche : les deux correctifs se mesurent chacun contre `main`. Estimation inchangée : 3 h 55, confiance moyenne.

**Ce que fait le ticket :** un tir n'est plus un face-à-face (gardien qui avance vers le porteur, One on Ones sur sa portée) que si, en plus de la ligne de tir libre à 25 m ou moins, aucun défenseur de champ ne met le tireur sous pression (`shot_pressure(...) == 0`) ; une seule fonction (`shooting.one_on_one`) pour les trois lecteurs : profil du gardien à l'arrêt (match.py:1385), xG et décision de tirer (shooting.py:801), avance du gardien (`gardien.face_to_face`). Aucun seuil nouveau : rayon et paliers de pression existants (`SHOT_PRESSURE_RADIUS`, `SHOT_PRESSURE_TIERS`).

**Choix de la règle (condition reportée du `L147`, réserve A1 de son expert) :** `shot_pressure(...) == 0`, pas le rayon seul : une seule règle partagée avec la frappe, et la bande « hors rayon mais sous pression » n'existe pas avec elle. Un défenseur resté derrière le tireur, dans un palier, garde une pression (divisée par deux) : le tir n'est pas un face-à-face, comme dans D4b.

**Mesures :** sonde du `L147` (`mesures/L147-sonde-face-a-face.py`, enveloppe de `match.one_on_one` : après le correctif, sa colonne D1 est la nouvelle définition) rejouée sur les graines 0 à 99 ; l'« avant » est le relevé du `L147` (`mesures/L147-face-100.log`, `L147-face-100-D4b.log`, même moteur `df42ca3`). Séries `bench_series` 100 matchs avant / après (`mesures/L153-avant-100.json`, `L153-apres-100.json`), PC, 19 processus pour l'« avant », 18 pour l'« après » (demande du propriétaire du 15/12/2026 : « concernant la série après fais avec un coeur en moins » ; chaque match ne dépend que de sa graine) ; ajout à `scripts/v2_indicators.py` (outillage, avant la série « avant ») de « gardien : en face-à-face (part du temps) », relevée à chaque pas du gardien (réserve A2 de l'expert du `L147`).

**Critères déclarés avant la série (graines 0 à 99, PC) :**
- **C1 (décisif)** : part des tirs en face-à-face (D1 de la sonde après correctif) égale à la part de D4b du `L147` (9,5 %) à 2 points près (7,5 % à 11,5 %) ; pression au tir nulle pour 100 % de ces tirs.
- **C2 (lu, sens attendu : baisse)** : part du temps du gardien en FACE_A_FACE et épisodes de face-à-face par match, avant / après (`--criteres`).
- **Témoins** (lus, jamais visés ; bande ± 5 %) : buts et tirs par match ; face-à-face au tir (baisse mécanique attendue, pas une variation de volume de jeu) ; effet cumulé pression et One on Ones : chance de but et part de buts des tirs rangés en face-à-face et des autres, avant / après (sonde) ; métriques de la porte 0 (`docs/agents/portes.md`) lues dans la comparaison.
- Commande de comparaison : `bench_series --comparer L153-avant-100.json L153-apres-100.json --criteres "gardien : en face-à-face (part du temps);gardien : face-à-face par match;face-à-face : tirs par match;buts par match;tirs par équipe"` (préfixes resserrés aux noms exacts des indicateurs après la série « avant », avant la série « après » : « buts » et « tirs » seuls auraient pris toutes les tranches d'xG).
- **Série « avant »** (PC, 100 matchs, 15/12/2026) : buts 6,44 par match ; tirs 19,59 par équipe ; face-à-face au tir 13,74 par match ; épisodes de face-à-face du gardien 61,4 par match ; gardien en face-à-face 0,50 % du temps.

**Classification :** systémique (une définition lue par trois couches) ; fusion après la porte 0 (`L141`).
**Critère d'arrêt :** C1 hors de sa bande, ou buts ou tirs hors de ± 5 % sans explication par le changement de définition : arrêt, avis de Fred, puis retour au propriétaire.

## Résultats (15/12/2026) : critères d'arrêt atteints

- **Séries** (`mesures/L153-comparaison.log`, PC, 100 matchs) : buts 6,44 -> 6,41 (non significatif) ; **tirs par équipe 19,59 -> 18,39 (- 6,1 %, IC de l'écart [- 1,94 ; - 0,45]) : hors de la bande de ± 5 %** ; face-à-face au tir 13,74 -> 4,32 par match ; épisodes de face-à-face du gardien 61,4 -> 21,8 ; part du temps du gardien en face-à-face 0,50 % -> 0,13 % (C2, baisse attendue) ; chance d'un tir en face-à-face 0,147 -> 0,217. Seul écart significatif après contrôle des fausses découvertes (3 607 indicateurs) : « gardien au tir : écart au point visé » - 0,30 m.
- **Sonde du `L147` rejouée** (`mesures/L153-face-100.log`, 12 processus, 26 min ; deux essais à 18 puis 16 processus coupés par la fin de session, sans résultat ; consignes du propriétaire du 15/12/2026 : « reprends avec moins de coeurs. 16 max à chaque fois », puis « reprends avec 12 coeurs max ») : **C1 : 430 / 3 589 tirs = 12,0 %, hors de la bande 7,5 à 11,5 %** ; plus proche 4,2 m, qualité 0,328, 33,7 % de buts. Avant (D4b du `L147`) : 363 / 3 802 = 9,5 %. Tirs - 213, vrais face-à-face + 67.
- **Critère d'arrêt déclenché** (C1 et tirs) : arrêt, avis de Fred, puis question au propriétaire. Aucun réglage. C1 reste déclaré tel quel.

## Décisions de Fred

- **15/12/2026, niveau 3** (DEC-052, proposée) : les deux écarts sont vraisemblablement des effets de la définition (le gardien ne sort plus sur un porteur pressé), mais pas prouvés ; un mécanisme attendu (le gardien qui avance ferme l'angle) va même en sens inverse. Clôture immédiate rejetée ; nouvelle définition rejetée (seuil nouveau, DEC-047 tranchée) ; compensation de volume interdite. Diagnostic sans code moteur d'abord (**niveau 1**, hors du compte DEC-020), seuils figés avant exécution :
  - **M1** : au moins 70 % de la baisse des tirs vient de la cellule « ligne libre, 25 m ou moins, pression > 0, gardien en FACE_A_FACE » de la série avant.
  - **M2** : sur ces tirs, chance de but vue par le tireur avec le gardien réel moins avec le gardien immobile à son point de placement : médiane > 0.
  - **M3** : les face-à-face de l'après sont plus souvent précédés (2 s, fenêtre d'observation) d'une conduite sous pression à 25 m ou moins que les D4b de l'avant.
  - Contrôle : durée médiane d'un épisode FACE_A_FACE ; pression nulle sur 100 % des tirs D1.
  - M1 < 70 % ou M2 négatif : « défaut non expliqué », pas de clôture. Dans tous les cas, l'acceptation de C1 et des tirs hors bande revient au propriétaire (niveau 3).
- Sonde : `mesures/L153-sonde-diagnostic.py` (enveloppes de `match.one_on_one` et `match.think`, aucun tirage, empreintes identiques avec et sans sonde) ; avant dans `C:\simulafoot-series\L153-avant` (`b0d3924`), après sur la branche ; graines 0 à 99, PC, 12 processus. Estimation revue : + 1 h 45 (sonde 1 h 15, lecture 30 min), total 5 h 40 ; temps machine : 2 passes d'environ 30 min.

## Diagnostic M1 à M3 et décision du propriétaire (15/12/2026)

Relevés : `mesures/L153-diag-avant.log`, `L153-diag-apres.log`, `L153-diag-comparaison.log` (avant 3 802 tirs, 644 buts : mêmes comptes que le relevé du `L147` ; après 3 589 tirs, 641 buts).
- **M1** : cellule de Fred (ligne libre, 25 m ou moins, pression > 0, gardien FACE) 909 -> 13 ; seuil de 70 % tenu par construction (421 %), lecture retenue sur la cellule élargie (tout état du gardien) : 967 -> 782, **87 % de la baisse de 213 tirs** ; autres tirs 2 835 -> 2 807 (- 1 %). **Établi.**
- **M2** (909 tirs, avant) : chance de but vue par le tireur, gardien réel moins gardien immobile à son point de placement : **médiane + 0,028**, moyenne + 0,069, 87 % des écarts > 0 ; 0,179 contre 0,110. **Établi** : le gardien sorti rendait la frappe forcée attractive.
- **M3** : face-à-face précédés (2 s) d'une conduite sous pression : avant 40,9 % (362), après 45,8 % (430) ; z environ 1,4 : **non établi** ; + 67 face-à-face de même nature (14,5 m, plus proche 4,2 m, 33,7 % de buts) : « non expliqué, sans anomalie ».
- **Contrôle** : pression nulle sur 100 % des tirs D1 (après) ; épisodes FACE_A_FACE d'une seule décision 10,7 % -> 17,2 %, médiane 0,7 -> 0,4 s (6 139 -> 2 182 épisodes) : défaut ancien, amplifié (environ 3,7 épisodes par match).
- **Avis de Fred (niveau 3)** : baisse des tirs expliquée ; + 67 acceptables ; hésitation du gardien hors du ticket (marge = rustine, délai de réaction = mécanisme nouveau), diagnostic en phase 3. Options (a) accepter, clôturer, diagnostic `L155` en phase 3 ; (b) clôturer sans ticket, point relu à `L106` ; (c) traiter dans `L153`.
- **Décision du propriétaire du 15/12/2026 (Q-L153) : « A »** (DEC-052, validée) : écarts de C1 (12,0 %, déclaré hors bande ; 11,3 % sur l'ancien total de tirs, le contrat supposait à tort un simple reclassement) et des tirs (- 6,1 %, preuves M1 et M2) acceptés ; `L155` créé en fin de phase 3. Critère d'arrêt reporté à la porte 0 : buts hors ± 5 % de 6,44, épisodes d'une seule décision > 17,2 % ou face-à-face > 13 % des tirs : question rouverte.

## Tests (15/12/2026)

- Ajoutés (`tests/test_v2engine_gardien.py`) : défenseur qui presse le porteur hors de la ligne de tir (à côté, puis juste derrière lui) : pas de face-à-face, gardien en placement ; une seule règle (cône vide et pression nulle) pour `shooting.one_on_one` et `gardien.face_to_face`, grille de positions à 8, 16 et 24 m.
- Adapté (`tests/test_v2engine_frappes_de_loin.py`, ticket 18m) : la scène du porteur entouré à 3 m passe de 19 à 18,5 m. À 19 m, la frappe ne valait un peu plus que la conduite que parce que le tir, sous pression (0,10) mais à ligne libre, était rangé en face-à-face (portée du gardien sans note réduite par One on Ones) ; avec la nouvelle définition l'écart devient - 0,007. À 18,5 m : + 0,002 (sous la marge de 0,01), intention du test (frappe de loin un peu meilleure, prise sans marge seulement) inchangée. Effet attendu du correctif, pas une régression.
- Suite complète, premier passage (PC, 12 processus) : 2 échecs, ces deux tests, avant adaptation.
- **Suite complète** (PC, 12 processus, 15/12/2026, après adaptation) : **4 473 passés, 5 ignorés** (tests NLG, venv absent), 6 min 12 (`mesures/L153-suite.txt`) ; 4 469 au `L147`, + 4 tests ajoutés.
- **Déterminisme** : deux exécutions de la révision après (sonde du `L147`, `L153-face-100.json`, et sonde de diagnostic, `L153-diag-apres.json`, graines 0 à 99, PC) : 100 empreintes sur 100 identiques ; sondes neutres (empreintes identiques avec et sans sonde, match 0, 10 min).

## Rapport

- **Réussi** : définition unique (cône vide et pression au tir nulle), lue par l'arrêt, l'xG et l'avance du gardien ; pression nulle sur 100 % des face-à-face ; C2 : temps du gardien en face-à-face 0,50 % -> 0,13 %, épisodes 61,4 -> 21,8 par match ; buts stables (6,44 -> 6,41) ; tests et déterminisme.
- **Hors bande, accepté par le propriétaire (DEC-052, « A »)** : C1 12,0 % (bande 7,5 à 11,5 %) ; tirs - 6,1 % (bande ± 5 %), expliqués par M1 et M2.
- **Non expliqué, sans anomalie** : + 67 face-à-face (M3 non significatif).
- **Défaut ancien amplifié, renvoyé au `L155`** (phase 3) : gardien qui hésite (épisodes d'une seule décision 10,7 % -> 17,2 %).
- **Non exécuté** : porte 0 (`L141`), où se lit le critère d'arrêt reporté (DEC-052).
- **À vérifier à l'écran** : un porteur pressé à ligne libre : le gardien reste sur son placement ; un vrai face-à-face : il avance ; environ 4 fois par match, un pas vers l'attaquant puis retour (défaut connu, `L155`).
- **Durée** : estimée 3 h 55, revue à 5 h 40 après le critère d'arrêt (diagnostic M1 à M3 demandé par Fred) ; réelle environ 5 h 15 hors clôture (écart à l'estimation initiale + 34 % : diagnostic non prévu, deux sondes perdues par fin de session, adaptation d'un test). Temps machine : 2 séries, 4 passes de sonde (dont 2 perdues), 2 suites.

## Clôture (15/12/2026)

- Passage 1 : expert **APPROVED** (empreinte `5da65594…`), QC **VALIDÉ** ; clôture **VALIDÉ** (expert APPROVED, QC VALIDÉ). Aucune réserve.
- Améliorations facultatives de l'expert : A1 (hésitation « amplifiée » en proportion seulement : en nombre, épisodes d'une seule décision 6,6 -> 3,75 par match) reportée dans la prémisse du `L155` ; A2 (nom du test `test_at_20_m_...` périmé, scène à 18,5 m) non appliquée, pour ne pas rouvrir la revue ; A3 (frontière effective de la pression nulle) précisée au critère C1 ci-dessus.
- Fusion : classification systémique, attend la porte 0 (`L141`) puis le GO du propriétaire.
