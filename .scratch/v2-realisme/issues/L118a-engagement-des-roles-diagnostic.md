# L118a: Engagement des rôles au changement de porteur : diagnostic (S1, moteur inchangé)

**Origine :** `L112b` (P1 bis : 55 % des changements de rôle au début ou à la fin d'une passe), `L115` (S1, corrigé par l'expert) : les titulaires de `DefensiveRoles` sont rangés par (rôle, porteur) (`defense.py:475`, `:592`) ; au nouveau porteur, aucun ne correspond et tous les rôles sont réattribués ; la mémoire survit au ballon libre (`:611-617`).

**Découpage (roadmap « portes », décision du propriétaire du 10/12/2026)** : l'ancien `L118` est coupé en deux. Ce ticket (`L118a`) est le **diagnostic seul, sans modification du moteur** ; la correction (`L118b`) n'est **créée que si ce diagnostic la déclenche**, avec un contrat complet (classification, critère d'arrêt, modèle soumis au propriétaire, critères déclarés).

**What to build :** diagnostic, moteur inchangé (sonde `L112b`, 100 matchs, graines 0 à 99, PC). **Rapport chiffré** :
1. **Quelle sous-cause domine** les 55 % de changements de rôle liés au ballon (`L112b` ; après le `L116` : « ballon : tenu » 29,1 %, « ballon : passe » 24,4 %) : **début de passe**, **fin de passe** (réception) ou **changement de porteur** (perte, récupération, ballon libre repris), chacune en part et par minute ;
2. dans chacune, part du **jeu** (nouveau presseur, nouveau marquage justifié par la nouvelle situation) et part du **va-et-vient** (retour au rôle quitté dans le délai de réaction du joueur) ; même lecture à la perte (lien `L105`) ;
3. **à quel coût réaliste** on peut réduire la sous-cause dominante : mécanisme à toucher (lectures du code citées), lignes de code moteur estimées, risque sur la charge et le pressing, estimation de `L118b`.

**Déclenchement de `L118b`** : le va-et-vient fait **au moins 25 %** des changements de rôle de la sous-cause dominante. Sinon : `L118b` n'est pas créé, ce ticket clôt S1.

**Blocked by :** `L117`. **Bloque :** `L119` ; `L118b`, s'il est créé.

**Place de `L118b` (décision du propriétaire du 10/12/2026)** : **après la porte A** (`L121`), aux deux conditions remplies par la chaîne : `L118a` livré avant, et la porte A mesure les changements de rôle (tronc commun du `L121`). Si l'une des deux tombe, `L118b` reste avant la porte A. Après elle, il se mesure contre la porte A à sa propre clôture.

**Recalage après le `L116` (point 0 de la roadmap, 10/12/2026)** : le `L116` n'absorbe **rien** des changements de rôle (15 614 → 15 554 par match, − 0,4 % ; causes « ballon : tenu » 4,47 → 4,45 et « ballon : passe » 3,76 → 3,72 par minute, sonde 100 matchs, PC). Hypothèse inchangée ; base de mesure = `.scratch/v2-realisme/mesures/L116-apres-sonde-analyse.log` (15,29 changements de rôle par joueur et par minute).

**Status:** livré (11/12/2026), validé expert + QC

## Estimation

**Roadmap « portes » (10/12/2026)** : `L118a` seul = **2 h 45** (travail 2 h 05 : sonde 30 min, lecture de code et découpage des trois sous-causes 45, rapport chiffré et coût de `L118b` 50 ; + **clôture allégée 40 min**, ticket de mesure seule, décision du propriétaire du 10/12/2026 ; 3 h 25 avec une clôture complète). `L118b`, s'il est déclenché : **4 h 55** (détail ci-dessous), ticket à créer.

**Réestimation avant la chaîne (10/12/2026, décision du propriétaire)**, pour mémoire : **8 h 20**, en deux tickets à la création de la correction (`L118a`, `L118b`), chacun avec sa clôture : diagnostic **3 h 25** = travail 2 h 05 (sonde 30 min, lecture de code 45, rapport 50) + clôture 80 ; correction **4 h 55** = travail 3 h 35 (modèle 30 min, développement 60, tests 35, mesures et lecture 50, seconde version probable comme au `L113` 40) + clôture 80. Sans correction : 3 h 25. Correction au-delà de 4 h, examinée pour découpage : non, un seul mécanisme (engagement des rôles au changement de porteur), seconde version comprise ; à revoir si elle dépasse 300 lignes de code moteur. Règle : travail + **80 min par clôture** (intégration × 1,5 du registre, environ 30 min, plus la clôture expert + QC, environ 50 min ; réel des `L113` et `L114` : 100 et 65 min). Contrat compris : classification et critère d'arrêt relus, modèle soumis au propriétaire, critères déclarés au comparateur (`--criteres`) avant la série.

Estimation initiale : diagnostic 2 h 30 ; correction 3 h 30 si elle a lieu (découpage si plus de 300 lignes de code moteur). Confiance : faible. Temps machine à part : sonde de 100 matchs (environ 20 min), puis sonde et banc avant/après.

## Acceptance criteria

- **Classification** : systémique (diagnostic, aucun code moteur).
- **Critère d'arrêt** : le diagnostic ne peut pas séparer début de passe, fin de passe et changement de porteur sans instrumenter le moteur : retour au propriétaire (pas d'instrumentation moteur dans ce ticket ; la sonde peut être étendue).
- [x] Sous-cause dominante chiffrée (début de passe, fin de passe, changement de porteur ; part et par minute), 100 matchs, graines 0 à 99, PC : **début de passe**, 47,0 % des changements de cause « ballon » (4,18 par joueur et par minute)
- [x] Jeu contre va-et-vient dans chaque sous-cause, à la passe et à la perte (table ci-dessous)
- [x] Coût réaliste de la réduction (mécanisme, lignes de code moteur, risques) ; décision `L118b` : **non déclenché** (va-et-vient de la sous-cause dominante 10,4 % < 25 %), soumis au propriétaire
- [x] Moteur inchangé (`v2engine/` hors diff ; empreinte du match identique avec et sans la sonde, test `test_trace_probe_leaves_the_engine_unchanged`) ; critère d'arrêt non franchi : la sonde sépare les trois sous-causes sans instrumenter le moteur
- [x] Test de la sonde : classification des événements du ballon (`test_ball_events_split_pass_start_reception_and_change_of_holder`) ; suite complète (PC, en parallèle) : **4 411 passés, 5 ignorés** (NLG)

**Pour `L118b`, s'il est créé** (repris de l'ancien `L118`) : engagement qui survit au changement de porteur, dérivé d'un temps existant, sans constante nouvelle, modèle soumis au propriétaire avant le code ; critères : changements de rôle 15,3 → au plus 12 par minute, allers-retours en 2 s − 30 % ; charge, pressing, couverture, ballons libres, buts et xG en transition dans le bruit ; critère d'arrêt : charge par poste hors bande, récupérations en 5 s ou couverture dégradées, constante nouvelle nécessaire.

## Diagnostic (11/12/2026)

**Mesure** : `scripts/sonde_trace_sans_ballon.py` étendue (moteur inchangé) : événement du ballon vu par l'intention (deux observations avant, comme la cause « ballon » de la sonde), rangé en trois sous-causes ; chaque changement de rôle porte l'événement, la cause de la sonde et le moment (« à la perte » : 5 s au plus après le changement d'équipe en possession). 100 matchs, graines 0 à 99, PC, base `L117` (`bafb323`) : `.scratch/v2-realisme/mesures/L118a-sonde-100.log` (JSON de 120 Mo hors dépôt). Changements de rôle et causes identiques à la sonde de clôture du `L117` (« ballon : tenu » 4,45, « ballon : passe » 3,69 par minute).

**Critère déclaré avant la série** : va-et-vient d'une sous-cause = (départs repris dans le délai de réaction du joueur, `reaction_delay_s`, Anticipation + retours dans ce délai) / changements de rôle de la sous-cause ; `L118b` déclenché à 25 % pour la sous-cause dominante. La lecture à 2 s (fenêtre des allers-retours du `L112b`) est donnée pour information.

**1. Sous-causes** (changements de rôle de cause « ballon », 8,88 par joueur et par minute, 60 % de tous, 14,74 par minute après le `L117`) :

| Sous-cause | Part | Par minute | Va-et-vient au délai de réaction (départs repris + retours) | À 2 s |
|---|---|---|---|---|
| Début de passe | **47,0 %** | 4,18 | **10,4 %** (5,0 + 5,4) | 34,8 % |
| Changement de porteur | 27,2 % | 2,41 | 3,0 % | 10,7 % |
| Fin de passe (réception) | 22,1 % | 1,96 | 16,9 % | 53,1 % |
| Arrêt de jeu | 3,8 % | 0,33 | 6,6 % | 18,9 % |

Changement de porteur : interception 1,45 par minute (va-et-vient 0,4 %), ballon libre repris par l'adversaire 0,36, ballon devenu libre 0,43, ballon libre repris par l'équipe 0,17. Délai de réaction moyen des joueurs qui changent de rôle : 0,58 s. Événements par match : 1 220 débuts de passe, 1 016 réceptions, 179 interceptions, 111 arrêts, 111 ballons devenus libres, 81 repris, 29 tacles ou duels.

**2. Jeu contre va-et-vient, à la passe et à la perte** (tous les changements de rôle au pas d'un événement) :

| Moment, sous-cause | Part de tous | Va-et-vient au délai | À 2 s |
|---|---|---|---|
| Jeu installé, début de passe | 22,9 % | 10,1 % | 35,5 % |
| Jeu installé, fin de passe | 10,3 % | 17,4 % | 55,9 % |
| Jeu installé, changement de porteur | 3,6 % | 10,5 % | 40,0 % |
| À la perte, changement de porteur | 15,0 % | 0,8 % | 2,2 % |
| À la perte, début de passe | 5,6 % | 11,1 % | 31,8 % |
| À la perte, fin de passe | 3,1 % | 15,3 % | 43,0 % |
| Sans événement du ballon (attributions, règles locales) | 37,2 % | 21,7 % | 52,4 % |

- **Début de passe : du jeu pour l'essentiel.** Paires les plus fréquentes : replacement → marquage (0,47 par minute), marquage → replacement (0,33), presseur → marquage (0,32), replacement → lecture de passe (0,31), replacement → presseur (0,26), marquage → presseur (0,25) : le marqueur du receveur part le presser, le presseur du passeur le marque, un joueur lit la passe. Chacun répond à la nouvelle situation.
- **Le va-et-vient au délai de réaction est faible** (10,4 %, soit 0,43 par minute, 2,8 % de tous les changements). La part à 2 s (34,8 %) vient surtout de **l'aller-retour départ de passe → réception** : un rôle pris au départ de la passe est rendu à la réception, une durée de vol (environ 1 s) plus tard, au-delà du délai de réaction ; la fin de passe le montre (53 % à 2 s, paires marquage → replacement et lecture de passe → replacement). Ce sont deux changements de situation réels (receveur à presser pendant le vol, puis porteur installé) ; ils ne relèvent pas du va-et-vient défini au contrat.
- **À la perte : aucun va-et-vient** (0,8 % au changement de porteur) : la réorganisation qui suit la perte est du jeu (lien `L105` : rien à corriger de ce côté dans l'engagement des rôles).
- **Hors de la sous-cause S1** : les changements sans événement du ballon (5,49 par minute, va-et-vient 21,7 %, dont « suivi du pressing d'équipe, receveur (non) suivi » 1,67 par minute) portent le va-et-vient le plus élevé ; ils relèvent des attributions (suivi, marquage), pas du changement de porteur.

**3. Coût réaliste d'une réduction** (pour mémoire, `L118b` non déclenché) :
- Mécanisme : au départ d'une passe, le receveur devient porteur fictif à son point de réception (`v2engine/defense.py:617-629`) ; les titulaires étant rangés par (rôle, porteur) (`:629`, `_keep` `:591`), aucun ne correspond au receveur et presseur, couverture et zones repartent sans titulaire ; le marquage n'a pas de mémoire (`_closest_to` à chaque pas, `:704-722`) et le receveur, devenu porteur, sort de la liste des attaquants marqués.
- Correctif possible : titulaires rangés par (rôle, équipe) et non par porteur, gardés selon la règle B du `L117` ; environ 40 à 60 lignes de code moteur.
- Gain plafonné (corrigé après la réserve A1 de l'expert : base 14,74 par minute après le `L117`, et non 15,3, base du `L116`) : le va-et-vient du début de passe fait 0,43 changement par minute (2,9 % de tous) ; en supprimant aussi l'aller-retour départ → réception du début de passe (1,45 par minute à 2 s), le total passe à environ 13,3 ; en retirant tous les changements de cause « ballon » pris dans un aller-retour à 2 s (environ 2,8 par minute), environ 11,9, à la cible de l'ancien `L118` (12). Fourchette : 13,3 à 11,9.
- Risques : un presseur gardé d'un porteur au suivant court derrière la passe (charge des milieux, déjà + 2 % au `L117`) ; le marqueur du receveur ne part plus le presser.
- Estimation de `L118b` s'il était créé : 4 h 55 (inchangée).

**Décision proposée au propriétaire** : `L118b` **non créé** (critère déclaré : 10,4 % < 25 %) ; ce ticket clôt S1. La porte A (`L121`) lira les changements de rôle sur la base qui comprend le `L117`. Piste hors S1, à examiner seulement si la porte A la signale : le va-et-vient des attributions sans événement du ballon (suivi du pressing d'équipe, marquage).

## Comments

- **11/12/2026, passage 1** (clôture allégée, mesure seule ; base `bafb323`, empreinte `4001ecdc…`) : expert `APPROVED_WITH_RESERVATIONS`, QC `VALIDÉ` ; clôture VALIDÉ avec réserve acceptée.
  - A1 (réserve) : gain plafonné d'un `L118b` calculé sur la base du `L116` (15,3 par minute) au lieu de 14,74 après le `L117` ; conclusion « au-dessus de 12 » non établie. Corrigée dans le point 3 (fourchette 13,3 à 11,9). Acceptée par le propriétaire : « J'accepte A1, pas de L118b, lance la clôture » (11/12/2026).
  - A2 (facultatif, non traité) : si la porte A signale les changements de rôle, isoler l'aller-retour départ de passe → réception avant de conclure (paire marquage → replacement à la réception, 0,35 par minute).
  - QC, réserves non bloquantes : décision sensible à la définition (34,8 % à 2 s) ; un aller-retour peut compter deux fois dans le va-et-vient (gonfle le chiffre, reste sous 25 %).
- **Décision du propriétaire** : `L118b` **non créé** (« pas de L118b ») ; ce ticket clôt S1.
- **Durée** : estimé 2 h 45 (travail 2 h 05 + clôture allégée 40 min), réel environ 1 h 45 (sonde et test 35 min, lecture de code 15, rapport 30, clôture 25) ; écart − 36 % : sonde du `L112b` facile à étendre, code de la défense déjà lu au `L117`, un seul passage de revue. Temps machine à part : sonde 22 min, suite 4 min.
- **Fusion** : branche partie du `L117` (systémique, en attente de la porte A) : fusion avec lui, après la porte A.
