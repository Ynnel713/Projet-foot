Ticket : v2-realisme/L119b
Empreinte : 560686087950ed1faa1905676644d9ae6667df20c13e90da0504bc9f0f87b192
Verdict : APPROVED_WITH_RESERVATIONS
Résumé : Le smoke test est correctement conduit. Le script applique Holm comme il faut, les logs confirment les moyennes et le rouge sur les joueurs figés (+63 %) est solide et bien attribué au L119. Seule réserve : les relevés JSON par match qui ont servi au tableau sont introuvables, si bien que le tableau et les p de l'attribution ne peuvent pas être recalculés.

## Identification
- Revue allégée : ticket de mesure seule. Le diff ne contient que le ticket `C:\simulafoot\.scratch\v2-realisme\issues\L119b-smoke-test-des-p-fixes.md` et le nouveau script `C:\simulafoot\.scratch\v2-realisme\mesures\L119b-appariement.py`. Aucun fichier de `v2engine/`, `scripts/` ou `tests/` n'est touché.
- Pièces lues : `L119b-tableau.log`, `L119b-base-bloc-100.log`, `L119b-apres-bloc-100.log`, `L119b-l118a-bloc-100.log`, `L119b-apres-trace-100.log` (extraits), et dans `scripts/bench_series.py` les fonctions `summary` (l. 50-56), `p_value` (l. 256-261) et la structure du JSON du banc (`matchs`, `par match`, l. 218-220).

## Analyse du réalisme
Aucun changement moteur, donc pas d'effet dynamique à juger. Sur le fond footballistique, le résultat se lit ainsi :
- **Effets voulus du L119 confirmés.** Les arrêts baissent de 30 % (défense, replacement) et de 54 % (possession, tenir sa place). Les sauts de place baissent de 16 %. Coulissement, compacité, course rapide de l'ailier gauche (AG) et du meneur (MOC) restent stables.
- **Effet de bord significatif : +63 % de joueurs figés.** Un joueur figé va à moins de 1 m/s pendant 3 s alors que sa place s'éloigne de plus de 5 m. La hausse touche surtout l'axe défensif (DC tenir sa place 6,70 → 9,82 ; DC replacement 6,22 → 9,09). Un défenseur central qui regarde sa place s'éloigner sans bouger crée un trou dans la ligne et décale le coulissement : c'est un défaut visible à l'écran. Il est juste d'arrêter le L105.
- **Piste pour le L119c (hypothèse, non vérifiée).** La vitesse de retour vaut allure × min(1, écart / tolérance). Si la tolérance donnée par Teamwork est de l'ordre de quelques mètres, un joueur dont la place dérive lentement garde un écart sous la tolérance, donc une vitesse réduite. Il « traîne » sans jamais déclencher un retour franc. Cela colle avec un coulissement inchangé en moyenne et des épisodes figés plus nombreux. C'est au L119c de le confirmer.

## Vérifications
- **Script (fait observé).**
  - L'appariement exige les mêmes matchs dans le même ordre, par assertion (l. 68 et 78).
  - La statistique est la même que celle du comparateur (`summary` et `p_value` de `bench_series`).
  - La procédure de Holm est correcte (l. 81-87) : tri croissant, seuil α/(m − rang), arrêt au premier non-rejet.
  - Le verdict rouge exige à la fois le rejet après Holm et un écart au-delà de 5 % dans le mauvais sens (l. 94-95), conformément à la règle A1 du ticket. Le cas « significatif brut mais pas après Holm » est bien classé en alerte, sans arrêt.
  - Le tirage de Positioning est hors famille, en seuil absolu, comme le prévoit le tableau.
- **Écarts au texte initial, couverts par le recalage approuvé par le propriétaire (11/12).**
  - La famille compte 10 tests au lieu de 9 : les arrêts comptent pour deux. C'est plus conservateur.
  - Le banc est testé en apparié sur `par match` plutôt que par l'intervalle affiché. C'est la même statistique.
  - La base est le moteur L116 rejoué avec les outils d'aujourd'hui, ce qui est méthodologiquement préférable à des valeurs mesurées avec une autre sonde.
- **Cohérence log / tableau (fait observé).**
  - Figés : 46,3 (base), 43,3 (moteur L117+L118a), 75,7 (L119), identiques dans les logs de la sonde du bloc et dans le tableau.
  - Arrêts, défense replacement : 5,98 dans le log de trace (ratio des sommes) contre 5,99 dans le tableau (moyenne des taux par match). L'écart est attendu.
- **Calcul posé.** Écart des figés : +29,39 ± 5,3 (IC95), soit z ≈ 29,39 / (5,3 / 1,96) ≈ 10,9 et p de l'ordre de 1e-27. Cela concorde avec le 7,81e-28 affiché. Le rouge ne dépend pas du choix de correction : il resterait rouge même avec Bonferroni sur 10 tests. Le MOC à p = 0,033 est bien non significatif après Holm (seuil 0,0167).
- **Limite.** Les JSON par match des sondes (base et après : trace, bloc, suivi) ne sont ni dans `C:\simulafoot\.scratch\v2-realisme\mesures\` ni dans le scratchpad ni dans `C:\simulafoot-series\`. Je n'ai donc pu recalculer ni le tableau ni les p de l'attribution (0,035 et 5e-39), que rien ne trace dans les logs. Leur ordre de grandeur reste plausible au vu de la dispersion des figés (≈ 27 par match d'écart-type des différences).

## Anomalies
- **A1 [RÉSERVE] Traçabilité des relevés.**
  - Description : les JSON par match qui alimentent `L119b-appariement.py` ne sont pas conservés, et les p de l'attribution (L116 → L117 : p = 0,035 ; L117 → L119 : p = 5e-39) n'ont pas de log de sortie.
  - Preuve : Glob `**/*L119b*.json` vide. Les logs `L119b-*-bloc-100.log` donnent des moyennes sans p.
  - Conséquence : le tableau ne peut pas être reproduit sans rejouer environ 45 min de séries. La conclusion n'est pas compromise : les moyennes concordent avec les logs et l'effet vaut environ 11 écarts-types.
  - Pourquoi ce n'est pas bloquant : aucun critère n'exige l'archivage, et le verdict rouge ne dépend pas de ces p.
  - Correctif : soit indiquer dans le ticket l'emplacement des JSON (ou les y verser, comme `L119-apres-suivi-100.json`), soit noter que les p de l'attribution viennent d'un appel du même script, avec sa commande. Il faut le faire au plus tard au L119c, qui reprendra ces séries comme base.
- **A2 [FACULTATIF] Chronologie non vérifiable.** Le critère « script écrit et essayé à vide avant les séries » ne se vérifie pas depuis le dossier. Le diagnostic est sans conséquence ici puisque le seul rouge est massif.

## Recommandation finale
J'approuve avec une réserve. Le ticket remplit son contrat : 100 matchs, graines 0 à 99, PC, base citée avec sa machine, tableau complet avec p, rang de Holm et bande, et `v2engine/` hors diff. La règle d'arrêt est appliquée correctement : le rouge sur les joueurs figés est démontré, le L105 est arrêté, le L119c est créé.

Ce qu'il faut faire :
- **Action liée à la réserve :** le propriétaire accepte A1, et l'emplacement des JSON ou la commande des p de l'attribution est consigné au plus tard dans le L119c.
- **À surveiller :**
  - Le L119c doit mesurer les figés contre ces mêmes bases (L116 et L117) sur la même machine.
  - Il doit tester en priorité l'hypothèse « écart sous la tolérance → vitesse réduite pendant que la place dérive », notamment sur les défenseurs centraux.
  - Tout correctif devra garder les gains du L119 (arrêts, sauts) dans la même famille de tests.
