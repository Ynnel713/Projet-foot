# L125: Coulissement latéral : retard des joueurs sur leur place (diagnostic seul)

**Origine :** porte A (`L121b`, 12/12/2026) et décision du propriétaire du 12/12/2026 (dette n° 2 du tableau des dettes, `docs/agents/portes.md`) : le coulissement est vert à la porte A (« pas de dégradation depuis le `L116` »), mais le sujet n'est pas réglé : sur 5 s, les joueurs suivent **0,25** du déplacement latéral de leur place quand la place en suit **0,39** (sonde de suivi, `L119`, `L121b`). C'est un retard des joueurs sur leur place, pas un défaut de la place.

**What to build :** diagnostic, **mesure seule, aucune modification du moteur**. Mesurer, par rôle et par poste : écart joueur-place pendant les déplacements latéraux du ballon ; vitesse réelle contre allure demandée (loi de retour du `L119`, `return_share`, Work Rate) ; part du retard due à la cible (place avec l'erreur de Positioning, ligne de passe, autre rôle) ; effet du retard sur la couverture du presseur et la compacité autour du ballon.

**Blocked by :** porte A (`L121b`, verte). **Bloque :** tout correctif du coulissement (ticket à créer d'après ce diagnostic).

**Status:** à faire

## Estimation

**3 h 10** = travail 2 h 30 (sonde dérivée de `sonde_suivi_place` 60 min, essai de 2 matchs 15, lecture et décomposition 45, rapport 30) + clôture allégée 40 min (mesure seule). Confiance : moyenne. Temps machine à part : environ 40 min (100 matchs, PC, sonde de suivi et sonde dérivée).

## Acceptance criteria

- **Classification** : systémique (le retard peut venir de plusieurs couches : loi d'allure, cible, rôle) ; ce ticket est un diagnostic, sans code moteur ; à faire avant `L80`.
- **Critère d'arrêt (sortie)** : cause identifiée (loi d'allure, cible, rôle, autre), chiffres à l'appui, ou « non attribuable » écrit. **Pas de correctif dans ce ticket.**
- [ ] Méthode et classes de cause fixées avant la série (essai de 2 matchs documenté)
- [ ] 100 matchs, PC : écart joueur-place, vitesse réelle contre allure demandée, part due à la cible, par rôle et par poste
- [ ] Effet du retard sur la couverture et la compacité
- [ ] Conclusion écrite (cause ou « non attribuable ») et options au propriétaire, sans code

## Comments
