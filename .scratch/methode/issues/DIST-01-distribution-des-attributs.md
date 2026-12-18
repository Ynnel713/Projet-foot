# DIST-01: Pré-audit de distribution des attributs branchés

**Status:** ouvert, non démarré (créé le 18/12/2026, DEC-123) ; section « Outillage et méthode » ; démarrable.

**What to build :** pour chacun des 34 attributs branchés (onglet « Fait », section 3), sur l'ensemble des joueurs de la base : moyenne, écart-type, médiane, percentiles 10, 25, 50, 75, 90 ; colonne verdict `homogène` / `hétérogène` (seuil : écart-type inter-attributs au-delà de 5 points) ; note sur la plage réellement peuplée (attributs avec peu de joueurs sous 40 ou au-dessus de 80). Sortie : `.scratch/v2-realisme/mesures/dist-01.md`.

**Pré-tâche incluse (pas de ticket propre) :** lire dans le code 3 à 4 mappings attribut → effet, au moins un par famille (physique, mental, technique, gardien) ; classer chacun `linéaire`, `saturant`, `seuil` ou `autre` ; consigner dans `dist-01.md` (ou `dist-01-mappings.md`).

**Classification :** mesure seule (aucun code moteur). **Critère d'arrêt :** à poser au lancement.

**Blocked by :** aucun. **Bloque :** `ATT-01c`, `SCURVE-01`.

**Écarts à la demande (tranchés le 18/12/2026, DEC-123) :** 34 attributs branchés et non 44 ; ATT-01 déjà livré, donc DIST-01 passe avant ATT-01c et non avant ATT-01.

## Estimation

**1 h** (lecture de la base et tableau 30 min, lecture des mappings 30 min, incluse). Confiance : moyenne. Temps machine : négligeable.
