# L142: Porte 1 : structure d'équipe et collectif (clôture allégée)

**Status:** à faire (13/12/2026) ; phase 1, dernier lot (`L136`).

**Origine :** `L136` : la phase 2 (défense) ne démarre qu'avec la porte 1 verte.

**Hypothèse actionnable (DEC-108) :** sans objet pour une porte : son contrat (`docs/agents/portes.md`) fixe avant la série les métriques, les seuils et la suite à donner (verte, alerte rejouée, rouge). Le jour de la porte : `CAL-01` (rapport attaché, non bloquant), puis `POOL-01` et `VIS-02` (`docs/NEXT_ACTIONS.md`).

**Classification :** mesure seule. **Critère d'arrêt :** contrat écrit dans `docs/agents/portes.md` et validé par le propriétaire avant la série.

**What to build :** contrat à proposer, sur le modèle de la porte A : compacité, distances entre lignes, alignement de la dernière ligne, coulissement, pressings suivis d'une récupération, couverture du presseur, sauts de place ; témoins : buts, tirs, face-à-face (règle 4 du `L136`).

**Blocked by :** porte 0 (`L141`), `L08b-d`, `L44`, `L162b` (DEC-086, 17/12/2026 : `L158` retiré, `L166` reporté après la calibration, `L162` et `L160` fusionnés en `L162b` ; `L51`, `L53` et `L96` livrés ; `L169` passe par `L08b-d`). **Bloque :** toute la phase 2.

## Estimation

Contrat 40 min ; lecture 40 min ; clôture allégée 40 min. **Total 2 h**, confiance moyenne. Temps machine : environ 45 min.

## Comments
- 16/12/2026, Claude (clôture du `L51b`, réserve A1 de l'expert acceptée par le propriétaire : « oui ») : relire buts et face-à-face contre la base de la phase 1 (au `L51b` : + 6,3 % et + 6,1 % en point, non significatifs, 100 matchs) ; si le point reste au-dessus de + 5 %, rejouer les graines 100 à 199 ; hausse confirmée -> diagnostic des ballons longs de passeurs pressés pendant le vol (lecture de la pression tenue, DEC-061) avant d'ouvrir la phase 2, jamais un réglage de volume. Relire aussi les appels en arc « porteur pas prêt » (− 5,6 % sur 20 matchs, A2) et lire « appels dans le dos » comme un compteur de fins de course près de la ligne, pas de décisions (DEC-062).
- 18/12/2026, Claude (DEC-127, décision du propriétaire : « Option 1 comme Fred ») : le contrat nomme le moteur de référence de chaque métrique ; pour la compacité autour du ballon, les pressings suivis d'une récupération en 5 s et la couverture du presseur, il dit si la référence est bâtie sur la fenêtre fixe de 5 s (`TRIGGER_S`) ; toute strate de comparaison se définit par un état identique dans les deux séries (situation de l'équipe qui défend, moitié du ballon), jamais par un indicateur interne du moteur jugé. Le lot porteur de D-34 et D-35 se nomme à cette porte.
- 18/12/2026, Claude (DEC-129, décision du propriétaire du 18/12/2026) : le contrat de la porte 1 tranche D-36 : Q1 (couvreur du presseur dans la moitié adverse : A partout, B pendant le pressing d'équipe, C non) après une sonde de rôle sur l'ellipse de couverture, et Q2 (compacité autour du ballon avec ou sans les suiveurs dont la course ne sert pas), formulées avec leur suite dans `.scratch/v2-realisme/mesures/L08d-diagnostic-couverture.md` (section 4) ; aucune redéfinition de métrique sans repère réel ou mécanisme cité.
- 18/12/2026, Claude (DEC-130, décision du propriétaire du 18/12/2026 : « Oui, prérequis rempli ») : le lot `L08b-d` est clos sans correction et compte comme prérequis rempli ; le contrat de la porte 1 nomme aussi le lot porteur de D-37 (style Pressing sans contraste, base d'engagement saturée : part des éligibles engagés environ 0,87 dans tous les groupes) et lit la part des éligibles engagés en base après les décisions sur D-36.
- 18/12/2026, Claude (DEC-131, décision du propriétaire du 18/12/2026, placement « Phase 1, avant L142 (Recommandé) ») : la porte 1 attend aussi `L171` (diagnostic « base pressing ») ; le contrat lit ses réponses (Q1 à Q4) pour nommer le lot porteur de D-37.
- 18/12/2026, Claude (DEC-133, décision du propriétaire du 18/12/2026, « A, rien dans le moteur (Recommandé) ») : `L171` livré, sans correctif ; le contrat de la porte nomme les lots porteurs de D-36 (relances qui refont le tirage, cause candidate des sauts de cible) et de D-37 (reformulée), et pose au propriétaire le choix de l'emplacement du style Pressing (fréquence des déclenchements, hauteur, rayon ou orientation sur l'homme, durée de l'épisode, ou report après `L82`).
