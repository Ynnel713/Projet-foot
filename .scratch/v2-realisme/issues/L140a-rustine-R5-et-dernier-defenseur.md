# L140a: Rustine R5 et exception du dernier défenseur (L94) : diagnostic, puis retrait ou réécriture

**Status:** livré (14/12/2026), validé expert + QC (réserves A1 et A2 acceptées par le propriétaire) ; phase 0, ordre 8 (`L136`), premier des trois tickets du `L140` découpé.

**Origine :** `L140`, découpé au lancement sur décision du propriétaire du 14/12/2026 (« GO, découpe et lance le L140a ») : un ticket par rustine (`L140a` R5, `L140b` R9, `L140c` R10). Ce ticket couvre les deux exceptions par poste du `L94` : R5 `carry_loss_point` (audit du `L115`) et l'exception du dernier défenseur `carry_mode`, rattachée au `L140` par la décision P6 du `L139a` (14/12/2026, « GO — rattacher au L140, pas de ticket séparé »).

**Classification :** systémique (chacune masque une cause d'une autre couche : le prix de la perte et le risque de la conduite libre). **Critère d'arrêt** (relu le 14/12/2026 sur décision du propriétaire, « oui, inscris les deux », après la règle « Aucune rustine » de `CLAUDE.md`) : le retour du **défaut d'origine** (gardien ou central qui prend des risques balle au pied, pertes et buts encaissés qui en découlent, y compris dans la porte A) n'arrête pas le ticket : il est mesuré et documenté comme point de départ du ticket qui corrigera la cause (prudence du porteur selon le coût de la perte, tous postes). Une **incohérence nouvelle**, sans rapport avec le défaut d'origine (leçon `L111` : un défaut déplacé vers un autre comportement), arrête le ticket et revient au propriétaire.

**What to build :**
1. **Diagnostic sans code moteur** : pour chaque règle, la cause qu'elle masquait existe-t-elle encore, et dans quelle couche ; son poids aujourd'hui en match (essai de retrait par une sonde hors dépôt, moteur inchangé, critères déclarés avant la série).
2. **Proposition au propriétaire**, règle par règle : retrait, réécriture à la cause, ou maintien motivé.
3. **Correctif choisi**, avec sa série avant/après (100 matchs, PC) et les gardes de la porte A ; si une règle demande plus d'un correctif, ticket enfant en phase 0.

**Règles concernées (code, base `main` à `9353cc5`) :**
- R5 : `v2engine/decision.py`, `carry_loss_point` : la conduite du gardien dont le point visé sort de sa surface compte sa perte au centre de son propre but (« but vide »). Appelée dans `dribble_options`.
- Exception du dernier défenseur : `v2engine/decision.py`, `carry_mode` : le défenseur central, dernier joueur de champ de son équipe dans sa moitié, juge ses conduites et ses gestes du duel avec les poids `CONSERVATION`. Appelée dans `evaluate_options` et `choose_action`.

**Blocked by :** `L139` (livré par `L139a` et `L139b`). **Bloque :** `L141`.

## Estimation

| Poste | Durée |
|---|---|
| Diagnostic (lecture, sonde, critères, lecture de la mesure) | 1 h |
| Correctif et tests | 1 h |
| Rapport | 30 min |
| Clôture | 1 h 20 |
| **Total** | **3 h 50** |

Confiance : faible (un retrait peut faire apparaître le défaut ailleurs ; chaque proposition attend la décision du propriétaire). Temps machine à part : sonde de diagnostic, trois séries de 100 matchs (environ 40 min, PC) ; une série avant/après par règle modifiée (environ 20 min la paire) ; porte A ; suite complète (environ 4 min).

## Acceptance criteria

- [x] Diagnostic de R5 et de `carry_mode` : cause d'origine présente ou non, couche de la cause, poids en match (critères déclarés avant la série)
- [x] Proposition au propriétaire par règle, décision datée citée dans ce ticket
- [x] Correctif choisi, série avant/après (100 matchs, PC), porte A verte ; critère d'arrêt relu (défaut d'origine accepté, aucune incohérence nouvelle)
- [x] Témoins (règle 4) : buts, tirs et face-à-face lus au rapport
- [x] Registre `docs/REGISTRE_COUCHES_V2.md` mis à jour si un comportement change
- [x] Déterminisme à graine fixée (deux exécutions, PC) ; suite complète passée (PC, en parallèle, 6 min : 4 471 passés, 5 ignorés NLG)

## Comments
- 14/12/2026, création par découpage du `L140` (décision du propriétaire du 14/12/2026). Branche `claude/v2-realisme-L140a`, créée depuis `main` à `9353cc5`.
- 14/12/2026, contexte et orientation du propriétaire (à transmettre à Fred s'il est consulté) : « ces rustines ont été créées car j'ai constaté beaucoup de cas de gardiens kamikazes qui prenaient régulièrement des risques incensés et irréalistes (on ne voit jamais ça dans le vrai foot). Mais si ces rustines provoque des incohérences supprimons les et on corrigera plus tard ce défaut proprement ». Lecture : le symptôme d'origine (gardien qui sort balle au pied et la perd) est un défaut réel à ne pas oublier ; une rustine incohérente se retire, et la correction propre (prix de la perte qui sait si le but est gardé) va dans un ticket à ranger ; la proposition reste soumise au propriétaire avant tout retrait.
- 14/12/2026, principe posé par le propriétaire (à discuter « en temps voulu » avec les experts, hors de ce ticket) : « cela ne concerne pas que les gardiens, meme un défenseur central qui porte le ballon tentera rarement d'éliminer un attaquant adverse par le dribble à moins d'etre sûr de lui. Le but n'est pourtant pas vide derrière lui mais en général plus la perte de balle peut être couteuse et plus les décisions du porteur sont safe, ce que je ne vois pas actuellement dans simulafoot ». Lecture : la prudence du porteur doit croître avec le coût de la perte, pour tous les postes ; c'est la correction propre dont R5 et `carry_mode` sont des réécritures locales. Lien : `L97` (phase 4, cause commune à tous les postes). À reporter dans le ticket qui portera cette correction, à créer et à ranger au rapport de ce ticket.

### Diagnostic : lecture du code (14/12/2026, base `9353cc5`)

**R5 (`carry_loss_point`).** Le `L94` a trouvé trois causes aux sorties du gardien balle au pied (9,8 conduites par match visant hors de sa surface, 24 buts encaissés en 100 matchs dans les 15 s après une perte du gardien) : (1) la conduite libre presque sans risque (`FREE_TOUCH_SHARE` = 0,1 : sans adversaire à 5 m, un dixième du risque au contact) ; (2) le prix de la perte lu sur la grille xT (`danger.loss_cost`), qui suppose un gardien dans son but : elle ne sait pas que le but est vide ; (3) l'erreur de perception, plus grande que l'écart de valeur entre passe et conduite. R5 corrige la cause (2) pour la seule conduite du gardien. Les trois causes sont toujours dans le code : `FREE_TOUCH_SHARE` vaut 0,1 (`decision.py`), `loss_cost` lit la grille sans savoir où est le gardien (`danger.py`), et la perception n'a pas changé (dernier changement de `v2engine/` : `L133`). La couche de la cause est le **prix de la perte** : `loss_cost` ignore la place du gardien pour **tout** porteur (un central qui perd le ballon, gardien sorti, paie le même prix qu'avec un but gardé). R5 en est une réécriture locale, pour un seul poste et une seule option (la passe du gardien hors de sa surface, son tir, ses gestes n'en ont pas), ce qui en fait une rustine au sens du `L115`. Le `L115` concluait : garder (effet réel, option rare), refaire dans le ticket du prix de la perte après `L105`.

**`carry_mode`.** Elle visait les centraux qui portent trop le ballon (`L94`, volet centraux). Effet mesuré au `L94` presque nul (part de conduite des centraux 27,1 % → 26,0 % ; gestes dans leur tiers 0,74 → 0,52 par match), parce que les poids `CONSERVATION` pèsent la perte et que la perte en conduite libre paraît presque impossible (cause (1) ci-dessus). Le volet centraux a été reporté au `L97` (phase 4), dont la cause probable est commune à tous les postes. Exception par poste, sans attribut, sans effet mesuré : candidate au retrait, à confirmer par la mesure d'aujourd'hui.

**Règle voisine non listée :** le `L94` a aussi interdit au gardien les gestes du duel hors de sa surface (`_duel_gesture_options`), et posé deux règles de réception (délai, marche jusqu'au bord de la surface). Elles ne sont pas dans l'inventaire du `L115` ni dans la décision P6 : hors de ce ticket, signalées au rapport.

### Mesure : critères déclarés avant la série (14/12/2026)

Sonde hors dépôt `.scratch/v2-realisme/mesures/L140a-sonde.py` : elle joue les 100 matchs de `scripts.diagnostic_prudence_defenseurs` (graines 0 à 99, PC) en trois variantes, moteur inchangé dans le dépôt, la règle neutralisée en mémoire dans les processus de la sonde : **base** ; **sans R5** (`carry_loss_point` rend la place du porteur, comme pour tout joueur) ; **sans `carry_mode`** (la transition de l'équipe pour tous). Aucun réglage de volume n'en découle (règle d'or) : il s'agit de savoir ce que pèse chaque règle aujourd'hui.

| Critère | Lecture |
|---|---|
| M1 : conduites du gardien visant hors de sa surface, base contre sans R5 | sans R5 au moins 3 fois la base : R5 porte encore l'effet, la cause (2) est active ; moins de 1,5 fois : R5 n'a plus d'effet (une autre couche l'a absorbée) |
| M2 : buts encaissés dans les 15 s après une perte du gardien (total) et passes en l'air du gardien, base contre sans R5 | témoins du report (leçon `L111`), lus sans seuil |
| M3 : part de conduite des centraux et gestes dans leur tiers, base contre sans `carry_mode` | écart de la part de conduite inférieur à 1 point et gestes dans les intervalles de confiance : règle sans effet mesurable |
| M4 : buts encaissés après une perte d'un central (total), base contre sans `carry_mode` | témoin, sans seuil (A1 du `L94`) |
| Témoins de la règle 4 (buts, tirs) | lus, sans seuil ; mesurés à la série avant/après du correctif |

Une alerte se rejoue sur les graines 100 à 199 avant toute proposition (`docs/agents/portes.md`).

### Mesure : résultats (14/12/2026, PC, graines 0 à 99, base `9353cc5`)

Fichiers : `.scratch/v2-realisme/mesures/L140a-{base,sans_r5,sans_carry_mode}-100.{log,json}`. Durée : 22 min par série (environ 12 min prévues : la sonde du `L94` relève chaque décision, plus lente que `bench_series`).

| Par match (deux équipes) | base | sans R5 | sans `carry_mode` |
|---|---|---|---|
| GK : conduites visant hors de sa surface | 0,46 | **11,42** | 0,37 |
| GK : part de conduite des décisions | 8,9 % | 31,7 % | 8,8 % |
| GK : pertes en conduite ou geste | 0,31 | 1,40 | 0,26 |
| GK : buts encaissés dans les 15 s après une perte (total, 100 matchs) | 7 | **38** | 7 |
| GK : passes en l'air, part de ses passes | 19,4 % | 15,4 % | 20,1 % |
| DC : part de conduite des décisions | 24,9 % | 25,5 % | 25,8 % |
| DC : gestes dans son tiers | 0,70 | 0,70 | 0,81 |
| DC : pertes en conduite ou geste | 9,33 | 10,62 | 10,34 |
| DC : buts encaissés dans les 15 s après une perte (total) | 10 | 4 | 12 |

Lecture selon les critères déclarés :
- **M1** : sans R5, 25 fois plus de conduites du gardien hors de sa surface (seuil : 3 fois). R5 porte tout l'effet ; la cause (2) (le prix de la perte ignore le but vide) est active, aucune autre couche ne l'a absorbée.
- **M2** : sans R5, 38 buts encaissés après une perte du gardien contre 7 (niveau d'avant le `L94` : 24) ; le gardien joue moins long. Les buts encaissés après une perte d'un central baissent (10 → 4) : R5 reporte une partie du risque du gardien vers les centraux (réserve A1 du `L94`, confirmée dans l'autre sens).
- **M3** : sans `carry_mode`, part de conduite des centraux + 0,9 point (seuil : 1 point), gestes dans leur tiers 0,70 → 0,81 par match. Règle sans effet mesurable, de justesse sur la part de conduite.
- **M4** : 10 → 12 buts après une perte d'un central, dans le bruit d'un si petit compte.

Conclusion du diagnostic : les deux règles sont des rustines au sens de `CLAUDE.md` (« Aucune rustine », 14/12/2026) : exceptions par poste, sans attribut, posées là où le défaut se voit (la conduite du gardien, celle du dernier défenseur) et non là où il naît (le prix de la perte et le risque de la conduite libre, communs à tous les porteurs). R5 masque un défaut réel et fort (gardien kamikaze) ; `carry_mode` ne masque presque rien.

### Correctif (14/12/2026)

Décision du propriétaire du 14/12/2026 : « GO, retire les deux ». Fred non consulté : question tranchée par la règle écrite « Aucune rustine » (`CLAUDE.md`, 14/12/2026).

- `v2engine/decision.py` : `carry_loss_point` et `carry_mode` retirées ; la conduite compte sa perte à la place du porteur (`holder.position`), pour tout porteur ; conduites et gestes du duel pèsent avec la transition de l'équipe (`mode`), sans exception par poste. Aucune constante nouvelle ni retirée.
- Hors périmètre, inchangées : interdiction des gestes du duel du gardien hors de sa surface (`_duel_gesture_options`), délai de réception et marche du gardien jusqu'au bord de sa surface (`L94`).
- `tests/test_v2engine_gardien_prudent.py` : les deux tests des règles retirées réécrits pour prouver leur absence (perte comptée à la place du porteur, gardien ou central ; le dernier défenseur décide comme un milieu défensif à la même place et aux mêmes notes, en transition neutre et en contre-attaque) ; les deux scènes du `L94` gardées, seuils ramenés au niveau d'avant le `L94` (défaut d'origine accepté, garde de non-aggravation) : gardien hors de sa surface 6,25 % (seuil 7 %), central pressé 31 % de conduites (seuil 33 %).
- `docs/REGISTRE_COUCHES_V2.md`, section 5 : ligne du choix du porteur mise à jour (prix de la perte à la place du porteur pour tout porteur ; `L94`, `L140a`).

### Série avant/après : critères déclarés avant la série (14/12/2026, 15 h 19)

Références (avant) : moteur de `main` à `9353cc5`, identique au moteur du `L133` (`git diff df42ca3 HEAD -- v2engine` vide ; `scripts/` : seule `sonde_trace_sans_ballon.py` a changé, au `L130`). Banc : `mesures/L133-apres-100.json` ; porte A : `L133-apres-suivi-100`, `L133-apres-bloc-100`, trace `L130-main-trace-100` (sonde corrigée, moteur `main` avec le `L133`), ligne info `L117-apres-100`. Sonde du `L94` : `mesures/L140a-base-100`. Après : mêmes relevés sur la branche, PC, graines 0 à 99.

- **Critères du banc** (`bench_series --comparer --criteres`, fichier `mesures/L140a-criteres.txt`, sha256 `04f2441cd1d3d6760b8631c85695cd7488246f1268cc0a01f31283dfa6665d4e`) : buts par match, tirs par équipe, face-à-face (témoins de la règle 4) ; buts de l'adversaire dans les 15 s d'une perte dans son tiers défensif et pertes dans son tiers défensif (défaut d'origine attendu en hausse : il ne déclenche pas l'arrêt) ; ballons aériens de relance longue (report du jeu long du gardien, attendu en baisse) ; possession d'équipe. Les autres indicateurs passent le contrôle des fausses découvertes (`L115a`).
- **Sonde du `L94`** (`L140a-sonde.py base` sur la branche) : attendu l'équivalent des variantes « sans R5 » et « sans `carry_mode` » réunies (gardien hors de sa surface environ 11 par match, buts après une perte du gardien environ 38 en 100 matchs) ; un écart franc à cette attente serait une incohérence à expliquer.
- **Porte A** (`scripts.porte A`) : une ligne qui passe au rouge ou en alerte et qui ne s'explique pas par le défaut d'origine (pertes et buts du gardien ou du central, jeu long du gardien) est une **incohérence nouvelle** : arrêt et retour au propriétaire (critère d'arrêt). Une alerte se rejoue sur les graines 100 à 199.

### Résultats après le correctif (14/12/2026, PC, graines 0 à 99)

**Banc** (`mesures/L140a-comparaison.log`, `L133-apres-100` contre `L140a-apres-100`) : critères déclarés : buts − 0,01 ± 0,66, tirs par équipe − 0,20 ± 0,66, face-à-face + 0,27 ± 0,88, possession + 0,07 ± 0,32 s, pertes dans son tiers − 0,20 ± 0,82 : dans le bruit ; buts de l'adversaire dans les 15 s d'une perte dans son tiers + 0,19 ± 0,24 (hausse attendue, non significative) ; ballons aériens de relance longue **− 1,09 ± 0,70** par match (significatif, attendu : le gardien conduit au lieu de jouer long). Autres indicateurs : 3 611 testés, 251 significatifs bruts (environ 7 %), **1** après contrôle des fausses découvertes : joueurs de champ à moins de 10 m du ballon, équipe avec ballon dans son tiers défensif, 2,230 → 2,171 (− 2,7 %, dans une bande de 5 %) : lu comme le défaut d'origine (le gardien porte le ballon seul, loin de ses défenseurs), pas comme une incohérence nouvelle.

**Porte A** (`mesures/L140a-porte-a.log`) : **25 lignes vertes sur 25, 0 rouge, 0 alerte** ; lignes info de la dette du `L117` (course rapide MC − 1,4 %, MDC − 2,7 %) dans la bande. Ligne 11, buts en transition : + 7,7 % (p = 0,36, non significatif).

**Sonde du `L94`** (`mesures/L140a-apres-diag-100`) : gardien : conduites visant hors de sa surface 0,46 → 11,14 par match, part de conduite 8,9 % → 32,6 %, buts encaissés après une perte du gardien 7 → 31 (100 matchs), passes en l'air 19,4 % → 15,7 % ; centraux : part de conduite 24,9 % → 26,0 %, buts après une perte 10 → 5. Conforme à l'attente déclarée (somme des deux variantes du diagnostic) : aucune incohérence.

**Tests** : `test_v2engine_gardien_prudent.py` adapté (voir « Correctif ») ; `tests/test_sonde_figes.py` : graine 0 → 7 pour le contrôle de la sonde des figés (la graine 0 n'a plus de figé en 45 min après le retrait, la comparaison devenait 0 = 0 ; graines 0 à 7 : 0, 2, 4, 1, 2, 3, 3, 6 figés ; ligne 5 de la porte A verte sur 100 matchs). Suite complète (PC, en parallèle, 6 min) : 4 471 passés, 5 ignorés (tests NLG), `mesures/L140a-suite.txt`.

**Déterminisme** (PC) : 20 matchs rejoués (sonde du `L94`, graines 0 à 19) : mêmes empreintes que la série `L140a-apres-diag-100`.

**Témoins de la règle 4** : buts, tirs et face-à-face dans le bruit.

**Verdict au critère d'arrêt** : le défaut d'origine revient (gardien kamikaze), comme attendu et accepté ; aucune incohérence nouvelle. Le ticket continue vers la clôture.

### Clôture, passage 1 (14/12/2026)

- Expert : APPROVED_WITH_RESERVATIONS (empreinte `9dba5b84…`). QC : VALIDÉ (réserves non bloquantes : registre et documents hors diff, contrôlés par la présence de la mention `L140a` ; déterminisme et suite déclarés par le ticket).
- **A1 (réserve)** : le ticket qui corrige la cause n'existe pas. Acceptée par le propriétaire le 14/12/2026 : « oui, j'accepte A1 ». Fait : `L148` (prudence du porteur selon le coût de la perte, tous postes, diagnostic), rangé en phase 4, à la fin, avant `L144` (règle 2 : un ticket créé en cours de route va à la fin de sa phase ; lien `L97`).
- **A2 (réserve)** : leçon du correctif annulé absente de `docs/agents/revision-feuille-de-route.md`, section 9. Acceptée par le propriétaire le 14/12/2026 : « oui, j'accepte A2 ». Fait : ligne `L94` ajoutée à la section 9.
- **A3 (facultative)** : appliquée : phrase du propriétaire qui fonde la règle « Aucune rustine » (14/12/2026) : « sommes nous d'accord que pour avoir un moteur qualitatif, cohérent et réaliste les rustines ne doivent pas être prises en compte? [...] ce n'est pas grave du tout, c'est le moteur final qui m'importe, pas celui au moment t » ; puis « oui, inscris les deux » (règle dans `CLAUDE.md` et critère d'arrêt relu). **A4 (facultative)** : docstring « à resserrer par ce ticket » de `test_keeper_free_plays_his_centre_back_rather_than_carrying_out` : à lire « par le ticket de la cause » (`L148`) ; non appliquée (elle rouvrirait la revue), à reprendre au `L148`.
- Hors périmètre, à surveiller (expert) : buts en transition + 7,7 % (porte A, ligne 11, non significatif) à relire à la porte 0 (`L141`) ; règles du `L94` restées (gestes du duel du gardien, réception et marche) : relecture au `L148`.
- Décision de clôture journalisée : VALIDÉ (expert APPROVED_WITH_RESERVATIONS, réserves acceptées ; QC VALIDÉ ; base `9353cc5`, empreinte `9dba5b84…`). Classification systémique : fusion dans `main` après la porte 0 (`L141`), sur GO du propriétaire.
- Durée réelle : environ 3 h 10 pour 3 h 50 estimées (− 17 %) : diagnostic 1 h, correctif et tests 1 h (dont le test des figés), rapport 30 min, clôture 40 min (relevés de la porte A repris du `L133`, aucune série « avant » à rejouer). Temps machine à part : diagnostic trois séries de 22 min, banc 19 min, porte A (trace 25, suivi 27, bloc 22 min), sonde du `L94` après 20 min, déterminisme 5 min, deux suites complètes (6 min chacune), soit environ 3 h 20 (séries de la sonde du `L94` plus lentes que prévu : 22 min au lieu de 12).
