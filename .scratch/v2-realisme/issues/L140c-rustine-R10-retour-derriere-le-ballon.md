# L140c: Rustine R10 `RETURN_BEHIND_M` (repasser 3 m derrière le ballon, 10m3) : diagnostic, puis retrait ou réécriture

**Status:** livré (15/12/2026), validé expert + QC

**Origine :** `L140`, découpé au lancement sur décision du propriétaire du 14/12/2026 (« GO, découpe et lance le L140a »). R10 de l'audit du `L115` : `v2engine/bloc.py`, `RETURN_BEHIND_M` = 3 m, lu par `cerveau.py` via `Bloc.returns_behind` : après une perte dans son camp, un joueur de champ devant le ballon, hors l'attaquant de pointe, vise sa place ramenée au moins 3 m derrière le ballon (`10m3`) ; le `L105` ne l'a pas réabsorbée.

**Classification :** systémique. **Critère d'arrêt :** si le retrait dégrade la porte A hors de sa bande avec écart significatif, ou déplace le défaut ailleurs (leçon `L111`), arrêt et retour au propriétaire.

**What to build :** diagnostic sans code (la cause existe-t-elle encore, et où) ; proposition au propriétaire (retrait, réécriture à la cause, ou maintien motivé) ; correctif choisi, série avant/après (100 matchs, PC) et gardes de la porte A.

**Blocked by :** `L140b`. **Bloque :** `L141`.

## Estimation

| Poste | Durée |
|---|---|
| Diagnostic | 40 min |
| Correctif et tests | 40 min |
| Rapport | 20 min |
| Clôture | 1 h 20 |
| **Total** | **3 h** |

Confiance : faible. Temps machine à part : une paire de séries de 100 matchs (environ 20 min, PC), porte A, suite complète.

## Acceptance criteria

- [ ] Diagnostic : cause d'origine présente ou non, couche de la cause, poids en match
- [ ] Proposition au propriétaire, décision datée citée
- [ ] Correctif choisi, série avant/après, porte A dans sa bande, aucun report du défaut ; témoins de la règle 4 lus
- [ ] Déterminisme à graine fixée ; suite complète passée

## Comments
- 14/12/2026, création par découpage du `L140`.
- 14/12/2026, lancement sur décision du propriétaire (« GO, lance le L140c »). Branche `claude/v2-realisme-L140c`, créée depuis `main` à `9353cc5` ; les `L140a` (`257f7c9`) et `L140b` (`02f96d3`), livrés sur leurs branches, ne sont pas dans cette base (ils touchent `decision.py` et `defense.py`, pas le repli). Règle applicable : « Aucune rustine » (décision du propriétaire du 14/12/2026), critère d'arrêt lu comme aux `L140a` et `L140b` : le retour du défaut d'origine n'arrête pas le ticket ; une incohérence nouvelle l'arrête.

### Diagnostic : lecture du code (14/12/2026, base `9353cc5`)

**R10 (`bloc.RETURN_BEHIND_M` = 3 m, `Bloc.returns_behind`, `cerveau.py`, rôles `REPLACEMENT` en transition défensive).** Après une perte dans son camp (`own_half_losses`, fenêtre `TRANSITION_WINDOW_S`), un joueur de champ devant le ballon, hors gardien et attaquant de pointe (`09f`), vise sa place dans le bloc ramenée au moins 3 m derrière le ballon (« repasser derrière le ballon ») ; revenu derrière, il ne remonte pas au-delà de ces 3 m tant que la fenêtre dure (réserve A1 du `10m3`). Origine (`10m3`, 04/12/2026) : l'excès de buts après les pertes dans son tiers (`57e` : 3,16 joueurs de champ derrière le ballon à la perte, 1,60 au tir) ; le levier retenu était le nombre de joueurs qui repassent derrière le ballon.

**Cause, à confirmer :** le joueur qui vient de perdre le ballon ne juge pas lui-même le danger de rester devant (lecture de la menace, bascule défensive) ; R10 lui impose une distance fixe sans attribut, seulement après une perte dans son camp, réglée contre un volume (buts et tirs de contre) : rustine au sens de `CLAUDE.md`, et écart à la règle d'or (cible de volume avant `L80`). Couche de la cause : la décision du repli (`cerveau.decide`, `defense.retreat_urgent`, bascule d'état du `L105`), pas la place du bloc.

### Mesure : critères déclarés avant la série (14/12/2026)

Sonde hors dépôt `.scratch/v2-realisme/mesures/L140c-sans-r10.py` (`Bloc.returns_behind` rend toujours False) : `scripts.sonde_transitions` (avant et sans R10) et `scripts.bench_series` (sans R10), 100 matchs, graines 0 à 99, PC. Références : sonde des transitions sur le moteur de `main` (`L140c-base-transitions-100`, même machine), banc `mesures/L133-apres-100.json` (moteur de `main` = moteur du `L133`).

| Critère | Lecture |
|---|---|
| N1 : joueurs de champ derrière le ballon à + 5 s, récupérations dans le jeu dans le camp de l'équipe qui perd (relevé par récupération de la sonde, à 52,5 m ou moins du but de l'équipe qui perd) | baisse d'au moins 0,1 joueur : R10 porte encore un effet ; moins de 0,05 : R10 sans effet mesurable |
| N2 : tirs et buts dans les 15 s d'une récupération dans le camp de l'équipe qui perd ; tirs de contre par match (récupération dans son camp) | témoins du défaut d'origine (volume, jamais une cible), lus sans seuil |
| N3 : buts en transition, buts de l'adversaire dans les 15 s d'une perte dans son tiers défensif et médian | témoins, lus sans seuil |
| N4 : distance au-dessus de 19,8 km/h par poste, km par poste ; hors-jeu par match | témoins de non-dégradation, lus sans seuil au diagnostic |
| Témoins de la règle 4 (buts par match, tirs par équipe, tirs en face-à-face) | lus, sans seuil (critères déclarés du banc : buts par match ; tirs de contre par match (récupération dans son camp) ; hors-jeu par match) |

### Diagnostic : mesure (14/12/2026, 100 matchs, graines 0 à 99, PC)

Relevés : `mesures/L140c-base-transitions-100.log` (sonde des transitions, moteur de `main`, 19 processus), `mesures/L140c-sans-r10-transitions-100.log` (R10 neutralisée, 17 processus : séries interrompues deux fois par la fin de session, relancées avec deux processus de moins à la demande du propriétaire ; le nombre de processus ne change pas les résultats), `mesures/L140c-diag-transitions-comparaison.log`, `mesures/L140c-diag-n1.log` (N1 et N2 selon le lieu de la perte, appariés par match), `mesures/L140c-sans-r10-100.log` (banc), `mesures/L140c-diag-comparaison.log` (`bench_series --comparer L133-apres-100.json L140c-sans-r10-100.json --criteres "buts par match ; tirs de contre par match (récupération dans son camp) ; hors-jeu par match"`).

| Critère | Avec R10 | Sans R10 | Lecture |
|---|---|---|---|
| N1 : joueurs de champ derrière le ballon à + 5 s, perte dans son camp (récupération dans le jeu) | 5,46 | 4,63 | **− 0,84 ± 0,10** : R10 porte un effet fort (seuil 0,1) |
| Derrière le ballon à + 10 s, perte dans son camp | 5,68 | 4,98 | − 0,71 ± 0,12 |
| Derrière le ballon à la récupération, perte dans son camp | 4,11 | 4,06 | − 0,06 ± 0,08 (même départ) |
| Perte dans le camp adverse (R10 inactive) : derrière à + 5 s | 6,05 | 6,01 | − 0,04 ± 0,05 (témoin : rien ne bouge) |
| N2 : tirs dans les 15 s d'une perte dans son camp, par match | 7,80 | 8,86 | + 1,06 ± 0,73 (significatif, + 14 %) |
| N2 : buts dans les 15 s d'une perte dans son camp, par match | 1,51 | 1,59 | + 0,08 ± 0,34 (bruit) |
| N3 : buts en transition (banc) ; buts dans les 15 s d'une perte dans son tiers défensif / médian | — | — | + 0,14 ± 0,37 ; + 0,06 ± 0,29 ; + 0,06 ± 0,21 (bruit) |
| N4 : distance au-dessus de 19,8 km/h par joueur | AD 1 832, AG 1 852, MOC 1 504, MC 964 m | — | **AD − 174 ± 42 (− 9,5 %), AG − 135 ± 38 (− 7,3 %), MOC − 126 ± 40 (− 8,4 %), MC − 64 ± 23 (− 6,7 %), LB − 41 ± 19** (significatifs) |
| N4 : sprints par joueur et par match | 19,7 (AD 38,5, AG 39,2) | — | − 1,4 ± 0,4 (AD − 4,6, AG − 4,1, MOC − 2,4, MC − 1,8 ; significatifs) |
| N4 : hors-jeu par match (critère déclaré) | — | — | + 0,47 ± 0,63 (bruit) |
| Règle 4 : buts par match (critère déclaré) ; tirs par équipe ; tirs en face-à-face | — | — | + 0,11 ± 0,72 ; − 0,02 ± 0,74 ; + 0,17 ± 1,0 : bruit |
| Tirs de contre par match (récupération dans son camp, critère déclaré ; dans le camp adverse) | — | — | + 0,14 ± 0,48 ; + 1,28 ± 0,82 (significatif brut seulement) |

Après contrôle des fausses découvertes, **103 indicateurs** du banc bougent. Ils forment un seul ensemble : moins de course rapide et de sprints (ailiers, milieux offensifs, milieux), repli plus lent (vitesse des joueurs devant le ballon à 1,5 s − 0,15 m/s, latence + 0,04 s), bloc plus étiré sans ballon (surface + 9,9 m², distance défense-milieu + 0,14 m, moins de joueurs près du ballon, places sans ballon plus hautes pour AD et MOC), garde derrière l'adversaire le plus avancé en baisse (− 0,07 joueur). Pressing, couverture, ballons libres, buts : dans le bruit.

**Lecture.** R10 fait encore ce qu'elle faisait au `10m3`, et beaucoup : sans elle, après une perte dans son camp, il y a 0,84 joueur de moins derrière le ballon 5 s plus tard, et l'adversaire tire 14 % plus souvent dans les 15 s (les buts ne bougent pas de façon mesurable). Elle coûte aussi une part de la charge : une partie des sprints des ailiers et des milieux offensifs (− 12 % pour les ailiers droits) est la course imposée pour repasser 3 m derrière le ballon, sans lecture de la menace. Le retrait rend le défaut d'origine (des joueurs devant le ballon qui rejoignent leur place sans repasser derrière) et allège la charge, déjà au-dessus du réel (chantier charge, connu).

### Avis de Fred (14/12/2026, niveau 3 : la question part au propriétaire)

Option A recommandée : retirer R10, défaut d'origine rendu ; nouveau diagnostic en fin de phase 2 (défense), avant le `L54` (règle 2), sans rouvrir `L105` ni `L108b` (livrés, autres sujets) ni le chantier charge (effet, pas cause). Questions du diagnostic : la place visée dans le bloc en transition défensive (`bloc.target`) reste-t-elle devant le ballon quand il est dans son camp, et à quelle fréquence ; ou le joueur doit-il décider lui-même de revenir côté but selon la menace sur sa zone, avec quels attributs sans en ajouter un à l'allure (R1). B rejetée (couche de la cause non établie : place du bloc ou décision ; risque de double comptage avec Work Rate et Anticipation du repli ; `L138b` retouche cette allure). C exclue (rustine, cible de volume avant `L80`). Charge : les sprints imposés par R10 ne sont pas réalistes dans leur déclenchement (tout joueur devant le ballon, sans lecture de la menace) ; leur baisse va vers le réel. Critère d'arrêt proposé pour la série après retrait : lignes de course rapide de la porte A pour AD, AG, MOC, MC (et LB) prédites rouges, acceptables comme dettes si elles vont dans le sens prévu et restent dans l'intervalle du diagnostic ; toute autre ligne rouge (ou alerte confirmée sur les graines 100 à 199), en particulier buts en transition, coulissement, charge des DC, BU, MDC, RB ou une charge qui monte, arrête le ticket ; après une perte dans le camp adverse, joueurs derrière le ballon à + 5 s stables à 0,1 près (défaut déplacé, leçon `L111`). Point signalé : le `L140` prévoit un ticket enfant en phase 0 pour une rustine qui demande plus d'un correctif ; ici c'est un diagnostic de conception, comme `L148` et `L149`. Confiance élevée sur le rejet de C, moyenne sur la prévision des lignes rouges, faible sur la couche de la cause.

### Décision du propriétaire et critère d'arrêt de la série après retrait (14/12/2026, posé avant la série)

Décision : « GO, retire R10 » (14/12/2026), en réponse à la proposition : retrait de R10, diagnostic de la cause en fin de phase 2 (avant le `L54`), lignes rouges de course rapide prévues inscrites comme dettes. L'acceptation de chaque ligne rouge comme dette est demandée au propriétaire après la porte A, ligne par ligne.

Série après retrait : banc, sonde de trace, sonde du suivi de place, sonde du bloc, sonde des transitions, 100 matchs, graines 0 à 99, PC (17 processus) ; porte A contre les références du `L133` et la trace `L130-main-trace-100`.
1. **Lignes prédites** (course au-dessus de 19,8 km/h, ailiers, milieu offensif, milieu ; LB si elle sort de sa bande) : une ligne rouge prédite n'arrête pas le ticket si elle baisse et reste dans l'intervalle du diagnostic (AD − 174 ± 42 m, AG − 135 ± 38, MOC − 126 ± 40, MC − 64 ± 23, LB − 41 ± 19) ; elle est soumise au propriétaire comme dette.
2. **Toute autre ligne rouge**, ou alerte confirmée sur les graines 100 à 199 (notamment ligne 11, buts en transition ; ligne 6, coulissement ; charge des DC, BU, MDC, RB ; toute charge qui monte) : **arrêt et retour au propriétaire**.
3. **Défaut déplacé** (leçon `L111`) : après une perte dans le camp adverse, joueurs derrière le ballon à + 5 s stables à 0,1 joueur près ; sinon arrêt.
4. **Équivalence** : banc après retrait identique, match par match, au banc de la sonde sans R10 (`L140c-sans-r10-100`) ; sinon le retrait n'est pas la neutralisation mesurée : arrêt et diagnostic.
5. Témoins de la règle 4 et tirs dans les 15 s d'une perte dans son camp : lus, jamais une cible. Le retour du défaut d'origine n'arrête pas le ticket.

**Délégation du propriétaire** (14/12/2026, pendant la série après retrait) : « Enchaine les tickets assainissement de manière automatique sans me consulter. Je valide automatiquement tous les avis d'expert donc continue sans me solliciter jusqu'à ce que je te dises stop ». Elle couvre ce ticket et les tickets de la phase 0 encore ouverts (`L138e`, `L145`, `L146`, `L147`, porte `L141`) : réserves de l'expert, recommandations de Fred et lignes de porte à inscrire comme dettes sont acceptées sous cette délégation, citées ici ; la fusion sur `main` reste soumise à un GO.

### Retrait (14 et 15/12/2026)

**Correctif** (`v2engine/bloc.py`, `v2engine/cerveau.py` ; retraits seulement) : constante `RETURN_BEHIND_M`, fonction `loses_in_own_half`, champs `own_half_losses` et `_owner`, méthodes `_track_losses` et `returns_behind` (et l'import de `TRANSITION_WINDOW_S`, devenu inutile) retirés de `bloc.py` ; dans `cerveau.decide`, l'action « repasser derrière le ballon » et le plafond de 3 m derrière le ballon du replacement en transition défensive retirés ; le repli de transition (`v2-collectif/10`, urgence du `L108b`) s'applique au joueur devant le ballon, que la perte soit dans son camp ou non. Tests : `tests/test_v2engine_retour_derriere.py` réécrit (le milieu devant le ballon après une perte dans son camp se replie vers sa place dans le bloc ; pertes dans les deux camps traitées pareil ; aucun joueur ne reçoit l'action retirée ; l'attaquant de pointe reste haut ; pas de piétinement sur le chemin du retour). Registre des couches (« Se replier », section 8 : `REPLI` passe à un site) et carte des attributs (Positioning + Teamwork) à jour ; diagnostic `L150` créé (phase 2, avant le `L54`) ; DEC-042.

**Équivalence et déterminisme** (PC, 15 processus) : banc après retrait (`L140c-apres-100.json`) identique match par match au banc de la sonde sans R10 (**4 017 indicateurs sur 4 017**) ; sonde des transitions après retrait identique à celle de la sonde sans R10 (`L140c-apres-transitions-100.json`). Deux exécutions, mêmes résultats.

**Défaut déplacé** (`mesures/L140c-apres-n1.log`) : après une perte dans le camp adverse, joueurs derrière le ballon à + 5 s 6,05 → 6,01 (− 0,04 ± 0,05) : critère 3 tenu.

**Porte A** (`mesures/L140c-porte-a.log` ; références `L133-apres-100`, `L130-main-trace-100`, `L133-apres-suivi-100`, `L133-apres-bloc-100`, info `L117-apres-100` ; candidats `L140c-apres-100`, `L140c-apres-trace-100`, `L140c-apres-suivi-100`, `L140c-apres-bloc-100`) : **19 vertes, 6 rouges, 0 alerte**.
- Rouges prédites (critère 1), toutes en baisse et dans l'intervalle du diagnostic : ligne 15, course au-dessus de 19,8 km/h, AD − 173,7 ± 42 m (− 10,1 %), AG − 135,1 ± 38 (− 7,3 %), MOC − 126,4 ± 40 (− 8,0 %), MC − 62,9 ± 23 (− 6,5 %, base du `L117`), LB − 41,2 ± 19 (− 5,9 %). Acceptées comme dettes sous la délégation du propriétaire du 14/12/2026 (dette n° 17 de `docs/agents/portes.md`, suivi `L150` et `L124`, relue à la porte 1).
- Rouge non prédite : ligne 15, MDC. « Ligne 15, MDC (course au-dessus de 19,8 km/h) : − 46,8 ± 29 m (− 5,9 %, p = 0,0013) contre la base du `L117`, mais − 32,4 ± 25 (− 4,2 %, dans la bande) contre la référence par défaut. Ligne non listée parmi les prédites, mais l'effet figurait au diagnostic (− 32 ± 25) ; même mécanisme et même sens que les cinq lignes prédites (le MDC devant le ballon ne sprinte plus pour repasser derrière) ; aucune charge en hausse, aucun défaut déplacé. Acceptée comme dette, par exception au critère 2 limitée à cette ligne et à ce ticket : décision de Fred, niveau 3, prise sous la délégation du propriétaire du 14/12/2026 pour la phase 0 (« Enchaine les tickets assainissement de manière automatique sans me consulter […] jusqu'à ce que je te dises stop »). Le propriétaire en est informé au rapport de fin de ticket ; suivi à la porte `L142` et au `L124`. »
- Vertes notables : ligne 6 (coulissement) + 0,2 % ; ligne 11 (buts en transition) + 7,2 % (p = 0,46, non significatif) ; ligne 13 (ballons libres disputés) − 0,7 % ; course rapide DC − 2,6 %, BU − 1,6 %, RB − 3,6 % (dans la bande) ; ligne 2 (allers-retours en défense replacement) − 2,8 %.

**Témoins de la règle 4** (banc contre `L133`) : buts par match + 0,11 ± 0,72 ; tirs par équipe − 0,02 ± 0,74 ; tirs en face-à-face + 0,17 ± 1,0 : dans le bruit. Tirs dans les 15 s d'une perte dans son camp + 1,06 ± 0,73 par match (+ 14 %, effet du défaut d'origine rendu, jamais une cible).

**Suite complète** (PC, 15 processus, 15/12/2026) : **4 467 passés, 5 ignorés** (`mesures/L140c-suite.txt`). Un premier passage a donné un échec passager de `tests/test_narrative_player.py::TestClipDurationHidesTheOutcome::test_final_duration_is_identical_for_every_outcome` (V1, hors du diff ; passe seul et au passage suivant). `tests/test_mesure_centres.py` : deux scènes allongées de 20 à 22 min (le match 0 n'a plus de relevé 1 s après l'entrée à 20 min sans R10 ; 22 min en ont 8), docstrings tenues à jour.

**Revue, passage 1** (15/12/2026) : expert REJECTED, A1 bloquante : acceptation provisoire morte `think.allure@repasser derrière le ballon` dans `tests/test_attribut_99_contre_11.py` (`test_integration_paires_et_acceptations_servent_encore`) ; A2 réserve (ligne MDC, DEC-043 : le propriétaire en est informé au rapport) ; A3 facultatif (restes sans effet dans `scripts/sonde_bascules.py:47` et un commentaire de `scripts/v2_indicators.py:2400`). QC VALIDÉ. **Correction** : acceptation retirée ; le contrôle complet (graines 0 à 31) a montré une seconde acceptation devenue inutilisée sans R10 (Decisions + Teamwork, allure de « se replier ») : retirée aussi (acceptations provisoires strictes, DEC-037 ; se réinscrit sur DEC-035 si le couple revient). Contrôle complet `-m integration` : **2 passés** (18 min 43, `mesures/L140c-integration-99-11.txt`) ; fichier courant 17 passés.

**Revue, passage 2** (15/12/2026) : expert APPROVED_WITH_RESERVATIONS (A1 réserve : ligne 15 MDC acceptée par exception au critère 2, DEC-043, à signaler au propriétaire au rapport ; A2 facultatif : restes sans effet dans deux scripts) ; QC VALIDÉ. Réserve A1 acceptée sous la délégation du propriétaire du 14/12/2026 (« Je valide automatiquement tous les avis d'expert donc continue sans me solliciter jusqu'à ce que je te dises stop ») ; le propriétaire en est informé au rapport de fin de ticket. Décision de clôture : VALIDÉ.

**Durée** : estimée 3 h, réelle environ 3 h 40 (+ 22 %) : deux échecs de test à traiter après le retrait (scènes des centres, deux acceptations provisoires du test « attribut 99 contre 11 ») et un second passage de revue. Temps machine à part : environ 3 h 30 (diagnostic 3 séries, après retrait 5 séries, deux suites, deux contrôles complets).
