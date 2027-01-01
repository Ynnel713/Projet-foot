# 03h: Gardiens prudents, frappes à leur vraie vitesse, attaquant qui va au but

**Status:** en cours

**Origine :** propriétaire, 31/12/2026, après un match vu à l'écran : « la prise de risque inutile des gardiens qui montent balle au pied jusque très proche de l'adversaire avant de lâcher le ballon » ; « peu de dégagements longs voir jamais » ; « attaquant tout seul face au gardien adversaire qui... Joue en retrait et perd le ballon, totalement incompréhensible » ; « Les buts sont des frappes au milieu donc les gardiens semblent faibles également et se font transpercer ».

**Ce que voit le spectateur :** le gardien contrôle et joue sur place ; seul face au but, l'attaquant tire ou avance, il ne remet presque plus en retrait ; les frappes de près sont placées, celles de loin puissantes, les têtes plus lentes ; le gardien a le temps de plonger, recule sur une frappe de loin qui le loberait, et arrête aussi les passes et centres qui filent dans son but ; un défenseur gêné près de son but dégage de première.

**Classification :** systémique. **Critère d'arrêt :** buts hors de 2,3 à 3,5 ; tirs cadrés arrêtés sous 54 % (niveau d'avant) ; ballon dans un couloir sous 28 % ; grappes au-dessus de 14 % ; milieux ou buteurs reconnus moins de 85 % sur un match, ailiers moins de 72 % ; attribut à l'envers.

**Dettes portées :** D-18 (vitesse de frappe, avancée de l'étape 4), D-71, D-159, D-164 et D-156 (avancées de l'étape 4) ; D-69 remesurée ; D-61 allégée, D-80 laissée.

**Pourquoi si large :** corriger la seule erreur de jugement portait les buts à 4,1 par match ; la cause était la frappe à 108 km/h pour tous, qui arrivait avant la réaction du gardien.

## Test de légitimité

(a) Types : tables `SHOT_SPEED_FOOT`, `SHOT_SPEED_HEAD`, `DEPTH_POINTS`, `FACE_ADVANCE_SHARE`, `FACE_DEPTH_MAX_M`, mesurées sur de vrais matchs, paramètres de loi ; `SHOT_POWER_PER_POINT`, `SHOT_SPEED_SPREAD`, `KEEPER_DIVE_MPS`, `EMPTY_GOAL_COST_PER_S`, paramètres de loi recalés ; `_RETREAT_STEP_M`, constante de calcul. (b) Aucune séquence écrite : ni score, ni minute, ni joueur visé ; les buts et la part d'arrêts ne sont codés nulle part. (c) Attributs : Long Shots règle la force des frappes du pied, Heading de la tête, Agility le plongeon, Reflexes la réaction, Pace et Acceleration le recul, Decisions et Composure l'erreur de jugement. (d) Suppression : essais ci-dessous, un levier à la fois.

## Ce que disent les vrais matchs (20 matchs SkillCorner, 2 Metrica ; `mesures/03h-reel.log`)

- Vitesse des frappes : 19 m/s en médiane au pied, 11 de la tête, contre 30 pour tous chez nous ; 22,5 m/s à 20-25 m, 26 à 25-40 m. Sous 20 m, le suivi SkillCorner lisse des vols trop courts : les valeurs viennent de Metrica (28 frappes du pied, environ 23 m/s de 10 à 17 m).
- Gardien à la frappe : 2,0 m de sa ligne pour un tireur à 8-12 m, 2,6 à 20-25, 2,8 à 25-31 ; seul face à un tireur, 2,6 puis 3,1 m. Chez nous, 5 m et plus à 28 m.
- Gardien balle au pied : il avance de 0,4 m en médiane ; de 8 m ou plus 0,8 fois par match court ; lâche hors de sa surface 4,3 fois ; l'adversaire reprend 17,6 % de ses ballons (2,9 par match court). L'objectif de 0,36 et 0,58 perte par match, promis au `03b`, était donc trois à cinq fois plus sévère que le réel : remplacé par « pas plus que le réel ».
- Dégagements : 5,5 par match court, deux sur trois juste après une récupération.

## Causes trouvées

- **Le gardien montait sans le décider** : pendant chaque contrôle, une vieille règle (`L94`) le faisait avancer jusqu'au bord de sa surface.
- **L'erreur de jugement était la même pour toutes les options**, en part de la meilleure : face au but, une passe sans intérêt gagnait parfois.
- **Un but sur six n'était pas une frappe** (6 sur 37, 12 matchs) : passes en retrait et centres qui entraient à un mètre d'un gardien sans réaction, ou passaient à travers lui après un contrôle raté.
- **Frappe de loin** : le gardien restait sur place et se faisait lober.
- D-156 : les buts « jamais jugés » retrouvés (2 sur 2) sont des frappes déviées par un défenseur ; pas un défaut.

## Essais (48 à 96 matchs chacun, GitHub ; `mesures/03h-essais.log`)

- Erreur à la mesure de chaque option, seule : meilleur choix suivi 60 → 67 %, buts 2,8 → 4,1. Dosages (moitié, erreur x 1,3, x 1,6) : 3,6 à 3,9.
- Frappes à leur vitesse, seules : buts 3,0 → 2,5, cadrés arrêtés 54 → 60 %. Les deux : 3,5.
- Prix du but vide de 0,0025 à 0,04 : sans effet tant que le gardien avançait pendant son contrôle.
- Contrôle sur place : 18 → 7 sorties par match. Prix à 0,01 : ne conduit plus du tout (0,0 contre 0,3) ; 0,0025 gardé.
- Plongeon à 4, 4,5 et 5 m/s : buts 3,5, 2,7 et 3,0 à 3,2 (± 0,35) ; 4,5 retenu : chance d'un tir propre la plus proche du réel de 8 à 20 m.
- Prix d'un but contre son camp dans la passe en retrait : écarté, il poussait un central pressé à garder le ballon (79 % dans la scène de test).

## Contenu

1. `shooting.shot_speed_mps` : vitesse de chaque frappe selon la distance, le pied ou la tête, Long Shots ou Heading, avec un écart propre à chaque frappe (12 %) ; même loi au jugement, aux contres, aux écrans, à l'arrêt et au ballon repoussé. `KEEPER_DIVE_MPS` 6 → 4,5.
2. `gardien` : profondeur et avance en face-à-face mesurées ; `match._falls_back` : il recule sur une frappe qui le loberait ; `match._stops_goal_bound` : il arrête tout ballon qui va dans son but ; contrôle raté dans sa surface : le ballon rebondit devant lui.
3. Le gardien contrôle sur place ; `decision.empty_goal_cost`, prix du but vide.
4. `decision.choose_action` : erreur en part de la valeur de chaque option, au plus celle d'avant.
5. `decision.first_time_clearance` : dégagement de première d'un défenseur gêné qui récupère près de son but.

## Série finale `fh1` : attendus et puissance, écrits avant lecture (01/01/2027)

- **Match d'ensemble**, 200 matchs et 192 autres : buts attendus 3,1 à ± 0,18 (3,07 avant) ; tirs 20 (14,5) ; centres par équipe 5,5 (5,0) ; tacles 7,5 (7,7).
- **Tirs cadrés arrêtés**, 192 matchs : 60 % à ± 2,7 (54 au `03c`, même lecteur).
- **Couloirs, grappes**, 96 matchs : 31 % à ± 1 et 10 % à ± 1,2 (28,9 et 11,2).
- **Gardien balle au pied**, 96 matchs : 7 sorties (18,1), ballons perdus au plus 2,9 (réel).
- **Seul face au but**, 96 matchs : passe en retrait au plus 5 % sous 12 m et 7 % de 12 à 20 m.
- **Reconnaissance**, 36 matchs par joueur : erreur type 5,4 à 6 points ; risque connu : les attaquants tirent plus, tous.
