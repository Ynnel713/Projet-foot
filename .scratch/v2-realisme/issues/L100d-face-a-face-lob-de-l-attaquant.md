# L100d: Face-à-face : lob de l'attaquant

**Lot créé le 09/12/2026** (revue du découpage du `L100` par le propriétaire, point 2 : le lob de l'attaquant n'avait pas de ticket ; le `L40c` est la passe lobée).

**Partage avec le `L84` (réserve A1 de l'expert, tranchée par le propriétaire le 09/12/2026 : « Oui, et retirer le lob du L84 »)** : **le `L100d` porte le lob de l'attaquant par-dessus le gardien** (penchant « Likes To Lob Keeper » compris) ; le `L84` garde le piqué et les finitions placée, puissante, enroulée. Pas de double implémentation ni de double comptage de Technique et Composure.

**What to build :** le lob devient une option du scoring de l'attaquant en face-à-face (`L100c`) : ballon qui passe au-dessus du gardien avancé (mécanique de la passe lobée du `L40c`, hauteur du `L33`), réussite selon le lobeur contre le gardien.

**Attributs :** Technique, Composure (attaquant) contre Aerial Reach, Positioning (gardien). `docs/CARTE_ATTRIBUTS_V2.md`.

**Périmètre (option A, tranchée par le propriétaire le 09/12/2026) :** après la calibration (même place que le `L84`). D'ici là, la distribution des issues et la conversion mesurées par le `L106` sont **sans lob, donc incomplètes** (noté dans le `L106`). Ce lot a sa propre mesure après la calibration : les 8 métriques du `L106` remesurées avec le lob.

**Constantes :** à figer dans ce ticket avant le code.

**Blocked by :** `L40c` (passe lobée), `L100c`, `L33` (livré), la calibration. Plus le `L84`, qui ne porte plus le lob (décision du 09/12/2026).

**Lien :** `L106`.

**Status:** à faire

## Estimation

| Poste | Durée |
|---|---|
| Analyse | 20 min |
| Développement | 50 min |
| Tests | 25 min |
| Intégration et vérifications | 25 min |
| **Total** | **2 h 00** |

Confiance : faible (dépend du `L40c`). Temps machine à part : série avant/après de 100 matchs, suite complète.

## Acceptance criteria

- [ ] Constantes figées dans le ticket avant le code
- [ ] Scène : gardien avancé à 5 m, attaquant à 12 m : lob tenté et réussi selon Technique contre Aerial Reach ; gardien sur sa ligne : pas de lob
- [ ] En match (100 matchs, PC, avant/après) : taux de lob non nul ; les 8 métriques du `L106` remesurées avec le lob (distribution et conversion complètes)
- [ ] Déterminisme ; suite complète passée

## Comments

