# L115: Méthode : audit des rustines, P1 à P4 révisés, garde-fous (ticket méthode, aucun code moteur)

**Origine :** décision du propriétaire du 10/12/2026, après les échecs `L108c`, `L111` et `L98c` (correctifs locaux posés sur des problèmes systémiques) : virage de méthode. Ticket « méthode » : aucun code moteur ne change ; commits limités à la feuille de route, à l'outillage et à `CLAUDE.md`, après GO.

**What to build :** (1) audit des rustines, en lecture seule ; (2) plan P1 à P4 révisé ; (3) garde-fous légers chiffrés en temps ; (4) diff de `CLAUDE.md` proposé, non appliqué ; (5) arbitrage de Claude et du sous-agent `expert`, côte à côte.

**Base lue :** `main` `03448b8` (fusion du `L114`, seconde série A2 comprise). Code lu : `v2engine/bloc.py`, `defense.py`, `cerveau.py`, `decision.py` (constantes et règles citées) ; tickets `L94`, `L98`, `L98c`, `L108c`, `L109`, `L110`, `L111`, `L112`, `L112b`, `L113`, `L114`, `10m1`, `52b`, `57b`, `15e1`, `10d`, `11j`, `46` à `49`, `18d`.

**Status:** livré (10/12/2026), validé expert + QC

## Estimation

| Poste | Durée |
|---|---|
| Analyse (tickets et code) | 1 h 15 |
| Rédaction (audit, plan, garde-fous, diff) | 1 h 15 |
| Arbitrage expert et synthèse | 30 min |
| **Total** | **3 h** |

Confiance : moyenne. Temps machine : aucun (pas de série, pas de suite : aucun code ne change).

Périmètre élargi par le GO du propriétaire (conditions a, b, c ; L105 et L70 ; tickets du plan) : nouvelle estimation annoncée en cours de route pour le seul ticket zéro (`L115a`, ticket à part) ; l'intégration documentaire (six tickets, `L105`, `L70`, plan, leçons, `CLAUDE.md`) n'avait pas été réestimée.

**Durée réelle** : environ 4 h 15 de travail effectif (rapport et arbitrage 3 h ; intégration du GO 1 h 15), hors `L115a` (1 h 40, ticket à part), pour 3 h estimées : + 42 %. Cause : les conditions du GO (dépendance `L70`, point tenu tranché dans le code, six tickets rédigés) n'étaient pas dans le périmètre estimé.

## Acceptance criteria

- **Classification** : systémique (méthode de travail) ; aucun code moteur.
- **Critère d'arrêt** : toute modification du moteur demandée par ce ticket : arrêt.
- [x] Audit des rustines (retirées, actives, masquées), lectures multiples d'attributs, constantes magiques, statut de P1 à P4
- [x] Plan P1 à P4 révisé (classification, hypothèse, effet chiffré, trois effets secondaires, critère d'arrêt) ; tickets `L116` à `L121` rédigés, `L105` et `L70` mis à jour (dépendance levée, contrat)
- [x] Garde-fous chiffrés en temps ; arbitrage de Claude et de l'expert côte à côte, désaccords visibles, décisions du propriétaire consignées
- [x] Ticket zéro `L115a` livré avant cette clôture (`6ae0061`)
- [x] `CLAUDE.md` : section « Méthode » (4 puces, bande de garde) ; leçons dans `docs/agents/revision-feuille-de-route.md` (section 9) ; `docs/PLAN_V2.md` à jour
- [x] Aucun code moteur modifié

---

## 1. Audit des rustines

Définition retenue : **rustine** = correction qui agit sur la couche où le symptôme se voit, alors que sa cause est dans une autre couche ou commune à plusieurs ; on la reconnaît à trois signes : (a) le symptôme réapparaît ailleurs (déplacement), (b) elle ajoute une constante sans attribut ni repère, (c) une revue a dû lui ajouter une marge ou une exception.

### 1.1 Rustines retirées

| Ticket | Nature | Ce qu'elle corrigeait | Ce qu'elle a déplacé | Cause réelle (lue ensuite) | Statut proposé |
|---|---|---|---|---|---|
| `L108c` | allure plafonnée pour la ligne d'attaque (repli et replacement jamais au sprint) | course rapide des attaquants (≈ 2,5 fois le repère) | buts + 13 % cumulés avec `L108a/b`, tirs de contre adverses + 0,85 (significatifs) ; course rapide − 6 à − 10 % seulement | ils bougent sans arrêt : changements de rôle et cycle tenir / se replacer (`L112`, `L112b`), pas l'allure | **reste retiré** ; traité par S1 et P4 |
| `L111` | perte d'une passe du gardien comptée devant son but | passes du gardien interceptées (0,36 but par match) | relances longues 6,1 → 16,0 par match, buts après une relance longue perdue 0,20 → 0,90 ; total 0,66 → 1,11 | toute perte coûte au moteur 3 à 4 fois ce que la grille `danger.loss_cost` en dit, parce que la défense après la perte est mauvaise (`L105`) | **reste retiré** ; ticket structurant « prix de la perte » après `L105` |
| `L98c` | place visée comme une cible qui bouge | coulissement lent | rien de mesurable : effet noyé (coulissement 0,25 → 0,26, arrêts − 0,3 %), oscillations + 5,8 % | arrêts et départs venus de l'empilement des couches (`L112`) | **reste retiré** |
| `10m1` | recul de la ligne à la perte | buts en transition | jeu dégradé dans quatre séries sur quatre | défenseurs qui rejoignent leur place au lieu de repasser derrière le ballon (`L110`) | retiré ; `10m3` l'a remplacé (voir 1.3) |
| `52b` | tirage du choix du porteur recalé | erreurs de choix | buts 5,5 → 13,1 | pertes dans son propre tiers (`53` à `57e`) | retiré ; leçon déjà écrite (`revision-feuille-de-route.md`) |
| `57b` | gardien recalé sur la part arrêtée | tirs arrêtés | non concluant | accès aux tirs de près (`57c`) | retiré |
| `15e1` (moteur) | remise du gardien jugée comme en jeu | relances | retiré, indicateur gardé | — | retiré |
| `10d`, `11j` | écran devant la défense ; cibles écartées | zone 14 ; cibles confondues | sans effet ; défaut déjà réglé ailleurs (`11g`) | — | retirés (pas des rustines au sens strict : correctifs devenus inutiles) |

**Motif commun des trois échecs récents** : chaque fois, le symptôme mesuré (course, buts après une perte, coulissement) était le **produit** de plusieurs couches, et la correction agissait sur une seule. Le diagnostic qui l'aurait montré a été fait **après** l'essai (`L112` après `L98c` ; `L111` a lui-même établi que le défaut n'était pas propre au gardien, mais après l'essai A). Pour `L108c`, la cause (« ils bougent sans arrêt ») est écrite dans la conclusion du ticket.

### 1.2 Rustines actives dans le code

| # | Où | Ticket | Nature | Ce qu'elle corrige | Ce qu'elle déplace ou masque | Statut proposé |
|---|---|---|---|---|---|---|
| R1 | `defense.py` : `HOLD_MARGIN_S` = 0,3 s (presseur, couverture, zone, compensation, bande du central, garde) ; `cerveau.py` : `CHASER_HOLD_MARGIN_S` = 0,3 s ; `ZONE_HOLD_MARGIN_M` = 2 m ; `PRESS_ZONE_MARGIN_S` = 1 s ; `CALLER_MEMORY_S` = 1 s, `CALLER_BEHIND_M` = 3 m ; `pass_anchor` (`L113`) | 07, 08, 10a, 10b, 10f, 02f, `L113`, réserves d'experts | **une hystérésis par rôle**, ajoutée chaque fois qu'une revue a vu un rôle « changer de main puis revenir » (commentaire `defense.py:23`) | clignotement de chaque rôle pris isolément | la cause commune n'est pas traitée : les titulaires sont rangés par (rôle, porteur) (`defense.py:475`, `:592`) ; au nouveau porteur, aucun titulaire ne correspond et tout est réattribué (la mémoire survit au ballon libre, `:611-617`, correction de l'expert) ; 55 % des changements de rôle tombent au début ou à la fin d'une passe (`L112b`). Le propriétaire a refusé 0,3 s comme « pas une constante acceptable » au `L113` ; `HOLD_MARGIN_S` reste lue à **6 endroits** (presseur, couverture, zone, central qui couvre, bande du central, compensation) et `CHASER_HOLD_MARGIN_S` la copie. Les autres marges de la liste (`CALLER_*`, `PRESS_ZONE_MARGIN_S`, `ZONE_HOLD_MARGIN_M`, `HOLD_MEMORY_S`) ne relèvent pas du même mécanisme | **garder** (retirer casserait la stabilité acquise) ; **refaire proprement par S1** pour `HOLD_MARGIN_S` et `CHASER_HOLD_MARGIN_S` |
| R2 | `bloc.py` : point tenu (`Bloc.replacement`, `held_point`), `HOLD_MEMORY_S` = 0,5 s (« 5 pas de jeu »), `ARRIVAL_M` = 1 m | `L98` | couche posée sur la tolérance de Teamwork pour que le joueur qui tient sa place glisse avec le bloc | joueurs figés 344,6 → 41,1 par match (réel et utile) | entretient le cycle tenir / se replacer (arrêts : 38 % « tenir sa place », 36 % « arrivé à sa cible », `L112`) ; à-coups signalés par l'expert (A2 du `L98`) | **garder jusqu'à P4**, puis **retirer dans P4** (la loi de retour progressif la remplace) |
| R3 | `defense.py` : `_REPLACE_CALM_INTENSITY`, `_RETURN_INTENSITY`, `_URGENCY_MARGIN_S`, `DANGER_ZONE_M` = 35 m, `THREAT_MIN_SPEED_MPS` = 4 m/s | `L108a`, `L108b` | allure réduite hors urgence, sprint seulement contre une menace | charge de course (cible : Bradley 2009) | **masque** la cause de la charge (`L108c` : « ils bougent sans arrêt ») ; le modèle d'urgence est juste au football, mais son réglage vise un **volume** (distance), avant `L80` | **garder** le modèle ; **réexaminer son réglage à la porte C**, après S1 et P4 (la charge baissera d'elle-même) |
| R4 | réserve d'énergie (`movement.py`) | `L109` | fatigue recalée sur les charges du `L108b` | fatigue qui touche tous les postes | calée sur des charges encore ≈ 2,3 fois le réel pour les attaquants : quand S1 et P4 réduiront la course, la fatigue deviendra trop faible | **garder** ; **recaler à la porte C**, pas avant |
| R5 | `decision.py` : `carry_loss_point` (gardien : perte comptée devant son but hors de sa surface) | `L94` | prix d'une perte réécrit pour une seule option | conduites du gardien hors de sa surface 9,8 → 0,7 par match | même famille que l'essai A du `L111`, qui a déplacé le risque vers la relance longue ; déplacement non mesuré de cette façon au `L94` | **garder** (effet réel, option rare) ; **refaire** dans le ticket « prix de la perte » après `L105` |
| R6 | `possession.py` : tables `_CUT_NEAR_PASSER`, `_CUT_ON_PATH`, `UNFORESEEN_CUT` ; `decision.py` : renoncement après rotation, adversaire senti | `46`, `47`, `48` | recalage local du risque de coupe, chaque ticket livré **critère manqué** et accepté | passes contrées au départ | `52b` puis `53` à `57e` ont montré que l'excès de buts vient des pertes dans son tiers, pas du choix de passe | **garder** ; **vérifier à la porte B** (passes contrées, pertes dans son tiers) ; confiance faible (code non relu en détail) |
| R7 | `bloc.py` : forme du bloc (`SHAPE_*`, `WIDTH_HOLD_M`), commentaire « 1 m de bloc = environ 1,4 tir par équipe » | 04, 09b | constantes de **comportement** réglées sur un **volume** (tirs) | volume de tirs | règle d'or (3.b) enfreinte rétroactivement ; si la défense change (S1, P4, `L105`), le calage en tirs devient faux | **garder** ; **réexaminer à `L81`** |
| R8 | `FOLLOW_CATCH_UP` = 0,10 (« PROVISOIRE ») | `18d` | calibration provisoire de volume | course au-dessus de 19,8 km/h des milieux | provisoire depuis le 11/11/2026 | **garder** ; à `L80` |
| R9 | `pass_anchor` (variante étroite) | `L113` | marge seulement pendant le vol de la passe | glissement du point de réception | le receveur qui sort du rayon ballon au pied n'est pas traité ; seconds ballons disputés − 6 % (accepté) | **garder** ; absorbé par S1 |
| R10 | `bloc.py` : `RETURN_BEHIND_M` = 3 m (`cerveau.py:553-566`, `:582-584`) | `10m3` | exception de bascule : repasser derrière le ballon après une perte **dans son camp** seulement | défenseurs devant le ballon à la perte | la bascule de fond n'est pas traitée (`L110` : 60 à 65 % des défenseurs dépassés dans les contres sont en `replacement`) | **garder** ; **réabsorber par `L105`** (ajoutée sur relevé de l'expert) |

**Lecture corrigée après l'expert** : R3, R4, R7 et R8 ne sont pas des rustines au sens de la définition (couche du symptôme ≠ couche de la cause) ; ce sont des **calibrations précoces sur des volumes**, donc des écarts à la règle d'or (3.b). Deux familles : **rustines** R1, R2, R5, R9, R10 ; **calibrations précoces** R3, R4, R7, R8 (à reprendre à `L80` à `L82`). R6 n'a pas été relue dans le code : **retirée de l'inventaire** tant qu'elle ne l'est pas (à relire à la porte B).

### 1.3 Rustines masquées par une correction ultérieure

- **`10m1` → `10m3`** (`RETURN_BEHIND_M` = 3 m) : le recul de ligne a été remplacé par « repasser à 3 m derrière le ballon après une perte **dans son camp** ». `L110` montre que, dans les contres, 60 à 65 % des défenseurs dépassés sont encore en `replacement` (ils rejoignent leur place). Le défaut de bascule n'est traité que dans un cas : `L105` (bascule homogène) reste la correction de fond, `10m3` une exception à réabsorber.
- **`L108a/b` → `L109`** : la charge excessive a été traitée par l'allure (R3), puis la fatigue recalée sur cette charge (R4). Deux couches calées l'une sur l'autre, sur un volume dont la cause (mouvement incessant) est intacte.
- **`L113` première version → variante étroite** : la marge a été réduite à la passe en vol pour tenir la charge ; le reste du clignotement est renvoyé à plus tard (R9).
- **`L94` → `L111`** : la règle du `L94` a été étendue par `L111`, puis l'extension retirée ; la règle d'origine reste, sans que son propre déplacement ait été mesuré (R5).

### 1.4 Lectures multiples d'un même attribut pour le même effet visible

| Attribut | Lectures | Effet visible commun | Avis |
|---|---|---|---|
| Teamwork | tolérance (2 à 9 m) et retard de ligne | écart à sa place | **réglé par `L114`** (une lecture) |
| Work Rate | `_REPLACE_CALM_INTENSITY` (allure du retour hors urgence), `_URGENCY_MARGIN_S` (moment où il passe au sprint), contexte « repli après la perte » (`_RETURN_INTENSITY`) | vitesse de retour à sa place | **pas un double comptage au sens de R1** (correction de l'expert) : repli et replacement sont deux branches exclusives (`cerveau.py:555-589`), et dans chacune l'allure et le moment du sprint sont deux effets distincts, qui se compensent en partie (le temps de retour est calculé à l'allure calme, `defense.py:366`). Écart de forme mineur (R2) : l'allure lit Work Rate brut en replacement et le contexte en repli. **Risque à venir** : `L105` prévoit un délai de bascule lisant Work Rate, Anticipation et Decisions, pour le même effet que `_URGENCY_MARGIN_S` et `reaction_delay_s` (moment du départ) : à régler dans le modèle de P4 avec `L105`, avant le code de l'un ou de l'autre |
| Positioning | erreur de placement (bruit, jusqu'à 8 m) et lectures de profondeur et de ligne de passe (`_DEPTH_READ`, `_LANE_READ`, jusqu'à `LANE_FROM_PLACE_M` = 5 m) | écart entre la cible et la place | pas un double comptage (effets de sens opposés : bruit contre lecture), mais l'écart cible-place n'est plus monotone en Positioning ; **à mesurer dans P3** |
| Teamwork | `_STAYS` (sortir du bloc vers le ballon) et `_FOLLOWS` (suivre le pressing d'équipe) | défenseur qui quitte sa place vers le porteur | sens opposés et cohérents au football (indiscipline contre coordination) : conforme |
| Pace | vitesse ; hauteur de ligne plafonnée (`L08a`) ; bande d'hystérésis du central (distance parcourue en `HOLD_MARGIN_S`) | — | physique (distance = vitesse × temps) : conforme, mais la bande dépend d'une constante de rustine (R1) |

### 1.5 Constantes « magiques » ajoutées par rustine

Ni attribut, ni échelle validée, ni repère réel cité :

| Constante | Valeur | Ajoutée par | Remarque |
|---|---|---|---|
| `HOLD_MARGIN_S` | 0,3 s | presseur et couverture (réserve A1 d'un expert : changement de main puis retour en moins de 1 s dans 14 % des cas), étendue à 6 lectures dans `defense.py` et 1 copie dans `cerveau.py` (`CHASER_HOLD_MARGIN_S`) | refusée au `L113` par le propriétaire |
| `CHASER_HOLD_MARGIN_S` | 0,3 s | `11l` (« chiffre réel : non trouvé ») | copie de la précédente |
| `ZONE_HOLD_MARGIN_M` | 2 m | `10f`, réserve A2 | |
| `POST_ZONES_MAX_M` | 20 m | `10f`, réserve A1 | |
| `PRESS_ZONE_MARGIN_S` | 1 s | `10a` | |
| `CALLER_MEMORY_S`, `CALLER_BEHIND_M` | 1 s, 3 m | 02f, 02g | hystérésis des appels |
| `HOLD_MEMORY_S` | 0,5 s | `L98` | justifiée par « 5 pas de jeu », sans attribut ni repère |
| `LEAVE_REDRAW_S` | = `POSITIONING_REDRAW_S` (5 s) | 07 | deux décisions sur le même rythme arbitraire |
| `PRESSURE_STEP_M`, `PRESSED_M`, `FREE_M` | 5 m, 3 m, 9 m | 09j | font sauter la ligne (P2) |
| `CUSHION_RUN_M` | 30 m | 23 | |
| `LANE_FROM_PLACE_M` | 5 m | `L15`, réserve C2 | |
| `_SLIDE_AXIS_M` | 1 m | 04 (« garde ») | |
| `BACKWARD_PASS_M`, `MISS_FRESH_S` | 3 m, 0,25 s | réserve A2, 10k | déclencheurs du pressing |
| `RETURN_BEHIND_M` | 3 m | `10m3` | exception de bascule (1.3) |
| `FOLLOW_CATCH_UP` | 0,10 | `18d` | « PROVISOIRE » |

Non comptées comme magiques : `PRESS_BURST_S` et `TRIGGER_S` (fenêtre de 5 s des analyses StatsBomb, citée), `DANGER_ZONE_M` et `THREAT_MIN_SPEED_MPS` (repères écrits : entrée du dernier tiers, conduite de balle), bornes de courbes d'attribut. La famille qui compte vraiment est la première : **la même marge de 0,3 s lue à 7 endroits** (6 dans `defense.py`, 1 dans `cerveau.py`) pour un seul défaut, des attributions rangées par porteur, qui ne survivent pas à son changement.

### 1.6 P1 à P4 à la lumière de `L112b` et `L113`

- **P1 (marquage stable)** : **caduc dans sa forme d'origine** (`L112b` : 6 pas sans marqueur sur 1 147 454) ; **P1 révisé** (suivi du pressing) **livré** par `L113`, variante étroite (allers-retours dus au suivi − 23 %). Le reste (receveur qui sort du rayon ballon au pied) ne justifie pas un P à part : il rejoint S1.
- **P1 bis** (réattribution à chaque passe, 55 % des changements de rôle) : **systémique** (même défaut que R1 et R9 : rien ne garde l'état d'un rôle à travers une passe). Devient **S1**, diagnostic d'abord.
- **P2 (hauteur de ligne continue)** : **mixte**. Le terme de pression qui retombe à 0 pendant chaque passe (24 % des sauts de ligne, `bloc.py:562-565`) est un état de `Bloc`, corrigeable localement comme `pass_anchor` (l'expert : le grouper avec S1 relève de l'analogie). Le plafond de l'attaquant le plus avancé (33 %, `bloc.py:567-581`) est **local**. Les deux viennent **après P4**, et seulement si les sauts de ligne restent visibles : une loi de retour proportionnelle à l'écart filtre déjà les petits sauts.
- **P3 (erreur de Positioning qui dérive)** : **local** dans le code (`bloc.py:764-773`, 17 % des sauts de cible, 5,1 par minute), mais la même erreur sert à la couverture (`defense.py:693`) et à la compensation (`:938`) : les vérifier.
- **P4 (retour progressif)** : **systémique** : il réécrit le cœur du retour à la place pour les deux équipes, absorbe R2 (point tenu) et touche R3 (allure), donc R4 (fatigue). Le diagnostic est déjà fait (`L112`, `L112b`) ; il manque le **modèle**, à poser avant le code, avec la répartition de Work Rate partagée avec `L105` (un seul calcul pour le moment du départ).

**Ordre proposé (révisé après l'expert)** : P3 → S1 diagnostic (perte comprise) → S1 correction si le seuil est atteint → modèle P4 (répartition de Work Rate avec `L105`) → P4 → P2 seulement s'il reste un défaut → `L105` → **porte A**. P3 d'abord : local, rapide, il retire du bruit aux mesures de S1 et P4. `L105` avant la porte A, parce que la porte A ferme le cœur collectif, bascule comprise (point de désaccord avec l'expert, qui place la porte A avant `L105` : voir la synthèse).

---

## 2. Plan P1 à P4 révisé

*Tableau corrigé après l'expert : S1 vise 2 constantes, pas 4 ; la charge est un critère d'arrêt bloquant de S1 ; P2 passe après P4, conditionnel.*

| | P3 : erreur de Positioning qui dérive | S1 : engagement des rôles à travers le changement de porteur (ex-P1 bis) | P2 (après P4, si besoin) : terme de pression et plafond de ligne continus | P4 : retour progressif à la place |
|---|---|---|---|---|
| Classification | local | **systémique** : diagnostic d'abord | local | **systémique** : modèle d'abord |
| Hypothèse | le nouveau tirage toutes les 5 s fait sauter la cible jusqu'à 8 m sans que le jeu change ; une erreur qui dérive (même amplitude, même attribut, temps de corrélation = les 5 s existantes) garde la variété sans les sauts | les titulaires sont rangés par (rôle, porteur) : au changement de porteur, tout est réattribué ; chaque rôle a reçu la même marge de 0,3 s (R1) ; un engagement qui survit au changement de porteur, avec une marge dérivée d'un temps existant (délai de réaction, Anticipation, 0,4 à 1,0 s), remplacerait `HOLD_MARGIN_S` et `CHASER_HOLD_MARGIN_S` | terme de pression gardé pendant la passe (porteur précédent, comme `pass_anchor`) ; plafond qui suit la perception avec le retard de ligne déjà dérivé de Teamwork (`L114`) | immobile puis retour puis immobile (74 % des arrêts) ; une allure proportionnelle à l'écart, dans une seule loi qui remplace tolérance et point tenu (R2), lisant Work Rate une fois |
| Effet attendu chiffré (sonde `L112b`, 100 matchs, PC) | sauts de cible dus au tirage 5,1 → < 1 par minute ; défense, replacement, cible ≥ 10 m/s 36,0 → ≈ 31 par minute (− 10 à − 15 %) ; écart moyen cible-place inchangé à ± 0,2 m | diagnostic : part « va-et-vient » des changements de rôle au changement de porteur (sur 28,5 % « porteur nouveau », une grande part est du jeu). Correction : changements de rôle 15,7 → ≤ 12 par minute (− 25 %), allers-retours en 2 s − 30 %, `HOLD_MARGIN_S` et `CHASER_HOLD_MARGIN_S` retirées, aucune constante nouvelle | sauts de ligne > 0,5 m en un pas : − 30 % | arrêts par minute (défense, replacement 9,99 ; possession, tenir 10,84) − 30 % ; coulissement sur 5 s 0,25 → ≥ 0,30 |
| Effets secondaires anticipés | (1) un joueur durablement décalé du même côté laisse un trou stable (marquage, transitions) ; (2) le tirage de sortie du bloc (`LEAVE_REDRAW_S`) perd son couplage : décider s'il garde 5 s ; (3) tous les tirages du match décalés : comparer avant/après sur les mêmes graines ne compare plus les mêmes actions (bruit plus large) | (1) réaction plus lente à un vrai nouveau porteur : récupérations en 5 s en baisse ; (2) **charge en hausse probable** (correction de l'expert) : une marge de 0,4 à 1,0 s est plus large que celle de la première version du `L113`, qui a fait monter la course rapide de 3 à 4 % ; (3) seconds ballons et ballons libres (texture, déjà − 6 % au `L113`) ; (4) à la perte, rester sur l'ancien rôle peut aggraver les contres (`L110`) | (1) hors-jeu ; (2) appels dans le dos (buts en profondeur) ; (3) compacité et hauteur du bloc | (1) charge : petits mouvements continus, km en hausse possible ; (2) l'écart Teamwork 99 / 11 peut se réduire (la tolérance est ce qui rend Teamwork visible ; il vient d'être unifié au `L114`) ; (3) hors-jeu et ligne ; (4) moment du départ partagé avec `L105` : écart 99 / 11 de Work Rate à remesurer |
| Critère d'arrêt | sauts dus au tirage pas en baisse d'au moins 80 %, ou buts en transition, compacité, marquage dégradés (significatif et au-delà du seuil de la porte) : arrêt, retour au propriétaire | diagnostic : si le va-et-vient fait moins de 25 % des changements de rôle à la passe, **pas de correction** (c'est surtout du jeu), S1 clos en diagnostic. Correction : **charge par poste au-delà du bruit (bloquant)**, récupérations en 5 s ou couverture dégradées, ou constante nouvelle nécessaire : arrêt | si hors-jeu ou buts sur appel dans le dos bougent significativement : arrêt | si la charge monte de plus de 3 % à un poste, ou si l'écart Teamwork 99 / 11 perd plus de la moitié de son ampleur : arrêt, retour au modèle |
| Estimation | 2 h 30 | diagnostic 2 h 30 ; correction 3 h 30 (à découper si plus de 300 lignes) | 1 h 30 | modèle 1 h, correction 3 h 30 |

---

## 3. Garde-fous

### 3.a Portes de validation

**Proposition (ajustée)** : 4 portes avant la calibration (A cœur collectif, B duels et technique, C physique, D entrée en calibration), puis une porte par thème de calibration. Une porte = **un tronc commun de 10 métriques figées + au plus 5 métriques du thème** (au plus 15), 100 matchs sur les graines 0 à 99, **seuils écrits avant** la série. Une métrique est **rouge** si l'écart est significatif **et** dépasse un seuil pratique écrit d'avance ; une métrique rouge seule est **rejouée sur les graines 100 à 199** avant de déclarer la porte rouge (ce que la seconde série du `L114` a fait : avec 3 929 indicateurs, 223 sont significatifs par hasard, 5,7 %). 200 matchs d'emblée : non, le doublement n'est utile que pour confirmer une alerte.

Tronc commun (sonde `L112b` et banc existants ; à vérifier à l'outillage) : changements de rôle par minute ; allers-retours en 2 s ; arrêts par minute ; cibles ≥ 10 m/s ; joueurs figés ; coulissement sur 5 s ; compacité autour du ballon ; distances entre lignes ; pressings suivis d'une récupération en 5 s ; couverture du presseur. Thème A : buts et xG en transition, buts sur second ballon, ballons libres disputés, hors-jeu, charge par poste (course au-dessus de 19,8 km/h). Retirés de la liste suggérée : « seconds ballons » (redondant avec « buts sur second ballon » et « ballons libres disputés »).

Les métriques d'une porte deviennent aussi la **lecture obligatoire de chaque ticket du thème** (en plus des indicateurs du mécanisme visé), à la place de la lecture des 3 900 indicateurs : c'est là qu'est le vrai gain de temps.

### 3.b Règle d'or

« Avant `L80`, on mesure des comportements, pas des volumes. Buts, tirs, centres, corners, **distances parcourues** : jamais un objectif de ticket avant `L80` à `L82`, seulement une alarme. » Ajout des distances : la série `L108a` à `L108c` visait la distance de Bradley et a produit les rustines R3 et R4.

### 3.c Contrat d'acceptation (3 champs)

Dans « Acceptance criteria » de tout ticket qui change le moteur, trois lignes :
- **Classification** : local / systémique, en une phrase (systémique = le symptôme vient de plusieurs couches ou est réapparu ailleurs après une correction).
- **Critère d'arrêt** : la mesure qui fait arrêter et revenir au propriétaire.
- **Ressemblance** : l'échec du journal le plus proche, ou « aucune ».

### 3.d Journal des leçons

`docs/agents/lecons.md` : une ligne par échec (ticket retiré ou correctif annulé) ; ajoutée seulement quand un échec survient. Contenu initial proposé :

| Échec | Leçon |
|---|---|
| `52b` | le symptôme (buts) venait d'une autre couche (pertes dans son tiers) : diagnostic avant recalage |
| `10m1` | recul de ligne à la perte dégradé quatre fois sur quatre : une exception de bascule ne remplace pas la bascule (`L105`) |
| `L108c` | réduire l'allure ne réduit pas un mouvement incessant : la cause était la décision de bouger |
| `L111` | corriger le prix d'une seule option déplace le risque vers l'option voisine, plus mal payée |
| `L98c` | effet noyé : le défaut venait de l'empilement des couches ; inventaire avant correctif |
| `L113` (1re version) | marge trop large : charge en hausse ; une constante de temps sans attribut est refusée |

### 3.e Tableau de bord

Le tableau de bord **est** le rapport de porte : une table de 15 lignes au plus, ajoutée à `docs/INDICATEURS_V2.md` (ou l'onglet « Fait » du tableau des tickets) à chaque porte. Pas d'artefact séparé.

### 3.f Coût temporel

Base : environ 90 lots ouverts avant `L80`, environ 3 h chacun, soit environ 270 h de travail effectif.

| Proposition | Coût unique | Coût récurrent | Total sur la feuille de route | Gain attendu |
|---|---|---|---|---|
| a. Portes : outillage (script qui lit banc et sonde, fichier de seuils) | 2 h 30 | — | 2 h 30 | — |
| a. Portes : 4 avant calibration + 3 thèmes après | — | 45 min de lecture et de rapport ; 30 min machine (100 matchs, banc et sonde), + 30 min si une alerte est rejouée | 5 h 15 de travail ; 3 h 30 à 7 h machine | une dérive lente détectée sur un thème entier ; fin des réserves de bruit |
| a'. Tronc commun lu à chaque ticket au lieu des 3 900 indicateurs | — | − 15 à − 20 min par ticket qui change le moteur | **− 15 à − 25 h** | moins de séries de confirmation (`L114` : 2 séries et environ 40 min de plus) |
| b. Règle d'or | 10 min | 0 | 10 min | évite la famille R3, R4, R7, R8 |
| c. Contrat 3 champs | — | 3 à 5 min par ticket | 4 h 30 à 7 h 30 | un échec évité (2 h 30 à 3 h 30 chacun) le rembourse ; il en faut 2 |
| d. Journal des leçons | 30 min | 5 min par échec | ≈ 1 h | nourrit le champ « Ressemblance » |
| e. Tableau de bord séparé | — | 20 min par porte | **0** (fondu dans le rapport de porte) | aucun en plus de la porte |
| Diagnostic obligatoire avant correctif systémique | — | 2 h 30 par ticket systémique, mais ils sont déjà faits en pratique depuis `L110` | ≈ 0 net | les trois échecs récents coûtaient 2 h 30 à 3 h 30 chacun |

**Bilan** : surcoût brut ≈ 13 à 16 h (5 à 6 %), compensé si le tronc commun remplace la lecture des 3 900 indicateurs à chaque ticket (− 15 à − 25 h). Sans ce remplacement, le dispositif coûte environ 5 % net.

---

## 4. Diff de `CLAUDE.md` proposé (non appliqué)

Version issue de la synthèse (section « Arbitrage ») : une section nouvelle après « Règles de modification », 4 puces courtes ; rien d'existant n'est répété (critères chiffrés avant le code, mesure avant/après et expert existent déjà).

```diff
@@ Règles de modification @@
 - Fins de ligne : garder celles du fichier modifié.
+
+## Méthode (décision du JJ/12/2026, ticket `v2-realisme/L115`)
+- **Diagnostic avant tout correctif systémique.** Est systémique un défaut dont le symptôme vient de plusieurs couches ou réapparaît ailleurs après une correction. Son ticket commence par un diagnostic sans code moteur ; un correctif local qui le masque (rustine : marge, exception, constante sans attribut ni repère) demande une décision du propriétaire.
+- **Règle d'or : avant `L80`, on mesure des comportements, pas des volumes.** Buts, tirs, centres, corners et distances parcourues ne sont la cible d'aucun ticket avant `L80` à `L82` ; une garde de non-dégradation sur eux reste permise.
+- **Contrat d'acceptation** : tout ticket qui change le moteur porte, dans ses critères, deux lignes : classification (local / systémique) et critère d'arrêt. Tout ticket retiré ou correctif annulé ajoute une ligne aux leçons de `docs/agents/revision-feuille-de-route.md`.
+- **Portes** : `docs/agents/portes.md` (métriques et seuils figés, graines 0 à 99 ; une alerte est rejouée sur les graines 100 à 199, puis le propriétaire tranche). Aucun lot du thème suivant ne démarre sans porte verte ; chaque ticket du thème lit au moins les métriques de sa porte.
```

Commit : le verrou exige une clôture `VALIDÉ` journalisée, même pour un commit documentaire. Après GO, ce ticket passera par `/valider-ticket-simulafoot` (fichier ticket présent), puis commit et push sur `claude/v2-realisme-L114` ou une branche `claude/v2-realisme-L115`.

---

## 5. Verdicts côte à côte

Voir la section « Arbitrage » ci-dessous (Claude, puis expert, puis synthèse).

## Arbitrage

### Verdicts de Claude (écrits avant de lire l'expert)

| Proposition | Verdict | Justification |
|---|---|---|
| Audit | GARDER | fait ; il fonde l'ordre des tickets et nomme la famille R1 (7 hystérésis pour un défaut) |
| P1 | ABANDONNER comme P | livré par `L113` ; le reste rejoint S1 |
| P3 | GARDER, en premier | local, 2 h 30, retire 5 sauts de cible par minute qui brouillent les mesures de S1 et P4 |
| S1 | GARDER, diagnostic d'abord | cause commune de R1 et R9 ; arrêt si le va-et-vient fait moins de 25 % des changements à la passe |
| P2 réduit | SIMPLIFIER | seul le plafond de l'attaquant reste local ; la part « passe » va dans S1 |
| P4 | GARDER, modèle d'abord, après S1 | 74 % des arrêts ; retire le point tenu (R2) et tranche la triple lecture de Work Rate |
| Portes | SIMPLIFIER | 10 + 5 métriques, 100 matchs, rejeu seulement sur alerte ; **3 portes avant calibration, pas 4** : une porte « physique » avant `L80` mesurerait la charge, un volume, contre la règle d'or ; les recalages R3 et R4 relèvent de `L80` |
| Règle d'or | GARDER, distances ajoutées | la série `L108a` à `L108c` visait une distance |
| Contrat 3 champs | SIMPLIFIER | 3 lignes, seulement pour les tickets qui changent le moteur |
| Journal des leçons | GARDER, court | 6 lignes ; sert le champ « Ressemblance » |
| Tableau de bord | ABANDONNER comme artefact | doublon du rapport de porte |
| Diff `CLAUDE.md` | GARDER | une section, 4 puces, rien de répété |
| Manquant, plus rentable | — | tronc commun lu à chaque ticket au lieu des 3 900 indicateurs ; ticket structurant « prix de la perte » après `L105` |
| Global | acceptable | ≈ 5 % brut, ≈ 0 net si le tronc commun remplace la lecture exhaustive |

### Verdicts de l'expert (10/12/2026, sous-agent `expert`, lecture seule, hors clôture)

Erreurs factuelles relevées, **vérifiées par Claude et corrigées dans le rapport ci-dessus** :
1. La mémoire des titulaires survit au ballon libre (`defense.py:611-617`). L'état est perdu au **changement de porteur**, parce que les rôles sont rangés par (rôle, porteur) (`:475`, `:592`).
2. `HOLD_MARGIN_S` : 6 usages, pas 7 (la garde derrière le ballon ne la lit pas). S1 ne peut retirer que 2 constantes (`HOLD_MARGIN_S`, `CHASER_HOLD_MARGIN_S`), pas 4.
3. Pour S1, la charge doit **monter**, pas baisser : le délai de réaction vaut 0,4 à 1,0 s (`anticipation.py:32`), plus large que la marge que la première version du `L113` a dû abandonner.
4. Work Rate n'est **pas** un double comptage au sens de R1 (branches exclusives, effets distincts). Le vrai risque vient de `L105`.
5. R10 (`RETURN_BEHIND_M`) manquait. R3, R4, R7 et R8 sont des calibrations précoces, pas des rustines. R6 n'a pas été relue.
6. Le comparateur ne contient pas 3 929 tests indépendants : il y a des doublons (lignes 13 et 17) et des lignes à n = 1 marquées significatives (ligne 82).

| Proposition | Expert | Claude | Désaccord |
|---|---|---|---|
| Audit | SIMPLIFIER (deux familles, R6 retirée) | GARDER | **oui**, Claude se range à l'expert (corrigé) |
| P1 | ABANDONNER comme P | idem | non |
| P3 | GARDER, en premier ; vérifier couverture et compensation | idem | non |
| S1 | GARDER, diagnostic d'abord ; 2 constantes ; charge bloquante ; perte comprise | GARDER (4 constantes, charge en baisse) | **oui** sur la cible et le sens de la charge ; Claude se range à l'expert (corrigé) |
| P2 | REPORTER après P4, conditionnel | SIMPLIFIER, avant P4 | **oui** ; Claude se range à l'expert (corrigé) |
| P4 | GARDER, modèle d'abord ; il ne « tranche » pas Work Rate ; répartition avec `L105` | GARDER, tranche Work Rate | **oui** sur la justification (corrigé) |
| Portes | GARDER à 3, à condition que l'outillage passe d'abord ; double condition et rejeu indispensables (1 − 0,95^15 ≈ 54 % d'alerte fortuite) | SIMPLIFIER à 3 | non |
| Règle d'or | GARDER, reformulée : « jamais une cible ; une garde de non-dégradation reste permise » | GARDER, « alarmes » | précision acceptée |
| Contrat | SIMPLIFIER à 2 champs (« Ressemblance » sans gain démontré, 2 à 3 h) | 3 champs | **oui** ; Claude se range à l'expert |
| Journal | GARDER, dans `revision-feuille-de-route.md` (contient déjà la leçon du `52b`) | nouveau `lecons.md` | **oui** ; Claude se range à l'expert |
| Tableau de bord | ABANDONNER | idem | non |
| Diff `CLAUDE.md` | GARDER, 3 puces et une réduite | 4 puces | mineur ; diff réécrit (4 puces courtes, contrat à 2 champs) |
| Ordre | P3 → S1 diag → S1 → modèle P4 (avec `L105`) → P4 → P2 si besoin → porte A → `L105` | P3 → S1 → P2 → P4 → porte A | **oui** ; reste un désaccord sur la place de `L105` (voir la synthèse) |

Propositions manquantes de l'expert, par rentabilité :
1. **Assainir le comparateur** (45 min) : écarter n < 10 et écart-type nul, dédoublonner, appliquer Benjamini-Hochberg hors du tronc commun. C'est ce qui supprime vraiment les réserves de bruit. Le tronc commun seul ferait perdre le filet hors tronc.
2. **Faire sortir le tronc commun par le banc et la sonde en une seule série**, au lieu de deux séries d'environ 20 min.
3. Ticket « prix de la perte » après `L105` (accord).
4. Placer `L105` dans l'ordre, et fixer un seul calcul du moment du départ (urgence, bascule).

Verdict global de l'expert : coût brut ≈ 10 h 30 (≈ 4 %), net entre − 3 % et + 1 %. **Acceptable à deux conditions** : outillage et comparateur assaini livrés avant la première porte, sinon c'est un rituel ; erreurs factuelles corrigées avant le GO (fait).

### Synthèse

**Points d'accord** : l'audit (deux familles) ; P1 clos ; P3 en premier ; S1 en diagnostic d'abord ; P4 en modèle d'abord ; 3 portes avant la calibration ; règle d'or avec les distances, en garde de non-dégradation ; tableau de bord abandonné ; ticket « prix de la perte » après `L105`.

**Désaccords tranchés en faveur de l'expert** : S1 vise 2 constantes et sa charge est un critère bloquant ; P2 passe après P4, conditionnel ; contrat à 2 champs ; journal dans `revision-feuille-de-route.md` ; comparateur assaini en priorité, avant les portes.

**Désaccord restant, à trancher par le propriétaire** : la place de `L105`.
- L'expert place la porte A avant `L105`.
- Claude place `L105` avant la porte A : la porte A ferme le « cœur collectif », bascule comprise, et une porte verte suivie aussitôt d'un changement de la bascule ne protège rien.
- Les deux s'accordent sur un point : le modèle de P4 et celui de `L105` doivent fixer ensemble qui décide du moment du départ.

**Plan final proposé** :
1. Outillage : comparateur assaini (45 min), puis script de porte et fichier de seuils (2 h 30).
2. P3.
3. S1 diagnostic, puis S1 correction si le seuil est atteint.
4. Modèle de P4, posé avec celui de `L105`, puis P4.
5. P2 si besoin.
6. `L105` et porte A, dans l'ordre que tranchera le propriétaire.

**Coût retenu** : ≈ 10 h 30 brut sur ≈ 270 h (≈ 4 %), compensé en grande partie par la fin des séries de confirmation dues au bruit.

## Décisions du propriétaire (10/12/2026)

Reprises du chat : « 1. L105 AVANT la Porte A. […] résous explicitement la dépendance L105 → L70 dans le plan […]. 2. GO pour le plan P1–P4 révisé et pour le diff CLAUDE.md, sous trois conditions : a) Ticket zéro AVANT clôture de L115 : assainir le comparateur […] b) […] la marge 0,3 s lue à 7 endroits […] : remplacer par le principe L113 (marge = glissement pendant le vol) ou par une valeur dérivée d'attribut. Pas de nouvelle constante. Ticket court dédié. — « le point tenu du L98 » : vérifier s'il s'agit de « référence mobile + offset personnel » […] ou d'un point fixe déguisé […]. Trancher dans le rapport […] c) Règle d'or étendue aux distances : […] une garde de non-dégradation se lit en bande (ex. ±5 %), pas en seuil dur. […] 3. Dans le ticket L105 […] « vérifier l'absence de double lecture de Work Rate avec L113 ». 4. Le reste du rapport est validé […]. »

### a) Ticket zéro : `L115a`, comparateur assaini

Livré avant la clôture de ce ticket (voir `L115a-comparateur-assaini.md`) : effectif minimal de 10 matchs, doublons exacts, Benjamini-Hochberg à 5 % hors des **critères déclarés** (`--criteres`, testés seuls à 95 %, ajout imposé par le contrôle positif sur le `L113`). Sur les séries du `L114` : environ 190 faux « significatifs » ramenés à 0, la charge réellement en hausse du `L113` (première version) toujours détectée.

### b1) Marge de 0,3 s : ticket court dédié (`L117`)

`HOLD_MARGIN_S` (6 lectures, `defense.py`) et `CHASER_HOLD_MARGIN_S` (`cerveau.py:57`) remplacées, sans constante nouvelle, par l'une des deux voies, choisie au ticket sur une mesure :
- **A, principe du `L113`** (recommandée) : le titulaire est comparé aux autres candidats sur le point où le rôle lui a été donné (point d'ancrage) tant que ce point glisse ; la marge est le glissement lui-même, sans temps ;
- **B, valeur dérivée d'attribut** : marge = délai de réaction du titulaire (Anticipation, 0,4 à 1,0 s) ; plus large que 0,3 s, donc **charge par poste bloquante** (la première version du `L113`, à marge plus large, l'a fait monter de 3 à 4 %).
Ce ticket ne traite pas le changement de porteur (S1, `L118`).

### b2) Point tenu du `L98` : tranché, **rustine**

Lecture de `Bloc._hold` (`bloc.py:801-825`) : le **modèle** est « référence mobile + décalage personnel » (point d'arrêt déplacé du glissement de sa place), ce qui est juste ; la **réalisation** en fait un point fixe déguisé : tant que la place a glissé de moins de `ARRIVAL_M` (1 m), il ne bouge pas (`None`) ; au-delà, il court vers un point fixe, s'y arrête, et le point est ré-ancré. La cible avance donc par sauts de 1 m (à-coups, réserve A2 du `L98` ; « point tenu ré-ancré » compté parmi les discontinuités, `L112b`), et `HOLD_MEMORY_S` (0,5 s) le remet à zéro après tout autre rôle.
**Conversion** : décalage personnel suivi en continu (cible = place + décalage à chaque pas, sans bande morte), **dans P4 (`L119`) et non à part** : la version 2 du `L98c` a fait exactement cette conversion seule, et les changements de sens latéral ont monté de 5,8 % (au-delà de la borne), parce que le cycle tenir / se replacer restait en place. Ressemblance à noter dans `L119` : `L98c`, version 2.

### c) Règle d'or : garde en bande

Ajouté à la puce de `CLAUDE.md` : une garde de non-dégradation se lit en bande (par exemple ± 5 %), pas en seuil dur.

### 1) `L105` avant la porte A, et sa dépendance à `L70`

`L105` porte « Blocked by : `L98`, `L70` ». Décision : **`L105` tourne sans `L70`**, `L70` n'est pas remonté. Raisons :
1. `L70` ne touche pas la règle de bascule : il allonge le délai de réaction avec la fatigue (`20b`) et dégrade le geste (`20a`). Le délai de réaction a un seul point de calcul, `anticipation.reaction_delay_s`, déjà lu à 8 endroits (`cerveau.py:231`, `defense.py:362`, `:365`, `:854`, `:932`, `match.py:1431`, `:2169`, `situation.py:94`).
2. Condition écrite au contrat du `L105` : le délai de bascule passe **seulement** par `reaction_delay_s` (plus la répartition de Work Rate fixée avec P4), **sans terme de fatigue propre**. Quand `L70` ajoutera la fatigue à `reaction_delay_s`, la bascule en héritera sans code nouveau.
3. Le changement que `L70` apportera à la bascule est relu par la porte suivante (C+D, entrée en calibration), qui rejoue le tronc commun (buts et xG en transition, ballons libres, pressing) ; une ligne est ajoutée aux critères du `L70` : dispersion du délai de bascule par tranche de 15 min, avant/après.
4. Remonter `L70` placerait un lot du thème « physique » (3 h 40, deux séries) avant la porte A, mesuré pendant que S1 et P4 changent la charge, donc la fatigue : sa mesure serait brouillée.

### 3) Ligne ajoutée au contrat du `L105`

« Vérifier l'absence de double lecture de Work Rate avec `L113` » ; précisée à la lecture du code : le suiveur gardé par le `L113` court à `follow_intensity`, plancher `_REPLACE_INTENSITY` (Work Rate, allure) ; le moment du départ lit déjà Work Rate dans `_URGENCY_MARGIN_S` (`L108b`) : la ligne cite les deux.

### Plan final (ordre)

1. `L115a` comparateur assaini (fait).
2. `L116` P3, erreur de Positioning qui dérive.
3. `L117` marge de 0,3 s remplacée (ticket court).
4. `L118` S1, engagement des rôles au changement de porteur : diagnostic d'abord, correction si le va-et-vient atteint 25 %.
5. `L119` P4, retour progressif à la place, point tenu converti, modèle posé avec celui du `L105`.
6. `L120` P2 (terme de pression et plafond de ligne), seulement si les sauts de ligne restent visibles après P4.
7. `L105` bascule homogène (sans `L70`, conditions ci-dessus).
8. `L121` outillage des portes (script, seuils) puis **porte A** (cœur collectif, bascule comprise).

## Comments

*Clôture (10/12/2026, passage 1, empreinte `a618cc7f…`, base `6ae0061`, fichiers revus : `CLAUDE.md` et suivi documentaire)* : expert APPROVED ; QC VALIDÉ ; décision de clôture VALIDÉ. Facultatifs (expert) : A1, `CLAUDE.md` renvoie à `docs/agents/portes.md`, créé au `L121` (à signaler dans la puce au `L121`) ; A2, « étendue à 7 usages » du tableau 1.5 corrigé (6 + 1). Réserves mineures (QC) : critère d'arrêt du `L105` à écrire au lancement (précisé : le ticket ne démarre pas sans lui) ; dépendance du `L105` au `L120` conditionnel (précisé : elle tombe si `L120` n'est pas lancé). Points à surveiller (expert) : charge par poste bloquante aux `L117` et `L118` ; modèle du moment du départ posé ensemble aux `L119` et `L105`.
