# 02: Personnalité des joueurs, avec et sans ballon

**Status:** en cours (31/12/2026)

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

Deux excès de la dose normale corrigés avant la série de contrôle : Mbappé gardait le ballon 127 s par match (64 sans personnalité), Kane ne tirait plus que 2,9 fois (4,8).

**Variété, pas encore gagnée** : 51 → 57 % des tirs viennent d'un dribble. C'est l'objet de l'étape 3.

## Résultat (série `id4`)

@@RESULTAT@@
