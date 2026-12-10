# L120: Hauteur de ligne continue (P2, conditionnel)

**Origine :** `L112` (P2 : la hauteur de ligne fait 35 % des sauts de cible), `L115` (après P4, seulement si les sauts restent visibles : une loi de retour proportionnelle à l'écart filtre déjà les petits sauts).

**Constat :** le terme de pression (± `PRESSURE_STEP_M`, 5 m) retombe à 0 pendant chaque passe (`bloc.py:562-565`, 24 % des sauts de ligne) ; le plafond de l'attaquant le plus avancé saute d'un attaquant à l'autre (`:567-581`, 33 %).

**What to build :** d'abord une mesure après `L119` (sauts de ligne de plus de 0,5 m en un pas, et leur effet visible : retournements des défenseurs). Si le défaut reste visible : terme de pression gardé pendant la passe (porteur précédent, comme `pass_anchor` du `L113`) ; plafond qui suit la perception avec le retard de ligne déjà dérivé de Teamwork (`L114`). Sans constante nouvelle. Sinon : clos sans code.

**Blocked by :** `L119`. **Bloque :** `L105`.

**Status:** à faire

## Estimation

Mesure 30 min ; correction 1 h 30 si elle a lieu. Confiance : moyenne.

## Acceptance criteria

- **Classification** : local (`Bloc.update`).
- **Critère d'arrêt** : hors-jeu ou buts sur appel dans le dos hors bande : arrêt.
- [ ] Mesure après `L119` rapportée ; décision de coder ou non au propriétaire
- [ ] Si correction : sauts de ligne de plus de 0,5 m en un pas − 30 % ; hors-jeu, hauteur et compacité du bloc dans le bruit ; tests ; déterminisme ; suite complète

## Comments
