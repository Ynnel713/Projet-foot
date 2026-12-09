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

**Status:** en cours (09/12/2026)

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

- [ ] C1. Hauteur du bloc sans ballon, tranche 75-90 : écart négatif significatif (IC95 sous 0)
- [ ] C2. Hauteur du bloc sans ballon, tranche 0-15 : écart en valeur absolue inférieur à celui de la tranche 75-90 (la réserve est presque pleine en début de match : au-dessus de 80 %, aucune perte de vitesse)
- [ ] C3. Garde-fous : buts par match et tirs par match sans écart significatif au-delà de ± 10 % ; pressings par match sans baisse de plus de 10 %
- [ ] C4. Tests : `reachable_speed_mps` égale la vitesse plafond de `step` ; temps d'arrivée plus long à réserve basse ; ligne plus basse quand les défenseurs de la dernière ligne sont fatigués, plus haute quand c'est l'attaquant
- [ ] Déterminisme à graine fixée : mêmes empreintes sur deux exécutions (PC)
- [ ] Suite complète passée, compte comparé à l'attendu de `CLAUDE.md`
- [ ] Durée réelle relevée, comparée à l'estimation (`docs/agents/suivi-estimations.md`)

## Comments
