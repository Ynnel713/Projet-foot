# L08a: Le bloc et le pressing lisent la vitesse que le joueur peut encore atteindre

**Lot :** découpage du `L08` (décision du propriétaire du 09/12/2026 : « Oui, lance le L08a »). Reprend le ticket `v2-realisme/20e` (fusionné dans `L08`) ; le style Pressing passe aux `L08b` à `L08d`.

**Constat vérifié (09/12/2026, code de `main` 3d61f7a) :** la fatigue ralentit bien le joueur quand il court (`movement.step` : vitesse max × `energy_factor(énergie)`, plafonnée par `sprint_cap_mps(réserve rapide)`, tickets 12e et 12f). Mais les calculs qui décident qui presse, qui couvre et à quelle hauteur se tient la ligne lisent la vitesse de pointe intacte :
- `defense.arrival_time_s` (choix du presseur, maintien du titulaire, couvreurs, compensations ; aussi lu par `cerveau` pour le premier au ballon libre et par `gardien` pour ses sorties) : `max_speed_mps(Pace)` ;
- `bloc` (coussin de la dernière ligne, ticket 23 et critère Pace du ticket 05) : vitesse du défenseur le plus lent contre celle de l'attaquant le plus avancé, `max_speed_mps(Pace)`.

Un joueur vidé se croit donc aussi rapide qu'à la 1re minute : la ligne ne recule pas pour lui et il reste désigné presseur alors qu'un coéquipier frais arriverait avant.

**Ce qui change dans le jeu :** ces calculs lisent la vitesse atteignable à cet instant, la même que celle du pas de mouvement (`movement.reachable_speed_mps`, nouvelle fonction publique ; `step` la réutilise, à l'identique). Conséquences attendues, sans seuil ni règle de minute :
- la ligne recule quand ses défenseurs les plus bas sont plus fatigués que l'attaquant le plus avancé (et remonte s'ils sont plus frais) ;
- le presseur désigné est celui qui arrive vraiment le premier : un joueur à bout laisse la place ; si tous sont fatigués, le porteur reste libre plus longtemps et la ligne descend d'un cran (règle « porteur libre » déjà en place) ;
- le gardien et le premier au ballon libre lisent aussi la vitesse réelle des joueurs de champ (effet de bord, voulu : même grandeur partout).

**Hors périmètre :** aucun test « arrive-t-il à temps sur le porteur » n'existe (il y a toujours un presseur) ; le pressing ne se raréfie donc que par ses effets (presseur plus lent, porteur plus libre). Un critère d'abandon du pressing ou du contre-pressing relève du `L08c`. Les lectures de vitesse côté attaque (`anticipation`, `decision`, `occasion`, `scan`) restent sur la vitesse de pointe.

**Attributs :** aucun nouveau. Pace, Acceleration et Stamina (via la réserve) gardent leur rôle ; règle anti double comptage : l'énergie n'entre qu'une fois, par la vitesse atteignable.

**Constantes produit :** aucune (courbes de fatigue des 12e et 12f réutilisées). Chiffres réels : sans objet.

**Blocked by :** `12e`, `12f`, `10a`, `10c` (livrés) ; `L108a`, `L108b`, `L109` (décision du propriétaire du 09/12/2026 : premier passage mesuré, critère C1 manqué, la ligne monte de 1,1 m en 75-90 parce que les attaquants courent environ 2,9 fois trop et se fatiguent seuls, les défenseurs centraux jamais ; code gardé, non commité, remesuré après ces prérequis).

**Bloque :** `L08b`, `L08c`, `L08d`, `v2-collectif/22b` (→ `L81`).

**Status:** livré (09/12/2026), validé expert + QC (C1 révisé par le propriétaire : « Revoir C1, clôturer » ; réserve A1 de l'expert acceptée : « Jaccepte »)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 25 min |
| Développement | 20 min |
| Tests unitaires et comportementaux | 25 min |
| Intégration, mesures et vérifications | 20 min |
| **Total (travail effectif)** | **1 h 30** |

Confiance : moyenne. Hypothèses : une fonction de vitesse atteignable, deux points de lecture.
Temps machine, non compté : deux séries de 100 matchs sur le PC (≈ 10 à 20 min chacune), une suite complète (≈ 4 min), empreintes (≈ 2 min).

## Acceptance criteria

Seuils posés avant le code (09/12/2026), série de 100 matchs avant/après sur le PC, même graine :

- [x] C1 (révisé le 09/12/2026 par le propriétaire : « Revoir C1, clôturer »). La hauteur du bloc suit la fatigue relative entre les défenseurs de la dernière ligne et l'attaquant le plus avancé, dans les deux sens (tests C4) ; écart en 75-90 expliqué par la sonde. Mesuré : + 0,73 m en 75-90 (défenseurs à 0,978 de leur pointe, attaquant à 0,893). Formulation initiale, abandonnée : « écart négatif significatif (IC95 sous 0) », posée en supposant des défenseurs plus fatigués que les attaquants.
- [x] C2. Hauteur du bloc sans ballon, tranche 0-15 : écart en valeur absolue inférieur à celui de la tranche 75-90 (la réserve est presque pleine en début de match : au-dessus de 90 % depuis le `L109`, aucune perte de vitesse)
- [x] C3. Garde-fous : buts par match et tirs par match sans écart significatif au-delà de ± 10 % ; pressings par match sans baisse de plus de 10 %
- [x] C4. Tests : `reachable_speed_mps` égale la vitesse plafond de `step` ; temps d'arrivée plus long à réserve basse ; ligne plus basse quand les défenseurs de la dernière ligne sont fatigués, plus haute quand c'est l'attaquant
- [x] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions (PC)
- [x] Suite complète passée, compte comparé à l'attendu de `CLAUDE.md`
- [x] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments

**09/12/2026, remesure sur la base du `L109` (PC ; copie `C:\simulafoot-series\L08a-apres` = `b7a84cb` + diff du `L08a` ; avant : série `mesures/L109-apres-100.json`, même code sans le `L08a` ; après : `mesures/L08a-2-apres-100.json` ; comparaison `mesures/L08a-2-comparaison.log` ; sonde `mesures/L08a-2-sonde-ligne.txt` ; vérifications `mesures/L08a-2-verifications.txt`) :**
- C1 ❌ : hauteur du bloc sans ballon en 75-90, + 0,73 m (IC95 [0,13 ; 1,33], significatif, mais vers le haut). Sonde : vitesse atteignable des défenseurs de la dernière ligne 0,978 de leur pointe en 75-90, de l'attaquant le plus avancé 0,893 : les attaquants restent les plus fatigués (charge de course trop haute, `L45`-`L47`), la ligne peut donc monter. Le mécanisme suit la fatigue relative dans les deux sens (tests C4) ; c'est le critère, posé en supposant des défenseurs plus fatigués, qui ne se vérifie pas.
- C2 ✅ : 0-15, − 0,05 m (dans le bruit), écart absolu inférieur à celui de 75-90 (genou 0,9 depuis le `L109` : au-dessus de 90 % de réserve, aucune perte de vitesse).
- C3 ✅ : buts − 0,16 ± 0,81, tirs par équipe − 0,35 ± 0,79, pressings par match − 0,33 ± 8,1 (aucun écart significatif) ; buts en transition − 0,11 ± 0,47.
- C4 ✅ : tests `tests/test_v2engine_vitesse_atteignable.py`.
- Déterminisme : empreintes identiques sur deux exécutions (`2e52adc22a77dc1f`, `a8c7bc26a47e1320`, `6bdfd4907f7a803c`) ; suite complète sur l'état exact : 4 380 passés, 5 ignorés (tests NLG).

**09/12/2026, décision du propriétaire sur C1 :** « Revoir C1, clôturer » : C1 révisé (voir Acceptance criteria) ; l'effet attendu au réel (ligne qui recule quand la défense se fatigue) reviendra quand la charge des attaquants sera corrigée (`L45`-`L47`), à revérifier alors.

**09/12/2026, revue de clôture (passage 3, après la remesure sur la base du `L109`) :** expert `APPROVED_WITH_RESERVATIONS` (empreinte `1fded72c…`) ; contrôle qualité `VALIDÉ` ; décision de clôture `VALIDÉ`. A1 [réserve] : en match, la ligne monte en fin de match (+ 0,73 m en 75-90, + 0,49 m sur le match) parce que les attaquants restent les plus fatigués ; à remesurer après `L45`-`L47` (attendu : écart nul ou négatif en 75-90), inscrit au `L45`. **Acceptée par le propriétaire : « Jaccepte ».** A2 (facultatif) : l'indicateur de course masquée du gardien (`scripts/v2_indicators.py`) lit aussi la vitesse atteignable, à savoir en comparant avec les séries antérieures. A3 (facultatif) : coussin de ligne lu sur la réserve rapide d'un seul défenseur, à surveiller si elle se met à varier. Durée réelle 2 h 10 contre 1 h 30 (+ 44 % : deux mesures complètes, la première invalidée par la charge de course, et trois tickets prérequis intercalés, hors de ce compte).
