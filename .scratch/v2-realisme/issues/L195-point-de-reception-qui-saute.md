# L195: Point de réception qui saute quand la passe arrive

**Status:** à faire ; phase 2, ajouté avant la porte 2 (règle 2 de l'ordre unique des phases) ; non lancé (propriétaire, 23/12/2026 : « Créer le ticket, arrêter là »)

**Origine :** porte 2 (`L54a`), deux rouges confirmés : ligne 2 (allers-retours de rôle en 2 s, défense en replacement, + 25,1 % sur 200 graines) et ligne 6 (coulissement sur 5 s, − 5,7 %). Diagnostic fait au `L54a` (M0, M1 ; Fred, DEC-254) : pas d'autre diagnostic à prévoir.

**Ce que fera le joueur :** quand une passe arrive, le receveur vise l'endroit où il va vraiment toucher le ballon, jusqu'au contact ; les défenseurs ne lâchent plus leur homme un dixième de seconde pour le reprendre aussitôt.

**Classification :** systémique (cause : ce point guide le receveur, l'organisation de la défense, le gardien et l'attaque de la surface) ; fusion après la porte 2 verte. **Critère d'arrêt :** une seule série ; un critère manqué : retour au propriétaire, sans seconde version.

**Blocked by :** rien. **Bloque :** la porte 2 (`L54a`), donc `L54b`, `L54c`, la phase 3 et la fusion dans `main`.

## Cause (établie au `L54a`)

- `anticipation.meeting_point` (`v2engine/anticipation.py:95`), mis par le `L164b` sur le temps d'arrivée commun, exige que le **centre** du joueur atteigne un point de la trajectoire, sur une grille de 0,1 s, sans compter sa portée de contact. Près de la réception, le point proche est jugé inatteignable et la recherche saute plus loin.
- M0 (`L54a-m0-scene.log`) : receveur arrêté, ballon à 10 m/s ; à 1,5 m de lui, le point visé passe de 62,25 à 67,81 m.
- M1 (`L54a-m1-lecture.log`, 36 matchs, graines 100 à 135) : `meeting_point` seul remis à son ancienne loi, ligne 2 à 2,512 par minute (porte 1 : 2,552 ; aujourd'hui : 3,138), ligne 6 à 0,2665 (0,2701 ; 0,2541), suivis repris après 0,1 s 91 par match (90 ; 368).
- L'ancienne loi n'est pas la correction : elle suppose la vitesse de pointe atteinte tout de suite.

## Direction (Fred, niveau 3, DEC-254 ; aucune constante nouvelle)

- Dans `meeting_point` seul, en gardant le temps d'arrivée commun du `L164b` et la lecture des passes.
- Portée de contact existante du receveur, `match.RECEIVER_REACH_M` (1,0 m ; `match.py:2080`), avec la forme de `occasion._arrives_by` ; `TOUCH_M` (0,41 m) laisserait le saut possible entre 0,41 et 1,0 m.
- Entre deux instants de la grille, tester aussi le passage du ballon au plus près du joueur (comme `match._contacts`) : à 15 m/s, le ballon avance de 1,5 m par pas. Ne pas affiner le pas.
- Interdit : marge, durée minimale de rôle, exception par poste.
- À vérifier avant le code : la portée du gardien, qui lit le même point ; l'import (`match` importe `anticipation`).

## Acceptance criteria (écrits avant le code)

- [ ] Scènes (ballon de 5 à 30 m/s, écart de 0 à 1 m, receveur arrêté ou lancé) : tant que le ballon doit passer à sa portée, le point visé ne va jamais au-delà du passage au plus près
- [ ] Série de 100 matchs (graines 0 à 99, PC) : ligne 2 ≤ 2,68 par minute ; ligne 6 ≥ 0,2575 ; suivis repris après 0,1 s ≤ 100 par match
- [ ] D-21 non dégradée : passes non perdues avec un seul adversaire sur la ligne, 0,632 aujourd'hui ; écart apparié au-dessus de − 0,032 (bande de 5 %, DEC-155) ; durée d'un match + 5 % au plus
- [ ] Batterie, gardes des dettes, déterminisme ; buts, tirs et face-à-face rapportés ; réceptions de face en information ; suivis repris après 0,2 à 0,3 s en information (92 à la porte 1, 181 aujourd'hui, 96 avec l'essai M1)
- [ ] Lignes 9 (pressings récupérateurs) et 15 (courses rapides) rapportées contre le `L188` et contre `236986c` : part du défaut dans D-82 et la dette n° 17
- [ ] Registre des couches relu ; suite complète ; durée réelle relevée

## Puissance (déclarée avant la série, DEC-148)

100 matchs, dispersions du `L54a` : ligne 2, erreur type 0,029, effet attendu − 0,6 par minute, seuil à plus de 4 erreurs types de la valeur de l'essai M1 ; ligne 6, erreur type 0,0011, seuil à 8 erreurs types ; D-21, plus petit écart vu huit fois sur dix 0,017 (`L188`, demi-largeur 0,012), sous la bande de 0,032. Le reste de la ligne 6 (− 1,3 %) n'est pas attendu du correctif.

## Après la livraison : porte 2 rejouée sur le nouveau moteur

Toutes les séries du candidat : six sondes de la porte, banc sur 200 graines, K1 et D-50, grappes, « 99 contre 11 », suite. Les références restent. À écrire au contrat avant : les références `L188` (lignes 9, 13, 15 et gardes) contiennent le défaut ; une sortie de bande se lit aussi contre `236986c`.

## Estimation

Analyse 25 min, développement 35 min, tests 35 min, mesures et clôture 55 min : **2 h 30**, confiance moyenne (effet du correctif non mesuré). Machine, à part : environ 1 h pour le ticket, puis environ 2 h 30 pour la porte.

## Comments
