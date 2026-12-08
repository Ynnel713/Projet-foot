# L40a: Passe en profondeur, timing selon Passing et Vision, retrait reconnu

**Découpé du lot `L40` le 08/12/2026** (estimation du lot au-delà de 4 h ; décision du propriétaire du 08/12/2026, « GO » sur la proposition en trois tickets). Détail d'origine : `32a-passes-en-retrait-et-en-profondeur.md`.

**What to build :**

1. **Passe en profondeur vers un appel** : quand un coéquipier fait un appel dans le dos (ticket 16, appel en arc 09i), le porteur peut viser le point où le coureur arrive derrière la ligne (là où il est dans sa course au moment où le ballon y arrive), et non plus ses pieds. Il doit voir l'appel (Vision, courbe de la passe clé, un tirage par coureur et par décision, comme le centre vers un coureur lancé du 43g). Conditions : au moins `THROUGH_SPACE_M` d'espace entre ce point et le gardien ou la ligne de but ; le coureur y arrive au moins `THROUGH_RACE_MARGIN_S` avant le défenseur le plus proche.
2. **Timing (Vision, Passing, Decisions)** : le passeur lit le départ de l'appel avec un retard de lecture (contexte « timing de la passe en profondeur ») : il juge la course et la ligne du hors-jeu sur la position du coureur d'il y a ce retard, jamais sur le futur exact. Une passe partie trop tard se paie : **le coureur est déjà au-delà de la ligne au départ du ballon et l'arbitre siffle hors-jeu** (une demi-seconde de retard suffit à un coureur lancé à 8 m/s pour gagner 4 m), ou l'intervalle s'est refermé et la passe est coupée. Une passe ne part jamais avant le départ de l'appel (ce cas est la passe d'anticipation du `L40b`).
3. **Précision et dosage selon Passing** (sans constante nouvelle) : loi d'écart du L38a (trop court : défenseur ; trop long : gardien) et dosage dans la course (`dosage_quality`).
4. **Passe en retrait reconnue** : identifiée dans la décision et le journal (receveur plus près de son but d'au moins `BACKWARD_PASS_M`), tracée ; test de scène : plus fréquente sous pression à l'avant. Pas de mécanique nouvelle sauf si le test montre un manque.

**Constantes (proposées par Claude, validées par le propriétaire le 08/12/2026 ; chiffres réels non trouvés) :**

- `THROUGH_SPACE_M` = 8 m ; `THROUGH_RACE_MARGIN_S` = 0,3 s.
- Contexte « timing de la passe en profondeur » : Vision 0,4, Passing 0,3, Decisions 0,3 ; retard de lecture 0,5 s à 11, 0,25 s à 55, 0,05 s à 99 (linéaire par morceaux).

**Attributs :** Vision (voir l'appel, timing), Passing (exécution, dosage, timing), Decisions (choisir, timing), Flair (goût du risque déjà branché sur les passes qui font gagner 15 m) ; contexte pondéré du registre, sans double comptage (`docs/CARTE_ATTRIBUTS_V2.md`).

**Blocked by :** aucun (`L38` livré).

**Bloque :** `L40b`, `L40c`.

**Status:** livré (08/12/2026), validé expert + QC

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 45 min |
| Développement | 1 h 30 |
| Tests | 45 min |
| Intégration et vérifications | 30 min |
| **Total** | **3 h 30** |

Confiance : faible. Hypothèses : l'appel dans le dos (16, 09i) donne un point de course exploitable ; le retrait n'a besoin que d'être tracé. Temps machine à part : séries avant et après de 100 matchs (≈ 10 min chacune, PC), suite complète (≈ 2 à 3 min, deux fois).

## Acceptance criteria

- [x] Test de scène : la passe en profondeur suit un appel avec de l'espace derrière la ligne ; sans espace (moins de 8 m) ou course perdue, elle n'est pas proposée (`tests/test_v2engine_passe_profondeur.py`)
- [x] Test de scène : à scène égale, un passeur au timing faible (contexte à 11) met le coureur hors-jeu plus souvent qu'un passeur à 99 (coureur 1,5 m au-delà de la ligne : servi à 11, pas à 99)
- [x] Test de scène : la passe en retrait est plus fréquente sous pression à l'avant (plus de 15 points d'écart)
- [x] En match (100 matchs, PC) : passes en profondeur 1,24 % → 2,07 % des passes (au-dessus de 1,2 %) ; hors-jeu 3,84 → 4,54 par match (entre 3 et 6) ; buts + 0,30 ± 0,64 par match (bruit)
- [ ] Par tranche de note du passeur : réussite en hausse nette, au moins 15 points entre la tranche basse et la haute — **non tenu**, réserve acceptée par le propriétaire (« Clore L40a, ticket à part », 08/12/2026) ; suivi au `v2-realisme/L93` (voir Comments)
- [x] Chaque type tracé et affiché à l'écran (journal : `passe en profondeur`, `passe en retrait` ; intention du receveur)
- [x] Déterminisme à graine fixée (deux exécutions, PC, empreintes identiques) ; suite complète passée (4 288 passés, 5 ignorés, PC) ; V1 inchangée
- [x] Code moteur du lot : 400 lignes au plus

## Comments

**08/12/2026, implémentation (session principale).**

- Point visé (`decision.through_spot`) : premier point de la course du coureur (lue avec le retard du timing), mètre par mètre jusqu'à 40 m (`THROUGH_SEARCH_M`, constante de calcul), où le ballon arrive avec lui ou avant lui. Écart au plan constaté au test de scène et corrigé sans constante produit : dosée comme une passe dans les pieds (6 m/s à l'arrivée), la passe était dépassée par un coureur lancé à 8 m/s et ne le rattrapait qu'au but ; elle est frappée pour arriver à la vitesse du coureur plus `IDEAL_ARRIVAL_MPS`, la même vitesse relative qu'une passe idéale à un joueur arrêté (`possession.pass_launch`, paramètre `arrival_mps`). Scène : rejoint 15 m derrière la ligne, contrôle à 97 %, comme une passe idéale.
- Course : `decision.race_arrival_s`, élan pendant le temps de réaction puis montée en vitesse intégrée (Pace, Acceleration), comme le coureur (`movement.reach_in_m`) ; `arrival_s` (vitesse max dès le départ) faisait gagner tout défenseur arrêté à hauteur du coureur. Déclarée avec `defense.arrival_time_s` parmi les cumuls hors registre (R5).
- Timing : contexte « timing de la passe en profondeur » (`contextes.TIMING_DE_LA_PROFONDEUR`) ; la position du coureur lue est sa position moins sa vitesse fois le retard ; l'arbitre juge au départ sur les vraies positions (inchangé). Vision quitte la liste de transition (second contexte).
- Précision : la loi d'écart du L38a (Passing) s'applique au point visé (immobile : pas de dosage « dans la course » à ajouter, le point est déjà dans la course).
- Retrait : journal `passe en retrait` (receveur au moins `defense.BACKWARD_PASS_M` plus bas que le passeur) ; test de scène sous pression : la décision de valeur suffit, pas de mécanique nouvelle.
- Écran : précision `passe en profondeur` / `passe en retrait` dans le journal des événements (API) ; intention du receveur « passe en profondeur dans sa course, il file vers le ballon » (panneau d'intention).

**08/12/2026, facteur d'imprécision de la passe dans la course (décision du propriétaire, « Facteur 1,5 et remesure »).** `possession.THROUGH_ERROR_FACTOR` = 1,5 : écarts de direction et de longueur de la loi du L38a multipliés pour une passe en profondeur (servir un coureur lancé est plus dur qu'une passe dans les pieds). Test de scène ajouté.

**08/12/2026, mesures (PC).**

- Série « avant » (`8e32f0c`, worktree de base) et « après » (facteur 1,5) de 100 matchs : `mesures/L40a-avant-100.json`, `mesures/L40a-apres-100b.json`, comparaison `mesures/L40a-comparaison-b.log`. Passes en profondeur 1,24 % → 2,07 % (9,25 jouées par match, issue : 59 % gardées, 39 % perdues, 2 % hors-jeu) ; hors-jeu + 0,70 ± 0,46 par match ; buts + 0,30 ± 0,64 (bruit) ; tirs par équipe + 0,17 (bruit) ; xG neutre + 0,40 par match ; passes par match − 14,5 ; passes réussies − 0,27 point ; 7,7 % des tirs viennent d'une passe en profondeur. Passes en retrait : 43 % des passes au journal (à revoir au `L80`).
- Par tranche de Passing (série) : gardées 64,7 % sous 50 (n = 17), 58,4 % de 50 à 70, 59,9 % au-dessus de 70 ; sans facteur : 58,8 / 58,1 / 62,5 %. La série ne peut pas trancher : presque tous les passeurs de Ligue 1 sont entre 60 et 80.
- Matchs miroirs Passing 99 / 11 (100 matchs, relevé à part, l'indicateur de la série lisant la note de la fiche et non la note forcée) : passes en profondeur tentées 463 / 256 ; gardées 61 / 57 % ; interceptées aussitôt 13 / 18 % ; hors-jeu 2 / 3 %. Passing joue sur le volume et l'interception, peu sur l'issue à tentative égale.
- Écart de la passe (scène, 25 m) : ± 4 m en travers et ± 5 m en longueur à 11, ± 1 m à 99 ; dans l'espace derrière la ligne, le coureur rattrape presque toujours la passe imprécise.
- Déterminisme : `mesures/L40a-empreintes.py`, deux exécutions identiques (`L40a-empreintes-3.txt`, `-4.txt`).

**08/12/2026, diagnostic des ballons qui sortent (remarque du propriétaire : touches et sorties de but très rares à l'écran).** 100 matchs (PC) : 7,5 touches, 4,5 corners, 16,4 sorties de but par match (réel : environ 40 à 45, 10, 16 à 18 ; 14,5 sorties de but viennent de tirs). Relevé de 19 matchs : les touches viennent surtout de passes ratées (4,7 par match) et de contres (1,5). Le freinage du ballon (1,2 m/s² au sol) n'est pas en cause. Causes dans le code : tacle gagné toujours en possession propre, ballon arrêté (`match.py`, tacle gagné : traité par le lot `v2-realisme/L22`, ticket `11u`) ; interception presque toujours contrôlée proprement (160 passes interceptées par match) ; aucun dégagement du pied (seul le dégagement de la tête existe). Ces deux derniers points et la remesure de l'écart de Passing sur les passes en profondeur : lot `v2-realisme/L93` (décision du propriétaire, « Clore L40a, ticket à part », 08/12/2026). Volume de passes à suivre au `L80` : 1 214 par match.

**08/12/2026, clôture (`/valider-ticket-simulafoot`, passage 1).** Expert : `APPROVED_WITH_RESERVATIONS`. Contrôle qualité : `VALIDÉ`. Décision de clôture : `VALIDÉ` (journal).

- Réserve A1, acceptée par le propriétaire (« Clore L40a, ticket à part », 08/12/2026) : critère d'écart de 15 points par tranche de Passing non tenu. Suivi au `v2-realisme/L93`, avec un indicateur qui lit la note effective du passeur. Piste de l'expert : le dosage (`dosage_quality`) ne joue plus sur la passe en profondeur, puisque le point visé est immobile.
- Facultatif A2 : le point visé reste figé pendant la rotation du passeur, qui sert donc en retard. Défendable footballistiquement.
- Facultatif A3 : la garde des 8 m avant la ligne de but n'est pas signée. Sans effet pratique, la course du gardien élimine le point.
- Points mineurs du contrôle qualité :
  - `THROUGH_SEARCH_M` est une constante de calcul ;
  - la chance recalculée pendant la rotation ignore `arrival_mps` et `through` (`match.py`, abandon pendant la rotation) ;
  - un test importe `_deep_runners`.
