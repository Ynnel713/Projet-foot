# L54b2: Coulissement, hésitation, marqueurs en retard, cumuls de reculs (mesure seule)

**Status:** à faire

**Origine :** découpage du `L54b` (DEC-267, 24/12/2026 ; propriétaire : « Deux tickets (Recommandé) »). Phase 2, après `L54b1` ; la phase 3 l'attend.

**En quoi il consiste :** rien ne change dans le jeu. On cherche pourquoi les joueurs suivent moins le glissement de leur place, si un joueur qui hésite et repart en arrière se voit à l'écran, et de combien deux raisons de reculer s'additionnent.

**Dettes portées :** D-09, D-84 (b), D-73 (base à remesurer sur le moteur courant), rendez-vous porte 3 (`L106`). S'y ajoutent : part « gardé en jeu par son marqueur » (`L53a`, 27,0 % avant le `L163`), cumul Pace + Anticipation (DEC-255), cumul Anticipation + Teamwork à la montée (DEC-262). **Ajout du 24/12/2026 (DEC-268, propriétaire : « Valider le rangement (Recommandé) »)** : D-87 (défenseur en retard sur la ligne : part du recul fixe du couvreur, du retard de Teamwork, de l'erreur de Positioning, du marquage) et D-88 (trous entre voisins : sortie d'un latéral en cours ou non, coulissement) ; largeur ballon dans un couloir en défense placée (D-39) ; le ticket nomme à sa clôture les lots correcteurs.

**Conception (Fred, DEC-267, niveau 2)**
- **D-84 (b)** : reprendre `mesures/L135-virages-joueur.py`. Un seul demi-tour : 1 m ou plus dans la seconde avant, 1 m ou plus dans la seconde après, plus de 90° (seuils à soumettre au propriétaire au lancement). Cas positif : match 0, moteur `a8f0f345`, Denis Zakaria, 9:20 à 9:55, 6 demi-tours au moins sur 8 ; même fenêtre après le `L133` : 2 selon le `L135` ; vingt cas au hasard, 16 visibles au moins. Valider sur le total, puis ventiler (ballon retourné, place retournée, rôle changé) contre la part au hasard. Un échec : aucune retouche, propriétaire à la porte 3. Une réussite valide « demi-tour visible », pas « hésitation fautive ».
- **D-09** : étendre `mesures/L125-decomposition.py`. Repère réel d'abord (suivi joueur / ballon sur Metrica et SkillCorner). Suivi du joueur = mouvement de la place moins variation de son retard ; pondération commune aux deux moteurs (`236986c` et courant) par déplacement du ballon (8-12, 12-20, 20 m et plus), côté et retard initial ; strates : même rôle, rôle changé, autre rôle. Côté faible en lecture principale, puissance déclarée avant la série. Suites : écart pondéré vers la place contenant 0 et sous la moitié de l'écart brut, DEC de redéfinition proposée ; excluant 0 et valant la moitié ou plus, correctif inscrit à la dette, ticket à la reprise seulement ; sinon, propriétaire à la porte 3.
- **D-73** : sonde du `L192` rejouée telle quelle.

**Classification :** mesure seule. **Critère d'arrêt :** ceux de chaque lecture ci-dessus.

**Blocked by :** `L54b1`, `L196` (hauteur de la ligne, qui change la base). **Bloque :** phase 3.

## Estimation

3 h 15 (2 h 30 avant l'ajout de D-87, D-88 et D-39), confiance faible ; à reprendre au lancement. Machine : trois à quatre séries de 100 matchs, environ 1 h.

## Acceptance criteria

- [ ] D-09 : repère réel, décomposition, issue écrite dans `docs/DETTES.md`
- [ ] D-84 (b) : sonde validée ou non sur la scène, statut écrit dans `docs/DETTES.md`
- [ ] D-73 remesurée ; part « gardé en jeu par son marqueur » et deux cumuls relevés
- [ ] D-87 et D-88 : part de chaque candidat, lot correcteur nommé ; largeur de D-39 lue en défense placée
- [ ] Déterminisme, suite complète, durée réelle relevée

## Comments
