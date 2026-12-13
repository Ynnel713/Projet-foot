# Portes du chantier `v2-realisme`

Une porte dit si le moteur est en état de passer au thème suivant. Décision du propriétaire du 10/12/2026 (ticket `v2-realisme/L115`) : 3 portes avant la calibration (A cœur collectif, B duels et technique, D entrée en calibration, qui reprend le thème C) ; **aucun lot du thème suivant ne démarre sans porte verte** ; chaque ticket du thème lit au moins les métriques de sa porte. Outillage : ticket `L121a` ; porte A jouée : `L121b`.

**Ordre unique des phases (décision du propriétaire du 13/12/2026, ticket `v2-realisme/L136`)** : une porte par phase, chacune ouvre la phase suivante. Porte A (`L121`) : verte, inchangée. **Porte 0** moteur sain (`L141`) ; **porte 1** structure d'équipe (`L142`) ; **porte 2** défense (`L54`) ; **porte 3** gardien (`L106`) ; **porte 4** attaque (`L144`) ; **porte 5** entrée en calibration (`L124`, ex-porte D). La porte B (`L122`) est **remplacée** par les portes 2 et 4 ; l'exception « `L49` et `L50` n'attendent pas la porte B » est levée. Le contrat de chaque porte (métriques, seuils, références) s'écrit ici avant sa série, selon la règle commune ci-dessous, et se fait valider par le propriétaire. Portes 1 et 2 : buts, tirs et face-à-face en lecture obligatoire (règle 4 du `L136`).

## Règle commune (toutes les portes)

- **Seuils écrits ici avant la série**, jamais après. 100 matchs, graines 0 à 99, PC ; tests **appariés par graine** (écart candidat − référence, approximation normale, `bench_series.summary` et `p_value`).
- **Famille** : toutes les lignes testées d'une porte (une ligne par poste pour la charge) ; **correction de Holm à 0,05** dans la famille.
- **Rouge** : significatif après Holm **et** hors de la bande de la ligne dans le mauvais sens. Bande par défaut : **5 % de la référence** (règle d'or du `L115`). Une ligne peut porter un seuil absolu à la place de la bande (voir sa ligne).
- **Alerte** : significatif à 95 % sans correction et hors de sa bande, mais pas après Holm. Une alerte ou un rouge est **rejoué sur les graines 100 à 199** (mêmes révisions) ; puis le propriétaire tranche.
- **Lecture seule** : lignes rapportées sans verdict (contexte, dettes connues) ; elles ne disparaissent pas du rapport.
- **Référence par défaut** : la révision d'avant le thème. **Exception** : une dette acceptée par le propriétaire (réserve nommée) se compare à la base d'après le ticket qui l'a créée, sinon la porte serait rouge mécaniquement sur une dette déjà tranchée (leçon du `L121`, section 9 de `revision-feuille-de-route.md`). Toute exception est écrite ici avant la série.
- **Trace conservée** : révisions, sorties brutes (banc, sondes), tableau de la porte cités ici ; la porte D (`L124`) vérifie qu'aucune métrique n'a glissé depuis.
- Script : `scripts/porte.py` (lit les relevés JSON du banc et des sondes, rend le tableau).

## Porte A — cœur collectif, bascule comprise (`L121b`)

**Candidat** : pointe de la branche `claude/v2-realisme-L105`, `eeded09` (= `main` + les 8 commits du thème A, du `L117` au `L105` ; ce que sera `main` après la fusion, qui attend la porte verte ; décision du propriétaire du 11/12/2026). **Référence** : `main` `50b077c` (moteur du `L116`, avant le thème A), sauf exceptions ci-dessous. Graines 0 à 99, PC.

| # | Métrique | Source | Référence | Rouge si |
|---|---|---|---|---|
| 1 | Changements de rôle par match | sonde des traces (`sonde_trace_sans_ballon`) | `50b077c` | hausse, hors de + 5 % |
| 2 | Allers-retours en 2 s, défense replacement, par minute | sonde des traces | `50b077c` | hausse, hors de + 5 % |
| 3a | Arrêts, défense replacement, par minute | sonde des traces | `50b077c` | hausse, hors de + 5 % (baisse voulue, `L119`) |
| 3b | Arrêts, possession tenir sa place, par minute | sonde des traces | `50b077c` | hausse, hors de + 5 % (baisse voulue) |
| 4 | Cibles qui bougent de 10 m/s ou plus (pas de discontinuité), **camp défense** (situation sans ballon), par joueur et par minute sans ballon (temps du camp défense ; A1 de l'expert du `L121a` : numérateur et dénominateur sur le même camp) | sonde des traces | `50b077c` | hausse, hors de + 5 % |
| 5 | Joueurs figés par match (définition du `L119d`) | sonde du bloc | **exception** : série du `L119d` (`mesures/L119d-bloc-100.json`, moteur du `L119`, graines 0 à 99, PC, 14,1 par match), **appariée par graine** : test apparié comme les autres, dans la famille de Holm | hausse, hors de + 5 % de 14,1 |
| 6 | Coulissement sur 5 s (part du déplacement de sa place suivie par le joueur, toutes fenêtres) | sonde de suivi (`sonde_suivi_place`) | `50b077c` | baisse, hors de − 5 % ; **un vert dit « pas de dégradation depuis le `L116` », pas « sujet réglé »** (joueur 0,25 contre place 0,39 : le sujet reste ouvert) ; rouge : diagnostic ciblé du retard derrière la place, sans retouche de la place |
| 7 | Compacité autour du ballon (m) | banc | `50b077c` | hors de ± 5 % |
| 8a | Distance défense-milieu sans ballon (m) | banc | `50b077c` | hors de ± 5 % |
| 8b | Distance milieu-attaque sans ballon (m) | banc | `50b077c` | hors de ± 5 % |
| 9 | Pressings suivis d'une récupération en 5 s (part) | banc | `50b077c` | baisse, hors de − 5 % |
| 10 | Couverture du presseur (part) | banc | `50b077c` | baisse, hors de − 5 % |
| 11 | Buts en transition (15 s ou moins après la récupération), par match | banc | `50b077c` | hausse, hors de + 5 % |
| 12 | Buts sur second ballon, par match | banc | `50b077c` | **seuil absolu** : hausse d'au moins 0,05 par match **et** significatif après Holm (0,13 par match : une bande de 5 % ferait 0,0065) |
| 13 | Ballons libres disputés par match | banc | `50b077c` | hors de ± 5 % |
| 14 | Hors-jeu par match | banc | `50b077c` | hors de ± 5 % |
| 15 | Course au-dessus de 19,8 km/h par joueur, une ligne par poste (AD, AG, BU, DC, LB, MC, MDC, MOC, RB) | banc | `50b077c` ; **exception MDC et MC** : base d'après le `L117` (`mesures/L117-apres-100.json`, `bafb323`, règle B acceptée, graines 0 à 99, PC ; banc inchangé depuis) | hors de ± 5 % |

Famille : 25 tests (15 métriques, dont 2 pour les arrêts, 2 pour les distances et 9 postes pour la charge). **xG en transition** : retiré (absent du banc ; la ligne 11 couvre la question ; décision du propriétaire du 11/12/2026).

**Exceptions motivées** :
- **Figés (ligne 5)** : décision du propriétaire du 11/12/2026 (`L119d`) : base = état après le `L119`, régression de + 75 % sur le moteur d'avant documentée et acceptée comme réserve du `L119` (« + 78 % de figés réels sur DC, causés par la loi proportionnelle L119, acceptés comme prix des gains validés »). La porte mesure si le bloc est en état d'avancer, pas le coût du `L119`. Dégradation visible (couverture, placement des DC) -> diagnostic ciblé de la loi du `L119`, pas de rustine.
- **Charge MDC et MC (ligne 15)** : réserve du `L117` acceptée le 11/12/2026 (« GO option 1, accepte la règle B ») : course rapide MDC + 5,5 % et MC + 5,1 % contre `50b077c` sur 200 matchs. Contre `50b077c` ces deux lignes seraient rouges par construction ; elles se lisent contre la base d'après le `L117`. Leur écart contre `50b077c` est **rapporté pour information** (« dette acceptée, non bloquante »).

**Lecture seule (sans verdict, rapportées)** :
- Mesures reprises du `L107` : dimensions du bloc (longueur et largeur, avec et sans ballon) contre le repère réel 31-46 x 35-48 m ; corrélation latérale (coulissement sur 2 s, sonde du bloc) ; bascule des revenants (dispersion de la prise de rôle et du premier pas, sonde du bloc, `L105`).
- **Sauts de la ligne sans ballon** (`L120`, `scripts/sonde_hauteur_ligne.py`, 14,6 par minute au `L119`, dont 9,48 à la passe) et retournements en profondeur de la dernière ligne : **dette connue, non-régression** (deux corrections retirées au `L120`).
- **Teamwork et Work Rate** (réserve A2 de l'expert du `L119`) : effet de Teamwork sur la distance (+ 1,2 km entre 99 et 11) contre Work Rate (+ 1,5 km) et sur l'allure de fermeture d'une ligne de passe ; double comptage confirmé -> diagnostic ciblé, pas d'ajustement d'allure.
- Points du `L119` : arrêts défense replacement 5,98 pour un plafond de 6,0 ; part au-dessus de 19,8 et 25 km/h ; chevauchements corrigés.

**Écarts du `L105` (réserve A1 de l'expert du `L105`, acceptée comme réserve et non comme « dans le bruit »)** : présents sur les graines 0 à 99 (`mesures/L105-comparaison.log`, significatifs après contrôle des fausses découvertes) : **rejoués sur les graines 100 à 199**, en paire `16bdc2d` (avant `L105`) contre `eeded09`, dans cet ordre de priorité : (1) **face-à-face du gardien par match** (56,5 -> 61,5, + 9 % ; un changement de la décision de retour des joueurs de champ ne devrait pas toucher le gardien) ; (2) rôle « repli » après une attaque de la surface (− 1,1 point) ; (3) hauteur du bloc sans ballon après la 90e (− 1,5 m) ; (4) passes de plus de 30 m du gardien libre, Vision 65 et plus (+ 14,4 points, sous-groupe de 11 matchs) ; (5) contrôles ratés, Stamina 0-40, minutes 0-15 (+ 8,7, sous-groupe de 11 matchs). Sens attendu : **aucun effet**. Chacun testé seul à 95 % (critère déclaré) : vert si non significatif ou de sens opposé ; rouge si le même sens se confirme. Face-à-face rouge -> **diagnostic ciblé, pas de patch**. S'ajoute la **part du temps de décision en replacement, sans ballon, jugé urgent** avant / après (sonde du bloc), lecture directe de l'effet du `L105`.

**Relevés** (graines 0 à 99, PC) :
- Référence `50b077c` : `mesures/L119b-base-trace-100.json`, `L119b-base-suivi-100.json` (sondes inchangées depuis, vérifié le 11/12/2026 : `git diff ee414ba eeded09` vide sur `sonde_trace_sans_ballon.py` et `sonde_suivi_place.py`) ; banc `L116-apres-100.json` (banc inchangé depuis `bafb323`).
- Exceptions : figés `L119d-bloc-100.json` ; charge MDC et MC `L117-apres-100.json`.
- Candidat `eeded09` : banc `L105-apres-100.json`, bloc `L105-apres-bloc-100.json` (code du commit, figé pendant la série) 
- Candidat, traces et suivi : `L121b-cand-trace-100.json`, `L121b-cand-suivi-100.json` (révision `eeded09`, worktree) ; sauts de ligne `L121b-cand-ligne-100.log`.
- Tableau de la porte : `mesures/L121b-porte-a.log` (24 verts, 1 rouge : course rapide des DC + 5,8 %).
- Rejeu (graines 100 à 199) : banc `L121b-50b077c-banc-g100-199.json`, `L121b-16bdc2d-banc-g100-199.json`, `L121b-cand-banc-g100-199.json` ; sonde du bloc `L121b-16bdc2d-bloc-g100-199.json`, `L121b-cand-bloc-g100-199.json` ; script `mesures/L121b-rejeu.py`, sortie `L121b-rejeu-g100-199.log` (DC + 2,1 %, non confirmé ; écarts du `L105` non confirmés).
- Verdict du propriétaire : voir `L121b`.

## Tableau des dettes (permanent ; décision du propriétaire du 12/12/2026)

Une ligne par dette, jamais regroupées (les lignes 4 et 5 sont deux postes et deux causes) ; chaque ligne a un ticket de suivi ouvert ou la porte qui la relit (une ligne sans ticket ouvert ni porte de relecture bloque la fusion). Mis à jour à chaque porte et à chaque ticket qui touche une dette. Valeurs PC, 100 matchs, graines 0 à 99 sauf mention.

| # | Dette | Valeur actuelle | Référence | Seuil | Ticket de suivi | Relecture |
|---|---|---|---|---|---|---|
| 1 | Joueurs figés, DC d'abord (loi du `L119`) | 3,81 DC par match (14,1 tous postes) ; porte A 14,6 | après le `L119` (`L119d`) | non amplifiés | réserve du `L119` (`L119d`) ; suivi `L124` | porte A faite (verte) ; porte D |
| 2 | Coulissement latéral (retard des joueurs sur leur place) | joueurs 0,25 contre place 0,39 ; `L125` (12/12/2026) : non attribuable selon la lecture par fenêtre ; règle muette selon la lecture par rôle dominant, où les rôles autres que replacement portent environ 30 % ; changements de rôle et cible pèsent lourd, la part cible n'est nulle qu'en moyenne ; poursuite classée sur un quart de l'écart seulement (résidu d'exécution) | `L116` | 0,30 ou plus | suite au propriétaire : diagnostic complémentaire recommandé (`L125`, option a), la porte C seulement si le mouvement est en cause | porte D |
| 3 | Sauts de la ligne sans ballon | 14,6 par minute (`L120`) ; porte A 14,5 | `L116` | − 30 % | `L120` (clos sans correctif) ; suivi `L124` | porte A faite (dette, non-régression) ; porte D |
| 4 | Course rapide MDC et MC | + 5,5 % / + 5,1 % (200 matchs, `L117`) ; porte A, contre `main` : + 5,3 % / + 7,1 % | avant le `L117` | ± 5 % | réserve du `L117` ; suivi `L124` | porte D |
| 5 | Course rapide DC | + 3,9 % [+ 1,9 ; + 6,0] (200 matchs, porte A) | avant le `L117` (`main` `50b077c`) ; base de surveillance `eeded09` | ± 5 % | réserve A1 de l'expert du `L121b` (chaîne `L117` à `L119`) ; suivi `L124` | porte D |
| 6 | Teamwork dans la distance parcourue : **double comptage confirmé** (`L126`, 12/12/2026) sur l'allure de retour à sa place | + 1,21 km par joueur entre Teamwork 99 et 11 ; à distance égale de sa place, Teamwork fait varier l'allure demandée de + 42 % à + 363 % sous 9 m (nul au-delà), Work Rate de + 36 % à + 56 % à toute distance | avant le `L119` | Teamwork ne fait plus varier l'allure de retour de plus de 5 % hors contexte déclaré | `L128` (livré le 12/12/2026, option 3) : Teamwork dans ± 2 % à distance égale, écart de distance 99 - 11 : − 0,19 km ; **dette levée** à la clôture du `L128` | porte D |
| 7 | Compensation (rôle) | 3,09 -> 3,43 par minute (+ 11 %) | avant le `L117` | stable | réserve A2 du `L117` ; suivi `L124` | porte D |
| 8 | Cinq écarts du `L105`, face-à-face du gardien d'abord | 0 à 99 : face-à-face + 9 % ; 100 à 199 : aucun confirmé (+ 2,6 %, p = 0,20) | avant le `L105` (`16bdc2d`) | dans le bruit | réserve A1 de l'expert du `L105` ; suivi `L124` | porte A faite (verts) ; porte D |
| 9 | Test de scène du `L105` : départ arrêté (accélération ignorée par `return_time_s`) | sous-estimation de 12 à 46 % au `L105` (cas variés par Teamwork) ; remesurée au `L127` (PC, 13/12/2026) après le `L128`, cas variés par Acceleration (décision du propriétaire du 13/12/2026) : à 5 m, 52,9 % / 50,6 % / 45,4 % pour Acceleration 11 / 55 / 99 ; à 15 m, 28,9 % (Acceleration 11) | `main` `dacd497` | documentée et bornée (à 3 points de la mesure) | `L127` (test `test_the_urgency_estimate_ignores_acceleration_from_a_standing_start`) ; corriger l'estimation serait un autre ticket, sur décision du propriétaire | **limite connue, bornée** : tout changement de l'accélération ou de l'estimation fait échouer le test ; porte D |
| 10 | Volume de course après le `L128` (retour à pleine allure jusqu'à 1 m de sa place) | km par joueur de champ 12,89 -> 13,63 (+ 5,8 %, IC95 + 5,0 à + 6,5 %) ; hausse au trot, course au-dessus de 19,8 km/h inchangée par poste ; perte de course intense en fin de match non dégradée | `L105-apres-100` (moteur `d35176f`) | aucune cible avant `L80` ; nouvelle référence de la porte D | calibration (`L80` à `L82`), décision du propriétaire du 12/12/2026 ; **dette ouverte** après la fusion du `L128` (12/12/2026, `a8f0f34`) | porte D (contre la référence du `L128`) |
| 11 | Arrêts en possession, tenir sa place (ligne 3b de la porte A) après le `L128` | 5,05 -> 5,50 par minute (+ 9,0 %, rouge après Holm) | `L121b-cand-trace-100` (moteur `d35176f`) | diagnostic avant fusion ; **pas un artefact d'étiquette** (12/12/2026 : la clé de la 3b est le rôle, pas l'action affichée ; temps dans le rôle + 0,7 %, arrêts + 9,8 % par match) : vrais arrêts. **`L129`** : 98 % de la hausse à moins de 1 m de sa place, cycles arrêt-départ-arrêt en 3 s ou moins + 59 % (58 % de la hausse), arrêts plus courts (1,34 → 0,79 s) ; option (a) retenue par le propriétaire le 12/12/2026 (viser la glissade de sa place) ; **`L131`** : glissade en régime mixte (sauts 17 % du déplacement, vraie discontinuité 2,8 par minute), une vitesse lissée ou bornée est nécessaire ; contrôle visuel fait (match 0, Zakaria, 9:27-9:47 : 6 arrêts à l'écran, chacun avec un demi-tour) : à-coups visibles, (a) prioritaire ; **`L132a`** : 72 % des sauts de place en possession viennent du placement de construction en tout ou rien ; contrat (a) (`L132`) validé le 12/12/2026, exécution après le `L133` (correction de la construction), le rejeu de la série « avant » et le refigeage des seuils | `L132` après `L133` ; `L128` fusionné dans `main` le 12/12/2026 (`a8f0f34`), **dette ouverte** (décision du propriétaire : pas de clôture implicite) | porte D |
| 12 | Ligne 4 de la porte A (cibles à 10 m/s ou plus) : la sonde lisait l'étiquette « tenir sa place » (`_legit`, `sonde_trace_sans_ballon.py`), donc la tolérance de Teamwork | **corrigée au `L130`** (13/12/2026) : `_legit` lit le rôle et la cible réelle ; biais de l'ancienne sonde − 3,6 % avant le `L128`, − 4,2 % après ; écart du `L128` avec la sonde corrigée + 1,4 % (IC95 + 0,5 à + 2,3 %), au lieu de + 2,1 % : verdict vert confirmé | **nouvelle référence de la porte D** : `L130-main-trace-100.json` (moteur `main` `1ba1979`, L133 compris, sonde corrigée), 23,15 par minute ; `d35176f` : 22,79 ; `a8f0f34` : 23,11 | ± 5 % (bande de la porte A) | `L130` (livré) ; **dette levée** à la clôture du `L130` | porte D (contre `L130-main-trace-100.json`, sonde corrigée ; jamais contre un relevé de l'ancienne sonde) |

## Réserve A3 du `L128`, reformulée par le propriétaire (12/12/2026)

Formulation de l'expert refusée (« NO GO sur A3 telle qu'elle est formulée ») : sa prémisse, un effet de seuil dans les figés, est démentie par le code (`sonde_bloc.py:155-167` ne lit ni la tolérance ni la part de retour). Réserve acceptée à la place, mot pour mot :

> « La baisse des figés (−63 %) est un progrès comportemental, pas un effet de seuil : la sonde ne lit pas Teamwork. Cependant, la ligne 4 (cibles >10 m/s) lit l'étiquette via `_legit` et dépend donc de Teamwork. Son verdict vert au L128 est valide aujourd'hui, mais la métrique sera corrigée avant d'être utilisée comme référence de porte D — sinon elle mesurera une chose différente après L128 qu'avant. »

Suivi : dette n° 12, ticket `L130`.

Levée au `L130` (13/12/2026) : relevés `L130-d35176f-trace-100`, `L130-a8f0f34-trace-100`, `L130-main-trace-100` (PC, graines 0 à 99, même calcul que `scripts.porte`), comparaison `mesures/L130-ligne4.py` et `L130-ligne4.log`. Tout relevé de la ligne 4 antérieur au `L130` (dont `L121b-cand-trace-100` et `L128-apres-trace-100`) reste lisible contre un relevé de la même sonde, jamais contre un relevé de la sonde corrigée.

## Trace du contrat pour le contrôle qualité (leçon du `L121b`, 12/12/2026)

Le QC n'a ni `git` ni horodatages : le dossier de clôture d'une porte joint **le commit qui porte le contrat** (`git log -1 --format="%h %ci" -- docs/agents/portes.md` au lancement des séries) et **l'heure de chaque relevé** (`ls -l --time-style=full-iso` des sorties), pour qu'il vérifie que le contrat précède les séries.
