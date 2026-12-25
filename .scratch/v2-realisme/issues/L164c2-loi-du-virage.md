# L164c2: Coût du virage et du freinage dans le temps d'arrivée (loi B)

**Status:** à faire (créé le 25/12/2026, DEC-285 ; contrat à compléter au lancement, avant le code) ; phase 3, rang du `L164c`, avant le `L187`

**Origine :** `L164c1`, D-54 positive : chasseur de ballon libre 5,1 % et lecteur de passe 4,0 % de décisions changées par l'erreur sur le virage.

**Ce que fera le joueur :** un défenseur lancé de côté ou dans le mauvais sens compte le temps de freiner et de tourner. Un partenaire mieux orienté part à sa place vers le ballon libre, et il ne tente plus de couper une passe qu'il n'atteindrait pas.

**Classification :** systémique (loi commune lue par la défense, le gardien et l'attaque) ; fusion après la porte 3 (`L106`).

**Critère d'arrêt :** un critère de la loi manqué sur les graines 50 à 99 : retrait, D-54 en dette, ni loi A ni coefficient, pas de quatrième ticket (DEC-256). Batterie hors de sa bande (DEC-155) : propriétaire.

**Blocked by :** `L164c1`. **Bloque :** `L187`, solde de D-41, porte 3 (`L106`).

## Contrat déjà fixé (`L164c1`, écrit avant sa série)

Loi B, `law_brake_s` de `l164c_instrument.py` : freiner d'abord l'élan contraire (Agility), puis disque atteignable. Jugée sur les graines 50 à 99 de `L164c1-serie-100.pkl.gz` :
- égale à la loi actuelle à 0,02 s près pour un joueur arrêté ou lancé droit ;
- de côté ou à contre-sens : erreur absolue médiane d'au plus 0,1 s, 90e centile d'au plus 0,2 s, en tout et par tiers d'Agility ;
- décisions en désaccord avec l'instrument réduites d'au moins moitié, **lues sur l'ensemble des vrais choix des huit familles** (réserve A2 de l'expert ; propriétaire, 25/12/2026 : « Juger sur l'ensemble (Recommandé) ») ; familles en information, une famille nettement moins bonne est signalée au propriétaire. Puissance : 85 désaccords restants sur 341 aux graines 0 à 49, risque de rejet par hasard négligeable ; par famille, il aurait été d'environ 1 sur 8 ;
- aucun coefficient ajusté, aucune constante nouvelle.

Déjà vu sur les graines réservées : le premier critère (arrêté ou lancé droit), par égalité mathématique (réserve A4).

**Avant tout jugement sur les graines 50 à 99** (réserve A1 de l'expert ; propriétaire, 25/12/2026 : « Accepter (Recommandé) ») : `law_disk_s` avance par pas de 0,05 s et saute une fenêtre plus courte. Un joueur lancé presque droit et tout près du point paraît alors à une seconde du ballon (match 29, t 814,9, à 0,65 m : loi actuelle 0,119 s, instrument 0,122 s, lois A et B 0,98 s). Chercher le premier passage sans pas fixe, par exemple depuis le temps de la loi actuelle ; ni marge, ni exception de distance. Test : ce cas, plus une grille de 0,3 à 2 m, 4 à 8 m/s, 0 à 0,5 m/s de côté ; si la fenêtre existe, la loi rend son premier instant.

## À écrire avant la série (avis de Fred, DEC-285)

- **Piège principal** : la loi B ne fait qu'allonger les temps. Moins de lecteurs de passe, donc peut-être moins de récupérations, alors que D-82 (− 17,6 % contre la porte 1) est bloquante à la porte 3 : prévu, écrit, sans aucune compensation.
- Erreur signée quand l'élan est à la fois de côté et contraire (match 1, t 1195,7 : loi B 2,20 s, instrument 2,06 s).
- `occasion.py` lit la même loi : grosses occasions comptées avec les deux formules.
- `decision.py` garde son propre calcul : le passeur peut paraître plus pessimiste (D-50, recalage prévu après le `L187`).
- Lecteurs du `L164b` remesurés (DEC-209) ; grappes contre `L54a2-cand-grappes-100.json` (7,61 %, D-49) ; D-41 relue ; demi-tours après une prise de rôle contre la base du `L164c1` (presseur 33,5 %, couverture 29,7 %, marquage 29,6 %, compensation 19,6 %).
- Stabilité du chasseur près du ballon ; cas où la loi B est trop pessimiste (environ 200 joueurs sur 30 700 au-delà de 0,1 s, relevé de l'expert).
- Batterie fixe, tableau `ECRAN-01`, dérive contre la porte 1 ; registre des couches à jour.
- Départ arrêté à 5 et 10 m : toujours sans source valable (`L164c1`, commentaires) ; non jugé ici.

## Estimation

3 h (analyse 30 min, développement 45 min, tests 45 min, lecture, dettes et clôture 1 h), confiance moyenne : la loi est écrite et vérifiée hors du moteur, l'effet en match est inconnu. Machine : environ 1 h 30.

## Acceptance criteria

- [ ] Critères de la loi tenus sur les graines 50 à 99, avant tout branchement
- [ ] Loi commune remplacée en un seul endroit ; tests ; registre des couches
- [ ] Série avant/après, 100 matchs, bandes contre le bruit ; suite complète
- [ ] D-54 soldée ou inscrite en dette ; durée réelle relevée
