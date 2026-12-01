# 43i: Laisser descendre le ballon au lieu de l'amortir de la tête

**Chantier :** `v2-realisme` (correction issue du diagnostic du `43h`, option A choisie par le propriétaire le 01/12/2026 : « Oui, option A »). **Priorité :** P1. **Catégorie :** décision.

**Constat vérifié (`43h`, 01/12/2026, PC, 50 matchs) :** au contact de la tête, un joueur de champ peut « amortir de la tête » (contrôle dans la tranche tête, `match` puis `possession.attempt_control`, suivi d'un jeu au pied) ; geste qui n'existe pas pour soi-même (remarque du propriétaire : « on n'amortit pas de la tête mais de la poitrine »). L'attaquant au premier contact d'un centre le choisit 56,6 % du temps et le réussit à 96,7 % malgré une gêne moyenne de 0,79 ; 45 % de ces amortis sont hors de portée de tir de la tête (plus de 16 m).

**What to build :**
- Plus d'amorti dans la tranche tête pour un joueur de champ.
- **Seul sous le ballon** (aucun adversaire ne dispute le duel aérien à cet instant) : l'option « amorti » devient « laisser descendre » : le joueur ne touche pas le ballon de la tête ; il le contrôle plus bas, dans la tranche corps (poitrine, cuisse), au contact suivant, par la loi de réception existante (`attempt_control`). Pendant la descente, un autre joueur peut toucher le ballon avant lui, ou le ballon peut lui échapper : coût réel du choix, sans constante.
- **En duel aérien** : gestes de la tête seulement (tir, remise, dégagement dans sa moitié) ; s'il n'en a aucun, il joue la remise ou le dégagement le moins mauvais.
- Valeur de « laisser descendre » dans le choix : celle de l'amorti actuel (jeu au pied pondéré par la chance de contrôle), à revoir si le diagnostic après correction le demande.
- Le receveur qui laisse descendre se place sous le point où le ballon passe à hauteur de poitrine, pas au point d'attaque de la tête.
- Mesure avec le relevé du `43h` : part de « laisser descendre » et des gestes de la tête, contrôles réussis à la poitrine, ballons perdus pendant la descente, tirs de la tête et buts de la tête par match.

**Attributs :** aucun rôle nouveau (Decisions, Vision pour le choix ; First Touch et la loi de réception existante pour le contrôle de la poitrine).

**Constantes :** aucune nouvelle prévue ; toute constante qui apparaîtrait est proposée au propriétaire avant le code.

**Blocked by :** `43h` (livré). **Bloque :** rien. **À articuler avec :** `15c3` (tête au but), `15c4` (remise et passe de la tête).

**Status:** livré (01/12/2026), validé expert + QC (réserve A1 acceptée par le propriétaire)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code (boucle des contacts, place du receveur) | 30 min |
| Développement | 45 min |
| Tests unitaires et comportementaux | 25 min |
| Intégration et vérifications | 25 min |
| **Total (travail effectif)** | **2 h 05** |

Confiance : moyenne. Hypothèses : le contact suivant dans la tranche corps passe par le chemin de réception existant sans réécriture ; la place du receveur se règle dans le point de réception d'un ballon aérien. Temps machine, non compté : deux bancs de 50 matchs (environ 10 min chacun), un relevé de 50 matchs (environ 6 min), suite complète (environ 2 à 5 min), PC.

## Acceptance criteria

- [x] Scène : attaquant seul sous un centre à hauteur de tête, à 20 m du but : il ne le touche pas de la tête et le contrôle à la poitrine ; même scène avec un défenseur au duel : geste de la tête, jamais d'amorti (`tests/test_v2engine_laisser_descendre.py`)
- [x] Plus aucun contrôle dans la tranche tête pour un joueur de champ (tests ; banc : réceptions de la tête environ − 11,9 par match, à zéro)
- [x] Série de 50 matchs appariés (PC) : part des gestes de la tête et de « laisser descendre » à la première tête d'attaquant après un centre ; buts sur centre et tirs de la tête par match relevés — indicateurs globaux dans le bruit **sauf les buts** (+ 0,73 par match sur 100 matchs), réserve acceptée par le propriétaire le 01/12/2026 (« clôturons le 43i »)
- [x] Rayon des attributs conforme à `docs/CARTE_ATTRIBUTS_V2.md`, sans double comptage (aucun attribut touché)
- [x] Déterminisme à graine fixée ; suite complète au compte attendu (3 872 passés, 5 ignorés, PC) ; durée réelle relevée (clôture)

## Comments

**Implémentation (01/12/2026, PC).** Branche `claude/v2-realisme-43i`, partie de `main` (`46ce0ce`). Aucune constante nouvelle.
- `v2engine/ball_state.py` : `let_drop`, joueurs qui laissent descendre le ballon ; vidé au premier contact (`match._clear_aerial`, appelé par `_ground` et au premier contact au sol).
- `v2engine/match.py` : dans la boucle des contacts, le geste de la tête se choisit avant le contact (après le duel aérien) ; seul sous le ballon (ni adversaire qui le dispute, ni adversaire sous lui) et amorti choisi : il ne touche pas le ballon, il entre dans `let_drop` et le contact passe au suivant ; disputé : `_header_choice(..., cushion=False)`, toujours un geste de la tête. `_contact_ceiling` : plafond à la poitrine pour un joueur de `let_drop` ; le contrôle se fait alors dans la tranche corps, par la loi de réception existante.
- `v2engine/decision.py` : `choose_action(..., cushion)` et `header_options(..., cushion)` ; sans amorti, plus d'option au pied et le dégagement est offert partout (dernier recours).
- `v2engine/anticipation.py` (`receiving_point`) et `v2engine/cerveau.py` (rôle « ballon aérien ») : un joueur de `let_drop` se place sous le point où le ballon passe à hauteur de poitrine, même sur un ballon qu'il prendrait de la tête.
- `scripts/mesure_centres.py` : issue du « laisser descendre » (contrôlé par lui, pris par un coéquipier, pris par l'adversaire), tirs de la tête par match et buts de la tête (part des buts), toutes situations.
- Tests : `tests/test_v2engine_laisser_descendre.py` (5 cas : seul à 20 m, il laisse descendre puis contrôle à la poitrine ; disputé, toujours un geste de la tête, faute aérienne comprise ; options sans amorti ; plafond et point de réception à la poitrine ; fin au premier contact) ; `tests/test_mesure_centres.py` (issue du laisser descendre, tirs et buts de la tête). Tests existants adaptés à la règle, sans changer ce qu'ils vérifient : `test_v2_portee.py` (portée jugée par un geste de la tête imposé ; tranche tête vue au « laisser descendre », plus de réception de la tête), `test_v2_point_attaque_aerien.py` (contact dans la tranche tête vu à la décision de laisser descendre), `test_v2engine_geste_tete.py` (« laisse descendre » compté à la place de l'amorti, seuils inchangés). Aucun test supprimé ni désélectionné.
- Suite complète (PC, en parallèle, 2 min 05) : 3 872 passés, 5 ignorés (NLG) ; 3 867 + 5 cas. Déterminisme : match 3, 15 min, deux exécutions, même empreinte (`57d2f24fca01816d…`).

**Première mesure (01/12/2026, PC, 50 matchs ; `43i-centres-apres-v1.txt`, `43i-comparaison-v1.txt`) : défaut de dernier recours.** Disputé, le dégagement était offert partout ; dans la moitié adverse, il visait un point à 30 m ramené sur la ligne de but adverse et valait donc le danger du but : 30 % des premières têtes d'attaquant sur centre finissaient en dégagement. Corrigé (sans constante) : dégagement seulement dans sa moitié ; disputé hors de sa moitié sans tir ni remise à portée, le geste de la tête le moins mauvais sans limite de distance ; dégagement en filet de sécurité seulement si aucun geste n'existe. Test `test_without_cushion_only_header_gestures_and_no_clearance_in_the_opponent_half`. Suite : 3 872 passés, 5 ignorés ; déterminisme : même empreinte (`037f11e421aefa58…`).

**Mesure après correction (PC, 19 processus).** « Avant » : `main` à `46ce0ce` (worktree), relevé par le script actuel ; matchs 0 à 49 (`43i-banc-avant.txt`, `43i-centres-avant.txt`, comparaison `43i-comparaison.txt`) et réplication indépendante 50 à 99 (`43i-banc-avant-b.txt`, `43i-banc-apres-b.txt`, `43i-comparaison-b.txt`).

| Relevé des centres (matchs 0 à 49) | Avant | Après | Repère réel |
|---|---|---|---|
| Première tête d'attaquant : tir / remise / amorti (laisser descendre) / dégagement | 35,4 / 8,0 / 56,6 / 0 % | **53,0 / 22,2 / 24,8 / 0 %** | — |
| Laisser descendre : contrôlé par lui / coéquipier / adversaire | — | 51,7 / 20,7 / 27,6 % | — |
| Tirs de la tête par match | 0,86 | **1,68** | environ 4 |
| Buts de la tête (part des buts) | 4,4 % | 5,9 % | 11 à 14 % |
| Centres par équipe et par match | 5,39 | 4,95 | environ 12 |
| Centres réussis (relevé : premier contrôle par l'équipe du centreur) | 26,9 % | 28,3 % | 18 à 24 % |
| Centres suivis d'un tir en 5 s | — | 18,0 % | — |
| Buts sur centre (part des buts) | 6,5 % | 6,2 % | environ 13 % |

| Banc (écart après − avant [IC 95 %]) | Matchs 0 à 49 | Matchs 50 à 99 |
|---|---|---|
| Réceptions de la tête par match | environ − 11,9 (première mesure) | — |
| Réceptions à la poitrine (tranche corps) par match | + 3,36 [+ 2,59 ; + 4,13] | + 2,20 [+ 1,36 ; + 3,04] |
| Dégagements de la tête par match | + 2,42 [+ 1,63 ; + 3,21] | + 2,90 [+ 2,01 ; + 3,79] |
| Buts par match | **+ 0,96 [+ 0,07 ; + 1,85]** | + 0,50 [− 0,26 ; + 1,26] |
| Buts en transition (15 s ou moins après la récupération), par match | + 0,44 [− 0,12 ; + 1,00] | + 0,40 [− 0,09 ; + 0,89] |
| Centres réussis (définition du banc) | − 0,066 [− 0,116 ; − 0,016] | − 0,075 [− 0,127 ; − 0,023] |
| Centres par équipe | − 0,44 [− 1,04 ; + 0,16] | − 0,23 [− 0,77 ; + 0,31] |
| Tirs par équipe, conversion, tirs cadrés, hors-jeu | non significatifs | non significatifs |

**Lecture.** Le geste est corrigé (plus de contrôle de la tête, tir de la tête 35 → 53 % au premier contact, tirs de la tête par match presque doublés, encore loin du repère). Les centres réussis du banc baissent mécaniquement : un geste de la tête (tir, remise) n'est pas une réception, alors que l'ancien amorti en était une ; le relevé (premier porteur de l'équipe du centreur) monte au contraire de 26,9 à 28,3 %. **Buts par match : + 0,73 sur les 100 matchs réunis** (environ [+ 0,14 ; + 1,32], significatif), dont environ + 0,4 en transition dans les deux séries ; la tête n'en explique qu'environ + 0,15. Pistes, non vérifiées : en duel, plus d'amorti pour les défenseurs, qui dégagent davantage (+ 2,4 à + 2,9 par match), droit devant, souvent dans l'axe (sujet du `15d`, remarque du propriétaire du 01/12/2026) ; ballons perdus quand l'attaquant laisse descendre (27,6 %). Le moteur marque déjà environ 5,5 buts par match (repère réel environ 2,7) : critère « indicateurs globaux dans le bruit » non tenu pour les buts ; décision du propriétaire demandée.

**Origine des buts (01/12/2026, PC, demande du propriétaire « Cherche la cause »).** Script de diagnostic en lecture seule `.scratch/v2-realisme/mesures/43i-origine-buts.py` (100 matchs, graines d'audit 0 à 99 ; « avant » : worktree de `46ce0ce`) : pour chaque but, dernière perte de l'équipe qui encaisse dans les 15 s (journal du match, `trace.events`), classée selon l'événement qui la cause ; dégagements et remises de la tête reconnus par la trace des têtes (même joueur, même instant). Sorties : `43i-origine-buts-avant.txt`, `43i-origine-buts-apres.txt`. Par match :

| Origine du but | Avant | Après | Écart |
|---|---|---|---|
| Buts | 5,43 | 6,16 | **+ 0,73** |
| Passe au pied interceptée (ordinaire) | 1,01 | 1,36 | **+ 0,35** |
| Sans perte de l'équipe qui encaisse dans les 15 s (attaque placée) | 3,39 | 3,63 | + 0,24 |
| Sortie de but interceptée | 0,13 | 0,17 | + 0,04 |
| Remise de la tête interceptée (dans sa moitié) | 0,00 | 0,04 | + 0,04 |
| Relance longue interceptée | 0,45 | 0,49 | + 0,04 |
| Dégagement de la tête perdu | 0,03 | 0,01 | − 0,02 |
| Ballon perdu après « laisser descendre » (avant : après l'amorti de la tête) | 0,02 | 0,02 | 0 |

Volumes : dégagements de la tête 1,39 → 4,27 par match (dans l'axe 1,12 → 2,36), remises de la tête 5,27 → 9,41, « laisser descendre » (avant : amortis de la tête) 11,99 → 6,34.

**Lecture.** Les pistes envisagées sont écartées : ni les dégagements (même dans l'axe), ni le « laisser descendre », ni les remises de la tête ne mènent directement aux buts en plus (+ 0,02 à eux trois). Les buts en plus viennent de passes au pied interceptées (+ 0,35) et d'attaques placées (+ 0,24, où entrent les buts de la tête, environ + 0,15). Effet indirect : le jeu aérien change (près de 3 dégagements et 4 remises de la tête de plus par match, des contrôles à la poitrine au lieu de la tête), ce qui modifie les débuts de possession ; le maillon exact (séquence entre le geste de la tête et la passe interceptée) n'est pas établi.

**Revue de clôture, passage 1 (01/12/2026).** Expert : APPROVED_WITH_RESERVATIONS. A1 [réserve] : buts + 0,73 par match (déjà acceptée par le propriétaire). A2 [réserve] : dernier recours en duel élargi au tir de la tête jusqu'à 30 m (portée de tir de `evaluate_options`) et à la remise sans limite. A3, A4 [facultatif] : branche `TETE_AMORTI` devenue inatteignable, transmission conditionnelle de `cushion`. Décision du propriétaire sur A2 : « Corrige A2 ».

**Correction de A2 (01/12/2026, PC).** `decision.header_options` : en duel hors de sa moitié, sans tir ni remise à portée, dernier recours = la remise de la tête la moins mauvaise, sans limite de distance ; jamais de tir de la tête au-delà de `HEADER_SHOT_RANGE_M` ; filet de sécurité (dégagement) seulement sans aucun geste. Test : en duel à 20 m, coéquipier à 25 m : remise vers lui, jamais un tir. `scripts/mesure_centres.py` : tirs de la tête par distance au but (moins de 16 m, 16 m et plus). Suite : 3 872 passés, 5 ignorés ; déterminisme : même empreinte (`037f11e421aefa58…`, cas rare non rencontré dans ce match).

**Série de contrôle après correction (PC, matchs 0 à 49, « avant » rejoué sur `46ce0ce` ; `43i-banc-avant.txt`, `43i-banc-apres.txt`, `43i-comparaison.txt`, `43i-centres-apres.txt` remplacent les versions précédentes).** Tirs de la tête à 16 m ou plus : **0** par match. Première tête d'attaquant sur centre : tir 53,0 %, remise 22,2 %, laisser descendre 23,1 %, dégagement 1,7 % (dans sa moitié ou filet de sécurité). Laisser descendre : contrôlé par lui 55,6 %, coéquipier 14,8 %, adversaire 29,6 %. Tirs de la tête 1,38 par match, buts de la tête 5,7 % des buts, buts sur centre 6,0 %, centres réussis (relevé) 27,7 %. Banc : réceptions à la poitrine + 3,36 [+ 2,63 ; + 4,09] ; dégagements de la tête + 2,19 [+ 1,61 ; + 2,77] ; **buts par match + 1,18 [+ 0,35 ; + 2,01]** (réserve A1) ; buts en transition + 0,48 [− 0,05 ; + 1,02] ; centres réussis (banc) − 0,073 (mécanique) ; tirs, conversion, hors-jeu, centres par équipe non significatifs.

**Revue de clôture, passage 2 (01/12/2026).** Expert : APPROVED_WITH_RESERVATIONS (A2 corrigée et confirmée par la mesure ; reste A1). Facultatif : A3 branche `TETE_AMORTI` inatteignable, A4 transmission conditionnelle de `cushion`, A5 volume des remises de la tête de plus de 20 m non mesuré (à reprendre au `15c4`). QC : VALIDÉ. **Réserve A1 acceptée par le propriétaire au chiffre après correction (+ 1,18 but par match sur les matchs 0 à 49) : « J'accepte A1 on va faire le diagnostic pour trouver des pistes pour le corriger ».**

Clôture journalisée : VALIDÉ (expert APPROVED_WITH_RESERVATIONS, réserve A1 acceptée ; QC VALIDÉ).

**Durée réelle (01/12/2026).** Analyse 30 min, développement 60 min (dont les corrections du dernier recours et de A2), tests 45 min (tests existants adaptés à la nouvelle règle), intégration et vérifications 90 min (quatre séries, diagnostic de l'origine des buts demandé par le propriétaire, deux passages d'expert et de QC) : **3 h 45** contre 2 h 05 estimées, soit + 80 %. Causes : défaut du dernier recours trouvé à la première mesure (correction et nouvelle série), recherche de la cause de la hausse des buts (demande du propriétaire, environ 45 min), correction de la réserve A2 (environ 20 min et une série). Sans elles, environ 2 h 15. Durée non chronométrée, estimée après coup. Temps machine, hors total : environ 10 bancs ou relevés de 50 matchs et deux relevés de l'origine des buts (100 + 100 matchs), plusieurs suites complètes (2 min chacune).

**Décision du propriétaire (01/12/2026) :** « clôturons le 43i » : clôture avec la hausse des buts (+ 0,73 par match sur 100 matchs, indirecte, surtout sur passes au pied interceptées) en réserve acceptée ; piste du propriétaire pour la suite : relances dangereuses et dribbles risqués des défenseurs et du gardien (« un côté kamikaze avec le ballon »), à rapprocher de la hausse des buts sur passe interceptée.
