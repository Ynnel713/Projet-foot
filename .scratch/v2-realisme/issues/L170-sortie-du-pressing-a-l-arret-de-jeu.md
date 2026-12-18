# L170: Sortie du pressing d'équipe à l'arrêt de jeu (reprise du `L08c`, partie (a) de DEC-122)

**Status:** à faire (18/12/2026) ; phase 1, ajouté à la fin, avant la porte 1 (`L142`) (règle 2) ; créé par la décision du propriétaire du 18/12/2026 au `L169` : « (a) seulement » (DEC-122).

**Origine :** diagnostic `L169` (DEC-121, DEC-122) : la règle de sortie DEC-074 du `L08c`, rejouée à l'identique (100 empreintes sur 100), laisse 6,5 % des contre-pressings au-delà de 10 s ; 60,8 % [58,1 ; 63,5] de ces épisodes longs se passent surtout ballon mort ou libre (81 % du temps en jeu arrêté, médiane 34,8 s). À l'écran : après une touche ou une faute, l'équipe reste en mode pressing et ses suiveurs reprennent leur marquage sur le joueur qui remet en jeu, comme si la perte venait d'arriver.

**What to build :** la règle DEC-074 du `L08c` (texte dans `scripts/sonde_courses_pressing.py`, mode contrefactuel) complétée par la seule partie (a) de DEC-122 : l'épisode de pressing d'équipe se termine dès que le ballon est mort (`ball.restart` non nul) ; `TRIGGER_S` retiré ; le reste du texte du `L08c` inchangé (sans receveur proche : l'épisode continue, dette D-34). À l'écran : à l'arrêt de jeu, tous se replacent ; après la remise, seuls les déclencheurs existants (passe en retrait, réception en reculant, contrôle raté) relancent un pressing.

**Méthode :** palier d'entrée sans code moteur d'abord : la règle (a) ajoutée au mode contrefactuel de la sonde, 100 matchs, graines 0 à 99, PC (environ 15 min) ; le code moteur seulement si C0 est tenu.

**Classification :** systémique (organisation collective sans ballon : pressing, marquage, compacité, comme DEC-074) ; fusion après la porte 1. **Critères (posés avant le code, DEC-122) :**
- C0, palier d'entrée sans code : contre-pressings au-delà de 10 s ≤ 5 % (seuil DEC-078). Manqué : retour au propriétaire, sans code, sans seconde version.
- Après code, 100 matchs appariés, graines 0 à 99, PC : C3 même seuil (médiane, quartiles, 95e centile) ; C4 : 0 pas de simulation en pressing d'équipe pendant un arrêt de jeu ; C2 : 0 receveur inatteignable gardé ; instrument : ≥ 95 % des courses gagnées à 0-1 m ; porte 1 : compacité autour du ballon et couverture du presseur dans ± 5 % ; témoins en bande ± 5 % : buts, tirs, face-à-face, récupérations en 5 s. Un critère manqué : arrêt et retour au propriétaire.
- Résiduel post-(a) mesuré cause par cause (règle de cause du `L169`) : il décide de la dette D-34 (partie (b), pressings tenus) sur données.

**Blocked by :** aucun. **Bloque :** porte 1 (`L142`) ; `L08b` (DEC-073).

## Estimation

≈ 3 h 30 (palier d'entrée 30 min, code et tests de scène 1 h 15, séries et lecture 1 h, registre des couches, rapport et clôture 45 min), confiance moyenne. Machine à part : palier 15 min, séries avant/après 2 × 12 min, sonde 12 min, suite 7 min.

## Acceptance criteria

- [ ] C0 tenu avant tout code
- [ ] C3, C4, C2, instrument, porte 1 tenus ; témoins lus
- [ ] Résiduel post-(a) classé par cause ; D-34 mise à jour
- [ ] Registre des couches à jour (ligne `MARQUAGE`)

## Comments

- 18/12/2026, Claude : créé à la clôture du `L169` (DEC-122).
