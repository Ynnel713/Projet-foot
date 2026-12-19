# L163: Temps d'arrivée d'un joueur en mouvement ou déjà sur place

**Status:** livré (17/12/2026), validé expert + QC ; phase 1, rangé devant le lot `L08b-d` (règle 2 : il bloque le `L08c`, suspendu) ; créé par la décision du propriétaire du 17/12/2026 : « GO, pause du L08c et correction du temps d'arrivée d'abord » (DEC-075).

**Origine :** sonde d'entrée du `L08c` (DEC-074, 10 matchs, PC, `.scratch/v2-realisme/mesures/L08c-sonde-entree-10.log`) : un suiveur à moins d'1 m de son point de marquage ne gagne sa course contre une passe (vol médian 1,47 s) que 73 % du temps. `defense.arrival_time_s` (distance / vitesse atteignable + `accel_tau_s(Acceleration)`) compte un départ arrêté : le τ (1,0 à 1,5 s) s'ajoute même à distance nulle et pour un joueur déjà lancé. Portée accordée sur 1,47 s : 2,2 m, contre 5,0 m en départ arrêté avec la montée exacte du moteur (`movement.distance_covered_m`) et 9,2 m pour un joueur lancé à 5 m/s (calcul de Fred, à vérifier). Le moteur a deux grandeurs pour un même fait : `arrival_time_s` (énergie du `L08a`, sans élan) et `movement.reach_in_m` (élan, sans énergie).

**Ce que verra le spectateur :** à préciser par le diagnostic. Attendu : le joueur déjà lancé ou déjà proche est reconnu comme arrivant à temps dans toutes les décisions qui comparent des temps d'arrivée (qui presse, qui couvre, qui comble un trou, qui va au ballon libre, quand le gardien sort).

**Étape 1, diagnostic sans code moteur :**
1. Inventaire des lecteurs de `arrival_time_s` et de `reach_in_m` (fichier, fonction, décision prise, ce qui est comparé : temps contre temps, temps contre seuil).
2. Écart entre `arrival_time_s` et l'inversion exacte de `distance_covered_m`, en départ arrêté et avec la vitesse initiale vers le point, par distance (0 à 40 m) ; ampleur sur les situations réelles des matchs (sonde, 10 à 20 matchs) : distribution des vitesses initiales vers le point au moment des décisions.
3. Effet attendu sur chaque décision (qui change de main), avant toute correction.

**Étape 2, correction à la cause (après le diagnostic, rapport au propriétaire si le périmètre change) :** une seule grandeur de temps d'arrivée, lue par tous les appelants : vitesse initiale vers le point, vitesse atteignable du `L08a`, montée en vitesse exacte (τ d'Acceleration). Aucune constante, aucun attribut nouveau ; pas de retrait ad hoc du τ ni de marge (rustines, DEC-075). Registre des couches mis à jour (une seule couche « temps d'arrivée »).

**Classification :** systémique (lu par le pressing, la couverture, les compensations, le premier au ballon de `cerveau`, la sortie du gardien) ; fusion après la porte 1. **Critère d'arrêt :** posé avant la série, au plus tard à la fin de l'étape 1 ; contrôle de l'instrument : un joueur posé sur son point (0-1 m) gagne au moins 95 % de ses courses contre la passe (sonde du `L08c` rejouée).

**Blocked by :** aucun. **Bloque :** `L08c` (puis `L08d`, `L08b`) ; porte 1 (`L142`) ; `L164`, `L165` (passage des autres lecteurs sur la même grandeur).

## Estimation

Analyse 40 min ; diagnostic (inventaire, sonde, lecture) 60 min ; correction 45 min ; tests 40 min ; intégration, séries et vérifications 40 min. **Total ≈ 3 h 45**, confiance faible (nombre d'appelants et ampleur des changements de main inconnus). Temps machine à part : une sonde de 10 à 20 matchs (environ 3 min), deux séries de 100 matchs (environ 10 min chacune à 18 processus), la sonde du `L08c` rejouée (environ 2 min), la suite complète (environ 6 min).

## Acceptance criteria

- [x] Étape 1 : inventaire des lecteurs et écart chiffré (départ arrêté et lancé, par distance), rapportés avant le code
- [x] Critères chiffrés de l'étape 2 posés avant la série (comportements, pas volumes ; buts, tirs, face-à-face en témoins, règle 4)
- [x] Une seule grandeur de temps d'arrivée (défense et gardien ; autres lecteurs aux `L164`, `L165`, DEC-076) ; registre des couches à jour ; contrôle « attribut 99 contre 11 » : voir plus bas
- [x] Sonde du `L08c` rejouée : au moins 95 % de courses gagnées à 0-1 m (98,0 %)
- [x] Déterminisme, suite complète, durée réelle relevée

## Comments

- 17/12/2026, Claude : créé sur l'avis de Fred (niveau 3) après la sonde d'entrée du `L08c` (DEC-075).

**17/12/2026, étape 1, inventaire (lecture du code, sans code moteur) :** six estimations du temps qu'il faut à un joueur pour atteindre un point, aux biais opposés :
1. `defense.arrival_time_s` : distance / vitesse atteignable (`L08a`) + τ d'Acceleration ajouté en entier ; sans élan. Lue par le choix du presseur (`_press_pool`, l. 589-591 ; presseur l. 652, 666), le titulaire (`_keep`, l. 600), la couverture (l. 693), la zone de surface (l. 733), les compensations (l. 838-922), le premier au ballon libre (`cerveau.py` l. 147), la sortie du gardien (`gardien.py` l. 312-336).
2. `movement.reach_in_m` : élan vers le point, montée exacte (`distance_covered_m`), vitesse de pointe de Pace (sans énergie). Lue par l'attaquant de surface qui arrive (`decision._arriving_spot`).
3. `decision.race_arrival_s` (avec `_time_to_cover_s`, inversion exacte de `distance_covered_m`) : élan gardé pendant `REACTION_S`, puis montée exacte, Pace sans énergie. Lue par la course à la passe en profondeur (lot `L40a`).
4. `decision.arrival_s` : élan gardé pendant `REACTION_S`, puis distance / vitesse de pointe, sans montée en vitesse (commentaire « ponytail » dans le code). Lue par le point libre de la conduite (`free_point`, l. 981 et 1086).
5. `occasion._arrival_s` : (distance − `TOUCH_M`) / vitesse de pointe, sans montée ni réaction. Lue par la chance de toucher un ballon libre (`reach_probability`).
6. `anticipation.py` (l. 68, 87, 132) : distance / vitesse de pointe. Lue par l'interception et le point de rencontre.

Écart chiffré (vitesse de pointe 8 m/s, τ = 1,2 s ; secondes) :

| distance | (1) `arrival_time_s` | exact, arrêté | exact, lancé à 5 m/s | distance / pointe (4, 5, 6) |
|---|---|---|---|---|
| 0,5 m | 1,26 | 0,41 | 0,10 | 0,06 |
| 1 m | 1,32 | 0,59 | 0,19 | 0,12 |
| 2 m | 1,45 | 0,87 | 0,37 | 0,25 |
| 3 m | 1,57 | 1,09 | 0,54 | 0,38 |
| 5 m | 1,82 | 1,47 | 0,85 | 0,62 |
| 10 m | 2,45 | 2,27 | 1,58 | 1,25 |
| 20 m | 3,70 | 3,64 | 2,91 | 2,50 |
| 40 m | 6,20 | 6,19 | 5,45 | 5,00 |

Lecture : (1) rejoint le départ arrêté exact au-delà d'environ 20 m mais compte 0,5 à 0,85 s de trop à courte distance, et ignore l'élan (jusqu'à environ 1 s) : la défense se croit lente de près. (4), (5), (6) font l'inverse pour un joueur arrêté (0,3 à 0,5 s de moins à courte distance) : l'adversaire vu par le porteur et le joueur qui va au ballon se croient plus rapides qu'ils ne sont. Un même fait, six couches. Périmètre à trancher (avis de Fred, puis propriétaire) avant le code.

**17/12/2026, périmètre (avis de Fred, niveau 3 ; DEC-076) :** une fonction publique de `movement.py` (élan vers le point, vitesse atteignable, montée exacte, délai passé par l'appelant) ; seuls `defense.arrival_time_s` et ses lecteurs (gardien compris) y passent ici ; inversion de `decision._time_to_cover_s` déplacée (passe en profondeur identique) ; aucune marge retouchée ; autres lecteurs aux `L164` (phase 2) et `L165` (phase 4). Décision du propriétaire : « GO, calcul unique pour la défense et le gardien d'abord » **Nouvelle estimation : ≈ 4 h** (analyse 40 min, diagnostic 60 min faits ; correction 50 min, tests 45 min, intégration et séries 45 min), confiance faible.

**Critères de l'étape 2 (posés avant la série, DEC-076) :**
- Instrument (tests) : 0 à distance nulle (ou le délai) ; égale l'inversion de `distance_covered_m` à 1 ms près de 0 à 40 m, à 0 et 5 m/s ; croît avec la distance, décroît avec l'élan, l'énergie et Acceleration ; à 40 m arrêté, à moins de 0,05 s de l'ancien calcul ; passe en profondeur identique au bit près.
- Arrêt : (a) sonde du `L08c` rejouée, au moins 95 % de courses gagnées à 0-1 m ; (b) changements de presseur par minute de pressing au plus + 10 % ; (c) porte 1 (`L142`) sans dégradation ; (d) durée d'un match au plus + 5 %.
- Témoins : sorties du gardien sur ballon libre, taille du groupe de presseurs, buts, tirs, face-à-face (± 5 %).
- Classification : systémique ; échec d'un critère d'arrêt -> arrêt et retour au propriétaire, sans seconde version.

**17/12/2026, critère (c) précisé avant la comparaison** (contrat de la porte 1 pas encore écrit, `L142` ; liste déclarée avant la lecture de `bench_series --comparer`, préfixes passés à `--criteres`) : compacité autour du ballon ; hauteur du bloc sans ballon ; largeur sans ballon ; écart ligne-ballon sans ballon ; suivi du ballon par le bloc (pentes) ; couverture du presseur ; pressings suivis d'une récupération en 5 s ; pressings par match. « Sans dégradation » : aucun écart significatif dans le sens d'une moins bonne structure au-delà de ± 5 %. Témoins (règle 4) : buts par match, tirs par équipe, face-à-face, contre-pressings par match.

**17/12/2026, mesures avant/après (100 matchs appariés, graines 0 à 99, PC, 18 processus ; avant : copie `C:\simulafoot-series\L163-avant` = `dee2d20` ; après : `dee2d20` + diff du `L163`) :** fichiers `.scratch/v2-realisme/mesures/L163-avant-100.*`, `L163-apres-100.*`, `L163-sonde-avant-100.*`, `L163-sonde-apres-100.*`, `L163-comparaison.log`.
- (a) ✅ courses gagnées à 0-1 m de son point 72,3 % -> 98,1 % [97,8 ; 98,3] (seuil 95 %) ; 1-3 m 52,7 -> 93,3 % ; 3-6 m 20,9 -> 77,3 % ; plus de 6 m 0,1 -> 6,9 % ; toutes courses 8,7 -> 26,6 %.
- (b) ✅ changements de presseur par minute de pressing 5,73 ± 0,09 -> 5,60 ± 0,08 (− 2,3 %).
- (c) ✅ aucune dégradation : compacité autour du ballon + 0,2 %, hauteur du bloc sans ballon − 0,3 %, largeur sans ballon + 0,2 %, écart ligne-ballon + 1,4 % (bruit), suivi du ballon en largeur + 0,6 % (significatif, sens d'un meilleur suivi), en longueur + 0,3 %, couverture du presseur + 0,2 %, pressings suivis d'une récupération en 5 s + 0,3 %, pressings par match + 0,1 %.
- (d) ❌ durée d'un match 143,0 -> 155,8 s (+ 8,9 %, seuil + 5 %), mêmes conditions (18 processus, à la suite) : coût de l'inversion par bissection (environ 4 µs par appel), appelée à chaque pas par les compensations, la couverture et le pressing.
- Témoins : buts + 5,5 % [− 6,4 ; + 17,3] ; tirs par équipe − 1,7 % ; face-à-face par match + 1,4 %, tirs en face-à-face − 1,6 % ; contre-pressings + 0,2 % ; groupe de candidats au pressing 2,72 -> 2,93 (+ 7,7 %, sens inverse de l'attendu de Fred) ; gardien : sorties par match − 8,5 % [− 18,3 ; + 1,4], sorties hors de sa surface − 43,2 % (significatif), point visé de la sortie − 16,8 % plus près de son but, demi-tours en sortie 0,22 -> 0,58 par match, 3,3 % -> 8,9 % des sorties (chiffres corrigés à la clôture, réserve A1 ; suivi au `L166`) (+ 141 %, significatif) ; indicateur « courses gagnantes masquées » − 24 % (il lit `defense.arrival_time_s` : changement de définition, réserve A2 du `L08a`).
- Critère d'arrêt (d) manqué : arrêt et retour au propriétaire (DEC-076), sans seconde version.

**17/12/2026, décision du propriétaire sur (d) :** « GO, remplace la méthode de calcul et remesure » (choix de méthode classé niveau 1 par Fred dans DEC-076 : « la formule exacte est un choix de niveau 1 ») : `movement.time_to_cover_s` passe de la bissection (30 itérations, environ 4,1 µs par appel) à la méthode de Newton, monotone, départ d'un majorant (v0 ≤ vmax, convexe) ou d'un minorant (v0 > vmax, concave) ; 0,57 µs par appel ; même résultat à moins d'une microseconde (test ; la passe en profondeur n'est plus identique au bit près, à moins d'1 µs). Aucun changement de comportement visé.

**17/12/2026, remesure (100 matchs appariés, graines 0 à 99, PC ; `L163-apres2-100.*`, `L163-sonde-apres2-100.*`) contre la même série « avant » :**
- (a) ✅ 0-1 m : 72,3 % -> 98,0 % [97,7 ; 98,3] ; 1-3 m : 52,7 -> 92,9 %.
- (b) ✅ changements de presseur par minute de pressing 5,73 -> 5,55 ± 0,09.
- (c) ✅ compacité + 0,2 %, hauteur du bloc sans ballon + 0,4 %, largeur + 0,1 %, écart ligne-ballon + 1,8 % [− 0,1 ; + 3,8], suivi en largeur + 0,2 %, en longueur − 0,0 %, couverture du presseur − 0,5 %, pressings suivis d'une récupération + 0,7 %, pressings par match + 0,0 % : aucun écart significatif.
- (d) ✅ durée d'un match 143,0 -> 146,0 s (+ 2,1 %).
- Témoins : buts − 1,5 % [− 12,7 ; + 9,6] ; tirs par équipe − 3,7 % [− 8,0 ; + 0,5] ; face-à-face par match − 2,2 % ; tirs en face-à-face − 5,6 % [− 18,3 ; + 7,1] ; contre-pressings + 0,6 % ; groupe de candidats au pressing 2,72 -> 2,93 ; gardien : sorties par match − 1,4 %, sorties hors de sa surface − 20,8 % [− 48,5 ; + 6,9], **demi-tours en sortie 0,22 -> 0,58 par match, 3,3 % -> 8,9 % des sorties (+ 164 %, significatif ; chiffres corrigés à la clôture, réserve A1 de l'expert ; suivi au `L166`)** : à relire à la porte 1 et dans la phase 3 (gardien), sans réglage ici.

**17/12/2026, vérifications :** suite complète (PC, 18 processus, 5 min 50) : **4 513 passés, 5 ignorés** (4 502 + 11 tests du `L163` ; deux tests des compensations corrigés dans leur mise en scène, qui plaçait le milieu par l'ancienne formule (durée − τ) × pointe, sans changer ce qu'ils vérifient) ; déterminisme : trois matchs joués deux fois, mêmes empreintes (`L163-determinisme-1.json`, `-2.json`).

**Fichiers :** `v2engine/movement.py` (`time_to_cover_s`, `time_to_reach_s`), `v2engine/defense.py` (`arrival_time_s` lit le calcul commun), `v2engine/decision.py` (inversion déplacée), `tests/test_v2engine_temps_arrivee.py` (11 tests), `tests/test_v2engine_compensations.py` (mise en scène), `scripts/sonde_courses_pressing.py` (sonde, lecture seule), `docs/REGISTRE_COUCHES_V2.md`, `docs/CARTE_ATTRIBUTS_V2.md`, `docs/DECISION_LOG.md` (DEC-073 à DEC-076).

**Durée réelle :** ≈ 3 h 10 de travail effectif (diagnostic 1 h, correction et tests 1 h 10, mesures et lecture 1 h), contre ≈ 4 h estimées (− 21 %). Hors compte : la sonde d'entrée du `L08c` (≈ 45 min, rattachée au `L08c`). Temps machine : deux séries « après » (la première a manqué (d), refaite avec la méthode de Newton), deux sondes de 100 matchs, deux suites complètes.

**17/12/2026, contrôle « attribut 99 contre 11 » (32 graines, PC) :** vert sur la base `dee2d20` (`L163-99-contre-11-base.log`, 2 passés, 18 min), rouge avec le `L163` (`L163-99-contre-11.log`, 19 min) : (1) paire non déclarée Off the Ball + Pace, cible de « se démarquer », 1 cas (graine 26, instant 19, Matthis Abline) ; (2) ligne Jumping Reach + Taille (`think.cible`, « venir au ballon ») plus employée par l'échantillon. Fred (niveau 3) : pas de clôture avant M1 (trace) et M2 (scène dédiée, DEC-037) ; propriétaire : « GO, lance la trace M1 et la scène M2 ».

**M1 (trace, hors dépôt ; `L163-trace-M1.log`) :** Abline (BU, équipe à l'extérieur), rejoué aux quatre profils (Pace, Off the Ball) ∈ {11, 99}². Situation perçue, lignes du bloc, place de référence, attaque de surface : identiques. Aucune lecture de Pace d'Abline dans `think`. Premier écart : `defense.update` de l'équipe adverse, qui lit le temps d'arrivée d'Abline (`arrival_time_s(attaquant, place)`, `_leaves_uncovered`, defense.py:840, appelé aux lignes 652 et 756) pour juger si un défenseur central peut sortir sans laisser son trou à l'attaquant. Pace 99 : affectations adverses changées (Diomandé passe de presseur à marqueur d'Abline, Dioussé presse, une compensation disparaît) ; la cible de l'appel change avec elles (elle s'écarte de son nouveau marqueur). Off the Ball agit ensuite sur la même cible (l'espace choisi). Classement **(a)** de Fred : l'écart naît de l'état de la défense adverse, qui lit la vitesse de l'attaquant comme une menace ; pas de seconde lecture de Pace par le joueur. Chemin antérieur au `L163` (l'ancienne formule lisait déjà Pace par la vitesse atteignable) ; le `L163` change les temps d'arrivée, donc les instants où un seuil bascule. Déclaration : décision datée du propriétaire.

**M2 (scène dédiée, `RARE_SCENES`, test seul) :** centre de coup de pied arrêté vers « R », ballon au sommet de sa trajectoire à 5,6 m ; le premier point du vol sous son plafond (taille + détente) se déplace avec l'une et l'autre ; Jumping Reach et Taille neutralisées (note moyenne ; taille médiane du poste, nouvelle branche de `_neutralized`) : la paire disparaît. Test de la scène : 2 passés. Constat en passant (défaut existant, hors du `L163`) : dans `anticipation.aerial_attack`, l'instant exact où le ballon repasse sous le plafond est rejeté par un arrondi (hauteur calculée à 4e-16 m au-dessus du plafond), et le point tombe sur la grille de 0,1 s : la taille et la détente n'agissent que par sauts, ce qui rend la ligne rare.

**17/12/2026, déclaration et vérifications finales :** propriétaire : « go pour déclarer » ; ligne Off the Ball + Pace ajoutée à la table des paires de `docs/CARTE_ATTRIBUTS_V2.md` (chemin nommé), DEC-077 au journal. Contrôle complet « attribut 99 contre 11 » (32 graines, PC) : **2 passés** (24 min, `L163-99-contre-11-final.log`). Suite complète (PC, 18 processus, 7 min 02) : **4 514 passés, 5 ignorés** (+ 1 : la scène rare Jumping Reach + Taille). Fichier de test ajouté au diff : `tests/test_attribut_99_contre_11.py` (scène `_cross_to_receiver`, mutation de la taille). Durée réelle révisée : ≈ 4 h 30 (+ 1 h 20 pour le contrôle, la trace M1 et la scène M2), contre ≈ 4 h estimées (+ 12 %).
- 17/12/2026, clôture (`/valider-ticket-simulafoot`, passage 1) : expert `APPROVED_WITH_RESERVATIONS` ; QC `VALIDÉ` ; décision de clôture : voir journal. Réserve A1 (demi-tours du gardien en sortie en hausse, 0,22 -> 0,58 par match, chiffres mal reportés dans le ticket ; correction des chiffres et suivi nommé avec diagnostic de cause) acceptée par le propriétaire : « GO, j'accepte la réserve A1, clôture le L163 » ; chiffres corrigés, `L166` créé en fin de phase 1, avant `L142`. Facultatifs : A2 (comparaison de la seconde série archivée, `L163-comparaison-2.log`) ; A3 (freinage et demi-tour d'un joueur lancé dans le mauvais sens, ignorés par `time_to_reach_s` : noté aux `L164` et `L165`) ; A4 (arrondi de `anticipation.aerial_attack` : `L167` créé en fin de phase 4, avant `L144`). Le QC signale aussi le groupe de candidats au pressing 2,72 -> 2,93 (à relire à la porte 1). Classé systémique : fusion après la porte 1 (`L142`).
