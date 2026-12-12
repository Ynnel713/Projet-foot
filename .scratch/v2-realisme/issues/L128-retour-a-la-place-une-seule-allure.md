# L128: Retour à sa place : une seule lecture de l'allure (correctif du double comptage Teamwork / Work Rate)

**Origine :** diagnostic `L126` (12/12/2026), double comptage **confirmé** sur le critère déclaré avant les séries. Dette n° 6 du tableau des dettes (`docs/agents/portes.md`).

**Constat mesuré (`L126`, PC, 100 matchs par profil) :** la loi de retour du `L119` (`cerveau.py:509, 525, 583`, rôles `replacement` sans ballon, `tenir sa place` en possession et garde derrière le ballon pendant l'attaque de la surface) calcule l'allure demandée comme `replacement_intensity` (Work Rate) × `return_share` (Teamwork, `min(1, écart / tolérance)`). Entre 99 et 11, à distance égale de sa place, Teamwork fait varier l'allure demandée de + 42 % à + 363 % sous 9 m (nul au-delà), Work Rate de + 36 % à + 56 % à toute distance (deux rôles de retour, sans ballon et en possession). Deux lectures séparées calculent donc le même effet visible, la vitesse de retour à sa place. C'est le double comptage de R1. Le repli après la perte n'est pas concerné : il passe par un contexte déclaré (Work Rate 0,7, Teamwork 0,3), donc un seul calcul.

**Options (au propriétaire, avant tout code) :**
1. **Contexte déclaré « retour à la place »** : les deux attributs dans un contexte du registre (`v2engine/contextes.py`), avec poids et une seule courbe d'allure, sur le modèle du repli. La loi proportionnelle à l'écart reste. Il faut proposer des poids (constante produit).
2. **Teamwork décide, Work Rate règle l'allure** : la tolérance de Teamwork décide seulement s'il revient, sans moduler l'allure, et Work Rate fixe l'allure. Risque connu : le cycle arrêt, départ, arrêt que le `L119` a supprimé (leçon `L98c`) revient si la décision redevient tout ou rien.
3. **Allure proportionnelle à l'écart sans Teamwork** : le gain de la loi proportionnelle est dérivé d'une grandeur déjà existante, sans attribut nouveau. Teamwork garde seulement les décisions de bloc (quitter le bloc, suivre le pressing, garde). La tolérance n'est plus lue pour l'allure.

**Blocked by :** décision du propriétaire sur l'option. **Bloque :** porte D (`L124`) : réserve écrite tant que le correctif n'est pas cadré (critère d'arrêt du `L126`).

**Status:** à faire (option à choisir par le propriétaire)

## Estimation

À établir après le choix de l'option. Ordre de grandeur : 3 h à 4 h de travail (modèle, code, tests de scène, série avant/après de 100 matchs et profils Teamwork et Work Rate rejoués) + clôture complète 80 min. Confiance : faible.

## Acceptance criteria

- **Classification** : systémique (la cause est la loi de retour du `L119`, lue dans deux rôles et deux situations) ; attend la porte de son thème.
- **Critère d'arrêt** : profils rejoués (`L126-decomposition.py`). Teamwork ne fait plus varier l'allure demandée de plus de 5 % à distance égale de sa place (tranches de la sonde du `L126`) dans les rôles de retour, ou ne la fait varier que par un contexte déclaré (option 1). Allers-retours, arrêts et figés (portes) dans leur bande. Sinon, arrêt et retour au propriétaire.
- [ ] Option choisie par le propriétaire (citation datée)
- [ ] Profils Teamwork et Work Rate rejoués, décomposition par rôle
- [ ] Métriques de la porte A sans dégradation hors bande
- [ ] Allure demandée calculée match par match, avec IC95 (remarque A2 de l'expert du `L126`)

## Comments
