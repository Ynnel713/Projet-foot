# L129: Arrêts en possession en tenant sa place après le `L128` : étiquette ou vrais arrêts (diagnostic seul)

**Origine :** porte A rejouée au `L128` (12/12/2026), ligne 3b rouge : arrêts en possession en tenant sa place, 5,05 -> 5,50 par minute (+ 9,0 %, significatif après Holm). Dette n° 11 de `docs/agents/portes.md`. Condition 2 du propriétaire du 12/12/2026 : « GO (c), avec les 5 conditions écrites dans le ticket avant commit » ; « Oui, ces 5 ». **La fusion du `L128` dans `main` attend ce diagnostic.**

**What to build :** diagnostic, **mesure seule, aucune modification du moteur**. La ligne 3b compte les arrêts sous l'étiquette « tenir sa place » (`holds_place`), qui lit encore la tolérance de Teamwork (2 à 9 m). Depuis le `L128`, le joueur colle à sa place et passe plus de temps sous cette étiquette. Séparer : (1) l'effet de **temps sous l'étiquette** (arrêts par minute passée à tenir sa place, et non par minute de match, si c'est le dénominateur) ; (2) les **vrais arrêts** : vitesse sous le seuil d'arrêt après un déplacement, par écart à sa place (moins de 1 m, où la loi du `L128` ralentit en proportion, contre au-delà) ; (3) leur **durée** et leur enchaînement (arrêt, départ, arrêt : leçon `L98c`). Comparer `d35176f` (avant) et la branche du `L128` (après), sur les mêmes graines.

**Blocked by :** `L128` (implémenté). **Bloque :** la fusion du `L128` dans `main`.

**Status:** à faire

## Estimation

**2 h 10** = travail 1 h 30 (lecture de la ligne 3b et de la sonde des traces 20 min, sonde dérivée 30, essai de 2 matchs 10, lecture 20, rapport 10) + clôture allégée 40 min (mesure seule). Confiance : moyenne. Temps machine à part : environ 30 min (deux séries de 100 matchs, avant et après).

## Acceptance criteria

- **Classification** : systémique (cause possible dans la loi du `L128` ou dans la métrique) ; diagnostic sans code moteur.
- **Critère d'arrêt (sortie)** : part de la hausse due au temps sous l'étiquette et part due aux vrais arrêts, chiffrées, ou « non attribuable » écrit ; cycles arrêt-départ comptés. **Pas de correctif dans ce ticket** : options au propriétaire.
- [ ] Méthode et règle de conclusion déclarées avant la série (essai de 2 matchs documenté)
- [ ] Avant et après, 100 matchs, PC : arrêts par minute de match et par minute sous l'étiquette, par écart à sa place, durée, enchaînements
- [ ] Conclusion écrite (artefact, vrais arrêts, mixte ou non attribuable) et options au propriétaire, sans code

## Comments
