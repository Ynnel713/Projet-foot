# L17b: Ballon jouable par un adversaire entre deux touches

**Créé le 07/12/2026** au lancement du lot `L17` (découpage, voir `L17-ballon-au-pied-du-porteur.md`). **Chantier :** `v2-realisme`. Ticket d'origine : `04f` (`.scratch/v2-realisme/issues/04f-ballon-jouable-entre-deux-touches.md`).

**What to build:** entre deux touches, le ballon poussé devant le porteur (`L17a`, `match._place_at_foot`) peut être touché par un adversaire qui l'atteint avant le porteur (même détection de contact que les passes, `match._contacts`) ; la perte de conduite du `04a` est en partie remplacée par ce mécanisme physique, sans double comptage (le tirage du `04a` ne vaut plus que pour la dépossession au contact).

**Blocked by:** `L17a`. **Bloque :** `L27`, `L28`.

**Status:** à faire

## Acceptance criteria

- [ ] Constantes produit et chiffres réels (sourcés ou « non trouvé ») proposés avant le code
- [ ] Réserve A1 du `L17a` (acceptée le 07/12/2026) : avant toute interception, le ballon de la touche suit une trajectoire en coordonnées terrain (point de départ et direction figés à la touche, ballon freiné que le porteur rejoint) ; scènes : porteur qui freine de 7 m/s à 0 en milieu de touche (vitesse du ballon au sol le long de sa course ≥ − 0,1 m/s), virage à 90° (vitesse latérale du ballon bornée)
- [ ] Interceptions entre deux touches tracées
- [ ] Courbe de calibration du `04c` toujours respectée (sous 3 points par tranche)
- [ ] Série avant/après de 100 matchs (PC) ; déterminisme à graine fixée
- [ ] Suite complète verte, compte relevé ; durée réelle comparée à l'estimation

## Comments
