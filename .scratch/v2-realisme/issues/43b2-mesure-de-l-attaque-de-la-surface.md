# 43b2: Indicateurs et série de l'attaque de la surface

**Report sur la base (01/12/2026).** Ticket codé et livré sur la branche `claude/festive-bohr-1khrhb` sous le numéro `v2-realisme/31b2` (renuméroté `43` à la fusion, `fusion-sur-main/01a`), reporté sur la base par `fusion-sur-main/05b` : texte, critères et commentaires repris de la branche ; les chiffres des commentaires, les fichiers de mesure et les renvois aux paragraphes de `docs/INDICATEURS_V2.md` sont ceux de la branche (cloud) ; mesures de la base (PC) : ticket `fusion-sur-main/05b` et `docs/INDICATEURS_V2.md`.

**Chantier :** `v2-realisme` (découpé du `43b` le 30/11/2026, décision du propriétaire). **Priorité :** P1. **Catégorie :** mesure.

**What to build:** compte du rôle « attaque de la surface » dans `scripts/v2_indicators.py` (simultanés par situation, épisodes, fins en moins de 1,5 s : sinon « appelants simultanés » baisse sans explication) et dans `scripts/mesure_centres.py` (traité comme un appel) ; série de 50 matchs avant / après (`bench_series --processus 4`) et `mesure_centres` sur 10 matchs avant / après, relevé apparié du recul de la défense compris.

**Attributs :** aucun.

**Blocked by:** `43b1`. **Bloque :** `43c`, `43d`, `43e`.

**Status:** livré par report (01/12/2026, `fusion-sur-main/05b`) ; sur la branche : livré (30/11/2026), validé expert + QC (réserve A3 acceptée par le propriétaire)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et compréhension du code | 10 min |
| Développement | 20 min |
| Tests unitaires et comportementaux | 10 min |
| Intégration et vérifications (lecture de la série, rapport) | 25 min |
| **Total (travail effectif)** | **1 h 05** |

Confiance : moyenne. Temps machine, non compté : série de 50 matchs (environ 40 min ; série « avant » reprise si le moteur n'a pas changé), 10 matchs `mesure_centres` (environ 7 min), suite complète (environ 17 min).

## Acceptance criteria

- [x] Coéquipiers dans la surface à l'entrée, à 1, 2, 3 s et au départ du centre, avant / après (départ : 0,23 / 0,28 / 0,33 / 0,51 ; 1,33) ; part des décisions sans cible (77,7 %) ; centres par équipe (1,5)
- [x] Hors-jeu par équipe sans hausse notable ; tirs de contre et buts encaissés en transition rapportés (garde `43e` absente) : indicateur direct des buts encaissés en transition absent du banc, tirs de contre et garde derrière le ballon rapportés à la place
- [x] Fins du rôle en moins de 1,5 s mesurées (va-et-vient)
- [x] Suite complète passée ; durée réelle relevée

## Comments

**Implémentation (30/11/2026).** `scripts/v2_indicators.py` : rôle « attaque de la surface » compté à part (épisodes, durée, fins en moins de 1,5 s, rôle qui suit ; attaquants de surface simultanés de l'équipe en possession, par situation) ; `scripts/measure_v2.py` : sortie de ces indicateurs ; `scripts/mesure_centres.py` : le rôle compte comme une course d'appel (classement « bloqué à la ligne »), écart à la ligne des attaquants de surface relevé à part. Test ajouté : `tests/test_v2_indicators.py::test_box_attack_episodes_and_simultaneous_attackers_are_counted`.

**Série de 50 matchs** (`bench_series --processus 4`, 37,8 min ; valeurs absolues archivées : `.scratch/v2-realisme/mesures/43b2-avant-agrege.json` et `43b2-apres-agrege.json`, indicateurs agrégés de chaque série ; « avant » : série finale du `15c1`, `15c1-apres-2.json`, moteur et scripts de mesure inchangés entre le `15c1` et le `43b0` ; comparaison appariée `.scratch/v2-realisme/mesures/43b2-comparaison.txt`, écart [IC 95 %]) :
- centres par équipe 1,50 → 2,52 (+ 1,02 [+ 0,57 ; + 1,47], significatif) ; centres réussis 23,3 → 23,4 % (dans le bruit) ; têtes par match 15,7 → 18,8 (+ 3,0 [+ 1,4 ; + 4,7], significatif) ; grosses occasions nées d'un centre 2,3 → 4,0 % (significatif) ; tirs sur centre 1,8 → 2,6 % des tirs (dans le bruit) ;
- buts par match 4,86 → 5,68 (+ 0,82 [− 0,03 ; + 1,67], à la limite) ; tirs par équipe 15,3 → 15,7 (dans le bruit) ; passes réussies − 0,1 point ;
- hors-jeu par équipe 1,73 → 1,94 (+ 0,21 [− 0,17 ; + 0,59], dans le bruit) ;
- transitions (garde `43e` absente) : tirs de contre après récupération dans son camp 1,08 → 1,10, dans le camp adverse 8,50 → 8,78, « 4 joueurs ou plus derrière le ballon 1 s après la perte » 85,2 → 85,7 % : dans le bruit. Pas d'indicateur direct des buts encaissés en transition dans le banc ;
- appelants simultanés en dernier tiers − 0,39 (significatif) : attendu, les désignés sont comptés à part ; attaquants de surface simultanés en dernier tiers 0,58 en moyenne (au moins un 29,7 % des instants) ;
- rôle : 354 épisodes par match (deux équipes), 2,8 s en moyenne, 21,7 % terminés en moins de 1,5 s (va-et-vient), rôle qui suit : tenir sa place 46 %, receveur visé 13 %, repli 13 %, replacement 12 %, appel 11 % ;
- 267 indicateurs significatifs sur 2 856 (environ 143 attendus par hasard) : la règle change le jeu au-delà des centres, comme attendu d'un changement de comportement en dernier tiers.

**Relevé des centres, mêmes 10 matchs que le `43a` et le `43b0`** (`scripts/mesure_centres.py`, 6,8 min ; `.scratch/v2-realisme/mesures/43b2-centres-apres.txt` et `.json`) : coéquipiers dans la surface à l'entrée dans la zone 0,23 → 0,43, à 1 s 0,28 → 0,55, à 2 s 0,33 → 0,75, à 3 s 0,51 → 1,11, au départ du centre 1,33 → 2,0 ; décisions sans cible 77,7 → 64,2 %, cible présente mais autre option préférée 18,3 → 29,0 %, centre choisi 3,9 → 6,8 % ; centres par équipe 1,5 → 2,45 ; centres suivis d'un tir en 5 s 3 → 27 % ; 1 but sur centre (65 buts) ; recul apparié de la défense inchangé (médiane 8,3 → 8,1 m en 2 s) ; attaquants « bloqués à la ligne » 8,6 → 11,7 %, mais la définition change (depuis ce ticket, un attaquant de surface compte comme une course d'appel) : à définition égale, attaquants en appel ordinaire bloqués à la ligne 8,6 → 3,9 % des attaquants, plus 7,8 % d'attaquants de surface arrivés contre la ligne (ils courent jusqu'à elle, qui recule devant eux) ; au-delà de la ligne au départ du centre 2,1 → 1,4 %.

**Lecture.** La règle fait ce qu'elle doit : la surface se remplit (1,1 coéquipier à 3 s, 2 au départ du centre ; repère réel 2,4 au moment du centre) et les centres augmentent de deux tiers, sans hausse mesurable des hors-jeu ni des contres. On reste loin des repères réels (2,5 centres par équipe contre 11 à 12) : le porteur décide vite (il ne reste dans la zone que quelques secondes) et, quand une cible existe, le centre perd souvent face à une autre option (29 % des décisions). Prochaines étapes du chantier : `43e` (garde derrière le ballon), `43c` (cibles : premier poteau, second poteau, point de penalty, lisière), `43d` (moment et intensité des appels : Anticipation, Off the Ball, Work Rate) ; la valeur du centre (`LONG_BALL_WON`) est à mesurer au `43f` avant toute retouche. Buts par match en hausse (5,68, à la limite du significatif) : à surveiller, la calibration générale (`v2-collectif/22a` à `22c`) vient après.

## Clôture

Durée réelle : 1 h 10 de travail effectif (analyse 10 min, développement 20, tests 10, lecture de la série et rapport 30), pour 1 h 05 estimée (+ 8 %). Temps machine hors total : série de 50 matchs (37,8 min ; série « avant » reprise du `15c1`, environ 40 min économisées), relevé de 10 matchs (6,8 min), suite complète (16,6 min). Suite : 3 698 passés, 14 désélectionnés.

**Revue de clôture, passage 1 (30/11/2026)** : expert APPROVED_WITH_RESERVATIONS. A1 (valeurs absolues de la série non archivées) : corrigé, indicateurs agrégés des deux séries archivés (`43b2-avant-agrege.json`, `43b2-apres-agrege.json`). A2 (« bloqués à la ligne » comparé à définition différente) : corrigé, part à définition égale ajoutée (3,9 % des attaquants en appel ordinaire, plus 7,8 % d'attaquants de surface contre la ligne). A3 (buts encaissés en transition rapportés par un substitut : tirs de contre et garde derrière le ballon) : réserve acceptée par le propriétaire le 30/11/2026 (« Oui, indicateur direct au 43e »), indicateur direct ajouté au ticket `43e`. A4 (case du critère 4) : cochée. À surveiller : buts par match (`43e`, `43f`), va-et-vient du rôle (`43d`), relevé au départ du centre sur environ 49 centres seulement (plus de matchs au `43f`).

**Revue de clôture, passage 2 (30/11/2026)** : expert APPROVED, sans anomalie ; QC VALIDÉ (réserves non bloquantes : relevé au départ du centre sur environ 49 centres, définition de « bloqué à la ligne » changée et comparée à définition égale) ; clôture VALIDÉ.
