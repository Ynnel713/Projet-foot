# 43h: Geste de la tête de l'attaquant sur centre

**Chantier :** `v2-realisme` (suite proposée au `43f` et au `43g`, création demandée par le propriétaire le 01/12/2026). **Priorité :** P1. **Catégorie :** décision.

**Constat vérifié (01/12/2026, PC, 50 matchs) :** quand un attaquant gagne la tête au premier contact après un centre, il l'amortit le plus souvent au lieu de la reprendre : amorti 67,6 %, tir 27,9 %, remise 4,4 % avant le `43g` (`43f`) ; amorti 56,2 %, tir 35,7 %, remise 8,0 % après le `43g`. Les buts sur centre restent à 6,5 % des buts (repère réel : environ 13 %, `43f`). Le choix du geste est celui du `15c1` (`decision.choose_action` avec `header`, `header_options`) : tir de la tête proposé à `HEADER_SHOT_RANGE_M` (16 m) ou moins, notes du geste neutres (`HEADER_NEUTRAL_NOTE`) jusqu'aux `15c2` à `15c4` ; l'amorti est un contrôle suivi d'une décision au sol.

**What to build :**
1. Diagnostic, sans changer le moteur : à chaque tête d'attaquant au premier contact après un centre, relever la position (distance et angle au but), la pression adverse, la valeur de chaque option (tir de la tête, remise, amorti) et l'option prise ; dire pourquoi l'amorti l'emporte (tir hors de portée, valeur du tir de la tête trop basse, valeur de l'amorti trop haute parce qu'il ignore le temps perdu et la pression, ou erreur de perception de Decisions).
2. Selon le diagnostic, correction ciblée du choix (pas de l'exécution, qui reste au `15c3`), proposée au propriétaire avant le code : par exemple la valeur de l'amorti qui tient compte des adversaires qui arrivent pendant le contrôle. Si le diagnostic montre que le choix est juste et que l'écart vient de l'exécution neutre, pas de correction ici : le constat est renvoyé au `15c3`.
3. Repères réels à chercher, sourcés ou « non trouvé » : part des têtes d'attaquant sur centre qui sont des tirs, part des buts de la tête parmi les buts sur centre.

**Attributs :** Decisions, Vision (rôles existants du choix, `15c1`) ; aucun rôle nouveau. Heading reste au `15c3` (exécution).

**Blocked by :** rien (`15c1` et `43g` livrés). **Bloque :** rien. **À articuler avec :** `15c3` (tête au but, exécution), `15c4` (remise et passe de la tête).

**Status:** livré (01/12/2026), validé expert + QC

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 25 min |
| Développement (relevé du diagnostic, correction éventuelle) | 35 min |
| Tests unitaires et comportementaux | 25 min |
| Intégration et vérifications | 30 min |
| **Total (travail effectif)** | **1 h 55** |

Confiance : faible (la correction dépend du diagnostic). Hypothèses : correction limitée à la valeur d'une option du choix existant ; si le diagnostic renvoie au `15c3`, le ticket se réduit au diagnostic (environ 1 h). Temps machine, non compté : relevé de 50 matchs (environ 6 min), deux bancs de 50 matchs (environ 10 min chacun), suite complète (environ 2 à 5 min), PC.

## Acceptance criteria

- [x] Diagnostic chiffré sur 50 matchs (PC) : part de chaque cause de l'amorti, valeurs des options relevées
- [x] Repères réels sourcés ou « non trouvé »
- [x] Si correction : reportée au ticket `43i` (découpe décidée par le propriétaire le 01/12/2026, option A « laisser descendre ») ; ce ticket se limite au diagnostic, moteur inchangé
- [x] Rayon des attributs conforme à `docs/CARTE_ATTRIBUTS_V2.md`, sans double comptage (aucun attribut touché)
- [x] Déterminisme (relevé sans effet sur le match, empreintes identiques avec et sans relevé) ; suite complète au compte attendu ; durée réelle relevée (clôture)

## Comments

**Remarque du propriétaire (01/12/2026) :** « on n'amortit pas de la tête mais de la poitrine ». Vérifié dans le code : le moteur a trois tranches de contact pour un joueur de champ (`portee` : pied, corps — poitrine ou cuisse, sous l'épaule —, tête) ; le contact se fait au premier instant où le ballon entre à portée, donc dans la tranche tête pour un centre qui descend ; l'« amorti » du `15c1` y est un contrôle de la tête suivi d'un jeu au pied, geste irréaliste pour soi-même. La correction éventuelle porte donc sur ce geste (amorti de la tête remplacé par un contrôle de la poitrine, ballon laissé descendre, ou retiré), pas sur la valeur du tir de la tête ; options à soumettre au propriétaire après le diagnostic.

**Diagnostic (01/12/2026, PC, 50 matchs, graines d'audit, `main` à `13cf434`, 6,1 min ; `.scratch/v2-realisme/mesures/43h-diagnostic.txt`).** Relevé ajouté à `scripts/mesure_centres.py` (`CrossProbe._header_diagnosis`, branché sur `match._header_choice` et `decision.header_options`, lecture seule ; test `test_header_diagnosis_classifies_the_cushion` ; empreintes inchangées par le relevé, `test_probe_leaves_the_match_unchanged`). Première tête d'attaquant après un centre (environ 110 sur 50 matchs : 5,39 centres par équipe et par match, 20,8 % de premiers contacts par une tête d'attaquant) :
- geste : amorti 56,6 %, tir 35,4 %, remise 8,0 % ; distance au but 13,4 m en moyenne ; gêne 0,79 en moyenne ;
- chance de réussir l'amorti de la tête (`possession.control_probability`) : **0,967** en moyenne, malgré la gêne ;
- cause de l'amorti : tir impossible, plus de 16 m (`HEADER_SHOT_RANGE_M`) 45,3 % ; jeu au pied meilleur en valeur réelle 28,1 % ; tir de la tête meilleur mais amorti pris (erreur de perception, Decisions) 26,6 % ;
- valeurs moyennes quand il amortit : tir de la tête (s'il était possible) 0,196 ; meilleur jeu au pied 0,103 supposé contrôlé, 0,099 pondéré par le contrôle ; meilleure remise de la tête 0,035 ; le meilleur jeu au pied est une conduite à 89 %.

**Repères réels :** environ 4 tirs de la tête par match, deux équipes ensemble (Premier League, 2023-24 et début 2024-25, The Analyst) ; buts de la tête 11 à 14 % des buts ces dernières saisons, 16 à 20 % de 2003-04 au début des années 2020 (premierleague.com) ; à position égale, une tête marque moins qu'un tir au pied (StatsBomb, travaux de Colin Trainor). Part des têtes d'attaquant sur centre qui sont des tirs : non trouvé.

**Lecture.** L'amorti de la tête est un geste qui n'existe pas pour soi-même, et le moteur le réussit presque toujours (97 %) : il absorbe près de la moitié des têtes hors de portée de tir et une part des têtes où le tir valait deux fois plus.

**Décision du propriétaire (01/12/2026) :** option A, « laisser descendre » (seul sous le ballon, sans duel aérien, l'attaquant ne le touche pas de la tête et le contrôle plus bas, à la poitrine ; en duel, gestes de la tête seulement), dans un nouveau ticket `43i` ; ce ticket est clos comme diagnostic (« Oui, option A »). Les erreurs de perception (26,6 %) relèvent de la courbe validée de Decisions : pas de changement.

Suite complète (PC, en parallèle, 2 min 10) : 3 867 passés, 5 ignorés (NLG) ; 3 866 + 1 cas ajouté.

**Revue de clôture, passage 1 (01/12/2026).** Expert : APPROVED (branchements vérifiés dans le moteur, relevé sans tirage ni effet, causes et valeurs recalculées à la main ; environ 62 amortis, erreur type d'environ 6 points par part). Facultatif : A1 causes classées par priorité (une tête au-delà de 16 m dont la meilleure option était une remise compte en « tir impossible ») ; A2 une tête après un contrôle raté au pied peut compter comme premier contact (effet marginal) ; A3 `docs/PLAN_V2.md` hors du périmètre revu (suivi documentaire). À surveiller au `43i` : part des amortis devenus « laisser descendre » ou tête, buts sur centre vers environ 13 % sans dépasser environ 4 tirs de la tête par match, test d'empreintes du relevé sur une durée qui comprenne une tête d'attaquant après un centre. QC : VALIDÉ. Clôture journalisée : VALIDÉ (expert APPROVED, QC VALIDÉ).

**Durée réelle (01/12/2026).** Analyse 25 min (dont la lecture des tranches de contact après la remarque du propriétaire), développement 25 min, tests 10 min, intégration et vérifications 40 min (repères réels, rapport, options proposées, revue) : **1 h 40** contre 1 h 55 estimées (− 13 %) ; l'hypothèse « diagnostic seul, environ 1 h » est dépassée de 40 min, à cause de l'étude des options de correction après la remarque du propriétaire. Durée non chronométrée, estimée après coup. Temps machine, hors total : un relevé de 50 matchs (6,1 min), une suite complète (2 min 10).
