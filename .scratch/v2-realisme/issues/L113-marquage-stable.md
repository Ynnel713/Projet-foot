# L113: Marquage stable (P1 du `L112`)

**Origine :** `L112` (audit du déplacement sans ballon, 10/12/2026, 100 matchs, PC) : un attaquant resté dans les 25 m du but est marqué par l'équipe un pas, puis plus au suivant (ou l'inverse) : 4,2 changements de rôle par joueur et par minute (27 %), et avec le marquage gagné ou perdu pour une autre raison, 40 % des changements de rôle et 57 % des allers-retours en 2 s. Le presseur, la couverture et les zones gardent leur titulaire (`DefensiveRoles._keep`) ; le marquage non (`_closest_to`, `defense.py`).

**Décision du propriétaire (10/12/2026) :** « Décision : accepte A1, A2, A3 comme réserves bloquantes. Clôture L112 en diagnostic seulement et commite la sonde L98c + rapport, sans correctif moteur. P1 est bloqué jusqu’à : (A1) mesure exacte de la cause du clignotement de marquage ; (A2) ouverture de L112b avec équipe en possession, double comptage Teamwork et trace complète ; (A3) invariants en m/s hors mouvement du ballon, par rôle. Ensuite P1→P4 séquentiels, une correction par ticket, mesure avant/après et effets secondaires (pressing, couverture, compacité, fatigue, transitions, attaquant). Si P1 dégrade couverture/pressing, stop et retour diagnostic. »

**What to build :** une seule correction, à choisir d'après la cause mesurée au `L112b` (réserve A1 du `L112`) : par exemple marge du titulaire du marquage dans `_leaves_uncovered` (`HOLD_MARGIN_S`, comme la couverture) et réservations stables, et/ou titulaire gardé sur le choix du marqueur (`_keep`). Sans constante produit nouvelle ; toute constante nouvelle est proposée au propriétaire avant le code.

**Mesure avant/après** (100 matchs par état, mêmes graines, PC) : changements de rôle et allers-retours (sonde `scripts/sonde_trace_sans_ballon.py`), invariants en m/s par rôle du `L112b` ; effets secondaires : pressing, couverture, compacité du bloc, fatigue, transitions (buts, xG, tirs), attaquants. **Si la couverture ou le pressing se dégradent : arrêt et retour au diagnostic.**

**Blocked by :** `L112b` (cause exacte du marquage, équipe en possession, doubles comptages, invariants).

**Lien :** `L112` (P2 à P4 ensuite, dans l'ordre, une correction par ticket), `L98b`, `L54` (validation de la défense).

**Status:** à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse (d'après le `L112b`) | 20 min |
| Développement | 40 min |
| Tests de scène | 40 min |
| Mesures et lecture (effets secondaires compris) | 1 h |
| Intégration et vérifications | 40 min |
| **Total** | **3 h 20** |

Confiance : faible (dépend de la cause trouvée au `L112b`). Temps machine à part : sonde de trace et banc avant/après (environ 20 et 10 min par état, PC), suite complète.

## Acceptance criteria

À préciser au lancement, d'après le `L112b`, avant le code :
- [ ] Changements de rôle dus au marquage et allers-retours en baisse (cible chiffrée au lancement)
- [ ] Pressing et couverture non dégradés (sinon arrêt et retour au diagnostic) ; compacité, fatigue, transitions et attaquants dans le bruit
- [ ] Invariants du `L112b` respectés
- [ ] Tests de scène ; déterminisme ; suite complète passée

## Comments
