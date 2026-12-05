# 05: Défenseurs centraux : stoppeur, libéro relanceur, défenseur de zone

**Chantier :** `v2-styles-joueurs`. **Priorité :** P1 (1 346 DC dans la base, aujourd'hui tous identiques). **Catégorie :** comportement.

**Status:** ouvert (05/12/2026, chantier validé par le propriétaire)

**Catalogue redéfini par le propriétaire le 05/12/2026** (19 styles, qui est le joueur et non une consigne d'équipe, `spec.md`) : ce ticket est mis à jour en conséquence.

**En clair :** les deux défenseurs centraux d'une équipe ne font plus la même chose. Le stoppeur suit l'attaquant qui décroche jusqu'au milieu au lieu de le laisser au milieu adverse. Le défenseur de zone, bien placé et attentif plutôt que combatif, tient sa zone et la ligne au lieu de suivre son joueur. Le libéro relanceur avance balle au pied quand le terrain devant lui est libre et cherche la passe verticale.

**What to build :** (un changement de comportement à la fois, une série chacun)
1. Stoppeur : quand l'attaquant qu'il marque décroche, il le suit plus loin hors de la ligne (distance de suivi propre au style) ; un partenaire couvre derrière (mécanisme de compensation existant, `v2-collectif/09`).
2. Défenseur de zone : tient sa zone et la ligne, ne sort pas sur l'attaquant qui décroche (le laisse au milieu) ; désigné en priorité pour couvrir la profondeur derrière un stoppeur qui sort (`bloc` : `DEPTH_DROP_M`, ticket `v2-realisme/10c`).
3. Libéro relanceur : en construction, préférence pour la conduite vers l'avant quand l'espace devant est libre et pour la passe verticale ; la réussite reste à Dribbling, Passing, Vision (R1).

**Anti double comptage :** le style ne change ni la distance de marquage (Marking), ni la vitesse (Pace), ni la réussite des passes.

## Acceptance criteria
- [ ] Trois séries avant/après de 100 matchs, une par style ; buts et tirs dans le bruit ou écart expliqué
- [ ] Stoppeur : distance moyenne de suivi d'un attaquant qui décroche plus grande que le défenseur central par défaut (seuil posé au lancement) ; défenseur de zone : sorties hors de la ligne moins fréquentes ; libéro relanceur : conduites et passes verticales des DC par match
- [ ] Une charnière stoppeur + défenseur de zone concède moins d'appels gagnants dans le dos qu'une charnière stoppeur + stoppeur (banc apparié)
- [ ] Déterminisme, suite complète, diff moteur ≤ 400 lignes

## Estimation
Analyse 45 min, développement 1 h 45, tests 45 min, vérifications 30 min. **Total 3 h 45.** Confiance moyenne. Temps machine : quatre séries de 100 matchs (≈ 40 min), une à la fois.

**Blocked by :** 02.

## Comments
