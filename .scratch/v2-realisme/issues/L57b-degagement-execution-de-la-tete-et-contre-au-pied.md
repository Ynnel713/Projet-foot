# L57b: Dégagement, exécution de la tête et contre au départ du pied

**Status:** à faire (en attente de la décision du propriétaire : coder l'exécution sans corriger la direction)

**Origine :** découpage du `L57` (DEC-249). Phase 2, avant la porte 2 (`L54`). Porteur de la dette D-61.

**Blocked by :** `L57a`. **Bloque :** `L57c`, porte 2 (`L54`), `L58`, `L80`.

## What to build (DEC-249)

- **Tête :** vitesse **totale** donnée par le choc (`tete.header_max_speed_mps`), à 45° (`hauteur.MAX_LAUNCH_ANGLE_DEG`), départ à la hauteur du contact ; distance émergente ; écart selon Heading seul (propriétaire, 23/12/2026 : « Heading seul (Recommandé) »).
- **Pied :** la valeur du dégagement compte le contre au départ (`decision.launch_blocked`).
- **Direction :** inchangée (droit devant) ; dette D-80.

## Contrat (critères de Fred, avant le code)

- **Classification :** systémique ; fusion après la porte 2.
- Tête, dans ses 35 m : premier toucher entre 13 et 23 m (base 29,7 ; réel 17,1) ; touchés en 0,2 s ou moins 10 % au plus (base 20,0 %).
- Pied, dans ses 35 m : touchés en 0,3 s ou moins 18 % au plus (base 36,9 %).
- Batterie, gardes DEC-155. Témoins : axe, écart latéral, angle, tirs adverses dans les 10 s d'un dégagement, mètres dégagés par ballon disputé à Heading 99 contre 11 et 75 contre 45 (au-delà de × 1,5 à 75 contre 45 : propriétaire).
- **Critère d'arrêt :** un critère non tenu : propriétaire, pas de seconde version.

## Diagnostic de la direction (M2, M4 ; aucun code moteur)

- M2 (`L57-m2-directions.log`) : grille actuelle, tête : angle médian 10°, 17 % à plus de 30° de l'axe, 1,6 m vers sa touche.
- M4, réel (`L57b-m4-reel.log`, règle écrite avant) : départ hors de l'axe, vers l'extérieur 67,8 % [60,0 ; 75,1] (tête) et 76,5 % [70,1 ; 83,0] (pied) : choix ; touches exclues, 52,9 et 43,4 % (l'extérieur passe surtout par la touche). Côté d'où vient le ballon : tête 49,9 % (ambigu), pied 70,8 %.
- Prix réel de la perte : xG adverse en 10 s, 16,5 à 25 m : axe 0,029, côté 0,004 ; touche : 0 tir sur 399.
- Rejeu sur les photos (`L57b-m4-photos.log`) : tête 37 % à plus de 30° et 1,4 m, pied 6 % et - 2,7 m : règle (40 % et 2 m) non tenue. Cause non établie : D-80.

## Estimation

2 h 15 (développement 40 min, tests 30, mesures et lecture 25, documentation et revue 40), confiance moyenne. Machine à part : environ 45 min.

## Comments
