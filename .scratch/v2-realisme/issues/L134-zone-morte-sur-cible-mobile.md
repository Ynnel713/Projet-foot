# L134: Zone morte d'arrivée sur une cible mobile (DEC-027, sorti du `L132`) : contrat à écrire

**Status:** livré (13/12/2026), validé expert + QC ; fusion dans `main` après la porte 0 (`L141`) ; contrat validé par le propriétaire le 13/12/2026 (« oui, lance ») ; repris après le `L138a` (fusionné dans `main` `b6f578a`).

**Origine :** `L132` (13/12/2026), décision du propriétaire après l'arrêt de l'option (a) : « Ticket séparé (Recommandé) » (DEC-028). Choix A de DEC-027 (12/12/2026) : « A : suivre la cible (Recommandé) ». **Classification : systémique** (cause dans `movement.step`, code commun à tous les rôles qui passent une `target_velocity` : presseur, marquage, couverture, soutien, « aller au ballon », et aussi le porteur en conduite, `cerveau.py:360` et `:370`, relevé par l'expert à la clôture) ; attend la porte 0 (`L141`, ordre des phases du `L136` ; « porte A » dans la rédaction d'origine).

**What to build :** à moins de `ARRIVAL_DEADZONE_M` (0,1 m, `movement.py:45`) de sa cible, le joueur vise la vitesse de la cible (plafonnée comme hors de la zone) au lieu de zéro. Cible immobile : inchangé. Diff de départ : `mesures/L132-zone-morte.diff` (`movement.py`, test « arrivé sur une cible mobile », correction de la scène du porteur figé dans `test_v2engine_tacle_glisse.py`).

**Blocked by :** — **Bloque :** —

## À poser dans le contrat (avis de Fred, 13/12/2026)

- **Effet attendu** déclaré avant la série : baisse des arrêts à moins de 1 m de la cible des rôles de contact. Les chiffres du `L132` (presseur − 27 à − 29 %, marquage − 19 %, couverture − 23 %, `mesures/L132-comparaison-contact*.log`) viennent d'une série combinée avec l'option (a) : ils ne valent pas effet chiffré sans une série de la zone morte seule (réserve facultative A1 de l'expert à la clôture du `L132`).
- **Gardes** : duels, tacles et fautes (un presseur qui arrive lancé change l'impact) ; porte A, lignes 1 à 15 ; volume dans ± 5 % ; 3b inchangée (neutre par construction : vitesse visée nulle dans les rôles de retour).
- Origine de `ARRIVAL_DEADZONE_M = 0,1` (`v2-collectif/25`, `4d71418`) : dire si c'est un repère ou une tolérance numérique.
- **Témoin des virages lents (DEC-032, propriétaire, 13/12/2026)** : la sonde M1 du `L135` (`mesures/L135-virages-joueur.py`) entre au contrat, déclarée avant la série, avec ses trois définitions (règle du `L135` : fenêtre mobile comparée à la précédente fenêtre mobile, fenêtres lentes ignorées ; fenêtres consécutives à 0,5 m/s ; à 1 m/s). Marquage des causes en mesure seule, au relevé « avant » (10 matchs) : à chaque virage lent, joueur à 1 m ou moins de sa cible, cible qui bouge, zone morte de 0,1 m, évitement d'un coéquipier actif, changement de rôle dans les 0,5 s précédentes, place qui a changé de sens dans les 2 s précédentes (réserve A1 de l'expert du `L135`, acceptée par le propriétaire : lien de 42 % contre environ 18 % au hasard à 1 s). Contrôle à l'écran de 5 virages lents tirés au hasard dans la série « avant » (graine et minute données par la sonde). **Garde** : virages lents (définition déclarée) + 5 % au plus, sinon arrêt et retour au propriétaire ; ces chiffres sont des témoins, jamais une cible du `L134`. Coût : 30 à 45 min de plus.
- Mesure : sonde `mesures/L132-contact.py`, `bench_series --comparer --criteres`, porte A, graines 0 à 99, PC ; alerte rejouée sur 100 à 199.

## Contrat proposé (13/12/2026, à valider par le propriétaire avant tout code)

**Classification :** systémique (cause dans `movement.step`, partagée par tous les rôles qui passent une `target_velocity`). Avec l'ordre des phases (`L136`, « thème » se lit « phase »), la fusion attend la **porte 0** (`L141`).

**Critère d'arrêt :** une garde franchie (ci-dessous), ou l'effet attendu absent (aucune baisse des arrêts du presseur) : arrêt, pas de réglage, retour au propriétaire.

**Origine de `ARRIVAL_DEADZONE_M = 0,1`** : tolérance numérique, pas un repère de football. Elle précède le `v2-collectif/25` (constat C-01 : « vitesse max jusqu'à 0,1 m ») ; ce ticket l'a gardée telle quelle (« On garde la zone morte actuelle de 0,1 m », point 3) et son expert avait signalé le défaut traité ici en réserve facultative A3 (« zone morte et cible mobile, à-coup léger »), restée sans ticket jusqu'au `L132`. La valeur ne change pas.

**Changement :** le diff `mesures/L132-zone-morte.diff`, seul (sans l'option (a)). Aucune constante nouvelle, aucun attribut nouveau lu : la vitesse visée dans la zone reste plafonnée par Pace, fatigue et cap (07b), comme hors de la zone.

**Critère déclaré (testé seul, `--criteres`)** : arrêts à moins de 1 m de leur cible du **presseur** (sonde `L132-contact.py`), en baisse d'au moins 10 % (le `L132`, série combinée, donnait − 27 à − 29 %). Marquage et couverture : rapportés, sens attendu à la baisse, sans seuil.

**Gardes (bandes, graines 0 à 99, PC)** :
- duels, tacles, fautes : ± 5 % ;
- porte A, lignes 1 à 15 : vertes ;
- volumes (distances, sprints) : ± 5 % ;
- 3b (retour) : inchangée ;
- **virages lents** (M1 du `L135`, trois définitions : fenêtre mobile contre la précédente, fenêtres lentes ignorées ; fenêtres consécutives à 0,5 m/s ; à 1 m/s) : + 5 % au plus pour chacune, sinon arrêt et retour au propriétaire.
Alerte : rejouée sur les graines 100 à 199, puis le propriétaire tranche.

**Témoins (jamais une cible)** : buts, tirs, face-à-face du gardien.

**Marquage des causes (mesure seule, relevé « avant », 10 matchs)** : à chaque virage lent, drapeaux non exclusifs : joueur à 1 m ou moins de sa cible ; cible qui bouge ; dans la zone morte de 0,1 m ; évitement d'un coéquipier actif ; changement de rôle dans les 0,5 s précédentes ; place qui a changé de sens dans les 2 s précédentes. Même relevé « après ». Contrôle à l'écran de 5 virages lents tirés au hasard dans la série « avant » (graine et minute données par la sonde). Les chiffres alimentent la relecture de la dette n° 13 à `L141`.

**Tests** : `test_arrived_on_a_moving_target_he_runs_at_its_speed` (cible mobile : à sa vitesse ; immobile : il s'arrête) ; scène du porteur figé corrigée dans `test_v2engine_tacle_glisse.py` ; suite complète au compte attendu ; déterminisme : deux exécutions, mêmes empreintes ; registre des couches (`docs/REGISTRE_COUCHES_V2.md`) mis à jour pour « arrivée sur une cible mobile ».

## Estimation

Contrat 30 min ; code et tests 30 ; sonde de marquage des causes 45 ; lecture des séries et contrôle à l'écran 50 ; documentation, registre, tableau 35 ; clôture complète (code moteur) 80. **Total 4 h 30**, confiance moyenne (hypothèses : diff du `L132` repris tel quel ; sonde M1 réutilisable en y ajoutant les drapeaux). Au-dessus du seuil de 4 h : découpage examiné et écarté, le marquage des causes et la garde des virages forment un seul contrat (DEC-032) et partagent les mêmes séries. Temps machine, hors total : séries avant et après 100 matchs (environ 10 min chacune), sonde de contact et M1 (environ 15 min), porte A (environ 45 min), suite complète (environ 4 min) ; rejeu 100 à 199 si alerte (environ 25 min).

## Comments
- 13/12/2026, **résultats** (PC, graines 0 à 99 ; avant = relevés du moteur `main`, inchangé depuis `df42ca3` (`L133`) : banc `L133-apres-100`, traces `L130-main-trace-100` (sonde corrigée), suivi et bloc `L133-apres-*-100`, contact `L132-avant-contact-100` ; après = `L134-apres-*-100`, `L134-apres-contact-100`) :
  - **Critère déclaré atteint** : presseur, arrêts à moins de 1 m − 28,4 % (107,8 → 77,2 par match, IC95 ± 2,6) ; marquage − 20,3 % ; couverture − 23,7 % (`mesures/L134-comparaison-contact.log`). 3b : + 0,7 %, non significatif.
  - **Porte A** : 25 lignes vertes sur 25, 0 rouge, 0 alerte (`mesures/L134-porte-a.log`).
  - **Gardes du banc** (`mesures/L134-gardes-banc.log`, `L134-comparaison.log`, critères `L134-criteres.txt`) : toutes dans ± 5 % sauf deux lignes hors bande **non significatives** (tacles gagnés + 5,6 %, IC95 ± 8 % ; sprints des MDC − 5,1 %, IC95 ± 6 %).
  - **Virages lents** (sonde `mesures/L134-virages-causes.py`, 10 matchs, empreintes « avant » 10/10 identiques au `L135`) : + 0,4 % / + 1,6 % / + 1,5 % selon les trois définitions, garde tenue (`L134-causes-comparaison.log`). Marquage des causes (« avant », `L134-causes-avant-lecture.log`) : zone morte dans 2,2 % des virages contre 18,8 % du temps (le `L134` ne pouvait presque rien y changer) ; cible qui bouge 80 % (68 % au hasard), place retournée 42 % (25 %), rôle changé 37 % (20 %), près de sa cible 39 % (42 %), évitement 2 % (3 %). Dette n° 13 : 340 virages consécutifs à 0,5 m/s par 90 min (seuil 204) et « cible qui bouge » au-dessus de la moitié : condition de diagnostic du `L141` remplie (à lire contre son repère au hasard de 68 %). Tirage des 5 cas à regarder : `L134-tirage.log` (contrôle à l'écran pas encore fait).
  - **Témoins** : buts 6,44 → 6,19 (− 3,9 %), tirs par équipe 19,59 → 19,30, face-à-face 61,4 → 59,8.
  - **Déterminisme** (PC) : deux passages de la sonde des causes sur les 10 matchs « après », empreintes 10/10 identiques (`mesures/L134-determinisme.log`).
  - **Suite complète** (PC, en parallèle, 4 min 36) : 4 466 passés, 5 ignorés, **1 échec** : `test_attribut_99_contre_11.py::test_aucun_double_comptage_aux_frontieres_de_la_decision` (`L138`).
- 13/12/2026, **diagnostic de l'échec** (script hors dépôt, mêmes fonctions du test, seule la graine de la scène varie) : sur le moteur `main` (avant `L134`), le test échoue déjà aux graines de scène 6, 7 et 8, avec les mêmes familles de paires (Positioning + Teamwork, cible de « se replier » ; Teamwork + Work Rate, allure de « se replier », « repasser derrière le ballon », « tenir sa place » ; cas isolés). Il ne passait que par l'échantillon de la graine 5 (20 instants d'un mini-match). Le `L134` ne lit aucun attribut de plus : il change la trajectoire, donc l'échantillon.
- 13/12/2026, **avis de Fred, niveau 3** : `L134` en pause, non clos, code figé, mesures acquises ; ouvrir en tête de phase 0 un `L138a` (mesure seule, sur `main`) : échantillon fixé par une règle (graines de scène 0 à K − 1, K par saturation), contrôle `main` contre `main` + `L134`, classement de chaque paire (contexte du registre mal filtré par le test / même mécanisme qu'une paire déclarée, à déclarer par le propriétaire / vrai double comptage, à corriger dans un ticket de phase 0 avant le `L141`) ; suspecte en priorité : Teamwork + Work Rate sur une allure de retour (reliquat possible du `L126`, après le `L128`). Rejette : déclarer tout de suite les paires vues, changer la graine du test (rustine), les accepter provisoirement sans diagnostic. Question soumise au propriétaire le 13/12/2026.
- 13/12/2026, **reprise après le `L138a`** (branche `claude/v2-realisme-L134`, remise sur `main` `b6f578a`, code figé réappliqué tel quel depuis `mesures/L134-zone-morte.diff`) : le `L138a` ne touche aucun fichier de `v2engine/`, le moteur d'avant le `L134` est donc celui des relevés « avant » ; les mesures ci-dessus restent valides, aucune série relancée. Ajout au test du `L138` (`tests/test_attribut_99_contre_11.py`, `ACCEPTED_PAIRS`) de l'acceptation provisoire Decisions + Work Rate sur l'allure de « tenir sa place », rattachée au correctif `L138c` (Q3 du `L138a`, propriétaire, 13/12/2026 : « Non pour tenir sa place sans ballon ») : seul couple restant sur `main` + `L134` aux graines de scène 0 à 3 (graine 1), même mécanisme que Anticipation + Work Rate (`defense.retreat_urgent`), prévu au `L138a` ; retirée à la livraison du `L138c`, qui fait disparaître les deux paires.
- 13/12/2026, **lecture des gardes hors bande** : deux lignes dépassent la bande de ± 5 % en estimation, sans être significatives (tacles gagnés + 5,6 %, IC95 ± 8 % ; sprints des MDC − 5,1 %, IC95 ± 6 %) ; lecture en bande selon `CLAUDE.md` (« pas en seuil dur ») : garde tenue, l'intervalle contient 0. Signalé au propriétaire au rapport de fin de ticket.
- 13/12/2026, **suite complète** (PC, en parallèle, 5 min 59) : **4 469 passés, 5 ignorés** (4 468 + `test_arrived_on_a_moving_target_he_runs_at_its_speed`), 0 échec (`mesures/L134-suite.txt`).
- 13/12/2026, **non fait** : contrôle à l'écran des 5 virages tirés (`mesures/L134-tirage.log`) ; il revient au propriétaire et alimente la relecture de la dette n° 13 au `L141` (seuil de diagnostic du `L141` : 3 à-coups visibles sur 5 ; ce n'est pas un résultat).
- 13/12/2026, **fusion** : changement systémique, la branche attend la porte 0 (`L141`) ; pas de fusion dans `main` avant elle.
- 13/12/2026, **revue de clôture, passage 1** : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ ; clôture VALIDÉ (base `b6f578a`, empreinte `17c119d4…`).
  - A1 [réserve] : contrôle à l'écran des 5 virages tirés non fait ; **acceptée par le propriétaire** le 13/12/2026 (« Reporter au L141 (Recommandé) ») : contrôle reporté au `L141`, avant la porte 0, résultat à inscrire au `L141` et à la ligne 13 de `portes.md`.
  - A2 [facultatif] : commentaire de `ARRIVAL_DEADZONE_M` (`movement.py:45`) faux pour une cible qui bouge ; à reprendre au prochain passage sur le fichier (non fait ici pour ne pas rouvrir la revue).
  - A3 [facultatif] : appliquée (porteur en conduite cité dans l'origine, porte 0 au lieu de porte A, seuil du `L141` explicité).
  - À surveiller au `L141` (expert) : tacles gagnés et fautes, hors-jeu, conduite du porteur ; contrôle complet du test « attribut 99 contre 11 » (graines 0 à 31) sur `main` + `L134` ; retrait des deux paires du `L138c` à sa livraison.
