# L105: Décision d'urgence au retour (réserve A1 du `L119`) et mesure de la bascule (ex « bascule d'état homogène »)

**Recadrage du 11/12/2026 (constat à acter, demandé par le propriétaire)** : le ticket reposait sur une **prémisse fausse**. Il supposait qu'à la perte chacun bascule à son propre délai, sans signal commun ; le code et la mesure du lancement montrent que le signal commun existe déjà (situation de l'équipe, délai de réaction propre selon Anticipation) et que la dispersion mesurée vient surtout de joueurs qui ne doivent pas revenir (marquage, pressing, couverture) et du demi-tour. Le `L105` **n'est plus « bascule homogène »** : il devient **correction de la décision d'urgence (A1 du `L119`) + correction de la mesure de la bascule**. Aucun nouveau mécanisme de bascule. Décision du propriétaire : « GO sur le contrat, mais avec un constat honnête à acter ».

**Lot créé le 09/12/2026** (revue du découpage du `L100` par le propriétaire : la bascule homogène, d'abord fusionnée dans le `L98`, en sort comme lot séparé). Constat du visionnage du 09/12/2026 : à la perte ou à la récupération, la bascule de l'équipe est disparate.

**Ce qui existe déjà, lu dans le code (09/12/2026), à confirmer par le diagnostic du `L98` :** chacun bascule à son propre délai de perception, sans signal commun ; repli et resserrement à la perte (`L02`, `L03`, livrés) ; cibles du bloc dans `bloc.py`.

**What to build :**

1. À la perte ou à la récupération, **tous les joueurs basculent au même moment**, avec un délai de réaction propre : base + f(Work Rate, Anticipation, Decisions).
2. **Les cibles de repli et de pressing sont celles du bloc** (`bloc.py`, vérifiées par le `L98`) : ce lot ne change que le poids et la priorité des cibles au moment de la bascule ; il ne duplique ni le coulissement ni la compacité.

**Garde-fou (remarque A5 de l'expert, 09/12/2026)** : le signal de bascule est commun, mais le délai de chaque joueur reste réellement dispersé (attributs) ; pas de bascule synchronisée artificielle. La porte A (`L121`, ex-`L107`) mesure cette dispersion.

**Attributs :** Work Rate, Anticipation, Decisions. Anticipation règle déjà la perception (délai de lecture) : vérifier le double comptage, `docs/CARTE_ATTRIBUTS_V2.md`.

**Constantes :** à figer dans ce ticket avant le code, après le diagnostic du `L98` (délai et dispersion mesurés).

**Blocked by :** `L98` (ordre impératif) ; `L119` (modèle de retour posé avec celui-ci) et `L119b` (smoke test des P-fixes : arrêt si rouge ; rouge le 11/12/2026, joueurs figés + 63 %, cause `L119`), puis `L119c` (diagnostic des figés, livré le 11/12/2026) et `L119d` (décision du propriétaire du 11/12/2026 : métrique des figés corrigée, hausse des figés réels due au `L119` acceptée comme réserve nommée ; condition ci-dessous), roadmap « portes » du 10/12/2026. **Note** : si `L120` est déclenché, il passe avant le `L105` (ordre, pas de dépendance dure). **`L70` (fatigue) n'est plus prérequis** (décision du propriétaire du 10/12/2026, « L105 AVANT la Porte A », dépendance résolue au `L115`) : le délai de bascule passe seulement par `anticipation.reaction_delay_s`, sans terme de fatigue propre ; `L70` y ajoutera la fatigue en un seul point, et la porte C+D relira la bascule.

**Lien :** `L02`, `L03` (livrés), `L121` (validation géométrique, ex-`L107`).

**Bloque :** `L121` (porte A, qui ferme le cœur collectif, bascule comprise ; elle reprend les mesures du `L107`, absorbé le 10/12/2026).

**Status:** livré (11/12/2026), validé expert + QC

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 25 min |
| Développement | 1 h 00 |
| Tests | 40 min |
| Intégration et vérifications | 40 min |
| **Total** | **2 h 45** |

Confiance : moyenne. Temps machine à part : série avant/après de 100 matchs, suite complète.

## Acceptance criteria

- **Classification** : systémique (signal de bascule commun à toute l'équipe) ; modèle posé avec celui du `L119`.
- **Critère d'arrêt** (écrit au lancement, 11/12/2026) : (a) scène Teamwork 11 à 5 m de sa place, temps de retour estimé par la décision d'urgence et arrivée simulée (à 1 m, `ARRIVAL_M`) concordants à 10 % près ; (b) 100 matchs avant / après, PC : figés des DC non amplifiés (sonde du bloc, définition du `L119d`), buts dans le bruit, prise de rôle défensif inchangée (0,7 s). Un des trois en échec -> arrêt, pas de seconde version sans décision du propriétaire.

**Contrat (11/12/2026, validé)** :
1. **Pas de nouveau mécanisme de bascule** : le point 1 du « What to build » est en place (signal commun, délai selon Anticipation) ; Work Rate et Decisions n'y sont pas ajoutés (double lecture).
2. **Décision d'urgence** (`defense.retreat_urgent`, appelée au replacement) : temps de retour à l'allure réellement exécutée, loi du `L119` intégrée jusqu'à `ARRIVAL_M` (au-delà de la tolérance de Teamwork, pleine allure ; en deçà, l'allure décroît avec l'écart : temps = tolérance / vitesse × ln(écart / `ARRIVAL_M`)). **Aucune constante nouvelle** (tolérance de Teamwork, allure de Work Rate, `ARRIVAL_M` existant). Le repli (`REPLI`, allure non pondérée) garde le calcul actuel.
3. **Mesure de la bascule** (outillage, `scripts/sonde_bloc.py`) : dispersion du premier pas des seuls joueurs dont le rôle est de revenir (replacement, repli), vers la cible qu'ils visent (erreur de Positioning comprise) ; lue par la porte A.
4. Classification : **systémique** (décision de tous les joueurs qui se replacent) ; attend la porte A, sans fusion avant.

**Limite connue (décision du propriétaire du 11/12/2026, remarque du QC)** : **la correction A1 corrige la vitesse, pas l'accélération.** Le temps de retour suppose le joueur déjà à son allure ; parti arrêté, l'estimation est trop courte de 12 à 46 % (accélération ignorée, comme avant le `L105`). Consignée, non corrigée ici : ne pas lire A1 comme complet.

**Estimation révisée** : environ 3 h de travail (analyse 45 min faite, code et tests 45 min, outillage 20 min, lecture et rapport 20 min, clôture complète 80 min) ; temps machine environ 1 h (banc et sonde du bloc, 100 matchs, avant et après ; suite complète).
- [x] Vérifier l'absence de double lecture de Work Rate avec `L113` (décision du propriétaire du 10/12/2026) : le suiveur gardé par le `L113` court à `follow_intensity`, plancher `_REPLACE_INTENSITY` (Work Rate, allure) ; et avec `L108b` (`_URGENCY_MARGIN_S`, Work Rate, moment du départ) : un seul calcul du moment du départ
- [x] Délai de bascule calculé seulement par `anticipation.reaction_delay_s` (plus la répartition de Work Rate fixée au `L119`), sans terme de fatigue propre (condition de la levée de `L70`, `L115`)
- [x] **Décision d'urgence (réserve A1 de l'expert du `L119`, acceptée par le propriétaire le 11/12/2026, dans le périmètre de ce ticket, ni ticket annexe ni rustine)** : depuis le `L119`, l'allure de retour exécutée vaut allure × min(1, écart / tolérance de Teamwork), alors que `retreat_urgent` (`defense.py`) calcule le temps de retour à l'allure non pondérée et garde le sprint jusqu'à `ARRIVAL_M` : le joueur se croit arrivé plus tôt qu'il ne l'est. Le contrat écrit au lancement dit explicitement que la décision d'urgence utilise le délai de réaction (`reaction_delay_s`, Anticipation) déjà en place et le temps de retour à l'allure réellement exécutée, **sans constante nouvelle** ; mesuré avant/après sur les mêmes graines (scène : Teamwork 11, à 5 m de sa place, décision et arrivée simulée concordantes à 10 % près ; en match, 100 matchs, PC)
- [x] Constantes figées dans le ticket avant le code : aucune constante nouvelle (contrat du 11/12/2026, point 2)
- [ ] *(remplacé par le contrat du 11/12/2026)* : pas de nouveau mécanisme de bascule ; la prise de rôle défensif (0,7 s) est mesurée en match. Ancien critère : Scène : perte au milieu : tous les joueurs de champ changent de cible dans la fenêtre de leur délai, sans joueur resté dans son rôle offensif
- [x] En match (100 matchs, PC, avant/après) : buts dans le bruit (+ 0,11 ± 0,67) ; dimensions du bloc inchangées sur le match (hauteur de fin de match − 1,5 m : réserve A1 de l'expert, porte A). « Dispersion du délai de bascule en baisse » *(remplacé par le contrat du 11/12/2026)* : sans nouveau mécanisme, elle n'a pas à baisser ; la nouvelle mesure (revenants, 0,9 s) est la base de la porte A
- [x] **Figés des DC non amplifiés** (3,81 -> 3,68) (condition 3 du propriétaire, 11/12/2026, ticket `L119d`) : avant la clôture, sonde du bloc (définition du `L119d`), 100 matchs avant / après, figés par match et par poste, DC d'abord. Le `L105` ajoute des sauts de place, motif des faux positifs du `L119c`, et peut amplifier les vrais figés. Amplification significative des figés des DC -> arrêt et diagnostic ciblé (leçon `L108` / `L111` : effet aval d'un changement sur un défaut déjà connu).
- [x] Déterminisme (PC, deux exécutions, graines 0 et 1, 10 min : empreintes `49d66941…` et `65430220…` identiques) ; suite complète passée (4 418 passés, 5 ignorés)

## Comments

**09/12/2026, chiffres du diagnostic `L110` (100 matchs, PC, état `ebb79b9`) :** dans les contres (récupération à 40 m ou plus du but, 0,62 but par match), 5,3 défenseurs de champ sont derrière le ballon à la récupération, 2,3 à + 5 s, 0,9 au tir. Au tir, les défenseurs devant le ballon tiennent surtout le rôle `replacement` (60 %) plutôt que `repli` (15 %) ; à + 1 s, ils se replacent (24 %) plus qu'ils ne repassent derrière le ballon (18 %), à une allure de 0,69. Ce sont eux que la bascule à la perte doit faire repasser derrière le ballon. Relevés : `mesures/L110-actuel-100.json`, `mesures/L110-comparaison.log`.

**11/12/2026, analyse au lancement (moteur `L119` + `L119d`, branche `claude/v2-realisme-L105`)** :
- **Le signal commun existe déjà** (`situation.SituationTracker`) : la situation de l'équipe change au même instant pour tous (perte, récupération), chaque joueur la perçoit après son délai de réaction (`anticipation.reaction_delay_s`, Anticipation, 0,4 à 1 s) ; rôle défensif pris à 0,7 s en médiane (quartiles 0,6 / 0,8 s, sonde du bloc, `mesures/L119d-bloc-100.log`). Le point 1 du « What to build » (signal commun, délai propre selon les attributs) est donc en place ; y ajouter Work Rate ou Decisions doublerait leur lecture (allure de retour, erreur de jugement de l'urgence, `L108b`).
- **D'où vient la dispersion de 3,1 s** (premier pas vers sa place, dernier moins premier de l'équipe) : décomposition au premier relevé après la prise de rôle défensif (`mesures/L105-decomposition.py`, `-100.log`, 100 matchs, PC ; 172 572 joueurs à plus de 5 m de leur place à la perte). Classes (ordre fixé avant la série, essai de 2 matchs) : **cible ailleurs** 31 % (premier pas à 1,6 s après la prise de rôle, 14 % jamais en 6 s ; marquage 35 %, presseur 14 %, couverture, compensation et ballon libre 9 % : rôles défensifs légitimes ; replacement 35 % : cible = place avec l'erreur de Positioning ou ligne de passe, pas la place de la sonde) ; **élan** 14 % (il courait dans l'autre sens à 2,1 m/s : premier pas à 1,0 s, physique) ; **allure basse** 3 % ; autre 52 % (premier pas à 0,4 s). Dernier à faire son premier pas : cible ailleurs 56 %. **Sans la classe « cible ailleurs », la dispersion tombe à 1,8 s.**
- Conclusion : la bascule n'est pas disparate par la perception ; sa dispersion mesurée vient surtout de joueurs qui font autre chose qu'un retour (marquer, presser, couvrir) et de la physique du demi-tour. Contrat proposé au propriétaire (voir la réponse du 11/12/2026), code moteur non commencé.

**11/12/2026, résultats (PC, 100 matchs appariés par graine, base `16bdc2d`, worktree `C:\simulafoot-series\L105-base` avec la sonde du bloc du ticket)** :
- **Code** : `bloc.return_time_s` (temps de retour à l'allure exécutée par la loi du `L119`, jusqu'à `ARRIVAL_M`) ; `defense.retreat_urgent(..., proportional=True)` l'emploie au replacement (`cerveau`), le repli garde l'écart divisé par l'allure. Aucune constante nouvelle.
- **(a) Scène** (`test_the_urgency_estimate_matches_his_simulated_return`) : Teamwork 11, 5 m, déjà en route : estimé 3,75 s, simulé 3,6 s (+ 4 %) ; ancien calcul 1,3 s. Contrôles hors test : Teamwork 11 à 15 m + 3 %, Teamwork 55 à 5 m + 6 %, Teamwork 99 à 5 m + 3 %. Départ arrêté : − 12 à − 46 % (accélération ignorée, comme avant). **Tenu.**
- **(b) Figés des DC** (`mesures/L105-figes-dc.log`, définition du `L119d`) : 3,81 -> 3,68 par match (− 0,13 ± 0,54, − 3 %) ; tous postes 14,11 -> 14,63 (+ 0,52 ± 1,08, dans le bruit). **Non amplifiés : tenu.**
- **Buts** (critère déclaré seul, `mesures/L105-comparaison.log`) : + 0,11 ± 0,67 par match, dans le bruit. **Tenu.**
- **Prise de rôle défensif** : 0,7 s (quartiles 0,6 / 0,8) avant et après. **Tenu.**
- **Mesure de la bascule** (sonde du bloc, nouvelle) : revenants (premier rôle défensif replacement ou repli, 5,5 par perte) : dispersion de la prise de rôle 0,2 s (quartiles 0,1 / 0,4) ; revenants loin de leur cible (au-delà de leur tolérance) : premier pas à 1,3 s, dispersion du premier pas 0,9 s (0,6 / 1,2), avant comme après. Ancienne mesure (tous joueurs à plus de 5 m de leur place) : 3,2 -> 3,1 s. **La bascule des joueurs qui doivent revenir est homogène (0,9 s)** ; les 3 s venaient des marqueurs, presseurs, couvreurs et de l'erreur de Positioning.
- **Écarts significatifs après contrôle des fausses découvertes** (5 sur 3 591) : épisodes de face-à-face du gardien 56,5 -> 61,5 par match (+ 9 % ; entrées dans l'état, tirs en face-à-face + 0,19 ± 1, buts inchangés) ; hauteur du bloc sans ballon après la 90e − 1,5 m (hauteur sur le match − 0,16 ± 0,21, dans le bruit) ; rôle « repli » après une attaque de la surface − 1,1 point ; deux sous-groupes de 11 matchs (passes longues du gardien libre, contrôles ratés Stamina 0-40). Non expliqués à ce stade ; signalés à la porte A.
- **Tests** : `test_his_return_time_follows_the_pace_he_really_runs`, `test_the_urgency_estimate_matches_his_simulated_return` (`test_v2engine_bloc.py`) ; sonde du bloc (`test_sondes_bloc_relances.py`). Suite complète PC : 4 418 passés, 5 ignorés (NLG).

**11/12/2026, clôture (passage 1)** : expert `APPROVED_WITH_RESERVATIONS` (rapport `mesures/L105-expert-1.md`), QC `VALIDÉ` ; décision de clôture VALIDÉ avec réserves acceptées.
- A1 [réserve] : cinq écarts significatifs après contrôle des fausses découvertes non expliqués (face-à-face du gardien + 9 %, repli après une attaque de la surface − 1,1 point, hauteur du bloc après la 90e − 1,5 m, deux sous-groupes de 11 matchs) ; à relire à la porte A.
- A2 [réserve] : grille non remise à jour après le recadrage ; corrigée avant la clôture.
- A3 [facultatif] : déterminisme joint (deux exécutions, mêmes empreintes) ; part des replacements urgents à ajouter à la sonde avant la porte A.
- QC, remarques non bloquantes : mêmes cinq écarts ; test de scène en départ lancé (départ arrêté − 12 à − 46 %) ; case « perte au milieu » décochée, dite remplacée.
- **Réserves acceptées par le propriétaire** (11/12/2026), avec ses mots : « J'accepte A1 et A2, avec trois précisions à écrire dans le ticket. » A1 : « accepté comme réserve porte A, pas comme « dans le bruit » » ; conditions : « Lister les cinq nommément dans le contrat de porte A, avec seuil et sens attendu. Pas « écarts à relire » en bloc » (fait : `L121`, paragraphe « Écarts du `L105` ») ; « Gardien +9 % face-à-face : c'est le plus suspect — un changement de décision de repli ne devrait pas toucher le gardien. À traiter en priorité à la porte A, et si confirmé → diagnostic ciblé, pas patch. » A2 : « grille corrigée : accepté. La case « perte au milieu » décochée avec mention « remplacé par contrat du 11/12 » est propre. » Remarque du QC : « à consigner comme limite connue, pas à corriger maintenant […] A1 corrige la vitesse, pas l'accélération » (fait : « Limite connue » ci-dessus). Rappel : « L105 = A1 + mesure, pas de fusion avant porte A » ; leçon « réserve sans ticket ouvert » inscrite (`docs/agents/revision-feuille-de-route.md`, section 9).
- Temps réel : environ 3 h 05 (analyse et diagnostic 50, code et tests 35, outillage 30, lecture et rapport 25, clôture 45) contre 3 h estimées (+ 3 %) ; temps machine à part environ 1 h 40 (décomposition 20 min, quatre séries de 100 matchs 70 min, suite 4 min).
