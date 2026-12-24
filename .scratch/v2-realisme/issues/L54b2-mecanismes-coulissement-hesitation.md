# L54b2: Coulissement, hésitation, marqueurs en retard, cumuls de reculs (mesure seule)

**Status:** découpé (24/12/2026, DEC-271 ; propriétaire : « Deux tickets (Recommandé) ») : [`L54b2a`](L54b2a-derniere-ligne-retards-et-trous.md), puis [`L54b2b`](L54b2b-coulissement-et-hesitation.md). Fiche gardée pour l'historique ; les règles en vigueur sont dans les deux fiches.

**Origine :** découpage du `L54b` (DEC-267, 24/12/2026 ; propriétaire : « Deux tickets (Recommandé) »). Phase 2, après `L54b1` ; la phase 3 l'attend.

**En quoi il consiste :** rien ne change dans le jeu. On cherche pourquoi les joueurs suivent moins le glissement de leur place, si un joueur qui hésite et repart en arrière se voit à l'écran, et de combien deux raisons de reculer s'additionnent.

**Dettes portées :** D-09, D-84 (b), D-73 (base à remesurer sur le moteur courant), rendez-vous porte 3 (`L106`). S'y ajoutent : part « gardé en jeu par son marqueur » (`L53a`, 27,0 % avant le `L163`), cumul Pace + Anticipation (DEC-255), cumul Anticipation + Teamwork à la montée (DEC-262). **Ajout du 24/12/2026 (DEC-268, propriétaire : « Valider le rangement (Recommandé) »)** : D-87 (défenseur en retard sur la ligne : part du recul fixe du couvreur, du retard de Teamwork, de l'erreur de Positioning, du marquage) et D-88 (trous entre voisins : sortie d'un latéral en cours ou non, coulissement) ; largeur ballon dans un couloir en défense placée (D-39) ; le ticket nomme à sa clôture les lots correcteurs.

**Conception (Fred, DEC-267, niveau 2)**
- **D-84 (b)** : reprendre `mesures/L135-virages-joueur.py`. Un seul demi-tour : 1 m ou plus dans la seconde avant, 1 m ou plus dans la seconde après, plus de 90° (seuils à soumettre au propriétaire au lancement). Cas positif : match 0, moteur `a8f0f345`, Denis Zakaria, 9:20 à 9:55, 6 demi-tours au moins sur 8 ; même fenêtre après le `L133` : 2 selon le `L135` ; vingt cas au hasard, 16 visibles au moins. Valider sur le total, puis ventiler (ballon retourné, place retournée, rôle changé) contre la part au hasard. Un échec : aucune retouche, propriétaire à la porte 3. Une réussite valide « demi-tour visible », pas « hésitation fautive ».
- **D-09** : étendre `mesures/L125-decomposition.py`. Repère réel d'abord (suivi joueur / ballon sur Metrica et SkillCorner). Suivi du joueur = mouvement de la place moins variation de son retard ; pondération commune aux deux moteurs (`236986c` et courant) par déplacement du ballon (8-12, 12-20, 20 m et plus), côté et retard initial ; strates : même rôle, rôle changé, autre rôle. Côté faible en lecture principale, puissance déclarée avant la série. Suites : écart pondéré vers la place contenant 0 et sous la moitié de l'écart brut, DEC de redéfinition proposée ; excluant 0 et valant la moitié ou plus, correctif inscrit à la dette, ticket à la reprise seulement ; sinon, propriétaire à la porte 3.
- **D-73** : sonde du `L192` rejouée telle quelle.

**Ajout du 24/12/2026, D-86 (a) (DEC-270, Fred, niveau 3 ; propriétaire : « Chercher le retard d'abord (Recommandé) »)** : pourquoi les défenseurs restent au-dessus de leur place (1,63 m en moyenne, ballon à 25-40 m ; plafond du défaut, de vrais joueurs traînent aussi). Seuils à valider au lancement, puissance et contrôle de sonde avant la série.
- **Hypothèse** : quand le ballon approche, la place descend plus vite que le défenseur qui se replace ne court ; il reste au-dessus.
- **Mesure 1, moteur** : écart signé à la place, en moyenne par défenseur, croisé entre rôle (se replacer, marquer, couvrir, presser, lire une passe) et mouvement de la place (descend, stable, monte).
- **Mesure 2, joueurs contre joueurs** : après une avance du ballon de 8 m ou plus vers le but, recul des défenseurs à 1, 2 et 3 s, à hauteur de départ égale, moteur contre SkillCorner et Metrica.
- **Positif** : « se replacer, place qui descend » porte au moins 0,8 m (borne basse) et nos défenseurs reculent moins vite que les vrais (intervalle excluant 0) : un seul lot « suivre sa place » nommé, avec D-09 si la cause est la même ; on y corrige la course, jamais la place. **Négatif** : contribution sous 0,8 m (borne haute), la part va au rôle dominant, lue avec D-87 ; ou recul aussi lent au réel, (a) est fermée. **Ambigu** : propriétaire à la porte 3.

**Classification :** mesure seule. **Critère d'arrêt :** ceux de chaque lecture ci-dessus.

**Blocked by :** `L54b1`, `L196` (hauteur de la ligne ; clos sans code, la base du `L54b1` reste valable). **Bloque :** phase 3.

## Estimation

3 h 50 (3 h 15 avant l'ajout de D-86 (a), 2 h 30 avant celui de D-87, D-88 et D-39), confiance faible ; à reprendre au lancement, découpage à examiner. Machine : trois à quatre séries de 100 matchs, environ 1 h.

## Acceptance criteria

- [ ] D-09 : repère réel, décomposition, issue écrite dans `docs/DETTES.md`
- [ ] D-84 (b) : sonde validée ou non sur la scène, statut écrit dans `docs/DETTES.md`
- [ ] D-73 remesurée ; part « gardé en jeu par son marqueur » et deux cumuls relevés
- [ ] D-87 et D-88 : part de chaque candidat, lot correcteur nommé ; largeur de D-39 lue en défense placée
- [ ] D-86 (a) : deux mesures lues, issue écrite dans `docs/DETTES.md`
- [ ] Déterminisme, suite complète, durée réelle relevée

## Comments
