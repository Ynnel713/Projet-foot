# L195: Point de réception qui saute quand la passe arrive

**Status:** livré (24/12/2026), validé expert + QC ; phase 2 ; ligne 6 (coulissement) **manquée**, correctif gardé par décision du propriétaire (DEC-263)

**Origine :** porte 2 (`L54a`), deux rouges confirmés : ligne 2 (allers-retours de rôle en 2 s, défense en replacement, + 25,1 % sur 200 graines) et ligne 6 (coulissement sur 5 s, − 5,7 %). Diagnostic fait au `L54a` (M0, M1 ; Fred, DEC-254) : pas d'autre diagnostic à prévoir.

**Ce que fera le joueur :** quand une passe arrive, le receveur vise l'endroit où il va vraiment toucher le ballon, jusqu'au contact ; les défenseurs ne lâchent plus leur homme un dixième de seconde pour le reprendre aussitôt.

**Classification :** systémique (cause : ce point guide le receveur, l'organisation de la défense, le gardien et l'attaque de la surface) ; fusion après la porte 2 verte. **Critère d'arrêt :** une seule série ; un critère manqué : retour au propriétaire, sans seconde version.

**Blocked by :** rien. **Bloque :** la porte 2 (`L54a`), donc `L54b`, `L54c`, la phase 3 et la fusion dans `main`.

## Cause (établie au `L54a`)

- `anticipation.meeting_point` (`v2engine/anticipation.py:95`), mis par le `L164b` sur le temps d'arrivée commun, exige que le **centre** du joueur atteigne un point de la trajectoire, sur une grille de 0,1 s, sans compter sa portée de contact. Près de la réception, le point proche est jugé inatteignable et la recherche saute plus loin.
- M0 (`L54a-m0-scene.log`) : receveur arrêté, ballon à 10 m/s ; à 1,5 m de lui, le point visé passe de 62,25 à 67,81 m.
- M1 (`L54a-m1-lecture.log`, 36 matchs, graines 100 à 135) : `meeting_point` seul remis à son ancienne loi, ligne 2 à 2,512 par minute (porte 1 : 2,552 ; aujourd'hui : 3,138), ligne 6 à 0,2665 (0,2701 ; 0,2541), suivis repris après 0,1 s 91 par match (90 ; 368).
- L'ancienne loi n'est pas la correction : elle suppose la vitesse de pointe atteinte tout de suite.

## Direction (Fred, niveau 3, DEC-254 ; aucune constante nouvelle)

- Dans `meeting_point` seul, en gardant le temps d'arrivée commun du `L164b` et la lecture des passes.
- Portée de contact existante du receveur, `match.RECEIVER_REACH_M` (1,0 m ; `match.py:2080`), avec la forme de `occasion._arrives_by` ; `TOUCH_M` (0,41 m) laisserait le saut possible entre 0,41 et 1,0 m.
- Entre deux instants de la grille, tester aussi le passage du ballon au plus près du joueur (comme `match._contacts`) : à 15 m/s, le ballon avance de 1,5 m par pas. Ne pas affiner le pas.
- Interdit : marge, durée minimale de rôle, exception par poste.
- À vérifier avant le code : la portée du gardien, qui lit le même point ; l'import (`match` importe `anticipation`).

## Acceptance criteria (écrits avant le code)

- [x] Scènes (ballon de 5 à 30 m/s, écart de 0 à 1 m, receveur arrêté ou lancé) : tant que le ballon doit passer à sa portée, le point visé ne va jamais au-delà du passage au plus près
- [ ] Série de 100 matchs (graines 0 à 99, PC) : ligne 2 ≤ 2,68 par minute ; ligne 6 ≥ 0,2575 ; suivis repris après 0,1 s ≤ 100 par match — **ligne 6 manquée (0,2538)** ; ligne 2 (2,552) et suivis repris (72,6) tenus
- [x] D-21 non dégradée : passes non perdues avec un seul adversaire sur la ligne, 0,632 aujourd'hui ; écart apparié au-dessus de − 0,032 (bande de 5 %, DEC-155) ; durée d'un match + 5 % au plus
- [x] Batterie, gardes des dettes, déterminisme ; buts, tirs et face-à-face rapportés ; réceptions de face en information ; suivis repris après 0,2 à 0,3 s en information (92 à la porte 1, 181 aujourd'hui, 96 avec l'essai M1)
- [x] Lignes 9 (pressings récupérateurs) et 15 (courses rapides) rapportées contre le `L188` et contre `236986c` : part du défaut dans D-82 et la dette n° 17
- [x] Registre des couches relu ; suite complète ; durée réelle relevée

## Puissance (déclarée avant la série, DEC-148)

100 matchs, dispersions du `L54a` : ligne 2, erreur type 0,029, effet attendu − 0,6 par minute, seuil à plus de 4 erreurs types de la valeur de l'essai M1 ; ligne 6, erreur type 0,0011, seuil à 8 erreurs types ; D-21, plus petit écart vu huit fois sur dix 0,017 (`L188`, demi-largeur 0,012), sous la bande de 0,032. Le reste de la ligne 6 (− 1,3 %) n'est pas attendu du correctif.

## Réalisation (24/12/2026, propriétaire : « lance l195 » ; base `e9fb10c1`, `v2engine/` identique à `256fb3e7`)

**Vérifié avant le code :**
- Portée du gardien : `match._reach_radius` ne connaît que le receveur visé, le lecteur et les autres ; le gardien qui reçoit une passe a donc la portée de tout receveur (1,0 m). Quand il lit une passe adverse (`gardien.approach_anchor`), il lit le point du receveur, avec la portée du receveur. Aucune règle de poste.
- Import : `anticipation` ne peut lire ni `match`, ni `shooting` (`shooting` → `possession` → `reception` → `anticipation`). La valeur descend dans `portee.py`, que tous lisent déjà : `LEG_REACH_M`, source unique de `shooting.BLOCK_WIDTH_M`, donc de `match.RECEIVER_REACH_M` et `READER_REACH_M`.
- Seul le receveur visé atteint `meeting_point` : le coéquipier qui laisse descendre un ballon aérien perd ce rôle au premier contact (`match._clear_aerial`).

**Code** (`anticipation.meeting_point`, `anticipation._in_reach_by`) : à chaque instant de la grille de 0,1 s, le receveur a le ballon s'il est à 1,0 m ou moins, ou s'il arrive à temps à 1,0 m de lui (temps d'arrivée commun du `L164b`, inchangé) ; l'instant où le ballon passe au plus près de lui est essayé à son rang dans la grille.

**Test de légitimité** (`docs/AUTHORED_RULES.md`, section 2) : (a) type `loi`, paramètre géométrique existant, déplacé, valeur inchangée (1,0 m, 18i) ; (b) et (c) sans objet ; (d) ablation (`L195-ablation.log`, tests du ticket et du `L164b`) : sans la portée, 19 cas sur 61 échouent et le point saute de nouveau ; sans le passage au plus près, 16 cas ; projection du ballon faussée, 7 cas ; (e) contradiction : aucune, c'est la portée du contact réel (`match._ball_contacts`).

**Effet attendu à l'écran, et ce qui le mesure :** le défenseur ne lâche plus son homme un dixième de seconde pour le reprendre : suivis repris après 0,1 s et allers-retours de rôle en 2 s (mesures directes des rôles tenus) ; coulissement sur 5 s (positions).

### Déclaré avant les séries (100 matchs chacune, graines 0 à 99, PC, 18 processus)

| Série | Script | « Avant » (moteur `256fb3e7`) | Lit |
|---|---|---|---|
| trace | `scripts/sonde_trace_sans_ballon.py` | `L54a-cand-trace-100.json` | ligne 2, suivis repris |
| suivi | `scripts/sonde_suivi_place.py` | `L54a-cand-suivi-100.json` | ligne 6 |
| l99 | `l99_sonde_passes_bloc.py` | `L54a-l99-100.json` | D-21 |
| banc | `scripts/bench_series.py` | `L57b-apres2-100.json` | batterie, gardes, buts, tirs, face-à-face, lignes 9 et 15 |
| écran | `scripts/tableau_ecran.py` | `ecran01-reference-100.json` | DEC-258 |

- Lecture : `L195-lecture.py`, seuils de la fiche, jugés sur la moyenne des 100 matchs ; D-21 jugée sur l'écart apparié (dénominateur : passes au sol avec un seul adversaire sur la ligne, issue connue), intervalle rapporté.
- Validation du script sur la base : 3,218 par minute, 0,2554 et 0,632 retrouvés ; empreintes des trois sondes égales 100 sur 100 ; suivis repris après 0,1 s 378,8 par match sur ces graines (368 sur 100 à 135). Une erreur corrigée avant toute série : la clé du relevé est « 1 pas », le premier filtre ne jugeait pas ce critère. Les sondes sont celles de la porte 2, inchangées (validation : `L54a`) ; la règle de lecture recopiée dans la sonde du `L99` (`_eligible`, en échec depuis le `L164b`) n'entre pas dans D-21.
- Suivis repris après 0,1 s, puissance (ajoutée avant la série, demande du contrôleur de sonde) : 92,6 par match à la porte 1, erreur type 1,7 (graines 0 à 99) ; 378,8 aujourd'hui, erreur type 4,9 ; essai M1 91,4 (36 matchs) : seuil de 100 à 4 ou 5 erreurs types de la valeur attendue. Compte brut : rapporté aussi pour 1 000 pas suivis (`A1 suivi pas-receveur`).
- Ligne 6 : le seuil n'est qu'à 2 erreurs types de la valeur d'aujourd'hui ; un critère tenu de justesse ne suffit pas, l'écart apparié et son intervalle sont lus avec lui.
- Durée d'un match (+ 5 % au plus) : `bench_series 18 --processus 18`, graines 0 à 17, machine libre, dans l'ordre avant, après, avant, après (`secondes par match`) ; écart entre les moyennes des deux passages de chaque moteur. Si deux passages du même moteur diffèrent de plus de 5 %, la mesure est ambiguë et se refait. Le premier passage contrôle aussi que le moteur d'avant redonne les valeurs de `L57b-apres2-100.json`.
- `PYTHONHASHSEED=0` partout ; empreinte de `v2engine/` mesurée : `93222707b6e059d7` (base : `1501b419686866eb`).
- À ne pas comparer avant / après : tables « A1 suivi bascules », « lâché par phase », « ancien suiveur » et « L113 rayon » de la sonde trace (leur centre est le point de réception, que le ticket change). Aucun critère ne les lit.
- Alerte de la batterie ou des gardes : rejeu sur les graines 100 à 199 (DEC-155), puis propriétaire. Critère de la fiche manqué : arrêt, propriétaire.

**Contrôleur de sonde (`simulafoot-test-advisor`, 24/12/2026)** : mesures sans défaut, aucun critère faussé par le point de réception, neutralité vérifiée ; `À CORRIGER` sur le dossier seulement (règle de durée, puissance des suivis repris, `PYTHONHASHSEED`, échecs de la suite à trier) : corrigé ci-dessus et ci-dessous avant toute série, sans second contrôle demandé. Il a vu, en contrôle technique sur 12 minutes de jeu, 15 suivis repris contre 54 (contrôle non conservé) : aucune décision n'en dépend.

**Suite avant les séries** (`L195-suite-avant-series.txt`, `-n 18`, 6 min 25) : 4 797 passés, 5 ignorés, 3 échecs, aucun ne demande de toucher au moteur :
1. `test_gardes_dettes` : série de référence périmée, attendu (DEC-155).
2. `test_v2engine_garde_surface` : à la graine 4, le centre part plus tôt (33 pas au lieu de 40), la durée de scène qu'exige le test n'est plus atteinte ; la garde tient de même sur les graines 0 à 19, avant comme après (`L195-garde-surface.log`) ; graine 9 (40 pas sur les deux moteurs).
3. `test_attribut_99_contre_11` : paire Anticipation + Teamwork sur la cible de « se replacer », 1 cas (instant 41). Mécanisme (`L195-paire.log`) : Anticipation par la couverture de la profondeur (`10c`, recul de 3,00 m), Teamwork par le retard à suivre la ligne (`bloc.line_lag_s`, 3,88 m) ; les deux s'additionnent sans se lire. Le moteur d'avant, rejoué sur le même instant, donne les quatre mêmes cibles au millimètre : cumul déjà présent, que l'échantillon ne tirait pas. La paire n'était déclarée que pour « tenir sa place ». Fred (niveau 3) : la déclarer pour « se replacer » ; propriétaire, 24/12/2026 : « Garder les deux (Recommandé) » ; DEC-262, scène dédiée, aucun code moteur.

### Résultats (24/12/2026, PC, 100 matchs, graines 0 à 99 ; `L195-lecture.log`, `L195-duree-gardes.log`)

| Critère | Avant | Après | Écart [95 %] | Seuil | Verdict |
|---|---|---|---|---|---|
| Ligne 2, allers-retours de rôle en 2 s, par minute | 3,218 | 2,552 | − 0,666 [− 0,721 ; − 0,611] | ≤ 2,68 | tenu |
| Suivis repris après 0,1 s, par match | 378,8 | 72,6 | − 306 [− 315 ; − 297] | ≤ 100 | tenu |
| **Ligne 6, coulissement sur 5 s** | 0,2554 | 0,2538 | − 0,0016 [− 0,0036 ; + 0,0003] | ≥ 0,2575 | **manqué** |
| D-21, passes non perdues, un adversaire sur la ligne | 0,6324 | 0,6410 | + 0,0086 [− 0,0015 ; + 0,0182] | > − 0,032 | tenu |
| Durée d'un match (s, deux passages chacun) | 180,1 | 181,3 | + 0,6 % | + 5 % au plus | tenu |

- Pour 1 000 pas suivis : 5,68 → 1,00 reprise après 0,1 s ; suivis repris après 0,2 à 0,3 s : 183,9 → 89,9 par match.
- **Batterie contre le moteur d'avant** : 3 alertes sur les graines 0 à 99 (`L195-batterie.log` : tirs par équipe 16,23 → 17,52 ; tirs adverses dans les 15 s d'une perte 7,29 → 8,40 ; face-à-face du gardien 17,63 → 18,92) ; rejeu sur les graines 100 à 199 (`L195-rejeu-batterie.log`) : **0 alerte**. Sur les 200 graines (`L195-alertes-200.log`) : tirs + 3,6 % [+ 0,02 ; + 1,17 tir], tirs après une perte + 9,1 % [+ 0,10 ; + 1,24], face-à-face + 2,5 % et buts − 1,2 % (non significatifs)  : une petite hausse des tirs reste probable, dans la bande de ± 5 % ; les tirs après une perte, eux, en sortent sur les 200 graines réunies (bande ± 7,8 %), avec la série qui a déclenché l'alerte ; la règle est le rejeu seul (+ 3,1 %, vert), et contre la porte 1 ils baissent de 17,2 % : à relire au rejeu de la porte 2. Contre la porte 1 (information, `L195-batterie-porte1.log`) : 2 alertes déjà connues, pressings récupérateurs (− 17,6 %) et course rapide (− 10,6 %).
- **Témoins de la règle 4** (200 graines, `L195-temoins.log`) : quatre tenus (tirs − 7,2 %, tirs en face-à-face − 18,0 %, face-à-face − 15,0 %, buts − 7,6 %).
- **Gardes des dettes** : trois dans leur bande (− 0,2, − 1,0, + 2,1 %).
- **Écran** (DEC-258, `L195-ecran-comparaison.log`) : course inutile 1 545 → 1 494 m, attaquant seul 20,8 → 20,5 %, dans la bande.
- **Information** : réceptions de face 0,620 → 0,670 ; lignes 9 et 15 : pressings récupérateurs 0,1674 → 0,1710 (non significatif), − 17,6 % contre `236986c` : le défaut n'explique pas D-82 ; course rapide contre `236986c` − 7,9 à − 15,9 % selon le poste : il n'explique pas non plus la dette n° 17.
- **Déterminisme** : empreintes égales entre les sondes trace, suivi et L99, 100 sur 100 ; buts de la sonde trace égaux à ceux du banc, 100 sur 100 ; banc rejoué sur les graines 0 à 17, mêmes valeurs ; le moteur d'avant redonne aujourd'hui `L57b-apres2-100.json`.
- **Suite complète** (`L195-suite.txt`, `-n 18`, 7 min 32, PC) : 4 809 passés, 5 ignorés, 0 échec ; registre des couches relu, ligne du temps d'arrivée mise à jour.

**Ligne 6 (`L195-coulissement.log`, relevés existants, aucune seconde version)** : la place prévue coulisse pareil partout (0,391), l'écart vient des joueurs. **Côté faible (joueurs du côté opposé au ballon) : 0,2320 → 0,2254, − 0,0067 [− 0,0090 ; − 0,0043], recul né au `L195`**, environ les deux tiers de l'écart côté faible avec la porte 1 (− 0,0100) ; fenêtres avec changement de rôle − 0,0036 [− 0,0057 ; − 0,0014] ; l'essai M1 ne montrait pas ce recul (+ 0,0032, non significatif). Pour un ballon déplacé de 20 m : environ 13 cm par joueur. Le saut est supprimé et la ligne 2 rendue, la moyenne de la ligne 6 n'a pas bougé significativement : la prémisse de DEC-254 (une cause commune aux deux rouges) est **démentie pour la ligne 6**. L'essai M1 la remontait avec l'ancienne loi (vitesse de pointe immédiate), pas par la suppression du saut. Cause non établie (Fred, confiance faible) ; la sonde compte tout déplacement dans le sens du ballon, même hors de sa place, et n'enregistre pas le déplacement du ballon.

**Décisions** : arrêt et retour au propriétaire, comme la fiche l'exige. Fred (niveau 3) : garder le correctif, critère inscrit manqué, D-09 étendue. Propriétaire, 24/12/2026 : « Garder, retard en dette (Recommandé) » (DEC-263). Réserve A1 de l'expert (origine du recul côté faible) acceptée par le propriétaire le 24/12/2026 : « Accepter A1 (Recommandé) ». Décisions de Fred du ticket : DEC-262 et DEC-263 (niveau 3, tranchées par le propriétaire).

## Après la livraison : porte 2 rejouée sur le nouveau moteur

Toutes les séries du candidat : six sondes de la porte, banc sur 200 graines, K1 et D-50, grappes, « 99 contre 11 », suite. Les références restent. À décider avant de la rejouer (propriétaire) : la ligne 6, à − 6,4 % de la porte 1, y sera presque sûrement rouge ; sans décision datée sur cette ligne, ne pas rejouer (DEC-263). À écrire au contrat avant : les références `L188` (lignes 9, 13, 15 et gardes) contiennent le défaut ; une sortie de bande se lit aussi contre `236986c`.

## Estimation

Analyse 25 min, développement 35 min, tests 35 min, mesures et clôture 55 min : **2 h 30**, confiance moyenne (effet du correctif non mesuré). Machine, à part : environ 1 h pour le ticket, puis environ 2 h 30 pour la porte.

**Durée réelle** (estimée sur l'horloge) : analyse 20 min, développement 25 min, tests 30 min, mesures et clôture 45 min : **2 h**, − 20 % ; imprévus : scène de la paire Anticipation + Teamwork, critère manqué à instruire, tests de direction demandés par le contrôle qualité. Machine : environ 2 h 25 (cinq séries, durée, rejeu des alertes, trois suites), pour 1 h prévue.

## Comments

- **24/12/2026, passage 1** : expert `APPROVED_WITH_RESERVATIONS` ; contrôle qualité `REFUSÉ` ; clôture non faite. A1 FOND (recul côté faible né au `L195`) acceptée par le propriétaire : « Accepter A1 (Recommandé) », inscrite ici, à D-09 et à DEC-263 ; A2 à A4 RÉDACTION (tirs après une perte, durée réelle, relevés des contrôles) corrigées ; A5 facultative : relire les tables de chance de passe de `possession.py` avant `L80`. Contrôle qualité : point jugé seulement sur un ballon allant vers + x ; test ajouté dans huit directions, receveur des deux côtés, écart de 1,0 m compris ; aucun changement du moteur.
- **24/12/2026, passage 2** : expert `APPROVED` (A1 à A4 levées ; deux points facultatifs : aux graines 8, 10 et 11 de la scène de garde, un seul joueur couvre l'attaquant après 2,5 s, comme avec le moteur d'avant, à regarder au `L54b` ; tables de passe avant `L80`) ; contrôle qualité `VALIDÉ` ; clôture `VALIDÉ`.
