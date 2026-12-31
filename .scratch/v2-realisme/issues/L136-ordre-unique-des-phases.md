# L136: Ordre unique des phases et garde-fous automatiques (ticket méthode, aucun code moteur)

**Status:** livré (13/12/2026), validé expert + QC (réserve A1 acceptée par le propriétaire : « Accepter A1 ») ; **remplacé le 31/12/2026 par `docs/FEUILLE_DE_ROUTE.md`** (DEC-366)

**Origine :** demande du propriétaire du 13/12/2026 : doubles comptages et codes empilés du début du projet à ne plus reproduire ; garde-fous réels, Fred faillible, expert « intraitable » ; trop de buts (« les équipes défendent mal, de manière passive et laxiste ») ; « Une équipe devrait apprendre à bien défendre avant de savoir bien attaquer » ; « Les mouvements collectifs (bloc équipe, placement, pressing coordonné, alignements) devraient à mon sens être prioritaire sur tous les chantiers (tickets) liés à des joueurs précis » ; « Au final il devrait donc y avoir un ordre unique, auquel on ne dérogerait plus car fixé avec des règles. » Proposition de Claude (six phases, quatre règles, garde-fous) acceptée le 13/12/2026 : « oui rédige le et prends en compte ce qui a été fait dans l'autre session » (l'autre session : clôture du `L132` sans correction, création des `L134` et `L135`, fusion dans `main` `fa240d2`).

**Classification :** systémique (méthode de travail) ; aucun code moteur. **Critère d'arrêt :** toute modification de `v2engine/` demandée par ce ticket : arrêt.

**Base lue :** `main` `fa240d2`. Documents : `docs/agents/revision-feuille-de-route.md`, `docs/agents/portes.md`, `docs/PLAN_V2.md`, `L115` (audit des rustines), `L112`, `L112b`, `tickets-restants-2026.xlsx` (onglet « Lots restants »). Code : recherche des rustines du `L115` dans `v2engine/`.

## Estimation

| Poste | Durée |
|---|---|
| Analyse (constat, rustines dans le code, buts sur 16 séries, dépendances des lots) | 45 min |
| Rédaction (ce ticket, 8 tickets créés) | 1 h |
| Intégration (`CLAUDE.md`, agent `expert`, portes, feuille de route, plan, tickets touchés, tableau) | 45 min |
| **Total** | **2 h 30** |

**Durée réelle** : environ 3 h 10 (analyse 45 min, rédaction 1 h, intégration 45 min, correction après le REJECTED de l'expert et second passage 40 min) pour 2 h 30 estimées : + 27 %. Cause : contrôle des dépendances fait sur le tableau et non sur les fiches, corrigé après le premier passage de l'expert.

Confiance : moyenne. Temps machine : aucun (pas de série, pas de suite : aucun code ne change). Clôture allégée (mesure seule au sens de `CLAUDE.md` : aucun fichier de `v2engine/`).

## Acceptance criteria

- [x] Constat chiffré : état de l'assainissement (rustines présentes dans le code), buts et tirs contre le réel
- [x] Six phases, chaque lot moteur ouvert rangé dans une seule phase, dépendances (« Attend ») respectées, exceptions nommées
- [x] Quatre règles d'ordre écrites dans `CLAUDE.md`
- [x] Garde-fous : refus automatiques de l'expert (`.claude/agents/expert.md`), relecture des décisions de Fred, format des questions au propriétaire (`CLAUDE.md`)
- [x] Tickets créés pour tout travail nouveau (`L137` à `L144`) ; portes de phase nommées
- [x] Portes : `L122` (porte B) remplacée ; exception `L49` / `L50` levée ; `portes.md` à jour
- [x] `docs/PLAN_V2.md`, `docs/agents/revision-feuille-de-route.md`, tableau des tickets restants à jour
- [x] Aucun fichier de `v2engine/` modifié

---

## 1. Constat (13/12/2026, PC)

### 1.1 Assainissement : fait pour le joueur sans ballon, pas pour le reste

Rustines de l'audit du `L115` (section 1.2), recherchées dans `v2engine/` le 13/12/2026 :

| # | Rustine | Dans le code ? | Par quel ticket |
|---|---|---|---|
| R1 | marge de 0,3 s par rôle (`HOLD_MARGIN_S`, `CHASER_HOLD_MARGIN_S`) | **non** (0 occurrence) | `L117` |
| R2 | point tenu (`held_point`, `HOLD_MEMORY_S`) | **non** | `L119` |
| R5 | prix de la conduite du gardien (`carry_loss_point`) | **oui** (2) | — |
| R9 | marge pendant le vol de la passe (`pass_anchor`) | **oui** (6) | — |
| R10 | repasser 3 m derrière le ballon après une perte dans son camp (`RETURN_BEHIND_M`) | **oui** (3) | — (le `L105` ne l'a pas réabsorbée) |
| R6 | tables de coupe des passes (`46` à `48`) | non relue (le `L115` l'a retirée de l'inventaire « tant qu'elle ne l'est pas ») | — |

Calibrations précoces sur des volumes (R3 allure calme du retour, R4 fatigue, R7 forme du bloc réglée sur les tirs, R8 `FOLLOW_CATCH_UP` « PROVISOIRE ») : toujours là, à reprendre à `L80` à `L82`, comme décidé au `L115`.

Doubles comptages : Teamwork / Work Rate corrigé (`L128`) ; placement de construction en tout ou rien corrigé (`L133`). Dettes ouvertes : tableau des dettes de `portes.md` (figés, coulissement, sauts de ligne, course rapide, volume + 5,8 %, arrêts 3b, ligne 4).

**Ce qui n'a jamais été audité** : les audits `L112` et `L112b` ne couvrent que le déplacement sans ballon (équipe qui défend, puis équipe en possession hors porteur). La décision du porteur, les duels, la passe, le tir et le gardien n'ont pas eu d'inventaire des couches.

### 1.2 Buts : stables pendant tout l'assainissement, plus du double du réel

Banc, 100 matchs, graines 0 à 99, PC (`*-apres-100.json`) :

| Série | Buts par match | Tirs par équipe | Face-à-face du gardien par match |
|---|---|---|---|
| `L98` | 6,28 | 18,86 | 57,2 |
| `L116` | 6,48 | 19,60 | 58,6 |
| `L119` | 6,43 | 19,28 | 56,5 |
| `L105` | 6,54 | 19,71 | 61,5 |
| `L128` | 6,30 | 19,45 | 60,2 |
| `L133` | **6,44** | **19,59** | **61,4** |

Football réel (ordre de grandeur, ligues majeures) : environ 2,7 buts par match, 12 à 13 tirs par équipe, conversion d'environ 10 à 11 % (moteur : 16 %). L'assainissement rend les joueurs plus propres ; il ne fait pas mieux défendre l'équipe. **Les buts ne sont pas une cible** (règle d'or) : ils deviennent un témoin obligatoire (règle 4) ; la correction passe par un diagnostic de leur origine (`L143`), puis par les comportements défensifs.

## 2. Les six phases (ordre unique)

**Depuis le 30/12/2026 (DEC-354), cet ordre est indicatif** : une analyse d'ensemble précède chaque chantier et un défaut en amont passe d'abord. Hors de cette liste : `L206` puis `L207` (phase 4, retirés le 30/12/2026, DEC-361, remis au `L208` le 31/12/2026, DEC-364). Les portes ne changent pas.

Une phase ne démarre que lorsque la porte de la précédente est verte. Dans une phase, l'ordre suit les dépendances (« Attend »), puis l'importance (colonne « Importance » du tableau) ; plusieurs lots sur une même ligne se font dans l'ordre où ils sont cités. Les lots d'écran, de mise en scène et d'outillage hors moteur restent hors de cet ordre (aucun code de `v2engine/`) ; les lots d'après la calibration suivent `L82`, inchangés.

### Phase 0 — Assainissement (porte 0 : `L141`, « moteur sain »)

| Ordre | Lot | Contenu |
|---|---|---|
| 1 | `L137` (créé) | registre « une couche par comportement » et son test automatique |
| 2 | `L138` (créé) | test automatique « attribut 99 contre 11 » contre la carte des attributs |
| 3 | `L130` | ligne 4 de la porte A sans étiquette (outillage) |
| 4 | `L127` | test de scène du `L105`, départ arrêté (outillage) |
| 5 | `L135` | diagnostic des changements de sens de la place (mesure seule) |
| 6a | `L138a` (créé) | échantillon du test « attribut 99 contre 11 » et classement des paires (mesure seule) ; passé en tête au `L134`, qu'il bloque (règle 2) |
| 6b | `L138b` (créé) | repli après la perte : l'allure pour le seul Work Rate, Teamwork retiré (DEC-035, correctif) ; règle 2 |
| 6c | `L138c` (créé) | tenir sa place sans ballon : pas de sprint décidé (Q3 du `L138a`, correctif) ; règle 2 |
| 6b0 | `L138d` (créé) | lignes rares de la table des paires prouvées par une scène dédiée (outillage, DEC-037) ; passé en tête au `L138b`, qu'il bloque (règle 2) |
| 6 | `L134` | zone morte d'arrivée sur une cible mobile (contrat à écrire) |
| 7 | `L139` (créé), découpé le 14/12/2026 en `L139a` puis `L139b` | audit 2 : porteur et passe, relecture de R6 (`L139a`) ; duels, tir, gardien (`L139b`) |
| 8 | `L140` (créé), découpé le 14/12/2026 en `L140a`, `L140b` puis `L140c` | rustines restantes : R5 et exception du dernier défenseur (`L140a`), R9 (`L140b`), R10 (`L140c`) : diagnostic, puis retrait ou réécriture, une par une |
| 8a | `L145`, `L146`, `L147` (créés le 14/12/2026) | diagnostics du `L139b` : ballon pris au contact, faute au tacle, définition du face-à-face (règle 2) |
| 8b | `L151`, `L153` (créés le 15/12/2026) | correctifs décidés par le propriétaire : le tacle seul prend le ballon au contact (DEC-045) ; face-à-face à ligne libre et pression nulle (DEC-047) ; règle 2 |
| 8c | `L156` (créé le 15/12/2026) | retrait de la rustine P3 (`LANE_CLOSED_DROP`) : le porteur redécide une fois sur ce qu'il voit après sa rotation (Q-L141a, DEC-054) ; règle 2 |
| 9 | `L141` (créé) | **porte 0** : zéro rustine active (hors calibrations précoces, renvoyées à `L80`), tests de `L137` et `L138` verts, porte A rejouée, dettes relues |

### Phase 1 — Structure d'équipe et collectif (porte 1 : `L142`)

| Ordre | Lot | Contenu |
|---|---|---|
| 1 | `L51` | défense centrale : sauts de place et profondeur tenue |
| 2 | `L53` | posture du défenseur et piège du hors-jeu (alignement, montée de la ligne) |
| 3 | `L96` | côté faible en défense |
| 3b | `L163` (créé le 17/12/2026) | temps d'arrivée d'un joueur en mouvement ou déjà sur place (diagnostic puis une seule grandeur) ; bloque `L08c` (DEC-075 ; règle 2, en tête du lot car il le bloque) |
| 4 | `L08c`, `L08d`, `L08b` | pressing coordonné par les décisions des joueurs (style Pressing) ; ordre interne `L08c` -> `L08d` -> `L08b` (DEC-073, 17/12/2026) |
| 5 | `L44` | pressing et solutions de passe ; contacts entre coéquipiers |
| 5b | `L160` (créé le 17/12/2026) | lecture du renversement par le côté faible, conditionnel (point 3 du `L96`, DEC-070 ; règle 2) |
| 5c | `L162` (créé le 17/12/2026) | diagnostic du côté faible en longueur (ailier haut, milieu du côté faible), né de la clôture sans correction du `L96` (règle 2) |
| 5d | `L166` (créé le 17/12/2026) | diagnostic des demi-tours du gardien en sortie (réserve A1 de l'expert au `L163` ; règle 2) |
| 6 | `L142` (créé) | **porte 1** : structure (compacité, alignement, coulissement, pressing suivi) |

### Phase 2 — Défense (porte 2 : `L54`)

| Ordre | Lot | Contenu |
|---|---|---|
| 1 | `L143` (créé) | **diagnostic « d'où viennent les buts »** (mesure seule), en premier : il range les lots suivants par poids |
| 2 | `L20` | marquage dos au but et cadrage en un contre un |
| 3 | `L23` | ballon disputé au sol et plafond d'engagement |
| 4 | `L52` | centre en retrait et trou au milieu |
| 5 | `L99` | passes qui traversent le bloc (diagnostic d'abord) |
| 6 | `L93` | interception déviée et dégagement du pied |
| 7 | `L65` | arbitre : ce qu'il voit et gravité de la faute (défendre sans faute ; prérequis de `L106`) |
| 8 | `L55` | physique de la tête (prérequis de `L57` et `L56`) |
| 9 | `L57` | dégagement de la tête et seconds ballons |
| 9b | `L152` (créé le 15/12/2026) | faute au tacle liée à l'issue du duel (DEC-046, décision du propriétaire) ; règle 2 |
| 10 | `L149` (créé) | engagement des attributions défensives sans événement du ballon (diagnostic ; `L140b`, retrait de R9 ; règle 2) |
| 10b | `L150` (créé) | place côté but après une perte : qui revient derrière le ballon (diagnostic ; `L140c`, retrait de R10 ; règle 2) |
| 10c | `L164` (créé le 17/12/2026) | interception, point de rencontre et ballon libre sur le temps d'arrivée commun (`L163`, DEC-076 ; règle 2) |
| 11 | `L54` | **porte 2** : validation de la défense |

### Phase 3 — Gardien (porte 3 : `L106`)

| Ordre | Lot | Contenu |
|---|---|---|
| 1 | `L101` | gardien sur balle en profondeur |
| 2 | `L100a1` | face-à-face : engagement du gardien |
| 3 | `L100b` | face-à-face : fermeture d'angle |
| 4 | `L100c` | face-à-face : options de l'attaquant (le face-à-face est traité d'un bloc) |
| 4b | `L100e` (créé le 27/12/2026, DEC-311 ; clos sans code gardé le 28/12/2026, DEC-316, repris par le `L25`) | face-à-face : duel de l'attaquant avec le gardien (même motif que la ligne 4 : le face-à-face est traité d'un bloc) |
| 5 | `L56`, découpé le 28/12/2026 en `L56a` puis `L56b` | tête au but (`L56a`, clos sans code gardé, DEC-318 ; repris à la clôture du `L39`, avant le `L58`) ; tête du gardien hors de sa surface (`L56b`) |
| 5a | `L155` (créé le 15/12/2026) | diagnostic : gardien qui hésite au face-à-face et gardien en mouvement au tir (DEC-052, décision du propriétaire) ; règle 2 |
| 6 | `L106` | **porte 3** : validation des face-à-face (jouée le 28/12/2026, rouge ; DEC-325) |
| 7 | `L203` (créé le 28/12/2026) | contrôle court de la ligne 2, mesure seule (DEC-325) |
| 8 | `L204` (créé le 28/12/2026) | point de réception au vrai contact (D-126 soldée) ; phase 4 ouverte le 28/12/2026 par dérogation du propriétaire (DEC-325, DEC-327) |

### Phase 4 — Attaque : collectif d'abord, puis technique (porte 4 : `L144`)

**Depuis le 29/12/2026 (DEC-340, propriétaire : « A ») : le chantier « circuits de jeu » passe avant tout le reste, dans cet ordre : jugement du passeur (`L190e`, clos sans code le 29/12/2026 ; début revu par la DEC-345 : `L27a`, clos sans code gardé le 30/12/2026, puis la règle du passeur, `L190f`, refusée à blanc le 30/12/2026, D-142 ; venue au ballon, `L27b`, rouverte une fois par le propriétaire (DEC-349), refusée à blanc le même jour ; la largeur, D-141, reste en dette, DEC-347), passe et va (`L48a`, arrêté avant tout code le 30/12/2026, DEC-352), reste du `L27`, dédoublement (`L48`), `L167`, `L39` avec `L161`, `L157`, `L46`, `L47`, `L72`. Le reste du tableau suit, inchangé.** Ordre du 28/12/2026 (DEC-321, avis de Fred ; bloc « cœur du jeu » décidé par le propriétaire). Il remplace l'ordre du 13/12/2026 et ses ajouts. Sortis du tableau : `L95` et `L97` (fondus dans le `L148`, livré en phase 2), `L16` et `L26` (retirés, DEC-098), `L17c` et `L77` (après la calibration, DEC-082).

| Ordre | Lot | Contenu |
|---|---|---|
| 0 | `methode/ATT-02c` (`ATT-02c1` et `ATT-02c2`, faits le 29/12/2026, DEC-328, DEC-329), diagnostic du `L202`, `COUV-01` | mesures sans code moteur, sur le même moteur (DEC-280, DEC-320) ; `COUV-01` attend le GO du propriétaire |
| 1 | `L202` (créé le 28/12/2026 ; clos sans code le 29/12/2026, DEC-330) | ligne défensive alignée, piège du hors-jeu (D-87, reste en dette) ; en tête de la phase par dérogation du propriétaire (DEC-320) |
| 2 | `L205` (créé et fait le 29/12/2026, DEC-331) | ballon libre qui entre dans le but : un but ; joueurs à portée servis avant la ligne (D-107, D-108 soldées ; DEC-323) |
| 3 | `L45` (clos sans code le 29/12/2026 après son diagnostic `L45a`, DEC-332) | **début du bloc « cœur du jeu »** ; espaces candidats et soutien en angle |
| 4 | `L190` (créé le 21/12/2026 ; commence par la mesure `L190a`, DEC-332) | valeur de la passe vers un receveur libre : ailier ou latéral seul (DEC-221) |
| 5 | `L48` | dédoublement et passe et va |
| 6 | `L167` (créé le 17/12/2026) | point de réception aérien : instant exact rejeté par un arrondi (A4 de l'expert au `L163`, DEC-077 ; règle 2) |
| 7 | `L39` | centres : erreur continue et variété |
| 8 | `L157` (créé le 15/12/2026) | redécision après la rotation sur ce qu'il voit, clés de jugement continues (repli (B) du `L156`, DEC-056 et DEC-057 ; règle 2) |
| 9 | `L46` | décrochage et dézonage |
| 10 | `L47` | fixer un défenseur et contre-appel |
| 11 | `L27` | contrôle imparfait et contrôle orienté |
| 12 | `L72` | **fin du bloc** ; remis avant la calibration ; surcharges et profils individuels |
| 13 | « aller au bout de sa course », puis « largeur de la forme » (à créer à la reprise) | demi-tours, relais de rôle, coulissement ; après le bloc (propriétaire, 28/12/2026, DEC-321) |
| 14 | `L150` | qui revient derrière le ballon après une perte ; avancé de l'après-calibration (DEC-323) |
| 15 | `L21` | protection du ballon et pression cumulée |
| 16 | `L41`, fiche `33` seule | lignes de passe qui vont s'ouvrir ou se fermer ; reprise (propriétaire, 28/12/2026, DEC-321) |
| 17 | recalage unique du risque de passe (à créer à la reprise) | K1 et D-50 ; critère de la DEC-265 ; relu après le `L31` et à la porte 4 |
| 18 | `L11` | tempo : lecture du pressing et tempo du porteur |
| 19 | `L165` (créé le 17/12/2026) | attaque sur le temps d'arrivée commun ; marges de course (`REACTION_S`, `DRIBBLE_MARGIN_S`, `THROUGH_RACE_MARGIN_S`) à leur cause (`L163`, DEC-076 ; règle 2) |
| 20 | `L40d` | réception de la passe d'anticipation |
| 21 | `L40c` | passe lobée |
| 22 | `L161` (créé le 17/12/2026) | renversement appuyé ou en l'air (complément de DEC-070 au `L96` ; règle 2) |
| 23 | `L28` | contrôle aérien et prise de balle en course |
| 24 | `L24` | se retourner au contact et jeu dos au but |
| 25 | `L25` | feinte et changement de rythme |
| 26 | `v2-modele-de-frappe/01` (créé le 27/12/2026) | cadrage du modèle de frappe, tirs et passes (DEC-309) |
| 26b | `L30` | tir de première intention |
| 26c | `L31` | volée et passe selon l'arrivée du ballon ; avancé le 27/12/2026 (DEC-309, dérogation) |
| 26d | `L32` | puissance de frappe et course du tireur |
| 26e | `L83`, partie pied (`04a`) | pied fort et pied faible ; avancé le 27/12/2026 (DEC-309, dérogation) ; les postes naturels (`04b`) restent après la calibration |
| 26f | `L84` | frappe placée, forte, enroulée, piqué ; avancé le 27/12/2026 (DEC-309, dérogation) |
| 27 | « dégagement » (à créer à la reprise) | D-61, D-80 (DEC-265) |
| 28 | reprise de la tête au but (à créer à la clôture du `L39`) | D-122 (DEC-318, DEC-319) |
| 29 | `L58` | gardien dans les airs et validation du jeu aérien (**exception de dépendance** : attend `L39`, centres) ; reporté le 17/12/2026 (DEC-082), remis à cette place et complété le 27/12/2026 (DEC-307) ; première partie : arrêt du gardien sur tir (propriétaire, 28/12/2026, « Option 1 », DEC-319) |
| 30 | `L49` | validation des combinaisons, mesure ; remis avant la porte 4 (propriétaire, 28/12/2026, DEC-321) |
| 31 | `L144` (créé) | **porte 4** : attaque (remplace la porte B, `L122`) |

### Phase 5 — Match complet, puis calibration (porte 5 : `L124`, porte D)

| Ordre | Lot | Contenu |
|---|---|---|
| 1 | `L59`, `L60`, `L103`, `L61` | coups de pied arrêtés |
| 2 | `L75` | gestes préférés (**exception de dépendance** : attend `L61`, corners) |
| 3 | `L66` | fautes de contact au duel |
| 4 | `L70`, `L73` | fatigue, limites connues et score |
| 5 | `L09`, `L10`, `L12`, `L13`, `L78` | styles d'équipe et gestion du score |
| 6 | `SJ05` à `SJ12` | styles de joueurs |
| 7 | `L50` | allure continue, validation de la physique |
| 8 | `L124` | **porte 5** (porte D) : entrée en calibration |
| 9 | `L80`, `L81`, `L82` | calibration (volumes, tactique, buts) ; reprise de R3, R4, R7, R8 |

### Après la calibration (hors des six phases, décision du propriétaire du 09/12/2026)

Lots du moteur d'importance 3, repoussés après la calibration (tableau, « Synthèse ») : « les lots du moteur d'importance 3 (L06, L100a2, L102, L31, L34, L62, L63, L64, L67, L68, L69, L71, L74, L76, L79) passent après la calibration ; les lots du moteur qui les attendaient ne les attendent plus (L106 mesure les face-à-face sans faute du gardien jusqu'au L100a2, comme sans lob jusqu'au L100d ; L49, L75 et L77 sans volée, coup franc centré ni gestes techniques) ». `L100d` (lob du gardien) est rangé avec eux dans le tableau, comme la citation l'indique. Ces 16 lots, et les lots d'après la calibration existants (`L83` à `L92`), suivent `L82` ; ils ne sont dans aucune phase et ne démarrent pas avant (règle 1). Exceptions du 27/12/2026 (DEC-309) : `L31`, `L83` (partie pied) et `L84` passent en phase 4.

**Dépendances levées par cette décision**, que les fiches citent encore : `L106` → `L100a2`, `L100d`, `L68` ; `L49` → `L31` ; `L77` → `L31`, `L76` ; `L75` → `L64` ; `L80` → `L79`. La porte 3 (`L106`) mesure les face-à-face sans faute du gardien ni lob ; la porte 4 (`L144`) mesure la technique sans volée ni gestes techniques.

**Lots découpés cités par les fiches à la place de leurs enfants** : `L08` (→ `L08a` livré ; `L08b`, `L08c`, `L08d` en phase 1), `L17` (→ `L17a`, `L17b` livrés ; `L17c` en phase 4), `L38` (→ `L38a`, `L38b` livrés), `L40` (→ `L40a`, `L40b` livrés ; `L40c`, `L40d` en phase 4), `L43` (→ `L43a`, `L43b` livrés).

**Contrôle mécanique** (13/12/2026, script de la revue) : tous les lots ouverts de `L01` à `L135` sont dans une phase, dans la liste d'après la calibration ou découpés ; pour chaque lot placé, chaque lot de son « Blocked by » est livré, placé avant lui, ou dans la liste des dépendances levées ci-dessus.

**Lot déjà commencé hors de sa phase** : `SJ05` (styles des centraux), code sur la branche `claude/v2-styles-joueurs-05` (`ab8f130`), non fusionné. Suspendu : la branche est gardée et le lot reprend en phase 5. Toute reprise plus tôt demande une dérogation (règle 3).

## 3. Les quatre règles d'ordre (écrites dans `CLAUDE.md`)

1. **Un lot appartient à une seule phase** (ou à la liste d'après la calibration). Aucun lot ne démarre tant que la porte de la phase précédente n'est pas verte ; un lot qui n'est rangé nulle part ne démarre pas avant d'avoir été rangé.
2. **Un ticket créé en cours de route** (sous-ticket, réserve d'expert, diagnostic) entre dans **sa** phase, ajouté à la fin de cette phase, avant sa porte ; jamais en tête, sauf s'il bloque le ticket en cours.
3. **Dérogation** seulement sur décision écrite et datée du propriétaire, citée dans le ticket, valable pour ce seul ticket.
4. **Buts, tirs et face-à-face : témoins obligatoires** dans le rapport de chaque ticket des phases 1 et 2 (jamais une cible avant `L80`). S'ils ne baissent pas à la fin de la phase 2 (porte 2), diagnostic avant d'ouvrir la phase 3 ; la baisse attendue ne justifie jamais un réglage de volume (refus automatique 3 de l'expert).

## 4. Garde-fous

- **Une seule couche par comportement** (`L137`) : registre de qui décide de chaque comportement (revenir à sa place, presser, marquer, couvrir…) ; un test automatique échoue si une seconde fonction modifie le même comportement sans être inscrite. Un ticket qui ajoute une seconde couche est refusé.
- **Anti double comptage automatique** (`L138`) : pour chaque attribut, effet mesuré à 99 contre 11 sur des scènes fixes, comparé aux effets déclarés de `docs/CARTE_ATTRIBUTS_V2.md` ; un effet non déclaré fait échouer le test.
- **Expert intraitable** (`.claude/agents/expert.md`, section « Refus automatiques ») : `REJECTED` sans discussion si le ticket ajoute une marge, une exception ou une constante sans attribut ni repère réel ; une seconde couche sur un comportement ; un réglage qui vise un volume avant `L80` ; un attribut lu pour un effet déjà calculé ailleurs. Une décision du propriétaire citée et datée lève le refus. Chaque décision de Fred est relue en une phrase : crée-t-elle une couche ou une lecture d'attribut de plus ?
- **Questions au propriétaire** : toujours avec l'effet concret à l'écran (ce que fera le joueur), l'avis de Fred, et **ce qui se passe si Fred se trompe** ; jamais en termes de code.

## 5. Changements des portes

- Porte A (`L121`) : verte, inchangée.
- Porte B (`L122`, duels et technique) : **remplacée** par les portes 2 (`L54`) et 4 (`L144`), parce qu'elle mêlait défense (`L20`, `L23`) et attaque (`L27`, `L30`…).
- Porte D (`L124`) : devient la porte 5 ; elle attend la porte 4 (`L144`) au lieu de `L122`.
- Exception du 10/12/2026 (« `L49` et `L50` n'attendent pas la porte B ») : **levée**, chaque lot est dans sa phase.
- Contrat de chaque nouvelle porte (métriques et seuils) : écrit dans son ticket et dans `portes.md` avant sa série, soumis au propriétaire, comme pour la porte A.

## Comments

- 13/12/2026, clôture : expert passage 1 REJECTED (A1 et A2 bloquants : 14 lots d'importance 3 non rangés, dépendances levées le 09/12 non nommées ; A3 réserve, Blocked by du `L124` ; A4 facultatif, règle 4), corrigés (liste d'après la calibration et dépendances levées nommées, lots découpés, contrôle mécanique, règle 1 complétée, `L124` et règle 4) ; expert passage 2 APPROVED_WITH_RESERVATIONS (A1 réserve : `L41` placé avant `L40c` et `L40d` ; A2 facultatif, ligne du `L124` dans `PLAN_V2.md`, corrigée ; A3 facultatif, faux positif du script de contrôle) ; QC VALIDÉ aux deux passages. **Réserve A1 acceptée par le propriétaire le 13/12/2026 : « Accepter A1 »** ; appliquée : `L40c` et `L40d` placés avant `L41` en phase 4.
- 13/12/2026, commit bloqué par le contrôle d'intégrité (`.claude/agents/expert.md` est un fichier surveillé) ; empreinte de référence mise à jour (`integrite.ps1 -Action MettreAJour`, seule celle de `expert.md` change) avec l'autorisation du propriétaire : « Oui, autorise » ; `.claude/qc/empreintes.json` ajouté aux fichiers revus ; expert passage 3 APPROVED, QC VALIDÉ.
- 13/12/2026, Claude : rédaction après l'accord du propriétaire ; `L132` (clos sans correction, `b23e135`) et ses suites `L134`, `L135` intégrés en phase 0.
- 13/12/2026, Claude : `L138a` ajouté à la phase 0 avant le `L134` (règle 2 : créé en cours de route, il bloque le ticket en cours ; le test du `L138` ne passait sur `main` que par son échantillon), décision du propriétaire « A, ouvre le L138a » (DEC-033).
- 13/12/2026, Claude : `L138b` ajouté à la phase 0 (correctif né du `L138a`, critère d'arrêt (a) de DEC-034 ; décision du propriétaire « Q0 oui, comme Fred », DEC-035).
- 13/12/2026, Claude : `L138c` ajouté à la phase 0 (réponse du propriétaire à Q3 du `L138a`).
- 13/12/2026, Claude : `L138d` ajouté à la phase 0 avant le `L138b` (règle 2 : créé en cours de route, il bloque le ticket en cours), décision du propriétaire (Q2 du `L138b` : « A : ticket d'outillage », DEC-037).
- 15/12/2026, Claude : `L154` ajouté à la phase 0, avant le `L141` (diagnostic né du `L151`, mesure M1 non tenue), décision du propriétaire du 15/12/2026 sur Q-L151b : « Clore, diagnostic en phase 0 (Recommandé) ».
- 15/12/2026, Claude : `L156` ajouté à la phase 0, avant le `L141` (règle 2 : retrait de la rustine P3, exigé par le critère (1) du contrat de la porte 0), décision du propriétaire « Ok avec Fred » (Q-L141a, DEC-054).
- 15/12/2026 (session du `L156`) : `L157` ajouté en fin de phase 4, avant `L144` (règle 2) : repli (B) du `L156` (DEC-056, « B ») et lecture de ses témoins (DEC-057, « Oui j'accepte »).
- 17/12/2026 (session du `L96`) : `L160` ajouté en fin de phase 1, avant `L142` (règle 2 : point 3 du `L96` sorti, décision du propriétaire « Oui, ticket à part », DEC-070) ; `L161` ajouté en fin de phase 4, avant `L144` (règle 2 : renversement trop lent du moteur, décision du propriétaire « Plafond 30 m/s (Recommandé) », complément de DEC-070).
- 17/12/2026 (session du `L96`) : `L96` clos sans correction ; `L162` ajouté en fin de phase 1, avant `L142` (règle 2), décision du propriétaire « (a) Retirer et clore (Recommandé) » ; `L160` attend le `L162`.
- 17/12/2026 (session du `L08b`) : ordre interne du lot inversé, `L08c` puis `L08d` puis `L08b` (DEC-073, décision du propriétaire « GO conditionnel. Ordre L08c → L08d → L08b ; dose 15 % budget styles sur la seule décision d’engagement ; pas de hauteur de bloc liée au style ; marge 1 s notée pour vérification. Aucun buff, aucun attribut nouveau. ») ; `defense.PRESS_ZONE_MARGIN_S` (1 s, sans origine trouvée) notée pour vérification, à ranger.
- 17/12/2026 (session du `L08c`) : `L163` créé et rangé devant le lot `L08b-d` (règle 2 : il bloque le `L08c`, suspendu), décision du propriétaire « GO, pause du L08c et correction du temps d'arrivée d'abord » (DEC-075).
- 17/12/2026 (session du `L163`) : `L164` ajouté en fin de phase 2, avant `L54`, et `L165` en fin de phase 4, avant `L144` (règle 2), décision du propriétaire « GO, calcul unique pour la défense et le gardien d'abord » (DEC-076).
- 17/12/2026 (clôture du `L163`) : `L166` ajouté en fin de phase 1, avant `L142` (règle 2, réserve A1 acceptée : « GO, j'accepte la réserve A1, clôture le L163 ») ; `L167` ajouté en fin de phase 4, avant `L144` (règle 2, A4 de l'expert).
- 27/12/2026 (session du `L100c`) : chantier `v2-modele-de-frappe` créé, `01` rangé en phase 4 après `L25` ; `L31`, `L83` (partie pied) et `L84` avancés d'après la calibration à la phase 4, dérogation du propriétaire : « Oui, crée le chantier modèle de frappe en phase 4 » (DEC-309).
