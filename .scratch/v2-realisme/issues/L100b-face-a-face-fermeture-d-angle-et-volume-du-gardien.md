# L100b: Face-à-face : fermeture d'angle et volume de blocage du gardien

**Lot créé le 09/12/2026**, par découpage du `L100` (cahier des charges du propriétaire et sa revue, 09/12/2026). Le gardien « prend un maximum de place pour gêner l'attaquant ».

**Ce qui existe déjà, lu dans le code (09/12/2026) :** placement sur la bissectrice et avancée en face-à-face (`03b`, `03e`, `L35`) ; portée du gardien sur un tir (réaction, portée debout, plongeon : `shooting.keeper_profile`, `03b1`, `03d`) ; hauteur visée du tir (`L33`, livré).

**What to build :**

1. **Fermeture d'angle** : Positioning et Anticipation déterminent la réduction d'angle offerte au tireur, avec un effet direct sur la précision du tir (`L33`).
2. **Volume de blocage 3D** : largeur x hauteur x allonge du gardien avancé, selon la hauteur du tir (`L33`) ; un tir bas et un tir haut ne rencontrent pas le même volume.
3. **Le tir à angle fermé est fortement pénalisé** : c'est de là que doit émerger la feinte (`L100c`), pas d'une règle.

**Attributs, par rôle :**

| Rôle | Attributs |
|---|---|
| angle fermé | Positioning, Anticipation |
| volume de blocage | Jumping Reach, Agility |
| hauteur du tir rencontrée | `L33` (lien explicite) |

Le `L100a1` donne Aerial Reach et Agility à l'allonge du plongeon dans les pieds : aligner les deux lots à cette vérification (remarque A3 de l'expert, 09/12/2026). Vérifier le double comptage avec `keeper_profile` (Reflexes, Agility déjà dans la portée sur un tir) : `docs/CARTE_ATTRIBUTS_V2.md`.

**Constantes :** à figer dans ce ticket après la série du `L100a1`, **avant le code et avant le `L106`** (qui les mesure).

**Blocked by :** `L100a1`, `L33` (livré : hauteur du tir).

**Lien :** `L106`, `L100c`.

**Bloque :** `L100c`.

**Status:** à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 30 min |
| Développement | 1 h 15 |
| Tests | 30 min |
| Intégration et vérifications | 40 min |
| **Total** | **2 h 55** |

Confiance : faible (géométrie 3D à brancher sur le tir existant). Temps machine à part : série avant/après de 100 matchs, suite complète.

## Acceptance criteria

- [ ] Constantes figées dans le ticket avant le code
- [ ] Scène : même tir, gardien avancé bien placé contre mal placé : précision et chance de but plus faibles face au bien placé ; tir bas et tir haut face au même gardien : volumes différents
- [ ] En match (100 matchs, PC, avant/après) : les 8 métriques du `L106` ; conversion dans les repères ; buts dans le bruit ou écart expliqué
- [ ] Déterminisme ; suite complète passée

## Comments

