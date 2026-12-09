# L100a2: Face-à-face : faute du gardien et penalty

**Lot créé le 09/12/2026**, par découpage du `L100a` (revue du propriétaire du 09/12/2026, points 6 et 9 : le modèle de faute est séparé pour ne pas alourdir l'engagement et le plongeon).

**What to build :**

1. **Modèle** : `p_faute | plongeon = f(timing tardif, contact ballon avant l'homme)`.
2. **Contact ballon d'abord = légal** : un plongeon qui touche le ballon (plongeon gagné, déviation au `L93`) n'est jamais une faute.
3. **Timing tardif** : selon Decisions et Composure (le lucide s'engage à temps).
4. **Sanction** : penalty dans la surface, coup franc direct hors de la surface (règles existantes) ; gravité par l'arbitre (`L65`), carton au `L86`, sévérité raffinée au `L68`.

**Attributs :** Decisions, Composure (gardien) ; aucun autre (Aggression ne joue plus pour le gardien, `L100a1`). `docs/CARTE_ATTRIBUTS_V2.md`.

**Constantes proposées (figées avant le code, délégation du propriétaire du 08/12/2026) :**

- Faute seulement sur un plongeon raté (le gardien ne touche pas le ballon d'abord).
- `p_faute = 0,20` pour un engagement à temps ; `0,45` s'il est tardif (attaquant à moins de 0,8 m à l'engagement).
- Part des engagements tardifs selon `r(moyenne Decisions, Composure)` : 30 % à 11, 20 % à 55, 10 % à 99 (au tirage de `d_commit`, `L100a1`).
- Attendu : penalties 5 à 10 % des face-à-face où le gardien s'engage (plongeon raté environ 40 % x faute environ 0,2 à 0,25).

**Blocked by :** `L100a1`, `L65` (arbitre : ce qu'il voit, gravité). Le `L68` ne bloque pas (décision du propriétaire du 09/12/2026) : un contact gardien-attaquant dans la surface n'est pas une faute tactique ; le `L68` raffinera la sévérité plus tard.

**Lien :** `L68` (sévérité, après), `L86` (cartons), `L93`, `L106`.

**Status:** à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 15 min |
| Développement | 45 min |
| Tests | 30 min |
| Intégration et vérifications | 30 min |
| **Total** | **2 h 00** |

Confiance : moyenne (dépend de ce que le `L65` mettra en place). Temps machine à part : série avant/après de 100 matchs, suite complète.

## Acceptance criteria

- [ ] Constantes confirmées par la série du `L100a1`
- [ ] Scène : plongeon qui touche le ballon d'abord : jamais de faute (test) ; engagement tardif : plus de fautes qu'à temps
- [ ] En match (100 matchs, PC, avant/après) : penalties 5 à 10 % des face-à-face engagés ; distribution des issues du `L106` dans la cible
- [ ] Déterminisme ; suite complète passée

## Comments

