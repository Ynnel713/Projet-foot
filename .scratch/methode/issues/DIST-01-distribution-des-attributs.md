# DIST-01: Pré-audit de distribution des attributs branchés

**Status:** livré (18/12/2026), validé expert + QC. Créé le 18/12/2026 (DEC-123) ; section « Outillage et méthode ».

**What to build :** pour chacun des 34 attributs branchés (onglet « Fait », section 3), sur l'ensemble des joueurs de la base : moyenne, écart-type, médiane, percentiles 10, 25, 50, 75, 90 ; colonne verdict `homogène` / `hétérogène` (seuil : écart-type inter-attributs au-delà de 5 points) ; note sur la plage réellement peuplée (attributs avec peu de joueurs sous 40 ou au-dessus de 80). Sortie : `.scratch/v2-realisme/mesures/dist-01.md`.

**Pré-tâche incluse (pas de ticket propre) :** lire dans le code 3 à 4 mappings attribut → effet, au moins un par famille (physique, mental, technique, gardien) ; classer chacun `linéaire`, `saturant`, `seuil` ou `autre` ; consigner dans `dist-01.md` (ou `dist-01-mappings.md`).

**Classification :** mesure seule (aucun code moteur). **Critère d'arrêt (posé au lancement, 18/12/2026) :** tableau des 34 attributs rempli et 4 mappings classés (un par famille), aucun correctif.

**Critères posés au lancement :** base = joueurs chargés par le moteur (`load_all_clubs`, attributs recalés), dédoublonnés ; attributs de champ sur les joueurs de champ, de gardien sur les gardiens, taille sur tous ; verdict `hétérogène` si la moyenne de l'attribut s'écarte de plus de 5 points de la moyenne des 33 moyennes (taille exclue, en cm), verdict global si l'écart-type des 33 moyennes dépasse 5 ; « peu » = moins de 5 % des joueurs sous 40 ou au-dessus de 80.

**Blocked by :** aucun. **Bloque :** `ATT-01c`, `SCURVE-01`.

**Écarts à la demande (tranchés le 18/12/2026, DEC-123) :** 34 attributs branchés et non 44 ; ATT-01 déjà livré, donc DIST-01 passe avant ATT-01c et non avant ATT-01.

## Estimation

**1 h** (lecture de la base et tableau 30 min, lecture des mappings 30 min, incluse). Confiance : moyenne. Temps machine : négligeable.

## Résultat (18/12/2026, PC)

Rapport : `.scratch/v2-realisme/mesures/dist-01.md` (script `dist_01.py`, données `dist-01.json`). 7 138 joueurs avec attributs (6 290 de champ, 848 gardiens) ; moyenne des 33 moyennes 57,6, écart-type inter-attributs 6,0 : **hétérogène** (12 attributs sur 33 au-delà de 5 points). 21 attributs ont moins de 5 % de joueurs au-dessus de 80 ; P90 entre 65 et 83 pour tous. Mappings : Jumping Reach → détente **linéaire** ; Anticipation → réaction et lecture **autre** (S centrée sur 62) ; First Touch → contrôle **saturant** (plafond 97 % dès 50 sur un ballon idéal, dès 65 à 20 m/s, sans pression) ; Reflexes → réaction du gardien **linéaire** borné. Aucun fichier de `v2engine/` modifié.

**Durée réelle :** environ 1 h 05 de travail effectif (estimation 1 h, écart + 8 %) ; temps machine négligeable.

## Comments

- 18/12/2026, passage 1 : expert **APPROVED** (empreinte e729e4e9) ; QC **VALIDÉ** ; clôture **VALIDÉ** (clôture allégée, mesure seule). Aucune anomalie bloquante, aucune réserve. Amélioration facultative A1 de l'expert, non appliquée pour ne pas rouvrir la revue : les attributs de champ lus aussi chez le gardien (Agility, Positioning, Anticipation ; Eccentricity est mesuré) ne sont mesurés que sur les joueurs de champ, à mesurer chez les gardiens à la reprise de SCURVE-01. Points à surveiller relevés par l'expert : saturation de First Touch entre 70 et 80 sans pression, à intégrer au critère d'équivalence d'ATT-01c ; référence du gardien moyen (Reflexes 75) au-dessus de la moyenne réelle (68,8), constat pour la phase gardien ou SCURVE-01, jamais une cible de volume. Suite PC 4 523 passés, 5 ignorés.
