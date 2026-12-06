# 05b: Stoppeur : suivi continu de l'attaquant qui décroche

**Chantier :** `v2-styles-joueurs`. **Priorité :** P1. **Catégorie :** comportement (change le jeu).

**Status:** ouvert (06/12/2026, découpé du ticket 05 sur décision du propriétaire : « On decoupe »)

**En clair :** le stoppeur sort sur l'attaquant qui décroche et l'accompagne jusqu'au milieu, au lieu de le laisser au
milieu adverse. Premier essai au ticket 05 (refusé) : il sortait deux fois plus souvent, mais pas plus loin, par petites
sorties répétées.

**Acquis du ticket 05 :** rôle `stoppeur` (`roles.STOPPEUR`, `STYLE_ROLE`), intensité du style appliquée ; essai de code
dans `mesures/05b-essai-stoppeur.patch` (`defense._stoppers_follow` : couloir de `ZONE_WIDTH_M`, portée
`STOPPER_FOLLOW_M` = 10 m fois l'intensité au-delà de sa place, sortie couverte du 10b ; le patch contient aussi
l'ancienne version du défenseur de zone, avant la réserve A5).

**Mesures du premier essai (06/12/2026, PC, `mesures/05-releve-*.json`, 38 matchs) :** sorties en marquage du stoppeur
33,8 -> 74,0 par 90 min ; avance moyenne au plus loin de chaque sortie sur le partenaire de champ le plus reculé
8,4 -> 7,3 m (critère ≥ 10,4 m non atteint) ; temps à plus de 10 m devant 0,19 -> 0,33 min par 90. Série de 100 matchs :
buts − 0,41 [− 1,06 ; + 0,24] ; appels dans le dos − 9,8 par match, appels en arc + 8,2 (significatifs). Banc apparié
(Angers, 40 graines) : appels gagnants dans le dos concédés, stoppeur + zone 0,85 contre stoppeur + stoppeur 0,80, sans
différence (événement trop rare).

**What to build :**
1. Suivi continu (A1 et A4 de l'expert, ticket 05) : une fois le marquage pris, le stoppeur le garde tant que l'attaquant
   reste sous la portée plus une marge et dans le couloir plus une tolérance, sur le modèle du titulaire (`_keep`,
   `HOLD_MARGIN_S`) ; marges à proposer au propriétaire.
2. Mesurer les bascules d'affectation par stoppeur et par 90 min, et la durée médiane d'une sortie, avant et après.
3. Banc apparié refait avec plus de puissance (plus de graines, trois équipes) et un indicateur plus fréquent (ballons
   reçus dans le dos de la ligne quelle que soit la passe), à valider par le propriétaire avant la mesure.

**Anti double comptage :** Marking règle la distance de marquage, Pace la course.

## Acceptance criteria
- [ ] Stoppeur : avance moyenne au plus loin de chaque sortie en marquage ≥ référence + 2 m (relevé de 38 matchs)
- [ ] Bascules d'affectation : au plus une par oscillation dans la scène de test (attaquant à ± 0,5 m d'un seuil)
- [ ] Banc apparié : stoppeur + défenseur de zone concède moins qu'une charnière stoppeur + stoppeur (IC95 hors de 0)
- [ ] Série de 100 matchs : buts et tirs dans le bruit, ou écart expliqué ; déterminisme, suite complète

## Estimation
Analyse 20 min, développement 1 h, tests 30 min, mesures et vérifications 45 min. **Total 2 h 35.** Confiance moyenne.
Temps machine : une série de 100 matchs (≈ 19 min), deux relevés (≈ 8 min), banc apparié (≈ 25 min).

**Blocked by :** 05 (rôles des centraux).

## Comments
