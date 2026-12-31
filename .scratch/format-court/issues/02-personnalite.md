# 02: Personnalité des joueurs, avec et sans ballon

**Status:** implémenté (31/12/2026) — en attente de /valider-ticket-simulafoot

**Origine :** propriétaire, 31/12/2026 (DEC-368) : « Ce sera maintenant le respect des attributs joueurs, ce qui doit vraiment se refléter dans leur style de jeu (ex: quand je vois pedri et Bellingham je dois sentir une vraie différence meme si ce sont 2 très bons joueurs) » ; « Je pensais surtout aux attributs et au style (mezzala box to box etc » ; « continue l'étape 2 ».

**Ce que voit le spectateur :** la mezzala porte le ballon, élimine et entre dans la surface ; le meneur reste derrière et cherche la passe qui fait avancer ; le box to box court, se projette et frappe de loin ; l'ailier inversé rentre et tire ; le faux neuf décroche. Deux joueurs du même style diffèrent encore par leurs attributs.

**Classification :** systémique. **Critère d'arrêt :** un joueur caricatural (plus de deux fois le temps de ballon qu'il avait sans personnalité), un attribut à l'envers, ou des buts hors de 1,8 à 3,2 par match.

## Test de légitimité

(a) Type : choix produit demandé par le propriétaire. (b) Aucune séquence écrite : la personnalité change la valeur qu'un joueur prête à ses options, le jeu décide. (c) Sans objet. (d) Ablation (`FORCE` et `FORCE_SANS_BALLON` à 0) : à la même place, Pedri et Bellingham portent le ballon autant l'un que l'autre (10,9 et 10,8 choix par match) et passent autant : la loi générale ne les distingue pas. (e) Contradiction : aucune ; niveau et réussite restent aux lois existantes.

## Contenu

1. `v2engine/personnalite.py` : penchant de chaque joueur pour huit familles de choix (style, profil, une touche de gestes préférés) ; côté préféré en conduite ; envie d'appel, place d'appel et attaque de la surface selon le style.
2. Branché dans `decision.choose_action` (valeur perçue), `off_ball.depth_run_probability`, `off_ball.choose_space`, `attaque_surface._priority`.
3. `mesures/identite.py` : neuf joueurs, à la même place dans le FC Barcelone, contre huit adversaires ; identité et variété.

## Essai (série `id3`, 36 matchs par joueur et par dose, `mesures/id3-identite.log`)

Une première série (`id1`, `id2`) était fausse : les joueurs échangés partaient du rond central, faute de place dans la formation. Jetée ; le script refuse maintenant un joueur sans place.

| Par match court | Pedri | Bellingham | Valverde |
|---|---|---|---|
| Choix de porter le ballon, sans → avec | 10,9 → 3,0 | 10,8 → 27,7 | 5,9 → 7,0 |
| Temps dans la surface adverse (s) | 0,5 → 0,3 | 1,6 → 16,7 | 1,4 → 11,0 |
| Tirs | 0,1 → 0,1 | 0,1 → 0,6 | 0,1 → 0,5 |

Joueur reconnu à ses chiffres sur un seul match (hasard 33 %) : milieux 83 → 94 %, ailiers 72 → 81 %, buteurs 84 → 96 %. Dose forte : pas mieux reconnus, et caricature (Mbappé 154 s de ballon, Kane 1,3 tir) : écartée.

Excès de la dose normale, corrigé à la cause : Mbappé gardait le ballon 127 s par match (64 sans personnalité), parce que garder ou donner se redécide deux fois par seconde. Les penchants à garder ne comptent plus que pour 0,4 (`PART_GARDER`). Dans la surface, le goût du jeu simple ne détourne plus un finisseur du but.

**Variété** : à la dose essayée, 51 → 57 % des tirs venaient d'un dribble ; après correction, 53 %. Encore trop : c'est l'objet de l'étape 3.

## Résultat (série `id6`, `mesures/id6-identite.log`, `FC2-serie.log`)

| Par match court, même place dans la même équipe | Pedri | Bellingham | Valverde |
|---|---|---|---|
| Choix de porter le ballon | 3,9 | 17,6 | 5,5 |
| Passes qui font gagner 8 m | 10,9 | 8,1 | 6,2 |
| Temps dans la surface adverse (s) | 0,3 | 14,2 | 9,5 |
| Course rapide (m) | 230 | 492 | 520 |
| Tirs | 0,1 | 0,5 | 0,4 |

| | Haaland | Kane | Mbappé |
|---|---|---|---|
| Choix de porter le ballon | 28,5 | 10,6 | 80,7 |
| Ballon au pied (s) ; sans personnalité | 62 ; 63 | 44 ; 57 | 89 ; 64 |
| Tirs | 4,7 | 3,0 | 7,8 |

**Reconnu à ses chiffres sur un seul match** (hasard 33 %) : milieux 83 → **98 %**, buteurs 84 → **94 %**, ailiers 72 → **81 %** (Yamal et Olise ont le même style, meneur excentré). 36 matchs par joueur.

**Match d'ensemble** (100 matchs, mêmes graines que l'étape 1) : buts 2,07 → 2,26 [écart − 0,20 ; + 0,58], tirs par équipe 6,00 → 6,15, passes 537 → 541, aucune garde hors bande. Variété des tirs 24,4 → 24,0 sortes équivalentes, des buts 20,0 → 20,9 : inchangée.

**Critère d'arrêt** : non atteint. Mbappé garde le ballon 1,4 fois plus longtemps que sans personnalité (limite 2) ; buts dans 1,8 à 3,2.

**Limites** : reconnaître un joueur à ses chiffres n'est pas le reconnaître à l'œil ; à juger par le propriétaire. Neuf joueurs de grands clubs, une seule équipe d'accueil. Le contrôle « 99 contre 11 » change une note en cours de match et ne voit pas la personnalité, fixée au coup d'envoi ; le sens des penchants est tenu par `tests/test_v2engine_personnalite.py`.

Un avant-centre reste toujours le premier à attaquer la surface, faux neuf compris : le style ne fait que faire monter ou reculer les autres dans l'ordre.

## Points à vérifier à l'écran

- Mettre Bellingham et Pedri dans deux matchs : sent-on la différence ?
- Mbappé : percutant, ou trop personnel ?

## Estimation

8 h prévues ; environ 3 h 30 de travail effectif.

## Contrôles

- Contrôle « 99 contre 11 » complet, passage 1 (poste cloud, 58 min) : 2 échecs. Pace + Teamwork sur la place du repli, 1 cas, même mécanisme que la ligne déjà déclarée : ligne étendue (DEC-373 ; propriétaire, 31/12/2026 : « Oui, je suis d'accord pour le repli »). Trois lignes de la DEC-367 non tirées par les 32 graines : une scène dédiée chacune. Moteur inchangé.
- Passage 2 : 2 passés, 0 échec
- Suite courante (GitHub, `suite7`) : 5 010 passés, 0 échec, 5 ignorés
- Tests adaptés, sans rapport avec le jeu : liste des lecteurs de notes (`personnalite` lit au chargement, comme `style_joueur`), graine de deux scènes engendrées par le moteur, série courante des gardes.

## Relecture (31/12/2026)

- Contrôle qualité, passage 1 : refusé. Chaque branchement dans le moteur n'avait pas son test (seul un effet global était vérifié) et deux valeurs manquaient au registre : un test par branchement ajouté (course, place, surface, choix, côté, recopie), registre complété. Moteur inchangé.
