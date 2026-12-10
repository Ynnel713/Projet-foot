# L98c: Allure de replacement selon le glissement de sa place (piste A du `L98b`)

**Origine :** `L98b` (diagnostic, 10/12/2026, 100 matchs, PC), cause n° 1 : même sans changer de rôle ni de situation pendant 5 s, le joueur sans ballon ne suit qu'une partie du glissement de sa place quand le ballon change de côté. Le replacement hors urgence est un trot fixe (`replacement_intensity`, `L108b`) vers un point immobile ; la place, elle, glisse à 4 à 6 m/s sur une passe latérale. Chiffres du `L98b` venus de scripts hors dépôt sur 6 à 10 matchs (réserve A1 de l'expert, acceptée par le propriétaire le 10/12/2026 à condition que ce ticket les mesure d'abord avec une sonde du dépôt sur 100 matchs).

**Décision du propriétaire (10/12/2026) :** piste A (« A »).

**What to build :**

1. **Mesure d'abord (réserve A1 du `L98b`)** : sonde du dépôt, moteur inchangé, 100 matchs, PC : coulissement sur 2 et 5 s dans les fenêtres sans changement de rôle ni de situation, comparé aux autres ; pour le joueur en replacement sans ballon, vitesse réelle contre allure visée, vitesse de glissement de sa place, orientation de sa course. Si les chiffres ne confirment pas la cause n° 1, arrêt et retour au propriétaire avant le code.
2. **Correction** : le joueur sans ballon qui rejoint sa place la lit comme une cible qui bouge (vitesse de glissement de la place, déjà gérée par le mouvement pour une cible mobile) et règle son allure pour la suivre, au lieu de trotter vers un point fixe. Il lit ce glissement avec son temps de réaction (Anticipation, déjà branché) ; son allure reste bornée par sa course sans ballon (Work Rate, déjà branché). Ni délai fixe ni constante produit nouvelle si possible ; toute constante nouvelle est proposée au propriétaire avant d'être codée.
3. **Mesure avant / après** : 100 matchs par état, mêmes graines, PC : coulissement, distance à la place, joueurs derrière le ballon après la perte, tirs, xG et buts en transition, charge et fatigue (banc).

**Attributs concernés :** Anticipation (lecture du glissement), Work Rate (borne de l'effort). Rôle de chaque attribut et règle anti double comptage : `docs/CARTE_ATTRIBUTS_V2.md`.

**Blocked by :** aucun lot ouvert.

**Lien :** `L98b` (diagnostic, réserve A1), `L98` (choix A), `L108b` (urgence du repli), `L105` (bascule homogène, piste C), `L107` (validation géométrique).

**Status:** retiré (10/12/2026), décision du propriétaire

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 20 min |
| Sonde de la réserve A1 et son test | 45 min |
| Développement | 50 min |
| Tests de scène | 40 min |
| Lecture des mesures | 45 min |
| Intégration et vérifications | 40 min |
| **Total** | **4 h** |

Confiance : moyenne (le mouvement gère déjà une cible qui bouge ; le glissement de la place se lit sans tirage ; l'effet sur la charge de course est à surveiller). Temps machine à part : une série de sonde de 100 matchs avant le code (environ 16 min, PC), puis sonde et banc avant / après (environ 16 et 10 min par état), suite complète.

## Acceptance criteria

Posés le 10/12/2026 après la décision du propriétaire (« L98c validé pour codage, pas de commit avant mesure », conditions reprises ci-dessous), avant le code. Comparaisons : 100 matchs par état, mêmes graines, PC ; état « avant » = `f8adb97` (moteur identique à `443f514`, séries du `L98` et du `L98b` réutilisées pour les sondes déjà faites).

- [x] Réserve A1 du `L98b` mesurée avec une sonde du dépôt (100 matchs, PC) : suivi en fenêtres stables et vitesse réelle contre visée ; moteur inchangé avec la sonde (empreinte), test
- [ ] Sonde étendue (montée en vitesse, arrêts et départs, dépassement de la place, oscillations, vitesse au-delà du plafond physique, dispersion entre joueurs, suivi selon Anticipation, côté faible), mesurée avant et après
- [ ] Coulissement du joueur sur 5 s : 0,25 → au moins 0,30, sans dépasser la part suivie par la place
- [ ] Montée en vitesse : vitesse 1 s après un départ en replacement en hausse ; arrêts et départs par joueur et par minute sans ballon en baisse d'au moins 15 %
- [ ] **Pas de dépassement** : part des relevés où le joueur est à plus de 1 m devant sa place (sens du glissement de la dernière seconde) en hausse de 2 points au plus ; 90e centile en hausse de 0,5 m au plus. Au-delà : arrêt et revue (condition du propriétaire)
- [ ] **Pas d'oscillation** : changements de sens latéral par joueur et par minute en hausse de 5 % au plus
- [ ] **Plafond physique** : aucune vitesse au-delà de la vitesse atteignable (Pace, fatigue) ; l'allure ne dépasse jamais la course sans ballon fixée par Work Rate
- [ ] **Variance, pas de synchronisation** : dispersion du suivi entre joueurs d'une même fenêtre pas en baisse de plus de 10 % ; suivi plus fort chez les joueurs à Anticipation haute que basse
- [ ] Distance à la place en défense placée en baisse (6,6 m) ; joueurs derrière le ballon après la perte pas en baisse ; joueurs figés pas en hausse au-delà du bruit ; côté faible : distance à la place pas en hausse
- [ ] Charge et fatigue : distance au-dessus de 19,8 km/h et sprints par joueur en hausse de moins de 5 % ; énergie en fin de match dans le bruit
- [ ] Buts, tirs et xG en transition : pas de hausse au-delà du bruit ; attaquants (appels) et pressing (déclenchements) dans le bruit
- [ ] Tests de scène : place qui glisse, le joueur la suit sans la dépasser ; place immobile, rien ne change ; Work Rate borne l'allure sans changer la vitesse physique ; Anticipation retarde la lecture
- [ ] Déterminisme (deux exécutions, mêmes empreintes) ; suite complète passée ; revue expert avant commit

**Modèle (sans constante produit nouvelle) :**
- Le joueur sans ballon qui rejoint sa place (`replacement`, « se replacer ») la vise comme une cible qui bouge : vitesse de glissement de sa place, lue sur l'état du ballon d'il y a son temps de réaction (`reaction_delay_s`, Anticipation, 0,4 à 1,0 s) : **Anticipation = latence de perception**.
- Il n'en tient compte que s'il est derrière sa place dans le sens du glissement, à proportion (pleinement à `ARRIVAL_M` derrière, plus du tout à sa hauteur) : pas de cible qui le tire au-delà de sa place, pas de bascule tout ou rien qui ferait osciller.
- Allure : la plus forte de son allure actuelle et de celle qui suit la place (vitesse de glissement rapportée à sa vitesse atteignable, plus la marge de rattrapage du marquage `FOLLOW_CATCH_UP`), plafonnée par sa course sans ballon (`replacement_intensity`, Work Rate) : **Work Rate = plafond d'effort**, jamais une vitesse ; la vitesse physique reste celle de `step` (Pace, Acceleration, fatigue, Agility).
- Constante technique seulement : durée de l'historique du ballon gardé par le bloc (le temps de réaction maximal, `MAX_REACTION_S`).

## Comments

*Mesure de la réserve A1 du `L98b` (10/12/2026, 100 matchs, PC, `scripts/sonde_suivi_place.py`, moteur inchangé ; `mesures/L98c-suivi-avant-100.log`)* :
- Coulissement sur 5 s (équipe sans ballon, forme sans ballon) : fenêtres sans changement de rôle ni de situation 23 %, joueur 0,30 pour une place à 0,41 ; autres fenêtres 0,23 pour 0,38 ; toutes 0,25 pour 0,39. Sur 2 s : 0,19 pour 0,40 (stables, 45 %), 0,12 pour 0,38. **Chiffres du `L98b` confirmés.**
- Replacement à 3 m ou plus de sa cible, défense placée : vitesse réelle 2,85 m/s pour 4,49 visés (transition défensive : 2,76 pour 4,26). **Confirmé.** Sa place glisse en moyenne à 3,3 m/s (4,5 en transition défensive), à 4 m/s ou plus dans 31 % des relevés (7,2 m/s en moyenne dans ce cas).
- **Mais la vitesse réelle ne dépend presque pas du glissement de la place** : 2,90 m/s quand la place est immobile (moins de 1 m/s), 2,67 quand elle glisse à 4 m/s ou plus. L'écart à l'allure visée vient d'ailleurs.

*D'où vient l'écart de vitesse (scripts hors dépôt, 6 matchs, à titre d'explication)* :
- Ni l'évitement des coéquipiers (intensité gardée à 99,8 %, cible déviée de moins de 3°), ni les sauts de cible d'un pas (vitesse 2,6 à 3,0 m/s quelle que soit leur taille), ni la loi d'arrivée (plafond moyen égal à l'allure visée) ne l'expliquent ; courir de côté vers le ballon retire environ 10 % (facteur de cap 0,91).
- **La montée en vitesse au trot est lente** : pas de course seul, joueur à l'arrêt, cible fixe à 30 m, intensité 0,45 : 2,24 m/s après 1 s, 3,20 après 2 s, 3,78 après 4 s pour 3,92 visés.
- Or le replacement est fait d'arrêts et de départs : il tient sa place, s'en écarte au-delà de sa tolérance (Teamwork), y court, s'arrête à 1 m, et repart à chaque changement de rôle (13,5 par minute). Vitesse selon le temps passé dans le rôle : 2,2 m/s la première seconde, 2,8 de 1 à 2 s, 3,2 au-delà.
- Lecture : la cause n° 1 du `L98b` est confirmée dans ses chiffres ; son mécanisme est double. (a) Sur une passe latérale, la place glisse plus vite que son allure (7 m/s contre 4,5). (b) Surtout, il **court vers un point immobile** : il freine pour s'y arrêter, puis repart de zéro quand la place a bougé. Une cible qui bouge (vitesse de la place, comme le porteur qu'on presse) traite les deux : à l'arrivée, il garde la vitesse de sa place au lieu de s'arrêter.

*Essai, 10/12/2026 (100 matchs par état, mêmes graines, PC ; avant = `f8adb97` dans une copie de la base, `mesures/L98c-avant-100`, après = `L98c-apres-100` puis `L98c-apres2-100` ; comparaison `L98c-comparaison-suivi.log`)* :
- Version 1 (joueur qui rejoint sa place : cible qui bouge, lue avec son temps de réaction, allure plafonnée par Work Rate) : coulissement sur 5 s 0,25 → 0,26 (fenêtres stables 0,30 → 0,32), arrêts par joueur et par minute sans ballon 7,91 → 7,95, vitesse en replacement 2,85 → 2,90 m/s pour 4,49 → 4,54 visés, dépassement (plus de 1 m devant sa place) 14,3 → 14,4 %, 90e centile 2,20 → 2,25 m, changements de sens latéral 4,83 → 5,05 (+ 4,6 %).
- Origine des arrêts (6 matchs, hors dépôt) : 40 % en « se replacer » (petits sauts d'un mètre du point tenu), 36 % en « tenir sa place ».
- Version 2 (en plus, le joueur qui tient sa place glisse en continu avec son point tenu, `Bloc.held_point`) : coulissement 0,26, arrêts 7,89, départs 8,21, montée en vitesse 2,09 → 2,14 m/s à + 1 s, dépassement 14,5 %, 90e centile 2,25 m, **changements de sens latéral 4,83 → 5,11 (+ 5,8 %, au-delà de la borne de 5 %)** ; pas au-delà de la vitesse atteignable 11 → 19 sur 122 millions (déjà présents avant, négligeables) ; variance : dispersion entre joueurs inchangée (0,46), suivi selon Anticipation 0,25 / 0,27 / 0,27.
- Tests de scène : en scène isolée, le joueur colle mieux à une place qui glisse (retard moyen 4,3 → 3,4 m à 4 m/s), sans dépassement ; en match, l'effet est noyé : les arrêts et départs (environ 8 par minute) ne viennent pas d'une place qui glisse plus vite que lui.
- **Critères non atteints** : coulissement (0,26 pour 0,30), arrêts et départs (- 0,3 % pour - 15 %), oscillation hors borne en version 2. Respectés : pas de dépassement, plafond physique, Work Rate en plafond d'effort seulement, variance.
- Lecture : la piste A traite un défaut réel mais secondaire ; les arrêts et départs ont une autre origine, dans l'enchaînement des couches du déplacement sans ballon (tolérance de Teamwork, point tenu, erreur de Positioning tirée toutes les 5 s, changements de rôle) : c'est l'objet du `L112`. Arrêt avant les autres séries, sans commit, décision au propriétaire.

*Retrait (10/12/2026)* : décision du propriétaire, « Oui passe au l112 qui devra nous apporter des réponses car là on avance peu ». Moteur ramené à `f8adb97` (`bloc.py`, `cerveau.py`, `defense.py` et les tests de scène de l'essai retirés). Gardés : la sonde `scripts/sonde_suivi_place.py` et son test `tests/test_sonde_suivi_place.py` (moteur inchangé), qui servent au `L112` et sont commités avec lui. Suite : `L112` (audit du déplacement sans ballon).
- Durée : environ 2 h 45 de travail effectif pour 5 h estimées (arrêt avant les séries de la sonde du bloc, des bascules et du banc, avant la suite complète et la clôture).
