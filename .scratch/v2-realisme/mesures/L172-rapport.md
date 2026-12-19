# L172 : sonde de rôle « couvreur du presseur » (19/12/2026)

Mesure seule, moteur inchangé (aucun fichier de `v2engine/`). Instrument : `l172_sonde_couvreur.py` ; série : `L172-sonde-100.json` et `L172-sonde-100.log` (PC, 100 matchs, graines 0 à 99, 18 processus, 11,9 min). Définitions et règle de décision déclarées avant la série (ticket `L172`, section « Lancement »).

**Neutralité** : empreintes de match identiques à celles du `L171` (moteur tel quel), 100 sur 100 ; la sonde ne tire rien et ne change rien au jeu. Couverture relevée (moitié adverse 39,8 %, moitié propre 74,1 %) dans les niveaux de la base du `L170` (0,32 à 0,45 et environ 0,78 en défense placée).

Intervalles à 95 % : ratio regroupé par match (100 grappes). « Part des couvreurs » : chaque défenseur présent dans l'ellipse compte un ; « échantillons couverts avec » : part des échantillons couverts où la catégorie est présente au moins une fois.

## 1. Moitié adverse (aucun rôle de couverture)

79 812 échantillons pressés, dont 83,6 % pendant un pressing d'équipe ; couverts 39,8 % [39,3 ; 40,3] ; 0 / 1 / 2 couvreurs ou plus : 60,2 / 33,2 / 6,6 %.

| Couvreur (part des couvreurs) | Pressing d'équipe (n = 32 479) | Sans pressing (n = 5 046) |
|---|---|---|
| attitré (couverture, compensation, couvreur réservé) | 0,3 % [0,2 ; 0,3] | 0,1 % |
| suiveur, receveur atteignable | 34,7 % [33,9 ; 35,4] | 0 |
| suiveur, receveur hors d'atteinte | 27,0 % [26,4 ; 27,7] | 0 |
| **suiveurs (les deux)** | **61,7 % [60,9 ; 62,6]** | 0 |
| presseur désigné (le plus proche du porteur est un autre) | 17,9 % [17,5 ; 18,3] | 20,5 % [19,2 ; 21,7] |
| indiscipliné | 5,7 % [5,1 ; 6,2] | 17,4 % [15,6 ; 19,1] |
| **bloc** | **14,4 % [13,9 ; 14,9]** | 62,1 % [60,1 ; 64,1] |
| marquage, zone de surface, lecteur de passe | 0 | 0 |

Par situation pendant le pressing : défense placée, suiveurs 61,9 % (dont hors d'atteinte 22,6 %), bloc 14,9 %, couverture 45,0 % ; transition défensive, suiveurs 61,6 % (dont hors d'atteinte 30,8 %), bloc 14,0 %, couverture 38,4 %.

## 2. Témoin : moitié propre (rôle `COUVERTURE`)

120 791 échantillons pressés ; couverts 74,1 % [73,7 ; 74,4] ; 0 / 1 / 2 ou plus : 25,9 / 48,7 / 25,4 %. Un couvreur attitré est présent dans 83,4 % des échantillons couverts (59,4 % des couvreurs) ; suiveurs 12,7 %, presseur désigné 11,9 %, bloc 10,0 %. Le rôle produit la couverture là où il existe.

## 3. Règle de décision (déclarée avant la série)

- Part attitré, échantillons couverts en moitié adverse : **0,3 % [0,2 ; 0,3]**, sous le seuil de 10 %.
- Pendant le pressing, en moitié adverse : suiveurs **61,7 %** contre bloc **14,4 %**, écart + 47,3 points, intervalles disjoints : non ambigu.
- **Verdict : D-36 confirmée ; `L173` devient activable à `L142`.**

## 4. Hypothèse écrite avant le lancement : confirmée en partie

- Confirmé : en moitié adverse, la couverture ne vient d'aucun rôle (0,3 %), elle vient surtout des suiveurs du pressing d'équipe (61,7 % des couvreurs pendant le pressing ; sans pressing, le bloc en fournit 62 %).
- Nuancé : les suiveurs qui couvrent courent plus souvent vers un receveur **atteignable** (34,7 %) que hors d'atteinte (27,0 %) ; en transition défensive, les deux sont égaux (30,8 %). La couverture « par accident » ne vient donc pas surtout des courses perdues d'avance : un suiveur qui ferme une ligne de passe vers l'avant passe par l'ellipse, que sa course aboutisse ou non. Conséquence pour `L173` : retirer seulement les courses hors d'atteinte coûterait au plus environ 27 % des couvreurs pendant le pressing, ce qui va dans le sens de la signature des trois règles retirées (`L08c`, `L170`, `L08d`), sans l'expliquer seule.

## 5. Observations hors règle (pour `L142`, sans décision ici)

- **Presseur désigné dans l'ellipse** : 18 % des couvreurs en moitié adverse, 12 % en moitié propre. Le presseur attribué par le moteur se trouve derrière le porteur, côté but, alors qu'un autre défenseur (suiveur, indiscipliné) est plus proche du porteur et compte comme presseur dans la mesure. Deux joueurs sur le porteur : pressing à deux, ou presseur doublé par un suiveur. Ce n'est pas un rôle de couverture ; à lire avec D-38 (contacts entre coéquipiers, presseur en jeu dans 29,3 % des contacts).
- **Attributs** (sans contrôle du poste, donc non interprétables comme effet d'un attribut ; réserve A1 de l'expert) : en moitié adverse, les couvreurs ont un Positioning voisin des éligibles (bloc 55,7, suiveurs 54,0 et 56,7, contre 58,4) ; en moitié propre, le couvreur attitré est à 62,8 contre 56,8 pour les éligibles, mais le bloc qui couvre y est à 64,4 : l'écart reflète surtout les postes qui se trouvent là (centraux, milieux défensifs). Le couvreur attitré est choisi au temps d'arrivée (`defense.py:693-695`), pas au Positioning, qui règle déjà la justesse de sa place (`bloc.placement_error`) : `L173` ne doit pas en tirer une lecture de plus du Positioning pour choisir le couvreur (R1). Les indisciplinés ont un Teamwork bas (58,8 contre 71,0), ce qui est cohérent avec la loi d'indiscipline, qui le lit. Les presseurs désignés présents dans l'ellipse sont plus rapides (Pace 72,0, Acceleration 72,5, contre 68,1 et 68,6). Les 90 couvreurs attitrés relevés en moitié adverse (compensations au-delà de la ligne médiane ou couvreurs réservés) sont trop peu nombreux pour être lus.
- La demi-largeur de l'intervalle d'une part proche de 0 (attitré sans pressing) déborde sous zéro : limite de la linéarisation, sans effet sur la règle.

## 6. Ce que cela donne pour la porte 1

Q1 du `L08d` se pose telle quelle à `L142` (cas « suiveurs majoritaires pendant le pressing ») : créer le rôle de couvreur du presseur dans la moitié adverse (`L173`, options A partout ou B pendant le pressing d'équipe) ou accepter la dette. Les témoins de `L173` peuvent reprendre cette sonde telle quelle : part attitré en moitié adverse, parts des suiveurs et du bloc, et Positioning des couvreurs.
