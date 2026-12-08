# L40b: Passe d'anticipation, entente passeur-receveur et mésententes

**Découpé du lot `L40` le 08/12/2026** (demande du propriétaire du 08/12/2026 : « une passe en profondeur peut partir sans qu'il y ait forcément eu d'appel : mésentente passeur / receveur ; les fortes équipes sont coordonnées et se connaissent parfaitement »).

**What to build :**

1. **Passe d'anticipation** : le porteur joue dans l'espace derrière la ligne (au moins `THROUGH_SPACE_M`) vers un coéquipier près de la ligne, **avant** que son appel démarre, en pariant qu'il va partir.
2. **Lecture du receveur** : au départ du ballon, un tirage décide s'il lit l'intention. Lue : il part à la seconde où le ballon part. Non lue (**mésentente**) : il attendait dans les pieds, réagit avec son délai de réaction plus `MISREAD_TURN_S` ; le ballon file vers le défenseur ou le gardien.
3. **Entente du duo** : note d'entente = 0,6 × lecture du receveur (contexte « lire l'intention du passeur » : Anticipation 0,4, Off the Ball 0,4, Teamwork 0,2) + 0,4 × automatismes d'équipe (moyenne du même contexte sur les joueurs de champ) + `NEIGHBOUR_BONUS` pour les postes voisins (latéral et ailier du même côté, meneur et avant-centre, deux milieux axiaux) ; chance de lire 25 % à 11, 55 % à 55, 85 % à 99 (linéaire).
4. **Le passeur connaît ses partenaires** : la valeur de l'option lit la chance que la passe soit lue, perçue avec l'erreur de Decisions déjà en place.
5. **Mésententes tracées** (passe d'anticipation non lue, et appel servi dans les pieds par un passeur au timing en retard, `L40a`), affichées à l'écran.

**Constantes (proposées par Claude, validées par le propriétaire le 08/12/2026 ; chiffres réels non trouvés) :** `MISREAD_TURN_S` = 0,5 s ; `NEIGHBOUR_BONUS` = 8 points ; poids et courbe ci-dessus.

**Courbe de lecture remplacée au lancement (décision du propriétaire du 08/12/2026, « Courbe plus raide ») :** 20 % à 45, 85 % à 80, linéaire, bornée entre 10 et 95 % (`entente.read_probability`, `READ_BOUNDS`). La courbe d'origine (25 % à 11, 55 % à 55, 85 % à 99) ne séparait pas les équipes de Ligue 1, dont les automatismes vont de 54 à 76 (56 % contre 66 % de passes lues). Critère de mésentente jugé par passe d'anticipation (part non lue), le volume restant libre.

**Constantes ajoutées au lancement (proposées par Claude, validées par délégation du propriétaire, « Considéré que je valide automatiquement tes recommandations », 07/12/2026 ; chiffres réels non trouvés) :** `decision.ANTICIPATION_LINE_M` = 5 m (coéquipier « près de la ligne », à 5 m ou moins de la ligne du hors-jeu perçue) ; cibles limitées aux joueurs offensifs (`LONG_BALL_POSTES`) ; le passeur doit voir l'espace (Vision, courbe de la passe clé, un tirage par coéquipier, comme l'appel du `L40a`). Données de cohésion d'équipe : aucune dans la base (attributs FMInside seuls).

**Hors périmètre :** entente qui grandit pendant le match (un duo qui réussit plusieurs combinaisons se trouve mieux ensuite) : ticket à part, plus tard.

**Blocked by :** `L40a`.

**Status:** livré (08/12/2026), validé expert + QC

## Estimation

Analyse 30 min, développement 1 h 15, tests 30 min, intégration et vérifications 15 min : **2 h 30**. Confiance faible. Temps machine à part : série après de 100 matchs, suite complète.

**Au lancement (08/12/2026) :** analyse 30 min, développement 1 h 15, tests 30 min, intégration et mesures 30 min, **2 h 45**, confiance faible. **Réel :** environ 3 h 30 (analyse 30 min, développement et réglages 1 h 30, tests 30 min, mesures, diagnostic et documentation 1 h ; non chronométré, estimé d'après l'horodatage), + 27 %. Temps machine hors total : trois séries de 100 matchs (≈ 19 min chacune, dont une obsolète), quatre essais courts (16 matchs de 30 min), trois suites complètes (≈ 3 min 45), empreintes deux fois.

## Acceptance criteria

- [x] Test de scène : un receveur à forte entente lit la passe d'anticipation nettement plus souvent qu'un receveur à faible entente (200 tirages : moins de 30 non lues à 95, plus de 150 à 25) ; non lue, il attend le ballon dans les pieds, puis réagit (`tests/test_v2engine_entente.py`)
- [ ] En match (100 matchs, PC, `L40b-apres-100c`), tiers d'entente haut contre bas (critère par passe, décision du propriétaire) : part non lue **22 % contre 41 %**, 1,86 fois moins — **non atteint de peu** (2 visé) ; passes en profondeur gardées **47,8 % contre 46,3 %** — **non atteint** (+ 15 points visés) ; reportés au `L40d`
- [ ] Passes d'anticipation : **57 %** des passes en profondeur (11,5 par match) — **non atteint** (moins de la moitié) ; reporté au `L40d`
- [x] Mésententes tracées (journal : `passe d'anticipation non lue`, `appel servi dans les pieds` ; lue : `passe d'anticipation`) et affichées (intention du receveur : « mésentente : il attendait le ballon dans les pieds, il réagit en retard »)
- [x] Pas de coût mesuré contre la série « avant » (`L42b-3-apres-100`, même code que `main`) : buts − 0,10 ± 0,68, passes réussies − 0,28 ± 0,31 point, pertes − 1,0 ± 4,0, grosses occasions − 4,8 ± 5,2 (bruit)
- [x] Déterminisme à graine fixée (PC, deux exécutions identiques : `de982563c9ee8786`, `b12cf340cb7e94b9`, `73494e06b27582eb`) ; suite complète passée (PC, en parallèle : 4 318 passés, 5 ignorés, tests NLG) ; V1 inchangée
- [x] Code moteur du lot : 165 lignes ajoutées, dont 71 pour le nouveau `entente.py` (`decision.py`, `entente.py`, `match.py`, `cerveau.py`, `ball_state.py`, `contextes.py`), sous le plafond de 300 à 400 lignes (chiffre corrigé, réserve du contrôle qualité)

## Comments

### Clôture, passage 1 (08/12/2026)

- Expert : `APPROVED_WITH_RESERVATIONS`.
  - A1 [réserve] : la passe d'anticipation est évaluée sur une course que le receveur ne fait pas (il va au point de rencontre au lieu d'attaquer l'espace) : critères chiffrés non tenus ; correction au `L40d`, à traiter avant la calibration (`L80`).
  - A2 [réserve] : « appel servi dans les pieds » compté comme mésentente sans condition de retard du passeur (mesure seulement) ; correction au `L40d`.
  - A3, A4, A5 [facultatifs] : chiffres du `L40d` alignés (fait) ; parts par tiers à lire en agrégé, pas « par match » ; une ligne de commentaire trop longue.
- Réserves A1 et A2 acceptées par le propriétaire : « J'accepte A1 et A2 » (08/12/2026).
- Contrôle qualité : `VALIDÉ`. Réserves de forme : volume de code moteur sous-estimé (corrigé ci-dessus) ; `ball.misread` remis à zéro seulement à la passe suivante (effet borné) ; ligne de commentaire trop longue.
- Décision de clôture : `VALIDÉ` (journal).

### Rapport d'implémentation (08/12/2026, PC)

**Fait.**
- `v2engine/entente.py` (nouveau) : note d'entente du duo (`understanding_note`), automatismes d'équipe (`team_automatisms`), postes voisins, chance de lire (`read_probability`) ; contexte `contextes.LIRE_L_INTENTION` (Anticipation 0,4, Off the Ball 0,4, Teamwork 0,2), lu par la seule `entente.intention_note` (règle R1). Teamwork sort de la liste de transition (second contexte).
- `decision.evaluate_options` : option « passe d'anticipation » vers un coéquipier offensif vu, devant le porteur, à 5 m ou moins de la ligne perçue, sans appel lancé, si le passeur voit l'espace (Vision) ; point visé par `through_spot` sur son double immobile, avec `from_rest` : le ballon est dosé pour la vitesse qu'il aura au point (dosé pour un joueur arrêté, la passe arrivait toujours après les défenseurs : aucune option en scène). Valeur : chance de réussite × chance d'être lue (`_pass_option`, `read`). Pas sur coup franc.
- `match._execute` : tirage de lecture au départ du ballon (flux `PERCEPTION`) ; non lue, `BallState.misread` = (receveur, instant de réaction : délai de réaction + 0,5 s) ; journal. `cerveau.decide` : le receveur non lu attend le ballon dans les pieds jusqu'à cet instant.
- Mesure : `scripts/v2_indicators.py` et `measure_v2.report` : passes d'anticipation, mésententes, par tiers d'entente des équipes (bornes 63 et 69,5 posées sur les 18 clubs du banc, six par tiers).
- Tests : `tests/test_v2engine_entente.py` (8 cas) ; adaptés : registre des contextes, liste de transition, `test_no_through_ball_without_a_run` (la passe d'anticipation, voulue, n'est pas une passe en profondeur du L40a), `test_mesure_defense_surface` (12 → 15 min : à 12 min, le match 1 n'a plus d'épisode d'une des familles moyennées, même cause que les allongements précédents).

**Essais écartés.**
- Sans limite près de la ligne (4 matchs de 30 min) : 75 % d'anticipations parmi les passes en profondeur.
- Courbe d'origine (16 matchs de 30 min) : non lues 38 % contre 30 % selon le tiers ; décision du propriétaire : courbe plus raide.
- Receveur qui part dans l'espace quand il lit la passe (vers un point au-delà du point visé, puis le point de rencontre) : en scène, 22 passes gardées sur 36 derrière la ligne ; en match (`L40b-apres-100b`), anticipations gardées 19 à 23 %, grosses occasions − 7,6 ± 4,8, passes réussies − 0,5 point : retiré. En l'état, le receveur qui lit « vient au ballon » vers le point de rencontre, comme pour toute passe.

**Mesures (100 matchs, PC, `mesures/L40b-apres-100c.json` contre `v2-realisme/mesures/L42b-3-apres-100.json`, comparaison `mesures/L40b-comparaison-c.log`).** Passes en profondeur 9,4 → 20,2 par match (+ 10,8 ± 1,4), dont 11,5 passes d'anticipation (57 %) ; passes par match − 12,7 ; gardées 47,1 % (L40a : 59 %) ; anticipations gardées 37 % (tiers bas), 34 % (moyen), 41 % (haut) ; non lues 41 / 35 / 22 % ; tentées 2,0 / 4,7 / 9,7 par équipe et par match. Appels servis dans les pieds : 20,5 par match (tracés, hors critère : indépendants de l'entente). Coût : aucun écart significatif sur buts, passes réussies, pertes, grosses occasions, xG.

**Bilan.** La mésentente existe et dépend de l'entente du duo ; les équipes coordonnées tentent beaucoup plus la passe d'anticipation et la ratent moins souvent faute de lecture. Mais, lue ou non, elle se perd plus d'une fois sur deux : le receveur ne part pas dans l'espace, et le passeur la surestime. Réception, volume et écart de réussite : reportés au `L40d` (décision du propriétaire : « Clôt le L40b et crée le ticket de report dans la roadmap. Arrête toi ensuite », 08/12/2026).

**Points incertains.** Constantes sans chiffre réel. À voir à l'écran : un avant-centre à l'arrêt près de la ligne, servi dans l'espace, qui part (lue) ou reste planté (mésentente).

