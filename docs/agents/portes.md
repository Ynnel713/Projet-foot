# Portes du chantier `v2-realisme`

Une porte dit si le moteur est en état de passer au thème suivant. Décision du propriétaire du 10/12/2026 (ticket `v2-realisme/L115`) : 3 portes avant la calibration (A cœur collectif, B duels et technique, D entrée en calibration, qui reprend le thème C) ; **aucun lot du thème suivant ne démarre sans porte verte** ; chaque ticket du thème lit au moins les métriques de sa porte. Outillage : ticket `L121a` ; porte A jouée : `L121b`.

**Ordre unique des phases (décision du propriétaire du 13/12/2026, ticket `v2-realisme/L136`)** : une porte par phase, chacune ouvre la phase suivante. Porte A (`L121`) : verte, inchangée. **Porte 0** moteur sain (`L141`) ; **porte 1** structure d'équipe (`L142`) ; **porte 2** défense (`L54`) ; **porte 3** gardien (`L106`) ; **porte 4** attaque (`L144`) ; **porte 5** entrée en calibration (`L124`, ex-porte D). La porte B (`L122`) est **remplacée** par les portes 2 et 4 ; l'exception « `L49` et `L50` n'attendent pas la porte B » est levée. Le contrat de chaque porte (métriques, seuils, références) s'écrit ici avant sa série, selon la règle commune ci-dessous, et se fait valider par le propriétaire. Portes 1 et 2 : buts, tirs et face-à-face en lecture obligatoire (règle 4 du `L136`).

## Règle commune (toutes les portes)

- **Machine (DEC-301, 27/12/2026)** : le développement se fait en session cloud. Dans cette règle commune, « PC » et les commandes du PC se lisent « cloud » pour toute série nouvelle (équivalents, nombre de processus et liste des références à rejouer : `docs/agents/poste-cloud.md`). Les deux côtés d'une comparaison se jouent sur la même machine. Rejouer la **même révision, mêmes graines** sur l'autre machine n'est pas un déplacement de référence ; le changement de machine s'écrit quand même par une DEC datée avant la série. Seuils et bandes inchangés.
- **Seuils écrits ici avant la série**, jamais après. 100 matchs, graines 0 à 99, PC ; tests **appariés par graine** (écart candidat − référence, approximation normale, `bench_series.summary` et `p_value`).
- **Famille** : toutes les lignes testées d'une porte (une ligne par poste pour la charge) ; **correction de Holm à 0,05** dans la famille.
- **Rouge** : significatif après Holm **et** hors de la bande de la ligne dans le mauvais sens. Bande par défaut : **5 % de la référence** (règle d'or du `L115`). Une ligne peut porter un seuil absolu à la place de la bande (voir sa ligne).
- **Alerte** : significatif à 95 % sans correction et hors de sa bande, mais pas après Holm. Une alerte ou un rouge est **rejoué sur les graines 100 à 199** (mêmes révisions) ; puis le propriétaire tranche.
- **Lecture seule** : lignes rapportées sans verdict (contexte, dettes connues) ; elles ne disparaissent pas du rapport.
- **Référence par défaut** : la révision d'avant le thème. **Exception** : une dette acceptée par le propriétaire (réserve nommée) se compare à la base d'après le ticket qui l'a créée, sinon la porte serait rouge mécaniquement sur une dette déjà tranchée (leçon du `L121`, section 9 de `revision-feuille-de-route.md`). Toute exception est écrite ici avant la série.
- **Trace conservée** : révisions, sorties brutes (banc, sondes), tableau de la porte cités ici ; la porte D (`L124`) vérifie qu'aucune métrique n'a glissé depuis.
- Script : `scripts/porte.py` (lit les relevés JSON du banc et des sondes, rend le tableau).
- **Garde du risque de passe** (P1 du `L139a`, décision du propriétaire du 14/12/2026 : « une ligne de contrôle », pas un ticket), rejouée à chaque porte : la chance de réussite qu'évalue le passeur reste calée sur le moteur. Mesure : sonde `.scratch/v2-realisme/mesures/L139a-sonde.py` (100 matchs, graines 0 à 99, PC), puis `L38b-analyse.py controler` ; seuil (critère K1 du `L139a`) : passes au sol, au plus 1 tranche de chance hors de l'IC à 95 % et écart global d'au plus 1 point ; tranche 0 à 0,5 m près du passeur suivie à part sans verdict (61 % contre 50 % au `L139a`, 740 passes ; A1 de l'expert). Rouge : diagnostic de la table de coupe (R6) avant toute retouche ; ligne rapportée avec les métriques de la porte.
- **Décisions de niveau 3 en attente** (décision du propriétaire du 18/12/2026, audit de la feuille de route, lot 4, DEC-148) : chaque contrat de porte porte un point « décisions de niveau 3 en attente, soumises en une fois ». Les questions de niveau 3 de Fred qui ne bloquent pas le ticket en cours y sont inscrites et soumises au propriétaire en une seule séance, à la porte (ou à la fin de la phase) ; celles qui bloquent le ticket en cours restent posées une par une. La ligne « niveau 3 » de `CLAUDE.md` (section « Sous-agents », `fred`) est alignée sur cette règle depuis le 18/12/2026 (décision du propriétaire : « Aligner CLAUDE.md », DEC-148) : le regroupement s'applique.
- **Dérive cumulée (DEC-256), bloquante dès la porte 3** : les 12 lignes de la batterie (section « Batterie de non-dégradation ») se comparent aussi à une **référence fixe, la porte 1** (`236986c`, `L142-cand-banc-100.json` ; rejeu `L142-cand-banc-g100-199.json`), même bande max(± 5 %, ± 1,96·SE appariée). Sortie dans le sens de la dégradation, confirmée sur les graines 100 à 199 : porte bloquée. Lignes témoins (buts, tirs, face-à-face) : même lecture, jamais un réglage de volume (règle d'or). La référence ne se déplace que si la mesure a changé de contenu ou si la cause est prouvée, par une DEC **datée avant la série**. Déplacements en vigueur : ballons libres (n° 18) et courses rapides (ligne 9 de la batterie, DC, MDC), référence `L188-apres-100.json` (rejeu `L188-apres-rejeu-100-199.json` ; DEC-214, DEC-215, DEC-256). Déplacement **définitif** depuis la DEC-322 (28/12/2026) ; une sortie de bande se lit aussi contre `236986c`, et un retour vers la porte 1 n'est pas une dégradation. Aucune exception pour les pressings suivis d'une récupération (D-82, porteur `L27`, DEC-294, rendez-vous bloquant à la porte 3).
- **Fidélité aux attributs (DEC-257), bloquante aux portes 3 et 4** : tableau d'`ATT-02` rejoué sur le candidat. Porte 3 (`L106`) : rouge si un attribut de défense ou de gardien n'a pas d'effet établi dans le bon sens entre 60 et 85, ou si un attribut déjà visible ne l'est plus (seuil de 15 %, `docs/ATTRIBUTS_VISIBLES.md`). Porte 4 (`L144`) : même critère pour l'attaque. La liste des attributs de chaque porte, le sens attendu, la puissance et la suite d'un résultat « trop peu de matchs » (scène fixe ou rejeu, pas rouge d'office, puis le propriétaire tranche ; une absence d'effet démontrée reste rouge) sont ceux du contrat d'`ATT-02` ; une tendance (Rushing Out, Eccentricity, Aggression) demande un effet visible, sans « bon sens » (précisions du propriétaire du 24/12/2026, DEC-257). La phase 3 ne démarre pas sans `ATT-02a`, `ATT-02b` et `ATT-02d` livrés et Throwing (D-94) tranché : c'est fait (25/12/2026 ; suspension levée de justesse, `ATT-02e`, DEC-282) ; `ATT-02c` (attaque et physique) ouvre la phase 4 et sert de point de départ à la porte 4 (DEC-280).
- **Tableau de bord d'effet écran (DEC-258)** : ses **deux indicateurs validés** sur les quatre essayés (`methode/ECRAN-01`, 24/12/2026 ; dette D-84 pour les deux autres) sont rapportés à chaque porte et à chaque lot systémique, contre le moteur d'avant : (1) course inutile après une passe, en mètres par match ; (3) part des attaquants sans ballon laissés seuls à 25 m du but ou moins. Bande max(± 5 %, ± 1,96·SE appariée), 100 matchs, graines 0 à 99, environ 15 min par moteur. Commande, lancée à la racine du moteur à mesurer : `C:\simulafoot\.venv\Scripts\python.exe C:\simulafoot\scripts\tableau_ecran.py jouer 100 --debut 0 --processus 18 --json <chemin complet>.json`, puis, dans `C:\simulafoot`, `.venv\Scripts\python.exe -m scripts.tableau_ecran comparer avant.json apres.json`. Référence du moteur `256fb3e7` : `.scratch/methode/mesures/ecran01-reference-100.json` (1 545 m ; 20,8 %). Lecture : une hausse de (1) ne se lit comme une dégradation que si la part partie à 2 m ou moins du ballon (information) monte aussi, car le repli normal derrière une passe y compte ; une baisse de (1) peut venir de pressings perdus : 21 % des mètres comptés sont ceux d'un joueur qui arrive à 2 m du ballon dans les 2 s suivant la réception, lire aussi la part « sans arrivée » (1 222 m) ; (3) compte les attaquants hors-jeu, laissés seuls à raison (46 % des attaquants seuls sur les graines 0 à 39) : une ligne qui monte bien le fait monter ; une hausse de (3) ne se lit donc comme une dégradation que si la part « hors-jeu exclus » (13,4 %) monte aussi ; un tableau vert ne dit rien du porteur dévié ni de l'hésitation.
- **Contrat et conclusion (DEC-260)** : quand Fred a écrit un contrat, il ne conclut pas dessus ; la session applique la règle écrite d'avance, l'expert vérifie, le propriétaire tranche les cas ambigus.
- **Contrôle complet du test « attribut 99 contre 11 »** (DEC-034, ticket `L138a`), rejoué à chaque porte : `.venv\Scripts\python.exe -m pytest tests/test_attribut_99_contre_11.py -q -p no:cacheprovider -n 0 -m integration` (graines de scène 0 à 31, environ 19 min sur le PC) ; un couple non déclaré ou une ligne de la table qui ne sert plus fait échouer.

## Validation des sondes de comportement avant série (règle du propriétaire du 20/12/2026, DEC-185)

Règle de méthode, documentation seule, pour **toute sonde de comportement** (portes et tickets), après les instruments démentis du `L20b1` (DEC-182, DEC-184 ; leçon en section 9 de `revision-feuille-de-route.md` ; point 6 ajouté par DEC-187) :

1. **Validation obligatoire avant série** : la sonde tourne d'abord sur l'ancien moteur et sur un petit échantillon de cas vérifiés à la main (lecture des traces), et doit retrouver les chiffres connus de la base. Aucune série n'est lancée sans cette validation.
2. **Cas limites testés** : chaque catégorie et chaque seuil de la sonde doit être atteignable sur données réelles (par exemple, vérifier qu'une catégorie n'est pas vide par construction).
3. **Essai de 2 matchs = contrôle technique, jamais décision** : il ne fixe aucun seuil, aucun critère, aucune règle de décision.
4. **Toute correction d'instrument est écrite au ticket avant la série suivante**, avec la raison et l'essai vu signalé (amendement par une DEC) ; la série échouée reste archivée, non effacée.
5. **La sonde ne simule pas un comportement que le moteur n'a pas sans le dire** ; si le moteur est en cause : dette nommée (`docs/DETTES.md`), pas de contournement dans la mesure.
6. **L'indicateur qui décide du verdict mesure l'effet attendu à l'écran, pas un proxy géométrique** (ajout du 20/12/2026, DEC-187, après la réserve A2 de l'expert au `L20b`) : le ticket écrit en une ligne l'effet attendu (ce que fera le joueur ou le ballon) et l'indicateur qui le mesure ; un proxy est autorisé s'il est déclaré comme tel et accompagné d'un indicateur direct (par exemple direction du porteur, pertes) ; un indicateur incapable de distinguer l'effet visé ne peut fonder ni un retrait ni une validation.

**Contrôleur de sonde (DEC-260)** : avant chaque série, `simulafoot-test-advisor` relit la sonde et les critères (pas le code du ticket) et rend `SÉRIE POSSIBLE` ou `À CORRIGER` ; son rapport est cité au ticket.

Le rapport de chaque ticket qui lance une série cite la validation faite (cas vérifiés, chiffres de la base retrouvés, atteignabilité des catégories, effet attendu et indicateur qui le mesure). Contrôle au lancement : point « Avant de lancer » de `docs/agents/poste-pc.md`, section « Vitesse des séries et des sondes ».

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

## Porte 0 — moteur sain (`L141`)

**Statut du contrat** : proposé le 15/12/2026 ; **validé par le propriétaire le 15/12/2026** (« Ok avec Fred » : Q-L141a tranchée en (a), Q-L141b selon l'avis de Fred ; DEC-054). Série après le `L156` (P3).

**Candidat** : pointe de la branche `claude/v2-realisme-porte0` (`f0f731f` = `main` `b0d3924` + les correctifs systémiques de la phase 0 : `L134`, `L138b`, `L140a`, `L140b`, `L140c`, `L151` avec `L154`, `L153`), plus le `L156` (retrait de P3, Q-L141a). **Référence par défaut** : moteur de `main` `b0d3924`, identique à `df42ca3` (`L133`) : aucun commit de `v2engine/` entre les deux. Graines 0 à 99, PC, 12 processus au plus.

### Critères

| # | Critère | Vert si |
|---|---|---|
| 1 | Aucune rustine active au sens du `L115` | R1, R2, R5, R9, R10 retirées (vérifié dans `v2engine/` le 15/12/2026) ; R3, R4, R7, R8 (calibrations précoces) renvoyées à `L80` ; **P3** (`LANE_CLOSED_DROP`, `decision.py:122`) : retirée par le `L156` (Q-L141a) ; **`ABANDON_LEAD_S`** (`gardien.py:61`, dette n° 15) : **seule exception écrite**, reprise en phase 3 (Q6 du `L139b`, confirmée le 15/12/2026, Q-L141b) ; **Q4** du `L139b` (`save_shares` lit la chance d'avant la frappe) : **pas une rustine** (le modèle lit la mauvaise grandeur, rien n'est posé là où le défaut se voit ; avis de Fred) : dette de modèle n° 19, porte 3. Une rustine présente, non retirée et non couverte par une exception écrite ici : **rouge**. |
| 2 | Tests du registre des couches (`L137`) et « attribut 99 contre 11 » (`L138`) | suite complète verte sur le candidat ; contrôle complet `-m integration` (graines de scène 0 à 31) vert (règle commune) |
| 3 | Porte A rejouée, lignes 1 à 15 | aucune ligne rouge après rejeu (règle commune : alerte ou rouge rejoué sur les graines 100 à 199, puis le propriétaire tranche) ; références ci-dessous |
| 4 | Tableau des dettes relu | chaque ligne a un ticket ouvert ou une porte de relecture ; lignes 18 et 19 ajoutées (ci-dessous) ; dette n° 13 tranchée (ci-dessous) |
| 5 | Témoins de la règle 4 : buts, tirs, face-à-face | **lecture seule**, contre la référence par défaut (`bench_series --comparer`) ; jamais une cible. Le compte des face-à-face baisse mécaniquement avec la nouvelle définition (`L153`) : il se lit avec la part du temps du gardien en face-à-face |
| 6 | Garde du risque de passe (règle commune, K1 du `L139a`) | passes au sol : au plus 1 tranche hors de l'IC à 95 % et écart global d'au plus 1 point ; tranche 0 à 0,5 m suivie sans verdict |

### Références de la porte A rejouée (critère 3)

| Lignes | Référence | Raison |
|---|---|---|
| 1 à 4 | `mesures/L130-main-trace-100.json` (sonde corrigée, moteur `1ba1979`, identique à `b0d3924` pour `v2engine/`) | référence par défaut |
| 5 | `mesures/L133-apres-bloc-100.json` | référence par défaut, comme au `L140c` |
| 6 | `mesures/L133-apres-suivi-100.json` | référence par défaut |
| 7 à 12, 14 ; ligne 15 BU, DC, RB | `mesures/L133-apres-100.json` | référence par défaut |
| 13 (ballons libres disputés) | **exception** : `mesures/L140b-apres-100.json` | dette acceptée au `L140b` (« oui, j'accepte la ligne rouge », 14/12/2026), dette n° 18 |
| 15, AD, AG, MOC, MC, LB, MDC | **exception** : `mesures/L140c-apres-100.json` | dette acceptée au `L140c` (dette n° 17) ; l'exception MC et MDC du `L117` ne s'applique pas à cette porte |

- **Lecture des exceptions, écrite avant la série** : `L140b-apres` et `L140c-apres` sont mesurés sur `9353cc5` + un seul correctif (moteur de `9353cc5` identique à `b0d3924`, `git diff` vide sur `v2engine/`, vérifié le 15/12/2026). L'écart du candidat contre elles mesure ce que **le reste de la phase 0 ajoute à une dette déjà acceptée** : une ligne rouge se lit « dette aggravée par les autres correctifs », jamais « dette du `L140b` ou du `L140c` ».
- **Lignes « info »** (sans verdict, hors famille) : lignes 13 et 15 (six postes) contre la référence par défaut ; MC et MDC contre `L117-apres-100.json` (dette n° 4, relue à la porte D).
- Famille : 25 tests, comme la porte A.
- **Outils inchangés** : sondes de trace, de suivi, du bloc, `bench_series` et `porte.py` identiques entre `b0d3924` et `f0f731f` (vérifié le 15/12/2026). `measure_v2.py` et `v2_indicators.py` ne changent que des compteurs du `L151` et du `L153` (crochet `long_touch_velocity` à la place de `lost_carry_outcome`, gestes ratés, part du temps en face-à-face), aucune clé lue par la porte. **Contrôle avant la série** : graines 0 à 4 du moteur `b0d3924` rejouées avec les scripts du candidat ; clés de la porte A identiques à `L133-apres-100.json` : références gardées ; sinon, référence complète rejouée sur `b0d3924` (banc et trois sondes) et bases `L140b` et `L140c` reprises.
- **Outillage** : `scripts/porte.py` reçoit une table « 0 » (rôles `banc-l140b`, `banc-l140c`) ; aucun code moteur.

### Dettes relues à cette porte (critère 4)

- **Dette n° 13** (virages lents) : relevé du `L134` (340 virages consécutifs à 0,5 m/s par 90 min, au-dessus de 204 ; « cible qui bouge » 80 % des virages contre 68 % au hasard) ; contrôle à l'écran des 5 cas tirés (`mesures/L134-tirage.log`, réserve A1 du `L134`) fait avant la série. Diagnostic en fin de phase 0 si une cause porte la moitié des virages lents **au-delà de son repère au hasard** ou si 3 cas sur 5 montrent un à-coup visible ; sinon, porte D.
- **Dette n° 3** (sauts de la ligne sans ballon) : `sonde_hauteur_ligne`, lecture seule, non-régression contre 14,5 par minute (porte A).
- Dettes n° 15 à 19 : vérifier ticket et porte de relecture.

### Relevés et verdict (16/12/2026, `L141`)

- Contrôle avant la série : scripts du candidat incompatibles avec `b0d3924` (crochet `long_touch_velocity` du `L151`) ; diff des scripts relu (aucune clé de la porte touchée) ; graines 0 à 4 de `b0d3924` rejouées : 0 écart sur 3 809 clés avec `L133-apres-100.json` (`mesures/L141-controle-g0-4.py`) : références gardées.
- Candidat `df572f6` (code figé pendant les séries, relevés du `L156`) : banc `L156-B-apres-100.json`, trace `L156-B-trace-100.json`, suivi `L156-B-suivi-100.json`, bloc `L156-B-bloc-100.json`, garde K1 `L156-B-k1-controle.log` ; tableau `mesures/L156-B-porte-0.log` (24 vertes, ligne 2 rouge + 5,6 %).
- Rejeu de la ligne 2, graines 100 à 199 : `L141-ref-trace-g100-199.json` (`b0d3924`), `L141-cand-trace-g100-199.json` ; `mesures/L141-rejeu.py`, `L141-rejeu-g100-199.log` : + 4,5 % ± 1,7 %, dans la bande : rouge non confirmé ; 200 graines + 5,0 % [+ 3,8 ; + 6,3] (garde de Fred tenue) ; DEC-059 : dette n° 21.
- Dette n° 13 : DEC-058, `mesures/L141-ecran-virages.py` (0 à-coup sur 5) : porte D. Dette n° 3 : `mesures/L141-ligne.py` (non-régression tenue). Témoins : `mesures/L141-temoins.log`. Suite : 4 476 passés, 5 ignorés ; contrôle complet « attribut 99 contre 11 » : `mesures/L141-attribut-99-11.txt`.
- **Verdict** : porte 0 verte (critères 1 à 4 et 6 verts, critère 5 rapporté). Détail : ticket `L141`.

### Questions au propriétaire (avis de Fred, niveau 3, 15/12/2026 ; réponse du propriétaire du 15/12/2026 : « Ok avec Fred »)

- **Q-L141a, P3 (`LANE_CLOSED_DROP` = 0,3)** : après s'être retourné avec le ballon, le porteur renonce à sa passe si la ligne s'est assez fermée, selon un seuil posé pour ramener les abandons de 65 à 16 par match. (a) Fred : on le retire maintenant, par un ticket de fin de phase 0 (diagnostic, puis le porteur redécide une seule fois, sur ce qu'il voit à la fin de sa rotation ; `OPEN_LANE_PROBABILITY` part avec la fonction s'il n'a pas de repère) ; la porte 0 l'attend ; si la redécision ne tient pas sans grandeur nouvelle, retrait seul et cause rangée en phase 4. (b) On le garde jusqu'à la phase 4 : la porte 0 passe avec une rustine connue, contre la règle « Aucune rustine ».
- **Q-L141b, `ABANDON_LEAD_S` = 0,3 s** : renvoyée à la porte 3 le 14/12/2026 (Q6 du `L139b`), alors que la règle du même jour dit de retirer toute rustine. Fred : seule exception écrite au critère (1), reprise en phase 3 avec la cause commune du gardien (environ un demi-tour tous les quatre matchs).

## Porte 1 — structure d'équipe et collectif (`L142`)

**Statut du contrat** : proposé le 19/12/2026 (avis de Fred, niveau 3) ; **validé par le propriétaire le 19/12/2026** : ligne 14, « A : dette, aggravation seule (Recommandé) » ; reste du contrat, « Valider le contrat (Recommandé) » (DEC-153). Écrit avant toute série de la porte.

**Candidat** : pointe de `claude/v2-realisme-staging` ; moteur du `L163` (`236986c`), aucun commit de `v2engine/` depuis ; changements moteur de la phase 1 : `L51b` (`134a5f2`), `L53b` (`fec89be`), `L159` (`79a2f72`, résultats identiques au bit près), `L163` (`236986c`). **Référence par défaut** : moteur de la porte 0, `df572f6` (= moteur de `main` `6b61a2b`) ; les dettes acceptées pendant la phase 0 (n° 17, n° 18) y sont comprises : aucune exception de la porte 0 ne s'applique, ni l'exception MC et MDC du `L117`. Graines 0 à 99, PC, 18 processus au plus, code figé pendant les séries.

### Lignes testées (famille de 27 tests, Holm à 0,05, bande de 5 % par défaut)

| # | Métrique | Source | Référence | Rouge si |
|---|---|---|---|---|
| 1 à 13, 15 | Lignes de la porte A (définitions inchangées ; ligne 15 : un test par poste, 9 postes) | banc, sondes de trace, de suivi, du bloc | `df572f6` : `L156-B-apres-100`, `L156-B-trace-100`, `L156-B-suivi-100`, `L156-B-bloc-100` | comme à la porte A ; ligne 12 en seuil absolu (0,05 par match) |
| 14 | Hors-jeu par match | banc | **exception** : `L53b-apres-100.json` (moteur du `L53b`, avant le `L163`) | hors de ± 5 % |
| 16 | Retournements en profondeur de la dernière ligne, par joueur et par minute (garde du `L51b`) | `sonde_hauteur_ligne` | `df572f6` : `L141-cand-ligne-100.json` (8,88) | hausse, hors de + 5 % |
| 17 | Sauts de la ligne sans ballon (plus de 0,5 m en un pas), par minute d'équipe sans ballon (dette n° 3 / D-10, qui passe de la lecture seule à une ligne avec verdict) | `sonde_hauteur_ligne` | `df572f6` : `L141-cand-ligne-100.json` | hausse, hors de + 5 % |

- **Exception de la ligne 14** : la hausse du hors-jeu due au `L53b` (4,26 → 4,88 par match, + 14,6 %, cause voulue : le défenseur de trois-quarts voit l'attaquant dans son dos) est acceptée comme dette par le propriétaire, rattachée à D-08 (revue à la calibration). La ligne mesure ce que le reste de la phase (`L159`, `L163`) ajoute ; l'écart contre `df572f6` est rapporté en information.
- **Fenêtre de 5 s (DEC-127)** : les lignes 7 (compacité autour du ballon), 9 (pressings suivis d'une récupération en 5 s) et 10 (couverture du presseur) sont bâties, dans les deux séries, sur la même fenêtre fixe de 5 s (`TRIGGER_S` inchangé, `L170` retiré) ; agrégats sur tout le match, sans strate. Toute strate rapportée en lecture seule se définit par l'état du jeu (situation de l'équipe qui défend, moitié du ballon), jamais par un indicateur interne du moteur jugé.
- **Lignes 16 et 17** : valeurs par match (retournements rapportés au temps des joueurs de la dernière ligne ; sauts rapportés aux minutes d'équipe sans ballon de la sonde, pas de 0,1 s), moyennes appariées par graine (échelle propre, distincte des totaux imprimés par la sonde).
- **Outillage** : `scripts/porte.py`, table « 1 » (rôles `ligne-ref`, `ligne-cand`, `banc-l53b`, `banc-l117`, `banc-l133`) ; aucun code moteur.

### Contrôle des outils avant la série

Scripts changés depuis `df572f6` : `bench_series` (une ligne d'import de `scripts.processus`), `sonde_trace_sans_ballon` (même import ; décompte par poste ajouté pour D-12, ajout pur), `sonde_hauteur_ligne` (même import et 9 lignes) ; `measure_v2` et `v2_indicators` inchangés. Graines 0 à 4 du moteur `df572f6` rejouées avec les scripts du candidat (banc, sonde de trace, sonde de la ligne) : clés du contrat identiques aux références ci-dessus : références gardées ; sinon, référence de l'outil concerné rejouée sur `df572f6`.

### Témoins (règle 4 du `L136`), lecture seule

Buts par match, tirs par équipe, face-à-face (tirs et par match, avec la part du temps du gardien en face-à-face), contre `df572f6` (`L156-B-apres-100`, base des témoins de la phase 1, dette n° 20), `bench_series --comparer` avec `--criteres` ; jamais une cible. **Règle de la réserve A1 du `L51b`** (acceptée par le propriétaire) : point estimé au-dessus de + 5 % sur les buts ou les face-à-face : graines 100 à 199 rejouées ; hausse confirmée : diagnostic des ballons longs de passeurs pressés avant la phase 2, jamais un réglage de volume.

### Lectures seules (rapportées, sans verdict)

- **D-12** (sauts de place des centraux) : sauts de cible de plus de 1 m en un pas dans le même rôle, par poste (DC d'abord), par minute sans ballon du poste, sur le candidat (`sonde_trace_sans_ballon`, décompte ajouté) ; la part due au terme « porteur pressé » n'est pas mesurée par cet instrument ; porteur inchangé (« carrier à nommer — cas restant », rendez-vous au lot 3 de l'audit).
- **D-39** (côté faible) : `L162b-sonde-100` (pris sur le moteur du candidat : `git diff` vide sur `v2engine/` entre le `L162b` et le candidat) ; cité, non rejoué.
- **D-24** (hauteur de ligne) : relecture de statut seulement, non chiffrée, sans instrument.
- Dettes n° 4 (course rapide MC et MDC contre le `L117`) et n° 17 (six postes contre le `L133`) : lignes « info » de la table « 1 » ; n° 21 : ligne 2.
- Groupe de candidats au pressing (2,72 → 2,93 au `L163`), demi-tours du gardien en sortie (`L166`, après la calibration), appels en arc « porteur pas prêt » (réserve A2 du `L51b`), hors-jeu contre `df572f6`.
- Lectures seules de la porte A : dimensions du bloc contre le repère réel 31-46 x 35-48 m, corrélation latérale.
- **Non couvert à cette porte** : alignement en profondeur de la dernière ligne (aucun instrument) ; renvoyé à la porte 2 (`L54`), sans mesure inventée le jour de la porte.

### Règle commune et critère d'arrêt

- Garde K1 du risque de passe (`L139a-sonde`, 18 processus, puis `L38b-analyse.py controler`) et contrôle complet « attribut 99 contre 11 » (`-m integration`) ; suite complète.
- **Verte** si aucun rouge après rejeu (toute alerte ou tout rouge rejoué sur les graines 100 à 199, mêmes révisions, puis le propriétaire tranche), K1 tenu, contrôle 99 contre 11 vert, témoins rapportés selon la règle ci-dessus.
- **Arrêt** : un rouge confirmé sur les graines 100 à 199, ou une hausse confirmée des témoins, arrête la porte et remonte au propriétaire ; aucun correctif dans `L142`.

### Décisions de niveau 3 en attente (soumises en une fois, après le tableau)

Question pressing (a), (b) ou (c), avec D-34 à D-38 (D-36 d'abord) ; D-25 à D-28 ; D-08 (rendez-vous au premier `CAL-01`, le jour de la porte) ; D-12 ; alignement de la dernière ligne (renvoi à la porte 2).


### Relevés et verdict (19/12/2026, `L142`)

- Contrat : `docs/agents/portes.md`, section écrite à 08 h 49 (horodatage du fichier) avant la première série (contrôle à 08 h 55) ; validé par le propriétaire le 19/12/2026 (DEC-153).
- Contrôle des outils : graines 0 à 4 de `df572f6` rejouées avec les scripts du candidat (copie `C:\simulafoot-series\L142-ref`) : 0 écart sur les lignes du contrat, 0 sur toutes les clés communes (3 780 du banc, 42 de la trace, 11 de la ligne) (`mesures/L142-controle-g0-4.py`, `.log`) : références gardées.
- Candidat (moteur `236986c`, code figé) : banc `L142-cand-banc-100.json`, trace `L142-cand-trace-100.json`, suivi `L142-cand-suivi-100.json`, bloc `L142-cand-bloc-100.json`, ligne `L142-cand-ligne-100.json`, K1 `L142-cand-k1-100.json` et `L142-cand-k1-controle.log` ; tableau `mesures/L142-porte-1.log` : 23 verts, 3 rouges (13 ballons libres − 6,3 % ; 15 DC + 7,2 % ; 15 MDC + 7,4 %), 1 alerte (12 buts sur second ballon).
- Rejeu, graines 100 à 199 (banc, `L142-ref-banc-g100-199.json`, `L142-cand-banc-g100-199.json` ; règle écrite avant la lecture : chaque ligne seule à 95 %, `mesures/L142-rejeu.py`, sortie `L142-rejeu-g100-199.log`) : ligne 12 non confirmée ; lignes 13 (− 5,6 %), 15 DC (+ 9,3 %), 15 MDC (+ 6,4 %) confirmées ; attribution par les séries des tickets (`L142-attribution.log`) : `L163` pour les ballons libres (− 5,3 %) et les DC (+ 9,8 %), `L53b` (+ 5,2 %) et `L163` + 2,5 % puis + 2,3 % entre ses deux séries (bissection, puis Newton livré ; divergence de trajectoires du même moteur, non significative : ordre de grandeur du bruit entre deux séries) pour les MDC.
- Décision du propriétaire (19/12/2026, avis de Fred, DEC-154) : « A : trois dettes, relues porte 2 (Recommandé) » : dettes n° 18 étendue, n° 22 (nouvelle, D-41), n° 4 et 17 étendues ; `L164`, `L173` et `L175` déclarent ces lignes dans leurs critères contre le candidat de la porte 1.
- Témoins (`L142-temoins-comparaison.log`, critères déclarés) : buts − 0,12 par match (− 2 %, non significatif), tirs en face-à-face − 0,05, face-à-face du gardien − 1,0 par match (non significatifs), tirs par équipe − 0,93 (− 5 %, significatif) ; aucun point au-dessus de + 5 % : pas de rejeu des témoins.
- Garde K1 : 1 tranche hors de l'IC, écart global + 0,10 point : tenue. Contrôle « attribut 99 contre 11 » complet : 2 passés (`L142-attribut-99-11.txt`). Suite complète : 4 524 passés, 5 ignorés (`L142-suite.txt`).
- Lectures seules : D-12 (`L142-d12.log`) : DC 17,1 sauts de cible par minute sans ballon, tous postes 17,3 ; D-39 : `L162b-sonde-100` cité (même moteur) ; dettes n° 4 et 17 : lignes « info » du tableau ; hors-jeu contre `df572f6` + 19,2 % (info ; contre le `L53b`, − 4,5 %, vert).
- **Verdict** : porte 1 verte avec trois dettes acceptées (DEC-154). Ordre du jour : D-36 option B (`L173` activé) ; question pressing (b) ; D-25 à D-28, D-12, D-08, alignement de la dernière ligne selon l'avis de Fred (« Valider tout (Recommandé) »). Détail : ticket `L142`.
## Porte 2 — défense (`L54a`)

**Statut du contrat** : proposé le 23/12/2026 (avis de Fred, niveau 3 ; DEC-253) ; **validé par le propriétaire le 23/12/2026** : « Valider le contrat (Recommandé) ». Écrit avant toute série de la porte. Cadrage tranché par le propriétaire le 23/12/2026 : `L164c` « En phase 3, avec le L187 (Recommandé) » ; découpage « Trois, phase 3 après les trois (Recommandé) » ; références « Les accepter en dettes visibles (Recommandé) » ; règle 4 « Preuve pour tirs et face-à-face (Recommandé) ».

**Candidat** : pointe de `claude/v2-realisme-staging`, moteur de `256fb3e7` (`L57b`). **Référence par défaut** : candidat de la porte 1, moteur `236986c` (`L142-cand-*`). Changements moteur entre les deux : `L20a1`, `L152`, `L164b`, `L188`, `L55a`, `L55b`, `L191`, `L55c`, `L57a`, `L57b`. Graines 0 à 99, PC, 18 processus au plus, code figé pendant les séries.

**Déjà vu avant ce contrat** : le banc du candidat existe (`L57b-apres2-100.json`, graines 0 à 99, et `L57b-apres2-g100-199.json`) ; ses lignes de batterie (dont buts 5,90 → 5,41 et tirs par équipe 18,53 → 16,23 contre la base des témoins, hors-jeu, duels aériens) ont été lues à la clôture des `L55c`, `L57a` et `L57b`, sur les deux séries : ni la règle 4 ni le rejeu du banc ne sont à l'aveugle. Baisses du `L188` contre la porte 1 (lignes 9 et 15) connues, d'où leurs références. Ligne 18 : essai technique de 5 matchs vu (2,94 et 2,96 m), après la définition et le seuil de Fred. Aucune autre valeur du candidat n'a été lue pour les lignes 1 à 6, 16 et 17 (contrôle technique de 2 matchs, un total affiché : retournements 8,3).

### Lignes testées (famille de 28 tests, Holm à 0,05, bande de 5 % par défaut)

| # | Métrique | Référence | Rouge si |
|---|---|---|---|
| 1 à 8b, 10 à 12, 16, 17 | Lignes de la porte 1, définitions inchangées | `236986c` | comme à la porte 1 ; ligne 12 en seuil absolu (0,05 par match) ; lignes 1 à 3a : le `L188` a retiré un rôle, à lire avec cette réserve |
| 9 | Pressings suivis d'une récupération en 5 s | **exception** : `L188-apres-100.json` | baisse, hors de − 5 % |
| 13 | Ballons libres disputés | **exception** : `L188-apres-100.json` (contenu changé, DEC-215) | hors de ± 5 % |
| 14 | Hors-jeu par match | `236986c` | hors de ± 5 % ; en plus, garde de 3 à 5 par match (D-08) |
| 15 | Course au-dessus de 19,8 km/h, neuf postes | **exception** : `L188-apres-100.json` | hors de ± 5 % |
| 18 | Alignement en profondeur de la dernière ligne (nouvelle) | `236986c`, sonde jouée sur les deux moteurs | hausse, hors de + 5 % |

- **Exceptions 9 et 15** : baisses dues aux `L164b` et `L188` (lecture des passes devenue juste, DEC-214), acceptées en dettes par le propriétaire le 23/12/2026 : pressings récupérateurs 0,2075 → 0,1696 (− 18,3 %, dette D-82) ; course rapide des sept autres postes − 6,4 à − 15,3 % (dette n° 17 étendue) ; DC et MDC selon DEC-215. Réserve du 23/12/2026 (après la série) : ces deux dettes ont été acceptées avant que le défaut de `meeting_point`, né lui aussi au `L164b`, soit connu (DEC-254) ; sa part dans ces baisses n'est pas séparée, à relire après le `L195`. L'écart cumulé contre `236986c` est rapporté en information pour chaque ligne.
- **Ligne 18** : `scripts/sonde_alignement_ligne.py` ; distance à son but médiane des défenseurs (DC, LB, RB, LWB, RWB) moins celle du plus reculé, ballon en jeu tenu par l'adversaire à plus de 25 m du but, un relevé par 0,5 s, moyenne par match. Proxy déclaré (DEC-185, point 6) ; indicateur direct rapporté à côté : part des passes où un attaquant n'est gardé en jeu que par le défenseur le plus reculé. À 25 m ou moins : information. Aucun repère réel trouvé. 25 m et 0,5 s : réglages d'instrument.
- **Sonde de la ligne** : depuis le `L191`, sa décomposition par cause ne suit plus le moteur (borne du ballon) ; les lignes 16 et 17 lisent la ligne du moteur, pas les causes : les causes ne sont pas rapportées.

### Témoins (règle 4 du `L136`) : règle de décision

`scripts/porte.py temoins` : graines 0 à 99 contre `L156-B-apres-100.json` et 100 à 199 contre `L142-ref-banc-g100-199.json` (moteur `df572f6`), 200 écarts appariés réunis, intervalle à 95 %. Tirs par équipe, tirs en face-à-face et face-à-face du gardien : **baisse démontrée** exigée (intervalle entièrement sous 0). Buts : **écart moyen sous 0** exigé, même non démontré. Un seul manqué : diagnostic avant la phase 3, jamais un réglage de volume. En information : tirs par équipe et duels aériens contre `L191-apres-100.json` (réserve A2 du `L55c`) ; buts contre `L191-apres-100.json`.

### Gardes et lectures

- **K1** (risque de passe) et **D-50** : `l99_sonde_passes_bloc.py` (mêmes champs que `L139a-sonde.py`, adaptée aux remises de la tête), graines 0 à 99 et 100 à 199 ; K1 : passes au sol, au plus 1 tranche hors de l'intervalle et 1 point d'écart global. Deux tranches ou plus : pas de rouge, décision du propriétaire avec D-50 (DEC-204, DEC-205).
- **D-49** (grappes) : `l23c_sonde_melees.py`, même définition que `L23c-sonde-100.json` ; pas-joueurs en pressing attribué (ii) dans les grappes, rapportés aux pas en jeu, écart apparié par graine : **baisse** si l'intervalle à 95 % est entièrement sous 0. Presseur et couverture séparés en description (la base ne les sépare pas).
- **D-41** : DC au-delà de + 5 % contre `236986c`, ou retournements (ligne 16) au-delà de + 5 % : diagnostic des sorties du central avant la phase 3 (DEC-154). D-41 n'est pas soldée ici (attend le `L164c`, DEC-215).
- **Citées, non rejouées** : D-61, D-78, D-80, D-81 (`L57b`, `L57c`, moteur du candidat) ; D-68, D-73 à D-77 (`L191` à `L194` ; seuls des gestes aériens ont changé depuis) ; S4 du `L23a` (constantes inchangées dans le code).
- **Renvoyées au `L54b`** : part des défenseurs qui laissent un attaquant en jeu en le marquant (`L53a`), D-57.
- Contrôle complet « attribut 99 contre 11 », suite complète, batterie contre `L142-cand-banc-100.json` en information.

### Contrôle des outils avant la série

Graines 0 à 4 du moteur `236986c` rejouées avec les scripts du candidat (banc, trace, ligne) : clés du contrat identiques aux références, sinon référence rejouée. Sonde d'alignement et sonde du risque de passe : empreintes des matchs identiques à celles des séries existantes ; dix relevés d'alignement refaits à la main.

### Verdict et critère d'arrêt

- **Verte** si : aucun rouge confirmé après rejeu (graines 100 à 199, mêmes révisions ; règle du rejeu : la ligne seule, 95 %, hors de sa bande), règle 4 tenue, garde des hors-jeu tenue, K1 tenue ou tranchée, contrôle 99 contre 11 et suite verts.
- **Arrêt** : rouge confirmé, critère de D-41 atteint, ou témoin manqué : la porte s'arrête et remonte au propriétaire ; aucun correctif et aucun réglage dans `L54a`.
- **Suite d'une porte verte** : fusion dans `main` possible sur « GO » du propriétaire ; la phase 3 attend aussi `L54b` et `L54c`. La porte 3 (`L106`) relit les lignes de défense après le `L164c`.

### Décisions de niveau 3 en attente (soumises après le tableau)

**Traitées le 24/12/2026 (DEC-265, propriétaire)** ; D-25 et D-27 restent portées par `ATT-02` (DEC-257).

Pressing : accepter ou autoriser la montée de la dernière ligne (DEC-200 : D-35, D-36, D-37) ; D-49 et l'engagement du presseur ; D-46 ; D-47 ; D-56 ; K1 et D-50 ; D-57, D-59, D-73 et D-74 ; D-68 ; D-61, D-66 et D-80 ; D-22, D-23, D-25, D-27, porteur de D-78, `CHASE_RADIUS_M` ; tolérances de calcul (DEC-212).

### Relevés et verdict (23/12/2026, `L54a`, moteur `256fb3e7`)

- Contrôle des outils : 0 écart sur 3 840 clés. Tableau `mesures/L54a-porte-2.log` : 25 verts, 2 rouges, 1 alerte (hors-jeu, non confirmée au rejeu : − 6,6 %, p = 0,315 ; sur les 200 graines réunies, 4,60 → 4,16, − 9,6 % [− 18,1 ; − 1,1], p = 0,028 : baisse probable, à relire au rejeu de la porte). Sonde du risque de passe : empreintes identiques aux séries existantes, 200 matchs sur 200 (`L54a-empreintes-puissance.log`).
- **Rouges confirmés** (200 graines) : ligne 2, 2,549 → 3,190 par minute (+ 25,1 %) ; ligne 6, 0,2705 → 0,2552 (− 5,7 %). Cause principale commune, `anticipation.meeting_point` depuis le `L164b` (DEC-254) ; pour la ligne 6, l'essai M1 rend environ 78 % de l'écart, il reste − 1,3 % [− 2,4 ; − 0,3], non expliqué.
- Règle 4 tenue ; D-41 non atteinte ; D-49 : pressing attribué − 14,8 % ; K1 **non tenue** (− 3,42 points, 7 tranches, depuis le `L164b`) ; contrôle « 99 contre 11 » : 1 échec, une paire, déclarée (DEC-255), puis 2 passés ; suite 4 708 passés, 5 ignorés (PC).
- **Verdict : porte 2 rouge, arrêtée.** À rejouer sur le moteur du `L195`, mêmes références ; les références `L188` (lignes 9, 13, 15) contiennent le défaut : une sortie de bande s'y lit aussi contre `236986c`. Les décisions de niveau 3 attendent ce rejeu. La ligne 15 se lit dans les deux sens contre le `L188` : une course rapide qui remonterait grâce au `L195` n'est pas une dégradation, elle se lit aussi contre `236986c`.
- **Puissance** (calculée après la série, réserve de l'expert ; `L54a-empreintes-puissance.log`) : plus petit écart vu huit fois sur dix, 100 matchs : 4,5 % ou moins sur toutes les lignes, sauf la 5 (joueurs figés, 19 %), la 11 (buts en transition, 27 %), la 12 (buts sur second ballon, 0,10 par match pour un seuil de 0,05) et la 14 (hors-jeu, 16 %). Sur ces quatre lignes, « vert » veut dire « rien vu », pas « inchangé ». Ces écarts valent pour le rejeu, à nombre de matchs égal.
- **Avant de rejouer (24/12/2026, `L195`, DEC-263)** : correctif gardé, ligne 2 rendue (2,552), **ligne 6 toujours à 0,2538** (− 6,4 % de la porte 1, bande ± 5 %) : le rouge y est presque certain. **Exception pour le rejeu (DEC-264, propriétaire, 24/12/2026, avant la série : « Oui, sans bloquer »)** : ligne 6 en lecture seule, hors de la famille testée (27 tests au lieu de 28) ; son écart contre `236986c` reste rapporté, côté faible à part ; elle ne rend pas la porte rouge. Le `L195` ne devient pas sa référence. Dette D-09, porteur `L54b`, rendez-vous porte 3. Tableau de `scripts/porte.py` mis à jour (24/12/2026, avant la série). Témoins de la règle 4 déjà lus sur ce moteur, 200 graines : tenus.
- **Rejeu, écrit avant les séries (24/12/2026)** : candidat, moteur `93222707b6e059d7` (`d26dc1aa`, `L195`) ; mêmes références, seuils, puissance et règles, hors ligne 6. Séries du `L195` reprises, même moteur (empreinte vérifiée), mêmes sondes : banc (200 graines), trace, suivi, risque de passe (graines 0 à 99), écran. **Déjà vu** : lignes 2, 6, 9, 15, hors-jeu et témoins ; ce rejeu n'est à l'aveugle que pour les lignes 5, 16, 17, 18, D-49 et l'écran contre la porte 1. À jouer : bloc, ligne, alignement, grappes (graines 0 à 99), risque de passe (100 à 199), écran sur le moteur de la porte 1 (`236986c`), « 99 contre 11 », suite. Écran lu contre la porte 1 (moteur d'avant la phase) et contre `256fb3e7` : rapporté, sans verdict de porte. Relu en plus : tirs de l'adversaire dans les 15 s d'une perte (`L195`, + 9,1 % sur 200 graines contre `256fb3e7`), contre `236986c`.

### Relevés et verdict du rejeu (24/12/2026, `L54a`, moteur `93222707b6e059d7`, `L195`)

- **Tableau** (`mesures/L54a2-porte-2.log`) : 27 lignes testées, **27 vertes, 0 rouge, 0 alerte**. Ligne 2 rendue (2,554 → 2,552 par minute). Ligne 6 en information (DEC-264) : 0,2711 → 0,2538, − 6,4 %, hors de la bande : dette D-09 ; côté faible à part, 0,2354 → 0,2254. Empreintes : bloc, ligne, alignement et grappes = trace du `L195`, 100 sur 100.
- **Règle 4**, 200 graines : quatre témoins tenus (buts − 7,6 %, tirs − 7,2 %, tirs en face-à-face − 18,0 %, face-à-face − 15,0 %). Hors-jeu 4,44 par match, entre 3 et 5. D-41 non atteinte (course rapide des centraux − 7,9 % contre la porte 1).
- **K1 non tenue** : 7 tranches hors de leur intervalle, chance de passe évaluée 0,857 pour 0,893 de passes non perdues (− 3,60 points, sur les deux séries). **Tranchée** : recalage en fin de phase 3, D-50 fondue avec elle (DEC-265).
- **D-49** : temps en grappe 7,95 (`L23c`, moteur postérieur à la porte 1) → 7,61 % (le réel : 0,56 à 1,30 %), pressing attribué − 3,0 % [− 5,4 ; − 0,7]. **À savoir** : il était à 6,59 % juste avant le `L195`, qui l'a remonté de 15,5 % ; sa clôture ne l'avait pas mesuré. Garde écrite à DEC-265 : 7,99 % à la porte 3.
- **Écran** (DEC-258), contre la porte 1 : course inutile après une passe 1 999 → 1 494 m par match, attaquant laissé seul 22,0 → 20,5 % : les deux améliorés.
- **Contrôle « attribut 99 contre 11 »**, joué deux fois : (1) rouge, aucune paire non déclarée mais deux lignes déclarées non employées ; (2) après une scène dédiée (Decisions + Work Rate, « se replacer », mécanisme réel, graines 81 et 119) et le retrait d'une ligne sans mécanisme (Off the Ball + Pace, DEC-266, propriétaire : « Retirer (Recommandé) ») : **2 passés** (24 min, `L54a2-attribut-99-11.txt`). Ces deux corrections ont été décidées après avoir vu le rouge ; elles touchent l'instrument, aucun seuil ni aucune graine. Limite : d'autres lignes déclarées peuvent tenir par le même biais (D-85, `ATT-02`).
- **Batterie de non-dégradation**, contre la porte 1 (`L195-batterie-porte1.log`, même moteur) : deux alertes, déjà connues (pressings récupérateurs, D-82 ; course rapide, ligne 15 en cumul).
- **Contre le `L191`** (graines 0 à 99, `L54a2-lectures.log`) : **tirs par équipe 16,43 → 17,52, + 6,7 % [+ 0,39 ; + 1,80 tir], p = 0,002** ; buts + 5,2 %, non significatif ; duels aériens + 1,1 %, non significatif. À surveiller : les tirs remontent depuis le `L191`, tout en restant sous la porte 1 (témoin tenu). Tirs de l'adversaire dans les 15 s d'une perte, contre la porte 1 : − 22,3 % (200 graines).
- **Dettes citées, non rejouées** (réserve A1 de l'expert, acceptée par le propriétaire le 24/12/2026 : « Accepter A1 (Recommandé) ») : le motif du contrat (« seuls des gestes aériens ont changé depuis ») valait pour `256fb3e7`, plus ici : le `L195` a changé le point de réception des passes au sol. Les chiffres de D-68, D-73, D-74, D-75 et D-77 datent d'avant lui. Condition : le lot porteur remesure sa base sur le moteur courant avant de s'en servir (`L54b` : D-73, D-74 ; `L27` : D-75, D-77 ; porte 3 : D-68).
- **Suite complète** : **4 810 passés, 5 ignorés** (PC, `-n 18`, 6 min 22, `L54a2-suite.txt` ; 4 809 attendus, plus la nouvelle scène).
- **Limites** : puissance faible sur les lignes 5, 11, 12 et 14 (plus petit écart vu : 17, 31, 91 et 19 %) : « vert » y veut dire « rien vu » ; latéraux gauches (ligne 15) : 5,2 %, juste au-dessus de la bande. Pressings suivis d'une récupération : + 0,8 % contre le `L188`, mais − 17,6 % contre la porte 1 (D-82, bloquante à la porte 3). Penaltys 0,285 → 0,19 par match (200 graines, p = 0,052, non démontré).
- **Verdict : porte 2 verte.** Aucun rouge, témoins tenus, hors-jeu dans sa bande, K1 tranchée, contrôle et suite verts. La ligne 6 reste une dette (D-09), hors du verdict par décision du propriétaire (DEC-264). Fusion dans `main` sur son GO ; la phase 3 attend `L54b1`, `L196` (hauteur de ligne, DEC-268), `L54b2`, `L54c` et `ATT-02`.

## Contrat de la porte 3 (gardien, `L106`)

*Écrit par Fred le 28/12/2026, validé par le propriétaire le même jour, avant toute série du candidat : « oui aux cinq points » (DEC-323). Projet complet : `.scratch/v2-realisme/mesures/L106-contrat-propose.md`.*

**Candidat** : moteur d'après le `L56b`, livré le 28/12/2026 : empreinte `b9b6e26ebc81bcb6`, révision `04da999f`.
**Changements depuis la porte 2** : `L164c2`, `L164d`, `L101`, `L201`, `L100a1`, `L100b`, `L100c`, `L56b`.
**Référence d'avant la phase** : `d26dc1aa` (`L195`, empreinte `93222707b6e059d7`). **Référence fixe de la dérive** : porte 1, `236986c`.
**Machine** : cloud des deux côtés (GitHub). Graines 0 à 99, rejeu 100 à 199 ; face-à-face : 300 matchs, graines 7 500 à 7 799. Code figé.

**Déjà vu avant ce contrat** : la batterie, les gardes et l'écran du `L100c` (cloud), et la batterie des `L164d` et `L201` contre la porte 1 (PC). Le `L56b` ne devrait toucher qu'environ 5 matchs sur 100, et ses propres séries couvrent les graines 0 à 99. La dérive n'est donc pas à l'aveugle. À l'aveugle : lignes de défense, fidélité, D-82 avec sa nouvelle définition, D-87.

### A. Défense, contre `d26dc1aa` (8 tests, Holm à 0,05, 100 matchs)

| Lignes | Métrique | Rouge si | Plus petit écart vu |
|---|---|---|---|
| 1, 2, 3a, 3b, 4 | lignes de la porte 2, définitions inchangées | comme à la porte 2 | 4,5 % ou moins |
| 16, 17 | retournements et sauts de la dernière ligne | hausse, hors de + 5 % | 4,5 % ou moins |
| 18 | alignement de la dernière ligne | hausse, hors de + 5 % | 4,5 % ou moins |

Les autres lignes de la porte 2 sont lues par la batterie (B) ou par les gardes (D), une seule fois.

### B. Dérive cumulée, contre la porte 1 (12 lignes de la batterie, DEC-256)

- Bande max(± 5 %, ± 1,96·SE appariée), sens de dégradation du tableau de la batterie. Rouge si la sortie est confirmée sur les graines 100 à 199.
- **Ligne 9** (course rapide) : référence `L188` (`fb274824`), déplacement rendu définitif par la DEC-322 ; l'écart contre la porte 1 reste affiché.
- **Ligne 4** (pressings, D-82) : référence porte 1, sauf décision datée du propriétaire prise après la mesure du réel et avant toute lecture de D-82 sur le candidat. Dans ce cas, verte si le candidat est non inférieur au réel (borne basse de E d'au moins − 5 %) **et** ne baisse pas hors bande contre le `L164d`, avec la définition de la DEC-294.
- **Lignes 10 à 12** (buts, tirs, face-à-face) : même lecture, jamais un réglage.

### C. Gardien, sur le candidat (3 lignes, chacune seule)

| # | Métrique | Rouge si | Départ connu | Matchs |
|---|---|---|---|---|
| G1 | gardien arrêté au moment du tir, en face-à-face (gardiens au sol compris, comme au `L100b`) | intervalle pas entièrement au-dessus de 50 % | 67,3 % [63,4 ; 71,1] | 300 |
| G2 | ballons en profondeur du `L101` : K1 (« B gardé ») et K3 (« parti, il garde ») | K1 : borne basse à 17 % ou moins (6,8 % d'avant + les 10 points exigés) ; K3 : borne basse à 50 % ou moins | 58,6 % ; 86,6 % [78,0 ; 94,3] | 100 |
| G3 | critère de refus du `L106` : issues des face-à-face | aucune issue autre qu'arrêt ou but dont l'intervalle exclue 0 | passes 28 % avant le `L100a1` | 300 |

G1 ou G2 manqué : rejeu sur des graines neuves, même nombre de matchs, puis propriétaire.

### D. Gardes

- Gardes exécutables : ballons libres contre `fb274824` ; course rapide des DC (plafond 435 m) et des MDC contre `6d52f4a0`. Sortie : rejeu 100 à 199, puis propriétaire.
- Hors-jeu entre 3 et 5 par match (D-08).
- Contrôle complet « 99 contre 11 » et suite complète verts.
- Risque de passe (K1) : rapporté sans bloquer, recalage reporté en phase 4 (propriétaire, 28/12/2026, DEC-323).

### E. Fidélité aux attributs, notes 60 et 85 (DEC-257)

Défense : `sonde_fidelite`, plan `ATT-02a`, 864 matchs. Gardien : `sonde_gardien`, rejeu 216 matchs.

**Une seule règle, pour tous les attributs :**
1. **Effet non établi**, ou **sens inverse établi** : rouge. Le sens inverse passe avant toute autre cause, « saturation » comprise. « Trop peu de matchs » n'est pas rouge d'office : une extension, puis propriétaire. Tendances (Aggression, Rushing Out, Eccentricity) : effet visible, sans sens exigé.
2. **Attribut déjà visible** (15 %) :
   - estimation à 15 % ou plus : tenu ;
   - intervalle entier sous 15 % : extension sur graines neuves ; rouge si l'intervalle des deux séries réunies est encore entier sous 15 % ;
   - estimation sous 15 % mais intervalle qui contient 15 % : même extension ; s'il contient encore 15 %, « au ras du seuil » : effet établi, pas de rouge.
3. **Une seule extension** par attribut, jamais deux.

**Ce que cette règle voit.** Marking (15,4 %, ± 2,3 points) : un effet resté à 15,4 % ne devient presque jamais rouge ; un effet tombé à 10 % est vu presque toujours, à 12 % environ trois fois sur quatre. One on Ones (22 %, ± 7 points à 216 matchs) : seule une chute sous 8 % environ est vue ; « tenu » y veut dire « pas de forte perte vue ».

**Contrôle du gardien en match, un attribut à la fois** : Reflexes et One on Ones seulement, 54 graines dans les deux sens chacun, rapporté sans verdict. Les autres gardent leur rejeu. Throwing : refait seulement si la phase 3 a changé la relance à la main ou le choix du partenaire (DEC-282).

### F. Incomplet par construction, sans verdict

- Gestes contre le gardien (métriques 2, 3 et 6) : 0 ; reprise au `L25`. Un plongeon raté n'est pas une feinte réussie ; les gestes contre un défenseur sont comptés à part.
- Arrêts du pied : 0 ; rebond devant le gardien ; tête au but encore à 108 km/h : phase 4 (DEC-319).
- Penaltys sur face-à-face (métrique 4) : `L100a2`. Lob : `L100d`.
- Sorties du gardien : à relire après le `L202` et le `L27`, car la ligne défensive reste mal alignée et trop haute.

### G. Lectures seules, chacune avec ce qu'elle déclenche

| Lecture | Suite |
|---|---|
| D-116, en tête du rapport | porteur `L58` (DEC-323) |
| D-113, gardien battu de près sans geste | intervalle entier au-dessus de 0,25 par match : question au propriétaire |
| Issues sur 8 catégories, passes par direction, conversion par situation, géométrie, cas extrêmes (minute, joueurs) | point de départ du `L25` et du `L58` |
| Captés, repoussés, claqués, relâchés ; montants (300 matchs) | point de départ du `L58` |
| Réussite des tirs à 0-6, 6-11 et 11-16 m | D-83, D-95 |
| D-87, `scripts.sonde_marqueur` | sert de base au `L202` si l'empreinte du moteur n'a pas changé |
| D-49, grappes | au-dessus de 7,99 %, confirmé sur 100 à 199 : propriétaire |
| D-09, côté faible | hors de ± 20 % du réel : propriétaire |
| D-68, C2' | base du lot porteur |
| D-79 | contrôle à l'œil, exemples prêts |
| Écran (DEC-258), contre `d26dc1aa` | rapporté |

Couverture du presseur (ligne 5), hors-jeu (ligne 8) : « vert » y veut dire « rien vu », car seul un écart d'environ 16 à 19 % se voit à 100 matchs.
**Citées, non rejouées** : D-73, D-84 (b), D-88, D-98 à D-100. D-90 : lectures refaites par la partie E. Le lot porteur remesure sa base.

### H. Contrôle des outils, avant les séries

- Graines 0 à 4 de `d26dc1aa` et de `236986c` : empreintes des matchs identiques avec et sans sonde.
- Sonde modifiée ou nouvelle : dix cas relus à la main, relecture par `simulafoot-test-advisor`.
- D-82, avant toute mesure, puissance calculée et écrite. La condition « redonner 0,2075 et 0,1588 match par match » (valeurs du PC) devient « redonner match par match la ligne du banc cloud, sur les mêmes matchs ».

### I. Verdict et critère d'arrêt

- **Verte** si : aucun rouge confirmé en A, B, C et E ; gardes tenues ou tranchées ; contrôle « 99 contre 11 » et suite verts.
- **Arrêt** au premier rouge confirmé : retour au propriétaire, aucun correctif ni réglage dans le `L106`.
- La session applique ces règles, l'expert vérifie ; l'auteur du contrat ne conclut pas (DEC-260).

### Relevés et verdict (28/12/2026, `L106`, moteur `b9b6e26ebc81bcb6`)

- **Verdict : porte 3 rouge, arrêtée. Deux rouges confirmés**, tous deux en défense ; les trois lignes du gardien et les 14 attributs sont tenus. Cloud, mêmes graines des deux côtés.

| Rouge confirmé | Référence | Graines 0 à 99 | Graines 100 à 199 |
|---|---|---|---|
| A, ligne 2 : allers-retours en 2 s, défense replacement, par minute | `d26dc1aa` | 2,527 → 2,751, + 8,9 % | 2,515 → 2,708, + 7,7 % ; 200 graines : + 8,3 % [+ 7,0 ; + 9,5] |
| B, ligne 4 : pressings suivis d'une récupération en 5 s (D-82) | porte 1 (DEC-324) | 0,2031 → 0,1601, − 21,2 % | 0,2054 → 0,1577, − 23,2 % |

- **A** (`mesures/L106-porte-3.log`, `L106-ligne2-rejeu.log`) : 7 vertes, 1 rouge. Ligne 1 + 2,1 %, 3a − 0,4 %, 3b − 0,3 %, 4 + 3,0 %, 16 − 0,3 %, 17 − 1,3 %, 18 − 0,9 %. Aucune clôture de la phase 3 n'avait relu la ligne 2.
- **Origine de la ligne 2** (`L106-attribution.log`, règle écrite avant la série ; 100 matchs par moteur, mêmes graines) : **`L164c2`** (loi du virage), + 10,1 % [+ 8,2 ; + 12,0] à lui seul ; `L164d` − 0,2 %, `L101` + 1,1 %, `L201` et `L100a1` + 0,7 %, aucun établi ; `L100b`, `L100c` et `L56b` ensemble − 2,8 % [− 4,6 ; − 0,9]. Sur toute la phase et tous les rôles (40 matchs) : 3 020 → 3 339 allers-retours par match ; sur ces 319 de plus, 168,5 viennent du suivi du pressing d'équipe (un receveur suivi par l'équipe, puis lâché, ou l'inverse). Dette D-126. Le même lot porte environ 30 % de l'écart de D-82 (`L187a`).
- **B** (`L106-derive.log`) : 11 lignes sans dérive confirmée. Hors-jeu : alerte au seul rejeu (4,74 → 4,03, − 15,0 %, bande 12,1 ; − 6,5 % sur la première série), non confirmée. Ligne 9 : − 3,0 % contre le `L188`, − 10,8 % contre la porte 1. Tirs de l'adversaire dans les 15 s d'une perte : − 19,1 % et − 20,3 % contre la porte 1 (8,04 et 7,98 par match) : le tir de plus accepté au `L100c` est relu, sans alerte. Témoins : buts 5,94 → 5,94 et 6,22 → 6,49 ; tirs par équipe − 1,6 et − 1,0 % ; face-à-face − 31,3 et − 27,4 %.
- **D-82 contre le réel**, lue après la DEC-324 (`L106-d82-candidat.log`) : 16,6 % contre 21,8 %, E = − 23,8 % [− 27,8 ; − 19,2] : vrai défaut. `L164d` : 16,4 % ; la phase 3 ne l'a ni creusé ni réduit depuis ce lot. Écart dans le tiers du porteur (0,07 contre 0,21 à 0,23) et au milieu (0,15 à 0,16 contre 0,21), pas près du but adverse. Ligne de l'instrument : 0 écart sur 300 matchs avec le banc (`L106-d82-banc.log`).
- **C, tenues** (`L106-face-300.log`, `L106-g2.log`) : G1 72,3 % [68,9 ; 75,7] (459 sur 635) ; G2 K1 67,6 % [56,2 ; 78,4] et K3 88,5 % [78,1 ; 96,3] (68 ballons) ; G3 : passe 38,8 %, tir à côté, contré ou montant 23,1 %, perdu 12,3 %, arrêts 16,1 %, but 9,6 %. **Portée** : G1 ne lit que les tirs encore en face-à-face à la frappe ; G3 est facile à tenir.
- **D** : ballons libres 126,2 → 123,0 (rejeu 123,6), centraux 422,6 → 409,3 m (409,2), milieux défensifs 694,2 → 667,7 m (670,0) : tenues ; hors-jeu 4,30 et 4,03, entre 3 et 5. Contrôle « 99 contre 11 » : 2 passés. Suite complète : 5 423 passés, 0 ignoré (cloud, 25 min 32), puis 16 tests ajoutés à la revue, passés. Risque de passe : non tenu, rapporté sans bloquer (chance évaluée 0,859 pour 0,904 de passes non perdues, − 4,4 points ; il était à − 3,6 à la porte 2) ; la sonde du `L99` ne reproduit plus son départ sur ce moteur (`L106-lect-0-99-l99-valider.log`), le recalage de la phase 4 en écrit une à jour.
- **E, 14 sur 14, aucune extension** (`L106-fidelite-gardien.log`, 432 matchs ; `L106-fidelite-defense.log`, 864 matchs) : Reflexes + 15,1 %, One on Ones + 21,9 % [14,6 ; 30,0], Handling + 21,6 %, Kicking − 33,5 %, Throwing − 7,8 %, Rushing Out + 18,1 %, Eccentricity + 47,4 % ; Tackling + 36,6 %, Marking − 16,1 % [− 18,8 ; − 13,4], Positioning − 15,5 %, Anticipation + 3,1 % (+ 71,4 % en lecture directe), Work Rate + 10,6 %, Teamwork, Aggression + 91,9 %. En match, un attribut à la fois (sans verdict) : Reflexes + 2,2 % [− 5,6 ; + 10,3], One on Ones − 5,9 % [− 38,3 ; + 20,8] : rien d'établi (D-95). **Rushing Out** : + 33,6 % [29,0 ; 38,5] à l'`ATT-02b`, + 18,1 % ici, mais la population a changé : depuis le `L101`, le gardien se pose la question sur tout ballon libre (67 situations par match avant, 1 233 maintenant) ; les deux valeurs ne se comparent pas. **Anticipation, centraux (D-90, sans vote)** : à 85, ils coupent moins de passes qu'à 60, maintenant de façon établie, − 13,8 % [− 21,7 ; − 5,4], alors que l'équipe en coupe à peine plus, + 3,1 % [+ 0,3 ; + 6,0].
- **G, lectures** : **D-116, 1,20 arrêt par match au-dessus de l'épaule en plongeon [1,08 ; 1,33]** (0,89 au `L100b`) ; D-113 0,13 [0,09 ; 0,17] : pas de question ; face-à-face 14,97 par match (repère 1 à 3) ; réussite du tir en face-à-face : au contact 38,7 % (29 sur 75), sur sa ligne 33,3 % (13 sur 39), à distance 20,7 %, gardien dépassé 55,9 % ; captés 55,7 % des arrêts ; montants au pied non rentrés 3,3 % ; réussite des tirs 40,2 % de 0 à 6 m, 28,6 % de 6 à 11 m, 16,6 % de 11 à 16 m, 15,4 % en tout ; plongeons dans les pieds 3,69 par match, ratés 47,6 % ; sorties inattendues du gardien 0,31 par match [0,25 ; 0,38], suivies d'un tir 5 fois sur 93 ; D-118 0,71 ; D-115 0,02 ; D-111 : ballon non capté rejoué par l'attaque 36,7 %. D-49 : 7,03 % [6,90 ; 7,14], sous la garde de 7,99. D-68 : 1,00 défenseur par instant (1,04). D-09, côté faible : − 13,6 % [− 17,0 ; − 10,3] du réel, dans ± 20 % ; côté ballon − 33,5 % [− 36,3 ; − 30,6] (`L106-coulissement.log`, 24 matchs, règle du `L54b2b`). D-87 : base du `L202`, aucun essai au-dessus du plancher (`L106-marqueur-plafond.log`). Cas extrêmes, avec minute et joueurs : fin de `L106-face-300.log`.
- **Écran** (DEC-258), contre `d26dc1aa` (`L106-ecran.log`) : course inutile après une passe 1 489,9 → 1 498,3 m par match, attaquant laissé seul 20,5 → 20,1 % : dans la bande.
- **Incomplet par construction** (F) : gestes contre le gardien, arrêts du pied, rebond, tête au but, lob : aucun verdict. D-79 reste à voir à l'œil.
- **Suite** : arrêt et question au propriétaire ; aucun correctif dans le `L106`. La phase 4 ne s'ouvre pas sans sa décision écrite. Proposition de Fred : DEC-325, validée par le propriétaire le 28/12/2026 : « Oui, fais le contrôle court puis ouvre la phase 4 » ; contrôle au `L203` (28/12/2026, positif : le point de réception porte 7,1 des 10,1 points de hausse de la ligne 2 et il est moins juste en fin de passe) ; correctif au `L204` (28/12/2026), puis rejeu des parties A, B, D, G1 et G2 : **A, 0 rouge** (ligne 2 − 1,4 % [− 3,0 ; + 0,3], + 0,7 % sur 100 à 199 ; ligne 4 + 1,7 %, ligne 17 − 0,4 %) ; B, seule D-82 reste rouge (− 21,3 et − 23,5 %) ; D (« 99 contre 11 » : 2 passés, cloud, 51 min sur un cœur), G1 (68,9 % [65,2 ; 72,5]) et G2 (68,6 et 92,1 %) tenues. **Phase 4 ouverte par dérogation pour D-82 seul** (DEC-327) ; la porte reste rouge, aucune fusion dans `main`. Garde de la ligne 2 en phase 4 : contre 2,493 (0 à 99) et 2,533 (100 à 199).

## Batterie de non-dégradation et gardes des dettes (DEC-155, 19/12/2026)

Origine : décision du propriétaire du 19/12/2026, suite du `L142` (« trois corrections de méthode, sans nouvelle refonte, intégrées à L173 (critères de verdict inchangés) et à la note de méthode ») ; mise en œuvre sur l'avis de Fred (niveaux 1, et 3 pour la série périmée), réponses du propriétaire du 19/12/2026 : « (a) Échec jusqu'à nouvelle série (Recommandé) » ; « Rapporter les deux (Recommandé) ».

**Ce qui ne change pas :** les seuils des portes (Holm à 0,05, bande de 5 %, seuils absolus, rejeu sur les graines 100 à 199) et les critères de verdict des tickets. La batterie et les gardes signalent une dégradation ; elles ne sont jamais une cible de volume (règle d'or).

**Bande :** max(± 5 %, ± 1,96·SE), où SE est l'erreur standard de la différence appariée par graine (écart-type des différences par match / √n, sur les graines où les deux valeurs existent), exprimée en part de la moyenne de la référence sur ces mêmes graines (calcul déjà fait par `scripts/porte.py`, le « ± » affiché vaut 1,96·SE). Une sortie de bande équivaut à « hors de ± 5 % et significatif à 95 % sans correction » : elle se traite comme une alerte de porte (rejeu sur les graines 100 à 199, puis le propriétaire tranche). Séries non appariées refusées (même graines, même machine) ; n affiché par ligne.

**Batterie fixe (12 clés du banc `bench_series`, figées ; rapportée dans toute série d'un lot systémique, contre la référence du moteur d'aujourd'hui) :**

| # | Clé exacte | Dégradation |
|---|---|---|
| 1 | `compacité autour du ballon (m)` | les deux sens |
| 2 | `distance défense-milieu sans ballon (m)` | les deux sens |
| 3 | `hauteur du bloc sans ballon (m)` | les deux sens |
| 4 | `pressings suivis d'une récupération en 5 s (part)` | baisse |
| 5 | `couverture du presseur (part)` | baisse |
| 6 | `défense préventive, possession installée : un de plus que les attaquants restés haut (part)` | baisse |
| 7 | `tirs de l'adversaire dans les 15 s d'une perte, par match` | hausse |
| 8 | `hors-jeu par match` | les deux sens |
| 9 | `distance au-dessus de 19,8 km/h (part)` | les deux sens |
| 10 | `buts par match` (témoin, règle 4) | hausse (baisse rapportée sans alerte, réserve A1 du `L51b`) |
| 11 | `tirs par équipe` (témoin) | hausse (idem) |
| 12 | `gardien : face-à-face par match` (témoin) | hausse (idem) |

Les dettes acceptées restent hors de la batterie (elle ne change pas quand une dette est soldée) : elles passent par leurs gardes.

**Gardes exécutables des dettes acceptées (dans la suite de tests par défaut) :** registre versionné (une entrée par dette : numéro et D-xx, clé du banc, fichier de référence, moteur, graines, machine, décision citée), plus le chemin de la série courante et l'empreinte sha256 des fichiers `.py` de `v2engine/`. Le test échoue : si l'empreinte ne correspond plus (série périmée : tout changement de `v2engine/`, même local, exige une nouvelle série de 100 matchs, graines 0 à 99, PC, 18 processus, environ 10 min, avant que la suite repasse) ; si les deux séries n'ont pas les mêmes matchs ; si une dette sort de sa bande dans un sens ou dans l'autre (une amélioration change le statut de la dette : elle se décide et s'écrit). Référence : `L142-cand-banc-100.json` (moteur `236986c`, graines 0 à 99, PC), conforme à DEC-154. Une référence ne change jamais automatiquement : dette soldée sur décision du propriétaire, entrée retirée du registre ; dette ré-acceptée à un autre niveau, référence = la série qui l'a montrée, avec la citation datée. L'expert et le QC relisent tout diff du registre.

| Dette | Clé du banc |
|---|---|
| n° 18 (ballons libres) | `ballon libre : épisodes disputés par match` |
| n° 22 / D-41 (course rapide DC) | `distance au-dessus de 19,8 km/h par joueur (m) : DC` |
| n° 4 et 17, MDC | `distance au-dessus de 19,8 km/h par joueur (m) : MDC` |

Les autres postes de la dette n° 17 (AD, AG, MOC, MC, LB) restent hors des gardes (trois dettes, décision du propriétaire).

**Mise en place :** dans `L173` (étapes A et B, avant le code du couvreur ; pas de ticket nouveau). Critère d'arrêt de l'outillage : garde verte sur la référence contre elle-même, rouge sur une série modifiée à la main (DC + 10 %) ; batterie de la référence contre elle-même : 12 écarts nuls.

## Tableau des dettes (permanent ; décision du propriétaire du 12/12/2026)

Une ligne par dette, jamais regroupées (les lignes 4 et 5 sont deux postes et deux causes) ; chaque ligne a un ticket de suivi ouvert ou la porte qui la relit (une ligne sans ticket ouvert ni porte de relecture bloque la fusion). Mis à jour à chaque porte et à chaque ticket qui touche une dette. Valeurs PC, 100 matchs, graines 0 à 99 sauf mention.

| # | Dette | Valeur actuelle | Référence | Seuil | Ticket de suivi | Relecture |
|---|---|---|---|---|---|---|
| 1 | Joueurs figés, DC d'abord (loi du `L119`) | 3,81 DC par match (14,1 tous postes) ; porte A 14,6 | après le `L119` (`L119d`) | non amplifiés | réserve du `L119` (`L119d`) ; suivi `L124` | porte A faite (verte) ; porte D |
| 2 | Coulissement latéral (retard des joueurs sur leur place) | joueurs 0,25 contre place 0,39 ; `L125` (12/12/2026) : non attribuable selon la lecture par fenêtre ; règle muette selon la lecture par rôle dominant, où les rôles autres que replacement portent environ 30 % ; changements de rôle et cible pèsent lourd, la part cible n'est nulle qu'en moyenne ; poursuite classée sur un quart de l'écart seulement (résidu d'exécution) ; `L195` (24/12/2026, DEC-263) : 0,2538, contre 0,2711 à la porte 1, porteur `L54b2`, relue à la porte 3 ; `L54b2b` (24/12/2026, DEC-274), contre le réel : côté faible dans l'ordre de grandeur (- 14,6 % et - 8,0 %), garde de non-régression à ± 20 % ; côté fort - 34,4 % et - 31,1 %, porteur lot « aller au bout de sa course » (phase 4) | `L116` | 0,30 ou plus | suite au propriétaire : diagnostic complémentaire recommandé (`L125`, option a), la porte C seulement si le mouvement est en cause | porte D ; porte 2 rejouée (24/12/2026) : 0,2538, lue sans bloquer (DEC-264) |
| 3 | Sauts de la ligne sans ballon | 14,6 par minute (`L120`) ; porte A 14,5 ; porte 0 (`L141`, totaux de la sonde) : `b0d3924` 14,57, `df572f6` 14,69 ; non-régression contre la porte A (contrat) : + 1,4 % apparié contre `eeded09` (p = 0,003, dans la bande), + 0,8 % contre `b0d3924` (p = 0,13) ; retournements en profondeur de la dernière ligne 6,34 (porte A) → 8,81 (`b0d3924`) → 8,88 (`df572f6`) par joueur et par minute : hausse de 40 % antérieure à la phase 0 (entre `eeded09` et `b0d3924`), à attribuer par la mesure d'entrée du `L51`, qui lui donne une ligne de garde explicite (point 2 de l'expert du `L141`) ; diagnostic `L51a` (16/12/2026) : sauts francs de la ligne à 63 % à la passe (pression perdue ou retrouvée), 37 % au plafond ; retournements + 40 % dus au `L128` seul (+ 2,51 par joueur et par minute, 86 % avec changement de sens de la place : oscillation antérieure rendue visible) ; correctifs `L51b` puis `L51c` | `L116` | − 30 % | `L120` (clos sans correctif) ; `L135` (13/12/2026) : sans ballon, la place change de sens 16,5 fois par minute contre 7,4 pour le ballon, hauteur de ligne sans ballon 36 % et retard de ligne 35 % des changements de sens ; suivi `L51` (phase 1, mesure d'entrée), puis `L124` (DEC-031) | porte A faite (dette, non-régression) ; porte 0 faite (`L141`, non-régression tenue) ; porte D |
| 4 | Course rapide MDC et MC | + 5,5 % / + 5,1 % (200 matchs, `L117`) ; porte A, contre `main` : + 5,3 % / + 7,1 % ; porte 1 (`L142`, DEC-154) : MDC 738 → 793 m contre `df572f6` (+ 6,9 % sur 200 graines, `L53b` + 5,2 %, `L163` + 2,5 % puis + 2,3 % entre ses deux séries (bissection, puis Newton livré ; divergence de trajectoires du même moteur, non significative : ordre de grandeur du bruit entre deux séries)), au niveau du `L117` (+ 0,1 %) ; rouge confirmé accepté comme dette (porteurs `L173`, `L175` ; `L173` retiré le 19/12/2026, DEC-157 : porteurs `L164`, `L175`) | avant le `L117` | ± 5 % | réserve du `L117` ; suivi `L124` | porte 2 (`L54`), contre le candidat de la porte 1 ; porte D ; garde exécutable (DEC-155) ; porte 2 rejouée (24/12/2026) : contre le `L188`, MDC + 2,1 %, MC − 0,7 % (non significatifs) ; contre la porte 1, − 14,8 % et − 15,9 % ; `L164d` (26/12/2026) : MDC 697,6 m, + 4,8 % contre le `L188` sur 200 graines, référence de garde `L164c2-banc-100.json` (680,8 m), DEC-289 |
| 5 | Course rapide DC | + 3,9 % [+ 1,9 ; + 6,0] (200 matchs, porte A) ; porte 1 (`L142`, DEC-154) : + 8,3 % [+ 6,3 ; + 10,2] contre `df572f6` sur 200 graines, dû au `L163` (+ 9,8 %) : nouvelle dette n° 22 | avant le `L117` (`main` `50b077c`) ; base de surveillance `eeded09` | ± 5 % | réserve A1 de l'expert du `L121b` (chaîne `L117` à `L119`) ; suivi `L124` | porte D |
| 6 | Teamwork dans la distance parcourue : **double comptage confirmé** (`L126`, 12/12/2026) sur l'allure de retour à sa place | + 1,21 km par joueur entre Teamwork 99 et 11 ; à distance égale de sa place, Teamwork fait varier l'allure demandée de + 42 % à + 363 % sous 9 m (nul au-delà), Work Rate de + 36 % à + 56 % à toute distance | avant le `L119` | Teamwork ne fait plus varier l'allure de retour de plus de 5 % hors contexte déclaré | `L128` (livré le 12/12/2026, option 3) : Teamwork dans ± 2 % à distance égale, écart de distance 99 - 11 : − 0,19 km ; **dette levée** à la clôture du `L128` | porte D |
| 7 | Compensation (rôle) | 3,09 -> 3,43 par minute (+ 11 %) | avant le `L117` | stable | réserve A2 du `L117` ; suivi `L124` | porte D |
| 8 | Cinq écarts du `L105`, face-à-face du gardien d'abord | 0 à 99 : face-à-face + 9 % ; 100 à 199 : aucun confirmé (+ 2,6 %, p = 0,20) | avant le `L105` (`16bdc2d`) | dans le bruit | réserve A1 de l'expert du `L105` ; suivi `L124` | porte A faite (verts) ; porte D |
| 9 | Test de scène du `L105` : départ arrêté (accélération ignorée par `return_time_s`) | sous-estimation de 12 à 46 % au `L105` (cas variés par Teamwork) ; remesurée au `L127` (PC, 13/12/2026) après le `L128`, cas variés par Acceleration (décision du propriétaire du 13/12/2026) : à 5 m, 52,9 % / 50,6 % / 45,4 % pour Acceleration 11 / 55 / 99 ; à 15 m, 28,9 % (Acceleration 11) | `main` `dacd497` | documentée et bornée (à 3 points de la mesure) | `L127` (test `test_the_urgency_estimate_ignores_acceleration_from_a_standing_start`) ; corriger l'estimation serait un autre ticket, sur décision du propriétaire | **limite connue, bornée** : tout changement de l'accélération ou de l'estimation fait échouer le test ; porte D |
| 10 | Volume de course après le `L128` (retour à pleine allure jusqu'à 1 m de sa place) | km par joueur de champ 12,89 -> 13,63 (+ 5,8 %, IC95 + 5,0 à + 6,5 %) ; hausse au trot, course au-dessus de 19,8 km/h inchangée par poste ; perte de course intense en fin de match non dégradée | `L105-apres-100` (moteur `d35176f`) | aucune cible avant `L80` ; nouvelle référence de la porte D | calibration (`L80` à `L82`), décision du propriétaire du 12/12/2026 ; **dette ouverte** après la fusion du `L128` (12/12/2026, `a8f0f34`) | porte D (contre la référence du `L128`) |
| 11 | Arrêts en possession, tenir sa place (ligne 3b de la porte A) après le `L128` | 5,05 -> 5,50 par minute (+ 9,0 %, rouge après Holm) | `L121b-cand-trace-100` (moteur `d35176f`) | diagnostic avant fusion ; **pas un artefact d'étiquette** (12/12/2026 : la clé de la 3b est le rôle, pas l'action affichée ; temps dans le rôle + 0,7 %, arrêts + 9,8 % par match) : vrais arrêts. **`L129`** : 98 % de la hausse à moins de 1 m de sa place, cycles arrêt-départ-arrêt en 3 s ou moins + 59 % (58 % de la hausse), arrêts plus courts (1,34 → 0,79 s) ; option (a) retenue par le propriétaire le 12/12/2026 (viser la glissade de sa place) ; **`L131`** : glissade en régime mixte (sauts 17 % du déplacement, vraie discontinuité 2,8 par minute), une vitesse lissée ou bornée est nécessaire ; contrôle visuel fait (match 0, Zakaria, 9:27-9:47 : 6 arrêts à l'écran, chacun avec un demi-tour) : à-coups visibles, (a) prioritaire ; **`L132a`** : 72 % des sauts de place en possession viennent du placement de construction en tout ou rien ; contrat (a) (`L132`) validé le 12/12/2026, exécution après le `L133` (correction de la construction), le rejeu de la série « avant » et le refigeage des seuils | `L132` après `L133` ; `L128` fusionné dans `main` le 12/12/2026 (`a8f0f34`), **dette ouverte** (décision du propriétaire : pas de clôture implicite) ; **`L135`** (13/12/2026, DEC-031 et DEC-032) : la place n'est pas la cause dominante (elle change de sens moins souvent que le ballon, 12,0 contre 13,5 par minute), mais un lien minoritaire réel existe (42 % des virages en « tenir sa place » précédés d'un changement de sens de la place dans la seconde, contre environ 18 % au hasard ; réserve A1 de l'expert, acceptée) ; le rôle n'est pas surreprésenté dans les virages (1,14 fois sa part du temps) ; pas de ticket « loi de suivi » | porte D |
| 12 | Ligne 4 de la porte A (cibles à 10 m/s ou plus) : la sonde lisait l'étiquette « tenir sa place » (`_legit`, `sonde_trace_sans_ballon.py`), donc la tolérance de Teamwork | **corrigée au `L130`** (13/12/2026) : `_legit` lit le rôle et la cible réelle ; biais de l'ancienne sonde − 3,6 % avant le `L128`, − 4,2 % après ; écart du `L128` avec la sonde corrigée + 1,4 % (IC95 + 0,5 à + 2,3 %), au lieu de + 2,1 % : verdict vert confirmé | **nouvelle référence de la porte D** : `L130-main-trace-100.json` (moteur `main` `1ba1979`, L133 compris, sonde corrigée), 23,15 par minute ; `d35176f` : 22,79 ; `a8f0f34` : 23,11 | ± 5 % (bande de la porte A) | `L130` (livré) ; **dette levée** à la clôture du `L130` | porte D (contre `L130-main-trace-100.json`, sonde corrigée ; jamais contre un relevé de l'ancienne sonde) |
| 13 | Virages lents (arrêt puis départ en sens inverse), tous rôles ; **fondue dans D-84 (b) le 24/12/2026** (`L54b2b`, DEC-274 : même phénomène, repère réel trouvé, porteur lot « aller au bout de sa course », phase 4) | M1 du `L135` (PC, 10 matchs) : 539 virages de plus de 90° par joueur de champ et par 90 min (définition déclarée : chaque fenêtre mobile de 0,5 s comparée à la précédente fenêtre mobile, fenêtres lentes ignorées) ; 340 en fenêtres consécutives ; 122 au-dessus de 1 m/s ; référence réelle environ 102 (Bloomfield et al. 2007, définition différente) ; « tenir sa place » 1,14 fois sa part du temps | `L135-virages-10.json` (moteur `main` `779bd50`) | aucune cible ; garde au `L134` : + 5 % au plus ; relecture à `L141` selon DEC-032 | `L134` (témoin et marquage des causes, contrôle à l'écran de 5 cas) ; DEC-032. Relevé du `L134` (PC, 10 matchs) : + 0,4 / + 1,6 / + 1,5 % selon les trois définitions, garde tenue ; causes (relevé « avant ») : cible qui bouge 80 % des virages (68 % au hasard), place retournée 42 % (25 %), rôle changé 37 % (20 %), zone morte 2 % (19 %) ; 340 virages consécutifs à 0,5 m/s par 90 min : condition de diagnostic du `L141` remplie par le chiffre (« cible qui bouge », à lire contre son repère au hasard) ; contrôle à l'écran des 5 cas (`L134-tirage.log`) reporté au `L141` (propriétaire, 13/12/2026, réserve A1 du `L134`) | porte 0 (`L141`) : diagnostic en fin de phase 0 si une cause porte la moitié des virages lents et plus de 204 par 90 min au-dessus de 0,5 m/s en fenêtres consécutives, ou 3 à-coups visibles sur 5 ; sinon porte D ; **porte 0 faite** (`L141`, DEC-058) : part attribuable au plus 37,5 % (cible qui bouge), 0 à-coup sur 5 à l'affichage (`mesures/L141-ecran-virages.log`) : **porte D** |
| 14 | Règle sans effet : « frappe de loin » (`LONG_SHOT_MARGIN` = 0, `decision.py`, tickets `18m` et `05l`) | code gardé, sans effet sur le jeu (marge nulle) ; on ne sait pas encore pourquoi la règle est morte | `L139a` (moteur `df42ca3`) | aucune ; pas de retrait sans savoir pourquoi elle est morte | décision du propriétaire du 14/12/2026 (P8 du `L139a`, « NO GO sur retrait ») ; décision à la calibration (`L80` à `L82`) | calibration (`L80`) |
| 15 | Hystérésis de la sortie du gardien (`ABANDON_LEAD_S` 0,3 s, `gardien.py`, `L35b`) | marge sans attribut contre le clignotement (même famille que R1 du `L115`) ; 0,24 demi-tour par match | `L139b` (moteur `df42ca3`) | aucune ; à la reprise, remplacer par une grandeur déjà dérivée d'un attribut (délai de réaction du gardien), pas rechiffrer la marge (avis de Fred) | décision du propriétaire du 14/12/2026 (Q6 du `L139b`, « GO pour Q6 ») ; avec la cause commune `S1` si elle la couvre | **`L58`** (phase 4, propriétaire, 28/12/2026, DEC-323), porte 4 (`L144`) ; rendez-vous d'origine : porte 3 (`L106`) |
| 16 | Règle sans effet : ancien tir analytique (`attempt_shot`, `classify_unscored`, remplacés par le tir en vol, 05a et 05e, appelés par des tests ; `neutral_open_chance`, scripts de mesure ; `shooting.py`) | code gardé, sans effet sur le jeu ; le cône `block_probability` n'en fait pas partie (il définit le face-à-face, `L147`) | `L139b` (moteur `df42ca3`) | aucune | décision du propriétaire du 14/12/2026 (Q7 du `L139b`, « GO pour Q7 ») ; décision à la calibration (`L80` à `L82`) | calibration (`L80`) |
| 17 | Course rapide en baisse après le retrait de R10 (`L140c`) : le joueur devant le ballon ne sprinte plus pour repasser 3 m derrière lui après une perte dans son camp | porte A (`L140c`, 100 matchs, PC), course au-dessus de 19,8 km/h : AD − 10,1 %, AG − 7,3 %, MOC − 8,0 %, MC − 6,5 % (base du `L117`), LB − 5,9 %, MDC − 5,9 % (base du `L117` ; − 4,2 % contre la référence par défaut) ; porte 1 (`L142`, DEC-154) : MDC revenu au niveau du `L117` (+ 6,9 % contre `df572f6`) ; AD, AG, MOC, MC, LB : − 10,8 à − 3,2 % contre le `L133` (lignes « info ») ; porte 2 (`L54a`, DEC-253) : étendue à AD, AG, BU, LB, MC, MOC, RB, baisse due aux `L164b` et `L188` (lecture des passes devenue juste, DEC-214), acceptée par le propriétaire le 23/12/2026, avant que le défaut de `meeting_point` soit connu ; part de ce défaut non séparée (DEC-254), à relire après le `L195` ; candidat contre `236986c`, 100 matchs, PC : − 4,8 % (AG) à − 15,5 % (MC) ; contre le `L188` : − 2,5 à + 1,8 %, aucune significative ; relue au `L195` (24/12/2026) : − 7,9 (DC) à − 15,9 % (MC) contre `236986c`, le défaut de `meeting_point` ne l'explique pas | `main` `9353cc5` (références `L133`, `L117`) | ± 5 % | `L150` (place côté but après une perte, diagnostic) ; suivi `L124` | porte 1 (`L142`, relue le 19/12/2026) ; porte D ; porte 2 rejouée (24/12/2026) : neuf postes entre − 4,4 % (BU) et + 2,6 % (LB) contre le `L188`, dans la bande ; − 7,9 à − 15,9 % contre la porte 1 ; `L164d` (26/12/2026) : MDC 697,6 m, + 4,8 % contre le `L188` sur 200 graines, référence de garde `L164c2-banc-100.json` (680,8 m), DEC-289 |
| 18 | Ballons libres disputés en hausse après le retrait de R9 (`L140b`) : le clignotement du suivi revient, l'effet de texture accepté au `L113` (− 6 %) s'inverse | 465,8 → 499,6 par match (+ 7,2 %, p = 1,7e-24 ; porte A du `L140b`, 100 matchs, PC) ; porte 1 (`L142`, DEC-154) : 474,9 par match, − 5,9 % [− 6,8 ; − 5,1] contre `df572f6` sur 200 graines, dû au `L163` (− 5,3 %) : retour près du niveau d'avant le `L140b` ; issues des ballons libres inchangées au `L163` ; rouge confirmé accepté comme dette étendue (porteur `L164`) | `main` `9353cc5` (`L133-apres-100`) | ± 5 % | décision du propriétaire du 14/12/2026 (« oui, j'accepte la ligne rouge ») ; `L149` (engagement des attributions défensives, diagnostic, reporté après la calibration, DEC-082) ; `L164` (porte 1, DEC-154) | porte 0 (`L141`, contre `L140b-apres-100`) ; porte 2 (`L54`) ; garde exécutable (DEC-155) ; **rupture de contenu au `L188`** (21/12/2026, DEC-215) : l'épisode s'ouvrait surtout sur des poursuites de passes adverses (base `9416403c` : 392,1 prises du rôle en contexte A contre 248,9 en contexte C) ; il ne compte plus que les vrais ballons libres (684,1 -> 125,3 par match) ; nouvelle référence `L188-apres-100.json`, les valeurs antérieures ne sont plus comparables ; lecture de la ligne 13 de la porte 2 en question de niveau 3 en attente ; porte 2 rejouée (24/12/2026) : 125,3 → 125,1 contre le `L188` |
| 19 | Issue de l'arrêt (capté, repoussé, claqué, `save_shares`, `shooting.py`) lue sur la chance d'avant la frappe (`ShotFlight.chance`) au lieu de ce que le gardien a eu à arrêter ; échelle `SAVE_DIFFICULTY_REF` 0,30 sans repère (constante au propriétaire) | K1 du `L139b` manqué (ρ = 0,491 puis 0,484) | `L139b` (moteur `df42ca3`) | captés décroissants par tiers de marge, IC des tiers extrêmes disjoints, garde ± 5 % sur arrêts et corners (critère du `L139b`) | Q4 du `L139b` (« GO pour Q4 », 14/12/2026, inscrit, non ouvert) ; dette de modèle, pas une rustine (avis de Fred, `L141`) | **`L58`** (phase 4, propriétaire, 28/12/2026, DEC-323), porte 4 (`L144`) ; rendez-vous d'origine : porte 3 (`L106`) |
| 20 | Passes jouées dans une ligne fermée pendant la rotation du porteur : la rustine P3 (`LANE_CLOSED_DROP`, marge de 0,3) retirée au `L156` (repli (B), DEC-056), la passe décidée part toujours | 42,3 passes par match que l'ancienne règle abandonnait, 24,8 pertes attendues par match (IC [23,9 ; 25,8], sonde `L156-B-sonde-100`) ; banc : pertes de balle 221,8 → 240,9, tirs par équipe 19,86 → 18,53 (− 6,7 %), buts 6,57 → 5,90 | `f0f731f` (`L156-avant-100`) | défaut revenu, sans seuil (DEC-057, « Oui j'accepte ») ; base des témoins des phases 1 et 2 : `L156-B-apres-100` | `L157` (phase 4 : redécision sur ce qu'il voit, clés de jugement continues) | porte 4 (`L144`) |
| 21 | Allers-retours en 2 s, défense replacement (ligne 2 de la porte A) en hausse sur la phase 0 : retraits de rustines (`L140a`, `L140b`, `L140c`, puis `L156`) et autres correctifs ; lien avec le clignotement du suivi revenu au `L140b` à diagnostiquer ; voisine de la dette n° 3 | 2,472 → 2,596 par minute, + 5,0 % [+ 3,8 ; + 6,3] (200 graines, PC ; 0 à 99 : + 5,6 % ; 100 à 199 : + 4,5 %) ; diagnostic `L51a` (16/12/2026) : Q1 ambiguë (à 0,5 s aucune cause dans la place ; à 0,1 s hauteur de ligne 45 % et ballon 26 % de l'écart) ; relue à la livraison du `L51b` : 2,614 → 2,517 par minute contre `df572f6` (− 3,7 %, IC [− 5,4 ; − 2,0 %], Holm ; graines 0 à 99, PC, `L51b-lecture.log`), à 1,7 % de `b0d3924` sur ces graines ; porte 1 (`L142`, DEC-154) : 2,614 → 2,554 par minute (− 2,3 %, vert, ligne 2) ; **porte 3 (`L106`, 28/12/2026) : rouge confirmé, + 8,3 % contre `d26dc1aa`, suivie sous D-126 (`docs/DETTES.md`)** | `b0d3924` (`L130-main-trace-100`, `L141-ref-trace-g100-199`) ; base de surveillance `df572f6` | + 5 % au plus contre `df572f6` | `L51` (mesure d'entrée : lit cette ligne et attribue l'écart) ; DEC-059 | porte 1 (`L142`) ; porte D |
| 22 | Course rapide DC en hausse après le `L163` (le central lancé est reconnu comme arrivant à temps et sort plus souvent pour presser ou couvrir) | + 8,3 % [+ 6,3 ; + 10,2] (200 graines, PC), 387 → 415 m par joueur ; lignes 2, 4, 16, 17 vertes ou en baisse | candidat de la porte 1 (`L142-cand-banc-100`, moteur `236986c`) | ± 5 % | DEC-154 (« A : trois dettes, relues porte 2 ») ; `L164`, `L173` (retiré le 19/12/2026, DEC-157 ; critères déclarés : DC et MDC au-dessus de 19,8 km/h, ballons libres) ; D-41 | porte 2 (`L54`) : hausse au-delà de + 5 % ou retournements de la dernière ligne au-delà de + 5 % : diagnostic des sorties du central avant la phase 3 ; porte D ; garde exécutable (DEC-155) ; porte 2 rejouée (24/12/2026) : critères non atteints (DC − 7,9 %, retournements − 0,5 %) ; relue après le `L164c` ; ré-acceptée au `L164c2` (420,8 m, + 1,5 % contre la porte 1), plafond 435 m (DEC-287) ; `L164d` : 428,2 m, hausse localisée dans la compensation |

## Réserve A3 du `L128`, reformulée par le propriétaire (12/12/2026)

Formulation de l'expert refusée (« NO GO sur A3 telle qu'elle est formulée ») : sa prémisse, un effet de seuil dans les figés, est démentie par le code (`sonde_bloc.py:155-167` ne lit ni la tolérance ni la part de retour). Réserve acceptée à la place, mot pour mot :

> « La baisse des figés (−63 %) est un progrès comportemental, pas un effet de seuil : la sonde ne lit pas Teamwork. Cependant, la ligne 4 (cibles >10 m/s) lit l'étiquette via `_legit` et dépend donc de Teamwork. Son verdict vert au L128 est valide aujourd'hui, mais la métrique sera corrigée avant d'être utilisée comme référence de porte D — sinon elle mesurera une chose différente après L128 qu'avant. »

Suivi : dette n° 12, ticket `L130`.

Levée au `L130` (13/12/2026) : relevés `L130-d35176f-trace-100`, `L130-a8f0f34-trace-100`, `L130-main-trace-100` (PC, graines 0 à 99, même calcul que `scripts.porte`), comparaison `mesures/L130-ligne4.py` et `L130-ligne4.log`. Tout relevé de la ligne 4 antérieur au `L130` (dont `L121b-cand-trace-100` et `L128-apres-trace-100`) reste lisible contre un relevé de la même sonde, jamais contre un relevé de la sonde corrigée.

## Trace du contrat pour le contrôle qualité (leçon du `L121b`, 12/12/2026)

Le QC n'a ni `git` ni horodatages : le dossier de clôture d'une porte joint **le commit qui porte le contrat** (`git log -1 --format="%h %ci" -- docs/agents/portes.md` au lancement des séries) et **l'heure de chaque relevé** (`ls -l --time-style=full-iso` des sorties), pour qu'il vérifie que le contrat précède les séries.
