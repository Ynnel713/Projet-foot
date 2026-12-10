# L113: Suivi du pressing d'équipe stable (P1 révisé par le `L112b`)

**Origine :** `L112` (audit du déplacement sans ballon, 10/12/2026, 100 matchs, PC) : un attaquant resté dans les 25 m du but est marqué par l'équipe un pas, puis plus au suivant (ou l'inverse) : 4,2 changements de rôle par joueur et par minute (27 %), et avec le marquage gagné ou perdu pour une autre raison, 40 % des changements de rôle et 57 % des allers-retours en 2 s. Le presseur, la couverture et les zones gardent leur titulaire (`DefensiveRoles._keep`) ; le marquage non (`_closest_to`, `defense.py`).

**Décision du propriétaire (10/12/2026) :** « Décision : accepte A1, A2, A3 comme réserves bloquantes. Clôture L112 en diagnostic seulement et commite la sonde L98c + rapport, sans correctif moteur. P1 est bloqué jusqu’à : (A1) mesure exacte de la cause du clignotement de marquage ; (A2) ouverture de L112b avec équipe en possession, double comptage Teamwork et trace complète ; (A3) invariants en m/s hors mouvement du ballon, par rôle. Ensuite P1→P4 séquentiels, une correction par ticket, mesure avant/après et effets secondaires (pressing, couverture, compacité, fatigue, transitions, attaquant). Si P1 dégrade couverture/pressing, stop et retour diagnostic. »

**Révision par le `L112b` (10/12/2026, validé expert + QC) :** le marquage des attaquants à 25 m ou moins du but n'est pas en cause (6 pas sans marqueur sur 1 147 454, 100 matchs, PC). Le clignotement relevé au `L112` est le **suivi du pressing d'équipe** (`DefensiveRoles.update`, fin : les partenaires dont le tirage de Teamwork suit prennent en marquage un receveur à `FOLLOW_M` = 15 m ou moins du porteur) : 2,02 changements de rôle par joueur et par minute, 23 % des allers-retours en 2 s ; 57 % des lâchers quand le receveur sort du rayon de 15 m (plafond : 68 % de ces lâchers ont lieu pendant une passe, où la sonde mesure depuis la position et le moteur depuis le point de réception ; ballon tenu, sûrs : 18 % des lâchers).

**What to build :**
1. Diagnostic d'abord (sonde du `L112b`) : « sorti du rayon » mesuré depuis le point de réception du moteur pendant les passes ; part réelle du seuil de 15 m.
2. Une seule correction, si le diagnostic la confirme : le suiveur en place garde son receveur au-delà de `FOLLOW_M` d'une marge, la distance qu'il parcourt en `HOLD_MARGIN_S` (hystérésis du même type que celle du central, `_leaves_uncovered`) ; sans constante produit nouvelle ; toute constante nouvelle est proposée au propriétaire avant le code.

**Mesure avant/après** (100 matchs par état, mêmes graines, PC) : changements de rôle et allers-retours (sonde `scripts/sonde_trace_sans_ballon.py`), invariants par rôle du `L112b` aux paliers de 5 et 10 m/s (tableau du `L112b`, même sonde, PC) ; effets secondaires : pressing, couverture, compacité du bloc, fatigue, transitions (buts, xG, tirs), attaquants. **Si la couverture ou le pressing se dégradent : arrêt et retour au diagnostic.**

**Blocked by :** aucun (`L112b` livré le 10/12/2026).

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

Confiance : faible (dépend du diagnostic depuis le point de réception). Temps machine à part : sonde de trace et banc avant/après (environ 20 et 10 min par état, PC), suite complète.

## Acceptance criteria

À préciser au lancement, d'après le `L112b`, avant le code :
- [ ] Changements de rôle dus au suivi du pressing et allers-retours en baisse (cible chiffrée au lancement, d'après le diagnostic)
- [ ] Pressing et couverture non dégradés (sinon arrêt et retour au diagnostic) ; compacité, fatigue, transitions et attaquants dans le bruit
- [ ] Invariants du `L112b` respectés
- [ ] Tests de scène ; déterminisme ; suite complète passée

## Comments
