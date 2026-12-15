# L154: Course au ballon lâché : qui l'atteint, et selon quels attributs (diagnostic)

**Status:** livré (15/12/2026), validé expert + QC (réserve A1 acceptée ; branche `claude/v2-realisme-L154`, partie du `L151` : le diagnostic mesure son code ; `main` non fusionnée, le verrou de commit refusant un commit de fusion sans clôture, `main` n'apportant aucun code moteur) ; phase 0, ajouté à la fin, avant le `L141` (règle 2) ; diagnostic, aucun code moteur.

**Origine :** `L151` (correctif, 15/12/2026), mesure M1 non tenue sur deux séries : sur une touche lâchée en conduite, l'adversaire qui atteint le ballon avant le porteur est surtout celui qui se trouve sur sa trajectoire ; l'écart de vitesse (Pace, Acceleration) n'y change presque rien (rapport 1,82 puis 1,23 au contact, IC recouvrants ; cumul 1,51). Décision du propriétaire du 15/12/2026 sur Q-L151b : « Clore, diagnostic en phase 0 (Recommandé) ».

**Ce que verra le spectateur :** aujourd'hui, un ballon qui échappe au porteur va au joueur qui se trouve sur son chemin, rapide ou lent ; le diagnostic dira si un joueur vif, qui lit le jeu, devrait le prendre plus souvent, et à quelle couche le manque appartient.

**Questions :**
- La poursuite d'un ballon libre (touche lâchée, touche longue, ballon contré) : qui y court, à quelle allure, avec quelle lecture (Anticipation, Pace, Acceleration) ; où se décide « aller au ballon » (registre des couches).
- La détection du contact (`match._touch_intercepted`, `_contacts`) est géométrique : est-ce un manque (personne ne court vers une touche lâchée) ou une conséquence voulue (fenêtre trop courte pour une course, `LOOSE_TOUCH_STRETCH` 2,0, dette au `L80`) ?
- Pourquoi les tacles ne réagissent pas à la disparition de 24 dépossessions par match (signalé par Fred, DEC-051).
- Réserve A1 de l'expert du `L151` (acceptée le 15/12/2026) : compter les contournements et crochets ratés dont le défenseur visé était au sol ou déséquilibré (il reçoit alors le ballon, alors que le tacle l'exclut) ; si ce compte n'est pas négligeable, ouvrir en phase 0 le correctif local proposé (défenseurs déséquilibrés ajoutés aux battus transmis à la décision, match.py:1183, sans constante).

**Critères (à déclarer au contrat, avant la série ; sonde `L151-sonde-mesures.py` reprise, graines 0 à 99, PC) :** à poser au lancement, avec l'avis de Fred ; aucune cible de volume.

**Interdit :** code moteur (diagnostic) ; ajouter un attribut à la détection du contact (double lecture R1).

**Classification :** diagnostic (mesure seule). **Critère d'arrêt :** à poser au contrat.

**Blocked by :** `L151`. **Bloque :** `L141`.

## Contrat (15/12/2026, déclaré avant la série)

**Avis de Fred (15/12/2026, niveau 1, appliqué)** : conception de la mesure, sans effet sur le jeu ; seuils de lecture, pas des constantes produit. Lu dans le code avant la série : `cerveau.designate_chasers` ne désigne aucun chasseur tant que `ball.holder` est renseigné ; pendant une touche lâchée le porteur reste porteur, donc personne n'est envoyé au ballon ; la mesure dit si ce manque a un effet (une course était-elle possible ?).

**Fenêtre** : de la perte tirée en conduite (`dribble_lost` vrai, action « dribble ») à la décision suivante du porteur ou à la prise par un adversaire (`_touch_intercepted`). Échantillonnée à chaque pas où le porteur garde le ballon ; « hors de portée » = ballon à plus de `RECEIVER_REACH_M` du porteur (seule situation où `_touch_intercepted` peut donner le ballon).

**Sonde** : `mesures/L154-sonde-course.py`, enveloppes rendant le résultat tel quel (`dribble_lost`, `_touch_intercepted`, `choose_action`, `resolve_tackle`, `_ball_won_at_contact`), aucun tirage ajouté ; graines 0 à 99, PC, `--processus 12`.

- **C1, fenêtre atteignable (Q2)** : part des fenêtres où au moins un adversaire de champ, depuis sa position et son état au tirage, atteindrait le ballon dans les temps : à un pas t de la fenêtre où le ballon est hors de portée du porteur, distance au ballon / `reachable_speed_mps` + `accel_tau_s` (Acceleration) + `reaction_delay_s` (Anticipation) <= t − t0. Lecture : **< 10 %** : fenêtre trop courte pour une course, contact géométrique = conséquence voulue (dette `LOOSE_TOUCH_STRETCH` au `L80`), C2 et C3 sans objet ; **>= 10 %** : C2.
- **C2, qui court (Q1)** : parmi les fenêtres atteignables, part où un adversaire de champ va vers le ballon (cosinus de sa vitesse et de la direction du ballon >= 0,7, vitesse >= 0,5 m/s ; immobile = ne va pas vers le ballon) pendant au moins la moitié des pas de la fenêtre où le ballon est hors de portée du porteur (précision du 15/12/2026, avant la série, après l'essai de neutralité : ballon au pied, presser le porteur revient à aller vers le ballon, C2 serait vrai par construction ; fenêtre sans pas hors de portée : comptée « ne court pas »). Lecture : **< 50 %** : manque de couche, la poursuite n'est pas déclenchée tant qu'un porteur existe ; place : `designate_chasers`, pas la détection du contact ; **>= 50 %** : C3.
- **C3, course gagnée contre prise réelle** : prises réelles par un adversaire / fenêtres atteignables. Lecture : **< 0,5** : course perdue ; les fenêtres atteignables non prises sont ventilées par cause (fin par la décision du porteur, adversaire théorique écarté par `_touch_intercepted` : contrôle raté, tacle raté, déséquilibré, hors-jeu ; autre).
- **C4, tacles (Q3)** : tentatives de tacle par match avant et après le `L151` (séries `L151-avant-100.json`, `L151-apres-100.json`, IC de la moyenne, sans nouvelle série) ; dans la sonde, tacles tentés pendant une fenêtre lâchée et distance ballon-porteur au tacle. Lecture : tacles sur un porteur dont le ballon est à plus de 1,5 m = cible artificielle, même cause que C2 (le porteur reste porteur) ; lecture du code de la décision de tacle (`best_placed_tackler` autour du porteur) au rapport.
- **Q4, réserve A1** : contournements et crochets ratés dont le défenseur visé est au sol (`down_until_s`) ou déséquilibré (`unsettled_until_s`) au moment où il reçoit le ballon. **Non négligeable** si >= 3 % des gestes ratés **ou** >= 0,2 par match ; alors le correctif local décrit plus haut est proposé (son ouverture reste au propriétaire).

**Classification** : diagnostic (mesure seule, aucun fichier de `v2engine/`). **Critère d'arrêt** : (1) neutralité : empreintes identiques avec et sans sonde sur 3 graines (match de 10 min), sinon arrêt et sonde corrigée sans lire les chiffres ; (2) moins de 1 500 fenêtres ou moins de 30 gestes ratés : rejeu sur les graines 100 à 199 ; (3) un IC à 95 % (bootstrap par match) qui chevauche un seuil de lecture (10 %, 50 %, 0,5, 3 %, 0,2) : rejeu sur les graines 100 à 199, lu seul, puis le propriétaire tranche ; (4) sinon, diagnostic clos dès que chaque critère a une lecture. Aucune cible de volume ; M1 du `L151` non rejoué comme critère ; `LOOSE_TOUCH_STRETCH` non varié. Suites possibles (couche de poursuite, correctif A1) : niveau 3, au propriétaire.

**Décisions de Fred** : contrat de mesure (C1 à C4, Q4, seuils de lecture, critère d'arrêt), niveau 1, appliqué (DEC-053).

## Résultats (15/12/2026, PC, sonde neutre : empreintes identiques avec et sans sonde sur les graines 0 à 2)

**Graines 0 à 99** (`mesures/L154-sonde-100.log`, 22,6 min à 12 processus) : 24,48 fenêtres par match (2 448), 9,24 gestes ratés par match (924) : échantillon suffisant.
- **C1 : 3,64 % [2,91 ; 4,32]** des fenêtres atteignables (89 / 2 448), sous 10 %, IC hors du seuil : **fenêtre trop courte pour une course, contact géométrique = conséquence voulue** (dette `LOOSE_TOUCH_STRETCH` au `L80`, déjà inscrite). 93,5 % des fenêtres finissent par la décision suivante du porteur (22,89 par match), qui rejoint son ballon avant tout adversaire ; les 1,55 prises par match viennent presque toutes (1,53) de fenêtres non atteignables à la course : l'adversaire était déjà sur la trajectoire au tirage. La position décide, pas la vitesse : cela explique M1 du `L151` (rapport 1,82 puis 1,23, IC recouvrants) sans manque de couche.
- C2 et C3 (sans objet selon C1, information) : sur les 89 fenêtres atteignables, un adversaire court vers le ballon dans 87,6 % [80,0 ; 94,3] ; 2 seulement sont prises (0,02 [0,00 ; 0,06]), toutes les autres finissent par la décision du porteur, aucune par une exclusion de `_touch_intercepted`. Toutes fenêtres : 37,8 % avec un adversaire qui court vers le ballon hors de portée du porteur. La poursuite absente (`designate_chasers` muet tant qu'un porteur existe) n'a donc presque pas d'effet : aucune couche à ouvrir.
- **C4 : tacles inchangés, attendu.** Séries du `L151` : 43,14 [41,78 ; 44,50] avant, 43,65 [42,27 ; 45,08] après (IC recouvrants). Le tacle (`best_placed_tackler` dans 1,5 m du porteur, taux selon Aggression et le temps d'exposition) est un canal indépendant de l'ancienne dépossession (tirée à la décision, `lost_carry_outcome`, double modèle du `L145`) : retirer celle-ci ne crée ni ne retire d'occasion de tacle, sinon par des possessions un peu plus longues. Tacles pendant une fenêtre lâchée : 0,40 par match (0,9 % des tacles), dont 17,5 % ballon à plus de 1,5 m du porteur (0,07 par match) ; tous tacles, ballon à plus de 1,5 m : 0,46 % (0,20 par match) : cible artificielle négligeable.
- **Q4 (réserve A1)** : 2,92 % [1,78 ; 4,06] des gestes ratés (27 / 924), 0,27 par match [0,17 ; 0,39] ; tous des défenseurs visés déséquilibrés, **aucun au sol** ; IC qui chevauchent les deux seuils : alerte, rejeu (critère d'arrêt 3).

**Rejeu de Q4, graines 100 à 199, lu seul** (`mesures/L154-sonde-100-199.log`, 29,5 min) : **1,30 % [0,55 ; 2,06]** (12 / 923), **0,12 par match [0,06 ; 0,19]**, sous les deux seuils, IC hors des seuils ; toujours aucun défenseur au sol. Information : C1 2,70 % [2,07 ; 3,36] (67 / 2 483), même lecture.

**Lecture** : aucun manque de couche sur la course au ballon lâché ; tacles inchangés expliqués ; Q4 négligeable au rejeu (cumul 0 à 199, information : 39 / 1 847 = 2,1 %, 0,195 par match), le cas visible à l'écran (défenseur au sol qui reçoit le ballon) n'apparaît jamais. Décision du propriétaire attendue sur Q4 (critère d'arrêt 3).

**Limite de C1 (réserve A1 de l'expert, acceptée le 15/12/2026)** : le temps d'arrivée de C1 part d'un adversaire arrêté et ajoute `reaction_delay_s` (0,4 à 1,0 s, délai de prise de conscience d'un changement de situation d'équipe, pas la réaction à une touche vue) ; la durée des fenêtres n'est pas relevée. C1 sous-estime donc les fenêtres atteignables, et « la position décide, pas la vitesse » n'est démontré par C1 qu'en partie. La lecture « aucune couche à ouvrir » repose aussi sur des faits qui n'en dépendent pas : porteur qui reprend son ballon dans 93,5 % des fenêtres, 37,8 % des fenêtres avec un adversaire qui court vers le ballon, aucune exclusion par `_touch_intercepted`. Au `L80`, à la reprise de `LOOSE_TOUCH_STRETCH` : C1 refait à titre d'information sans `reaction_delay_s` et depuis la vitesse courante, avec la distribution des durées de fenêtre (note ajoutée au `L80`).

**Décision du propriétaire du 15/12/2026 sur Q4** : « négligeable, pas de correctif, clôture le ticket » : la réserve A1 du `L151` est close sans correctif ; aucun ticket créé.

## Estimation

Contrat et avis de Fred 30 min ; sonde 45 ; lecture et rapport 40 ; clôture allégée 40. **Total 2 h 35**, confiance moyenne. Temps machine, hors total : sonde (environ 25 min), éventuel rejeu sur les graines 100 à 199.

**Durée** : estimée 2 h 35 ; réelle environ 2 h 05 (- 19 %). Temps machine à part : sonde 22,6 min, rejeu 29,5 min, suite complète.

## Comments
- 15/12/2026, création (session du `L151`) sur décision du propriétaire : « Clore, diagnostic en phase 0 (Recommandé) ».
- 15/12/2026, clôture (passage 1) : expert APPROVED_WITH_RESERVATIONS ; QC VALIDÉ ; clôture VALIDÉ. Réserve A1 (modèle de course de C1 prudent par construction : limite inscrite à la Lecture, C1 refait à titre d'information au `L80`) acceptée par le propriétaire : « oui, j'accepte A1, clôture le ticket ». Facultatif A2 (rotation terminée sans `choose_action`, fenêtre fermée plus tard ; effet négligeable) : non traité.
