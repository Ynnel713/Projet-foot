# Règles des séquences authored (loi, constante physique, authored)

Créé le 17/12/2026 (DEC-100), lot `methode/AUTHORED-RULES` (2 h), section « Outillage et méthode ». Revue de la feuille de route, partie 3. Complété le 17/12/2026 par le lot : correspondance avec les types du registre des constantes (DEC-113), verdicts des quatre cas nommés (`CON-01`, DEC-112), règle de commit reprise par l'expert et le contrôle qualité.

**Pourquoi :** le propriétaire accepte des séquences authored (coups de pied arrêtés, rôles comme modificateurs, traits, scénarios de fin de match) à condition qu'elles soient intelligentes, bornées, étiquetées et sans incohérence avec les lois générales. Cette condition devient une règle opérationnelle, lue par Claude Code, Fred, l'expert et le contrôle qualité, pour qu'une rustine ne passe pas déguisée en authored. Elle complète la règle « Aucune rustine » de `CLAUDE.md` sans la remplacer.

## 1. Trois catégories, trois traitements

| Catégorie | Définition | Traitement |
|---|---|---|
| **Loi générale** | Fonction continue d'attributs et de contexte spatial, sans seuil, sans scénario. Testable par ablation : ± 20 points sur un attribut changent l'issue de façon monotone. | Aucune signature d'état, aucun marquage. |
| **Constante physique** | Borne ou valeur physique : vitesse maximale du ballon, gravité, dimensions du terrain, temps de réaction humain minimal. | Déclarée dans `docs/REGISTRE_CONSTANTES.md`, jamais seule dans le code. |
| **Séquence authored** | Événement déclenché par une **signature d'état de jeu** (balle morte, score et temps, consigne du coach). | **Étiquetée** dans le code (préfixe `AUTHORED:` et référence de la DEC) ; **bornée** en temps (borne écrite dans le ticket) ; **issue branchée sur les attributs** (le gardien qui monte à la 90e obéit toujours à Positioning, Rushing Out, Decisions). La signature est une **condition**, pas une règle de comportement. |

Une règle propre à un poste qui modélise son métier réel (le gardien prend le ballon à la main, plonge, sort) reste une loi, comme le dit `CLAUDE.md`.

**« Authored » est réservé aux séquences déclenchées par une signature d'état.** Une valeur validée par le propriétaire n'est pas « authored » pour autant : **la validation ne légitime pas un nombre** (`CLAUDE.md` : « aucune rustine, même avec l'accord du propriétaire » ; DEC-113, option A).

### Correspondance avec les types du registre des constantes (`docs/REGISTRE_CONSTANTES.md`, DEC-113)

| Type du registre | Catégorie de ce document | Condition | Exemples (registre du 17/12/2026) |
|---|---|---|---|
| `loi physique` | Constante physique | Source externe (physique, IFAB, physiologie) | 30 m/s, provisoire (DEC-112) |
| `paramètre de loi` (constante produit, validée) | Loi générale | Règle la **forme** d'une loi continue : pas de seuil, issue branchée sur les attributs ; sa valeur est inscrite au registre et reste à calibrer (CAL-01) ; la validation n'est pas une preuve de légitimité | genou de fatigue 0,9 ; 5 m du piège (plafond continu) ; 90° du `L53b` ; courbes d'attribut |
| `seuil de perception` | Constante physique **si** une source de physiologie existe ; sinon `inconnu` | Source citée au registre | champ de vision ± 100° |
| `constante de réglage` (validée ou non) | Rustine candidate | Refusée pour du code nouveau ; pour du code existant, dette nommée de `docs/DETTES.md` avec son lot porteur (juste-à-temps, DEC-108) | suivi du pressing à 15 m (`FOLLOW_M`, seuil tout ou rien validé le 02/11/2026, D-17) ; durées et effectif fixes de la défense (`TRIGGER_S`, `HESITATION_S`, `OFFSIDE_OUT_S`, `REST_DEFENDERS`, D-19a et D-19b, scindées le 18/12/2026, DEC-149) ; garde de 1 m de l'axe (D-16) ; marges de maintien |
| `inconnu` | `inconnu` | Ne se code pas : classé d'abord au registre | « relance à la main 0,5 s », non retrouvée ; tolérance du hors-jeu 0,3 m (seuil de perception sans source) |

Une séquence authored (signature d'état) n'a pas de type au registre : ses constantes (borne temporelle, par exemple) y sont inscrites chacune avec son propre type, et la séquence porte l'étiquette `AUTHORED:` dans le code.

## 2. Test de légitimité

À écrire dans chaque ticket qui introduit une constante, un seuil ou un déclencheur, avant le code :

- **(a) Type :** `loi`, `constante physique`, `authored` ou `inconnu`.
- **(b) Si `authored` :** signature d'état, borne temporelle, attributs qui branchent l'issue, référence de la DEC.
- **(c) Si `constante physique` :** justification ou référence externe (physique, IFAB, physiologie).
- **(d) Test d'ablation :** retirer l'élément ; que produit la loi générale ? Si la loi générale produit la même chose qualitativement avec des attributs extrêmes, l'élément est une rustine.
- **(e) Test de contradiction :** l'élément contredit-il une loi générale existante pendant la séquence ? Si oui, refus.

Un élément de type `inconnu` ne se code pas : il est d'abord classé (registre des constantes, `CON-01`).

## 3. Les quatre cas nommés dans le projet

Vérifiés en lecture seule par `CON-01` le 17/12/2026 (DEC-103 à DEC-106, décision DEC-112 ; détail, fichiers et lignes : `docs/REGISTRE_CONSTANTES.md`).

| Élément | Où (code de `4e76f44`) | Ce que fait le code | Verdict | Suite |
|---|---|---|---|---|
| 30 m/s (`possession.MAX_PASS_MPS`) | `possession.py:59` ; vitesse des tirs `match.py:92` | Plafond de la vitesse **de départ** d'une passe (il ne coupe que les passes de plus d'environ 66 m) ; vitesse **fixe** de tous les tirs, quel que soit le tireur | `constante physique`, provisoire (option A du propriétaire, DEC-112) ; la vitesse fixe du tir n'est pas une borne mais une valeur sans attribut | Dette D-18 de `docs/DETTES.md`, résolue par `L32` (vitesse du tir selon Long Shots et l'élan, tous les usages de `SHOT_SPEED_MPS`) ; aucun retrait |
| 90° du `L53b` (posture de trois-quarts) | `posture.py:28`, `:68-80` | Rotation de `max(0, \|θ\| − 90°)` : nulle jusqu'à 90°, puis linéaire ; pas de `if angle >= 90` | Loi continue : accepté (DEC-104), paramètre de loi (DEC-113) ; `L53b` clos, réserve retirée | Deux discontinuités hors du critère, à regarder au visionnage : bascule des conditions d'activation (rôle, possession, dernière ligne) et saut de 180° du cap quand l'attaquant est exactement dans le dos du défenseur ; aucun ticket (juste-à-temps) |
| 1 m de l'axe (cité « `L96` ») | `bloc.py:165`, `:799-802` (`_SLIDE_AXIS_M`, garde du ticket `v2-collectif/04` ; le code du `L96` est retiré) | **Position forcée** : le joueur du côté opposé est replacé à 1 m de l'axe s'il le franchirait, sauf les milieux axiaux (`format-court/1.06`) | Rustine au sens de DEC-105 (« jamais en position forcée ») | Dette D-16, lot porteur `PER-01` ; correctif éventuel en biais doux dans le score de placement, après l'audit (DEC-105) |
| 5 m du piège du hors-jeu | `offside.py:60`, appliqué `bloc.py:641` | Plafond linéaire de la hauteur de ligne : position (perçue) de l'attaquant le plus avancé + 5 m − gain de vitesse ; la montée vient de la pression (rampe continue entre 3 et 9 m) | Loi continue : accepté (DEC-106), paramètre de loi (DEC-113) ; clos | Aucune |

**Seuil ou position forcée trouvés dans du code existant :** conformément au juste-à-temps (DEC-108), la question devient une dette nommée de `docs/DETTES.md`, avec son lot porteur ; le ticket « Continuité de la loi : <nom> » (loi générale ou séquence authored selon le cas, attribut qui branche l'issue, test d'ablation) ne se crée qu'à la reprise, quand le lot porteur est traité. Exemples : D-16 (1 m de l'axe), D-17 (21 seuils binaires des comportements défensifs, dont `FOLLOW_M`).

## 4. Règle de commit

Un ticket qui introduit un élément `authored` ou une constante cite sa DEC et la section 2 de ce document (test de légitimité) dans son message de commit. Un ticket sans cette référence est refusé au contrôle qualité. Règle reprise, à la demande du propriétaire (17/12/2026, DEC-113), dans `docs/agents/validation-tickets.md` et dans les fiches de l'expert (`.claude/agents/expert.md`) et du contrôle qualité (`.claude/agents/controle-qualite.md`).

## 5. Qui l'applique

- Claude Code : écrit le test de légitimité au contrat du ticket, avant le code.
- Fred : s'appuie sur ce document quand une question de conception porte sur un seuil ou un déclencheur.
- Expert et contrôle qualité : vérifient la présence du test au contrat du ticket, l'étiquette `AUTHORED:` dans le code d'une séquence authored, l'inscription au registre de toute constante nouvelle, et la référence de la DEC (fiches mises à jour le 17/12/2026).
