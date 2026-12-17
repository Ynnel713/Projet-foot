# Règles des séquences authored (loi, constante physique, authored)

Créé le 17/12/2026 (DEC-100), lot `methode/AUTHORED-RULES` (2 h), section « Outillage et méthode ». Revue de la feuille de route, partie 3.

**Pourquoi :** le propriétaire accepte des séquences authored (coups de pied arrêtés, rôles comme modificateurs, traits, scénarios de fin de match) à condition qu'elles soient intelligentes, bornées, étiquetées et sans incohérence avec les lois générales. Cette condition devient une règle opérationnelle, lue par Claude Code, Fred, l'expert et le contrôle qualité, pour qu'une rustine ne passe pas déguisée en authored. Elle complète la règle « Aucune rustine » de `CLAUDE.md` sans la remplacer.

## 1. Trois catégories, trois traitements

| Catégorie | Définition | Traitement |
|---|---|---|
| **Loi générale** | Fonction continue d'attributs et de contexte spatial, sans seuil, sans scénario. Testable par ablation : ± 20 points sur un attribut changent l'issue de façon monotone. | Aucune signature d'état, aucun marquage. |
| **Constante physique** | Borne ou valeur physique : vitesse maximale du ballon, gravité, dimensions du terrain, temps de réaction humain minimal. | Déclarée dans `docs/REGISTRE_CONSTANTES.md`, jamais seule dans le code. |
| **Séquence authored** | Événement déclenché par une **signature d'état de jeu** (balle morte, score et temps, consigne du coach). | **Étiquetée** dans le code (préfixe `AUTHORED:` et référence de la DEC) ; **bornée** en temps (borne écrite dans le ticket) ; **issue branchée sur les attributs** (le gardien qui monte à la 90e obéit toujours à Positioning, Rushing Out, Decisions). La signature est une **condition**, pas une règle de comportement. |

Une règle propre à un poste qui modélise son métier réel (le gardien prend le ballon à la main, plonge, sort) reste une loi, comme le dit `CLAUDE.md`.

## 2. Test de légitimité

À écrire dans chaque ticket qui introduit une constante, un seuil ou un déclencheur, avant le code :

- **(a) Type :** `loi`, `constante physique`, `authored` ou `inconnu`.
- **(b) Si `authored` :** signature d'état, borne temporelle, attributs qui branchent l'issue, référence de la DEC.
- **(c) Si `constante physique` :** justification ou référence externe (physique, IFAB, physiologie).
- **(d) Test d'ablation :** retirer l'élément ; que produit la loi générale ? Si la loi générale produit la même chose qualitativement avec des attributs extrêmes, l'élément est une rustine.
- **(e) Test de contradiction :** l'élément contredit-il une loi générale existante pendant la séquence ? Si oui, refus.

Un élément de type `inconnu` ne se code pas : il est d'abord classé (registre des constantes, `CON-01`).

## 3. Les quatre cas nommés dans le projet

Les vérifications de continuité se font en lecture seule, dans le même passage que `CON-01` (DEC-103 à DEC-106) ; ce document ne les tranche pas.

| Élément | Type | Verdict | Condition si authored |
|---|---|---|---|
| 30 m/s (`possession.MAX_PASS_MPS` ; DEC-070, retirée, l'avait repris pour le renversement) | `inconnu` | À trancher dans `CON-01` : borne physique de l'énergie d'une frappe (loi) **ou** plafond posé sur la vitesse de passe (rustine) — DEC-103 | Si plafond : refus, retrait et mesure de la conséquence. Si borne physique : inscription au registre des constantes. |
| 90° du `L53b` (posture de trois-quarts) | `authored` **si** l'orientation est continue, sinon rustine | Acceptable si mélange continu entre « face au ballon » et « face à l'attaquant », poids selon la position relative ; **rustine** si seuil à 90° — DEC-104 | Vérifier la continuité dans le code (`posture.defender_facing`). |
| 1 m de l'axe (`L96`) | `authored` **si** biais doux dans le score de placement ; rustine si position forcée | Le retrait du `L96` était juste ; retour éventuel uniquement en biais continu, pas de ticket avant l'audit `PER-01` — DEC-105 | Biais = poids fonction de la distance à l'axe. |
| 5 m du piège du hors-jeu | `authored` **si** fonction continue de la distance entre la ligne et l'attaquant ; rustine si seuil | Acceptable si « décision de monter = f(distance, écart à l'attaquant) » ; **rustine** si « attaquant à moins de 5 m alors piège » — DEC-106 | Vérifier la continuité. |

Si une vérification trouve un seuil binaire, un ticket « Continuité de la loi : <nom> » est créé, de type `authored`, avec l'attribut qui branche l'issue et un test d'ablation.

## 4. Règle de commit

Un ticket qui introduit un élément `authored` ou une constante cite sa DEC et la section 2 de ce document (test de légitimité) dans son message de commit. Un ticket sans cette référence est refusé au contrôle qualité.

## 5. Qui l'applique

- Claude Code : écrit le test de légitimité au contrat du ticket, avant le code.
- Fred : s'appuie sur ce document quand une question de conception porte sur un seuil ou un déclencheur.
- Expert et contrôle qualité : vérifient la présence du test, l'étiquette `AUTHORED:` et la référence de la DEC.
