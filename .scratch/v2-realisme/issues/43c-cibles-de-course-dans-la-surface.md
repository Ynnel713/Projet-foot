# 43c: Cibles de course dans la surface

**Report sur la base (01/12/2026).** Ticket codé et livré sur la branche `claude/festive-bohr-1khrhb` sous le numéro `v2-realisme/31c` (renuméroté `43` à la fusion, `fusion-sur-main/01a`), reporté sur la base par `fusion-sur-main/05d` : texte, critères et commentaires repris de la branche ; les chiffres des commentaires, les fichiers de mesure et les renvois aux paragraphes de `docs/INDICATEURS_V2.md` sont ceux de la branche (cloud) ; mesures de la base (PC) : ticket `fusion-sur-main/05d` et `docs/INDICATEURS_V2.md`.

**Chantier :** `v2-realisme` (demande du propriétaire du 24/11/2026 : « il n'y a pas beaucoup de centres pour le moment dans le moteur et j'aimerais corriger ça avant de continuer le chantier des têtes »). **Priorité :** P1. **Catégorie :** placement.

**What to build:** chaque attaquant déclenché (`43b`) reçoit une zone distincte, selon le côté du ballon : premier poteau (côté du centreur), second poteau (côté opposé, dans le dos du défenseur), point de penalty ; une quatrième cible à la lisière (centre en retrait, second ballon) pour le milieu qui arrive. Une zone par joueur (pas deux sur le même point), attribution stable tant que le déclenchement dure (pas d'échanges incessants, comme la stabilité des désignés du `15a2`), zones reprises de la géométrie défensive du `10f` pour que l'attaque et la défense parlent des mêmes zones. Hors-jeu : la cible est ramenée en deçà de la ligne de l'avant-dernier défenseur tant que le centre n'est pas parti.

**Constantes à proposer avant le code :** position de chaque zone (par rapport au but et au côté du ballon), rayon, ordre d'attribution (proximité, poste), marge de hors-jeu.

**Attributs :** aucun ici (le choix de la meilleure zone selon Off the Ball est au `43d`).

**Blocked by:** `43b`. **Bloque :** `43d`, `43f`.

**Status:** livré par report (01/12/2026, `fusion-sur-main/05d`) ; sur la branche : livré (01/12/2026), validé expert + QC (réserve A1 acceptée par le propriétaire)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 20 min |
| Développement | 40 min |
| Tests unitaires et comportementaux | 25 min |
| Intégration et vérifications | 20 min |
| **Total (travail effectif)** | **1 h 45** |

Confiance : moyenne. Temps machine, non compté : série de 50 matchs (environ 45 min), suite complète (environ 23 min).

## Acceptance criteria

- [x] Constantes validées avant le code (01/12/2026, délégation du propriétaire)
- [x] Scène : centre possible côté droit avec trois attaquants : un au premier poteau, un au second, un au point de penalty ; jamais deux sur la même zone ; aucun hors-jeu au départ du centre dans la scène
- [x] Série : répartition des zones occupées au moment du centre ; centres réussis et premier contact (tête, pied) relevés
- [x] Déterminisme à graine fixée (scène complète jouée deux fois, mêmes empreintes) ; suite complète : 3 711 passés, 14 désélectionnés (3 706 + 5 cas ajoutés) ; durée réelle relevée (clôture)

## Comments

**Constantes (proposées par Claude, validées par délégation du propriétaire : « Considére que je valide automatiquement toutes tes recommandations et conseils d'experts », 30/11/2026 ; chiffres réels non trouvés, repères d'expertise du ticket chapeau).**
- zones : celles de la défense (`defense.BOX_ZONES`, ticket `10f`), mêmes noms et mêmes points : premier poteau (4 m de la ligne de but, 3 m côté centreur), point de penalty (11 m, dans l'axe), second poteau (5 m, 4 m côté opposé), retrait (13 m, 6 m côté centreur ; la « lisière » du ticket) ;
- côté : celui du centreur (porteur, ou point de réception de la passe qui déclenche), relu tant que le déclenchement est vrai et gardé pendant le vol du centre (`BoxTrigger.side`) ;
- attribution à la désignation, dans l'ordre des rangs du `43b1`, première zone libre dans les préférences du poste : avant-centre (BU, ATT) : premier poteau, point de penalty, second poteau, retrait ; second attaquant (SA) et ailier opposé : second poteau, point de penalty, premier poteau, retrait (deux attaquants axiaux se partagent les poteaux) ; milieu (MOC, mezzala, box to box) : point de penalty, retrait, second poteau, premier poteau ; zone gardée tant qu'il reste désigné ;
- rayon : zone occupée à 3 m ou moins de son point (`ZONE_REACHED_M`, mesure) ;
- hors-jeu : inchangé (`43b1`) : cible ramenée à la ligne pour qui la respecte (un tirage par désignation), tant que le centre n'est pas parti.

**Implémentation (01/12/2026).**
- `v2engine/attaque_surface.py` : `zone_spot`, `ZONE_PREFERENCES`, zone portée par `BoxAttacker.zone`, côté par `BoxTrigger.side` (calculé par `_crosser_point`, que `triggered` réutilise) ; cible provisoire `box_target` et sa marge retirées.
- `v2engine/cerveau.py` : la course « attaque de la surface » vise sa zone ; la zone est écrite dans la raison.
- `scripts/mesure_centres.py` : zones occupées au départ du centre (par zone, et nombre de zones occupées).
- Tests : `tests/test_v2engine_attaque_surface.py` (géométrie des zones adaptée ; 4 cas ajoutés : attribution par poste et côté, deux attaquants axiaux, maintien et côté pendant le vol, cible et ligne, scène complète déterministe où le centreur garde le ballon 2,5 s : trois zones distinctes, chacun gagne plus de 3 m vers sa zone, personne au-delà de la ligne s'il la respecte) ; `tests/test_mesure_centres.py` (1 cas : zones occupées).

**Série de 50 matchs** (`bench_series --processus 4`, 35,1 min ; « avant » : la série « après » du `43e`, même moteur et même banc ; comparaison `.scratch/v2-realisme/mesures/43c-comparaison.txt`, valeurs absolues `43e-apres-agrege.json` et `43c-apres-agrege.json`) :
- centres par équipe 2,70 → 3,89 (+ 1,19 [+ 0,70 ; + 1,68], significatif) ; centres réussis 24,4 → 21,8 % (dans le bruit) ; têtes par match 18,1 → 20,4 (+ 2,3 [+ 0,7 ; + 3,8], significatif) ; premier contrôle de la tête après un centre − 8 points (dans le bruit) ;
- buts par match 5,70 → 6,80 (+ 1,10 [+ 0,27 ; + 1,94], significatif) ; tirs par équipe 16,3 → 17,0 (dans le bruit) ; tirs cadrés à moins de 11 m 179 → 277 (+ 2,0 par match, significatif) ; xG neutre moyen par tir 0,151 → 0,173 : les buts en plus viennent de tirs pris plus près du but (attaquants aux poteaux et au point de penalty), pas d'un volume de tirs ;
- hors-jeu 1,90 → 1,93 par équipe ; buts en transition + 0,34 [− 0,26 ; + 0,94] ; tirs de contre dans le bruit ; garde : instants sous deux couvrants + 1,1 point (significatif, minime) ;
- 325 indicateurs significatifs sur environ 2 890 lignes (environ 145 par hasard) : la règle change le jeu en dernier tiers.

**Relevé des centres, mêmes 10 matchs que les `43a` à `43b2`** (`scripts/mesure_centres.py`, avant : worktree de `24bf12a` avec le relevé des zones de ce ticket ; `.scratch/v2-realisme/mesures/43c-centres-avant.*` et `43c-centres-apres.*` ; 40 centres avant, 61 après, petit échantillon) : zones occupées au départ du centre 0,38 → 0,66 en moyenne ; premier poteau 0 → 15 % des centres, second poteau 0 → 11 %, point de penalty 3 → 28 %, retrait 35 → 12 % ; coéquipiers dans la surface au départ du centre 1,98 → 1,90 ; centres réussis 25 → 15 % ; centres suivis d'un tir en 5 s 5 → 10 % ; buts sur centre 1,6 → 5,0 % des buts (repère réel cité : 15 à 20 %) ; centre choisi 6,6 → 9,7 % des décisions dans la zone ; au-delà de la ligne au départ du centre 1,9 → 3,5 % des attaquants.

**Lecture.** Les attaquants vont désormais aux poteaux et au point de penalty, et les centres montent de 44 % (3,9 par équipe ; réel : 11 à 12). Les zones restent souvent vides au départ du centre (0,66 occupée sur 3) : les attaquants partent au délai de l'appel et arrivent tard ou à l'arrêt ; c'est le timing du `43d` (arriver lancé quand le ballon part). Les buts par match augmentent (6,8 ; réel environ 2,7) par des tirs plus proches : le comportement visé est réaliste, le niveau de buts relève de la calibration générale (`v2-collectif/22a` à `22c`), à remonter en priorité après le chantier `43`.

## Clôture

Durée réelle : 1 h 40 de travail effectif (analyse 20 min, développement 30, tests 30, intégration, lecture des mesures et documentation 20), pour 1 h 45 estimées (− 5 %) ; code en partie préparé pendant la série du `43e`. Durée à l'horloge de la session hors attentes machine, non chronométrée. Temps machine hors total : série de 50 matchs (35,1 min ; série « avant » reprise du `43e`, environ 37 min économisées), deux relevés de 10 matchs (environ 15 min, relancés après un redémarrage du conteneur), suite complète (16,7 min).

**Revue de clôture, passage 1 (01/12/2026)** : expert APPROVED_WITH_RESERVATIONS. A1 (buts par match 5,70 → 6,80, significatif, déjà au-dessus du repère réel) : réserve acceptée ; aucun ticket intermédiaire ne prend 6,8 buts par match comme référence ; suivi au `43f`, recalibration aux `v2-collectif/22a` à `22c`. A2 (facultatif) : la scène ne vérifie pas qu'au moins un désigné respecte la ligne ni que le centre part : à renforcer au `43d`. A3 (facultatif) : un basculement d'une zone de centre à l'autre sans fin du déclenchement fait passer les zones de côté : rare, à observer à l'écran. Réserve A1 acceptée par le propriétaire par délégation : « Considére que je valide automatiquement toutes tes recommandations et conseils d'experts » (message du 30/11/2026).
QC VALIDÉ (réserves non bloquantes : zones souvent vides au départ du centre, buts par match, petit échantillon du relevé) ; clôture VALIDÉ.
