# L114: Teamwork, une seule lecture pour l'écart toléré et le retard de ligne

**Origine :** `L112b` (10/12/2026) : Teamwork est lu deux fois pour le même effet visible, l'écart du joueur à sa place : la tolérance avant de se replacer (`bloc.teamwork_tolerance_m`, `_TEAMWORK_TOLERANCE_M`, 2 à 9 m) et le retard à suivre la ligne (`bloc.line_lag_s`, `LINE_LAG_MAX_S`, 0 à 1,5 s), chacun avec sa courbe.

**Décision du propriétaire (10/12/2026) :** « Pour A2 : une seule lecture de Teamwork pour l’écart toléré ; le retard à suivre la ligne dérive de ce paramètre, pas de seconde constante indépendante. Mesure avant/après. »

**What to build :** Teamwork n'est lu qu'une fois, pour l'écart toléré ; le retard de ligne en est une fonction (par exemple proportionnelle à l'écart toléré rapporté à son maximum), sans courbe ni constante indépendante de Teamwork. Modèle et éventuelle constante de conversion proposés au propriétaire avant le code ; mise à jour de `docs/CARTE_ATTRIBUTS_V2.md` (ligne Teamwork, interaction Teamwork + Positioning).

**Mesure avant/après** (100 matchs par état, mêmes graines, PC) : invariants du `L112b` (défense et possession, paliers de 5 et 10 m/s), hauteur et compacité du bloc, hors-jeu, buts en transition, écart 99 / 11 de Teamwork.

**Blocked by :** `L113` (une correction par ticket, dans l'ordre décidé).

**Lien :** `L112b`, `v2-collectif/04` (tolérance), `v2-collectif/23` (retard de ligne).

**Status:** livré (10/12/2026), validé expert + QC ; branche `claude/v2-realisme-L114` (depuis `main`, `b8225fb`)

## Estimation

| Poste | Durée |
|---|---|
| Analyse et modèle proposé | 30 min |
| Développement | 30 min |
| Tests | 30 min |
| Mesures et lecture | 45 min |
| Intégration (carte des attributs comprise) | 30 min |
| **Total** | **2 h 45** |

Confiance : moyenne. Temps machine à part : banc et sonde avant/après (environ 30 min par état, PC), suite complète.

## Acceptance criteria

- [x] Teamwork lu une seule fois (écart toléré) ; le retard de ligne en dérive, sans constante indépendante
- [x] Carte des attributs à jour
- [x] Mesure avant/après (voir rapport : deux points hors critère à juger) : invariants du `L112b` non dégradés ; hors-jeu, buts en transition, compacité dans le bruit
- [x] Tests ; déterminisme ; suite complète passée

## Comments

### Modèle retenu (10/12/2026, avant le code)

Deux propositions faites au propriétaire : A, retard proportionnel à l'écart toléré, conversion par le plafond existant `LINE_LAG_MAX_S` (1,5 s) ; B, seuil en mètres sur la hauteur de ligne, sans temps. Décision du propriétaire : « A : retard proportionnel ».

`line_lag_s(p) = LINE_LAG_MAX_S × (teamwork_tolerance_m(p) − 2 m) / (9 m − 2 m)`, les bornes 2 et 9 m étant celles de `_TEAMWORK_TOLERANCE_M` (lues dans le tuple, pas recopiées). Teamwork n'est plus lu que par `teamwork_tolerance_m` ; la seconde courbe (`success_probability(..., baseline=0.5, amplitude=0.5)`) disparaît ; aucune constante nouvelle. Retards : notes 1 à 11 → 1,5 s ; 55 → 0,96 s avant, 0,88 s après ; 70 → 0,43 s → 0,28 s ; 85 → 0,09 s → 0 s ; 99 → 0 s.

**Mesure** : état « avant » = séries `L113-etroite2-apres-100` (banc) et `L113-etroite2-trace-apres-100` (sonde), moteur identique à `b8225fb` (fusion sans changement de `v2engine/`), mêmes graines, PC ; profil Teamwork (`bench_series --profil Teamwork`, 100 matchs) avant et après ; banc et sonde après.

**Critères (posés avant le code)** :
- Teamwork lu une seule fois ; retard de ligne dérivé, sans constante nouvelle ; courbe de retard à 0,15 s près de l'ancienne sur toute la plage ;
- hors-jeu, buts et xG en transition, hauteur et compacité du bloc, charge : aucun écart significatif défavorable ;
- invariants du `L112b` (sonde) sans hausse significative ;
- écart Teamwork 99 / 11 : rapporté, sens conservé ;
- tests, déterminisme, suite complète ; carte des attributs à jour.

### Rapport d'implémentation (10/12/2026)

**Code** : `v2engine/bloc.py`, `line_lag_s` = `LINE_LAG_MAX_S × (teamwork_tolerance_m − 2 m) / (9 m − 2 m)`, bornes lues dans `_TEAMWORK_TOLERANCE_M` ; plus de seconde courbe de Teamwork ; commentaires et docstring du module mis à jour. `tests/test_v2engine_bloc.py` : bornes 99 → 0 s et 11 → 1,5 s, note 62 entre 0,6 et 0,7 s, nouveau test de proportionnalité à l'écart toléré sur les notes 1 à 99. `docs/CARTE_ATTRIBUTS_V2.md` : ligne Teamwork mise à jour (la ligne d'interaction Teamwork + Positioning reste juste : Positioning calcule la place, Teamwork décide d'y rester, et désormais avec quel retard, par la même lecture).

**Écart à la courbe d'avant** : nul aux bornes (notes 11 et moins, 99) ; le nouveau retard est plus court entre les deux ; écart maximal 0,19 s à la note 79 (0,19 s → 0 s : l'écart toléré atteint son minimum de 2 m dès la note 79 environ, le nouveau retard y est donc déjà nul ; 55 : 0,96 → 0,88 s ; 62 : 0,75 → 0,64 s ; 70 : 0,43 → 0,28 s). **Critère « à 0,15 s près » non tenu** : il avait été posé à partir de quelques notes échantillonnées (55, 70, 85) ; le calcul sur toute la plage donne 0,19 s. Écart signalé, critère non réécrit.

**Tests** : `test_v2engine_bloc` et `test_attribute_curves` passés ; suite complète (PC, en parallèle) : 4 399 passés, 5 ignorés (NLG, venv absent du PC). Déterminisme : deux exécutions de `mesure_recuperations.play(3, 20 min)`, même empreinte `6e18e381…`.

**Mesure** (100 matchs par état, mêmes graines, PC ; avant = `L113-etroite2-apres-100` et `L113-etroite2-trace-apres-100`, moteur identique à `b8225fb` ; après = `L114-apres-100`, `L114-trace-apres-100` ; comparaison `L114-comparaison.log`) :
- ensemble : 223 écarts significatifs sur 3 922 indicateurs (5,7 %, ordre du hasard à 95 %) ;
- hors-jeu : 4,10 → 4,62 par match, écart +0,52 ± 0,62, non significatif ;
- buts en transition (15 s après la récupération) : −0,15 ± 0,40 par match ; buts dans les 15 s d'une perte : −0,13 ± 0,38 ; buts par match −0,05 ; xG neutre par match +0,02 ± 0,34 : tous dans le bruit ;
- hauteur du bloc sans ballon −0,04 ± 0,18 m, avec ballon +0,01 ± 0,14 m ; compacité autour du ballon −0,05 ± 0,08 m : dans le bruit ;
- charge : distance au-dessus de 19,8 km/h par joueur en hausse significative pour deux postes offensifs, ailier gauche +45 m (1 824 → 1 870, +2,5 %) et meneur +60 m (1 497 → 1 557, +4 %) ; les autres postes dans le bruit (défenseurs centraux −1 m, latéraux −5 et −1 m, milieux défensifs +0,5 m). Les postes directement touchés par la ligne (défenseurs) ne bougent pas ; ces deux hausses, sur neuf postes et sans mécanisme direct, sont probablement du hasard de comparaisons multiples, mais elles sont défavorables (charge déjà haute) : **à juger**, critère « charge sans écart significatif défavorable » non tenu au sens strict ;
- pressing : pressings d'équipe −5 ± 13, contre-pressings +1,7 ± 4 par match, dans le bruit ;
- sonde du `L112b` (invariants par rôle) : aucune hausse ; défense|replacement, rôle quitté 8,33 → 8,38, allers-retours 2,54 → 2,52, arrêts 9,94 → 9,88, cible ≥ 10 m/s 35,9 → 35,5 par minute ; marquage, allers-retours 6,62 → 6,41 ; couverture 2,92 → 2,74 ; possession|replacement, cible ≥ 2 m/s 20,97 → 18,67 ; les autres rôles inchangés à 1 % près ;
- profil Teamwork 99 / 11 (`L114-profil-teamwork-avant-100`, `-apres-100`) : **résultats identiques au chiffre près**, attendu : aux notes 99 et 11 le retard est le même avant et après (0 s et 1,5 s), et la tolérance n'a pas changé ; le sens de l'écart 99 / 11 est donc conservé tel quel. Ce profil ne dit rien des notes intermédiaires, seules touchées (couvertes par le banc à notes mêlées et par le test de proportionnalité).

**Bilan** : objectif tenu (une seule lecture de Teamwork, sans constante nouvelle) ; jeu dans le bruit pour hors-jeu, transition, bloc, pressing et invariants du `L112b`. Deux points hors critère, à juger par le propriétaire : écart de courbe 0,19 s au lieu de 0,15 s ; hausse de la course rapide de l'ailier gauche (+2,5 %) et du meneur (+4 %).

### Clôture (10/12/2026)

- **Passage 1** (empreinte `6c5e96dd…`) : expert `APPROVED_WITH_RESERVATIONS` ; QC `VALIDÉ`. Réserves : A1, écart de courbe 0,19 s à la note 79 au lieu de 0,15 s ; A2, course au-dessus de 19,8 km/h en hausse significative pour l'ailier gauche (+45 m, +2,5 %) et le meneur (+60 m, +4 %). Facultatif (expert et QC) : vérifier directement les bornes 2 m et 9 m dans le test de proportionnalité.
- **Décision du propriétaire** : « accepte A1 et A2 comme réserves non bloquantes. Clôture L114, commit/push sur claude/v2-realisme-L114, pas de fusion main sans GO. Ajoute l’assertion directe bornes 2 m et 9 m dans le test de proportionnalité. »
- **A1, effet assumé du modèle A** (consigne du propriétaire : « Consigne A1 (0,19 s à la note 79) dans le ticket comme effet assumé du modèle A ») : le retard proportionnel à l'écart toléré s'annule dès que cet écart atteint son minimum de 2 m, vers la note 79 ; l'ancienne courbe y donnait encore 0,19 s. Ce raccourcissement pour les notes 60 à 85 est la conséquence voulue d'une seule lecture de Teamwork, pas un défaut à corriger.
- **A2, à trancher avant la fusion sur `main`** (consigne du propriétaire) : seconde série de 100 matchs, graines 100 à 199, avant (`b8225fb`) et après, mêmes invariants (`L112b`, `L113`, `L114`) : course rapide par poste et totale, charge, pressing, couverture, seconds ballons, hauteur et compacité, hors-jeu, buts et xG en transition, écart Teamwork 99 / 11, variance par rôle. « Si A2 disparaît → bruit, GO fusion. S’il persiste sur ailier gauche/meneur → ticket séparé, pas de rustine. »
- **Passage 2** (empreinte `85aefb37…`, assertion des bornes 2 m et 9 m ajoutée dans `test_the_line_lag_derives_from_the_tolerated_gap`) : expert `APPROVED_WITH_RESERVATIONS` (mêmes réserves A1 et A2, acceptées ci-dessus) ; QC `VALIDÉ` (remarques non bloquantes : suite complète lancée avant l'assertion, qui ne touche que le test ; déterminisme non repris dans le dossier, fonction pure). Décision de clôture : VALIDÉ.
- **Durée** : estimée 2 h 45, réelle environ 3 h 05 (+ 12 %), dans l'estimation ; temps machine à part (trois séries de 100 matchs, suite complète).

### Seconde série, réserve A2 (10/12/2026)

100 matchs, graines 100 à 199, avant (`b8225fb`, copie de série supprimée) et après (`1f9051d`), PC ; `L114b-comparaison.log`, sondes `L114b-trace-avant-100` et `L114b-trace-apres-100`, profil Teamwork `L114b-profil-teamwork-apres-100` (graines 100 à 149).
- Course au-dessus de 19,8 km/h par joueur : ailier gauche + 23 ± 36 m, meneur + 40 ± 42 m, **non significatifs** (série 1 : + 45 ± 40 et + 60 ± 39, significatifs) ; part totale − 0,0001 ± 0,0009. Même signe sur les deux séries ; cumul sur 200 matchs encore significatif mais petit (environ + 1,8 % et + 3,3 %).
- Dans le bruit : hors-jeu − 0,14 ± 0,55 ; buts en transition + 0,13 ± 0,46 ; buts dans les 15 s d'une perte + 0,13 ± 0,44 ; xG neutre − 0,06 ± 0,35 ; hauteur du bloc sans ballon − 0,03 ± 0,21 m ; compacité − 0,03 ± 0,08 m ; pressings d'équipe + 9,5 ± 12 ; couverture du presseur + 0,003 ± 0,004 ; buts sur second ballon − 0,04 ± 0,06 ; 223 écarts significatifs sur 3 929 (5,7 %).
- Sonde du `L112b` : aucune hausse, tous les rôles à 2 % près.
- Écart Teamwork 99 / 11 : sens conservé (hors-jeu par équipe 2,68 contre 2,29 ; écart-type défense-milieu 4,49 contre 4,32 m).
- **Décision du propriétaire** (règle posée avant la série : « Si A2 disparaît → bruit, GO fusion ») : « GO, fusionne ». Course rapide de l'ailier gauche et du meneur à reprendre au prochain banc.
