# L160: Lecture du renversement par le côté faible (conditionnel)

**Status:** fusionné dans `L162b` (17/12/2026, `.scratch/v2-realisme/issues/L162b-cote-faible-en-longueur-et-lecture-du-renversement.md`, DEC-084) ; statut précédent : à faire (17/12/2026) ; phase 1, ajouté à la fin de la phase, avant la porte 1 (`L142`) (règle 2) ; **conditionnel** : sa condition d'ouverture se lisait sur la série « après » du `L96`, clos sans correction (17/12/2026) ; il attend désormais les conclusions du diagnostic `L162` (côté faible en longueur), qui dira s'il garde un objet. Créé par la décision du propriétaire du 17/12/2026 sur Q3 du `L96` : « Oui, ticket à part » (DEC-070).

**Origine :** point 3 de la fiche `L96`, sorti de ce lot (Fred, DEC-070 : autre déclencheur, autre attribut, une série avant/après par changement de comportement).

**Ce que verra le spectateur :** quand le porteur se tourne vers le côté faible (orientation ou appel de balle perçus), le défenseur du côté opposé ressort sur son ailier avant que la passe parte, au lieu d'attendre le départ du ballon.

**What to build :** diagnostic d'abord (après le `L96`) : au départ des changements de côté, distance du défenseur le plus proche au receveur et part où il a bougé vers lui dans la seconde d'avant ; puis, si le témoin l'exige, une lecture du renversement (Anticipation : lire l'action qui vient ; Positioning garde son rayon), règle et constantes proposées au propriétaire avant le code, si possible sans constante nouvelle. Carte des attributs et registre des couches mis à jour (aucune couche nouvelle si possible : modifier la place du `L96`, pas créer un rôle).

**Classification :** à poser au lancement (vraisemblablement systémique). **Critère d'arrêt :** à poser au lancement, avant le code.

**Blocked by :** `L96`. **Bloque :** porte 1 (`L142`) si ouvert.

## Estimation

Analyse 30 min ; diagnostic 30 min ; développement 1 h ; tests 30 min ; intégration et vérifications 40 min. **Total ≈ 3 h 10**, confiance faible (dépend du diagnostic). Temps machine à part : deux séries de 100 matchs (environ 12 min chacune, PC), suite complète (environ 6 min).

## Acceptance criteria

- [ ] Condition d'ouverture lue sur la série « après » du `L96` (receveur libre d'un changement de côté) ; clos sans objet si elle n'est pas remplie
- [ ] Diagnostic rapporté (100 matchs, PC)
- [ ] Règle et constantes validées par le propriétaire avant le code
- [ ] Scène : porteur orienté vers le côté faible : le latéral opposé ressort sur son ailier avant la passe
- [ ] Série avant/après (100 matchs appariés, PC) ; témoins de la règle 4 ; déterminisme ; suite complète passée

## Comments

- 17/12/2026, Claude : créé à la décision du propriétaire sur Q3 du `L96` (DEC-070).
- 17/12/2026, Claude : le `L96` est clos sans correction (DEC-070 à DEC-072 retirées) ; condition d'ouverture reportée sur le `L162`.
