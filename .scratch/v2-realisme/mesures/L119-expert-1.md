Ticket : v2-realisme/L119
Empreinte : 11e06c153480ea95cb80af3eba5a0a60fcec26646955484b6bf55559e41c72ac
Verdict : APPROVED_WITH_RESERVATIONS
Résumé : La loi de retour continue (allure × min(1, écart / tolérance de Teamwork)) est implémentée comme le modèle validé : point tenu retiré, les critères chiffrés sont tenus et les profils gardent leur sens ; deux couplages hors du modèle écrit (urgence L108b, fermeture de ligne de passe 04b) restent à traiter ou à faire accepter.

## Identification
- Périmètre : `v2engine/bloc.py` (retrait de `_hold`, `holds`, `returning`, `HOLD_MEMORY_S` ; nouvelles fonctions `return_share` et `holds_place` ; `replacement` rend toujours un point) ; `v2engine/cerveau.py` (branches GARDE, TENIR, REPLACEMENT : cible = place, intensité × `return_share`, étiquette « tenir / se replacer » selon `holds_place`) ; adaptation de la sonde `scripts/sonde_trace_sans_ballon.py` (getattr) ; 3 fichiers de tests.
- Appelants vérifiés : `bloc.replacement` n'est appelé qu'en `cerveau.py:507, 521, 574` (grep sur v2engine, scripts, api, tests) ; il ne reste aucune référence à `holds`, `returning` ou `HOLD_MEMORY_S` dans le moteur. Chaîne d'exécution relue : `match.py:2061-2063` → `movement.step` (`movement.py:338-389`) : vitesse max × intensité, loi d'arrivée, montée exponentielle, freinage borné.
- Preuves lues : `L119-tests.txt` (4 411 passés, 5 ignorés, PC, en parallèle) ; `L119-comparaison-suivi.log` ; extraits de `L119-comparaison.log` et de `L119-apres-100.log` ; `L119-apres-sonde-100.log` ; `L119-profils-ecarts.log` ; `L119-determinisme-1.log` et `-2.log`.

## Analyse du réalisme
- **Améliorations.** Le cycle « immobile → retour à pleine allure → immobile » disparaît. Le joueur règle maintenant son allure sur son écart, comme un joueur réel qui marche ou trottine pour corriger sa position au lieu de rester planté puis de relancer. La discipline reste lisible :
  - le retard d'équilibre derrière une place qui glisse vaut d ≈ v_place × T / (V × I) ;
  - à 2 m/s de glissement et V × I ≈ 4 m/s, ce retard est d'environ 1 m à Teamwork 99 (T = 2 m) et d'environ 4,5 m à Teamwork 11 (T = 9 m), conforme au modèle.
  - La ligne réelle change moins souvent de sens (− 34 par match sur 948, significatif), les va-et-vient latéraux baissent (4,72 → 4,40 par minute) et les « tenir → se replacer » aussi (3,93 → 2,15). Le risque principal du modèle (rechute du `L98c` v2) n'apparaît pas.
- **Stabilité numérique.** En dessous de T, la loi est un correcteur proportionnel de gain k = V × I / T.
  - Pire cas : sprint, I = 1, V ≈ 9,5 m/s, T = 2 m, donc k ≈ 4,75 s⁻¹ et k × dt ≈ 0,48 pour un pas de 0,1 s. C'est sous 1, donc sans dépassement en pas discret.
  - La loi d'arrivée de `step` borne en plus la vitesse par √(2·a·d). Pas d'oscillation attendue, ce que confirme la baisse des changements de sens.
  - Le résultat dépend peu de `dt`, puisque la part est recalculée sur la position à chaque décision.
- **Effets secondaires mesurés** (contre `L117-apres-100`, 100 matchs, PC) :
  - km par joueur − 0,24 sur 12,93 (− 1,8 %, cohérent avec la fin des relances à pleine allure) ;
  - chevauchements corrigés + 203 sur 7 486 par match (+ 2,7 %, significatif) ;
  - compacité avec ballon un peu plus serrée (surface − 9 m², longueur − 0,24 m) ;
  - engagement près du ballon + 0,04 à 0,07 joueur ;
  - critères déclarés dans le bruit (hors-jeu, buts en transition − 0,24, compacité − 0,08 m), sauf la part au-dessus de 19,8 km/h : + 0,0014, significative, mais dans la bande de charge par poste.
- **Cohérence tactique.** En bloc installé, le joueur peu discipliné ne reste plus figé à 8 m de sa place : il dérive lentement vers elle. C'est plus crédible que l'ancien seuil. Le profil Teamwork garde son sens et s'élargit sur plusieurs lignes (km + 0,07 → + 1,2 ; temps de pressing − 20,5 → − 31,9 s). Le profil Work Rate est pratiquement inchangé. Le critère d'arrêt « écart 99 / 11 réduit de plus de moitié » n'est pas atteint.

## Vérifications
- **Fait observé, sonde** (`L119-apres-sonde-100.log:424-425, 243, 290`) :
  - défense/replacement : 5,98 arrêts par minute (cible au plus 6,0) ;
  - possession/tenir sa place : 5,03 (cible au plus 7,6) ;
  - « tenir → se replacer » : 2,15 ;
  - « arrivé à sa cible » : 1,92.

  Les chiffres correspondent au ticket. Définition de l'arrêt lue à `sonde_trace_sans_ballon.py:87` : sous 0,5 m/s, puis départ au-dessus de 1 m/s. Avec la loi proportionnelle, un joueur à Teamwork 11 au trot (V × I ≈ 3,6 m/s) passe sous 0,5 m/s quand d < 1,25 m. La baisse des arrêts traduit donc bien moins de relances, et non un artifice de seuil.
- **Fait observé, déterminisme** : mêmes empreintes sur les deux exécutions (`ef50a8b0` … `bc61c363`, 5 matchs, PC).
- **Fait observé, tests** : 4 411 passés, 0 échec, 5 ignorés (NLG). Ce compte est au-dessus de celui que cite `CLAUDE.md`, ce qui est cohérent avec les tickets livrés depuis. Les tests réécrits vérifient bien la nouvelle loi : part 0 / 0,5 / 1 aux écarts 0, T/2, T ; part croissante ; retard à Teamwork 99 inférieur à celui à Teamwork 11 ; aucune mémoire entre deux appels.
- **Calcul indépendant** : retard d'équilibre et gain posés ci-dessus. Le test `test_he_follows_his_sliding_place_without_holding_a_point` (3 m/s, V × I = 4 m/s) attend un retard d'environ 1,5 m à Teamwork 99 et d'environ 6,75 m à Teamwork 11 en régime établi. Ses bornes (< 2,5 m et ≤ 10 m) sont compatibles.
- **Limite** : la défense/replacement à 5,98 pour un plafond de 6,0 tient sur une seule série de 100 matchs, sans dispersion rapportée pour ce taux. Le critère est atteint, mais à la limite.

## Anomalies
- **A1 [RÉSERVE]** — L'urgence (`L108b`) décide avec une allure qui n'est plus celle qu'elle exécute.
  - Preuve : `defense.py:368` calcule `back_s` avec `calm_intensity` non pondérée (appel `cerveau.py:579`), alors que l'allure exécutée est multipliée par `return_share` (`cerveau.py:583`). Le verrou de sprint (`defense.py:352-354`) reste actif jusqu'à `ARRIVAL_M` (1 m), alors que la loi proportionnelle ralentit le joueur dès d < T.
  - Exemple : à Teamwork 11, 5 m de sa place, « en urgence », il court à environ 0,55 × sprint. Le joueur juge qu'il arrivera plus tôt qu'en réalité, et un sprint décidé n'est pas tenu dans les 9 derniers mètres.
  - Pourquoi ce n'est pas bloquant : par rapport à la base, ce n'est pas une régression. L'ancien code ne lançait ni retour ni urgence sous la tolérance. Le modèle validé applique explicitement la même loi à toutes les allures de retour, et les buts dans les 15 s d'une perte et en transition sont en baisse, non significative.
  - Correctif recommandé : dans `L105`, qui réécrit le moment du départ, calculer `back_s` avec l'allure réellement exécutée (intégrale de d / (V·I·min(1, d/T)), soit T/(V·I)·(1 + ln(d/T)) pour d > T, ou une approximation). Alternative : ne pas pondérer l'allure quand `urgent` est vrai. La première option garde une seule loi ; la seconde est plus simple mais réintroduit un saut d'allure.
  - Test : scène de menace, Teamwork 11, joueur à 5 m de sa place : la décision d'urgence et le temps d'arrivée simulé concordent à 10 % près.
- **A2 [RÉSERVE]** — La fermeture d'une ligne de passe lue (`04b`, effet de Positioning) prend maintenant une allure modulée par Teamwork, ce qui n'est ni dans le modèle écrit ni dans la carte des attributs.
  - Preuve : `bloc.py:822-823` rend `lane`, et `cerveau.py:583` le multiplie par `return_share`. Avant, il y allait à pleine allure de replacement jusqu'à 1 m (« sans attendre l'écart toléré », ancien docstring de `bloc.py:93`). Le modèle du ticket (section « Loi de retour ») et la ligne Teamwork de `CARTE_ATTRIBUTS_V2.md:33` ne parlent que de la place.
  - Conséquence : un indiscipliné ferme plus lentement une ligne lue (point à 5 m au plus de sa place : environ 0,55 × allure à Teamwork 11). C'est un second effet de Teamwork sur un mécanisme de Positioning (règle R1). L'effet agrégé n'est pas défavorable (solutions de passe ouvertes − 0,03, significatif ; solutions laissées au porteur adverse dans le sens attendu au profil Teamwork).
  - Correctif : soit le propriétaire accepte le couplage et la ligne Teamwork (ou Positioning) de la carte le mentionne ; soit, dans la branche `lane`, ne pas pondérer l'intensité, ce qui demande à `cerveau` de savoir que le point rendu est une ligne. Coût faible dans les deux cas.
  - Test : scène `test_a_read_lane_is_closed_without_ball_only` étendue : à Teamwork 11 et 99, allure vers la ligne conforme au choix retenu.
- **A3 [FACULTATIF]** — `sonde_trace_sans_ballon.py:483, 607, 698` : `getattr(self.bloc, "holds", {})` garde une colonne « point tenu » toujours vide. On peut la retirer ou la documenter comme vestige de comparaison avec la base.
- **A4 [FACULTATIF]** — Chevauchements corrigés + 2,7 % (significatif) : les joueurs qui progressent lentement vers leur place se recouvrent un peu plus. Effet modéré, à surveiller à la porte A.

## Recommandation finale
Approuvé avec réserves. Le changement fait ce que dit le modèle validé : le code et les tests sont cohérents, et chaque critère d'acceptation est tenu avec ses preuves (sonde, banc contre une base au même moteur, profils, déterminisme, suite complète).

Obligatoire avant validation :
- le propriétaire accepte A1 (à reporter explicitement dans le périmètre du `L105`) ;
- le propriétaire accepte A2 : couplage accepté et documenté dans la carte, ou correction locale.

Classification **systémique** : pas de fusion dans `main` avant la porte A verte (`L121`).

Points à surveiller à la porte A :
- défense/replacement à 5,98 pour un plafond de 6,0 (marge nulle : à rejouer sur les graines 100 à 199 si la porte le signale) ;
- part au-dessus de 19,8 et 25 km/h en légère hausse ;
- chevauchements.

Fichiers clés :
- C:\simulafoot\v2engine\bloc.py
- C:\simulafoot\v2engine\cerveau.py
- C:\simulafoot\v2engine\defense.py (lignes 338-370)
- C:\simulafoot\.scratch\v2-realisme\mesures\L119-apres-sonde-100.log
- C:\simulafoot\.scratch\v2-realisme\mesures\L119-comparaison.log
