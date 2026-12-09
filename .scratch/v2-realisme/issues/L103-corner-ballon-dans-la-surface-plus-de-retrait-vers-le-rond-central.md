# L103: Corner : ballon dans la surface, plus de retrait long vers le rond central

**Lot créé le 09/12/2026** (visionnage d'un match par le propriétaire : incohérences jugées rédhibitoires ; propositions de tickets analysées et tranchées par Claude, confrontées au code réel). Constat à l'écran : un corner joué en retrait très long, vers le rond central, alors que la surface est pleine.

**Ce qui existe déjà, lu dans le code (09/12/2026), à confirmer par le diagnostic :**

- Le corner est joué comme toute passe (`restart.py`, ticket `v2-collectif/29`) : réussite, receveur libre, progression, puis Decisions. Un coéquipier libre loin dans l'axe peut donc l'emporter sur un centre dans la surface encombrée.
- Le vrai choix de la cible (zone visée, rentrant, sortant, court) est prévu au `L61` (`16d`, Corners), vague 2, après `L39`, `L59`, `L60`. Ce ticket est un garde-fou d'ici là, jugé rédhibitoire à l'écran.

**What to build :**

1. **Diagnostic** : corners par match et destination (surface, à moins de 25 m du point de corner hors surface, au-delà), et ce qui suit (tir, perte, contre-attaque concédée).
2. **Cibles du corner limitées** aux coéquipiers dans la surface, plus un corner court vers un coéquipier à moins de 15 m du point de corner ; plus de retrait au-delà. Le choix entre ces cibles reste celui de toute passe. Seuils à proposer au propriétaire avant le code.
3. **Le `L61` remplace ce garde-fou** par le choix complet de la cible (Corners, Vision, Decisions).

**Attributs :** Decisions et Vision (choix parmi les cibles admises), Crossing (exécution, inchangée ; Corners au `L61`). Rayons et règle anti double comptage : `docs/CARTE_ATTRIBUTS_V2.md`.

**Blocked by :** aucun lot ouvert.

**Lien :** `L60` (placement sur corner), `L61` (choix complet de la cible : remplace ce garde-fou), `L64` (validation des coups de pied arrêtés).

**Bloque :** `L61`, `L80`.

**Status:** à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 15 min |
| Diagnostic (mesure) | 20 min |
| Développement | 30 min |
| Tests | 25 min |
| Intégration et vérifications | 30 min |
| **Total** | **2 h 00** |

Confiance : élevée. Temps machine à part : série diagnostic de 100 matchs, série avant/après de 100 matchs (environ 10 min chacune, PC), suite complète.

## Acceptance criteria

- [ ] Diagnostic rapporté (100 matchs, PC) : destination des corners et suites
- [ ] Seuils validés par le propriétaire avant le code
- [ ] Scène : surface pleine, coéquipier libre au rond central : le corner va dans la surface (ou court, à moins de 15 m), jamais au rond central
- [ ] En match (100 matchs, PC) : plus aucun corner au-delà de la distance du corner court hors de la surface ; buts sur corner et corners par match dans le bruit ou écart expliqué
- [ ] Déterminisme à graine fixée (deux exécutions, PC) ; suite complète passée

## Comments

