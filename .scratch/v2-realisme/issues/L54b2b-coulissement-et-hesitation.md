# L54b2b: Coulissement, hésitation, marqueurs en retard (mesure seule)

**Status:** à faire

**Origine :** découpage du `L54b2` (DEC-271, 24/12/2026 ; propriétaire : « Deux tickets (Recommandé) »). Phase 2, après `L54b2a` ; la phase 3 l'attend.

**En quoi il consiste :** rien ne change dans le jeu. On cherche pourquoi les joueurs suivent moins le glissement de leur place d'un côté à l'autre, et si un joueur qui hésite et repart en arrière se voit à l'écran.

**Dettes portées :** D-09, D-39 (largeur, ballon dans un couloir, en défense placée ; `scripts/sonde_cote_faible.py`), D-84 (b), D-73.

**Conception (Fred, DEC-267, niveau 2 ; reprise du `L54b2`)**
- **D-09** : étendre `mesures/L125-decomposition.py`. Repère réel d'abord (suivi joueur / ballon sur Metrica et SkillCorner). Suivi du joueur = mouvement de la place moins variation de son retard ; pondération commune aux deux moteurs (`236986c` et courant) par déplacement du ballon (8-12, 12-20, 20 m et plus), côté et retard initial ; strates : même rôle, rôle changé, autre rôle. Côté faible en lecture principale, puissance déclarée avant la série. Se lit avec l'issue de D-86 (a) (`L54b2a`) : même cause ou non. Suites : écart pondéré vers la place contenant 0 et sous la moitié de l'écart brut, DEC de redéfinition proposée ; excluant 0 et valant la moitié ou plus, correctif inscrit à la dette, ticket à la reprise seulement ; sinon, propriétaire à la porte 3.
- **D-84 (b)** : reprendre `mesures/L135-virages-joueur.py`. Un seul demi-tour : 1 m ou plus dans la seconde avant, 1 m ou plus dans la seconde après, plus de 90° (seuils à soumettre au propriétaire au lancement). Cas positif : match 0, moteur `a8f0f345`, Denis Zakaria, 9:20 à 9:55, 6 demi-tours au moins sur 8 ; même fenêtre après le `L133` : 2 selon le `L135` ; vingt cas au hasard, 16 visibles au moins. Valider sur le total, puis ventiler contre la part au hasard. Un échec : aucune retouche, propriétaire à la porte 3.
- **D-73** : sonde du `L192` rejouée telle quelle (`scripts/diagnostic_attaquants_libres.py`), base 28,6 % avant le `L195`.

**Ajouts du `L54b2a` (DEC-272, propriétaire, 24/12/2026)**
- **D-39, largeur ballon dans l'axe** : quatre défenseurs sur 28,1 m contre 23,0 au réel (ballon à 25-40 m), alors que la largeur est juste en moyenne (27,5 contre 27,2) : la vraie ligne se resserre quand le ballon est dans l'axe, la nôtre non. Lire la largeur selon la place du ballon, à composition égale (ballon dans l'axe : 48 % des instants au moteur, 16 % au réel), nommer le porteur.
- **D-09, témoin en profondeur** : ballon à 40-70 m, « il rejoint sa place, elle descend » porte 1,21 m ; joueurs plus lents que les vrais (35,6 % contre 45,4 % du recul fait à 1 et 2 s). Pas de quatrième diagnostic de hauteur.
- **À la clôture** : créer le lot D-88 « écart entre centraux sans ballon ».

**Classification :** mesure seule. **Critère d'arrêt :** ceux de chaque lecture ci-dessus.

**Blocked by :** `L54b2a`. **Bloque :** phase 3.

## Estimation

2 h, confiance moyenne ; à reprendre au lancement. Machine : deux à trois séries de 100 matchs, environ 40 min.

## Acceptance criteria

- [ ] D-09 : repère réel, décomposition, issue écrite dans `docs/DETTES.md`
- [ ] D-39 : largeur lue en défense placée, comparée au réel
- [ ] D-84 (b) : sonde validée ou non sur la scène, statut écrit dans `docs/DETTES.md`
- [ ] D-73 remesurée
- [ ] Déterminisme, suite complète, durée réelle relevée

## Comments
