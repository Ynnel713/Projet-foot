# 02: Style et attributs des joueurs, avec et sans ballon

**Status:** livré (31/12/2026), validé expert + QC

**Origine :** propriétaire, 31/12/2026 (DEC-368) : « Ce sera maintenant le respect des attributs joueurs, ce qui doit vraiment se refléter dans leur style de jeu (ex: quand je vois pedri et Bellingham je dois sentir une vraie différence meme si ce sont 2 très bons joueurs) » ; « Je pensais surtout aux attributs et au style (mezzala box to box etc » ; « continue l'étape 2 ».

**Ce que voit le spectateur :** la mezzala porte le ballon, élimine et entre dans la surface ; le meneur reste derrière et cherche la passe qui fait avancer ; le box to box court, se projette et frappe de loin ; l'ailier inversé rentre et tire ; le faux neuf décroche. Deux joueurs du même style diffèrent encore par leurs attributs.

**Classification :** systémique. **Critère d'arrêt :** un joueur caricatural (plus de deux fois le temps de ballon qu'il avait sans personnalité), un attribut à l'envers, ou des buts hors de 1,8 à 3,2 par match.

## Test de légitimité

(a) Type : `paramètre de loi`, demandé par le propriétaire (DEC-368). (b) Aucune séquence écrite : la personnalité change la valeur qu'un joueur prête à ses options, le jeu décide. (c) Sans objet. (d) Ablation (`FORCE` et `FORCE_SANS_BALLON` à 0) : à la même place, Pedri et Bellingham portent le ballon autant l'un que l'autre (10,9 et 10,8 choix par match) et passent autant : la loi générale ne les distingue pas. (e) Contradiction : aucune ; niveau et réussite restent aux lois existantes.

## Contenu

1. `v2engine/personnalite.py` : penchant de chaque joueur pour huit familles de choix (style, profil, une touche de gestes préférés) ; côté préféré en conduite ; envie d'appel et ordre d'attaque de la surface selon le style, si le joueur tient le rôle de ce style.
2. Branché dans `decision.choose_action` (valeur perçue), `off_ball.depth_run_probability`, `attaque_surface._priority` (l'ordre seul : la zone de course reste celle du poste).
3. La place selon le style reste à une seule loi, celle du bloc, inchangée. Flair reste au goût du risque seul.
4. `mesures/identite.py` : neuf joueurs, à la même place dans le FC Barcelone, contre huit adversaires ; identité et variété.

## Essai (série `id3`, 36 matchs par joueur et par dose, `mesures/id3-identite.log`)

Une première série (`id1`, `id2`) était fausse : les joueurs échangés partaient du rond central, faute de place dans la formation. Jetée ; le script refuse maintenant un joueur sans place.

| Par match court | Pedri | Bellingham | Valverde |
|---|---|---|---|
| Choix de porter le ballon, sans → avec | 10,9 → 3,0 | 10,8 → 27,7 | 5,9 → 7,0 |
| Temps dans la surface adverse (s) | 0,5 → 0,3 | 1,6 → 16,7 | 1,4 → 11,0 |
| Tirs | 0,1 → 0,1 | 0,1 → 0,6 | 0,1 → 0,5 |

Joueur reconnu à ses chiffres sur un seul match (hasard 33 %) : milieux 83 → 94 %, ailiers 72 → 81 %, buteurs 84 → 96 %. Dose forte : pas mieux reconnus, et caricature (Mbappé 154 s de ballon, Kane 1,3 tir) : écartée.

Excès de la dose normale, corrigé à la cause : Mbappé gardait le ballon 127 s par match (64 sans personnalité), parce que garder ou donner se redécide deux fois par seconde. Les penchants à garder ne comptent plus que pour 0,4 (`PART_GARDER`). Dans la surface, le goût du jeu simple ne détourne plus un finisseur du but.

**Variété** : à la dose essayée, 51 → 57 % des tirs venaient d'un dribble ; après correction, 54 % sur le moteur livré. Encore trop : c'est l'objet de l'étape 3.

## Résultat (série `id9`, moteur livré, `mesures/id9-identite.log`, `FC2-serie.log`)

Les séries `id6` et `id8` ont mesuré des versions refusées par l'expert ; elles sont remplacées ici.

| Par match court, même place dans la même équipe | Pedri | Bellingham | Valverde |
|---|---|---|---|
| Choix de porter le ballon | 3,1 | 16,0 | 5,0 |
| Passes qui font gagner 8 m | 10,6 | 9,1 | 7,3 |
| Temps dans la surface adverse (s) | 0,3 | 11,4 | 7,7 |
| Course rapide (m) | 226 | 414 | 489 |

| | Haaland | Kane | Mbappé |
|---|---|---|---|
| Choix de porter le ballon | 28,2 | 9,4 | 80,6 |
| Ballon au pied (s) ; sans personnalité | 64 ; 63 | 37 ; 57 | 90 ; 64 |
| Tirs ; sans personnalité | 5,0 ; 5,4 | 2,4 ; 4,8 | 6,6 ; 5,4 |

**Reconnu à ses chiffres sur un seul match** (hasard 33 %, 36 matchs par joueur, puissance déclarée plus bas) :

| Poste | Sans | Avec | Conclusion |
|---|---|---|---|
| Milieux | 83 % | **96 %** | établi |
| Buteurs | 84 % | **92 %** | + 8 points, sous les 11 qu'il fallait : probable, non établi à lui seul (93 et 94 % aux deux séries précédentes) |
| Ailiers | 72 % | 81 % | + 9 points, **non établi** (81 puis 76 % aux séries précédentes) ; Yamal et Olise ont le même style et se ressemblent |

**Match d'ensemble** : sur 200 matchs, 2,07 buts [1,85 ; 2,29], 5,88 tirs par équipe, 542 passes. Contre l'étape 1 (100 matchs, mêmes graines) : buts − 0,21 [− 0,60 ; + 0,18], tirs par équipe − 0,35 [− 0,83 ; + 0,13], passes + 6,3 [2,4 ; 10,3], centres par équipe − 0,24 [− 0,47 ; − 0,01].

**Ce qui se dégrade** : Kane, qui joue plus simple, tire moitié moins (4,8 → 2,4 par match ; buts 0,81 → 0,50, non établi) ; centres un peu plus rares, déjà trop rares (D-03, lot `03b`) ; tirs venus d'un dribble 54 % (51 sans personnalité), sortes de tirs équivalentes 23,2 (24,4), sortes de buts 17,7 (20,0) ; buts venus d'un dribble 46 → 52 %, d'un centre 8 → 4 % : **la variété des buts recule**. Ces chiffres sont la référence de départ de l'étape 3, du lot `03b` surtout.

**Critère d'arrêt** : non atteint. Mbappé garde le ballon 1,4 fois plus longtemps que sans personnalité (limite 2) ; buts dans 1,8 à 3,2 ; sens de chaque attribut vérifié par un test pour chaque couple attribut et famille.

**Limites** : reconnaître un joueur à ses chiffres n'est pas le reconnaître à l'œil ; à juger par le propriétaire. Neuf joueurs de grands clubs, une seule équipe d'accueil. Le contrôle « 99 contre 11 » change une note en cours de match et ne voit pas la personnalité, fixée au coup d'envoi.

Un avant-centre reste toujours le premier à attaquer la surface, faux neuf compris.

## Points à vérifier à l'écran

- Mettre Bellingham et Pedri dans deux matchs : sent-on la différence ?
- Mbappé : percutant, ou trop personnel ?

## Estimation

8 h prévues ; environ 3 h 30 de travail effectif.

## Contrôles

- Contrôle « 99 contre 11 » complet, premier passage : 2 échecs. Pace + Teamwork sur la place du repli, 1 cas, même mécanisme que la ligne déjà déclarée : ligne étendue (DEC-373 ; propriétaire, 31/12/2026 : « Oui, je suis d'accord pour le repli »). Trois lignes de la DEC-367 non tirées par les 32 graines : une scène dédiée chacune.
- Sur le moteur livré : 2 passés, 0 échec (poste cloud, environ 1 h)
- Suite courante (GitHub, `suite10`) : 5 061 passés, 0 échec, 5 ignorés ; six tests ajoutés ensuite à la relecture, passés à part (74 dans `tests/test_v2engine_personnalite.py`), moteur inchangé
- Tests adaptés, sans rapport avec le jeu : liste des lecteurs de notes (`personnalite` lit au chargement, comme `style_joueur`), graine d'une scène engendrée par le moteur, série courante des gardes.

## Relecture (31/12/2026)

- Contrôle qualité, passage 1 : refusé. Chaque branchement dans le moteur n'avait pas son test (seul un effet global était vérifié) et deux valeurs manquaient au registre : un test par branchement ajouté (course, place, surface, choix, côté, recopie), registre complété. Moteur inchangé.
- Contrôle qualité, passage 2 : validé. Passage 3 (version finale d'alors) : refusé, un ailier ou un second attaquant très marqué pouvait passer devant l'avant-centre.
- Expert, passage 1 : refusé. Même défaut et zones de course déplacées (A1) ; place selon le style réglée deux fois (A2) ; Flair compté deux fois (A3) ; sens des penchants non testé un par un (A4) ; gain des ailiers non établi (A5) ; renvois d'étapes périmés (A6) ; deux valeurs sans nom (A7).
- Corrigé à la source : ordre séparé de la zone, avant-centre toujours premier ; place d'appel par style retirée ; Flair retiré des penchants ; un test par couple attribut et famille ; ailiers dits « non établi » ; 200 matchs ; valeurs nommées (`GESTE_COTE`, `STYLE_TIERS`) ; envie d'appel jamais nulle ; style neutre sans ballon quand le joueur ne tient pas son rôle.
- Contrôle qualité, passage 4 : refusé, moteur sans défaut mais deux branches sans test (recul dans l'ordre d'attaque de la surface ; `PART_GARDER` dans la décision). Quatre tests ajoutés ; quatre erreurs plantées exprès, toutes attrapées.
- Expert, passage 2 : approuvé avec réserves. A1 : Off the Ball plafonné sur l'envie d'appel des purs attaquants de profondeur (D-152) ; A2 : puissance non déclarée avant la série ; A3 : ailiers non mieux reconnus, sans dette (D-153) ; A4 : rédaction, corrigée.
- **Réserves acceptées par le propriétaire, une par une (31/12/2026)** : A1, envie d'appel plafonnée : « Oui, corrige au lot 3a » (D-152) ; A2, puissance non déclarée : « Oui, dès le lot 3a » (calcul écrit avant chaque série à partir du `03a`) ; A3, ailiers peu distincts : « Oui, au lot 3b » (D-153).
- Contrôle qualité, passage 5 : refusé, moteur sans défaut ; la zone de course dans la surface n'avait pas son test. Test ajouté, puis 24 erreurs plantées exprès dans les lignes nouvelles du moteur : toutes attrapées.
- Expert, passage 3 : refusé. L'habitude de rentrer ou de longer s'allumait d'un coup à 12 m de l'axe (seuil sans repère réel) : loi rendue continue, nulle dans l'axe, entière à la touche. Le moteur changeant, l'envie d'appel (A1, D-152) est corrigée aussitôt au lieu du `03a`. Types du registre corrigés.
- Contrôle qualité, passage 6 : refusé, moteur sans défaut ; trois bornes des penchants sans test. Bornes testées, puis toutes les opérations simples de `personnalite.py` (min, max, comparaisons, signes) altérées une par une : 93 altérations, 90 attrapées, 3 sans effet possible (un penchant nul multiplié, une longueur d'exactement 1e-9 m).
- Expert, passage 4 : approuvé avec réserves. A1 : Kane tire moitié moins, sans dette ; **acceptée par le propriétaire (31/12/2026)** : « Oui, à l'étape 4 » (D-154). A2 : variété des buts en recul, dite clairement.
- Contrôle qualité, passage 7 : **validé**. Expert, passage 5 : **approuvé avec une réserve**, le recul de la variété des buts absent des dettes ; **acceptée par le propriétaire (31/12/2026)** : « Oui, à l'étape 3 » (D-155).

## Dernière série : puissance déclarée avant lecture (31/12/2026)

Série `id9`, 36 matchs par joueur, soit 108 essais de reconnaissance par poste. Erreur type d'un écart entre deux parts proches de 80 % : 5,4 points ; il faut 11 points pour conclure 5 fois sur 10, 15 points pour conclure 8 fois sur 10. Attendu : milieux et buteurs restent au moins 10 points au-dessus de la version sans style ; ailiers, rien d'établi. Match d'ensemble : 200 matchs, buts à ± 0,23 ; refus hors de 1,8 à 3,2.
