# L164d: Rejoindre une cible en mouvement

**Status:** à faire (créé le 25/12/2026, DEC-287) ; phase 3, **avant le `L187`**, dérogation du propriétaire à la règle 2 des phases, 25/12/2026 : « Garder, corriger ensuite (Recommandé) »

**Origine :** `L164c2`, dette D-98. Le temps d'arrivée est juste vers un point fixe, mais le pressing vise la place du porteur à cet instant alors que le porteur court : le presseur qui recule ou court avec lui est jugé en retard et laisse sa place (0,8 -> 64,2 fois par match, graines 100 à 199).

**Ce que fera le joueur :** le défenseur qui recule face à un porteur lancé garde son rôle ; il ne le cède que s'il s'est vraiment fait dépasser.

**Classification :** systémique (choix du presseur et du couvreur) ; fusion après la porte 3 (`L106`), avec le `L164c2`.

**Critère d'arrêt :** M1 sous le seuil : pas de code, dette, propriétaire. K1, K2 ou K3 manqué : retrait, propriétaire, pas de seconde version ni coefficient.

**Blocked by :** `L164c2`. **Bloque :** `L187`.

## Piste (avis de Fred, DEC-287)

- Temps de rencontre, une seule fois, dans `movement` : premier instant T où `time_to_reach_s(joueur, place + vitesse × T) <= T`, place bornée au terrain (toujours une réponse, même face à un porteur plus rapide). Cible immobile : résultat identique à aujourd'hui. Ni marge, ni coefficient, ni attribut nouveau.
- Pas de vitesse relative dans la loi : la vitesse de pointe se compte par rapport au sol.
- Lu par `_press_pool`, `_keep` et les choix du presseur et du couvreur. `press_point`, `anticipation.meeting_point` et `gardien.contact` inchangés. Chasseur de ballon libre hors périmètre (cause non mesurée ; s'il est traité un jour, il réutilise une boucle existante).
- Gain plafonné : environ 45 des 64 relais ; ceux d'une passe en vol (cible déjà fixe) restent.
- Risque : porteur qui zigzague, choix qui change à chaque pas ; à lire dans les reprises.

## Étape 1, diagnostic avant tout code

- **M1** : moteur du `L164c2`, graines 0 à 49, situations égales : pour chaque relais réel du presseur, et du couvreur à part, la règle « rencontre » garderait-elle le titulaire ? Compter aussi les relais qu'elle créerait. Borne basse à 95 % de la part nette évitée d'au moins 50 % : coder. Borne haute sous 50 % : ne pas coder. Sinon : graines 50 à 99, une fois, puis propriétaire. Couvreur sous le seuil : exclu du code.
- **M3** (D-41, propriétaire : « Accepter, chercher ensuite (Recommandé) ») : mètres au-dessus de 19,8 km/h des centraux, par rôle, moteurs du `L195` et du `L164c2`, graines 0 à 99. Un rôle qui porte au moins la moitié des + 39 m : cause localisée. Sinon : diffuse, dit au propriétaire.
- Base à jouer : `l164c2_sonde_relais.py`, moteur du `L164c2`, graines 0 à 99 (elle n'existe que sur 100 à 199).

## Critères en match (série unique contre le moteur du `L164c2`, graines 0 à 99)

- **K1** : relais au contact du presseur réduits d'au moins moitié (borne à 95 % ; repère 64,2).
- **K2** : hausse des reprises en 2 s ou moins réduite d'au moins moitié (repère : 23,6 -> 15 au plus).
- **K3** : C1, C2 et C3 du `L164c2` non dégradés.
- Batterie, gardes, `ECRAN-01`, témoins de la règle 4. Total des relais encore hors bande : rapporté, sans réglage.

## Acceptance criteria

- [ ] M1 et M3 lus avant tout code ; contrôle de sonde
- [ ] Tests : cible immobile = loi actuelle ; porteur lancé et défenseur qui recule = titulaire gardé ; défenseur dépassé = relais permis ; porteur plus rapide = temps fini
- [ ] Une série, K1 à K3 ; suite complète ; registre des couches
- [ ] D-98 et D-41 relues ; durée réelle relevée

## Estimation

3 h (analyse et sondes 1 h, développement et tests 1 h, lecture, dettes et clôture 1 h), confiance moyenne. Machine : environ 1 h 30 à 2 h.

## Comments
