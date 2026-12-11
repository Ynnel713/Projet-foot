Ticket : v2-realisme/L105
Empreinte : 8c62c01bb0f862ba20a290645eeac99b12fe131c6c1d6083e9a4955b8d2e5e9d
Verdict : APPROVED_WITH_RESERVATIONS
Résumé : La décision d'urgence au replacement calcule désormais le temps de retour à l'allure réellement courue (loi du L119). Le calcul est exact et le critère d'arrêt (a)+(b) est tenu, mais une hausse significative des face-à-face du gardien (+9 %) reste inexpliquée et la grille du ticket n'a pas été remise à jour après le recadrage.

## Identification
- **Ce que j'ai examiné.** Le ticket en entier (recadrage du 11/12, contrat, critère d'arrêt, résultats), le diff L105-diff.patch, et le code autour des changements :
  - C:\simulafoot\v2engine\bloc.py:361-375 (`return_time_s`) ;
  - C:\simulafoot\v2engine\defense.py:293-375 (`replacement_intensity`, `ThreatRead`, `retreat_urgent`) ;
  - C:\simulafoot\v2engine\cerveau.py:549-585 (repli et replacement) ;
  - C:\simulafoot\scripts\sonde_bloc.py (relevé des revenants, analyse).
- **Tests.** `test_his_return_time_follows_the_pace_he_really_runs` et `test_the_urgency_estimate_matches_his_simulated_return` (tests/test_v2engine_bloc.py), plus l'assertion ajoutée dans tests/test_sondes_bloc_relances.py. La suite complète passe sur le PC : 4 418 passés, 5 ignorés (NLG).
- **Mesures** (C:\simulafoot\.scratch\v2-realisme\mesures\) : L105-comparaison.log, L105-figes-dc.log, L105-apres-bloc-100.log.

## Analyse du réalisme
- **Ce qui s'améliore.** Le défaut A1 du L119 est corrigé. Avant, un joueur Teamwork 11 à 5 m de sa place se croyait arrivé en 1,3 s alors qu'il met environ 3,6 s, parce que son allure décroît avec l'écart. Il juge maintenant l'urgence avec la vitesse qu'il court vraiment. C'est un vrai gain de cohérence entre la décision et le contrôle moteur.
- **Aucun nouvel attribut n'est lu.** Teamwork intervient par la tolérance, qui règle déjà la loi de retour : le joueur se connaît lui-même, ce n'est pas un second effet de l'attribut. Work Rate garde ses deux lectures du L108b (allure calme, marge d'urgence), inchangées.
- **Le repli n'est pas touché.** Il appelle `retreat_urgent` sans `proportional` (cerveau.py:564) : c'est conforme au contrat, puisque son allure n'est pas pondérée par l'écart.
- **Effet attendu, non mesuré directement.** Près de sa place, l'estimation s'allonge (par exemple 3 m donne 2,6 s au lieu de 0,8 s). Plus de joueurs en replacement passent donc « urgents », et le verrou `sprinting` (defense.py:355-358) les garde au sprint jusqu'à 1 m de leur place ou jusqu'à ce qu'ils soient revenus derrière le ballon. L'allure urgente reste multipliée par `return_share` (cerveau.py:583) : près de la place, le sprint est donc atténué. Résultat : pas de course à fond pour un écart de 2 m, et la distance au-dessus de 19,8 km/h est inchangée à tous les postes (comparaison, lignes 601-611, tout dans le bruit).
- **Tactique.** La prise de rôle défensif reste à 0,7 s (quartiles 0,6 / 0,8). Les revenants (replacement, repli) prennent leur rôle avec une dispersion de 0,2 s ; ceux qui sont loin de leur cible font leur premier pas à 1,3 s, avec une dispersion de 0,9 s. Les délais restent donc dispersés par les attributs, sans synchronisation artificielle (garde-fou A5 respecté). Les dimensions du bloc ne bougent pas, sauf la hauteur sans ballon après la 90e (−1,5 m, significatif ; voir A1).

## Vérifications
- **La formule `return_time_s` est juste** (fait vérifié à la main).
  - Loi exécutée : v = V·min(1, d/T).
  - Au-delà de la tolérance T, le joueur court à pleine allure : t₁ = (d − T)/V.
  - En deçà, ḋ = −(V/T)·d, donc d(t) = d₀·e^(−Vt/T) et t₂ = (T/V)·ln(d₀/ARRIVAL_M).
  - Le code (bloc.py:378-382) fait exactement cette somme. La garde d ≤ ARRIVAL_M renvoie 0 ; `max(T, ARRIVAL_M)` évite un logarithme négatif ; V > 0 est garanti par `_curve`.
  - Le premier test reprend ces formules telles quelles.
- **Scène du critère d'arrêt (a).**
  - Estimé 3,75 s. Si ln 5 = 1,609, alors T/V = 2,33 s, soit V ≈ 3,9 m/s pour T = 9 m. L'ancien calcul donne 5/3,9 = 1,3 s, ce qui concorde avec le ticket.
  - Simulé 3,6 s, soit +4 % : sous les 10 % exigés.
  - Le test reproduit fidèlement le pilotage de cerveau.py:583 (intensité calme × `return_share`, recalculée à chaque pas de 0,1 s).
  - Limite : dans le moteur, la décision n'est peut-être pas réévaluée à chaque pas. Dans ce cas l'allure retenue serait légèrement plus forte et l'estimation un peu pessimiste, ce qui est sans gravité. Les écarts au départ arrêté (−12 à −46 %, accélération ignorée) étaient déjà là avant ; le contrat les accepte.
- **Critère d'arrêt (b).**
  - Figés des DC : 3,81 → 3,68 par match (−0,13 ± 0,54). Tous postes : +0,52 ± 1,08. Non amplifiés.
  - Buts, critère déclaré : +0,11 ± 0,67, dans le bruit.
  - Prise de rôle : 0,7 s avant comme après.
  - Les trois tiennent. Les chiffres concordent entre le ticket et les journaux de mesure (figés 14,6 dans L105-apres-bloc-100.log:148).
- **Déterminisme.**
  - La nouvelle fonction est pure. Le tirage `DEFENSE.gauss` dépend seulement de l'existence d'une lecture de la menace, pas de `proportional` : la consommation du générateur n'est donc pas changée directement.
  - En revanche, le dossier ne contient pas de preuve « deux exécutions, mêmes empreintes » (voir A3).
- **Sonde.**
  - `_quantiles` protège les petits échantillons (moins de 4 valeurs) ; `full` est bien défini avant usage (sonde_bloc.py:306).
  - La cible lue est `Intention.target`, erreur de Positioning comprise, comme le contrat le demande.
  - Le test d'invariance du moteur sous la sonde est conservé.

## Anomalies
**A1 [RÉSERVE] — Écarts significatifs après contrôle des fausses découvertes, non expliqués.**
- Preuve (L105-comparaison.log) :
  - face-à-face du gardien +5,05 ± 2,4 par match, soit +9 % (ligne 1155) ;
  - rôle qui suit une attaque de la surface : repli −1,1 point (ligne 89) ;
  - hauteur du bloc sans ballon après la 90e : −1,46 ± 0,72 m (ligne 1944).
- Conséquence : la correction change la décision de tous les joueurs qui se replacent, et un indicateur défensif bouge dans le mauvais sens sans mécanisme identifié.
- Pourquoi ce n'est pas bloquant : les tirs en face-à-face (+0,19 ± 1) et les buts restent dans le bruit, aucun critère du contrat n'est violé, et le ticket est classé systémique. Il ne fusionne donc pas avant la porte A, qui relira ces chiffres.
- Condition : lire ces trois écarts à la porte A, sur les graines 100 à 199. S'ils persistent, faire un diagnostic ciblé de la part de replacements passés « urgents » avant/après. Une hypothèse est à vérifier : sprint verrouillé jusqu'à ARRIVAL_M, qui pourrait retarder le passage au marquage ou à la couverture.

**A2 [RÉSERVE] — Grille du ticket non remise à jour après le recadrage.**
- Preuve : ticket, lignes 52-59. Toutes les cases restent `[ ]`. Plusieurs critères sont rendus caducs par le contrat du 11/12 (scène « perte au milieu », « dispersion du délai de bascule en baisse », « constantes figées »), mais aucune mention ne le dit.
- Conséquence : la clôture se lit mal. Un QC pourrait croire des critères non tenus alors qu'ils sont devenus sans objet.
- Correctif recommandé : cocher les critères tenus et marquer les autres « remplacé par le contrat du 11/12/2026 ». La correction est purement documentaire.

**A3 [FACULTATIF] — Déterminisme et taux d'urgence non documentés.**
- La preuve de déterminisme (deux exécutions sur le PC, mêmes empreintes) n'est pas citée. Le risque est quasi nul, la fonction étant pure.
- La part de décisions « urgentes » au replacement, avant/après, n'est pas mesurée. C'est pourtant l'effet direct du changement ; la distance à haute vitesse ne sert ici que de mesure indirecte.
- Recommandation : joindre les deux empreintes à la clôture, et ajouter ce taux à la sonde avant la porte A.

## Recommandation finale
Validation avec réserves. Le correctif est local dans son code, exact sur le plan mathématique, sans constante nouvelle, et il tient les trois volets du critère d'arrêt. La prémisse fausse du ticket est actée honnêtement, et la nouvelle mesure de la bascule est pertinente pour la porte A.

À faire avant validation :
- le propriétaire accepte les réserves A1 et A2 ;
- la grille du ticket est corrigée (A2).

Rappel : changement systémique, donc pas de fusion avant la porte A verte.

Points à surveiller à la porte A : face-à-face du gardien, repli après une attaque de la surface, hauteur du bloc en fin de match, et part de replacements urgents.
