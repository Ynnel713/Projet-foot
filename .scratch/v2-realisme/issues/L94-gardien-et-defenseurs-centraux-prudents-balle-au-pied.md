# L94: Gardien et défenseurs centraux prudents balle au pied

**Lot créé le 08/12/2026** (remarques du propriétaire au visionnage d'un match, classées parmi les plus urgentes). Constat à l'écran (FC Porto - AS Roma, 2e minute) : le gardien de la Roma (Svilar) sort de sa surface balle au pied, conduit jusqu'au milieu de terrain, au contact de l'avant-centre et du meneur adverses, puis perd le ballon. Plus largement : gardiens et défenseurs centraux portent beaucoup trop le ballon et tentent des dribbles suicidaires au lieu de jouer la solution sûre.

**Cause probable, lue dans le code (08/12/2026), à confirmer par le diagnostic :**

- Toutes les conduites se jugent avec la même formule (`decision.option_value`, `dribble_options`), quel que soit le poste. Sans adversaire à 5 m, le risque de perte ne vaut qu'un dixième du risque au contact (`FREE_TOUCH_SHARE = 0.1`) : la chance de garder le ballon reste proche de 1, même pour un gardien à Dribbling faible. Chaque pas vers l'avant fait gagner un peu de danger, et rien ne rend la passe courte vers un coéquipier plus intéressante.
- La décision se reprend à chaque intervalle, sans mémoire : tant que le pas suivant est libre, le gardien continue. Quand l'adversaire arrive, il est déjà loin de son but. Le coût de la perte est compté là où il se trouve (`lost_at = holder.position`), pas là où il risque d'arriver.
- Aucune règle propre au gardien en conduite : `cerveau.py` traite à part son placement sans ballon (ticket 03a), pas ses choix balle au pied. Contournement et crochet (`take_on_options`, `hook_options`) lui sont ouverts comme à un attaquant.

**What to build :**

1. **Diagnostic d'abord (mesure, jeu inchangé)** : par poste (GK, DC, latéraux, milieux), sur 100 matchs : mètres conduits par possession, part des conduites qui sortent de sa zone (gardien hors de sa surface, central au-delà de la ligne médiane), dribbles tentés (contournement, crochet), pertes en conduite et buts encaissés dans les 15 s qui suivent. Repères réels à rechercher (conduites et dribbles des gardiens et des centraux par match).
2. **Prudence du dernier défenseur** : pour le gardien et les défenseurs centraux, la conduite et le dribble pèsent le coût d'une perte là où elle menacerait le but (la case où l'adversaire récupérerait, pas seulement la place actuelle), et la passe sûre vers un coéquipier libre passe devant dès qu'elle existe. Le gardien ne tente ni contournement ni crochet hors d'un face-à-face subi (adversaire déjà sur lui dans sa surface). Formule et constantes à proposer au propriétaire avant le code, si possible sans constante nouvelle (réutiliser le poids de perte de la conservation, `_TRANSITION_WEIGHTS`).
3. **Garde de zone** : un gardien ne conduit pas au-delà d'une distance de sa surface ; un central ne conduit pas en avant quand un adversaire peut lui couper la route avant le point visé. Bornes à proposer.
4. **Le profil reste visible** : un central à Dribbling, Composure et Flair élevés peut encore remonter le ballon dans l'espace libre (un central relanceur). La prudence dépend des notes (Decisions, Composure) et de l'espace, pas d'une interdiction. Style « relanceur » : lien avec `v2-styles-joueurs/05`.
5. **Sortie sous pression** : sans solution sûre et pressé, le ballon part loin (relance longue du `15a`, dégagement du pied du `L93`) plutôt qu'un dribble.

**Attributs :** Decisions (choisir la solution sûre), Composure (sang-froid sous pression), Dribbling et Flair (oser conduire), Kicking pour le gardien (relance longue). Rayons et règle anti double comptage : `docs/CARTE_ATTRIBUTS_V2.md`.

**Blocked by :** aucun lot ouvert.

**Lien :** `L93` (dégagement du pied, solution de secours sous pression), `L43` (jeu long des défenseurs après une récupération, `15c`), `v2-styles-joueurs/05` (central relanceur).

**Bloque :** `L80` (tout ce qui change le jeu passe avant la calibration, règle du propriétaire du 22/11/2026).

**Status:** livré (09/12/2026), validé expert + QC (réserves A1 à A3 acceptées ; volet centraux reporté au `L97`)

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 30 min |
| Diagnostic (mesure) | 30 min |
| Développement | 1 h |
| Tests | 30 min |
| Intégration et vérifications | 40 min |
| **Total** | **3 h 10** |

Confiance : moyenne. Hypothèse : la cause est la formule commune de la conduite, sans prudence liée au poste. Temps machine à part : série diagnostic de 100 matchs, puis série avant/après de 100 matchs (environ 10 min chacune, PC), suite complète.

## Acceptance criteria

- [x] Diagnostic par poste rapporté (100 matchs, PC), repères réels sourcés ou « non trouvé »
- [x] Formule et constantes validées par le propriétaire avant le code
- [x] Scène : gardien avec ballon, central libre à 12 m, aucun adversaire à 20 m : il joue le central, il ne conduit pas hors de sa surface
- [x] Scène : central pressé, sans solution courte sûre : relance longue ou dégagement, jamais un contournement dans son tiers
- [x] Scène : central à Dribbling, Composure et Flair élevés, espace libre devant lui : il peut encore conduire (profil visible)
- [x] (gardien) / [ ] (centraux, reporté au `L97`) En match (100 matchs, PC) : conduites du gardien hors de sa surface et dribbles des gardiens et des centraux en forte baisse (seuils posés au lancement, après le diagnostic) ; buts encaissés après une perte du dernier défenseur en baisse ; possession et buts dans le bruit ou écart expliqué
- [x] Déterminisme à graine fixée (deux exécutions, PC) ; suite complète passée

## Comments

**08/12/2026 — analyse (session application Claude, calcul de scène hors match, valeurs non comparables aux références PC) :**

- Cause confirmée sur deux scènes posées à la main (gardien Dribbling 35, Decisions 60 ; deux centraux libres à 12 m, un milieu à 20 m) via `evaluate_options` / `choose_action` :
  - gardien à 14 m de son but, adversaires à 25 m : passe au central 9,7 (x 10^-3), meilleure conduite 7,5 ; pourtant conduite choisie 16 % des décisions (2 000 tirages), 7 % à Decisions 85.
  - gardien à 30 m (cas Svilar), adversaires à 8 m : passe 11,0, conduite 10,9 ; conduite choisie 26 %.
- Trois causes : (1) conduite libre presque sans risque (garde 0,973 sur 1,5 s, `FREE_TOUCH_SHARE`), moins risquée qu'une passe courte ; (2) la perte se paie sur la grille xT, qui suppose un gardien dans son but (pas de but vide) ; (3) l'erreur de perception (environ 33 % de la meilleure valeur à Decisions 60) dépasse l'écart passe-conduite.
- Essai (monkeypatch, hors code) : conduite du gardien dont le point atteint sort de sa surface, perte comptée au coût d'une perte devant son but (`loss_cost` au centre du but) : conduite à 30 m 26 % -> 3 % ; dans sa surface 16 % -> 12 % (petites conduites latérales restantes).

**08/12/2026 — validé par le propriétaire :**

1. Gardien hors de sa surface = but vide : une conduite du gardien dont le point atteint sort de sa surface compte sa perte au coût d'une perte devant son propre but. Borne : la surface (géométrie existante), aucune constante nouvelle.
2. Le gardien ne tente ni contournement ni crochet, sauf adversaire déjà sur lui dans sa surface.
3. Centraux : rien de chiffré avant le diagnostic. Piste : dernier joueur de champ devant son but -> conduites et gestes jugés avec les poids `CONSERVATION` de `_TRANSITION_WEIGHTS` (existants). À proposer au propriétaire après le diagnostic.

Branche de travail : `claude/v2-realisme-L94` (créée depuis `main` à `ee05686`). Prochaine étape : script de diagnostic par poste, série de 100 matchs sur le PC (Windows, `--processus 19`).

**08-09/12/2026 — diagnostic par poste (100 matchs, PC, jeu inchangé ; `scripts/diagnostic_prudence_defenseurs.py`, `.scratch/v2-realisme/mesures/L94-diagnostic-100.log`) :**

| Par match (deux équipes) | GK | DC | LAT | MIL | ATT |
|---|---|---|---|---|---|
| part de conduite des décisions en jeu | 26,7 % | 27,1 % | 31,4 % | 28,8 % | 45,5 % |
| mètres conduits par possession | 10,2 | 5,97 | 6,01 | 5,38 | 6,31 |
| contournements + crochets | 1,20 | 4,63 | 6,64 | 11,77 | 12,14 |
| pertes en conduite ou geste | 1,07 | 11,08 | 10,53 | 19,44 | 34,18 |
| buts encaissés dans les 15 s après une telle perte (total, 100 matchs) | **24** | 3 | 7 | 8 | 2 |

Gardien : 9,8 conduites par match visant hors de sa surface, 177 m conduits hors de sa surface, 111 gestes du duel hors de sa surface. Centraux : 31,7 conduites par match visant au-delà de la ligne médiane, 0,74 geste par match dans leur tiers. Repères réels : non trouvés (recherche du 08/12/2026 : aucune moyenne publiée de conduites ou de dribbles tentés par gardien ou par central ; FBref ne donne que des valeurs individuelles, dont la définition a changé en février 2023).

Seuils posés après le diagnostic : conduites du gardien visant hors de sa surface au moins − 70 % ; gestes du gardien hors de sa surface : 0 ; buts encaissés après une perte du gardien au moins − 50 % ; possession et buts dans le bruit.

**08/12/2026 — décisions du propriétaire en cours de ticket (`AskUserQuestion`) :**

4. Centraux : « le prends tu en compte ? » ; règle du dernier défenseur codée (option recommandée). Après la première série (effet presque nul : 27,1 → 26,7 % de conduites), choix « Ticket dédié (Recommandé) » : `L97` créé (cause commune à tous les postes : conduite libre presque sans risque, bruit de perception).
5. Gardien qui reçoit le ballon au pied hors de sa surface : « Délai joueur de champ (Recommandé) » ; les 3,5 s du gardien (`_KEEPER_MIN_RECEPTION_S`) ne valent plus que ballon en main ou dans sa surface.
6. Gardien qui avance pendant sa réception (tout porteur avance au pas de contrôle vers le but adverse ; 3,5 s font une dizaine de mètres) : « Avance jusqu'au bord (Recommandé) » ; déjà hors de sa surface, il n'avance plus.

Puis (09/12/2026) : « Considère que je valide automatiquement toutes tes recommandations et les avis d'expert. Cherche un réalisme optimal ».

**09/12/2026 — implémenté :**

- `decision.carry_loss_point` : conduite du gardien dont le point atteint sort de sa surface, perte comptée au centre de son but (`loss_cost`). `decision.own_box`.
- `decision._duel_gesture_options` : le gardien ne tente ni contournement ni crochet hors de sa surface (dans sa surface, seulement face à un défenseur à portée du geste, `take_on_defender`).
- `decision.carry_mode` : central dernier joueur de champ de son équipe, dans sa moitié, conduites et gestes jugés avec les poids `CONSERVATION` (passes inchangées) ; appelé dans `evaluate_options` et `choose_action` (conduites perçues).
- `possession.reception_delay_s` : minimum gardien de 3,5 s ballon en main ou dans sa surface seulement.
- `cerveau.keeper_reception_target` : pendant sa réception, le gardien avance au pas jusqu'au bord de sa surface, pas au-delà.
- Aucune constante nouvelle. Tests : `tests/test_v2engine_gardien_prudent.py` (10 cas : point de perte, valeur, gestes, scène gardien-central, trois règles des centraux, réception), `tests/test_diagnostic_prudence_defenseurs.py` (3 cas, relevé sans effet sur le jeu), `tests/test_v2engine_rythme.py` adapté (gardien dans sa surface, hors de sa surface, ballon en main).
- Scènes (400 tirages) : gardien à 14 m, centraux libres à 12 m : conduites hors de sa surface 6 % → 0,25 % ; central pressé sans solution courte : aucun contournement ni crochet, conduites 31 % → 18 % ; central relanceur (85) : 33 % de conduites, plus qu'un central à 40 (28 %) ; gardien en réception : 20,0 m → 16,5 m de sa ligne.

**09/12/2026 — mesures (100 matchs, PC, graines du banc ; avant : worktree à `ee05686`) :**

| Gardien, par match (deux équipes) | avant | après |
|---|---|---|
| part de conduite des décisions | 26,7 % | 8,6 % |
| conduites visant hors de sa surface | 9,81 | 0,67 (− 93 %) |
| mètres conduits hors de sa surface | 177 | 18 |
| contournements + crochets | 1,20 | 0,06 ; hors de sa surface : 111 → 0 (total) |
| buts encaissés dans les 15 s après une perte du gardien (total) | 24 | 4 (− 83 %) |
| passes en l'air, part de ses passes | 11,5 % | 20,6 % |

Série générale (`bench_series`, `L94-comparaison-finale.log`) : buts + 0,30 ± 0,62 par match, possession + 0,03 ± 0,41 s, passes − 4,1 ± 13, pertes + 0,06 ± 4,3, buts de l'adversaire dans les 15 s d'une perte − 0,09 ± 0,35 : dans le bruit. Changements nets : relances longues en l'air + 2,3 ± 0,7 par match, conduites − 16,8 ± 17 intervalles par match, arrêts + 0,84 ± 0,73. 328 indicateurs signalés sur 3 916 (8 %, contre 5 % attendus au hasard).

Centraux : presque rien ne change (part de conduite 27,1 → 26,0 %, gestes dans leur tiers 0,74 → 0,52 par match). Buts encaissés après une perte d'un central : 3 → 14 (dont 3 de la même action, match 66). Le nombre de pertes est stable (11,1 → 10,7 par match), et le relevé par tiers (`.scratch/v2-realisme/mesures/L94-pertes-centraux-avant.log` et `-apres.log`, script `L94-pertes-centraux.py`) montre des pertes au contact dans leur tiers (adversaire à environ 1 m) devenues plus coûteuses (1 → 7 buts pour 181 → 151 pertes). Report du gardien vers le central : il conduit et perd moins, le ballon va au central sous pression. Toutes familles réunies, buts encaissés après une perte balle au pied : 44 → 32. Suivi au `L97`.

Déterminisme (PC) : deux exécutions de 8 matchs de 30 min, mêmes empreintes. Suite complète (PC, en parallèle) : 4 331 passés, 5 ignorés (NLG), 3 min 44.

Durée réelle : environ 4 h 15 (analyse 30, diagnostic 45, développement 1 h 15, tests 45, intégration et vérifications 1 h) contre 3 h 10 estimées (+ 34 %) : deux causes nouvelles trouvées en mesure (délai et marche du gardien pendant sa réception), une série de plus par décision, relevé des pertes des centraux. Temps machine hors total : diagnostic avant et trois fois après (≈ 13 min chacun), série avant et trois séries après (≈ 14 min chacune), relevé des pertes des centraux (≈ 26 min), deux suites complètes (≈ 3 min 45).

**09/12/2026 — clôture (`/valider-ticket-simulafoot`, passage 1) :** expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ ; clôture VALIDÉ.
- A1 (réserve) : risque reporté du gardien vers les centraux (buts après une perte d'un central 3 → 14, p ≈ 0,006) ; critère de sortie du `L97` : retour vers 3 à 7 sur 100 matchs (PC), même relevé par tiers.
- A2 (réserve) : scène du central pressé avec le gardien libre derrière lui ; la relance longue du central n'est pas vérifiée ; variante à écrire au `L97` (gardien marqué ou retiré, part de passes en l'air ou de dégagements).
- A3 (réserve) : arrêts + 0,84 ± 0,73 par match, xG neutre + 0,34 ± 0,35 : à suivre à la calibration `L80`.
- A4, A5 (facultatives) : `header_cushion` garde la transition de l'équipe ; preuve du profil relanceur à 1,5 σ.
- Réserves acceptées par le propriétaire (09/12/2026) : « Considère que je valide automatiquement toutes tes recommandations et les avis d'expert. Cherche un réalisme optimal ».
