# L120: Hauteur de ligne continue (P2, conditionnel)

**Origine :** `L112` (P2 : la hauteur de ligne fait 35 % des sauts de cible), `L115` (après P4, seulement si les sauts restent visibles : une loi de retour proportionnelle à l'écart filtre déjà les petits sauts).

**Constat :** le terme de pression (± `PRESSURE_STEP_M`, 5 m) retombe à 0 pendant chaque passe (`bloc.py:562-565`, 24 % des sauts de ligne) ; le plafond de l'attaquant le plus avancé saute d'un attaquant à l'autre (`:567-581`, 33 %).

**What to build :** d'abord une mesure après `L119` (sauts de ligne de plus de 0,5 m en un pas, et leur effet visible : retournements des défenseurs). Si le défaut reste visible : terme de pression gardé pendant la passe (porteur précédent, comme `pass_anchor` du `L113`) ; plafond qui suit la perception avec le retard de ligne déjà dérivé de Teamwork (`L114`). Sans constante nouvelle. Sinon : clos sans code.

**Blocked by :** `L119`. **Bloque :** `L119b` (smoke test, s'il est déclenché ; plus de dépendance dure sur `L105` : roadmap « portes » du 10/12/2026, s'il est déclenché il passe avant le `L105`).

**Recalage après le `L116` (point 0 de la roadmap, 10/12/2026)** : sauts de place dus à la hauteur de ligne inchangés en valeur (se replacer 6,88 → 6,87 ; se replier 1,07 → 1,07 par minute), mais leur part monte (23,1 → 26,6 % et 3,6 → 4,2 %) puisque les sauts dus au tirage ont presque disparu : la hauteur de ligne est désormais la première cause de saut de place. La mesure après `L119` reste le déclencheur.

**Status:** à faire

## Estimation

**Réestimation avant la chaîne (10/12/2026, décision du propriétaire)** : **3 h 10** au plus, une seule clôture dans les deux cas : mesure 45 min (sonde et lecture) + correction 1 h 05 (développement 30 min, tests 15, mesures et lecture 20) + clôture 80 ; **2 h 05** si le défaut n'est plus visible après le `L119` (mesure 45 + clôture 80, ticket clos sans correction). Règle : travail + **80 min par clôture** (intégration × 1,5 du registre, environ 30 min, plus la clôture expert + QC, environ 50 min ; réel des `L113` et `L114` : 100 et 65 min). Contrat compris : classification et critère d'arrêt relus, modèle soumis au propriétaire, critères déclarés au comparateur (`--criteres`) avant la série.

Estimation initiale : mesure 30 min ; correction 1 h 30 si elle a lieu. Confiance : moyenne.

## Acceptance criteria

- **Classification** : local (`Bloc.update`).
- **Critère d'arrêt** : hors-jeu ou buts sur appel dans le dos hors bande : arrêt.
- [ ] Mesure après `L119` rapportée ; décision de coder ou non au propriétaire
- [ ] Si correction : sauts de ligne de plus de 0,5 m en un pas − 30 % ; hors-jeu, hauteur et compacité du bloc dans le bruit ; tests ; déterminisme ; suite complète

## Comments
