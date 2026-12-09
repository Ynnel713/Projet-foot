# L08b: Style Pressing sur les comparaisons existantes, test anti-buff

**Lot :** découpage du `L08` (décision du propriétaire du 09/12/2026). Reprend une part du ticket `v2-realisme/13b`.

**Principe (cadrage du propriétaire, 09/12/2026) :** le style Pressing modifie le poids que le joueur donne à presser et à rester haut dans les choix qu'il fait déjà, jamais une valeur cible (hauteur, rayon, délai). Chaque attribut agit dans sa dimension (Teamwork, Work Rate, Aggression, Anticipation, Positioning), sans formule pondérée. Avec Défensif, la zone déclencheur du `L07` filtre les situations où le style agit.

**Pressing de base (précision du propriétaire, 09/12/2026) :** toutes les équipes pressent, de façon coordonnée : déclencheurs du pressing d'équipe (`v2-collectif/08`), contre-pressing à la perte (`v2-collectif/10`), presseur choisi selon la zone (`10a`). Ce pressing de base reste celui des équipes sans le style Pressing (consigne neutre, 1) ; le style Pressing ne fait que l'intensifier. Les `L08c` et `L08d` changent la base pour toutes les équipes (condition de sortie, suiveurs selon les attributs), pas seulement pour les équipes Pressing.

**What to build :** le style agit sur les comparaisons qui existent déjà dans `defense.py` et `bloc.py` (choix du presseur au temps d'arrivée, marge de la zone de pressing, ligne « porteur pressé ou libre »). Test anti-buff : deux effectifs aux attributs opposés, même style, résultats significativement différents ; le style ne rend pas bonne une équipe faible.

**Attributs :** ceux déjà branchés, chacun dans son rôle (`docs/CARTE_ATTRIBUTS_V2.md`).

**Constantes produit :** poids du style à proposer au propriétaire avant le code.

**Blocked by :** `L08a`.

**Bloque :** `L12`, `L13`, `L80`, `L81`.

**Status:** à faire

## Estimation

2 h de travail effectif (analyse 25 min, développement 45 min, tests 30 min, intégration 20 min). Confiance : faible. Temps machine à part : 200 matchs appariés.

## Acceptance criteria

- [ ] Poids proposés et validés par le propriétaire avant le code
- [ ] Récupérations dans le tiers adverse, passes laissées par action défensive, distance à haute intensité et occasions concédées dans le dos dans le sens attendu (200 matchs appariés, IC95)
- [ ] Test anti-buff tenu
- [ ] Équipes sans le style Pressing : pressing de base inchangé (pressings d'équipe et contre-pressings par match non nuls et dans le bruit), écart entre équipes Pressing et non Pressing mesuré
- [ ] Combiné à Défensif : style actif seulement dans la zone déclencheur
- [ ] Déterminisme, suite complète, durée réelle relevée

## Comments
