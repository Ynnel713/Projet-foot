# L167: Point de réception aérien, instant exact rejeté par un arrondi

**Status:** à faire (17/12/2026) ; phase 4 (attaque, technique), ajouté à la fin, avant la porte 4 (`L144`) (règle 2) ; amélioration facultative A4 de l'expert au `L163` (constat de DEC-077).

**Origine :** trace M2 du `L163` : dans `anticipation.aerial_attack`, l'instant exact où le ballon repasse sous le plafond du joueur (`portee.first_reachable_s`) est rejeté, la hauteur recalculée à cet instant dépassant le plafond d'environ 4e-16 m (`hauteur.height_at(...)[0] > ceiling`) ; le point retombe sur la grille de 0,1 s (`AERIAL_SAMPLE_S`). À l'écran : la taille et la détente du receveur ne changent son point de réception que par sauts (environ 1,5 m à 15 m/s), souvent pas du tout.

**What to build :** l'instant exact du plafond accepté par construction (il est sous le plafond par définition), pas par une marge de tolérance. Une série avant/après si le comportement change.

**Classification :** local (à confirmer au lancement). **Critère d'arrêt :** posé avant la série.

**Blocked by :** porte 3 (`L106`). **Bloque :** porte 4 (`L144`).

## Estimation

≈ 1 h 30 (analyse 20 min, correction et tests 40 min, série et intégration 30 min), confiance moyenne. Temps machine à part : deux séries de 100 matchs.

## Acceptance criteria

- [ ] Test : à plafond qui varie, le point de réception varie continûment
- [ ] Critères chiffrés posés avant la série ; déterminisme, suite complète, durée réelle relevée

## Comments

- 17/12/2026, Claude : créé à la clôture du `L163` (A4 de l'expert, DEC-077).
- 28/12/2026, Claude, au `L204` (DEC-326) : second défaut du même calcul, trouvé en route : `anticipation.aerial_attack` demande au joueur d'être exactement au point du ballon, sans la portée de sa jambe ni de son corps, comme le faisait `meeting_point` au sol avant le `L204`. Erreur moyenne du point sur les passes en l'air au départ : 0,84 m, contre 0,26 au sol (100 matchs, cloud). L'ajouter au périmètre change le choix des sauteurs : à décider au lancement, avec le propriétaire.
