# L108b: Volume de course (2/2) : repli et replacement selon l'urgence

**Origine :** découpage du prérequis A du `L08a` (décisions du propriétaire du 09/12/2026), après `L108a`. Constat, repères réels (Bradley 2009, résumé lu ; seuil 14,4 km/h et distance totale provisoires) et ajustements du propriétaire : voir `L108a-volume-de-course-appels-selon-l-urgence.md`.

**Constat (09/12/2026, sonde de 12 matchs) :** au-dessus de 14,4 km/h, le repli fait 11 à 21 % de la course des attaquants (820 à 860 m chez les ailiers au-dessus de 19,8 km/h), le replacement 13 à 20 % chez les attaquants et 41 % chez les défenseurs. Le repli à la perte se fait toujours à l'intensité du presseur (`defense._PRESS_INTENSITY`, 0,55 à 1,0, ≈ 25 km/h pour un joueur moyen), danger réel ou non ; le replacement sans ballon à 0,45 à 0,65 de la vitesse max (≈ 17 km/h), toujours au-dessus de 14,4 km/h.

**What to build :** urgence = ballon dans la moitié de terrain du joueur (côté de son but).
- **Repli** : urgent, intensité actuelle (courbe du presseur sur le contexte « repli après la perte ») ; sinon course de retour, même contexte, courbe `_RETURN_INTENSITY` = 0,55 à 0,70 (0,625 à la note moyenne).
- **Replacement sans ballon** : urgent, courbe actuelle (`_REPLACE_INTENSITY`) ; sinon trot rapide, `_REPLACE_CALM_INTENSITY` = 0,37 à 0,53 (0,45 à la note moyenne, ≈ 13,8 km/h), Work Rate. Le plancher du marquage et de la couverture (`follow_intensity`) reste la courbe actuelle.
- Valeurs : cibles de calibration dans leurs plages (même règle que `L108a`).

**Hors périmètre :** pressing (`L08c`), défenseurs centraux (écart connu, `L109`), fatigue (`L109`).

**Attributs :** aucun nouveau ; Work Rate et le contexte « repli après la perte » gardent leur rôle.

**Constantes produit (écrites avant le code) :** urgence = ballon dans sa moitié ; `_RETURN_INTENSITY` = (0,625, 0,075, 0,55, 0,70) ; `_REPLACE_CALM_INTENSITY` = (0,45, 0,08, 0,37, 0,53).

**Blocked by :** `L108a`.

**Bloque :** `L109`, `L08a`, `L45`, `L46`, `L47`.

**Status:** en cours (09/12/2026)

## Estimation

2 h 30 de travail effectif (analyse 20 min, développement 40 min, tests 45 min, intégration, sonde et mesures 45 min). Confiance : moyenne. Temps machine à part : sondes, deux séries de 100 matchs, suite complète.

## Acceptance criteria

- [ ] C1. Chaque poste, course au-dessus de 14,4 km/h entre 0,8 et 1,6 fois le repère de Bradley 2009 (sonde de 12 matchs) — **atteint pour les défenseurs et milieux**, DC 1 835 m (1,0), LB 3 041 m (1,17), RB 3 582 m (1,37), MDC 3 498 m (1,24), MC 4 048 m (1,43) ; **manqué pour les attaquants**, AD 5 806 m, AG 5 964 m, BU 6 121 m (≈ 2,5 fois les 2 341 m des attaquants, 1,9 fois les 3 138 m des excentrés), MOC 5 479 m (1,9 fois le repère des milieux centraux). Écart soumis au propriétaire (09/12/2026) ; essai `L108c` retiré ; cause : les attaquants bougent sans arrêt (14,4 à 15 km), à reprendre avec `L45` à `L47`
- [x] C2. Appels par match comparables à ± 15 % ; aucun poste sous 10 km de distance totale — appels du banc − 1,8 par match contre `L108a` (dans le bruit) ; DC 10,7 km au plus bas
- [x] C3. Buts par match et tirs par équipe sans écart significatif au-delà de ± 10 % ; buts encaissés en transition défensive dans le bruit — contre `L108a` : buts − 0,02, tirs − 0,30, buts en transition + 0,13, buts après un ballon gagné − 0,20 (tous dans le bruit)
- [ ] Déterminisme, suite complète, durée réelle relevée

## Comments

**09/12/2026, sonde de 12 matchs (PC, `mesures/L108b-sonde-charge.txt`, code `main` + `L108a` + `L108b`) :** au-dessus de 14,4 km/h, voir C1 ; au-dessus de 19,8 km/h, AD 1 864 m, AG 2 000 m, BU 2 048 m, MOC 1 663 m, DC 404 m. Énergie finale : ailiers 0,74, BU 0,63, MOC 0,86, défenseurs et milieux 0,96 à 1,00. Course rapide restante des attaquants : appels 22 à 25 %, replacement et repli 25 à 43 %, marquage 10 à 16 %, pressing 8 à 20 % (détail : `mesures/L108c-sonde-attaquants.txt`).

**09/12/2026, série de 100 matchs (PC ; `mesures/L108b-apres-100.json`, comparaisons `mesures/L108b-comparaison.log` contre `L108a` et `mesures/L108ab-comparaison.log` contre `main`) :** voir C2 et C3 ; contre `main`, buts 5,80 → 6,21 (+ 7 %, dans le bruit), buts en transition 1,75 → 2,32 (significatif, venu surtout du `L108a`, accepté par le propriétaire le 09/12/2026 : « Oui, clôturer »). Hauteur du bloc sans ballon inchangée.
